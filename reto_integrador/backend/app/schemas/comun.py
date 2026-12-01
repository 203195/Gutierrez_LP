"""Bases comunes de los esquemas Pydantic.

* ``EntradaEstricta``: modo ``strict`` (no hay coerción: "5" NO se acepta como 5),
  ``extra="forbid"`` (campos desconocidos → 422) y recorte de espacios en los textos.
* ``Salida``: también prohíbe campos extra, así FastAPI valida que cada endpoint regrese
  exactamente el contrato documentado (``response_model``).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class EntradaEstricta(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Salida(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Metricas(Salida):
    tiempo_ms: float = Field(description="Mediana del tiempo de ejecución medido con time.perf_counter (ms)")
    memoria_kb: float = Field(description="Memoria pico medida con tracemalloc (KB)")
    repeticiones: int


class ErrorRespuesta(Salida):
    error: str
    detalles: list[dict] = []
