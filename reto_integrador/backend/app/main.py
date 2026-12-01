"""Punto de entrada de la API de ALGORA.

La aplicación solo ensambla piezas:
  core/      → configuración, métricas (perf_counter + tracemalloc) y manejo de errores
  schemas/   → contratos Pydantic de entrada/salida (validación estricta)
  services/  → algoritmos puros, sin dependencia de FastAPI
  routers/   → controladores REST delgados (uno por módulo)

Documentación interactiva: http://127.0.0.1:8000/docs
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import ORIGENES_CORS
from app.core.errors import registrar_manejadores
from app.routers import automatas, complejidad, grafos, ia, probabilistas, varillas

PREFIJO = "/api/v1"

app = FastAPI(
    title="ALGORA · Sistema Integrador de Teoría de la Computación y Optimización",
    description=(
        "API del Proyecto Integrador de Lenguajes de Computación (IBERO Puebla). "
        "Cinco módulos algorítmicos deterministas con métricas reales de tiempo (ms) y memoria (KB), "
        "más una capa de explicabilidad asistida por IA con respaldo determinista."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENES_CORS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

registrar_manejadores(app)

for modulo in (automatas, grafos, complejidad, varillas, probabilistas, ia):
    app.include_router(modulo.router, prefix=PREFIJO)


@app.get(f"{PREFIJO}/salud", tags=["Sistema"], summary="Verifica que el backend esté en línea")
def salud() -> dict:
    return {"estado": "en línea", "version": app.version}


# Despliegue en un solo proceso: si existe el build del frontend (npm run build), FastAPI lo sirve
# en "/" y toda la plataforma queda disponible en http://127.0.0.1:8000.
_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _DIST.is_dir():
    app.mount("/", StaticFiles(directory=_DIST, html=True), name="frontend")
