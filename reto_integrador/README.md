# ALGORA · Sistema Integrador de Teoría de la Computación y Optimización

## Bloque de identificación

| Campo | Valor |
|---|---|
| **Nombre del proyecto** | **ALGORA** — Sistema Integrador (Teoría y Optimización) |
| **Equipo** | Equipo 6 |
| **Integrantes** | Daniel Ricardo Gutiérrez Gorospe (203195) · Ana Nickole Cisneros Herrera (203477) |
| **Materia** | Lenguajes de Computación |
| **Profesor** | Paulo Daniel Vázquez Mora |
| **Institución** | Universidad Iberoamericana Puebla — Ingeniería en Sistemas Computacionales |
| **Entrega / revisión técnica** | 1 de diciembre de 2026 |
| **Versión** | 2.0.0 |

---

## Índice

1. [Descripción general](#1-descripción-general)
2. [Arquitectura](#2-arquitectura)
3. [Módulos algorítmicos](#3-módulos-algorítmicos)
4. [Explicabilidad asistida por IA](#4-explicabilidad-asistida-por-ia)
5. [Instrumentación de métricas](#5-instrumentación-de-métricas)
6. [Validación con Pydantic y manejo de errores](#6-validación-con-pydantic-y-manejo-de-errores)
7. [Interfaz de usuario](#7-interfaz-de-usuario)
8. [Instalación y despliegue](#8-instalación-y-despliegue)
9. [Pruebas automáticas](#9-pruebas-automáticas)
10. [Referencia de la API](#10-referencia-de-la-api)
11. [Correspondencia con la rúbrica](#11-correspondencia-con-la-rúbrica)

Para la revisión técnica de 10 minutos hay un guion paso a paso en [`docs/GUIA_DEFENSA.md`](docs/GUIA_DEFENSA.md).

---

## 1. Descripción general

ALGORA es una plataforma web para que un principiante experimente con los temas centrales del curso. Cada módulo ejecuta un algoritmo **determinista** en el backend, mide su tiempo (ms) y su memoria (KB) reales y regresa una **traza JSON**. La interfaz dibuja esa traza (autómatas, grafos, gráficas) y una capa de IA la traduce a lenguaje sencillo. Si la IA no está disponible, una plantilla determinista toma su lugar automáticamente.

| # | Módulo | Qué demuestra |
|---|---|---|
| 1 | Autómatas | Regex → AFN-ε (Thompson) → AFD (subconjuntos) y prueba de cadenas con traza de estados |
| 2 | Grafos | A*, Dijkstra, BFS y DFS comparados en vivo: camino, costo, nodos expandidos, ms y KB |
| 3 | Complejidad / P vs NP | Auditoría estática de bucles con `ast` + TSP exacto O(n!) vs TSP voraz O(n²) |
| 4 | Corte de varillas | Tabulación O(n²) con reconstrucción de cortes vs recursión ingenua O(2ⁿ) |
| 5 | Probabilistas | Miller-Rabin (Monte Carlo, k rondas) vs Quicksort aleatorizado (Las Vegas) |
| IA | Explicabilidad | Traza JSON → explicación para principiantes, con guardia anti-alucinación y respaldo |

**Tecnologías:** Python 3.10+ · FastAPI · Pydantic v2 · httpx · pytest | React 18 · Vite 5 · Tailwind CSS · Recharts · dagre.

---

## 2. Arquitectura

```text
reto_integrador/
├── backend/
│   ├── app/
│   │   ├── main.py              # Ensambla la app: CORS, manejadores de error, routers, build estático
│   │   ├── core/
│   │   │   ├── config.py        # Variables de entorno (.env): proveedor LLM, CORS
│   │   │   ├── errors.py        # ErrorDominio + manejadores JSON (400/422/500) en español
│   │   │   └── metrics.py       # medir(): time.perf_counter (ms) + tracemalloc (KB)
│   │   ├── schemas/             # Contratos Pydantic de ENTRADA (estrictos) y SALIDA (response_model)
│   │   │   ├── comun.py  automatas.py  grafos.py  complejidad.py
│   │   │   └── varillas.py  probabilistas.py  ia.py
│   │   ├── services/            # Algoritmos puros: no importan FastAPI
│   │   │   ├── automatas.py     # Shunting-yard, Thompson, subconjuntos, simulación
│   │   │   ├── grafos.py        # A*, Dijkstra, BFS, DFS, generador de grafos
│   │   │   ├── complejidad.py   # Auditor AST (NodeVisitor)
│   │   │   ├── tsp.py           # TSP exacto y voraz + experimento
│   │   │   ├── varillas.py      # Tabulación y recursión ingenua
│   │   │   ├── probabilistas.py # Miller-Rabin, Quicksort Las Vegas / determinista
│   │   │   ├── explicador.py    # Cliente LLM, guardia anti-alucinación, fallback
│   │   │   └── plantillas.py    # Explicaciones deterministas por módulo
│   │   └── routers/             # Controladores REST delgados (uno por módulo)
│   ├── tests/                   # 58 pruebas pytest
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Navegación, estado del backend, interruptor de desconexión del LLM
│   │   ├── services/api.js      # Cliente HTTP único + normalización de errores
│   │   ├── hooks/usePeticion.js # Estado {datos, cargando, error} uniforme
│   │   ├── components/          # ui.jsx (spinners, errores), DiagramaAutomata, ExplicacionIA
│   │   └── modules/             # Una vista por módulo
│   └── package.json
├── docs/GUIA_DEFENSA.md
├── MANUAL_DESPLIEGUE.md
└── README.md
```

### Flujo de una petición

```text
React (módulo) ──POST JSON──► Router FastAPI ──valida──► Schema Pydantic (strict, extra=forbid)
                                   │                          │ 422 si falla
                                   ▼                          ▼
                             core.metrics.medir(servicio, …)  → tiempo_ms (perf_counter) + memoria_kb (tracemalloc)
                                   │
                                   ▼
                             services/<módulo>.py  (algoritmo puro, lanza ErrorDominio → 400)
                                   │
                                   ▼
                             response_model Pydantic valida la SALIDA ──► JSON (traza determinista)
                                   │
React dibuja la traza ◄────────────┘ ──► "Explicar con IA" ──► /ia/explicar ──► LLM o plantilla
```

### Desacoplamiento

* **Servicios** (`services/`) no conocen HTTP ni Pydantic: reciben tipos de Python y devuelven diccionarios. Se pueden probar o reutilizar sin servidor (así lo hacen las pruebas unitarias).
* **Routers** (`routers/`) solo traducen HTTP ⇄ servicio: validan con el esquema, llaman a `medir(...)` y regresan el resultado. Ninguno tiene lógica algorítmica.
* **Esquemas** (`schemas/`) son el contrato público. FastAPI los publica en OpenAPI (`/docs`).
* **Frontend** solo conoce la API REST a través de `services/api.js`. Cambiar el backend de servidor es cambiar una variable de entorno (`VITE_API_URL`).

---

## 3. Módulos algorítmicos

### Módulo 1 — Autómatas (`POST /api/v1/automatas/regex`)

1. **Análisis léxico**: tokeniza la regex (literales, `ε`, operadores, escapes con `\`).
2. **Concatenación explícita**: inserta `·` donde hay concatenación implícita.
3. **Shunting-yard**: convierte a notación postfija respetando la precedencia `*,+,?` > `·` > `|`.
4. **Thompson**: cada operador crea un fragmento con transiciones ε → **AFN-ε**.
5. **Subconjuntos**: ε-cerradura + mover → **AFD** (cada estado `Dk` es un conjunto de estados del AFN).
6. **Simulación**: cada cadena se recorre en el AFD y se guarda la traza `δ(Di, símbolo) = Dj ≡ {q…}`; se informa si fue aceptada y por qué.

Errores de sintaxis (paréntesis sin cerrar, operador sin operando, grupo vacío) regresan **400** con un mensaje claro. Las pruebas comparan el AFD contra el motor `re` de Python para verificar que acepta exactamente lo mismo.

### Módulo 2 — Grafos (`POST /api/v1/grafos/comparar`, `POST /api/v1/grafos/aleatorio`)

| Algoritmo | Estructura | Garantía | Complejidad |
|---|---|---|---|
| A* | cola de prioridad con f = g + h | óptimo si h es admisible | O((V+E) log V) |
| Dijkstra | cola de prioridad con g | óptimo (pesos ≥ 0) | O((V+E) log V) |
| BFS | cola FIFO | mínimo número de aristas, **no** de costo | O(V+E) |
| DFS | pila | algún camino, sin garantía | O(V+E) |

* h(n) = distancia euclidiana al destino. El backend **verifica la admisibilidad** (`heuristica_admisible`): ningún peso es menor que la distancia en línea recta entre sus extremos.
* El generador crea grafos geométricos conexos (k vecinos más cercanos + unión de componentes) con pesos = distancia × [1.0, 1.6].
* Para cada algoritmo se reporta camino, costo, nodos expandidos, orden de visita (para animarlo), tiempo (mediana de 7 corridas) y memoria pico. Se marca cuáles alcanzaron el costo óptimo.

### Módulo 3 — Complejidad y P vs NP

**Auditoría estática** (`POST /api/v1/complejidad/auditar`): el código del usuario se convierte en árbol con `ast.parse` y se recorre con un `ast.NodeVisitor`. **Nunca se ejecuta.**

* Cada `for`/`while`/comprensión aporta un factor a las líneas que contiene; la cota de una línea es el producto de los factores que la rodean (2 bucles anidados → O(n²)).
* `range(constante)` → O(1); `permutations(...)` → n!; `while` con `i //= 2`, `i *= 2` o búsqueda binaria (`mid = (lo+hi)//2` y reasignación de `lo`/`hi`) → log n.
* Detecta recursión; con 2 o más llamadas recursivas advierte un posible O(2ⁿ).
* Regresa la cota por línea, por bucle, por función y la global, además del número de nodos del AST.

**Prueba empírica del TSP** (`POST /api/v1/complejidad/tsp`): para n = 3…10 ciudades aleatorias (semilla fija):

* **Exacto**: fija la ciudad 0 y evalúa las (n−1)! permutaciones → O(n·n!). Se limita a n ≤ 10.
* **Voraz** (vecino más cercano): n pasos × n candidatos → O(n²). Rápido, pero no siempre óptimo.
* Se reporta tiempo, memoria, rutas evaluadas, costo y **razón de aproximación** (voraz / óptimo).
* El auditor AST se aplica al **código fuente real** de ambas funciones (`inspect.getsource`) y obtiene `O(n! · n)` y `O(n^2)`. Así la cota estática y la medición empírica se validan entre sí.

### Módulo 4 — Corte de varillas (`POST /api/v1/varillas/resolver`, `POST /api/v1/varillas/benchmark`)

* **Tabulación (bottom-up)**: `r[j] = max(p[i] + r[j−i])` para j = 1…n. Guarda en `s[j]` el primer corte óptimo y **reconstruye** la solución (n → n − s[n] → …). Hace 1 + 2 + … + n operaciones → **O(n²)**.
* **Recursión ingenua**: recalcula subproblemas; hace exactamente **2ⁿ llamadas** (verificado en las pruebas) → **O(2ⁿ)**. Se ejecuta solo con n ≤ 20.
* Se comprueba que ambos dan el mismo ingreso, y se verifica contra la tabla 15.1 de Cormen et al.
* El benchmark grafica ms y número de llamadas/operaciones para n = 1…20 en escala logarítmica.

### Módulo 5 — Probabilistas (`POST /api/v1/probabilistas/miller-rabin`, `POST /api/v1/probabilistas/benchmark`)

**Monte Carlo — Miller-Rabin con k rondas.** Escribe n − 1 = 2ˢ·d y prueba k bases aleatorias. Si una base es *testigo*, n es compuesto con certeza. Si ninguna lo es, n es "probablemente primo" con error ≤ 4⁻ᵏ. Para medir el error real se usa como verdad Miller-Rabin determinista con las primeras 13 bases primas, que es exacto para n < 3.3 × 10²⁴. `n` viaja como **texto** porque JavaScript pierde precisión arriba de 2⁵³.

**Las Vegas — Quicksort aleatorizado.** El pivote se elige al azar: el resultado **siempre** es correcto y el tiempo es una variable aleatoria con E[T] = O(n log n). Se compara con el quicksort determinista (pivote fijo), que con entrada ordenada hace n(n−1)/2 comparaciones, O(n²).

**Benchmark en vivo:**
* Error empírico de Miller-Rabin para k = 1…8 sobre compuestos con muchos "mentirosos" (91, 703, 1891, 8911, 12403, con 18–25 % de bases mentirosas). Incluye **intervalo de confianza del 95 % (Wilson)** y la cota teórica 4⁻ᵏ.
* Distribución del tiempo del quicksort aleatorizado (histograma), 100 % de respuestas correctas, y comparaciones contra el determinista.

---

## 4. Explicabilidad asistida por IA

`POST /api/v1/ia/explicar` recibe `{ modulo, traza, simular_desconexion }`, donde `traza` es la respuesta JSON del módulo.

```text
traza JSON ──► compactar (listas ≤ 12 elementos, ≤ 7000 caracteres)
           ──► ¿desconexión simulada? ¿hay proveedor configurado? ──no──► PLANTILLA
           ──► LLM (temperatura 0, prompt con reglas: usar SOLO datos del JSON, ≤ 180 palabras)
           ──► ¿timeout / error HTTP / respuesta vacía? ──sí──► PLANTILLA
           ──► guardia anti-alucinación: ¿todo número del texto existe en la traza? ──no──► PLANTILLA
           ──► explicación del LLM
```

* **Sin alucinaciones.** El prompt prohíbe inventar datos y, además, se verifica: cada número que el LLM escribe debe aparecer en la traza, ser un conteo de alguna lista de la traza (p. ej. "14 estados") o ser un entero entre 0 y 10. Se tolera el redondeo. Si aparece una cifra inventada, la respuesta se descarta y se usa la plantilla.
* **Respaldo (fallback).** `services/plantillas.py` tiene una plantilla determinista por módulo que construye la explicación solo con campos de la traza. La respuesta indica `fuente: "llm" | "plantilla"` y el `motivo_respaldo`.
* **Simular desconexión.** El botón **"Simular desconexión"** del encabezado llama a `POST /api/v1/ia/conexion` y, desde ese momento, todas las explicaciones usan la plantilla. También se puede mandar `simular_desconexion: true` en una sola petición.
* **Proveedores soportados** (archivo `backend/.env`; ver `.env.example`): Anthropic (Claude) o cualquier API compatible con OpenAI (OpenAI, Groq, Google Gemini, **Ollama local sin API key**). Sin configuración, el sistema funciona completo en modo plantilla.

---

## 5. Instrumentación de métricas

`app/core/metrics.py` → `medir(funcion, *args, repeticiones=k)`:

1. **Tiempo**: ejecuta la función `k` veces con `time.perf_counter()` (reloj monotónico de alta resolución) y reporta la **mediana en ms**.
2. **Memoria**: ejecuta una vez más con `tracemalloc` activo (`reset_peak` → función → `get_traced_memory`) y reporta el **pico en KB**.

Se separan las dos fases porque `tracemalloc` intercepta cada asignación y haría ver el código más lento. Como `tracemalloc` es global al proceso, un `threading.Lock` evita que dos peticiones simultáneas mezclen mediciones.

`ast` se usa de forma real en el Módulo 3: `ast.parse` + `ast.NodeVisitor` (`visit_For`, `visit_While`, `visit_ListComp`, `visit_Call`, `visit_FunctionDef`) y `ast.walk` para contar nodos.

---

## 6. Validación con Pydantic y manejo de errores

* Todas las entradas heredan de `EntradaEstricta`: `strict=True` (sin coerción; `"8"` **no** se acepta como entero), `extra="forbid"` (un campo desconocido → 422) y `str_strip_whitespace=True`.
* Restricciones declarativas: `min_length`, `max_length`, `ge`, `le`, `gt`, `pattern` (IDs de nodo `^[A-Za-z0-9_]+$`, números grandes `^[0-9]+$`), `Literal` para opciones cerradas y `allow_inf_nan=False`.
* Validadores de campo y de modelo para reglas de negocio: caracteres prohibidos en la regex, origen/destino existentes, precios no negativos, compuestos que no sean primos, presupuestos de cómputo (n! y 2ⁿ acotados).
* **Todas las salidas** se declaran con `response_model` (modelos con `extra="forbid"`), así FastAPI valida que cada endpoint cumpla su contrato.
* Errores uniformes en español:

```json
// 422 — validación de esquema
{ "error": "Entrada inválida", "detalles": [{ "campo": "longitud", "mensaje": "Debe ser un número entero." }] }
// 400 — entrada válida en tipos pero imposible para el algoritmo
{ "error": "Paréntesis de apertura sin cierre en la posición 0.", "detalles": [] }
```

---

## 7. Interfaz de usuario

* **Autómatas**: diagramas SVG del AFN-ε y del AFD (acomodo por capas con dagre), tabla de transiciones y animación paso a paso de la traza. Resalta a la vez el estado del AFD y su conjunto de estados del AFN.
* **Grafos**: lienzo con el grafo, animación del orden de expansión de cada algoritmo, camino resaltado, tabla comparativa y 4 gráficas de barras (ms, KB, costo, expandidos). Clic en un nodo = nuevo origen; Shift + clic = nuevo destino.
* **Complejidad**: editor con ejemplos, código anotado línea por línea con su cota, gráfica log de tiempo vs n del TSP, tabla y dibujo de las rutas exacta y voraz.
* **Varillas**: varilla cortada a escala, tabla DP con la ruta de reconstrucción resaltada y gráficas log del benchmark.
* **Probabilistas**: traza de rondas de Miller-Rabin, gráfica de error vs k (con IC 95 % y cota teórica) e histograma de tiempos del quicksort.
* **Retroalimentación**: cada botón muestra un *spinner* mientras espera; los errores aparecen en un recuadro rojo con el campo y el motivo. Si el backend no responde, se indica en el encabezado.

---

## 8. Instalación y despliegue

Las instrucciones completas, con solución de problemas, están en [`MANUAL_DESPLIEGUE.md`](MANUAL_DESPLIEGUE.md). Resumen:

### Requisitos

* Python **3.10 o superior** y `pip`
* Node.js **18 o superior** y `npm`
* Git

### 1) Clonar

```bash
git clone https://github.com/203195/Gutierrez_LP.git
cd Gutierrez_LP/reto_integrador
```

### 2) Backend (terminal 1)

```bash
cd backend
python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# macOS / Linux:         source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # Windows: copy .env.example .env   (opcional: configurar LLM)
uvicorn app.main:app --reload --port 8000
```

* API: <http://127.0.0.1:8000/api/v1/salud>
* Documentación interactiva (Swagger): <http://127.0.0.1:8000/docs>

### 3) Frontend (terminal 2)

```bash
cd frontend
npm install
npm run dev
```

Abrir <http://localhost:5173>. Vite redirige `/api` al backend en el puerto 8000.

### 4) Despliegue en un solo proceso (modo presentación / producción)

```bash
cd frontend && npm install && npm run build      # genera frontend/dist
cd ../backend && uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Si existe `frontend/dist`, FastAPI lo sirve en `/`: toda la plataforma queda en <http://127.0.0.1:8000>.

### 5) (Opcional) Activar el LLM

Editar `backend/.env`, por ejemplo:

```ini
LLM_PROVIDER=anthropic
LLM_API_KEY=sk-ant-...
LLM_MODEL=claude-haiku-5-5
```

o, gratis y local con Ollama:

```ini
LLM_PROVIDER=openai
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=llama3.2
```

Reiniciar el backend. El encabezado de la interfaz muestra el proveedor y el modo activo.

---

## 9. Pruebas automáticas

```bash
cd backend
pytest -q          # 58 pruebas, < 1 s
```

| Archivo | Qué verifica |
|---|---|
| `test_automatas.py` | AFD ≡ `re.fullmatch` en 5 regex; 14 estados AFN / 5 AFD para `(a|b)*abb`; regex mal formadas → 400 |
| `test_grafos.py` | BFS minimiza saltos y Dijkstra costo; A* = Dijkstra en costo y expande ≤ nodos (10 grafos); 400/422 |
| `test_complejidad.py` | O(1), O(n), O(n²), O(n³), O(log n), O(n log n), búsqueda binaria, recursión; el código no se ejecuta; TSP exacto ≤ voraz |
| `test_varillas.py` | Tabla 15.1 de CLRS; cortes reconstruidos válidos; recursión = 2ⁿ llamadas; tipos estrictos y campos extra |
| `test_probabilistas.py` | Miller-Rabin nunca falla con primos; Carmichael detectados; quicksort siempre correcto; determinista = n(n−1)/2 |
| `test_ia.py` | Fallback sin proveedor, con desconexión simulada, con error de red y con cifras inventadas |
| `test_api.py` | Salud, JSON mal formado → 422 limpio, OpenAPI con todos los módulos |

---

## 10. Referencia de la API

Base: `/api/v1`. Todas las rutas aceptan y regresan JSON; el detalle de cada esquema está en `/docs`.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/salud` | Estado del backend |
| POST | `/automatas/regex` | Regex → AFN-ε → AFD + prueba de cadenas |
| POST | `/grafos/aleatorio` | Genera un grafo geométrico conexo |
| POST | `/grafos/comparar` | A* vs Dijkstra vs BFS vs DFS |
| POST | `/complejidad/auditar` | Auditoría estática con `ast` |
| POST | `/complejidad/tsp` | TSP exacto vs voraz para n = n_min…n_max |
| POST | `/varillas/resolver` | Tabulación + reconstrucción vs recursión |
| POST | `/varillas/benchmark` | Tiempos de ambos enfoques para n = 1…n_max |
| POST | `/probabilistas/miller-rabin` | Miller-Rabin con traza de rondas |
| POST | `/probabilistas/benchmark` | Monte Carlo (error vs k) + Las Vegas (tiempos) |
| GET | `/ia/estado` | Proveedor LLM y modo activo |
| POST | `/ia/conexion` | Simular / restablecer la desconexión del LLM |
| POST | `/ia/explicar` | Traza → explicación (LLM o plantilla) |

Ejemplo:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/automatas/regex \
     -H "Content-Type: application/json" \
     -d '{"regex": "(a|b)*abb", "cadenas": ["abb", "ab"]}'
```

---

## 11. Correspondencia con la rúbrica

| Criterio | Evidencia en el proyecto |
|---|---|
| **1.1** Desacoplamiento y modularidad | `routers/` (controladores REST) separados de `services/` (algoritmos puros) y `schemas/`; frontend solo vía `services/api.js` |
| **1.2** Esquemas Pydantic | `EntradaEstricta` (`strict`, `extra="forbid"`), validadores, `response_model` en **todos** los endpoints; errores 422 en español |
| **1.3** Métricas | `core/metrics.py`: `time.perf_counter` (ms) y `tracemalloc` (KB) en cada módulo; `ast` en `services/complejidad.py` |
| **2.1** Autómatas | `services/automatas.py` + `ModuloAutomatas.jsx` (diagramas, traza animada) |
| **2.2** Grafos | `services/grafos.py` + `ModuloGrafos.jsx` (animación, tabla y 4 gráficas) |
| **2.3** Complejidad / P vs NP | `services/complejidad.py` (auditor AST) + `services/tsp.py` (O(n!) vs O(n²)) |
| **3.1** Corte de varillas | `services/varillas.py` (tabulación + reconstrucción vs recursión) + benchmark |
| **3.2** Probabilistas | `services/probabilistas.py` (Miller-Rabin k rondas, Quicksort Las Vegas) + benchmark en vivo |
| **4.1** Generación didáctica (LLM) | `services/explicador.py` (prompt restringido, temperatura 0, guardia anti-alucinación) |
| **4.2** Fallback | `services/plantillas.py` + botón "Simular desconexión" + `/ia/conexion` |
| **5.1** Visualización | SVG de autómatas y grafos, Recharts (barras, líneas log, histograma, barras de error) |
| **5.2** Errores y feedback | `BotonCarga`/`Spinner`, `MensajeError` con campo y motivo, indicador de backend |
| **6.1** Repositorio | Repositorio único `203195/Gutierrez_LP`, compartido con `p.daniel.vazquez@gmail.com` |
| **6.2** Documentación | Este README, `MANUAL_DESPLIEGUE.md` y `docs/GUIA_DEFENSA.md` |
