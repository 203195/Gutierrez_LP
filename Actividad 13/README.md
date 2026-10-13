# Actividad 13: Implementación de Algoritmos P, NP y con Heurística Voraz

## Bloque de Identificación
* **Nombre de la actividad:** Actividad 13. Implementación de algoritmos P, NP y con Heurística
* **Nombres del estudiante:** Daniel Ricardo Gutiérrez Gorospe
* **Número de cuenta:** 203195
* **Materia:** Lenguajes de Computación
* **Fecha:** Octubre 2026

---

## 1. Descripción General de la Implementación

En esta actividad se ampliaron los servicios web de la API REST desarrollada previamente con **FastAPI** para estudiar la diferencia práctica entre problemas de complejidad Polinómica (P) y No Determinísticos en Tiempo Polinómico (NP), así como aproximaciones mediante heurísticas voraces:

1. **Generación de Grafos Sintéticos Ponderados (`POST /graph/generate`):** Endpoint auxiliar que crea grafos dirigidos o no dirigidos completos/ponderados con pesos aleatorios dentro de un rango configurable.
2. **Algoritmo de Dijkstra (`POST /algorithms/dijkstra` - Complejidad P):** Resuelve el problema del camino mínimo desde un nodo origen a todos los demás (o a un destino) en tiempo polinómico $O((\vert{}V\vert{} + \vert{}E\vert{}) \log \vert{}V\vert{})$ mediante una cola de prioridad (`heapq`).
3. **Algoritmo del Agente Viajero Exacto (`POST /algorithms/tsp/exact` - Complejidad NP-Hard):** Encuentra el ciclo hamiltoniano de menor costo posible evaluando combinaciones mediante fuerza bruta / programación dinámica, demostrando un comportamiento exponencial $O(N^2 \cdot 2^N)$ o factorial $O(N!)$.
4. **Algoritmo del Agente Viajero con Heurística Voraz (`POST /algorithms/tsp/greedy` - Heurística):** Aproxima la solución del problema TSP seleccionando iterativamente el vecino no visitado con la arista de menor peso (Nearest Neighbor), reduciendo la complejidad a $O(N^2)$.

---

## 2. Definición de Endpoints y Esquemas Pydantic

### Endpoints Disponibles
* `POST /graph/generate`: Genera un grafo sintético con $N$ nodos.
* `POST /algorithms/dijkstra`: Ejecuta el algoritmo de Dijkstra.
* `POST /algorithms/tsp/exact`: Ejecuta el algoritmo exacto del TSP (NP-Hard).
* `POST /algorithms/tsp/greedy`: Ejecuta la aproximación heurística del TSP.

### Estructura de Salida JSON Común
Cada endpoint de algoritmo devuelve de manera estandarizada los métricos de desempeño requeridos:
* `execution_time_ms`: Tiempo de ejecución medido en milisegundos ($ms$).
* `memory_used_kb`: Memoria pico consumida durante la ejecución en $KB$ (utilizando `tracemalloc`).
* `visited_nodes_count`: Cantidad total de nodos visitados/procesados.
* `path_cost`: Costo total acumulado del camino o ciclo encontrado.
* `path`: Arreglo ordenado de nodos que componen la ruta.

---

## 3. Código Fuente del Backend (main.py)

