# Actividad 6:  Implementación de evaluador de cadenas para un AFD y AFN

## Datos de Identificación

* **Nombre de la actividad:** Actividad 6 -  Implementación de evaluador de cadenas para un AFD y AFN
* **Nombre de los estudiantes:** Daniel Ricardo Gutiérrez Gorospe y Ana Nickole Cisneros Herrera
* **Números de cuentas:** 203195 y 203477
* **Asignatura:** Lenguajes de Computación

---

## Descripción del Proyecto

Servicio web implementado con **FastAPI** que proporciona dos endpoints principales para la evaluación de cadenas sobre autómatas finitos:

1. `POST /evaluar/afd`: Procesa y evalúa cadenas en un Autómata Finito Determinista (AFD).
2. `POST /evaluar/afn`: Procesa y evalúa cadenas en un Autómata Finito No Determinista (AFN).

Ambos endpoints reciben como entrada la tabla de transiciones, el estado inicial, la lista de estados finales y el conjunto de cadenas a evaluar. Como respuesta, devuelven la información estructural del autómata (estados totales, alfabeto, estados iniciales y finales) junto con la traza completa de transición para cada cadena.

---

## Instrucciones de Ejecución

1. Activar el entorno virtual e instalar las dependencias:
   ```bash
   source .venv/bin/activate
   pip install fastapi uvicorn
