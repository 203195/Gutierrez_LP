import re

import pytest

from app.core.errors import ErrorDominio
from app.services import automatas as svc

CASOS = [
    ("(a|b)*abb", ["abb", "aabb", "babb", "ab", "", "abba"]),
    ("a+b?", ["a", "aaa", "ab", "b", "", "abb"]),
    ("(ab|c)*", ["", "ab", "cabc", "abab", "a", "ba"]),
    ("a(b|ε)c", ["ac", "abc", "abbc", "c"]),
    ("0(0|1)*1", ["01", "0101", "011", "10", "0"]),
]


@pytest.mark.parametrize("regex,cadenas", CASOS)
def test_afd_equivale_a_re_de_python(regex, cadenas):
    """El AFD construido acepta exactamente lo mismo que el motor de regex de Python."""
    _, _, afd = svc.construir(regex)
    patron = re.compile(regex.replace("ε", ""))
    for c in cadenas:
        esperado = patron.fullmatch(c) is not None
        assert svc.simular(afd, c)["aceptada"] == esperado, (regex, c)


def test_thompson_y_subconjuntos_libro_dragon(cliente):
    r = cliente.post("/api/v1/automatas/regex", json={"regex": "(a|b)*abb", "cadenas": ["abb", "ab"]})
    assert r.status_code == 200
    j = r.json()
    assert len(j["afn"]["estados"]) == 14  # Thompson clásico
    assert len(j["afd"]["estados"]) == 5  # Aho, Sethi, Ullman
    assert any(t["simbolo"] == "ε" for t in j["afn"]["transiciones"])
    assert all(t["simbolo"] != "ε" for t in j["afd"]["transiciones"])
    abb, ab = j["cadenas"]
    assert abb["aceptada"] and [p["simbolo"] for p in abb["traza"]] == ["a", "b", "b"]
    assert not ab["aceptada"]
    assert j["metricas"]["tiempo_ms"] >= 0 and j["metricas"]["memoria_kb"] >= 0


def test_simbolo_fuera_del_alfabeto():
    _, _, afd = svc.construir("ab")
    r = svc.simular(afd, "ax")
    assert not r["aceptada"] and "alfabeto" in r["motivo"]


@pytest.mark.parametrize("mala", ["*a", "a||b", "(a", "a)", "()", "a\\"])
def test_regex_mal_formadas(mala):
    with pytest.raises(ErrorDominio):
        svc.construir(mala)


def test_error_limpio_en_api(cliente):
    r = cliente.post("/api/v1/automatas/regex", json={"regex": "(a|b", "cadenas": []})
    assert r.status_code == 400
    assert "Paréntesis" in r.json()["error"]