```python
import time
import tracemalloc
import itertools
import random
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Evaluador de Algoritmos P, NP y Heurísticos",
    description="Backend para análisis comparativo de Dijkstra, TSP Exacto y TSP Voraz",
    version="1.0.0"
)

# Esquemas Pydantic
class GraphGenerateRequest(BaseModel):
    num_nodes: int = Field(..., ge=2, description="Número de nodos a generar")
    min_weight: float = Field(1.0, ge=0.1)
    max_weight: float = Field(50.0, ge=1.0)
    directed: bool = False

class AlgorithmRequest(BaseModel):
    graph: Dict[str, Dict[str, float]]
    origin: Optional[str] = None
    destination: Optional[str] = None

class AlgorithmResponse(BaseModel):
    execution_time_ms: float
    memory_used_kb: float
    visited_nodes_count: int
    path_cost: float
    path: List[str]

# Endpoint Auxiliar: Generación de Grafos Sintéticos
@app.post("/graph/generate")
def generate_synthetic_graph(req: GraphGenerateRequest):
    nodes = [f"N{i}" for i in range(req.num_nodes)]
    graph = {node: {} for node in nodes}
    
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            u, v = nodes[i], nodes[j]
            w = round(random.uniform(req.min_weight, req.max_weight), 2)
            graph[u][v] = w
            if not req.directed:
                graph[v][u] = w
                
    return {"num_nodes": req.num_nodes, "graph": graph}

# Endpoint 1: Dijkstra (Clase P)
import heapq

@app.post("/algorithms/dijkstra", response_model=AlgorithmResponse)
def run_dijkstra(req: AlgorithmRequest):
    tracemalloc.start()
    start_time = time.perf_counter()
    
    graph = req.graph
    origin = req.origin or list(graph.keys())[0]
    destination = req.destination or list(graph.keys())[-1]
    
    distances = {node: float('inf') for node in graph}
    distances[origin] = 0.0
    predecessors = {node: None for node in graph}
    
    pq = [(0.0, origin)]
    visited_nodes = set()
    
    while pq:
        curr_dist, u = heapq.heappop(pq)
        
        if u in visited_nodes:
            continue
        visited_nodes.add(u)
        
        if u == destination:
            break
            
        for v, weight in graph.get(u, {}).items():
            if v not in visited_nodes:
                new_dist = curr_dist + weight
                if new_dist < distances[v]:
                    distances[v] = new_dist
                    predecessors[v] = u
                    heapq.heappush(pq, (new_dist, v))
                    
    # Reconstrucción de la ruta
    path = []
    curr = destination
    if distances[destination] != float('inf'):
        while curr is not None:
            path.append(curr)
            curr = predecessors[curr]
        path.reverse()
        
    end_time = time.perf_counter()
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    return AlgorithmResponse(
        execution_time_ms=round((end_time - start_time) * 1000, 4),
        memory_used_kb=round(peak_mem / 1024, 4),
        visited_nodes_count=len(visited_nodes),
        path_cost=round(distances[destination], 2) if distances[destination] != float('inf') else -1,
        path=path
    )

# Endpoint 2: TSP Exacto (Clase NP-Hard)
@app.post("/algorithms/tsp/exact", response_model=AlgorithmResponse)
def run_tsp_exact(req: AlgorithmRequest):
    tracemalloc.start()
    start_time = time.perf_counter()
    
    graph = req.graph
    nodes = list(graph.keys())
    n = len(nodes)
    
    if n > 15:
        tracemalloc.stop()
        raise HTTPException(status_code=400, detail="El algoritmo TSP exacto se limita a <= 15 nodos debido a explosión combinatoria.")
        
    start_node = nodes[0]
    other_nodes = nodes[1:]
    
    min_cost = float('inf')
    best_path = []
    visited_counter = 0
    
    for perm in itertools.permutations(other_nodes):
        visited_counter += 1
        current_cost = 0.0
        current_node = start_node
        valid_tour = True
        
        for next_node in perm:
            if next_node in graph[current_node]:
                current_cost += graph[current_node][next_node]
                current_node = next_node
            else:
                valid_tour = False
                break
                
        if valid_tour and start_node in graph[current_node]:
            current_cost += graph[current_node][start_node]
            if current_cost < min_cost:
                min_cost = current_cost
                best_path = [start_node] + list(perm) + [start_node]
                
    end_time = time.perf_counter()
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    return AlgorithmResponse(
        execution_time_ms=round((end_time - start_time) * 1000, 4),
        memory_used_kb=round(peak_mem / 1024, 4),
        visited_nodes_count=n,
        path_cost=round(min_cost, 2),
        path=best_path
    )

# Endpoint 3: TSP Heurística Voraz (Greedy)
@app.post("/algorithms/tsp/greedy", response_model=AlgorithmResponse)
def run_tsp_greedy(req: AlgorithmRequest):
    tracemalloc.start()
    start_time = time.perf_counter()
    
    graph = req.graph
    nodes = list(graph.keys())
    start_node = req.origin or nodes[0]
    
    unvisited = set(nodes)
    unvisited.remove(start_node)
    
    current_node = start_node
    path = [start_node]
    total_cost = 0.0
    visited_count = 1
    
    while unvisited:
        neighbors = graph.get(current_node, {})
        # Buscar el vecino no visitado con menor peso de arista
        next_node = None
        min_edge = float('inf')
        
        for neighbor, weight in neighbors.items():
            if neighbor in unvisited and weight < min_edge:
                min_edge = weight
                next_node = neighbor
                
        if next_node is None:
            break  # No hay más conexiones alcanzables
            
        unvisited.remove(next_node)
        path.append(next_node)
        total_cost += min_edge
        current_node = next_node
        visited_count += 1
        
    # Cerrar el ciclo regresando al nodo inicial
    if start_node in graph.get(current_node, {}):
        total_cost += graph[current_node][start_node]
        path.append(start_node)
        
    end_time = time.perf_counter()
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    return AlgorithmResponse(
        execution_time_ms=round((end_time - start_time) * 1000, 4),
        memory_used_kb=round(peak_mem / 1024, 4),
        visited_nodes_count=visited_count,
        path_cost=round(total_cost, 2),
        path=path
    )
