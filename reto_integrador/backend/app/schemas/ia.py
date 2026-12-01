from __future__ import annotations

import json
from typing import Any, Literal, Optional

from pydantic import Field, field_validator

from app.schemas.comun import EntradaEstricta, Salida

Modulo = Literal["automatas", "grafos", "complejidad", "tsp", "varillas", "miller_rabin", "benchmark_probabilista"]


class SolicitudExplicacion(EntradaEstricta):
    modulo: Modulo
    traza: dict[str, Any] = Field(description="Respuesta JSON determinista de un módulo")
    simular_desconexion: bool = False

    @field_validator("traza")
    @classmethod
    def _tamano(cls, v: dict[str, Any]) -> dict[str, Any]:
        if not v:
            raise ValueError("La traza está vacía: primero ejecuta el módulo.")
        if len(json.dumps(v, ensure_ascii=False)) > 300_000:
            raise ValueError("La traza es demasiado grande (máx. 300 000 caracteres).")
        return v


class RespuestaExplicacion(Salida):
    explicacion: str
    fuente: Literal["llm", "plantilla"]
    proveedor: str
    modelo: Optional[str]
    motivo_respaldo: Optional[str]
    tiempo_ms: float


class SolicitudConexion(EntradaEstricta):
    simular_desconexion: bool


class EstadoIA(Salida):
    proveedor: str
    modelo: Optional[str]
    llm_configurado: bool
    simulando_desconexion: bool
    modo_activo: Literal["llm", "plantilla"]
