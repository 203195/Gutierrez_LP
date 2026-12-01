"""Plantillas deterministas de explicación (mecanismo de respaldo de la capa de IA).

Cada plantilla toma la **misma traza JSON** que se le mandaría al LLM y produce un texto en
español para principiantes usando únicamente los datos de la traza. Como no hay generación
libre, es imposible que "alucine": si la API del LLM falla, el usuario sigue recibiendo una
explicación correcta.
"""

from __future__ import annotations

from typing import Any, Callable


def _n(valor: Any, decimales: int = 3) -> str:
    if isinstance(valor, float):
        return f"{valor:.{decimales}f}".rstrip("0").rstrip(".")
    return str(valor)


def automatas(t: dict) -> str:
    afn, afd = t.get("afn", {}), t.get("afd", {})
    lineas = [
        f"La expresión regular «{t.get('regex')}» se transformó en tres pasos.",
        f"1) Se leyó en notación postfija ({t.get('postfijo')}) para respetar la prioridad de los operadores.",
        f"2) Con la construcción de Thompson se armó un AFN-ε de {len(afn.get('estados', []))} estados "
        f"y {len(afn.get('transiciones', []))} transiciones; las transiciones ε permiten cambiar de estado sin leer nada.",
        f"3) Con la construcción de subconjuntos cada estado del AFD agrupa varios estados del AFN. "
        f"El AFD resultante tiene {len(afd.get('estados', []))} estados y alfabeto {t.get('alfabeto')}.",
    ]
    for c in t.get("cadenas", [])[:6]:
        recorrido = " → ".join([afd.get("inicial", "D0")] + [p["hacia"] or "∅" for p in c.get("traza", [])])
        estado = "ACEPTADA" if c.get("aceptada") else "RECHAZADA"
        lineas.append(f"• «{c.get('cadena') or 'ε'}» fue {estado}: recorrido {recorrido}. {c.get('motivo', '')}")
    return "\n".join(lineas)


def grafos(t: dict) -> str:
    res = t.get("resultados", [])
    lineas = [
        f"Se buscó una ruta de {t.get('origen')} a {t.get('destino')} en un grafo de "
        f"{t.get('num_nodos')} nodos y {t.get('num_aristas')} aristas con cuatro algoritmos."
    ]
    for r in res:
        if r.get("encontrado"):
            lineas.append(
                f"• {r.get('nombre')}: camino {' → '.join(r.get('camino', []))}, costo {_n(r.get('costo'))}, "
                f"{r.get('nodos_expandidos')} nodos expandidos, {_n(r.get('tiempo_ms'), 4)} ms y {_n(r.get('memoria_kb'))} KB."
            )
        else:
            lineas.append(f"• {r.get('nombre')}: no encontró camino.")
    encontrados = [r for r in res if r.get("encontrado")]
    if encontrados:
        barato = min(encontrados, key=lambda r: r["costo"])
        menos = min(encontrados, key=lambda r: r["nodos_expandidos"])
        lineas.append(
            f"El camino más barato lo dio {barato['nombre']} (costo {_n(barato['costo'])}). "
            f"El que menos nodos exploró fue {menos['nombre']} ({menos['nodos_expandidos']})."
        )
    lineas.append(
        "Dijkstra y A* garantizan el costo mínimo; A* usa la distancia en línea recta al destino como "
        "pista para explorar menos. BFS minimiza el número de saltos, no el costo, y DFS solo encuentra algún camino."
    )
    if t.get("heuristica_admisible") is False:
        lineas.append("Ojo: en este grafo la heurística no es admisible, así que A* podría no dar el óptimo.")
    return "\n".join(lineas)


def complejidad(t: dict) -> str:
    lineas = [
        f"El código se analizó sin ejecutarlo: se convirtió en un árbol de sintaxis (AST) con {t.get('nodos_ast')} nodos.",
        f"Complejidad estimada en el peor caso: {t.get('complejidad_global')}. "
        f"El anidamiento máximo de bucles es {t.get('anidamiento_max')}.",
    ]
    for b in t.get("bucles", [])[:8]:
        lineas.append(f"• Línea {b['linea']} ({b['tipo']}, nivel {b['anidamiento']}): factor {b['factor']} porque {b['razon']}.")
    for f in t.get("funciones", []):
        extra = f" {f['advertencia']}" if f.get("advertencia") else ""
        lineas.append(f"• Función {f['nombre']}: {f['complejidad']}.{extra}")
    lineas.append("Regla práctica: cada bucle que depende de n multiplica el trabajo por n; dos anidados dan n^2.")
    return "\n".join(lineas)


