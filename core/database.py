import sqlite3
from datetime import datetime

class HistoryDB:
    def __init__(self, db_name="cliques.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._create_table()

    def _create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                vertices_count INTEGER,
                max_clique_size INTEGER,
                max_clique TEXT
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
