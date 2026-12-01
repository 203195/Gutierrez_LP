from app.services.varillas import recursion_ingenua, tabulacion

CLRS = [1, 5, 8, 9, 10, 17, 17, 20, 24, 30]
OPTIMOS_CLRS = [0, 1, 5, 8, 10, 13, 17, 18, 22, 25, 30]  # tabla 15.1 de Cormen et al.


def test_valores_optimos_clrs():
    for n, esperado in enumerate(OPTIMOS_CLRS):
        assert tabulacion(CLRS, n)["ingreso"] == esperado


def test_reconstruccion_de_cortes_es_valida():
    for n in range(1, 30):
        r = tabulacion(CLRS, n)
        assert sum(r["cortes"]) == n
        assert sum(CLRS[c - 1] for c in r["cortes"]) == r["ingreso"]


def test_recursion_coincide_y_hace_2_a_la_n_menos_1_llamadas():
    for n in range(1, 11):
        rec = recursion_ingenua(CLRS, n)
        assert rec["ingreso"] == tabulacion(CLRS, n)["ingreso"]
        assert rec["llamadas"] == 2**n  # 2^n llamadas en total (incluye la raíz)


def test_endpoint(cliente):
    j = cliente.post("/api/v1/varillas/resolver", json={"longitud": 8}).json()
    assert j["tabulacion"]["ingreso"] == 22 and j["coinciden"] is True
    assert j["tabla"][8]["ingreso_optimo"] == 22


def test_recursion_se_omite_para_n_grande(cliente):
    j = cliente.post("/api/v1/varillas/resolver", json={"longitud": 60}).json()
    assert j["recursion"] is None and "omitió" in j["aviso"]


def test_tipos_estrictos(cliente):
    r = cliente.post("/api/v1/varillas/resolver", json={"longitud": "8"})
    assert r.status_code == 422
    assert r.json()["detalles"][0]["campo"] == "longitud"


def test_campo_extra_rechazado(cliente):
    assert cliente.post("/api/v1/varillas/resolver", json={"longitud": 8, "hack": 1}).status_code == 422
