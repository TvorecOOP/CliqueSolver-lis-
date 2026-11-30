import random
from typing import Iterator, Tuple


def vertex_ids_generator(n: int) -> Iterator[int]:
    """Генератор последовательности ID вершин от 1 до n."""
    for i in range(1, n + 1):
        yield i


def generate_random_edges(
    vertices: list[int], probability: float = 0.5
) -> Iterator[Tuple[int, int]]:
    """
    Генератор случайных рёбер с использованием filter.
    Возвращает только те пары, для которых выпал успех вероятностью probability.
    """
    pairs = [
        (u, v)
        for idx_u, u in enumerate(vertices)
        for v in vertices[idx_u + 1:]
    ]
    # filter оставляет только пары, где random.random() < probability
    return filter(lambda pair: random.random() < probability, pairs)


def generate_graph_data(n: int = 8, prob: float = 0.5) -> Tuple[list[int], list[Tuple[int, int]]]:
    """
    Функциональная генерация данных графа.
    Возвращает (список вершин, список рёбер).
    """
    # map применяет функцию к каждому элементу генератора (здесь просто тождественная функция)
    vertices = list(map(lambda x: x, vertex_ids_generator(n)))
    edges = list(generate_random_edges(vertices, prob))
    return vertices, edges