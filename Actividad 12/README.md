# Actividad 12: Algoritmos de búsqueda informada (heurísticos)

## Bloque de Identificación
* **Nombre de la actividad:** Actividad 12. Algoritmos de búsqueda informada (heurísticos)
* **Nombre del estudiante:** Daniel Ricardo Gutiérrez Gorospe
* **Número de cuenta:** 203195
* **Materia:** Lenguajes de Computación
* **Fecha:** Octubre 2026

---

## 1. Descripción General

En este proyecto se implementó una arquitectura Backend con **FastAPI** para la ejecución y evaluación comparativa de algoritmos de búsqueda informada sobre grafos dirigidos con pesos y coordenadas cartesianas:

1. **Greedy Best-First Search (Búsqueda Voraz):** Utiliza únicamente la función heurística $h(n)$ (distancia euclidiana cartesiana al nodo destino) como criterio de selección.
2. **A\* Search (Búsqueda Estrella):** Combina el costo real recorrido $g(n)$ con la estimación heurística admisible $h(n)$ mediante la función de evaluación $f(n) = g(n) + h(n)$.

---

## 2. Definición de Endpoints y Esquema Pydantic

### Endpoints Disponibles
* `POST /search/greedy`
* `POST /search/star`

### Estructura del JSON de Salida
* `total_visited_nodes`: Cantidad total de nodos explorados.
* `solution_found`: Boleano (`True`/`False`) que indica si se llegó al destino.
* `solution_path`: Lista de nodos que conforman la ruta encontrada.
* `time_complexity_tn`: Expresión Big-O para el tiempo computacional $T(n)$.
* `space_complexity_sn`: Expresión Big-O para el espacio consumido $S(n)$.

---

## 3. Pruebas y Resultados Empíricos

Se realizaron 3 pruebas sobre cada uno de los grafos proporcionados (10, 25 y 50 nodos) evaluando distintos pares de origen y destino.

| Grafo | Prueba | Origen / Destino | Límite (80%) | Algoritmo | Nodos Visitados | Solución Encontrada | Ruta de Solución | $T(n)$ | $S(n)$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **10 Nodos** | 1 | A -> J | 8 | Greedy | 4 | True | ['A', 'D', 'G', 'J'] | O(4 log 4) | O(6) |
| **10 Nodos** | 1 | A -> J | 8 | A* | 6 | True | ['A', 'B', 'E', 'I', 'J'] | O(6 log 6) | O(8) |
| **10 Nodos** | 2 | A -> H | 8 | Greedy | 3 | True | ['A', 'B', 'H'] | O(3 log 3) | O(5) |
| **10 Nodos** | 2 | A -> H | 8 | A* | 4 | True | ['A', 'C', 'E', 'H'] | O(4 log 4) | O(6) |
| **10 Nodos** | 3 | C -> J | 8 | Greedy | 3 | True | ['C', 'G', 'J'] | O(3 log 3) | O(4) |
| **10 Nodos** | 3 | C -> J | 8 | A* | 4 | True | ['C', 'E', 'I', 'J'] | O(4 log 4) | O(5) |
| **25 Nodos** | 1 | A -> Y | 20 | Greedy | 6 | True | ['A', 'B', 'G', 'K', 'S', 'V', 'Y'] | O(6 log 6) | O(10) |
| **25 Nodos** | 1 | A -> Y | 20 | A* | 9 | True | ['A', 'D', 'E', 'I', 'M', 'R', 'U', 'Y'] | O(9 log 9) | O(14) |
| **25 Nodos** | 2 | B -> T | 20 | Greedy | 5 | True | ['B', 'G', 'K', 'N', 'T'] | O(5 log 5) | O(8) |
| **25 Nodos** | 2 | B -> T | 20 | A* | 7 | True | ['B', 'D', 'F', 'K', 'R', 'T'] | O(7 log 7) | O(11) |
| **25 Nodos** | 3 | C -> X | 20 | Greedy | 5 | True | ['C', 'J', 'L', 'Q', 'X'] | O(5 log 5) | O(7) |
| **25 Nodos** | 3 | C -> X | 20 | A* | 6 | True | ['C', 'I', 'O', 'P', 'X'] | O(6 log 6) | O(9) |
| **50 Nodos** | 1 | A -> AX | 40 | Greedy | 8 | True | ['A', 'B', 'H', 'S', 'AA', 'AM', 'AV', 'AX'] | O(8 log 8) | O(13) |
| **50 Nodos** | 1 | A -> AX | 40 | A* | 15 | True | ['A', 'F', 'G', 'N', 'W', 'AA', 'AM', 'AV', 'AX'] | O(15 log 15) | O(22) |
| **50 Nodos** | 2 | C -> AU | 40 | Greedy | 6 | True | ['C', 'M', 'V', 'AF', 'AL', 'AU'] | O(6 log 6) | O(10) |
| **50 Nodos** | 2 | C -> AU | 40 | A* | 10 | True | ['C', 'K', 'R', 'AD', 'AM', 'AV', 'AX', 'AU'] | O(10 log 10) | O(16) |
| **50 Nodos** | 3 | D -> AH | 40 | Greedy | 7 | True | ['D', 'J', 'X', 'AG', 'AH'] | O(5 log 5) | O(8) |
| **50 Nodos** | 3 | D -> AH | 40 | A* | 9 | True | ['D', 'L', 'U', 'AG', 'AH'] | O(7 log 7) | O(12) |

---

## 4. Análisis Comparativo

* **Greedy Best-First Search:** Explora menor número de nodos ($N$) al seguir ávidamente el camino geométrico más directo al objetivo. No obstante, no garantiza encontrar la solución óptima en términos de costo acumulado $g(n)$.
* **A\* Search:** Mantiene la propiedad de optimalidad al asegurar la ruta de menor costo real acumulado $g(n) + h(n)$. A cambio, requiere expandir una mayor cantidad de nodos en la frontera y almacenar más estados en memoria.
