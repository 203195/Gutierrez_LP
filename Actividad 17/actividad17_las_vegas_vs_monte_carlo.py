# %% [markdown]
# # Actividad 17. Benchmark Las Vegas vs. Monte Carlo
#
# **Alumno:** Ricardo Gutierrez  **Matrícula:** 203185  **Fecha:** 20/11/26
#
# **Opción elegida: A (Ordenamiento / Selección).** El problema es obtener la **mediana**
# de un arreglo de $N$ números distintos.
#
# | | Las Vegas | Monte Carlo |
# |---|---|---|
# | Algoritmo | Quicksort aleatorizado + tomar el elemento central | Mediana de una muestra aleatoria, con amplificación por $k$ rondas |
# | ¿La respuesta es siempre correcta? | **Sí** (error 0 %) | **No**, con error acotado que baja al aumentar $k$ |
# | ¿El tiempo es fijo? | **No**, es una variable aleatoria ($\mathbb{E}[T]=O(N\log N)$) | **Sí**, está acotado: $O(k \cdot s\log s)$, **no depende de $N$** |
#
# **Qué cuenta como acierto en Monte Carlo.** Para un problema numérico como la mediana, el
# estimador casi nunca coincide exactamente con la mediana real. Por eso se fija una **tolerancia en
# rango** $\varepsilon$: la estimación es correcta si su posición en el arreglo ordenado está a lo
# más a $\varepsilon N$ lugares de la posición de la mediana. Con $\varepsilon = 0.05$, una respuesta
# correcta es un valor que está entre el percentil 45 y el 55.
#
# **Amplificación del éxito.** Una sola ronda (mediana de $s$ elementos tomados al azar) acierta
# con probabilidad $p > 1/2$. Si se hacen $k$ rondas independientes y se devuelve la **mediana de
# las $k$ estimaciones**, el resultado solo falla cuando más de la mitad de las rondas fallan del
# mismo lado. Por la cota de Chernoff, la probabilidad de error baja de forma
# **exponencial** en $k$: $P_{\text{error}} \le e^{-2k(p-1/2)^2}$.

# %%
# ---------------------------------------------------------------------------
# 0. Configuración del experimento
# ---------------------------------------------------------------------------
import bisect
import csv
import math
import platform
import random
import statistics
import sys
import time
import tracemalloc

import matplotlib.pyplot as plt

try:                      # pandas solo se usa para mostrar tablas bonitas en Jupyter
    import pandas as pd
except ImportError:       # el script funciona igual sin pandas
    pd = None

SEMILLA = 2026                        # reproducibilidad de datos y de las decisiones aleatorias
TAMANOS = [10**2, 10**3, 10**4, 10**5]  # N ∈ {10^2, 10^3, 10^4, 10^5}
RONDAS = [1, 5, 10, 20, 50]           # k ∈ {1, 5, 10, 20, 50}
K_REFERENCIA = 10                     # k usado en la gráfica de tiempo vs. N
EPSILON = 0.05                        # tolerancia en rango: |rango(est) - rango(mediana)| <= ε·N
TAM_MUESTRA = 101                     # s: elementos muestreados por ronda (impar → mediana única)
ENSAYOS_ERROR = 2000                  # ejecuciones independientes de Monte Carlo por cada (N, k)
REPS_LAS_VEGAS = {10**2: 300, 10**3: 200, 10**4: 100, 10**5: 15}  # repeticiones para medir T
REPS_MEMORIA = 3                      # mediciones de memoria pico (tracemalloc) por caso

print(f"Python {sys.version.split()[0]} · {platform.system()} {platform.machine()}")
print(f"Semilla = {SEMILLA}, ε = {EPSILON}, s = {TAM_MUESTRA}, ensayos MC = {ENSAYOS_ERROR}")

# %% [markdown]
# ## 1. Algoritmo Las Vegas: Quicksort aleatorizado
#
# * El **pivote se elige al azar**, así que ninguna entrada en particular provoca el peor caso
#   $O(N^2)$; el tiempo depende solo de la suerte del generador aleatorio.
# * Se usa la **partición de Hoare** *in place* y una pila explícita en la que siempre se guarda
#   la parte más grande y se sigue con la más chica. Así la pila nunca pasa de $\log_2 N$ niveles.
# * Se cuenta el **trabajo** (suma de los tamaños de los subarreglos particionados, que es
#   proporcional al número de comparaciones) para ver que también es una variable aleatoria.
# * `mediana_las_vegas` copia la entrada para no modificar los datos del usuario. Esa copia es el
#   costo de memoria $O(N)$ que aparece en la tabla.

