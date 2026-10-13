import math
import heapq
from typing import Dict, Tuple, List, Set

def euclidean_distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def run_greedy_search(
    graph: Dict[str, List[Tuple[str, float]]],
    coords: Dict[str, Tuple[float, float]],
    origin: str,
    destination: str,
    max_visits: int
) -> Tuple[int, bool, List[str], str, str]:
    if origin not in graph or destination not in graph:
        return 0, False, [], "O(|V| log |V|)", "O(|V|)"

    h_start = euclidean_distance(coords[origin], coords[destination])
    frontier = [(h_start, origin, [origin])]
    visited: Set[str] = set()
    total_visited = 0

    while frontier and total_visited < max_visits:
        _, current, path = heapq.heappop(frontier)

        if current in visited:
            continue

        visited.add(current)
        total_visited += 1

        if current == destination:
            return total_visited, True, path, f"O({total_visited} log {total_visited})", f"O({len(visited) + len(frontier)})"

        neighbors = graph.get(current, [])
        for neighbor, _ in neighbors:
            if neighbor not in visited:
                h_neighbor = euclidean_distance(coords[neighbor], coords[destination])
                heapq.heappush(frontier, (h_neighbor, neighbor, path + [neighbor]))

    return total_visited, False, [], f"O({total_visited} log {total_visited})", f"O({len(visited) + len(frontier)})"
