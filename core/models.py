from exceptions import EmptyGraphError

class Vertex:
    def __init__(self, v_id: int):
        self._id = v_id

    @property
    def id(self):
        return self._id

    def __str__(self):
        return f"V{self._id}"

    def __eq__(self, other):
        if isinstance(other, Vertex):
            return self._id == other._id
        return False

class Graph:
    def __init__(self):
        self.vertices = {}
        self.adj_matrix = {}  # Словарь смежности: {v1: set(v2, v3)}

    def add_vertex(self, v_id: int):
        if v_id not in self.vertices:
            self.vertices[v_id] = Vertex(v_id)
            self.adj_matrix[v_id] = set()

    def add_edge(self, u: int, v: int):
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj_matrix[u].add(v)
        self.adj_matrix[v].add(u)

    def get_adjacency(self):
        if not self.vertices:
            raise EmptyGraphError("Граф пуст. Добавьте вершины и ребра.")
        return self.adj_matrix

    def __str__(self):
        return f"Graph with {len(self.vertices)} vertices."
