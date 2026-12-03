import requests
from core.models import Graph
from exceptions import GraphError

# ===== НАСТРОЙКИ API =====
API_URL = "http://127.0.0.1:8000/api/find-clique"
TIMEOUT_SEC = 10  # Таймаут ожидания ответа (в секундах)
# =========================

class ApiClient:
    """Клиент для взаимодействия с веб-сервером FastAPI по протоколу HTTP."""
    
    @staticmethod
    def solve_clique_remote(graph: Graph) -> list[int]:
        """
        Отправляет граф на сервер и возвращает максимальную клику.
        """
        # 1. Формируем JSON из нашего графа
        vertices = list(graph.vertices.keys())
        edges = []
        for u in graph.adj_matrix:
            for v in graph.adj_matrix[u]:
                if u < v:  # Чтобы не дублировать ребра (1,2) и (2,1)
                    edges.append({"u": u, "v": v})
                    
        payload = {
            "vertices": vertices,
            "edges": edges
        }
        
        # 2. Отправляем POST-запрос
        try:
            response = requests.post(API_URL, json=payload, timeout=TIMEOUT_SEC)
            response.raise_for_status() # Выбросит исключение, если статус не 200
            data = response.json()
            return data.get("max_clique", [])
            
        except requests.exceptions.ConnectionError:
            raise GraphError("Не удалось подключиться к серверу API. Убедитесь, что он запущен.")
        except requests.exceptions.Timeout:
            raise GraphError("Сервер API не ответил вовремя.")
        except Exception as e:
            raise GraphError(f"Ошибка при запросе к API: {str(e)}")
