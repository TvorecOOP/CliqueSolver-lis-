from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from core.algorithm import BronKerboschAlgorithm
from core.models import Graph
from exceptions import EmptyGraphError, GraphError

app = FastAPI(title="CliqueSolver API")
algorithm = BronKerboschAlgorithm()


class EdgeIn(BaseModel):
    u: int
    v: int


class GraphIn(BaseModel):
    vertices: list[int] = []
    edges: list[EdgeIn] = []


@app.post("/api/find-clique")
def find_clique(payload: GraphIn):
    graph = Graph()

    try:
        for v_id in payload.vertices:
            graph.add_vertex(v_id)

        for edge in payload.edges:
            graph.add_edge(edge.u, edge.v)

        if not graph.vertices:
            return {"max_clique": []}

        cliques = algorithm.find_cliques(graph)
        max_clique = cliques[0] if cliques else []
        return {"max_clique": max_clique}

    except EmptyGraphError:
        return {"max_clique": []}
    except GraphError as e:
        raise HTTPException(status_code=400, detail=str(e))