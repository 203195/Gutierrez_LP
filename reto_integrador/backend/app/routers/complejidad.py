"""Controlador REST del Módulo 3 (complejidad / P vs NP)."""

from fastapi import APIRouter

from app.core.metrics import medir
from app.schemas.comun import ErrorRespuesta
from app.schemas.complejidad import RespuestaAuditoria, RespuestaTSP, SolicitudAuditoria, SolicitudTSP
from app.services import complejidad as svc
from app.services import tsp as svc_tsp

router = APIRouter(prefix="/complejidad", tags=["Módulo 3 · Complejidad y P vs NP"])
ERRORES = {400: {"model": ErrorRespuesta}, 422: {"model": ErrorRespuesta}}


@router.post(
    "/auditar",
    response_model=RespuestaAuditoria,
    summary="Auditoría estática (ast) de bucles anidados y recursión. El código NO se ejecuta.",
    responses=ERRORES,
)
def auditar(sol: SolicitudAuditoria) -> dict:
    m = medir(svc.auditar, sol.codigo, repeticiones=3)
    return {**m.resultado, "metricas": m.metricas()}


@router.post(
    "/tsp",
    response_model=RespuestaTSP,
    summary="Prueba empírica: TSP exacto O(n!) vs. TSP voraz O(n^2)",
    responses=ERRORES,
)
def tsp(sol: SolicitudTSP) -> dict:
    return svc_tsp.experimento(sol.n_min, sol.n_max, sol.semilla, sol.repeticiones)
