from unittest import mock

from app.services import explicador

TRAZA = {"regex": "ab", "afn": {"estados": ["q0", "q1", "q2", "q3"]}, "tiempo_ms": 0.0421}


def test_sin_proveedor_usa_plantilla(cliente):
    r = cliente.post("/api/v1/ia/explicar", json={"modulo": "automatas", "traza": TRAZA}).json()
    assert r["fuente"] == "plantilla" and "proveedor" in r["motivo_respaldo"]


def test_simular_desconexion_activa_fallback(cliente, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("LLM_API_KEY", "clave-falsa")
    with mock.patch.object(explicador, "llamar_llm", return_value="Explicación del LLM") as llm:
        assert cliente.post("/api/v1/ia/explicar", json={"modulo": "automatas", "traza": TRAZA}).json()["fuente"] == "llm"
        cliente.post("/api/v1/ia/conexion", json={"simular_desconexion": True})
        r = cliente.post("/api/v1/ia/explicar", json={"modulo": "automatas", "traza": TRAZA}).json()
        assert r["fuente"] == "plantilla" and "simulada" in r["motivo_respaldo"]
        assert llm.call_count == 1  # durante la desconexión no se llamó al LLM


def test_error_de_red_activa_fallback(cliente, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_API_KEY", "clave-falsa")
    with mock.patch.object(explicador, "llamar_llm", side_effect=explicador.ErrorLLM("tiempo de espera agotado")):
        r = cliente.post("/api/v1/ia/explicar", json={"modulo": "automatas", "traza": TRAZA}).json()
    assert r["fuente"] == "plantilla" and "tiempo de espera" in r["motivo_respaldo"]


def test_guardia_anti_alucinacion(cliente, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("LLM_API_KEY", "clave-falsa")
    with mock.patch.object(explicador, "llamar_llm", return_value="El AFN tiene 4 estados y tardó 0.04 ms."):
        assert cliente.post("/api/v1/ia/explicar", json={"modulo": "automatas", "traza": TRAZA}).json()["fuente"] == "llm"
    with mock.patch.object(explicador, "llamar_llm", return_value="El AFN tiene 37 estados y tardó 12.5 ms."):
        r = cliente.post("/api/v1/ia/explicar", json={"modulo": "automatas", "traza": TRAZA}).json()
    assert r["fuente"] == "plantilla" and "37" in r["motivo_respaldo"]


def test_numeros_inventados_tolera_conteos_y_redondeo():
    assert explicador.numeros_inventados("Hay 4 estados, 0.04 ms", TRAZA) == []
    assert explicador.numeros_inventados("Hay 400 estados", TRAZA) == ["400"]


def test_traza_vacia_rechazada(cliente):
    r = cliente.post("/api/v1/ia/explicar", json={"modulo": "grafos", "traza": {}})
    assert r.status_code == 422
