import pytest
from core.models import Graph, Vertex
from exceptions import InvalidVertexIdError, EmptyGraphError


class TestVertexValidation:
    """Тесты managed-атрибутов Vertex (Пункт 2)."""

    def test_valid_vertex_creation(self):
        v = Vertex(42)
        assert v.id == 42

    def test_invalid_string_id_raises(self):
        with pytest.raises(InvalidVertexIdError):
            Vertex("abc")

    def test_invalid_negative_id_raises(self):
        with pytest.raises(InvalidVertexIdError):
            Vertex(-5)

    def test_invalid_zero_id_raises(self):
        with pytest.raises(InvalidVertexIdError):
            Vertex(0)

    def test_setter_validation(self):
        v = Vertex(1)
        with pytest.raises(InvalidVertexIdError):
            v.id = -10


class TestGraph:
    """Тесты модели графа."""

    def test_add_vertex_and_edge(self):
        g = Graph()
        g.add_edge(1, 2)
        assert 1 in g.vertices
        assert 2 in g.vertices
        assert 2 in g.adj_matrix[1]
        assert 1 in g.adj_matrix[2]

    def test_empty_graph_raises_on_get_adjacency(self):
        g = Graph()
        with pytest.raises(EmptyGraphError):
            g.get_adjacency()

    def test_known_clique_detection(self):
        """Проверка алгоритма на заранее известном графе (треугольник 1-2-3)."""
        from core.algorithm import BronKerboschAlgorithm

        g = Graph()
        g.add_edge(1, 2)
        g.add_edge(2, 3)
        g.add_edge(1, 3)
        # Добавляем изолированную вершину 4
        g.add_vertex(4)

        algo = BronKerboschAlgorithm()
        cliques = algo.find_cliques(g)

        assert len(cliques) > 0
        # Максимальная клика должна быть размером 3
        assert len(cliques[0]) == 3
        assert set(cliques[0]) == {1, 2, 3}