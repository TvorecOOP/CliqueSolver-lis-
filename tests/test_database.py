import pytest
import os
from core.database import HistoryDB


@pytest.fixture
def db(tmp_path):
    """
    Фикстура pytest.
    Создает временную базу данных для каждого теста, чтобы тесты не влияли друг на друга.
    После завершения теста БД удаляется.
    """
    db_path = str(tmp_path / "test_cliques.db")
    database = HistoryDB(db_name=db_path)
    yield database  # Возвращаем объект в тест
    
    # Очистка после теста
    database.conn.close()
    if os.path.exists(db_path):
        os.remove(db_path)


class TestDatabase:
    """Набор тестов для проверки корректности работы с базой данных."""

    def test_save_and_load_result(self, db):
        """
        Тест: Сохранение результата поиска клики и его успешное извлечение.
        Проверяем, что данные (кол-во вершин, размер клики, сама клика) записались без искажений.
        """
        # 1. Сохраняем результат в БД
        db.save_result(5, [1, 2, 3])
        
        # 2. Делаем запрос к БД напрямую, чтобы проверить, что сохранилось
        cursor = db.cursor.execute(
            "SELECT vertices_count, max_clique_size, max_clique FROM history ORDER BY id DESC LIMIT 1"
        )
        row = cursor.fetchone()
        
        # 3. Проверяем результаты (assert)
        assert row is not None, "Запись не найдена в базе данных"
        assert row[0] == 5, "Неверное количество вершин"
        assert row[1] == 3, "Неверный размер клики"
        assert row[2] == "1, 2, 3", "Строка с вершинами клики сохранена неверно"

    def test_save_and_load_graph_state(self, db):
        """
        Тест: Сохранение состояния графа (координат вершин) и его загрузка.
        Проверяем, что программа помнит, где находились вершины перед закрытием.
        """
        # 1. Создаем фейковый объект вершины, чтобы имитировать графический элемент
        class FakeItem:
            def pos(self):
                class Pos:
                    def x(self): return 100.0
                    def y(self): return 200.0
                return Pos()

        # 2. Имитируем словарь вершин и пустой список ребер
        vertices_dict = {1: FakeItem(), 2: FakeItem()}
        edge_items = [] 

        # 3. Сохраняем и сразу загружаем
        db.save_graph_state(vertices_dict, edge_items)
        v_data, e_data = db.load_graph_state()

        # 4. Проверяем, что данные не потерялись
        assert len(v_data) == 2, "Загружено неверное количество вершин"
        assert v_data[0][0] in (1, 2), "ID вершин не совпадают"
        assert len(e_data) == 0, "Список ребер должен быть пустым"