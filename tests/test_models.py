import pytest
from core.models import Graph, Vertex
from exceptions import InvalidVertexIdError, EmptyGraphError


class TestVertexValidation:
    """
    Тесты для проверки managed-атрибутов (свойств) класса Vertex.
    Проверяем, что программа не позволяет создать некорректную вершину.
    """

    def test_valid_vertex_creation(self):
        """Успешное создание вершины с корректным ID."""
        v = Vertex(42)
        assert v.id == 42, "ID вершины должен быть равен 42"

    def test_invalid_string_id_raises(self):
        """Попытка передать строку вместо числа должна вызывать ошибку."""
        with pytest.raises(InvalidVertexIdError):
            Vertex("abc")

    def test_invalid_negative_id_raises(self):
        """Отрицательный ID должен вызывать ошибку."""
        with pytest.raises(InvalidVertexIdError):
            Vertex(-5)

    def test_invalid_zero_id_raises(self):
        """Нулевой ID должен вызывать ошибку."""
        with pytest.raises(InvalidVertexIdError):
            Vertex(0)

    def test_setter_validation(self):
        """
        Проверка сеттера: нельзя изменить ID уже созданной вершины на некорректный.
        Демонстрирует работу @property и @id.setter.
        """
        v = Vertex(1)
        with pytest.raises(InvalidVertexIdError):
            v.id = -10


class TestGraph:
    """Тесты для проверки структуры данных графа и алгоритмов."""

    def test_add_vertex_and_edge(self):
        """
        Проверка добавления вершин и ребер.
        Убеждаемся, что граф неориентированный (связь добавляется в обе стороны).
        """
        g = Graph()
        g.add_edge(1, 2)
        
        assert 1 in g.vertices, "Вершина 1 должна быть в графе"
        assert 2 in g.vertices, "Вершина 2 должна быть в графе"
        assert 2 in g.adj_matrix[1], "Вершина 2 должна быть смежной для 1"
        assert 1 in g.adj_matrix[2], "Вершина 1 должна быть смежной для 2"

    def test_empty_graph_raises_on_get_adjacency(self):
        """
        Проверка кастомного исключения.
        При попытке получить матрицу смежности пустого графа должна выбрасываться EmptyGraphError.
        """
        g = Graph()
        with pytest.raises(EmptyGraphError):
            g.get_adjacency()

    def test_known_clique_detection(self):
        """
        Тест алгоритма Брона-Кербоша на заранее известном графе.
        Строим треугольник (клика размера 3) и изолированную вершину.
        Ожидаем, что алгоритм найдет максимальную клику из 3 вершин.
        """
        from core.algorithm import BronKerboschAlgorithm

        g = Graph()
        # Создаем полный граф на 3 вершинах (треугольник)
        g.add_edge(1, 2)
        g.add_edge(2, 3)
        g.add_edge(1, 3)
        # Добавляем изолированную вершину 4 (она не может быть в клике > 1)
        g.add_vertex(4)

        algo = BronKerboschAlgorithm()
        cliques = algo.find_cliques(g)

        assert len(cliques) > 0, "Алгоритм должен был найти хотя бы одну клику"
        # Самая первая клика в списке — максимальная
        assert len(cliques[0]) == 3, "Размер максимальной клики должен быть 3"
        assert set(cliques[0]) == {1, 2, 3}, "В клику должны входить именно вершины 1, 2 и 3"