from __future__ import annotations

from typing import Optional

from pydantic import Field, model_validator

from app.schemas.comun import EntradaEstricta, Metricas, Salida


class SolicitudAuditoria(EntradaEstricta):
    codigo: str = Field(min_length=1, max_length=20_000)


class LineaAuditada(Salida):
    numero: int
    codigo: str
    anidamiento: int
    complejidad: str


class Bucle(Salida):
    linea: int
    tipo: str
    factor: str
    anidamiento: int
    razon: str


class FuncionAuditada(Salida):
    nombre: str
    linea: int
    complejidad: str
    anidamiento_max: int
    recursiva: bool
    llamadas_recursivas: int
    advertencia: Optional[str]


class RespuestaAuditoria(Salida):
    complejidad_global: str
    anidamiento_max: int
    nodos_ast: int
    lineas: list[LineaAuditada]
    bucles: list[Bucle]
    funciones: list[FuncionAuditada]
    metricas: Metricas


class SolicitudTSP(EntradaEstricta):
    n_min: int = Field(default=3, ge=3, le=10)
    n_max: int = Field(default=8, ge=3, le=10, description="El exacto es O(n!): se limita a n ≤ 10")
    semilla: int = Field(default=42, ge=0, le=1_000_000)
    repeticiones: int = Field(default=3, ge=1, le=10)

    @model_validator(mode="after")
    def _rango(self) -> "SolicitudTSP":
        if self.n_min > self.n_max:
            raise ValueError("n_min no puede ser mayor que n_max.")
        return self


class CorridaTSP(Salida):
    costo: float
    ruta: list[int]
    operaciones: int
    tiempo_ms: float
    memoria_kb: float
    repeticiones: int


class FilaTSP(Salida):
    n: int
    exacto: CorridaTSP
    voraz: CorridaTSP
    razon_aproximacion: float
    voraz_es_optimo: bool


class Ciudad(Salida):
    id: int
    x: float
    y: float


class RespuestaTSP(Salida):
    filas: list[FilaTSP]
    ciudades: list[Ciudad]
    auditoria_estatica: dict[str, str]
    semilla: int
