import math
import heapq
from typing import Dict, Tuple, List, Set

def euclidean_distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def run_a_star_search(
    graph: Dict[str, List[Tuple[str, float]]],
    coords: Dict[str, Tuple[float, float]],
    origin: str,
    destination: str,
    max_visits: int
) -> Tuple[int, bool, List[str], str, str]:
    if origin not in graph or destination not in graph:
        return 0, False, [], "O(|E|)", "O(|V|)"

    h_start = euclidean_distance(coords[origin], coords[destination])
    frontier = [(h_start, 0.0, origin, [origin])]
    g_costs: Dict[str, float] = {origin: 0.0}
    visited: Set[str] = set()
    total_visited = 0

    while frontier and total_visited < max_visits:
        f_curr, g_curr, current, path = heapq.heappop(frontier)

        if current in visited:
            continue

        visited.add(current)
        total_visited += 1

        if current == destination:
            return total_visited, True, path, f"O({total_visited} log {total_visited})", f"O({len(visited) + len(frontier)})"

        neighbors = graph.get(current, [])
        for neighbor, weight in neighbors:
            tentative_g = g_curr + weight

            if neighbor not in g_costs or tentative_g < g_costs[neighbor]:
                g_costs[neighbor] = tentative_g
                h_neighbor = euclidean_distance(coords[neighbor], coords[destination])
                f_neighbor = tentative_g + h_neighbor
                heapq.heappush(frontier, (f_neighbor, tentative_g, neighbor, path + [neighbor]))

    return total_visited, False, [], f"O({total_visited} log {total_visited})", f"O({len(visited) + len(frontier)})"
