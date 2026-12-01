"""Módulo 2 — Grafos: comparación de A*, Dijkstra, BFS y DFS.

Cada algoritmo regresa el camino, su costo real (suma de pesos), los nodos expandidos y el
orden de visita (para animarlo en la interfaz). El router mide tiempo y memoria de cada uno.

Notas para la defensa:
* BFS minimiza el número de **aristas**, no el costo: puede dar un camino más caro.
* DFS no garantiza optimalidad; encuentra *un* camino.
* Dijkstra y A* son óptimos con pesos no negativos; A* además necesita una heurística
  admisible (nunca sobreestima). Aquí h(n) = distancia euclidiana al destino, que es admisible
  si ningún peso es menor que la distancia en línea recta entre sus extremos. El servicio lo
  verifica y lo reporta en ``heuristica_admisible``.
"""

from __future__ import annotations

import heapq
import math
import random
from collections import deque

from app.core.errors import ErrorDominio

Grafo = dict[str, list[tuple[str, float]]]
Coordenadas = dict[str, tuple[float, float]]


def construir_grafo(nodos: list[dict], aristas: list[dict], dirigido: bool) -> tuple[Grafo, Coordenadas]:
    coords: Coordenadas = {}
    for n in nodos:
        if n["id"] in coords:
            raise ErrorDominio(f"El nodo '{n['id']}' está repetido.")
        coords[n["id"]] = (n["x"], n["y"])
    grafo: Grafo = {nid: [] for nid in coords}
    for a in aristas:
        o, d, w = a["origen"], a["destino"], a["peso"]
        for extremo in (o, d):
            if extremo not in coords:
                raise ErrorDominio(f"La arista {o}→{d} usa el nodo '{extremo}', que no existe.")
        if o == d:
            raise ErrorDominio(f"La arista {o}→{d} es un lazo; no está permitido.")
        grafo[o].append((d, w))
        if not dirigido:
            grafo[d].append((o, w))
    for nid in grafo:  # orden determinista de vecinos
        grafo[nid].sort()
    return grafo, coords


