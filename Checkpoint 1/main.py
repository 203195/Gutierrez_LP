from fastapi import FastAPI
from app.routers import automatas_router, logistics_router, performance_router

app = FastAPI(
    title="Plataforma Integrada de Computación Teórica y Algoritmos",
    description="Backend consolidado para el Reto Integrador (Autómatas, Optimización y Complejidad)",
    version="1.0.0"
)

app.include_router(automatas_router.router, prefix="/api/v1/lenguajes", tags=["Lenguajes y Reglas"])
app.include_router(logistics_router.router, prefix="/api/v1/logistica", tags=["Logística y Optimización"])
app.include_router(performance_router.router, prefix="/api/v1/performance", tags=["Performance de Algoritmos"])

@app.get("/")
def root():
    return {
        "status": "online",
        "mensaje": "Servidor backend del Reto Integrador iniciado correctamente."
    }
