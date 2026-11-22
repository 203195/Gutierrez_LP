# Actividad 17. Benchmark Las Vegas vs. Monte Carlo

Comparación empírica de dos algoritmos probabilistas para obtener la **mediana** de un arreglo. Se miden el tiempo de ejecución, la memoria y la tasa de error para ver qué se gana y qué se pierde al cambiar **certeza absoluta** por **velocidad de cómputo**.

> **Opción elegida: A (Ordenamiento / Selección).** Quicksort aleatorizado (Las Vegas) vs. estimación de la mediana por muestreo (Monte Carlo).

| | Las Vegas | Monte Carlo |
|---|---|---|
| **Algoritmo** | Quicksort aleatorizado + tomar el elemento central | Mediana de una muestra aleatoria, amplificada con *k* rondas |
| **¿Respuesta siempre correcta?** | Sí (error 0 %) | No, con error acotado que baja al aumentar *k* |
| **¿Tiempo fijo?** | No, es una variable aleatoria, 𝔼[T] = O(N log N) | Sí, acotado: O(k · s log s), **no depende de N** |

---

## Estructura del repositorio

```
.
├── README.md
├── actividad17_las_vegas_vs_monte_carlo.ipynb   # Cuaderno ejecutado (tabla, gráficas y conclusión)
├── actividad17_las_vegas_vs_monte_carlo.py      # Mismo código como script de Python
├── requirements.txt
├── resultados_benchmark.csv                     # Métricas completas de la ejecución
├── grafica_tiempo_vs_N.png
├── grafica_error_vs_k.png
└── grafica_distribucion_las_vegas.png
```

## Cómo ejecutarlo

```bash
pip install -r requirements.txt

# Opción 1: cuaderno Jupyter
jupyter notebook actividad17_las_vegas_vs_monte_carlo.ipynb

# Opción 2: script (genera las gráficas .png y el .csv en la carpeta actual)
python actividad17_las_vegas_vs_monte_carlo.py
```

El benchmark completo tarda unos 25 segundos. La semilla está fija (`SEMILLA = 2026`), así que las **tasas de error** salen iguales en cualquier computadora. Los **tiempos** cambian según el equipo.

---

## Implementación

### Las Vegas: Quicksort aleatorizado (cero error)
- El **pivote se elige al azar**, así que ninguna entrada provoca de forma sistemática el peor caso O(N²).
- Usa la **partición de Hoare** *in place* y una pila explícita en la que siempre se guarda la parte más grande. Así la pila nunca pasa de log₂ N niveles.
- Registra el **tiempo** y el **trabajo** (número de comparaciones) como variables aleatorias.
- Cada resultado se verifica contra `sorted()`: en las 615 ejecuciones el error fue de 0 %.

### Monte Carlo: mediana por muestreo (tiempo acotado)
- **Una ronda:** se toman `s = 101` elementos al azar con reemplazo y se devuelve su mediana.
- **Amplificación del éxito:** se hacen *k* rondas independientes y se devuelve la **mediana de las *k* estimaciones**. Solo falla si más de la mitad de las rondas fallan del mismo lado, así que el error baja de forma exponencial con *k* (cota de Chernoff).
- **Criterio de acierto:** la estimación es correcta si su posición en el arreglo ordenado está a lo más a ε·N = 5 % de *N* de la mediana, es decir, entre los percentiles 45 y 55.

### Parámetros del experimento

| Parámetro | Valor |
|---|---|
| Tamaños de entrada *N* | 10², 10³, 10⁴, 10⁵ |
| Rondas *k* (Monte Carlo) | 1, 5, 10, 20, 50 |
| Ensayos por cada (*N*, *k*) | 2 000 |
| Repeticiones de Las Vegas | 300 / 200 / 100 / 15 (según *N*) |
| Medición de tiempo | `time.perf_counter()` en ms |
| Medición de memoria | `tracemalloc` (pico de memoria adicional) |

---

## Resultados

### Tabla comparativa (Monte Carlo con *k* = 10)

