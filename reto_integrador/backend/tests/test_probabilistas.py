import random

from app.services.probabilistas import es_primo_verdad, miller_rabin, quicksort

PRIMOS = [2, 3, 5, 97, 7919, 104729, 2**31 - 1, 2**61 - 1]
COMPUESTOS = [4, 9, 91, 561, 1105, 2047, 3215031751, 2**32 + 1]


def test_verdad_determinista():
    assert all(es_primo_verdad(p) for p in PRIMOS)
    assert not any(es_primo_verdad(c) for c in COMPUESTOS)


def test_miller_rabin_nunca_falla_con_primos():
    rng = random.Random(0)
    assert all(miller_rabin(p, 1, rng) for p in PRIMOS for _ in range(50))


def test_miller_rabin_con_muchas_rondas_detecta_compuestos():
    rng = random.Random(1)
    assert not any(miller_rabin(c, 20, rng) for c in COMPUESTOS)


def test_quicksort_las_vegas_siempre_correcto():
    rng = random.Random(2)
    for _ in range(30):
        datos = [rng.randint(-1000, 1000) for _ in range(rng.randint(0, 300))]
        assert quicksort(datos, rng)[0] == sorted(datos)
        assert quicksort(datos, None)[0] == sorted(datos)


def test_quicksort_determinista_es_cuadratico_con_entrada_ordenada():
    n = 400
    _, comps = quicksort(list(range(n)), None)
    assert comps == n * (n - 1) // 2


def test_benchmark_endpoint(cliente):
    r = cliente.post(
        "/api/v1/probabilistas/benchmark",
        json={"ensayos": 300, "ks": [1, 8], "n_quicksort": 500, "ensayos_quicksort": 10},
    )
    assert r.status_code == 200
    j = r.json()
    k1, k8 = j["monte_carlo"]
    assert k1["error_empirico"] > k8["error_empirico"]
    assert k1["ic95_inferior"] <= k1["cota_teorica"] or k1["error_empirico"] <= k1["cota_teorica"]
    assert j["las_vegas"]["porcentaje_correcto"] == 100.0


def test_n_como_texto_para_numeros_grandes(cliente):
    r = cliente.post("/api/v1/probabilistas/miller-rabin", json={"n": str(2**89 - 1), "k": 10})
    assert r.status_code == 200 and r.json()["veredicto"] == "probable primo"
    assert cliente.post("/api/v1/probabilistas/miller-rabin", json={"n": 97}).status_code == 422
    assert cliente.post("/api/v1/probabilistas/miller-rabin", json={"n": "-7"}).status_code == 422


def test_primo_en_lista_de_compuestos_rechazado(cliente):
    r = cliente.post("/api/v1/probabilistas/benchmark", json={"compuestos": [97]})
    assert r.status_code == 422 and "primo" in r.json()["detalles"][0]["mensaje"]