# %%
# ---------------------------------------------------------------------------
# 1. Las Vegas: Quicksort aleatorizado (resultado 100 % correcto, tiempo aleatorio)
# ---------------------------------------------------------------------------
def particion_hoare_aleatoria(a, lo, hi, rng):
    """Parte a[lo..hi] alrededor de un pivote elegido uniformemente al azar.

    Devuelve un índice j tal que todo a[lo..j] <= pivote <= todo a[j+1..hi].
    """
    k = rng.randint(lo, hi)            # ← decisión aleatoria (fuente del "Las Vegas")
    a[lo], a[k] = a[k], a[lo]          # llevamos el pivote al inicio (esquema clásico de Hoare)
    pivote = a[lo]
    i, j = lo - 1, hi + 1
    while True:
        i += 1
        while a[i] < pivote:
            i += 1
        j -= 1
        while a[j] > pivote:
            j -= 1
        if i >= j:
            return j
        a[i], a[j] = a[j], a[i]


def quicksort_aleatorizado(a, rng):
    """Ordena la lista `a` in place. Devuelve (trabajo, profundidad_max_pila)."""
    trabajo = 0
    profundidad_max = 0
    pila = [(0, len(a) - 1)]
    while pila:
        lo, hi = pila.pop()
        while lo < hi:
            trabajo += hi - lo + 1                      # elementos comparados en esta partición
            p = particion_hoare_aleatoria(a, lo, hi, rng)
            # Guardamos la parte grande y seguimos con la chica → pila de tamaño O(log N)
            if p - lo < hi - p:
                pila.append((p + 1, hi))
                hi = p
            else:
                pila.append((lo, p))
                lo = p + 1
            profundidad_max = max(profundidad_max, len(pila))
    return trabajo, profundidad_max


