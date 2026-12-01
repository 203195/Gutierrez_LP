"""Controlador REST de la capa de explicabilidad asistida por IA."""

from fastapi import APIRouter

from app.schemas.comun import ErrorRespuesta
from app.schemas.ia import EstadoIA, RespuestaExplicacion, SolicitudConexion, SolicitudExplicacion
from app.services import explicador as svc

router = APIRouter(prefix="/ia", tags=["Explicabilidad IA"])


@router.get("/estado", response_model=EstadoIA, summary="Proveedor LLM configurado y modo activo")
def estado() -> dict:
    return svc.estado()


@router.post(
    "/conexion",
    response_model=EstadoIA,
    summary="Simula (o restablece) la desconexión del LLM para demostrar el fallback",
)
def fijar_conexion(sol: SolicitudConexion) -> dict:
    svc.ESTADO.fijar(sol.simular_desconexion)
    return svc.estado()


@router.post(
    "/explicar",
    response_model=RespuestaExplicacion,
    summary="Traduce una traza JSON determinista a una explicación para principiantes",
    responses={422: {"model": ErrorRespuesta}},
)
def explicar(sol: SolicitudExplicacion) -> dict:
    return svc.explicar(sol.modulo, sol.traza, sol.simular_desconexion)
