from fastapi import APIRouter, HTTPException
import math
import heapq
import time
import tracemalloc
import itertools
import random
from app.schemas.retos import (
    GraphSearchRequest,
    GraphGenerateRequest,
    AlgorithmRequest,
)

router = APIRouter()


def distancia_euclidiana(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


@router.post("/search/greedy")
def search_greedy(payload: GraphSearchRequest):
    graph = payload.adj_list
    coords = payload.coords
    origin = payload.origin
    destination = payload.destination
    max_visits = payload.max_visits or math.ceil(len(graph) * 0.8)

    if origin not in graph or destination not in graph:
        raise HTTPException(status_code=400, detail="Origen o destino inválido")

    h_start = distancia_euclidiana(coords[origin], coords[destination])
    frontier = [(h_start, origin, [origin])]
    visited = set()
    total_visited = 0

    while frontier and total_visited < max_visits:
        _, current, path = heapq.heappop(frontier)
        if current in visited:
            continue
        visited.add(current)
        total_visited += 1

        if current == destination:
            return {
                "total_visited_nodes": total_visited,
                "solution_found": True,
                "solution_path": path,
                "time_complexity_tn": f"O({total_visited} log {total_visited})",
                "space_complexity_sn": f"O({len(visited) + len(frontier)})",
            }

        for neighbor, _ in graph.get(current, []):
            if neighbor not in visited:
                h_neigh = distancia_euclidiana(
                    coords[neighbor], coords[destination]
                )
                heapq.heappush(
                    frontier, (h_neigh, neighbor, path + [neighbor])
                )

    return {
        "total_visited_nodes": total_visited,
        "solution_found": False,
        "solution_path": [],
        "time_complexity_tn": f"O({total_visited} log {total_visited})",
        "space_complexity_sn": f"O({len(visited) + len(frontier)})",
    }


@router.post("/search/star")
def search_star(payload: GraphSearchRequest):
    graph = payload.adj_list
    coords = payload.coords
    origin = payload.origin
    destination = payload.destination
    max_visits = payload.max_visits or math.ceil(len(graph) * 0.8)

    if origin not in graph or destination not in graph:
        raise HTTPException(status_code=400, detail="Origen o destino inválido")

    h_start = distancia_euclidiana(coords[origin], coords[destination])
    frontier = [(h_start, 0.0, origin, [origin])]
    g_costs = {origin: 0.0}
    visited = set()
    total_visited = 0

    while frontier and total_visited < max_visits:
        _, g_curr, current, path = heapq.heappop(frontier)
        if current in visited:
            continue
        visited.add(current)
        total_visited += 1

        if current == destination:
            return {
                "total_visited_nodes": total_visited,
                "solution_found": True,
                "solution_path": path,
                "time_complexity_tn": f"O({total_visited} log {total_visited})",
                "space_complexity_sn": f"O({len(visited) + len(frontier)})",
            }

        for neighbor, weight in graph.get(current, []):
            tentative_g = g_curr + weight
            if neighbor not in g_costs or tentative_g < g_costs[neighbor]:
                g_costs[neighbor] = tentative_g
                h_neigh = distancia_euclidiana(
                    coords[neighbor], coords[destination]
                )
                f_neigh = tentative_g + h_neigh
                heapq.heappush(
                    frontier, (f_neigh, tentative_g, neighbor, path + [neighbor])
                )

    return {
        "total_visited_nodes": total_visited,
        "solution_found": False,
        "solution_path": [],
        "time_complexity_tn": f"O({total_visited} log {total_visited})",
        "space_complexity_sn": f"O({len(visited) + len(frontier)})",
    }


@router.post("/tsp/exact")
def tsp_exact(req: AlgorithmRequest):
    tracemalloc.start()
    start_time = time.perf_counter()

    graph = req.graph
    nodes = list(graph.keys())
    n = len(nodes)

    if n > 12:
        tracemalloc.stop()
        raise HTTPException(
            status_code=400, detail="Límite excedido para TSP exacto (N <= 12)"
        )

    start_node = nodes[0]
    other_nodes = nodes[1:]
    min_cost = float("inf")
    best_path = []

    for perm in itertools.permutations(other_nodes):
        current_cost = 0.0
        current_node = start_node
        valid = True

        for next_node in perm:
            if next_node in graph[current_node]:
                current_cost += graph[current_node][next_node]
                current_node = next_node
            else:
                valid = False
                break

        if valid and start_node in graph[current_node]:
            current_cost += graph[current_node][start_node]
            if current_cost < min_cost:
                min_cost = current_cost
                best_path = [start_node] + list(perm) + [start_node]

    end_time = time.perf_counter()
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "execution_time_ms": round((end_time - start_time) * 1000, 4),
        "memory_used_kb": round(peak_mem / 1024, 4),
        "visited_nodes_count": n,
        "path_cost": round(min_cost, 2),
        "path": best_path,
    }
