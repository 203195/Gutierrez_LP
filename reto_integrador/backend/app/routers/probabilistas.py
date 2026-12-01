"""Controlador REST del Módulo 5 (algoritmos probabilistas)."""

import time

from fastapi import APIRouter

from app.core.metrics import medir
from app.schemas.comun import ErrorRespuesta
from app.schemas.probabilistas import (
    RespuestaBenchmarkProbabilista,
    RespuestaMillerRabin,
    SolicitudBenchmarkProbabilista,
    SolicitudMillerRabin,
)
from app.services import probabilistas as svc

router = APIRouter(prefix="/probabilistas", tags=["Módulo 5 · Probabilistas"])
ERRORES = {400: {"model": ErrorRespuesta}, 422: {"model": ErrorRespuesta}}


@router.post(
    "/miller-rabin",
    response_model=RespuestaMillerRabin,
    summary="Miller-Rabin (Monte Carlo) con k rondas y traza de cada base",
    responses=ERRORES,
)
def miller_rabin(sol: SolicitudMillerRabin) -> dict:
    m = medir(svc.miller_rabin_con_traza, int(sol.n), sol.k, sol.semilla, repeticiones=3)
    return {**m.resultado, **m.metricas()}


@router.post(
    "/benchmark",
    response_model=RespuestaBenchmarkProbabilista,
    summary="Benchmark en vivo: Miller-Rabin (error vs. k) y Quicksort aleatorizado (tiempo variable)",
    responses=ERRORES,
)
def benchmark(sol: SolicitudBenchmarkProbabilista) -> dict:
    inicio = time.perf_counter()
    monte_carlo = svc.error_empirico(sol.compuestos, sol.ks, sol.ensayos, sol.semilla)
    las_vegas = svc.las_vegas(sol.n_quicksort, sol.ensayos_quicksort, sol.entrada_quicksort, sol.semilla)
    mentirosos = {str(n): round(svc.proporcion_mentirosos(n), 5) for n in sol.compuestos if n <= 50_000}
    return {
        "monte_carlo": monte_carlo,
        "las_vegas": las_vegas,
        "proporcion_mentirosos": mentirosos,
        "tiempo_total_ms": round((time.perf_counter() - inicio) * 1000, 2),
    }
