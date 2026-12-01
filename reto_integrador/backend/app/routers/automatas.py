"""Controlador REST del Módulo 1. Solo traduce HTTP ⇄ servicio; no contiene lógica algorítmica."""

from fastapi import APIRouter

from app.core.metrics import medir
from app.schemas.automatas import RespuestaRegex, SolicitudRegex
from app.schemas.comun import ErrorRespuesta
from app.services import automatas as svc

router = APIRouter(prefix="/automatas", tags=["Módulo 1 · Autómatas"])


@router.post(
    "/regex",
    response_model=RespuestaRegex,
    summary="Regex → AFN-ε (Thompson) → AFD (subconjuntos) + prueba de cadenas con traza",
    responses={400: {"model": ErrorRespuesta}, 422: {"model": ErrorRespuesta}},
)
def convertir_regex(sol: SolicitudRegex) -> dict:
    m = medir(svc.construir, sol.regex, repeticiones=5)
    postfijo, afn, afd = m.resultado
    return {**svc.serializar(sol.regex, postfijo, afn, afd, sol.cadenas), "metricas": m.metricas()}
