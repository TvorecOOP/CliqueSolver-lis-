from abc import ABC, abstractmethod
from core.models import Graph

class BaseCliqueAlgorithm(ABC):
    """Абстрактный базовый класс для алгоритмов поиска клик."""
    
    @abstractmethod
    def find_cliques(self, graph: Graph) -> list[list[int]]:
        """Метод должен возвращать список клик (каждая клика - список ID вершин)."""
        pass

class BronKerboschAlgorithm(BaseCliqueAlgorithm):
    """
    Реализация алгоритма Брона-Кербоша с оптимизацией (pivot).
    Ищет все максимальные клики в неориентированном графе.
    """
    
    def find_cliques(self, graph: Graph) -> list[list[int]]:
        adj = graph.get_adjacency()
        cliques = []

        def bron_kerbosch(R, P, X):
            # R - текущая клика (вершины, которые уже включены)
            # P - кандидаты (вершины, смежные со всеми в R, еще не рассмотренные)
            # X - исключенные (вершины, смежные со всеми в R, но уже рассмотренные)
            
            # Если кандидатов нет и исключенных нет, значит R - максимальная клика
            if not P and not X:
                if len(R) > 0:
                    cliques.append(list(R))
                return
            
            # ОПТИМИЗАЦИЯ (Выбор ведущей вершины / Pivot):
            # Выбираем вершину 'u' из P объединенное с X, у которой больше всего связей в P.
            # Это позволяет отсечь заведомо неперспективные ветви перебора.
            u = max(P | X, key=lambda v: len(adj[v] & P), default=None)
            
            # Перебираем только те вершины, которые НЕ смежны с 'u'.
            # Это уменьшает количество итераций.
            candidates = P - (adj[u] if u is not None else set())
            
            for v in list(candidates):
                # Рекурсивный вызов: добавляем 'v' в клику, 
                # обновляем кандидатов (только смежные с 'v') и исключенных.
                bron_kerbosch(R | {v}, P & adj[v], X & adj[v])
                
                # После возврата из рекурсии перемещаем 'v' из кандидатов в исключенные
                P.remove(v)
                X.add(v)

        # Начальный вызов: пустое множество R, все вершины в P, пустое X
        bron_kerbosch(set(), set(adj.keys()), set())
        
        # Сортируем по убыванию размера, чтобы самая большая клика была первой (в индексе 0)
        cliques.sort(key=len, reverse=True)
        return cliques