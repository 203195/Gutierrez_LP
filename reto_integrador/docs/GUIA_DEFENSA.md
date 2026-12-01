# Guía para la revisión técnica (10 minutos) — Equipo 6

## Antes de entrar (5 min)

1. `cd reto_integrador/backend && pytest -q` → deben pasar 58 pruebas.
2. Levantar el sistema en modo presentación: `npm run build` en `frontend/` y luego `uvicorn app.main:app --port 8000` en `backend/`. Abrir <http://127.0.0.1:8000> y <http://127.0.0.1:8000/docs> en otra pestaña.
3. Confirmar que el encabezado dice **Backend en línea**.
4. Si tienen API key, configurarla en `backend/.env`. Si no, el sistema funciona con plantillas y así se demuestra el respaldo.

## Guion sugerido

| Tiempo | Qué mostrar | Criterio |
|---|---|---|
| 0:00–1:00 | `/docs`: los routers por módulo; abrir un esquema y señalar `strict`/`extra=forbid`. Árbol `routers/` vs `services/` vs `schemas/` | 1.1, 1.2 |
| 1:00–2:30 | **Autómatas**: `(a|b)*abb`, cadenas `abb, ab`. Animar la traza; mostrar que el AFD resalta Dk y el AFN su conjunto. Probar `(a|b` → error limpio | 2.1, 5.2 |
| 2:30–3:45 | **Grafos**: comparar; A* y Dijkstra ✓ con igual costo, A* expande menos; BFS más barato en saltos pero no en costo. Animar exploración | 2.2, 5.1 |
| 3:45–5:15 | **Complejidad**: ejemplo burbuja → O(n²); búsqueda binaria → O(log n). TSP n = 9 → curva roja explota; auditoría AST del propio código del backend: O(n!·n) vs O(n²) | 2.3, 1.3 |
| 5:15–6:30 | **Varillas**: n = 8 → $22 con cortes 2 + 6; tabla con la ruta de reconstrucción. Benchmark → la recursión es recta en escala log | 3.1 |
| 6:30–8:00 | **Probabilistas**: 8911 con k = 1 y distintas semillas (a veces "probable primo" → error del Monte Carlo). Benchmark: error vs k contra 4⁻ᵏ; histograma de Las Vegas al 100 % correcto | 3.2 |
| 8:00–9:30 | **IA**: "Explicar con IA" → "Simular desconexión" → repetir → plantilla + motivo. Explicar la guardia anti-alucinación | 4.1, 4.2 |
| 9:30–10:00 | README: bloque de identificación, instrucciones de despliegue, tabla de rúbrica | 6.1, 6.2 |

## Preguntas probables y respuestas cortas

**¿Por qué separan `routers` y `services`?**
El router solo traduce HTTP (valida con Pydantic, mide y responde). El servicio es Python puro: se prueba sin servidor y se podría reutilizar desde una CLI. Si mañana cambiamos FastAPI por otra cosa, los algoritmos no cambian.

**¿Qué significa `strict=True`?**
Pydantic no convierte tipos: `"8"` no se acepta como `8`, y un float no se acepta donde va un entero. Con `extra="forbid"`, cualquier campo no declarado produce 422. Además cada endpoint declara `response_model`, así que también se valida la salida.

**¿Por qué miden el tiempo sin tracemalloc?**
`tracemalloc` intercepta cada asignación de memoria y vuelve lento el código. Por eso hacemos dos fases: tiempo con `perf_counter` (mediana de varias corridas) y memoria en una corrida aparte. Además hay un `Lock` porque `tracemalloc` es global al proceso.

**¿Por qué el AFD de `(a|b)*abb` tiene 5 estados y no 4 (el mínimo)?**
La construcción de subconjuntos no minimiza: D0 y D2 son equivalentes. El resultado coincide con el ejemplo clásico del libro del Dragón (Aho et al.). Minimizar sería un paso extra (Hopcroft).

