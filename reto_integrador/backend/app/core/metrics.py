"""Instrumentación de métricas reales de ejecución.

* Tiempo: ``time.perf_counter`` (reloj monotónico de alta resolución) reportado en **ms**.
* Memoria: ``tracemalloc`` (memoria pico asignada por Python) reportada en **KB**.

Decisión de diseño importante: ``tracemalloc`` intercepta cada asignación de memoria y eso
vuelve más lento al código medido. Si se midiera el tiempo con ``tracemalloc`` encendido,
el tiempo saldría inflado. Por eso ``medir`` hace dos fases:

1. Fase de tiempo: ejecuta la función ``repeticiones`` veces **sin** tracemalloc y reporta la
   mediana (más robusta que el promedio ante picos del sistema operativo).
2. Fase de memoria: ejecuta la función una vez más **con** tracemalloc y reporta el pico.

``tracemalloc`` es global al proceso, así que un candado (``Lock``) evita que dos peticiones
concurrentes mezclen sus mediciones.
"""

from __future__ import annotations

import statistics
import threading
import time
import tracemalloc
from dataclasses import dataclass
from typing import Any, Callable

_CANDADO_MEMORIA = threading.Lock()


@dataclass(frozen=True)
class Medicion:
    resultado: Any
    tiempo_ms: float
    memoria_kb: float
    repeticiones: int

    def metricas(self) -> dict:
        return {
            "tiempo_ms": round(self.tiempo_ms, 4),
            "memoria_kb": round(self.memoria_kb, 3),
            "repeticiones": self.repeticiones,
        }


def medir_tiempo_ms(funcion: Callable[..., Any], *args: Any, **kwargs: Any) -> tuple[Any, float]:
    """Ejecuta ``funcion`` una vez y regresa (resultado, milisegundos) con perf_counter."""
    inicio = time.perf_counter()
    resultado = funcion(*args, **kwargs)
    return resultado, (time.perf_counter() - inicio) * 1000.0


def medir_memoria_kb(funcion: Callable[..., Any], *args: Any, **kwargs: Any) -> tuple[Any, float]:
    """Ejecuta ``funcion`` una vez con tracemalloc y regresa (resultado, KB pico)."""
    with _CANDADO_MEMORIA:
        tracemalloc.start()
        try:
            tracemalloc.reset_peak()
            base, _ = tracemalloc.get_traced_memory()
            resultado = funcion(*args, **kwargs)
            _, pico = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
    return resultado, max(0, pico - base) / 1024.0


def medir(
    funcion: Callable[..., Any],
    *args: Any,
    repeticiones: int = 1,
    medir_memoria: bool = True,
    **kwargs: Any,
) -> Medicion:
    """Mide tiempo (mediana de ``repeticiones`` corridas) y memoria pico (corrida aparte)."""
    repeticiones = max(1, int(repeticiones))
    tiempos: list[float] = []
    resultado: Any = None
    for _ in range(repeticiones):
        resultado, ms = medir_tiempo_ms(funcion, *args, **kwargs)
        tiempos.append(ms)

    memoria = 0.0
    if medir_memoria:
        _, memoria = medir_memoria_kb(funcion, *args, **kwargs)

    return Medicion(
        resultado=resultado,
        tiempo_ms=statistics.median(tiempos),
        memoria_kb=memoria,
        repeticiones=repeticiones,
    )
