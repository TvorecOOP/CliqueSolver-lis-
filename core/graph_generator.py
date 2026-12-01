import random
from typing import Iterator, Tuple

# ===== НАСТРОЙКИ ГЕНЕРАЦИИ ГРАФА =====
DEFAULT_VERTEX_COUNT = 8      # Количество вершин по умолчанию
DEFAULT_EDGE_PROBABILITY = 0.5  # Вероятность появления ребра между двумя вершинами (50%)
# ====================================

def vertex_ids_generator(n: int) -> Iterator[int]:
    """
    Генератор последовательности ID вершин от 1 до n.
    Использует yield для ленивого вычисления (вершины создаются по одной).
    """
    for i in range(1, n + 1):
        yield i

def generate_random_edges(
    vertices: list[int], probability: float = DEFAULT_EDGE_PROBABILITY) -> Iterator[Tuple[int, int]]:
    """
    Генератор случайных рёбер с использованием функции filter.
    Принимает список вершин и возвращает итератор пар (u, v),
    для которых случайное число оказалось меньше заданной вероятности.
    """
    # Составляем все возможные уникальные пары вершин (без повторений, т.е. (1,2), но не (2,1))
    pairs = [
        (u, v)
        for idx_u, u in enumerate(vertices)
        for v in vertices[idx_u + 1:]
    ]
    
    # Встроенная функция filter оставляет только те пары, 
    # для которых условие lambda-функции вернуло True.
    return filter(lambda pair: random.random() < probability, pairs)

def generate_graph_data(
    n: int = DEFAULT_VERTEX_COUNT, 
    prob: float = DEFAULT_EDGE_PROBABILITY) -> Tuple[list[int], list[Tuple[int, int]]]:
    """
    Главная функция генерации данных графа.
    Возвращает кортеж: (список ID вершин, список кортежей с ребрами).
    """
    # map применяет функцию к каждому элементу генератора.
    # Здесь lambda x: x — это тождественная функция, она просто собирает генератор в список.
    vertices = list(map(lambda x: x, vertex_ids_generator(n)))
    
    # Получаем список ребер через генератор с filter
    edges = list(generate_random_edges(vertices, prob))
    
    return vertices, edges