| N | Algoritmo | Tiempo medio (ms) | Desv. est. (ms) | Mín – Máx (ms) | Memoria pico (KB) | Error (%) |
|---:|---|---:|---:|---:|---:|---:|
| 100 | Las Vegas | 0.116 | 0.024 | 0.085 – 0.293 | 1.0 | **0.00** |
| 100 | Monte Carlo | 0.115 | 0.014 | 0.101 – 0.533 | 1.1 | 0.20 |
| 1,000 | Las Vegas | 1.249 | 0.188 | 1.098 – 3.243 | 8.5 | **0.00** |
| 1,000 | Monte Carlo | 0.126 | 0.018 | 0.110 – 0.576 | 1.2 | 1.20 |
| 10,000 | Las Vegas | 16.531 | 3.193 | 13.315 – 23.400 | 79.0 | **0.00** |
| 10,000 | Monte Carlo | 0.165 | 0.066 | 0.107 – 2.358 | 1.2 | 1.20 |
| 100,000 | Las Vegas | 205.099 | 6.820 | 193.937 – 219.547 | 782.3 | **0.00** |
| 100,000 | Monte Carlo | 0.231 | 0.064 | 0.181 – 1.645 | 1.2 | 1.50 |

> La tabla completa, con las 24 combinaciones de *N* y *k* e intervalos de confianza al 95 %, está en el cuaderno y en `resultados_benchmark.csv`.

### Error de Monte Carlo (%) según *N* y *k*

| | k = 1 | k = 5 | k = 10 | k = 20 | k = 50 |
|---|---:|---:|---:|---:|---:|
| N = 100 | 28.65 | 4.15 | 0.20 | 0.05 | 0.00 |
| N = 1,000 | 29.40 | 5.15 | 1.20 | 0.00 | 0.00 |
| N = 10,000 | 32.15 | 6.75 | 1.20 | 0.00 | 0.00 |
| N = 100,000 | 30.45 | 6.20 | 1.50 | 0.00 | 0.00 |
| **Teórico** | 31.25 | 5.95 | 1.35 | 0.041 | 0.0000018 |

### Tiempo de ejecución vs. tamaño de entrada

![Tiempo de ejecución vs N](grafica_tiempo_vs_N.png)

### Probabilidad de error vs. número de rondas (amplificación del éxito)

![Error vs k](grafica_error_vs_k.png)

### El tiempo de Las Vegas es una variable aleatoria

![Distribución de Las Vegas](grafica_distribucion_las_vegas.png)

---

## Conclusión

**Qué mostraron los datos**

1. **Las Vegas nunca se equivocó**, pero su tiempo varía de una ejecución a otra y crece como O(N log N). Al pasar de N = 10² a 10⁵, el tiempo subió del orden de 2 000 veces. Además necesita memoria O(N) (≈ 780 KB con N = 10⁵) para no modificar la entrada.
2. **El tiempo de Monte Carlo casi no depende de N**, porque solo lee *k · s* elementos. Con N = 10⁵ fue **del orden de 1 000 veces más rápido** que Las Vegas y usó ≈ 1 KB de memoria. El pequeño aumento con N = 10⁵ se debe a los fallos de caché al leer posiciones aleatorias de un arreglo grande, no al algoritmo.
3. **La amplificación funciona como predice la teoría:** el error baja de ≈ 30 % (*k* = 1) a ≈ 6 % (*k* = 5), ≈ 1.3 % (*k* = 10) y casi 0 % (*k* ≥ 20). Además **no depende de N**.
4. **La velocidad no siempre se gana:** con N = 10², los dos algoritmos tardan lo mismo y Monte Carlo puede equivocarse. Solo conviene cuando N ≫ k · s.

**¿Cuándo conviene sacrificar la certeza por velocidad?** Cuando los datos son demasiado grandes o el plazo demasiado corto para la solución exacta, cuando una respuesta *aproximadamente* correcta vale casi lo mismo que la exacta, y cuando el error puede volverse despreciable con unas cuantas rondas más. Algunos ejemplos:

- **Bases de datos y big data:** PostgreSQL (`ANALYZE`) y Spark (`approxQuantile`) estiman percentiles a partir de muestras para elegir planes de consulta.
- **Monitoreo en tiempo real:** las latencias p50/p99 se calculan con estimadores aproximados porque los datos nunca dejan de llegar.
- **Criptografía:** al generar llaves RSA se usa Miller-Rabin. Con 40 rondas, el error es menor a 4⁻⁴⁰ ≈ 10⁻²⁴.
- **Sistemas con plazo duro** (videojuegos, control, trading): un tiempo acotado es más fácil de garantizar que un tiempo aleatorio.

**¿Cuándo NO conviene?** Cuando un error, por raro que sea, es inaceptable o no se puede detectar: contabilidad, cálculos médicos o legales, verificación de transacciones. En esos casos se usa Las Vegas o un esquema mixto: Monte Carlo propone un candidato y una verificación exacta en O(N) lo confirma.

> **En resumen:** Las Vegas fija la *calidad* y deja variar el *tiempo*; Monte Carlo fija el *tiempo* y deja variar la *calidad*.