**¿Cómo garantizan que A* es óptimo?**
La heurística es la distancia euclidiana y los pesos del generador son ≥ la distancia real, así que nunca sobreestima (es admisible). El backend lo verifica y lo muestra; las pruebas confirman en 10 grafos que A* da el mismo costo que Dijkstra y expande igual o menos nodos.

**¿Por qué BFS da un camino más caro?**
BFS minimiza el número de aristas, no la suma de pesos. Solo sería óptimo si todas las aristas pesaran lo mismo.

**¿Cómo decide el auditor que un `while` es O(log n)?**
Si en su cuerpo la variable de control se divide o multiplica (`i //= 2`, `i *= 2`, `i = i // 2`) o si calcula un punto medio con dos variables de la condición y reasigna alguna de ellas (búsqueda binaria). Es una heurística estática: no ejecuta el código y puede equivocarse con casos raros. Por eso la complementamos con la medición empírica.

**¿El código que pega el usuario se ejecuta?**
No. Solo se hace `ast.parse` y se recorre el árbol. Hay una prueba que manda `os.system(...)` y verifica que no pasa nada.

**¿Por qué el TSP exacto usa tan poca memoria?**
`itertools.permutations` es un generador: produce una permutación a la vez, así que la memoria es O(n) aunque el tiempo sea O(n!).

**¿Qué tiene que ver el TSP con P vs NP?**
La versión de decisión del TSP es NP-completa: verificar una ruta es polinomial, pero no se conoce un algoritmo polinomial que encuentre la óptima. El exacto crece como n!, mientras que el voraz es O(n²) pero puede fallar (razón de aproximación > 1, en rojo en la tabla).

**¿Por qué la recursión del corte de varillas hace exactamente 2ⁿ llamadas?**
T(n) = 1 + Σ T(n−i) para i = 1…n, con T(0) = 1, cuya solución es T(n) = 2ⁿ. Lo comprueban las pruebas.

**¿Cómo reconstruyen los cortes?**
`s[j]` guarda el primer corte óptimo para la longitud j. Se parte de n, se agrega `s[n]` y se continúa con `n − s[n]` hasta llegar a 0. En la tabla se resaltan esas filas.

**¿Por qué en el benchmark el error empírico de algún k sale arriba de 4⁻ᵏ?**
Es ruido de muestreo: con 2000 pruebas y probabilidades de 10⁻⁴, uno o dos errores ya mueven mucho la proporción. Por eso mostramos el intervalo de confianza del 95 % (Wilson). La cota teórica cae dentro del intervalo. Con más ensayos el error empírico converge por debajo de la cota.

**¿Por qué usan esos compuestos (91, 703, 1891, 8911, 12403)?**
Son los que tienen más "mentirosos" fuertes (18–25 % de las bases). Con un compuesto típico, Miller-Rabin casi nunca falla y no se vería el error.

**¿Cuál es la diferencia entre Monte Carlo y Las Vegas?**
Monte Carlo: tiempo acotado y respuesta que puede ser incorrecta (Miller-Rabin). Las Vegas: respuesta siempre correcta y tiempo aleatorio (Quicksort aleatorizado). Lo muestran las dos gráficas: error vs k, e histograma de tiempos con 100 % de respuestas correctas.

**¿Cómo evitan que el LLM alucine?**
(1) El prompt le prohíbe usar datos fuera del JSON, con temperatura 0. (2) Después lo verificamos: todo número del texto debe estar en la traza, ser el tamaño de alguna lista o ser un entero entre 0 y 10. Si no, se descarta y se usa la plantilla, y se informa el motivo.

**¿Qué pasa si se cae la API del LLM?**
Cualquier error (sin clave, timeout, HTTP ≠ 200, respuesta vacía o guardia fallida) activa la plantilla determinista. Lo demostramos con el botón "Simular desconexión" o con `simular_desconexion: true` en la petición.

**¿Por qué `n` de Miller-Rabin se envía como texto?**
JavaScript representa los números como double: arriba de 2⁵³ pierde precisión. Como texto validado con `^[0-9]+$`, Python lo convierte a entero exacto.
