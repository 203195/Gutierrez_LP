from app.services import grafos as svc


def _grafo():
    nodos = [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 10, "y": 0}, {"id": "C", "x": 20, "y": 0}, {"id": "D", "x": 10, "y": 10}]
    aristas = [
        {"origen": "A", "destino": "C", "peso": 50},  # 1 salto, caro
        {"origen": "A", "destino": "B", "peso": 10},
        {"origen": "B", "destino": "C", "peso": 10},
        {"origen": "A", "destino": "D", "peso": 15},
    ]
    return nodos, aristas


def test_bfs_minimiza_saltos_y_dijkstra_costo():
    g, c = svc.construir_grafo(*_grafo(), dirigido=False)
    assert svc.bfs(g, c, "A", "C")["camino"] == ["A", "C"]
    assert svc.dijkstra(g, c, "A", "C")["costo"] == 20
    assert svc.a_estrella(g, c, "A", "C")["costo"] == 20


def test_a_estrella_optimo_y_expande_menos_en_grafo_aleatorio(cliente):
    for semilla in range(10):
        grafo = cliente.post("/api/v1/grafos/aleatorio", json={"n": 15, "semilla": semilla}).json()
        r = cliente.post("/api/v1/grafos/comparar", json=grafo).json()
        assert r["heuristica_admisible"]
        res = {x["algoritmo"]: x for x in r["resultados"]}
        assert res["a_estrella"]["costo"] == res["dijkstra"]["costo"] == r["costo_optimo"]
        assert res["a_estrella"]["nodos_expandidos"] <= res["dijkstra"]["nodos_expandidos"]
        for x in r["resultados"]:
            assert x["tiempo_ms"] >= 0 and x["memoria_kb"] >= 0


def test_destino_inexistente_es_422(cliente):
    nodos, aristas = _grafo()
    r = cliente.post("/api/v1/grafos/comparar", json={"nodos": nodos, "aristas": aristas, "origen": "A", "destino": "Z"})
    assert r.status_code == 422
    assert "no existe" in r.json()["detalles"][0]["mensaje"]


def test_arista_a_nodo_inexistente_es_400(cliente):
    nodos, aristas = _grafo()
    aristas.append({"origen": "A", "destino": "Q", "peso": 1})
    r = cliente.post("/api/v1/grafos/comparar", json={"nodos": nodos, "aristas": aristas, "origen": "A", "destino": "C"})
    assert r.status_code == 400


def test_peso_negativo_rechazado(cliente):
    nodos, aristas = _grafo()
    aristas[0]["peso"] = -3
    r = cliente.post("/api/v1/grafos/comparar", json={"nodos": nodos, "aristas": aristas, "origen": "A", "destino": "C"})
    assert r.status_code == 422
