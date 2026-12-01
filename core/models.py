from exceptions import EmptyGraphError, InvalidVertexIdError

class Vertex:
    """
    Класс, представляющий вершину графа.
    Использует managed-атрибуты (через @property) для защиты целостности данных.
    """

    def __init__(self, v_id: int):
        # Вызываем сеттер для первичной установки и валидации
        self.id = v_id

    @property
    def id(self) -> int:
        """Геттер для получения ID вершины."""
        return self._id

    @id.setter
    def id(self, value: int):
        """Сеттер с валидацией. Запрещает строки и отрицательные числа."""
        if not isinstance(value, int):
            raise InvalidVertexIdError(
                f"ID вершины должен быть целым числом, получено: {type(value).__name__}"
            )
        if value <= 0:
            raise InvalidVertexIdError(
                f"ID вершины должен быть положительным числом, получено: {value}"
            )
        self._id = value

    # ===== DUNDER-МЕТОДЫ (специальные методы) =====
    def __str__(self):
        """Строковое представление вершины (например, 'V1')."""
        return f"V{self._id}"

    def __eq__(self, other):
        """Сравнение вершин по их ID."""
        if isinstance(other, Vertex):
            return self._id == other._id
        return False

    def __hash__(self):
        """Позволяет использовать объекты Vertex в множествах (set) и словарях."""
        return hash(self._id)


class Graph:
    """
    Класс для хранения неориентированного графа.
    Использует словарь смежности для быстрого поиска соседей.
    """
    
    def __init__(self):
        # Словарь вершин: {id: объект Vertex}
        self.vertices: dict[int, Vertex] = {}
        # Словарь смежности: {id_вершины: множество_смежных_id}
        self.adj_matrix: dict[int, set[int]] = {}

    def add_vertex(self, v_id: int):
        """Добавляет вершину в граф, если её ещё нет."""
        if v_id not in self.vertices:
            # Валидация ID произойдет внутри конструктора Vertex через сеттер
            self.vertices[v_id] = Vertex(v_id)
            self.adj_matrix[v_id] = set()

    def add_edge(self, u: int, v: int):
        """Добавляет двунаправленное ребро (связь) между вершинами u и v."""
        self.add_vertex(u)
        self.add_vertex(v)
        # Так как граф неориентированный, добавляем связь в обе стороны
        self.adj_matrix[u].add(v)
        self.adj_matrix[v].add(u)

    def get_adjacency(self) -> dict[int, set[int]]:
        """Возвращает словарь смежности. Выбрасывает исключение, если граф пуст."""
        if not self.vertices:
            raise EmptyGraphError("Граф пуст. Добавьте вершины и ребра.")
        return self.adj_matrix

    def __str__(self):
        return f"Graph with {len(self.vertices)} vertices."