from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import automatas_router, logistics_router, performance_router

app = FastAPI(
    title="Backend Integrado - Reto Integrador",
    description="API REST consolidada para autómatas, optimización y análisis algorítmico",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    automatas_router.router, prefix="/api/v1/lenguajes", tags=["Lenguajes"]
)
app.include_router(
    logistics_router.router, prefix="/api/v1/logistica", tags=["Logística"]
)
app.include_router(
    performance_router.router, prefix="/api/v1/performance", tags=["Performance"]
)


@app.get("/")
def root():
    return {
        "status": "online",
        "mensaje": "Servidor backend consolidado activo y listo para llamadas.",
    }
