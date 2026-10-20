from pydantic import BaseModel, Field
from typing import Dict, List, Tuple, Optional, Any


class AutomataRequest(BaseModel):
    tabla: Dict[str, Dict[str, Any]]
    estado_inicial: str
    estados_finales: List[str]
    cadenas: List[str]


class CodePayload(BaseModel):
    codigo: str


class GraphSearchRequest(BaseModel):
    adj_list: Dict[str, List[Tuple[str, float]]]
    coords: Dict[str, Tuple[float, float]]
    origin: str
    destination: str
    max_visits: Optional[int] = None


class AlgorithmRequest(BaseModel):
    graph: Dict[str, Dict[str, float]]
    origin: Optional[str] = None
    destination: Optional[str] = None
