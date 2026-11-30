class GraphError(Exception):
    """Базовое исключение для графа."""
    pass

class EmptyGraphError(GraphError):
    """Граф пуст."""
    pass

class VertexNotFoundError(GraphError):
    """Вершина не найдена."""
    pass

class InvalidVertexIdError(GraphError):
    """Некорректный ID вершины."""
    pass