"""Módulo 3b — Prueba empírica: TSP exacto O(n!) vs. TSP voraz O(n^2).

* Exacto (fuerza bruta): fija la ciudad 0 y prueba las (n-1)! permutaciones del resto.
  Cada permutación cuesta O(n) en sumar distancias → O(n · n!).
* Voraz (vecino más cercano): desde la ciudad actual va a la ciudad no visitada más cercana.
  n pasos × n candidatos → O(n^2). No garantiza el óptimo.

Las dos funciones están escritas de forma que el auditor AST de ``complejidad.py`` las pueda
analizar (``inspect.getsource``) y así comparar la cota *estática* con la medición *empírica*.
"""

from __future__ import annotations

import inspect
import math
import random
from itertools import permutations

from app.core.metrics import medir
from app.services.complejidad import auditar

MAX_N_EXACTO = 10


def generar_ciudades(n: int, semilla: int) -> list[tuple[float, float]]:
    rng = random.Random(semilla)
    return [(round(rng.uniform(0, 100), 2), round(rng.uniform(0, 100), 2)) for _ in range(n)]


def matriz_distancias(ciudades: list[tuple[float, float]]) -> list[list[float]]:
    return [[math.dist(a, b) for b in ciudades] for a in ciudades]


def tsp_exacto(dist: list[list[float]]) -> tuple[float, list[int], int]:
    n = len(dist)
    mejor_costo = math.inf
    mejor_ruta: tuple[int, ...] = ()
    evaluadas = 0
    for perm in permutations(range(1, n)):
        ruta = (0, *perm, 0)
        costo = 0.0
        for i in range(len(ruta) - 1):
            costo += dist[ruta[i]][ruta[i + 1]]
        evaluadas += 1
        if costo < mejor_costo:
            mejor_costo = costo
            mejor_ruta = ruta
    return mejor_costo, list(mejor_ruta), evaluadas


def tsp_voraz(dist: list[list[float]]) -> tuple[float, list[int], int]:
    n = len(dist)
    ruta = [0]
    pendientes = set(range(1, n))
    costo = 0.0
    comparaciones = 0
    while pendientes:
        actual = ruta[-1]
        siguiente = -1
        mejor = math.inf
        for c in pendientes:
            comparaciones += 1
            if dist[actual][c] < mejor:
                mejor = dist[actual][c]
                siguiente = c
        ruta.append(siguiente)
        pendientes.remove(siguiente)
        costo += mejor
    costo += dist[ruta[-1]][0]
    ruta.append(0)
    return costo, ruta, comparaciones


def auditoria_de_implementaciones() -> dict:
    """Aplica el auditor AST al código fuente real de las dos implementaciones."""
    return {
        "tsp_exacto": auditar(inspect.getsource(tsp_exacto))["complejidad_global"],
        "tsp_voraz": auditar(inspect.getsource(tsp_voraz))["complejidad_global"],
    }


def experimento(n_min: int, n_max: int, semilla: int, repeticiones: int) -> dict:
    filas = []
    for n in range(n_min, n_max + 1):
        dist = matriz_distancias(generar_ciudades(n, semilla + n))
        m_ex = medir(tsp_exacto, dist, repeticiones=repeticiones if n <= 8 else 1)
        m_vo = medir(tsp_voraz, dist, repeticiones=max(repeticiones, 5))
        costo_ex, ruta_ex, evaluadas = m_ex.resultado
        costo_vo, ruta_vo, comparaciones = m_vo.resultado
        filas.append(
            {
                "n": n,
                "exacto": {
                    "costo": round(costo_ex, 3),
                    "ruta": ruta_ex,
                    "operaciones": evaluadas,
                    **m_ex.metricas(),
                },
                "voraz": {
                    "costo": round(costo_vo, 3),
                    "ruta": ruta_vo,
                    "operaciones": comparaciones,
                    **m_vo.metricas(),
                },
                "razon_aproximacion": round(costo_vo / costo_ex, 4) if costo_ex > 0 else 1.0,
                "voraz_es_optimo": math.isclose(costo_vo, costo_ex, rel_tol=1e-9),
            }
        )
    ciudades = generar_ciudades(n_max, semilla + n_max)
    return {
        "filas": filas,
        "ciudades": [{"id": i, "x": x, "y": y} for i, (x, y) in enumerate(ciudades)],
        "auditoria_estatica": auditoria_de_implementaciones(),
        "semilla": semilla,
    }
