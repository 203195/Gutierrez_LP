import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.explicador import ESTADO


@pytest.fixture(autouse=True)
def sin_llm(monkeypatch):
    """Las pruebas nunca llaman a un LLM real."""
    monkeypatch.setenv("LLM_PROVIDER", "ninguno")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    ESTADO.fijar(False)
    yield
    ESTADO.fijar(False)


@pytest.fixture
def cliente():
    return TestClient(app)
