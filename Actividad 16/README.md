# Actividad 16. Análisis de desempeño de algoritmo paralelo

## Bloque de Identificación

* **Nombre de la actividad:** Actividad 16. Análisis de desempeño de algoritmo paralelo
* **Nombres del estudiante:** Daniel Ricardo Gutiérrez Gorospe
* **Número de cuenta:** 203195
* **Materia:** Lenguajes de Computación / Computación Paralela y Distribuida
* **Fecha:** Noviembre 2026

---

## 1. Tabla de Evaluación de Desempeño Paralelo

Para un tiempo base secuencial **T1**, las métricas de **Aceleración (Speedup, SP)** y **Eficiencia (EP)** para **P** procesos se definen teórica y experimentalmente como:

* **Speedup:** `SP = T1 / TP`
* **Eficiencia:** `EP = SP / P = T1 / (P * TP)`

| Procesos (P) | Tiempo Total TP (s) | Aceleración (SP = T1/TP) | Eficiencia (EP = SP/P) |
| :---: | :---: | :---: | :---: |
| **1 (Secuencial)** | T1 | 1.00 | 100% |
| **2** | T2 | T1 / T2 | (T1 / (2 * T2)) * 100% |
| **4** | T4 | T1 / T4 | (T1 / (4 * T4)) * 100% |
| **8** | T8 | T1 / T8 | (T1 / (8 * T8)) * 100% |

---

## 2. Respuestas al Cuestionario de Análisis

### Pregunta 1: ¿Cómo afecta el tamaño de la franja de Ghost Cells enviada por los pipes al tiempo total de ejecución cuando se incrementa la resolución de la malla a N=500?

* **Crecimiento del Volumen de Datos:** Al aumentar la resolución de la malla a `N = 500`, la dimensión del borde de cada subdominio se incrementa proporcionalmente. Si además se amplía el tamaño de la franja de *Ghost Cells*, la cantidad de datos transferida entre procesos contiguos por medio de *pipes* crece sustancialmente.
* **Sobrecosto (Overhead) de Comunicación:** El tiempo de transferencia mediante canales IPC/Pipes se rige por la relación:  
  `Tiempo_comunicacion = Latencia + (Volumen_de_Datos / Ancho_de_Banda)`  
  A mayor tamaño de franja y resolución `N`, mayor será el tiempo invertido en entrada/salida de datos frente al cómputo puro.
* **Impacto en el Desempeño:** Si el esquema de comunicación por *pipes* es sincrónico/bloqueante, los procesos pasan lapsos significativos inactivos esperando la sincronización de bordes. Esto provoca una degradación directa en la aceleración (`SP`) y disminuye la eficiencia (`EP`).

### Pregunta 2: Si una tormenta severa genera mayor carga de cálculo numérico en un subdominio específico de la cuadrícula, ¿por qué la asignación estática de tareas deja de ser eficiente y qué alternativa de balanceo dinámico de carga debería implementarse?

* **Ineficiencia del Mapeo Estático:** La asignación estática fragmenta el dominio espacial en partes con áreas o dimensiones idénticas presumiendo una carga uniforme. Al desatarse un evento severo (como una tormenta en una región focalizada), el subdominio afectado exige muchas más operaciones por celda (por ejemplo, iteraciones locales o refinamiento temporal). Los procesos con menos carga terminan rápidamente su trabajo numérico pero quedan retenidos en barreras de sincronización implícitas esperando al proceso sobrecargado, por lo que el rendimiento global queda limitado por el proceso más lento (*bottleneck*).
* **Alternativa de Balanceo Dinámico a Implementar:**
  1. **Dynamic Load Balancing (DLB) mediante Particionamiento Adaptativo:** Recalcular dinámicamente la geometría o distribución lógica de la malla conforme evolucione el fenómeno, empleando particionamiento por curvas de llenado de espacio (como las curvas de Hilbert o Peano) o mediante herramientas como *ParMETIS*.
  2. **Esquema de Cola de Tareas (Task-Based Work Stealing / Master-Worker):** Subdividir el dominio global en bloques o parches más pequeños (*chunks*) e ingresarlos a una cola centralizada de trabajo. Conforme un proceso libre completa su tarea, extrae dinámicamente un nuevo bloque de la cola, garantizando la ocupación homogénea de los procesadores.

### Pregunta 3: Si la fase de comunicación e intercambio de bordes representa un 10% del tiempo total inalterable en paralelo, ¿Cuál es la aceleración máxima teórica alcanzable según la Ley de Amdahl sin importar el número de procesadores añadidos?

De acuerdo con la **Ley de Amdahl**, la aceleración teórica máxima de una aplicación paralela está limitada superiormente por la fracción estrictamente secuencial e inalterable (`f`) del algoritmo.

Dado que la fase de comunicación inalterable representa el **10%** del tiempo total (`f = 0.10`), la parte susceptible a paralelizarse es `1 - f = 0.90`.

La fórmula simplificada de la Ley de Amdahl es:

`S(P) = 1 / (f + ((1 - f) / P))`

Evaluando el límite cuando el número de procesadores tiende al infinito (`P -> inf`):

`S_max = 1 / 0.10 = 10`

**Conclusión:** Sin importar si se añaden cientos o miles de procesadores adicionales, la aceleración máxima teórica alcanzable es **10x** (10 veces más rápido que la versión secuencial).
