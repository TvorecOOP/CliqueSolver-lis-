import pytest
import os
from core.database import HistoryDB


@pytest.fixture
def db(tmp_path):
    """Фикстура: временная БД для каждого теста."""
    db_path = str(tmp_path / "test_cliques.db")
    database = HistoryDB(db_name=db_path)
    yield database
    database.conn.close()
    if os.path.exists(db_path):
        os.remove(db_path)


class TestDatabase:
    """Тесты сохранения/загрузки из БД (Пункт 3)."""

    def test_save_and_load_result(self, db):
        db.save_result(5, [1, 2, 3])
        cursor = db.cursor.execute(
            "SELECT vertices_count, max_clique_size, max_clique FROM history ORDER BY id DESC LIMIT 1"
        )
        row = cursor.fetchone()
        assert row is not None
        assert row[0] == 5
        assert row[1] == 3
        assert row[2] == "1, 2, 3"

    def test_save_and_load_graph_state(self, db):
        # Имитируем данные вершин и рёбер
        class FakeItem:
            def pos(self):
                class Pos:
                    def x(self): return 100.0
                    def y(self): return 200.0
                return Pos()

        vertices_dict = {1: FakeItem(), 2: FakeItem()}
        edge_items = []  # Упрощённый тест без реальных EdgeItem

        db.save_graph_state(vertices_dict, edge_items)
        v_data, e_data = db.load_graph_state()

        assert len(v_data) == 2
        assert v_data[0][0] in (1, 2)
        assert len(e_data) == 0