"""Módulo 5 — Algoritmos probabilistas.

Monte Carlo — Miller-Rabin con k rondas
    * Tiempo **acotado** y predecible: O(k · log^3 n).
    * La respuesta **puede estar equivocada**: si dice "compuesto" es seguro; si dice "probable
      primo" puede fallar con probabilidad ≤ 4^(-k) (cota de Rabin).

Las Vegas — Quicksort aleatorizado
    * La respuesta **siempre es correcta** (el arreglo queda ordenado).
    * El **tiempo es aleatorio**: E[T] = O(n log n) sin importar la entrada, porque el pivote
      se elige al azar. El quicksort determinista con pivote fijo cae en O(n^2) con una
      entrada ya ordenada.
"""

from __future__ import annotations

import random
import statistics

from app.core.metrics import medir, medir_tiempo_ms

# Con estas bases Miller-Rabin es determinista y exacto para todo n < 3.3 × 10^24
# (Sorenson y Webster, 2015). Lo usamos como "verdad" para medir el error del Monte Carlo.
BASES_DETERMINISTAS = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
LIMITE_VERDAD = 3_317_044_064_679_887_385_961_981


# --------------------------------------------------------------------------------------
# Miller-Rabin
# --------------------------------------------------------------------------------------
def descomponer(n: int) -> tuple[int, int]:
    """n - 1 = 2^s · d con d impar."""
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    return s, d


def ronda(n: int, a: int, s: int, d: int) -> tuple[bool, list[int]]:
    """Una ronda con base a. Regresa (a_es_testigo_de_composicion, secuencia_x)."""
    x = pow(a, d, n)
    secuencia = [x]
    if x in (1, n - 1):
        return False, secuencia
    for _ in range(s - 1):
        x = pow(x, 2, n)
        secuencia.append(x)
        if x == n - 1:
            return False, secuencia
    return True, secuencia


def _casos_triviales(n: int) -> bool | None:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    return None


def es_primo_verdad(n: int) -> bool:
    trivial = _casos_triviales(n)
    if trivial is not None:
        return trivial
    s, d = descomponer(n)
    for a in BASES_DETERMINISTAS:
        if a % n == 0:
            continue
        if ronda(n, a, s, d)[0]:
            return False
    return True


def miller_rabin(n: int, k: int, rng: random.Random) -> bool:
    trivial = _casos_triviales(n)
    if trivial is not None:
        return trivial
    s, d = descomponer(n)
    for _ in range(k):
        a = rng.randint(2, n - 2)
        if ronda(n, a, s, d)[0]:
            return False
    return True


def miller_rabin_con_traza(n: int, k: int, semilla: int) -> dict:
    rng = random.Random(semilla)
    trivial = _casos_triviales(n)
    verdad = es_primo_verdad(n) if n < LIMITE_VERDAD else None
    if trivial is not None:
        return {
            "n": str(n),
            "k": k,
            "s": 0,
            "d": "0",
            "rondas": [],
            "veredicto": "primo" if trivial else "compuesto",
            "es_primo_real": verdad,
            "correcto": None if verdad is None else (trivial == verdad),
            "cota_error": 0.0,
            "nota": "Caso trivial (n < 4 o n par): no se necesitan rondas.",
        }
    s, d = descomponer(n)
    rondas = []
    veredicto = "probable primo"
    for i in range(1, k + 1):
        a = rng.randint(2, n - 2)
        testigo, secuencia = ronda(n, a, s, d)
        rondas.append(
            {
                "ronda": i,
                "base": str(a),
                "secuencia": [str(x) for x in secuencia[:12]],
                "testigo": testigo,
            }
        )
        if testigo:
            veredicto = "compuesto"
            break
    dijo_primo = veredicto == "probable primo"
    return {
        "n": str(n),
        "k": k,
        "s": s,
        "d": str(d),
        "rondas": rondas,
        "veredicto": veredicto,
        "es_primo_real": verdad,
        "correcto": None if verdad is None else (dijo_primo == verdad),
        "cota_error": 4.0 ** (-k) if dijo_primo else 0.0,
        "nota": (
            "Encontró un testigo: n es compuesto con certeza."
            if not dijo_primo
            else f"Ninguna de las {len(rondas)} bases fue testigo: n es probablemente primo "
            f"(error ≤ 4^-{k})."
        ),
    }


def proporcion_mentirosos(n: int) -> float:
    """Fracción de bases a ∈ [2, n-2] que NO detectan que n es compuesto (solo n pequeño)."""
    s, d = descomponer(n)
    total = n - 3
    mentirosos = sum(1 for a in range(2, n - 1) if not ronda(n, a, s, d)[0])
    return mentirosos / total


