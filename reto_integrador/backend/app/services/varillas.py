"""Módulo 4 — Corte de varillas (Rod Cutting).

Problema: una varilla de longitud n y una tabla de precios p[i] para piezas de longitud i.
¿Cómo cortarla para maximizar el ingreso?

* Recursión ingenua: r(n) = max_{1≤i≤n} (p[i] + r(n - i)). Recalcula los mismos subproblemas
  una y otra vez → 2^(n-1) llamadas → O(2^n).
* Tabulación (programación dinámica bottom-up): calcula r[0], r[1], ..., r[n] una sola vez,
  cada r[j] revisa j opciones → 1 + 2 + ... + n = O(n^2). Guarda en s[j] el primer corte
  óptimo para **reconstruir** la solución exacta.
"""

from __future__ import annotations

from app.core.errors import ErrorDominio
from app.core.metrics import medir

MAX_N_RECURSIVO = 20


def tabulacion(precios: list[float], n: int) -> dict:
    m = len(precios)
    r = [0.0] * (n + 1)
    s = [0] * (n + 1)
    for j in range(1, n + 1):
        mejor = -1.0
        for i in range(1, min(j, m) + 1):
            candidato = precios[i - 1] + r[j - i]
            if candidato > mejor:
                mejor = candidato
                s[j] = i
        r[j] = mejor
    cortes = []
    restante = n
    while restante > 0:
        cortes.append(s[restante])
        restante -= s[restante]
    return {"ingreso": r[n], "cortes": cortes, "r": r, "s": s}


def recursion_ingenua(precios: list[float], n: int) -> dict:
    m = len(precios)
    llamadas = 0

    def r(k: int) -> tuple[float, list[int]]:
        nonlocal llamadas
        llamadas += 1
        if k == 0:
            return 0.0, []
        mejor, mejores_cortes = -1.0, []
        for i in range(1, min(k, m) + 1):
            valor, cortes = r(k - i)
            if precios[i - 1] + valor > mejor:
                mejor, mejores_cortes = precios[i - 1] + valor, [i, *cortes]
        return mejor, mejores_cortes

    ingreso, cortes = r(n)
    return {"ingreso": ingreso, "cortes": cortes, "llamadas": llamadas}


def resolver(precios: list[float], n: int, comparar_recursion: bool) -> dict:
    m_tab = medir(tabulacion, precios, n, repeticiones=5)
    tab = m_tab.resultado
    tabla = [
        {"longitud": j, "ingreso_optimo": round(tab["r"][j], 4), "primer_corte": tab["s"][j]}
        for j in range(n + 1)
    ]
    respuesta = {
        "longitud": n,
        "precios": precios,
        "tabulacion": {
            "ingreso": round(tab["ingreso"], 4),
            "cortes": tab["cortes"],
            "subproblemas": n + 1,
            "operaciones": sum(min(j, len(precios)) for j in range(1, n + 1)),
            "complejidad": "O(n^2)",
            **m_tab.metricas(),
        },
        "tabla": tabla,
        "recursion": None,
        "coinciden": None,
        "aviso": None,
    }
    if comparar_recursion:
        if n > MAX_N_RECURSIVO:
            respuesta["aviso"] = (
                f"La recursión ingenua se omitió: con n = {n} haría del orden de 2^{n - 1} llamadas. "
                f"Límite para la demostración: n ≤ {MAX_N_RECURSIVO}."
            )
        else:
            m_rec = medir(recursion_ingenua, precios, n, repeticiones=1)
            rec = m_rec.resultado
            respuesta["recursion"] = {
                "ingreso": round(rec["ingreso"], 4),
                "cortes": rec["cortes"],
                "llamadas": rec["llamadas"],
                "complejidad": "O(2^n)",
                **m_rec.metricas(),
            }
            respuesta["coinciden"] = abs(rec["ingreso"] - tab["ingreso"]) < 1e-9
    return respuesta


def benchmark(precios: list[float], n_max: int) -> dict:
    if n_max > MAX_N_RECURSIVO:
        raise ErrorDominio(f"Para el benchmark n_max debe ser ≤ {MAX_N_RECURSIVO}.")
    filas = []
    for n in range(1, n_max + 1):
        m_tab = medir(tabulacion, precios, n, repeticiones=5, medir_memoria=False)
        m_rec = medir(recursion_ingenua, precios, n, repeticiones=1, medir_memoria=False)
        filas.append(
            {
                "n": n,
                "tabulacion_ms": round(m_tab.tiempo_ms, 4),
                "recursion_ms": round(m_rec.tiempo_ms, 4),
                "llamadas_recursion": m_rec.resultado["llamadas"],
                "operaciones_tabulacion": sum(min(j, len(precios)) for j in range(1, n + 1)),
            }
        )
    return {"filas": filas}
