from exceptions import EmptyGraphError, InvalidVertexIdError


class Vertex:
    """Вершина графа с защищенным ID."""

    def __init__(self, v_id: int):
        # Используем сеттер для первичной установки и валидации
        self.id = v_id

    @property
    def id(self) -> int:
        return self._id

    @id.setter
    def id(self, value: int):
        if not isinstance(value, int):
            raise InvalidVertexIdError(
                f"ID вершины должен быть целым числом, получено: {type(value).__name__}"
            )
        if value <= 0:
            raise InvalidVertexIdError(
                f"ID вершины должен быть положительным числом, получено: {value}"
            )
        self._id = value

    def __str__(self):
        return f"V{self._id}"

    def __eq__(self, other):
        if isinstance(other, Vertex):
            return self._id == other._id
        return False

    def __hash__(self):
        return hash(self._id)


class Graph:
    def __init__(self):
        self.vertices: dict[int, Vertex] = {}
        self.adj_matrix: dict[int, set[int]] = {}

    def add_vertex(self, v_id: int):
        if v_id not in self.vertices:
            # Валидация произойдет внутри конструктора Vertex через сеттер
            self.vertices[v_id] = Vertex(v_id)
            self.adj_matrix[v_id] = set()

    def add_edge(self, u: int, v: int):
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj_matrix[u].add(v)
        self.adj_matrix[v].add(u)

    def get_adjacency(self) -> dict[int, set[int]]:
        if not self.vertices:
            raise EmptyGraphError("Граф пуст. Добавьте вершины и ребра.")
        return self.adj_matrix

    def __str__(self):
        return f"Graph with {len(self.vertices)} vertices."