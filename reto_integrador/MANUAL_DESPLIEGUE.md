# Manual de despliegue y operación — ALGORA

## Bloque de identificación

* **Proyecto:** ALGORA — Sistema Integrador (Teoría y Optimización)
* **Equipo 6:** Daniel Ricardo Gutiérrez Gorospe (203195) · Ana Nickole Cisneros Herrera (203477)
* **Materia:** Lenguajes de Computación — IBERO Puebla
* **Fecha:** 1 de diciembre de 2026

---

## 1. Requisitos

| Herramienta | Versión mínima | Verificar con |
|---|---|---|
| Python | 3.10 | `python --version` |
| pip | incluido con Python | `pip --version` |
| Node.js | 18 | `node --version` |
| npm | incluido con Node | `npm --version` |
| Git | cualquiera | `git --version` |

Puertos usados: **8000** (backend) y **5173** (frontend en desarrollo).

## 2. Obtener el código

```bash
git clone https://github.com/203195/Gutierrez_LP.git
cd Gutierrez_LP/reto_integrador
```

## 3. Backend (FastAPI)

### Windows (PowerShell)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1          # si PowerShell lo bloquea: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### macOS / Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Verificación:

* <http://127.0.0.1:8000/api/v1/salud> → `{"estado": "en línea", ...}`
* <http://127.0.0.1:8000/docs> → Swagger con los 13 endpoints

Pruebas: `pytest -q` dentro de `backend/` (58 pruebas).

## 4. Frontend (React + Vite)

En otra terminal:

```bash
cd frontend
npm install
npm run dev
```

Abrir <http://localhost:5173>. En desarrollo, Vite redirige `/api/*` a `http://127.0.0.1:8000`. Si el backend corre en otra dirección:

```bash
VITE_BACKEND_URL=http://192.168.0.10:8000 npm run dev
```

## 5. Despliegue en un solo proceso (recomendado para la presentación)

```bash
cd frontend
npm install
npm run build                       # crea frontend/dist
cd ../backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

FastAPI detecta `frontend/dist` y sirve la interfaz en <http://127.0.0.1:8000>. La API sigue en `/api/v1` y la documentación en `/docs`. No hace falta Node durante la ejecución.

### Despliegue en un servidor (Render, Railway, VPS)

* **Comando de construcción:** `cd reto_integrador/frontend && npm ci && npm run build && cd ../backend && pip install -r requirements.txt`
* **Comando de inicio:** `cd reto_integrador/backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
* **Variables de entorno:** las de la sección 6. Si el frontend se publica aparte (p. ej. Vercel), construirlo con `VITE_API_URL=https://<backend>/api/v1` y agregar su dominio a `CORS_ORIGINS`.

## 6. Variables de entorno (`backend/.env`)

| Variable | Valores | Descripción |
|---|---|---|
| `LLM_PROVIDER` | `ninguno` (defecto), `anthropic`, `openai` | Proveedor de la capa de IA. `openai` sirve para cualquier API compatible (OpenAI, Groq, Gemini, Ollama) |
| `LLM_API_KEY` | texto | Clave del proveedor (no necesaria para Ollama local) |
| `LLM_MODEL` | texto | Modelo; por defecto `claude-haiku-5-5` (anthropic) o `gpt-4o-mini` (openai) |
| `LLM_BASE_URL` | URL | Solo para APIs compatibles con OpenAI distintas de OpenAI |
| `LLM_TIMEOUT` | segundos (defecto 20) | Tiempo máximo de espera; si se excede se usa la plantilla |
| `CORS_ORIGINS` | lista separada por comas | Orígenes permitidos (defecto: `http://localhost:5173,http://127.0.0.1:5173`) |

Sin `.env` el sistema funciona completo: la explicabilidad usa las plantillas deterministas.

**Nunca subir `.env` al repositorio** (está en `.gitignore`).

## 7. Operación: demostrar el respaldo de IA

1. Ejecutar cualquier módulo y pulsar **Explicar con IA**. La etiqueta indica si la explicación viene del LLM o de la plantilla.
2. Pulsar **Simular desconexión** en el encabezado. El botón queda en ámbar: "LLM desconectado (simulado)".
3. Volver a pulsar **Explicar con IA**: aparece "Plantilla determinista (respaldo)" con el motivo "Desconexión del LLM simulada desde la interfaz".
4. Pulsar de nuevo el botón del encabezado para restablecer la conexión.

Equivalente por API:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/ia/conexion -H "Content-Type: application/json" -d '{"simular_desconexion": true}'
```

## 8. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| Encabezado: "Backend no disponible en :8000" | El backend no está corriendo o usa otro puerto | Iniciar `uvicorn app.main:app --port 8000` en `backend/` |
| `ModuleNotFoundError: No module named 'app'` | `uvicorn` se ejecutó fuera de `backend/` | `cd backend` antes de ejecutar |
| `uvicorn: command not found` | El entorno virtual no está activo | Activar `.venv` o usar `python -m uvicorn app.main:app --port 8000` |
| Error de CORS en la consola del navegador | Se abrió el frontend desde un origen no permitido | Usar `localhost:5173` o agregar el origen a `CORS_ORIGINS` |
| "Motivo del respaldo: Fallo al consultar el LLM: HTTP 401" | API key inválida | Revisar `LLM_API_KEY` en `.env` y reiniciar el backend |
| El experimento TSP tarda varios segundos | n = 10 evalúa 362 880 rutas (es el punto del experimento) | Usar n máx ≤ 9 para una demostración rápida |
| `npm install` falla | Node < 18 | Actualizar Node.js |
