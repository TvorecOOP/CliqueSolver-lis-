import sqlite3
from datetime import datetime

# ===== НАСТРОЙКИ БАЗЫ ДАННЫХ =====
DEFAULT_DB_NAME = "cliques.db"          # Имя файла базы данных по умолчанию
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"   # Формат сохранения времени в истории
# =================================

class HistoryDB:
    """
    Класс для работы с базой данных SQLite.
    Отвечает за сохранение истории вычислений и текущего состояния графа.
    """
    
    def __init__(self, db_name=DEFAULT_DB_NAME):
        # Подключаемся к базе данных (если файла нет, он создастся автоматически)
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        """Создает таблицы, если они еще не существуют."""
        # 1. Таблица для истории вычислений (результаты алгоритма)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                vertices_count INTEGER,
                max_clique_size INTEGER,
                max_clique TEXT
            )
        """)
        # 2. Таблица для автосохранения вершин графа (их ID и координат на экране)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved_graph (
                v_id INTEGER PRIMARY KEY,
                x REAL,
                y REAL
            )
        """)
        # 3. Таблица для автосохранения связей (ребер) между вершинами
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved_edges (
                u INTEGER,
                v INTEGER,
                PRIMARY KEY (u, v)
            )
        """)
        self.conn.commit()

    def save_result(self, vertices_count: int, max_clique: list[int]):
        """
        Сохраняет результат очередного поиска клики в историю.
        :param vertices_count: Общее количество вершин в графе
        :param max_clique: Список ID вершин, образующих максимальную клику
        """
        # Получаем текущее время в отформатированном виде
        timestamp = datetime.now().strftime(DATETIME_FORMAT)
        
        # Преобразуем список ID вершин в строку (например, "1, 2, 3")
        clique_str = ", ".join(map(str, max_clique))
        
        # Выполняем SQL-запрос на вставку записи
        self.cursor.execute(
            "INSERT INTO history (timestamp, vertices_count, max_clique_size, max_clique) VALUES (?, ?, ?, ?)",
            (timestamp, vertices_count, len(max_clique), clique_str)
        )
        self.conn.commit()

    def save_graph_state(self, vertices_dict, edge_items):
        """
        Сохраняет текущее состояние графа (координаты вершин и связи).
        Вызывается при выходе из приложения или изменении графа.
        """
        # Очищаем старые сохранения, чтобы не было дублей
        self.cursor.execute("DELETE FROM saved_graph")
        self.cursor.execute("DELETE FROM saved_edges")
        
        # Сохраняем вершины (их ID и координаты X, Y)
        for v_id, item in vertices_dict.items():
            x = item.pos().x()
            y = item.pos().y()
            self.cursor.execute("INSERT INTO saved_graph (v_id, x, y) VALUES (?, ?, ?)", (v_id, x, y))
        
        # Сохраняем ребра
        for edge in edge_items:
            u = edge.v1.v_id
            v = edge.v2.v_id
            # Сохраняем ребро только один раз (например, (1,2), но не (2,1))
            if u < v:
                self.cursor.execute("INSERT OR IGNORE INTO saved_edges (u, v) VALUES (?, ?)", (u, v))
            else:
                self.cursor.execute("INSERT OR IGNORE INTO saved_edges (u, v) VALUES (?, ?)", (v, u))
                
        self.conn.commit()

    def load_graph_state(self):
        """
        Загружает сохраненное состояние графа из БД.
        :return: Кортеж (список вершин с координатами, список ребер)
        """
        # Загружаем вершины
        self.cursor.execute("SELECT v_id, x, y FROM saved_graph")
        vertices_data = self.cursor.fetchall()
        
        # Загружаем ребра
        self.cursor.execute("SELECT u, v FROM saved_edges")
        edges_data = self.cursor.fetchall()
        
        return vertices_data, edges_data