def euclidiana(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def heuristica_es_admisible(grafo: Grafo, coords: Coordenadas) -> bool:
    return all(w + 1e-9 >= euclidiana(coords[u], coords[v]) for u in grafo for v, w in grafo[u])


def _reconstruir(padres: dict[str, str | None], destino: str) -> list[str]:
    camino = []
    actual: str | None = destino
    while actual is not None:
        camino.append(actual)
        actual = padres[actual]
    return camino[::-1]


def costo_camino(grafo: Grafo, camino: list[str]) -> float:
    total = 0.0
    for u, v in zip(camino, camino[1:]):
        total += min(w for x, w in grafo[u] if x == v)
    return total


def _resultado(grafo: Grafo, padres, destino, orden, encontrado) -> dict:
    camino = _reconstruir(padres, destino) if encontrado else []
    return {
        "encontrado": encontrado,
        "camino": camino,
        "costo": round(costo_camino(grafo, camino), 4) if encontrado else None,
        "aristas_en_camino": max(0, len(camino) - 1),
        "nodos_expandidos": len(orden),
        "orden_visita": orden,
    }


def bfs(grafo: Grafo, coords: Coordenadas, origen: str, destino: str) -> dict:
    padres: dict[str, str | None] = {origen: None}
    cola = deque([origen])
    orden: list[str] = []
    while cola:
        u = cola.popleft()
        orden.append(u)
        if u == destino:
            return _resultado(grafo, padres, destino, orden, True)
        for v, _ in grafo[u]:
            if v not in padres:
                padres[v] = u
                cola.append(v)
    return _resultado(grafo, padres, destino, orden, False)


def dfs(grafo: Grafo, coords: Coordenadas, origen: str, destino: str) -> dict:
    padres: dict[str, str | None] = {origen: None}
    pila = [origen]
    visitados: set[str] = set()
    orden: list[str] = []
    while pila:
        u = pila.pop()
        if u in visitados:
            continue
        visitados.add(u)
        orden.append(u)
        if u == destino:
            return _resultado(grafo, padres, destino, orden, True)
        for v, _ in reversed(grafo[u]):  # reversed → se explora en orden alfabético
            if v not in visitados:
                padres[v] = u
                pila.append(v)
    return _resultado(grafo, padres, destino, orden, False)


def dijkstra(grafo: Grafo, coords: Coordenadas, origen: str, destino: str) -> dict:
    dist = {origen: 0.0}
    padres: dict[str, str | None] = {origen: None}
    heap = [(0.0, origen)]
    cerrados: set[str] = set()
    orden: list[str] = []
    while heap:
        g, u = heapq.heappop(heap)
        if u in cerrados:
            continue
        cerrados.add(u)
        orden.append(u)
        if u == destino:
            return _resultado(grafo, padres, destino, orden, True)
        for v, w in grafo[u]:
            nueva = g + w
            if v not in cerrados and nueva < dist.get(v, math.inf):
                dist[v] = nueva
                padres[v] = u
                heapq.heappush(heap, (nueva, v))
    return _resultado(grafo, padres, destino, orden, False)


def a_estrella(grafo: Grafo, coords: Coordenadas, origen: str, destino: str) -> dict:
    meta = coords[destino]
    g = {origen: 0.0}
    padres: dict[str, str | None] = {origen: None}
    heap = [(euclidiana(coords[origen], meta), 0.0, origen)]
    cerrados: set[str] = set()
    orden: list[str] = []
    while heap:
        _, g_u, u = heapq.heappop(heap)
        if u in cerrados:
            continue
        cerrados.add(u)
        orden.append(u)
        if u == destino:
            return _resultado(grafo, padres, destino, orden, True)
        for v, w in grafo[u]:
            nueva = g_u + w
            if v not in cerrados and nueva < g.get(v, math.inf):
                g[v] = nueva
                padres[v] = u
                heapq.heappush(heap, (nueva + euclidiana(coords[v], meta), nueva, v))
    return _resultado(grafo, padres, destino, orden, False)


ALGORITMOS = {
    "a_estrella": (a_estrella, "A*", "O((V + E) log V) con buena heurística expande menos nodos"),
    "dijkstra": (dijkstra, "Dijkstra", "O((V + E) log V)"),
    "bfs": (bfs, "BFS", "O(V + E)"),
    "dfs": (dfs, "DFS", "O(V + E)"),
}


def generar_aleatorio(n: int, semilla: int, vecinos: int = 3) -> dict:
    """Grafo geométrico conexo: cada nodo se une a sus k vecinos más cercanos.

    Peso = distancia euclidiana × factor en [1.0, 1.6] (≥ distancia, así A* es admisible).
    """
    rng = random.Random(semilla)
    ids = [chr(ord("A") + i) if n <= 26 else f"N{i}" for i in range(n)]
    puntos: dict[str, tuple[float, float]] = {}
    while len(puntos) < n:
        p = (round(rng.uniform(5, 95), 1), round(rng.uniform(5, 95), 1))
        if all(euclidiana(p, q) >= 9 for q in puntos.values()):
            puntos[ids[len(puntos)]] = p

    pares: set[tuple[str, str]] = set()
    for u in ids:
        cercanos = sorted((euclidiana(puntos[u], puntos[v]), v) for v in ids if v != u)[:vecinos]
        for _, v in cercanos:
            pares.add(tuple(sorted((u, v))))

    # Unir componentes desconectadas (union-find) para garantizar conectividad.
    padre = {u: u for u in ids}

    def raiz(x: str) -> str:
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x

    for u, v in pares:
        padre[raiz(u)] = raiz(v)
    while len({raiz(u) for u in ids}) > 1:
        comp = raiz(ids[0])
        dentro = [u for u in ids if raiz(u) == comp]
        fuera = [u for u in ids if raiz(u) != comp]
        _, u, v = min((euclidiana(puntos[a], puntos[b]), a, b) for a in dentro for b in fuera)
        pares.add(tuple(sorted((u, v))))
        padre[raiz(u)] = raiz(v)

    aristas = [
        {"origen": u, "destino": v, "peso": round(euclidiana(puntos[u], puntos[v]) * rng.uniform(1.0, 1.6) + 0.05, 1)}
        for u, v in sorted(pares)
    ]
    return {
        "nodos": [{"id": i, "x": puntos[i][0], "y": puntos[i][1]} for i in ids],
        "aristas": aristas,
        "dirigido": False,
        "origen": ids[0],
        "destino": max(ids, key=lambda v: euclidiana(puntos[ids[0]], puntos[v])),
    }
