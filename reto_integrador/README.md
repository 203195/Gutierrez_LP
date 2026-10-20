# Reto Integrador: Plataforma Web de Computación Teórica y Algoritmos

## Bloque de Identificación
* **Nombre del Proyecto:** Reto Integrador (Checkpoints 1 y 2)
* **Nombres de los Estudiantes:** Daniel Ricardo Gutierrez Gorospe y Ana Nickole Cisneros Herrera
* **Números de Cuenta:** 203195 y 203477
* **Materia:** Lenguajes de Computación
* **Fecha:** Octubre 2026

---

## 1. Descripción General

Plataforma interactiva diseñada para que usuarios no especializados (alumnos de preparatoria o de nuevo ingreso) puedan experimentar con modelos computacionales, optimización de rutas y rendimiento algorítmico. 

El sistema combina un **Backend** en FastAPI (Checkpoint 1)[cite: 1] y un **Frontend** en React (Checkpoint 2)[cite: 1] estructurados en tres secciones principales:
1. **Lenguajes y Reglas de Validación:** Evaluador de cadenas en Autómatas Finitos Deterministas (AFD) y No Deterministas (AFN).
2. **Logística y Optimización:** Algoritmos de búsqueda e indicación de rutas sobre grafos (BFS, DFS, Hill-Climbing, Dijkstra, Búsqueda Voraz, A* y TSP).
3. **Performance de Algoritmos:** Auditoría de complejidad asintótica (Big-O y Big-Omega) y benchmarking en tiempo real (medición de tiempo en $ms$ y consumo de memoria en $KB$).

---

## 2. Guía de Ejecución Local

### Backend (FastAPI)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