def intervalo_wilson(exitos: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalo de confianza del 95 % (Wilson) para una proporción.

    Sirve para la defensa: con pocos ensayos el error empírico puede quedar un poco arriba de
    4^-k por puro ruido de muestreo; lo correcto es ver si la cota cae dentro del intervalo.
    """
    if total == 0:
        return 0.0, 1.0
    p = exitos / total
    den = 1 + z * z / total
    centro = (p + z * z / (2 * total)) / den
    margen = z * ((p * (1 - p) / total + z * z / (4 * total * total)) ** 0.5) / den
    return round(max(0.0, centro - margen), 6), round(min(1.0, centro + margen), 6)


def error_empirico(compuestos: list[int], ks: list[int], ensayos: int, semilla: int) -> list[dict]:
    rng = random.Random(semilla)
    filas = []
    for k in ks:
        fallos = 0
        tiempos = []
        for n in compuestos:
            for _ in range(ensayos):
                dijo_primo, ms = medir_tiempo_ms(miller_rabin, n, k, rng)
                tiempos.append(ms)
                fallos += dijo_primo  # n es compuesto: decir "primo" es un error
        total = len(compuestos) * ensayos
        inferior, superior = intervalo_wilson(fallos, total)
        filas.append(
            {
                "k": k,
                "ensayos": total,
                "errores": fallos,
                "error_empirico": fallos / total,
                "cota_teorica": 4.0 ** (-k),
                "ic95_inferior": inferior,
                "ic95_superior": superior,
                "tiempo_medio_ms": round(statistics.fmean(tiempos), 5),
            }
        )
    return filas


# --------------------------------------------------------------------------------------
# Quicksort (Las Vegas vs. determinista)
# --------------------------------------------------------------------------------------
def quicksort(arr: list[int], rng: random.Random | None) -> tuple[list[int], int]:
    """Quicksort iterativo (pila explícita) con partición de Lomuto.

    rng=None → pivote fijo (último elemento, determinista). Con rng → pivote aleatorio.
    Regresa (arreglo_ordenado, comparaciones).
    """
    a = list(arr)
    comparaciones = 0
    pila = [(0, len(a) - 1)]
    while pila:
        lo, hi = pila.pop()
        if lo >= hi:
            continue
        if rng is not None:
            p = rng.randint(lo, hi)
            a[p], a[hi] = a[hi], a[p]
        pivote = a[hi]
        i = lo
        for j in range(lo, hi):
            comparaciones += 1
            if a[j] < pivote:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        # Se apila primero la parte grande para que la pila no crezca de más.
        if i - lo > hi - i:
            pila.append((lo, i - 1))
            pila.append((i + 1, hi))
        else:
            pila.append((i + 1, hi))
            pila.append((lo, i - 1))
    return a, comparaciones


def las_vegas(n: int, ensayos: int, entrada: str, semilla: int) -> dict:
    rng = random.Random(semilla)
    datos = list(range(n))
    if entrada == "aleatoria":
        rng.shuffle(datos)
    esperado = sorted(datos)

    tiempos, comparaciones, correctos = [], [], 0
    for _ in range(ensayos):
        (ordenado, comps), ms = medir_tiempo_ms(quicksort, datos, rng)
        tiempos.append(ms)
        comparaciones.append(comps)
        correctos += ordenado == esperado

    det = medir(quicksort, datos, None, repeticiones=1)
    ordenado_det, comps_det = det.resultado
    lv_mem = medir(quicksort, datos, random.Random(semilla), repeticiones=1)

    return {
        "n": n,
        "entrada": entrada,
        "ensayos": ensayos,
        "correctos": correctos,
        "porcentaje_correcto": 100.0 * correctos / ensayos,
        "tiempos_ms": [round(t, 4) for t in tiempos],
        "comparaciones": comparaciones,
        "tiempo": _resumen(tiempos),
        "comparaciones_resumen": _resumen(comparaciones),
        "memoria_kb": round(lv_mem.memoria_kb, 3),
        "determinista": {
            "comparaciones": comps_det,
            "correcto": ordenado_det == esperado,
            **det.metricas(),
        },
    }


def _resumen(valores: list[float]) -> dict:
    return {
        "minimo": round(min(valores), 4),
        "maximo": round(max(valores), 4),
        "media": round(statistics.fmean(valores), 4),
        "desviacion": round(statistics.pstdev(valores), 4),
    }
