from __future__ import annotations

from typing import Optional

from pydantic import Field, field_validator

from app.schemas.comun import EntradaEstricta, Metricas, Salida

_CARACTERES_PROHIBIDOS = set("<>{}[]\"'`;")


class SolicitudRegex(EntradaEstricta):
    regex: str = Field(min_length=1, max_length=60, examples=["(a|b)*abb"])
    cadenas: list[str] = Field(default_factory=list, max_length=30, examples=[["abb", "aabb", "ab", "ε"]])

    @field_validator("regex")
    @classmethod
    def _sanitizar_regex(cls, v: str) -> str:
        malos = sorted(set(v) & _CARACTERES_PROHIBIDOS)
        if malos:
            raise ValueError(f"La expresión contiene caracteres no permitidos: {' '.join(malos)}")
        if any(not c.isprintable() for c in v):
            raise ValueError("La expresión contiene caracteres de control no imprimibles.")
        return v

    @field_validator("cadenas")
    @classmethod
    def _sanitizar_cadenas(cls, v: list[str]) -> list[str]:
        for c in v:
            if len(c) > 80:
                raise ValueError("Cada cadena debe tener como máximo 80 caracteres.")
            if any(not ch.isprintable() for ch in c):
                raise ValueError("Las cadenas no pueden contener caracteres de control.")
        return v


class Transicion(Salida):
    origen: str
    simbolo: str
    destino: str


class AFNSalida(Salida):
    estados: list[str]
    inicial: str
    finales: list[str]
    transiciones: list[Transicion]


class EstadoAFD(Salida):
    id: str
    conjunto_afn: list[str]
    es_final: bool


class AFDSalida(Salida):
    estados: list[EstadoAFD]
    inicial: str
    finales: list[str]
    transiciones: list[Transicion]


class PasoTraza(Salida):
    paso: int
    desde: str
    simbolo: str
    hacia: Optional[str]
    conjunto_afn: list[str]


class ResultadoCadena(Salida):
    cadena: str
    aceptada: bool
    estado_final: Optional[str]
    motivo: str
    traza: list[PasoTraza]


class RespuestaRegex(Salida):
    regex: str
    postfijo: str
    alfabeto: list[str]
    afn: AFNSalida
    afd: AFDSalida
    cadenas: list[ResultadoCadena]
    metricas: Metricas
