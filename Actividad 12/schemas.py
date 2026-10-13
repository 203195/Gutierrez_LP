from pydantic import BaseModel
from typing import List, Dict, Tuple, Optional

class GraphSearchRequest(BaseModel):
    adj_list: Dict[str, List[Tuple[str, float]]]
    coords: Dict[str, Tuple[float, float]]
    origin: str
    destination: str
    max_visits: Optional[int] = None

class SearchResponse(BaseModel):
    total_visited_nodes: int
    solution_found: bool
    solution_path: List[str]
    time_complexity_tn: str
    space_complexity_sn: str
