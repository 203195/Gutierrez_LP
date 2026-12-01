"""Controlador REST del Módulo 4 (corte de varillas)."""

from fastapi import APIRouter

from app.schemas.comun import ErrorRespuesta
from app.schemas.varillas import (
    RespuestaBenchmarkVarilla,
    RespuestaVarilla,
    SolicitudBenchmarkVarilla,
    SolicitudVarilla,
)
from app.services import varillas as svc

router = APIRouter(prefix="/varillas", tags=["Módulo 4 · Corte de varillas"])
ERRORES = {400: {"model": ErrorRespuesta}, 422: {"model": ErrorRespuesta}}


@router.post(
    "/resolver",
    response_model=RespuestaVarilla,
    summary="Tabulación O(n^2) con reconstrucción de cortes vs. recursión ingenua O(2^n)",
    responses=ERRORES,
)
def resolver(sol: SolicitudVarilla) -> dict:
    return svc.resolver(sol.precios, sol.longitud, sol.comparar_recursion)


@router.post(
    "/benchmark",
    response_model=RespuestaBenchmarkVarilla,
    summary="Tiempo de ambos enfoques para n = 1..n_max",
    responses=ERRORES,
)
def benchmark(sol: SolicitudBenchmarkVarilla) -> dict:
    return svc.benchmark(sol.precios, sol.n_max)
