"""Configuración por variables de entorno (archivo ``.env`` opcional)."""

from __future__ import annotations

import os
from dataclasses import dataclass

try:  # python-dotenv es opcional: si no está, se usan solo las variables del sistema.
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass


@dataclass(frozen=True)
class ConfiguracionLLM:
    proveedor: str  # "anthropic" | "openai" | "ninguno"
    api_key: str
    modelo: str
    base_url: str
    timeout_s: float

    @property
    def habilitado(self) -> bool:
        if self.proveedor == "anthropic":
            return bool(self.api_key)
        if self.proveedor == "openai":
            # Un servidor local compatible con OpenAI (p. ej. Ollama) no necesita API key.
            return bool(self.api_key) or bool(self.base_url)
        return False


_MODELOS_POR_DEFECTO = {"anthropic": "claude-haiku-5-5", "openai": "gpt-4o-mini"}


def cargar_configuracion_llm() -> ConfiguracionLLM:
    proveedor = os.getenv("LLM_PROVIDER", "ninguno").strip().lower()
    if proveedor not in {"anthropic", "openai", "ninguno"}:
        proveedor = "ninguno"
    return ConfiguracionLLM(
        proveedor=proveedor,
        api_key=os.getenv("LLM_API_KEY", "").strip(),
        modelo=os.getenv("LLM_MODEL", "").strip() or _MODELOS_POR_DEFECTO.get(proveedor, ""),
        base_url=os.getenv("LLM_BASE_URL", "").strip().rstrip("/"),
        timeout_s=float(os.getenv("LLM_TIMEOUT", "20")),
    )


ORIGENES_CORS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if o.strip()
]
