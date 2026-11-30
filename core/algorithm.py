from abc import ABC, abstractmethod
from core.models import Graph

class BaseCliqueAlgorithm(ABC):
    @abstractmethod
    def find_cliques(self, graph: Graph) -> list[list[int]]:
        """Метод должен возвращать список клик (каждая клика - список ID вершин)."""
        pass

class BronKerboschAlgorithm(BaseCliqueAlgorithm):
    def find_cliques(self, graph: Graph) -> list[list[int]]:
        adj = graph.get_adjacency()
        cliques = []

        def bron_kerbosch(R, P, X):
            if not P and not X:
                if len(R) > 0:
                    cliques.append(list(R))
                return
            
            # Выбираем вершину с максимальным числом связей в P (оптимизация)
            u = max(P | X, key=lambda v: len(adj[v] & P), default=None)
            
            # Множество вершин для перебора
            candidates = P - (adj[u] if u is not None else set())
            
            for v in list(candidates):
                bron_kerbosch(R | {v}, P & adj[v], X & adj[v])
                P.remove(v)
                X.add(v)

        bron_kerbosch(set(), set(adj.keys()), set())
        
        # Сортируем по убыванию размера, чтобы самая большая клика была первой
        cliques.sort(key=len, reverse=True)
        return cliques
