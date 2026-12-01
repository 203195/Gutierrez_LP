import pytest

from app.services.complejidad import auditar
from app.services.tsp import auditoria_de_implementaciones, matriz_distancias, generar_ciudades, tsp_exacto, tsp_voraz


@pytest.mark.parametrize(
    "codigo,esperado",
    [
        ("x = 1\nprint(x)", "O(1)"),
        ("for i in a:\n    s += i", "O(n)"),
        ("for i in a:\n    for j in a:\n        pass", "O(n^2)"),
        ("for i in a:\n    for j in a:\n        for k in a:\n            pass", "O(n^3)"),
        ("for i in range(10):\n    pass", "O(1)"),
        ("while n > 1:\n    n //= 2", "O(log n)"),
        ("for i in a:\n    j = n\n    while j > 0:\n        j = j // 2", "O(n · log n)"),
        ("r = [x * y for x in a for y in b]", "O(n^2)"),
    ],
)
def test_auditoria_estatica(codigo, esperado):
    assert auditar(codigo)["complejidad_global"] == esperado


def test_busqueda_binaria_es_logaritmica():
    codigo = """
def binaria(a, x):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
"""
    assert auditar(codigo)["funciones"][0]["complejidad"] == "O(log n)"


def test_recursion_multiple_advierte():
    r = auditar("def f(n):\n    return f(n-1) + f(n-2)")
    assert r["funciones"][0]["llamadas_recursivas"] == 2
    assert "2^n" in r["complejidad_global"]


def test_codigo_no_se_ejecuta(cliente):
    r = cliente.post("/api/v1/complejidad/auditar", json={"codigo": "import os\nos.system('echo hackeado')"})
    assert r.status_code == 200  # solo se analiza el árbol, nunca se ejecuta


def test_error_de_sintaxis(cliente):
    r = cliente.post("/api/v1/complejidad/auditar", json={"codigo": "for i in x\n  pass"})
    assert r.status_code == 400 and "sintaxis" in r.json()["error"]


def test_auditor_clasifica_las_implementaciones_tsp():
    aud = auditoria_de_implementaciones()
    assert aud["tsp_exacto"] == "O(n! · n)"
    assert aud["tsp_voraz"] == "O(n^2)"


def test_tsp_exacto_es_cota_inferior_del_voraz():
    for semilla in range(5):
        d = matriz_distancias(generar_ciudades(7, semilla))
        exacto, ruta, evaluadas = tsp_exacto(d)
        voraz, _, _ = tsp_voraz(d)
        assert exacto <= voraz + 1e-9
        assert evaluadas == 720  # (7-1)!
        assert ruta[0] == ruta[-1] == 0 and sorted(ruta[:-1]) == list(range(7))


def test_tsp_endpoint_limita_n(cliente):
    assert cliente.post("/api/v1/complejidad/tsp", json={"n_max": 11}).status_code == 422
    r = cliente.post("/api/v1/complejidad/tsp", json={"n_min": 3, "n_max": 6})
    assert r.status_code == 200 and [f["n"] for f in r.json()["filas"]] == [3, 4, 5, 6]
