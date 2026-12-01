"""Controlador REST del Módulo 2 (grafos)."""

from fastapi import APIRouter

from app.core.metrics import medir
from app.schemas.comun import ErrorRespuesta
from app.schemas.grafos import GrafoGenerado, RespuestaGrafo, SolicitudGrafo, SolicitudGrafoAleatorio
from app.services import grafos as svc

router = APIRouter(prefix="/grafos", tags=["Módulo 2 · Grafos"])
ERRORES = {400: {"model": ErrorRespuesta}, 422: {"model": ErrorRespuesta}}


@router.post("/aleatorio", response_model=GrafoGenerado, summary="Genera un grafo geométrico conexo", responses=ERRORES)
def grafo_aleatorio(sol: SolicitudGrafoAleatorio) -> dict:
    return svc.generar_aleatorio(sol.n, sol.semilla)


@router.post(
    "/comparar",
    response_model=RespuestaGrafo,
    summary="Compara A*, Dijkstra, BFS y DFS (camino, costo, nodos expandidos, ms y KB)",
    responses=ERRORES,
)
def comparar(sol: SolicitudGrafo) -> dict:
    grafo, coords = svc.construir_grafo(
        [n.model_dump() for n in sol.nodos], [a.model_dump() for a in sol.aristas], sol.dirigido
    )
    resultados = []
    for clave in sol.algoritmos:
        funcion, nombre, complejidad = svc.ALGORITMOS[clave]
        m = medir(funcion, grafo, coords, sol.origen, sol.destino, repeticiones=7)
        resultados.append({"algoritmo": clave, "nombre": nombre, "complejidad": complejidad, **m.resultado, **m.metricas()})

    # Costo óptimo de referencia (Dijkstra) para marcar qué algoritmos fueron óptimos.
    referencia = svc.dijkstra(grafo, coords, sol.origen, sol.destino)
    optimo = referencia["costo"]
    for r in resultados:
        r["es_optimo"] = None if optimo is None or r["costo"] is None else abs(r["costo"] - optimo) < 1e-6

    return {
        "origen": sol.origen,
        "destino": sol.destino,
        "num_nodos": len(grafo),
        "num_aristas": len(sol.aristas),
        "heuristica_admisible": svc.heuristica_es_admisible(grafo, coords),
        "costo_optimo": optimo,
        "resultados": resultados,
    }
