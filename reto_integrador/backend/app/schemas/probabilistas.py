from __future__ import annotations

from typing import Literal, Optional

from pydantic import Field, field_validator, model_validator

from app.schemas.comun import EntradaEstricta, Salida

# n se recibe como TEXTO de dígitos: JavaScript pierde precisión con enteros > 2^53.
NumeroGrande = Field(min_length=1, max_length=40, pattern=r"^[0-9]+$")


class SolicitudMillerRabin(EntradaEstricta):
    n: str = NumeroGrande
    k: int = Field(default=5, ge=1, le=64)
    semilla: int = Field(default=2026, ge=0, le=1_000_000)

    @field_validator("n")
    @classmethod
    def _rango(cls, v: str) -> str:
        if int(v) < 2:
            raise ValueError("n debe ser un entero mayor o igual que 2.")
        return str(int(v))  # normaliza ceros a la izquierda


class RondaMR(Salida):
    ronda: int
    base: str
    secuencia: list[str]
    testigo: bool


class RespuestaMillerRabin(Salida):
    n: str
    k: int
    s: int
    d: str
    rondas: list[RondaMR]
    veredicto: Literal["primo", "compuesto", "probable primo"]
    es_primo_real: Optional[bool]
    correcto: Optional[bool]
    cota_error: float
    nota: str
    tiempo_ms: float
    memoria_kb: float
    repeticiones: int


class SolicitudBenchmarkProbabilista(EntradaEstricta):
    compuestos: list[int] = Field(default_factory=lambda: [91, 703, 1891, 8911, 12403], min_length=1, max_length=10)
    ks: list[int] = Field(default_factory=lambda: [1, 2, 3, 4, 5, 6], min_length=1, max_length=12)
    ensayos: int = Field(default=400, ge=10, le=3000)
    n_quicksort: int = Field(default=2000, ge=10, le=20_000)
    ensayos_quicksort: int = Field(default=60, ge=5, le=300)
    entrada_quicksort: Literal["ordenada", "aleatoria"] = "ordenada"
    semilla: int = Field(default=2026, ge=0, le=1_000_000)

    @field_validator("compuestos")
    @classmethod
    def _compuestos_impares(cls, v: list[int]) -> list[int]:
        from app.services.probabilistas import es_primo_verdad

        for n in v:
            if n < 9 or n > 10**12 or n % 2 == 0:
                raise ValueError(f"{n}: usa compuestos impares entre 9 y 10^12.")
            if es_primo_verdad(n):
                raise ValueError(f"{n} es primo; para medir el error se necesitan números compuestos.")
        return v

    @field_validator("ks")
    @classmethod
    def _ks(cls, v: list[int]) -> list[int]:
        if any(k < 1 or k > 30 for k in v):
            raise ValueError("Cada k debe estar entre 1 y 30.")
        return sorted(set(v))

    @model_validator(mode="after")
    def _presupuesto(self) -> "SolicitudBenchmarkProbabilista":
        if len(self.compuestos) * len(self.ks) * self.ensayos > 200_000:
            raise ValueError("Demasiadas pruebas de Miller-Rabin (compuestos × ks × ensayos > 200 000).")
        if self.entrada_quicksort == "ordenada" and self.n_quicksort > 5000:
            raise ValueError("Con entrada ordenada el quicksort determinista es O(n^2): usa n_quicksort ≤ 5000.")
        if self.n_quicksort * self.ensayos_quicksort > 1_500_000:
            raise ValueError("n_quicksort × ensayos_quicksort no debe superar 1 500 000.")
        return self


class FilaMonteCarlo(Salida):
    k: int
    ensayos: int
    errores: int
    error_empirico: float
    cota_teorica: float
    ic95_inferior: float
    ic95_superior: float
    tiempo_medio_ms: float


class Resumen(Salida):
    minimo: float
    maximo: float
    media: float
    desviacion: float


class Determinista(Salida):
    comparaciones: int
    correcto: bool
    tiempo_ms: float
    memoria_kb: float
    repeticiones: int


class ResultadoLasVegas(Salida):
    n: int
    entrada: str
    ensayos: int
    correctos: int
    porcentaje_correcto: float
    tiempos_ms: list[float]
    comparaciones: list[int]
    tiempo: Resumen
    comparaciones_resumen: Resumen
    memoria_kb: float
    determinista: Determinista


class RespuestaBenchmarkProbabilista(Salida):
    monte_carlo: list[FilaMonteCarlo]
    las_vegas: ResultadoLasVegas
    proporcion_mentirosos: dict[str, float]
    tiempo_total_ms: float