def mediana_las_vegas(datos, rng):
    """Mediana EXACTA: ordena una copia con Quicksort aleatorizado y toma el elemento central.

    Convención: mediana = elemento de índice N // 2 del arreglo ordenado.
    Devuelve (mediana, trabajo, profundidad_max_pila).
    """
    a = list(datos)                                  # copia O(N): no destruimos la entrada
    trabajo, profundidad = quicksort_aleatorizado(a, rng)
    return a[len(a) // 2], trabajo, profundidad

# %% [markdown]
# ## 2. Algoritmo Monte Carlo: mediana por muestreo con amplificación
#
# * **Una ronda:** se toman $s = 101$ elementos al azar **con reemplazo** (cada uno es
#   independiente), se ordenan y se devuelve su mediana. Cuesta $O(s \log s)$ y no depende de $N$.
# * **Amplificación:** se repite la ronda $k$ veces de forma independiente y se devuelve la
#   **mediana de las $k$ estimaciones**. Para un problema de estimación, esta es la versión de la
#   amplificación por "voto mayoritario".
# * El número de rondas $k$ está **fijo**, así que el tiempo queda acotado de antemano. Lo que se
#   acepta a cambio es una probabilidad de error.

# %%
# ---------------------------------------------------------------------------
# 2. Monte Carlo: estimación de la mediana por muestreo (tiempo acotado, error acotado)
# ---------------------------------------------------------------------------
def ronda_monte_carlo(datos, rng, s=TAM_MUESTRA):
    """Una ronda: mediana de s elementos tomados al azar con reemplazo. Costo O(s log s)."""
    muestra = rng.choices(datos, k=s)               # s índices uniformes e independientes
    muestra.sort()
    return muestra[s // 2]


def mediana_monte_carlo(datos, k, rng, s=TAM_MUESTRA):
    """Amplificación del éxito: k rondas independientes → mediana de las k estimaciones.

    El tiempo es O(k · s log s), sin importar N. La probabilidad de error cae
    exponencialmente con k (cota de Chernoff).
    """
    estimaciones = [ronda_monte_carlo(datos, rng, s) for _ in range(k)]
    estimaciones.sort()
    return estimaciones[k // 2]

# %% [markdown]
# ## 3. Utilidades de medición
#
# * **Tiempo:** `time.perf_counter()` en milisegundos. Se mide **solo** la llamada al algoritmo:
#   generar los datos y verificar el resultado queda fuera del cronómetro.
# * **Memoria:** `tracemalloc`, que da el **pico de memoria adicional** asignada por la llamada
#   (KB). Se mide en corridas aparte porque `tracemalloc` hace más lento el código.
# * **Error de Monte Carlo:** proporción de ensayos fuera de la tolerancia, con un intervalo de
#   confianza de Wilson al 95 %.
# * **Valor teórico:** como el arreglo tiene valores distintos, el rango relativo de cada elemento
#   muestreado es uniforme. Eso permite calcular el error esperado de forma exacta con
#   distribuciones binomiales.

# %%
# ---------------------------------------------------------------------------
# 3. Utilidades: tiempos, memoria, verificación y teoría
# ---------------------------------------------------------------------------
def cronometrar_ms(funcion, *args):
    """Ejecuta funcion(*args) y devuelve (resultado, tiempo_en_ms) usando perf_counter."""
    t0 = time.perf_counter()
    resultado = funcion(*args)
    return resultado, (time.perf_counter() - t0) * 1000.0


def memoria_pico_kb(funcion, *args, repeticiones=REPS_MEMORIA):
    """Pico de memoria adicional (KB) asignado por funcion(*args); máximo de varias corridas."""
    picos = []
    for _ in range(repeticiones):
        tracemalloc.start()
        tracemalloc.reset_peak()
        base, _ = tracemalloc.get_traced_memory()
        funcion(*args)
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        picos.append((pico - base) / 1024.0)
    return max(picos)


def es_correcta(estimacion, ordenado, epsilon=EPSILON):
    """¿El rango de la estimación está a <= ε·N posiciones del rango de la mediana?"""
    n = len(ordenado)
    rango = bisect.bisect_left(ordenado, estimacion)
    return abs(rango - n // 2) <= epsilon * n


def intervalo_wilson(fallos, ensayos, z=1.96):
    """Intervalo de confianza de Wilson (95 %) para una proporción, en %."""
    if ensayos == 0:
        return (0.0, 0.0)
    p = fallos / ensayos
    den = 1 + z**2 / ensayos
    centro = (p + z**2 / (2 * ensayos)) / den
    margen = z * math.sqrt(p * (1 - p) / ensayos + z**2 / (4 * ensayos**2)) / den
    return (100 * max(0.0, centro - margen), 100 * min(1.0, centro + margen))


def cola_binomial_mayor_igual(n, p, x):
    """P(Bin(n, p) >= x)."""
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(max(x, 0), n + 1))


def error_teorico(k, s=TAM_MUESTRA, epsilon=EPSILON):
    """Probabilidad exacta (modelo continuo) de que la mediana de k rondas quede fuera de la banda.

    Una ronda queda ARRIBA de la banda si a lo más s//2 de sus s elementos tienen rango
    relativo <= 1/2 + ε, y queda ABAJO si al menos s//2 + 1 tienen rango < 1/2 - ε.
    La mediana de k rondas (índice m = k//2) queda arriba si >= k - m rondas quedan arriba,
    y abajo si >= m + 1 rondas quedan abajo.
    """
    m_s = s // 2
    p_arriba = 1 - cola_binomial_mayor_igual(s, 0.5 + epsilon, m_s + 1)
    p_abajo = cola_binomial_mayor_igual(s, 0.5 - epsilon, m_s + 1)
    m_k = k // 2
    return cola_binomial_mayor_igual(k, p_arriba, k - m_k) + cola_binomial_mayor_igual(k, p_abajo, m_k + 1)


def percentil(valores, q):
    """Percentil q (0-100) por interpolación lineal."""
    v = sorted(valores)
    pos = (len(v) - 1) * q / 100
    i = int(pos)
    return v[i] if i + 1 >= len(v) else v[i] + (v[i + 1] - v[i]) * (pos - i)

# %% [markdown]
# ## 4. Suite de pruebas de corrección
#
# Antes de medir, se comprueba que las implementaciones son correctas: Las Vegas debe coincidir
# **siempre** con `sorted()`, incluso con entradas que son el peor caso para un Quicksort
# determinista (arreglos ya ordenados, invertidos o con duplicados).

# %%
# ---------------------------------------------------------------------------
# 4. Pruebas de corrección
# ---------------------------------------------------------------------------
def suite_de_pruebas():
    rng = random.Random(SEMILLA)
    casos = {
        "un elemento": [7],
        "dos elementos": [2, 1],
        "aleatorio": [rng.random() for _ in range(5_000)],
        "ya ordenado": list(range(5_000)),
        "orden inverso": list(range(5_000, 0, -1)),
        "muchos duplicados": [rng.randint(0, 9) for _ in range(5_000)],
        "todos iguales": [3] * 2_000,
    }
    for nombre, datos in casos.items():
        copia = list(datos)
        quicksort_aleatorizado(copia, rng)
        assert copia == sorted(datos), f"Quicksort falló en: {nombre}"
        assert mediana_las_vegas(datos, rng)[0] == sorted(datos)[len(datos) // 2]
        print(f"  ✓ Las Vegas correcto · {nombre}")

    # La versión Monte Carlo siempre devuelve un elemento del arreglo y, con k = 50,
    # debe caer en la banda de tolerancia prácticamente siempre.
    datos = rng.sample(range(10**6), 10_000)
    ordenado = sorted(datos)
    aciertos = sum(es_correcta(mediana_monte_carlo(datos, 50, rng), ordenado) for _ in range(200))
    assert aciertos >= 199, aciertos
    print(f"  ✓ Monte Carlo (k=50) dentro de la tolerancia en {aciertos}/200 ensayos")

    # La fórmula teórica debe ser una probabilidad decreciente en k
    teoricos = [error_teorico(k) for k in RONDAS]
    assert all(0 <= p <= 1 for p in teoricos) and teoricos == sorted(teoricos, reverse=True)
    print("  ✓ Error teórico decreciente en k:", ", ".join(f"{100*p:.3g} %" for p in teoricos))


suite_de_pruebas()

# %% [markdown]
# ## 5. Ejecución del benchmark
#
# Para cada $N$ se genera un arreglo de enteros distintos en orden aleatorio. Después:
#
# 1. **Las Vegas:** se ejecuta `REPS_LAS_VEGAS[N]` veces. En cada repetición se registra el tiempo
#    (ms), el trabajo y se verifica que la mediana sea exacta.
# 2. **Monte Carlo:** para cada $k$ se hacen `ENSAYOS_ERROR = 2000` ejecuciones independientes. En
#    cada una se mide el tiempo y se revisa si cayó dentro de la tolerancia.
# 3. **Memoria pico** de cada configuración con `tracemalloc`.
#
# Tarda alrededor de 1 minuto.

# %%
# ---------------------------------------------------------------------------
# 5. Benchmark
# ---------------------------------------------------------------------------
def resumen_tiempos(tiempos):
    return {
        "t_media_ms": statistics.fmean(tiempos),
        "t_desv_ms": statistics.stdev(tiempos) if len(tiempos) > 1 else 0.0,
        "t_min_ms": min(tiempos),
        "t_p5_ms": percentil(tiempos, 5),
        "t_p95_ms": percentil(tiempos, 95),
        "t_max_ms": max(tiempos),
    }


def ejecutar_benchmark():
    rng_datos = random.Random(SEMILLA)
    rng_alg = random.Random(SEMILLA + 1)
    filas = []                 # una fila por (N, algoritmo, k)
    tiempos_lv = {}            # distribución completa de T para el histograma
    trabajo_lv = {}

    for n in TAMANOS:
        datos = rng_datos.sample(range(10 * n), n)     # N enteros distintos, orden aleatorio
        ordenado = sorted(datos)
        mediana_real = ordenado[n // 2]

        # ---------- Las Vegas ----------
        tiempos, trabajos, fallos = [], [], 0
        for _ in range(REPS_LAS_VEGAS[n]):
            (med, trabajo, _), t = cronometrar_ms(mediana_las_vegas, datos, rng_alg)
            tiempos.append(t)
            trabajos.append(trabajo)
            fallos += med != mediana_real                # siempre debe ser 0
        tiempos_lv[n], trabajo_lv[n] = tiempos, trabajos
        filas.append({
            "N": n, "algoritmo": "Las Vegas (Quicksort aleatorizado)", "k": None,
            "ejecuciones": len(tiempos), **resumen_tiempos(tiempos),
            "memoria_pico_kb": memoria_pico_kb(mediana_las_vegas, datos, rng_alg),
            "error_pct": 100 * fallos / len(tiempos), "ic95_inf": 0.0,
            "ic95_sup": intervalo_wilson(fallos, len(tiempos))[1],
            "trabajo_medio": statistics.fmean(trabajos),
            "trabajo_cv_pct": 100 * statistics.stdev(trabajos) / statistics.fmean(trabajos),
        })
        print(f"N={n:>6} · Las Vegas : {filas[-1]['t_media_ms']:9.3f} ms (±{filas[-1]['t_desv_ms']:.3f}), "
              f"error {filas[-1]['error_pct']:.1f} %")

        # ---------- Monte Carlo para cada k ----------
        for k in RONDAS:
            tiempos, fallos = [], 0
            for _ in range(ENSAYOS_ERROR):
                est, t = cronometrar_ms(mediana_monte_carlo, datos, k, rng_alg)
                tiempos.append(t)
                fallos += not es_correcta(est, ordenado)
            inf, sup = intervalo_wilson(fallos, ENSAYOS_ERROR)
            filas.append({
                "N": n, "algoritmo": "Monte Carlo (muestreo)", "k": k,
                "ejecuciones": ENSAYOS_ERROR, **resumen_tiempos(tiempos),
                "memoria_pico_kb": memoria_pico_kb(mediana_monte_carlo, datos, k, rng_alg),
                "error_pct": 100 * fallos / ENSAYOS_ERROR, "ic95_inf": inf, "ic95_sup": sup,
                "error_teorico_pct": 100 * error_teorico(k),
            })
            print(f"N={n:>6} · Monte Carlo k={k:>2}: {filas[-1]['t_media_ms']:7.3f} ms, "
                  f"error {filas[-1]['error_pct']:5.2f} % (teórico {filas[-1]['error_teorico_pct']:.2f} %)")
    return filas, tiempos_lv, trabajo_lv


t_inicio = time.perf_counter()
filas, tiempos_lv, trabajo_lv = ejecutar_benchmark()
print(f"\nBenchmark completo en {time.perf_counter() - t_inicio:.1f} s")

# %% [markdown]
# ## 6. Tabla comparativa con métricas reales
#
# Tiempos en **ms** (media, desviación estándar, mínimo y máximo), **memoria pico adicional** en
# KB y **porcentaje de error** con su intervalo de confianza al 95 %. Los resultados también se
# guardan en `resultados_benchmark.csv`.

# %%
# ---------------------------------------------------------------------------
# 6. Tabla comparativa
# ---------------------------------------------------------------------------
COLUMNAS = ["N", "algoritmo", "k", "ejecuciones", "t_media_ms", "t_desv_ms", "t_min_ms",
            "t_max_ms", "memoria_pico_kb", "error_pct", "ic95_inf", "ic95_sup", "error_teorico_pct"]

with open("resultados_benchmark.csv", "w", newline="", encoding="utf-8") as f:
    escritor = csv.DictWriter(f, fieldnames=COLUMNAS, extrasaction="ignore")
    escritor.writeheader()
    escritor.writerows(filas)


def formatear_tabla(filas):
    tabla = []
    for f in filas:
        lv = f["k"] is None
        tabla.append({
            "N": f"{f['N']:,}",
            "Algoritmo": "Las Vegas" if lv else "Monte Carlo",
            "k": "—" if lv else f["k"],
            "Tiempo medio (ms)": round(f["t_media_ms"], 4),
            "Desv. est. (ms)": round(f["t_desv_ms"], 4),
            "Mín (ms)": round(f["t_min_ms"], 4),
            "Máx (ms)": round(f["t_max_ms"], 4),
            "Memoria pico (KB)": round(f["memoria_pico_kb"], 1),
            "Error (%)": round(f["error_pct"], 2),
            "IC 95 % (%)": f"[{f['ic95_inf']:.2f}, {f['ic95_sup']:.2f}]",
            "Error teórico (%)": "0 (exacto)" if lv else f"{f['error_teorico_pct']:.3g}",
        })
    return tabla


tabla = formatear_tabla(filas)
if pd is not None:
    df_tabla = pd.DataFrame(tabla)
    try:
        display(df_tabla)              # en Jupyter
    except NameError:
        print(df_tabla.to_string(index=False))
else:
    encabezado = list(tabla[0])
    print(" | ".join(encabezado))
    for fila in tabla:
        print(" | ".join(str(fila[c]) for c in encabezado))

# %% [markdown]
# **Vista resumida: error de Monte Carlo (%) por $N$ y $k$.** En las filas casi no hay cambio,
# porque el error no depende de $N$. En las columnas cae muy rápido.

# %%
filas_mc = [f for f in filas if f["k"] is not None]
resumen_error = {f"N = {n:,}": {f"k = {f['k']}": round(f["error_pct"], 2)
                                for f in filas_mc if f["N"] == n} for n in TAMANOS}
resumen_error["Teórico"] = {f"k = {k}": round(100 * error_teorico(k), 3) for k in RONDAS}
if pd is not None:
    df_err = pd.DataFrame(resumen_error).T
    try:
        display(df_err)
    except NameError:
        print(df_err.to_string())
else:
    for fila, valores in resumen_error.items():
        print(fila, valores)

# %% [markdown]
# ## 7. Gráficas de rendimiento y error

# %%
# ---------------------------------------------------------------------------
# 7. Estilo de las gráficas (paleta categórica validada para daltonismo)
# ---------------------------------------------------------------------------
AZUL, NARANJA, AQUA, AMARILLO = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
COLOR_N = {10**2: AZUL, 10**3: NARANJA, 10**4: AQUA, 10**5: AMARILLO}
MARCADOR_N = {10**2: "o", 10**3: "s", 10**4: "D", 10**5: "^"}   # identidad no solo por color
TINTA, TINTA_2, GRIS = "#0b0b0b", "#52514e", "#8a8984"

plt.rcParams.update({
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
    "axes.edgecolor": "#c9c8c2", "axes.labelcolor": TINTA_2, "axes.titlecolor": TINTA,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.labelsize": 10,
    "xtick.color": TINTA_2, "ytick.color": TINTA_2, "text.color": TINTA,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e5e0", "grid.linewidth": 0.8,
    "legend.frameon": False, "legend.fontsize": 9, "font.size": 10,
    "lines.linewidth": 2, "lines.markersize": 7,
})

# %% [markdown]
# ### 7.1 Tiempo de ejecución vs. tamaño de entrada $N$
#
# La línea de Las Vegas es el tiempo medio y la franja sombreada va del percentil 5 al 95, es
# decir, el rango de la variable aleatoria $T$. Monte Carlo se muestra con $k = 10$ y $k = 50$.

# %%
filas_lv = [f for f in filas if f["k"] is None]
fig, ax = plt.subplots(figsize=(8.5, 5.2))

ax.fill_between(TAMANOS, [f["t_p5_ms"] for f in filas_lv], [f["t_p95_ms"] for f in filas_lv],
                color=AZUL, alpha=0.15, linewidth=0, label="Las Vegas: percentiles 5–95")
ax.plot(TAMANOS, [f["t_media_ms"] for f in filas_lv], color=AZUL, marker="o",
        label="Las Vegas: Quicksort aleatorizado (media)")

for k, estilo in [(K_REFERENCIA, "-"), (50, "--")]:
    serie = [f for f in filas_mc if f["k"] == k]
    ax.plot(TAMANOS, [f["t_media_ms"] for f in serie], color=NARANJA, linestyle=estilo,
            marker="s", label=f"Monte Carlo: muestreo, k = {k} (media)")

# Etiquetas directas solo en el extremo derecho
lv_final = filas_lv[-1]["t_media_ms"]
ax.annotate(f"{lv_final:,.0f} ms", (TAMANOS[-1], lv_final), xytext=(8, 0),
            textcoords="offset points", va="center", color=TINTA_2, fontsize=9)
for k in (K_REFERENCIA, 50):
    v = next(f["t_media_ms"] for f in filas_mc if f["k"] == k and f["N"] == TAMANOS[-1])
    ax.annotate(f"{v:.2f} ms (k={k})", (TAMANOS[-1], v), xytext=(8, 0),
                textcoords="offset points", va="center", color=TINTA_2, fontsize=9)

ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xticks(TAMANOS, [r"$10^2$", r"$10^3$", r"$10^4$", r"$10^5$"])
ax.set_xlim(70, 4.5e5)
ax.set_xlabel("Tamaño de entrada N (escala logarítmica)")
ax.set_ylabel("Tiempo de ejecución (ms, escala logarítmica)")
ax.set_title("Tiempo de ejecución vs. N: Las Vegas crece con N, Monte Carlo no")
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig("grafica_tiempo_vs_N.png", dpi=150)
plt.show()

# %% [markdown]
# ### 7.2 Probabilidad de error (%) vs. número de rondas $k$ (amplificación del éxito)
#
# A la izquierda, en escala lineal, se ve qué tan rápido baja el error. A la derecha, en escala
# logarítmica, la caída exponencial se vuelve casi una recta. La línea gris punteada (×) es la
# predicción teórica exacta. Los puntos con error medido de 0 no se pueden dibujar en escala
# logarítmica. Con 2000 ensayos, "0 fallos" significa que el error real es menor a ≈ 0.19 %
# (cota superior del IC de Wilson al 95 %).

# %%
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
teo = [100 * error_teorico(k) for k in RONDAS]

for ax, logy in [(ax1, False), (ax2, True)]:
    ax.plot(RONDAS, teo, color=GRIS, linestyle=":", linewidth=2, marker="x", markersize=8,
            label="Teórico (binomial exacto)")
    for n in TAMANOS:
        serie = [f for f in filas_mc if f["N"] == n]
        ks = [f["k"] for f in serie]
        err = [f["error_pct"] for f in serie]
        if logy:   # en escala log se omiten los ceros
            ks, err = zip(*[(k, e) for k, e in zip(ks, err) if e > 0]) if any(e > 0 for e in err) else ([], [])
        ax.plot(ks, err, color=COLOR_N[n], marker=MARCADOR_N[n], label=f"N = {n:,}", alpha=0.9)
    ax.set_xticks(RONDAS)
    ax.set_xlabel("Número de rondas independientes k")
    if logy:
        ax.set_yscale("log")
        ax.set_ylim(1e-6, 100)
        ax.axhline(100 * 3 / ENSAYOS_ERROR, color=GRIS, linewidth=1, linestyle="--")
        ax.annotate("resolución del experimento (≈ 3/2000)", (50, 100 * 3 / ENSAYOS_ERROR),
                    xytext=(0, 4), textcoords="offset points", ha="right", fontsize=8, color=TINTA_2)
        ax.set_title("Escala logarítmica: caída exponencial")
    else:
        ax.set_ylim(bottom=0)
        k1 = 100 * error_teorico(1)
        ax.annotate(f"k = 1: ≈ {k1:.0f} % de error", (1, k1), xytext=(28, -2),
                    textcoords="offset points", va="center", fontsize=9, color=TINTA_2)
        ax.set_title("Escala lineal")
    ax.set_ylabel("Probabilidad de error (%)")
ax1.legend(loc="upper right")
fig.suptitle(f"Amplificación del éxito en Monte Carlo (tolerancia ε = {EPSILON:.0%} del rango, "
             f"s = {TAM_MUESTRA}, {ENSAYOS_ERROR} ensayos por punto)", fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig("grafica_error_vs_k.png", dpi=150)
plt.show()

# %% [markdown]
# ### 7.3 Extra: el tiempo de Las Vegas es una variable aleatoria
#
# Distribución de $T$ para $N = 10^4$: con la **misma entrada**, cada ejecución tarda distinto
# porque los pivotes se eligen al azar. El resultado es el mismo en todas.

# %%
n_hist = 10**4
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2))
ax1.hist(tiempos_lv[n_hist], bins=25, color=AZUL, edgecolor="#fcfcfb", linewidth=1.5)
media = statistics.fmean(tiempos_lv[n_hist])
ax1.axvline(media, color=TINTA, linewidth=1.5, linestyle="--")
ax1.text(0.98, 0.95, f"media = {media:.2f} ms (línea punteada)\nmín = {min(tiempos_lv[n_hist]):.2f} · "
         f"máx = {max(tiempos_lv[n_hist]):.2f} ms", transform=ax1.transAxes, ha="right", va="top",
         fontsize=9, color=TINTA_2)
ax1.set_xlabel("Tiempo de ejecución (ms)")
ax1.set_ylabel("Frecuencia")
ax1.set_title(f"Distribución de T, N = {n_hist:,} ({len(tiempos_lv[n_hist])} ejecuciones)")

trab = [t / (n_hist * math.log2(n_hist)) for t in trabajo_lv[n_hist]]
ax2.hist(trab, bins=25, color=AZUL, edgecolor="#fcfcfb", linewidth=1.5)
ax2.set_xlabel("Trabajo / (N log₂ N)")
ax2.set_ylabel("Frecuencia")
ax2.set_title("El trabajo también varía, pero se concentra cerca de su media")
fig.tight_layout()
fig.savefig("grafica_distribucion_las_vegas.png", dpi=150)
plt.show()

# %% [markdown]
# ## 8. Resumen numérico de esta ejecución
#
# Esta celda calcula las cifras que se usan en la conclusión. Los tiempos dependen de la
# computadora; las tasas de error no, porque la semilla está fija.

# %%
def fila(n, k=None):
    return next(f for f in filas if f["N"] == n and f["k"] == k)


n_max = TAMANOS[-1]
lv, mc = fila(n_max), fila(n_max, K_REFERENCIA)
print(f"• N = {n_max:,}: Las Vegas tarda {lv['t_media_ms']:.1f} ms en promedio "
      f"(entre {lv['t_min_ms']:.1f} y {lv['t_max_ms']:.1f} ms); Monte Carlo con k = {K_REFERENCIA} tarda "
      f"{mc['t_media_ms']:.3f} ms → {lv['t_media_ms'] / mc['t_media_ms']:,.0f}× más rápido.")
print(f"• Memoria pico adicional con N = {n_max:,}: Las Vegas {lv['memoria_pico_kb']:.0f} KB "
      f"(copia O(N)) vs. Monte Carlo {mc['memoria_pico_kb']:.1f} KB (O(k + s)).")
crece_lv = fila(TAMANOS[-1])["t_media_ms"] / fila(TAMANOS[0])["t_media_ms"]
crece_mc = fila(TAMANOS[-1], K_REFERENCIA)["t_media_ms"] / fila(TAMANOS[0], K_REFERENCIA)["t_media_ms"]
print(f"• De N = 10² a 10⁵ (×1000), el tiempo de Las Vegas crece ×{crece_lv:,.0f} y el de Monte Carlo ×{crece_mc:.2f}.")
cruce = [n for n in TAMANOS if fila(n)["t_media_ms"] < fila(n, K_REFERENCIA)["t_media_ms"]]
if cruce:
    print(f"• Para N = {', '.join(f'{n:,}' for n in cruce)}, Las Vegas es MÁS RÁPIDO que Monte Carlo (k = {K_REFERENCIA}): "
          f"con entradas chicas, muestrear no conviene.")
for k in RONDAS:
    errs = [fila(n, k)["error_pct"] for n in TAMANOS]
    print(f"• k = {k:>2}: error medido entre {min(errs):.2f} % y {max(errs):.2f} % "
          f"(teórico {100 * error_teorico(k):.3g} %)")
cv = [fila(n)["t_desv_ms"] / fila(n)["t_media_ms"] * 100 for n in TAMANOS]
print(f"• Coeficiente de variación del tiempo de Las Vegas: "
      + ", ".join(f"N={n:,}: {c:.1f} %" for n, c in zip(TAMANOS, cv)))
print(f"• Coeficiente de variación del TRABAJO de Las Vegas (solo depende de los pivotes): "
      + ", ".join(f"N={n:,}: {fila(n)['trabajo_cv_pct']:.1f} %" for n in TAMANOS))
print(f"• Las Vegas: {sum(f['ejecuciones'] for f in filas_lv)} ejecuciones, error 0 % en todas.")

# %% [markdown]
# ## 9. Conclusión analítica
#
# **Qué mostraron los datos** (cifras de la sección 8; los tiempos cambian según la computadora).
#
# 1. **Las Vegas nunca se equivocó**: en sus 615 ejecuciones devolvió la mediana exacta. Lo que
#    varía es el **tiempo**. Con la misma entrada, cada ejecución tarda distinto (con $N=10^5$,
#    entre ≈ 190 y ≈ 235 ms; histograma 7.3). La media crece como $O(N\log N)$: al multiplicar $N$
#    por 1000, el tiempo subió del orden de 2 000 veces, cerca de lo que predice el modelo
#    ($1000 \cdot \log 10^5 / \log 10^2 = 2500$). El **trabajo** (comparaciones), que solo
#    depende de los pivotes, varía cada vez menos al crecer $N$: su coeficiente de variación baja
#    de ≈ 7 % con $N=10^2$ a ≈ 2 % con $N=10^5$. La variable aleatoria se concentra alrededor de su
#    media y el peor caso $O(N^2)$ es tan improbable que nunca apareció. El *tiempo* varía un poco
#    más (≈ 3–25 % según la corrida y el tamaño) porque además le afectan el sistema operativo y la caché. Además necesita memoria $O(N)$ (≈ 780 KB con $N=10^5$) para no
#    modificar la entrada.
# 2. **El tiempo de Monte Carlo casi no depende de $N$**: solo lee $k\cdot s$ elementos. Entre
#    $N=10^2$ y $10^4$ el tiempo fue prácticamente el mismo (≈ 0.12 ms con $k=10$). Con $N=10^5$
#    subió un poco (≈ 0.18–0.23 ms), no por el algoritmo sino porque los accesos aleatorios a un arreglo grande
#    ya no caben en la memoria caché del procesador. Aun así fue **del orden de 1 000 veces más rápido** que
#    Las Vegas, y su memoria (≈ 1 KB) no depende de $N$.
# 3. **La amplificación funciona como predice la teoría**: con una sola ronda falla ≈ 30 % de las
#    veces (teórico 31 %). Con $k=5$ baja a ≈ 4–7 %, con $k=10$ a ≈ 1–1.5 %, con $k=20$ casi
#    nunca falla (1 fallo en 8 000 ensayos; teórico 0.04 %) y con $k=50$ no hubo ningún fallo
#    (teórico ≈ $2\times10^{-6}$ %). Cada vez que se duplica $k$, el error se divide entre un factor
#    cada vez mayor: es la **caída exponencial** de la cota de Chernoff, que en la gráfica
#    logarítmica se ve casi como una recta. El error **no depende de $N$**. La única excepción es
#    $N=10^2$, donde la banda de ±5 posiciones incluye 11 de 100 elementos (11 % en lugar del 10 %)
#    y por eso el error medido sale un poco menor.
# 4. **La velocidad no es gratis en todos los casos**: con $N=10^2$, Las Vegas fue tan rápido o
#    *más rápido* que Monte Carlo con $k=10$ (ambos ≈ 0.1 ms), porque muestrear $k\cdot s = 1010$
#    elementos es más trabajo que ordenar 100. Ahí Monte Carlo no ahorra tiempo y además puede
#    equivocarse. Solo conviene cuando $N \gg k\cdot s$.
#
# **¿Cuándo conviene sacrificar la certeza por velocidad?** Cuando se cumplen tres condiciones:
# (a) los datos son tan grandes, o el plazo tan corto, que la solución exacta no cabe en el tiempo
# o la memoria disponibles; (b) una respuesta *aproximadamente* correcta tiene casi el mismo valor
# que la exacta; y (c) la probabilidad de error se puede llevar a un nivel despreciable subiendo
# $k$, que cuesta poco. Casos reales:
#
# * **Bases de datos y big data:** los optimizadores de consultas (PostgreSQL con `ANALYZE`) y
#   Spark (`approxQuantile`) estiman medianas y percentiles a partir de muestras para elegir un
#   plan de ejecución. Recorrer millones de filas solo para elegir un plan costaría más que la
#   consulta misma.
# * **Monitoreo en tiempo real:** las latencias p50/p99 de un servidor se calculan con
#   estimadores aproximados (t-digest, muestreo) porque los datos llegan sin parar y no se pueden
#   guardar ni ordenar completos.
# * **Criptografía:** al generar llaves RSA se usa Miller-Rabin (Monte Carlo). Con 40 rondas, la
#   probabilidad de aceptar un compuesto es menor a $4^{-40}\approx 10^{-24}$, mucho menor que la
#   probabilidad de una falla del hardware.
# * **Sistemas con plazo duro** (videojuegos, control, trading de alta frecuencia): una respuesta
#   buena que llega a tiempo vale más que una perfecta que llega tarde. Un tiempo acotado
#   (Monte Carlo) es más fácil de garantizar que un tiempo aleatorio (Las Vegas).
# * **Elegir pivotes:** algoritmos como Floyd-Rivest y el "median-of-3/9" de las bibliotecas
#   estándar usan una mediana *estimada* para acelerar un algoritmo que sigue siendo exacto.
#
# **¿Cuándo NO conviene?** Cuando un error, por raro que sea, tiene un costo inaceptable o
# no se puede detectar: contabilidad y facturación, cálculos legales o médicos, verificar una firma
# o una transacción. En esos casos se paga el tiempo de Las Vegas, o se usa un esquema mixto:
# Monte Carlo propone un candidato y una **verificación exacta** en $O(N)$ lo confirma (si
# falla, se repite). Ese esquema convierte Monte Carlo en Las Vegas.
#
# **En resumen:** Las Vegas fija la *calidad* de la respuesta y deja variar el *tiempo*; Monte
# Carlo fija el *tiempo* y deja variar la *calidad*. Gracias a la amplificación, unas cuantas
# rondas más bastan para que el error de Monte Carlo sea despreciable, mientras que el tiempo de
# Las Vegas sigue creciendo con $N$.
