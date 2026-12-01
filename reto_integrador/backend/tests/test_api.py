def test_salud(cliente):
    assert cliente.get("/api/v1/salud").json()["estado"] == "en línea"


def test_json_invalido_da_error_limpio(cliente):
    r = cliente.post("/api/v1/varillas/resolver", content="{no es json", headers={"content-type": "application/json"})
    assert r.status_code == 422
    assert r.json()["error"] == "Entrada inválida"


def test_openapi_documenta_todos_los_modulos(cliente):
    rutas = cliente.get("/openapi.json").json()["paths"]
    for ruta in [
        "/api/v1/automatas/regex",
        "/api/v1/grafos/comparar",
        "/api/v1/complejidad/auditar",
        "/api/v1/complejidad/tsp",
        "/api/v1/varillas/resolver",
        "/api/v1/probabilistas/miller-rabin",
        "/api/v1/probabilistas/benchmark",
        "/api/v1/ia/explicar",
    ]:
        assert ruta in rutas
