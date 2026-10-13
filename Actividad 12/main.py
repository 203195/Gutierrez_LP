import math
from fastapi import FastAPI, HTTPException
from schemas import GraphSearchRequest, SearchResponse
from greedy_search import run_greedy_search
from star_search import run_a_star_search

app = FastAPI(
    title="Servicio de Búsqueda Informada",
    description="API Backend en FastAPI para evaluación de Greedy Best-First Search y A*",
    version="1.0.0"
)

def obtener_limite_visitas(req: GraphSearchRequest) -> int:
    total_nodos = len(req.adj_list)
    if total_nodos == 0:
        raise HTTPException(status_code=400, detail="El grafo no puede estar vacío.")
    if req.max_visits is not None:
        return req.max_visits
    return math.ceil(total_nodos * 0.8)

@app.post("/search/greedy", response_model=SearchResponse)
def search_greedy(payload: GraphSearchRequest):
    try:
        max_visits = obtener_limite_visitas(payload)
        visited, found, path, tn, sn = run_greedy_search(
            graph=payload.adj_list,
            coords=payload.coords,
            origin=payload.origin,
            destination=payload.destination,
            max_visits=max_visits
        )
        return SearchResponse(
            total_visited_nodes=visited,
            solution_found=found,
            solution_path=path,
            time_complexity_tn=tn,
            space_complexity_sn=sn
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/search/star", response_model=SearchResponse)
def search_star(payload: GraphSearchRequest):
    try:
        max_visits = obtener_limite_visitas(payload)
        visited, found, path, tn, sn = run_a_star_search(
            graph=payload.adj_list,
            coords=payload.coords,
            origin=payload.origin,
            destination=payload.destination,
            max_visits=max_visits
        )
        return SearchResponse(
            total_visited_nodes=visited,
            solution_found=found,
            solution_path=path,
            time_complexity_tn=tn,
            space_complexity_sn=sn
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
