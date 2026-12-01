from __future__ import annotations

from typing import Literal, Optional

from pydantic import Field, model_validator

from app.schemas.comun import EntradaEstricta, Salida

IdNodo = Field(min_length=1, max_length=12, pattern=r"^[A-Za-z0-9_]+$")
Algoritmo = Literal["a_estrella", "dijkstra", "bfs", "dfs"]


class Nodo(EntradaEstricta):
    id: str = IdNodo
    x: float = Field(ge=0, le=1000, allow_inf_nan=False)
    y: float = Field(ge=0, le=1000, allow_inf_nan=False)


class Arista(EntradaEstricta):
    origen: str = IdNodo
    destino: str = IdNodo
    peso: float = Field(gt=0, le=1_000_000, allow_inf_nan=False)


class SolicitudGrafo(EntradaEstricta):
    nodos: list[Nodo] = Field(min_length=2, max_length=60)
    aristas: list[Arista] = Field(min_length=1, max_length=400)
    dirigido: bool = False
    origen: str = IdNodo
    destino: str = IdNodo
    algoritmos: list[Algoritmo] = Field(
        default_factory=lambda: ["a_estrella", "dijkstra", "bfs", "dfs"], min_length=1, max_length=4
    )

    @model_validator(mode="after")
    def _extremos_existen(self) -> "SolicitudGrafo":
        ids = {n.id for n in self.nodos}
        if self.origen not in ids:
            raise ValueError(f"El nodo origen '{self.origen}' no existe en el grafo.")
        if self.destino not in ids:
            raise ValueError(f"El nodo destino '{self.destino}' no existe en el grafo.")
        if len(set(self.algoritmos)) != len(self.algoritmos):
            raise ValueError("La lista de algoritmos tiene repetidos.")
        return self


class SolicitudGrafoAleatorio(EntradaEstricta):
    n: int = Field(default=10, ge=4, le=26)
    semilla: int = Field(default=7, ge=0, le=1_000_000)


class NodoSalida(Salida):
    id: str
    x: float
    y: float


class AristaSalida(Salida):
    origen: str
    destino: str
    peso: float


class GrafoGenerado(Salida):
    nodos: list[NodoSalida]
    aristas: list[AristaSalida]
    dirigido: bool
    origen: str
    destino: str


class ResultadoAlgoritmo(Salida):
    algoritmo: Algoritmo
    nombre: str
    complejidad: str
    encontrado: bool
    camino: list[str]
    costo: Optional[float]
    aristas_en_camino: int
    nodos_expandidos: int
    orden_visita: list[str]
    es_optimo: Optional[bool]
    tiempo_ms: float
    memoria_kb: float
    repeticiones: int


class RespuestaGrafo(Salida):
    origen: str
    destino: str
    num_nodos: int
    num_aristas: int
    heuristica_admisible: bool
    costo_optimo: Optional[float]
    resultados: list[ResultadoAlgoritmo]
