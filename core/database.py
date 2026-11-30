import sqlite3
from datetime import datetime

class HistoryDB:
    def __init__(self, db_name="cliques.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        # Таблица истории
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                vertices_count INTEGER,
                max_clique_size INTEGER,
                max_clique TEXT
            )
        """)
        # Таблица для сохранения графа
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved_graph (
                v_id INTEGER PRIMARY KEY,
                x REAL,
                y REAL
            )
        """)
        # Таблица для сохранения связей
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved_edges (
                u INTEGER,
                v INTEGER,
                PRIMARY KEY (u, v)
            )
        """)
        self.conn.commit()

    def save_result(self, vertices_count: int, max_clique: list[int]):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        clique_str = ", ".join(map(str, max_clique))
        self.cursor.execute(
            "INSERT INTO history (timestamp, vertices_count, max_clique_size, max_clique) VALUES (?, ?, ?, ?)",
            (timestamp, vertices_count, len(max_clique), clique_str)
        )
        self.conn.commit()

    def save_graph_state(self, vertices_dict, edge_items):
        """Сохраняет вершины (с их координатами) и ребра."""
        # Очищаем старые сохранения
        self.cursor.execute("DELETE FROM saved_graph")
        self.cursor.execute("DELETE FROM saved_edges")
        
        # Сохраняем вершины
        for v_id, item in vertices_dict.items():
            x = item.pos().x()
            y = item.pos().y()
            self.cursor.execute("INSERT INTO saved_graph (v_id, x, y) VALUES (?, ?, ?)", (v_id, x, y))
        
        # Сохраняем ребра
        for edge in edge_items:
            u = edge.v1.v_id
            v = edge.v2.v_id
            # Сохраняем, чтобы не было дублей (u, v) и (v, u)
            if u < v:
                self.cursor.execute("INSERT OR IGNORE INTO saved_edges (u, v) VALUES (?, ?)", (u, v))
            else:
                self.cursor.execute("INSERT OR IGNORE INTO saved_edges (u, v) VALUES (?, ?)", (v, u))
                
        self.conn.commit()

    def load_graph_state(self):
        """Возвращает (словарь позиций вершин, список кортежей ребер)."""
        self.cursor.execute("SELECT v_id, x, y FROM saved_graph")
        vertices_data = self.cursor.fetchall()
        
        self.cursor.execute("SELECT u, v FROM saved_edges")
        edges_data = self.cursor.fetchall()
        
        return vertices_data, edges_data
