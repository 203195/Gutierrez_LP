# Gutierrez_LP — Lenguajes de Computación

## Bloque de identificación

| Campo | Valor |
|---|---|
| **Proyecto integrador** | **ALGORA** — Sistema Integrador (Teoría y Optimización) |
| **Equipo** | Equipo 6 |
| **Integrantes** | Daniel Ricardo Gutiérrez Gorospe (203195) · Ana Nickole Cisneros Herrera (203477) |
| **Materia** | Lenguajes de Computación — Universidad Iberoamericana Puebla |
| **Profesor** | Paulo Daniel Vázquez Mora |
| **Revisión técnica** | 1 de diciembre de 2026 |

## Proyecto integrador

📁 **[`reto_integrador/`](reto_integrador/)** — documentación completa en [`reto_integrador/README.md`](reto_integrador/README.md).

Plataforma web (FastAPI + Pydantic / React + Vite) con cinco módulos algorítmicos deterministas, métricas reales de tiempo (ms) y memoria (KB) y explicabilidad asistida por IA con respaldo determinista:

1. **Autómatas**: Regex → AFN-ε (Thompson) → AFD (subconjuntos), prueba de cadenas con traza de estados.
2. **Grafos**: A* vs Dijkstra vs BFS vs DFS en vivo (costo, nodos expandidos, ms, KB).
3. **Complejidad / P vs NP**: auditoría estática de bucles con `ast` + TSP exacto O(n!) vs voraz O(n²).
4. **Corte de varillas**: tabulación O(n²) con reconstrucción de cortes vs recursión O(2ⁿ).
5. **Probabilistas**: Miller-Rabin (Monte Carlo, k rondas) vs Quicksort aleatorizado (Las Vegas).

### Inicio rápido

```bash
cd reto_integrador/backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000              # http://127.0.0.1:8000/docs

# en otra terminal
cd reto_integrador/frontend
npm install && npm run dev                             # http://localhost:5173
```

Instrucciones detalladas de despliegue: [`reto_integrador/MANUAL_DESPLIEGUE.md`](reto_integrador/MANUAL_DESPLIEGUE.md).

## Otras actividades del curso

| Carpeta | Contenido |
|---|---|
| `Actividad 3` | Operaciones de cadenas y lenguajes con FastAPI |
| `Actividad 6` | Evaluador de cadenas para AFD y AFN |
| `Actividad 9` | Algoritmos de ordenamiento (inserción, merge sort, …) |
| `Actividad 11` | Analizador de complejidad algorítmica (Big-O y Big-Omega) |
| `Actividad 12` | Algoritmos de búsqueda informada (voraz y A*) |
| `Actividad 13` | Algoritmos P, NP y heurística voraz |
| `Actividad 14` | Multiplicación de Karatsuba y benchmarking |
| `Actividad 15` | Programación dinámica: corte de varilla |
| `Actividad 16` | Análisis de desempeño de un algoritmo paralelo |
| `Actividad 17` | Benchmark Las Vegas vs Monte Carlo |
