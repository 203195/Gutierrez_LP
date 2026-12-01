from __future__ import annotations

from typing import Optional

from pydantic import Field, field_validator

from app.schemas.comun import EntradaEstricta, Salida

PRECIOS_CLRS = [1.0, 5.0, 8.0, 9.0, 10.0, 17.0, 17.0, 20.0, 24.0, 30.0]


def _validar_precios(v: list[float]) -> list[float]:
    for p in v:
        if p != p or p in (float("inf"), float("-inf")):
            raise ValueError("Los precios deben ser números finitos.")
        if p < 0:
            raise ValueError("Los precios no pueden ser negativos.")
    return v


class SolicitudVarilla(EntradaEstricta):
    precios: list[float] = Field(default_factory=lambda: list(PRECIOS_CLRS), min_length=1, max_length=50)
    longitud: int = Field(default=8, ge=1, le=500)
    comparar_recursion: bool = True

    @field_validator("precios")
    @classmethod
    def _precios(cls, v: list[float]) -> list[float]:
        return _validar_precios(v)


class SolicitudBenchmarkVarilla(EntradaEstricta):
    precios: list[float] = Field(default_factory=lambda: list(PRECIOS_CLRS), min_length=1, max_length=50)
    n_max: int = Field(default=18, ge=2, le=20)

    @field_validator("precios")
    @classmethod
    def _precios(cls, v: list[float]) -> list[float]:
        return _validar_precios(v)


class ResultadoTabulacion(Salida):
    ingreso: float
    cortes: list[int]
    subproblemas: int
    operaciones: int
    complejidad: str
    tiempo_ms: float
    memoria_kb: float
    repeticiones: int


class ResultadoRecursion(Salida):
    ingreso: float
    cortes: list[int]
    llamadas: int
    complejidad: str
    tiempo_ms: float
    memoria_kb: float
    repeticiones: int


class FilaTabla(Salida):
    longitud: int
    ingreso_optimo: float
    primer_corte: int


class RespuestaVarilla(Salida):
    longitud: int
    precios: list[float]
    tabulacion: ResultadoTabulacion
    tabla: list[FilaTabla]
    recursion: Optional[ResultadoRecursion]
    coinciden: Optional[bool]
    aviso: Optional[str]


class FilaBenchmarkVarilla(Salida):
    n: int
    tabulacion_ms: float
    recursion_ms: float
    llamadas_recursion: int
    operaciones_tabulacion: int


class RespuestaBenchmarkVarilla(Salida):
    filas: list[FilaBenchmarkVarilla]