def tsp(t: dict) -> str:
    filas = t.get("filas", [])
    if not filas:
        return "No hay filas en el experimento."
    ult = filas[-1]
    aud = t.get("auditoria_estatica", {})
    lineas = [
        "Problema del agente viajero: visitar todas las ciudades una vez y volver al inicio con el menor recorrido.",
        f"El auditor AST clasificó la versión exacta como {aud.get('tsp_exacto')} y la voraz como {aud.get('tsp_voraz')}.",
        f"Con n = {ult['n']} ciudades, el exacto revisó {ult['exacto']['operaciones']} rutas en "
        f"{_n(ult['exacto']['tiempo_ms'], 4)} ms; el voraz hizo {ult['voraz']['operaciones']} comparaciones en "
        f"{_n(ult['voraz']['tiempo_ms'], 4)} ms.",
        f"Costos: exacto {_n(ult['exacto']['costo'])} y voraz {_n(ult['voraz']['costo'])} "
        f"(razón de aproximación {_n(ult['razon_aproximacion'], 4)}).",
    ]
    no_opt = [f["n"] for f in filas if not f.get("voraz_es_optimo")]
    if no_opt:
        lineas.append(f"El voraz NO encontró el óptimo para n = {', '.join(map(str, no_opt))}: es rápido pero no siempre exacto.")
    else:
        lineas.append("En estas instancias el voraz coincidió con el óptimo, pero eso no está garantizado.")
    lineas.append(
        "Esto ilustra P vs NP: verificar una ruta es fácil, pero no se conoce un algoritmo polinomial que "
        "garantice la mejor; por eso se usan heurísticas como la voraz."
    )
    return "\n".join(lineas)


def varillas(t: dict) -> str:
    tab = t.get("tabulacion", {})
    rec = t.get("recursion")
    lineas = [
        f"Varilla de longitud {t.get('longitud')}: el ingreso máximo es {_n(tab.get('ingreso'))} cortándola en "
        f"piezas {tab.get('cortes')}.",
        f"La tabulación resolvió {tab.get('subproblemas')} subproblemas de menor a mayor con "
        f"{tab.get('operaciones')} operaciones ({tab.get('complejidad')}) en {_n(tab.get('tiempo_ms'), 4)} ms.",
        "Para reconstruir los cortes se guarda en cada longitud cuál fue el primer corte óptimo y se va restando.",
    ]
    if rec:
        lineas.append(
            f"La recursión ingenua hizo {rec.get('llamadas')} llamadas ({rec.get('complejidad')}) en "
            f"{_n(rec.get('tiempo_ms'), 4)} ms porque recalcula los mismos subproblemas muchas veces. "
            f"¿Coinciden los resultados? {'Sí' if t.get('coinciden') else 'No'}."
        )
    if t.get("aviso"):
        lineas.append(t["aviso"])
    return "\n".join(lineas)


def miller_rabin(t: dict) -> str:
    lineas = [
        f"Se probó si n = {t.get('n')} es primo con Miller-Rabin usando k = {t.get('k')} rondas.",
        f"Primero se escribe n − 1 = 2^{t.get('s')} · {t.get('d')}.",
    ]
    for r in t.get("rondas", [])[:8]:
        lineas.append(
            f"• Ronda {r['ronda']}: base {r['base']} → "
            + ("es TESTIGO: demuestra que n es compuesto." if r["testigo"] else "no es testigo.")
        )
    lineas.append(f"Veredicto: {t.get('veredicto')}. {t.get('nota', '')}")
    if t.get("es_primo_real") is not None:
        lineas.append(f"Comprobación determinista: n {'sí' if t['es_primo_real'] else 'no'} es primo.")
    lineas.append(
        "Es un algoritmo Monte Carlo: su tiempo es fijo, pero cuando dice «probable primo» puede equivocarse; "
        "cada ronda extra divide la probabilidad de error al menos entre 4."
    )
    return "\n".join(lineas)


def benchmark_probabilista(t: dict) -> str:
    mc = t.get("monte_carlo", [])
    lv = t.get("las_vegas", {})
    lineas = ["Monte Carlo (Miller-Rabin): el tiempo es predecible, la respuesta puede fallar."]
    for f in mc:
        lineas.append(
            f"• k = {f['k']}: falló en {f['errores']} de {f['ensayos']} pruebas "
            f"(error empírico {_n(f['error_empirico'], 4)}; cota teórica {_n(f['cota_teorica'], 4)})."
        )
    if lv:
        tiempo = lv.get("tiempo", {})
        det = lv.get("determinista", {})
        lineas += [
            "Las Vegas (Quicksort aleatorizado): la respuesta siempre es correcta, el tiempo varía.",
            f"• {lv.get('ensayos')} ejecuciones con n = {lv.get('n')} (entrada {lv.get('entrada')}): "
            f"{_n(lv.get('porcentaje_correcto'), 1)}% correctas; tiempo entre {_n(tiempo.get('minimo'), 4)} y "
            f"{_n(tiempo.get('maximo'), 4)} ms (media {_n(tiempo.get('media'), 4)} ms).",
            f"• El quicksort determinista con pivote fijo hizo {det.get('comparaciones')} comparaciones contra una media de "
            f"{_n(lv.get('comparaciones_resumen', {}).get('media'), 1)} del aleatorizado.",
        ]
    return "\n".join(lineas)


PLANTILLAS: dict[str, Callable[[dict], str]] = {
    "automatas": automatas,
    "grafos": grafos,
    "complejidad": complejidad,
    "tsp": tsp,
    "varillas": varillas,
    "miller_rabin": miller_rabin,
    "benchmark_probabilista": benchmark_probabilista,
}


def explicar_con_plantilla(modulo: str, traza: dict) -> str:
    try:
        return PLANTILLAS[modulo](traza)
    except (KeyError, TypeError, ValueError, AttributeError, IndexError):
        claves = ", ".join(list(traza)[:10])
        return (
            f"Resultado del módulo «{modulo}». La traza no tiene el formato esperado, así que solo se "
            f"listan sus campos principales: {claves}."
        )
