"""Capa de explicabilidad asistida por IA.

Flujo
-----
1. El frontend manda la **traza JSON determinista** que produjo un módulo.
2. Se compacta la traza (listas recortadas) para no exceder el contexto del modelo.
3. Si el LLM está disponible, se le pide una explicación para principiantes con instrucciones
   estrictas: usar solo los datos del JSON, temperatura 0.
4. **Guardia anti-alucinación**: cada número que aparece en la respuesta del LLM debe existir en
   la traza (se toleran enteros 0–10 y redondeos). Si aparece un número inventado, la respuesta
   se descarta.
5. **Fallback automático**: si no hay API key, si se simula la desconexión, si hay timeout o
   error HTTP, o si falla la guardia, se responde con la plantilla determinista.

La respuesta siempre dice qué fuente se usó (``llm`` o ``plantilla``) y por qué.
"""

from __future__ import annotations

import json
import re
import threading
import time
from typing import Any

import httpx

from app.core.config import ConfiguracionLLM, cargar_configuracion_llm
from app.services.plantillas import explicar_con_plantilla

MAX_ELEMENTOS_LISTA = 12
MAX_CARACTERES_TRAZA = 7000

SISTEMA = (
    "Eres un tutor de Teoría de la Computación y Algoritmos para estudiantes principiantes "
    "(preparatoria o primer semestre). Explica en español, con lenguaje claro y en un máximo de "
    "180 palabras, qué hizo el algoritmo y qué significan sus resultados.\n"
    "REGLAS OBLIGATORIAS:\n"
    "1. Usa ÚNICAMENTE los datos del JSON que recibes. No inventes cifras, estados, nodos ni resultados.\n"
    "2. Si mencionas un número, cópialo tal cual aparece en el JSON.\n"
    "3. Si algo no está en el JSON, no lo menciones.\n"
    "4. No uses tablas ni bloques de código; usa párrafos cortos o viñetas."
)

NOMBRES_MODULO = {
    "automatas": "Módulo 1 – Autómatas (Regex → AFN-ε → AFD)",
    "grafos": "Módulo 2 – Grafos (A*, Dijkstra, BFS, DFS)",
    "complejidad": "Módulo 3 – Auditoría estática de complejidad con AST",
    "tsp": "Módulo 3 – TSP exacto O(n!) vs. TSP voraz O(n^2)",
    "varillas": "Módulo 4 – Corte de varillas (tabulación vs. recursión)",
    "miller_rabin": "Módulo 5 – Miller-Rabin (Monte Carlo)",
    "benchmark_probabilista": "Módulo 5 – Benchmark Monte Carlo vs. Las Vegas",
}


# --------------------------------------------------------------------------------------
# Estado global de la simulación de desconexión (para la demostración en vivo)
# --------------------------------------------------------------------------------------
class EstadoConexion:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._desconectado = False

    @property
    def simulando_desconexion(self) -> bool:
        with self._lock:
            return self._desconectado

    def fijar(self, valor: bool) -> None:
        with self._lock:
            self._desconectado = valor


ESTADO = EstadoConexion()


# --------------------------------------------------------------------------------------
# Compactación y guardia anti-alucinación
# --------------------------------------------------------------------------------------
def compactar(valor: Any, profundidad: int = 0) -> Any:
    if isinstance(valor, dict):
        return {k: compactar(v, profundidad + 1) for k, v in valor.items()}
    if isinstance(valor, list):
        recortada = [compactar(v, profundidad + 1) for v in valor[:MAX_ELEMENTOS_LISTA]]
        if len(valor) > MAX_ELEMENTOS_LISTA:
            recortada.append(f"... ({len(valor) - MAX_ELEMENTOS_LISTA} elementos más)")
        return recortada
    return valor


_NUMERO = re.compile(r"(?<![\w.])-?\d+(?:[.,]\d+)?")


def _numeros_en(valor: Any) -> list[float]:
    texto = json.dumps(valor, ensure_ascii=False)
    return [float(m.group().replace(",", ".")) for m in _NUMERO.finditer(texto)]


def _conteos(valor: Any) -> list[float]:
    """Tamaños de listas y objetos: el LLM puede decir legítimamente "el AFN tiene 14 estados"
    aunque el 14 no aparezca escrito, porque es la longitud de una lista de la traza."""
    if isinstance(valor, dict):
        return [float(len(valor))] + [c for v in valor.values() for c in _conteos(v)]
    if isinstance(valor, list):
        return [float(len(valor))] + [c for v in valor for c in _conteos(v)]
    return []


def numeros_inventados(texto: str, traza: Any) -> list[str]:
    """Regresa los números del texto que NO aparecen en la traza (tolerando redondeo)."""
    permitidos = _numeros_en(traza) + _conteos(traza)
    sospechosos = []
    for m in _NUMERO.finditer(texto):
        bruto = m.group()
        normal = bruto.replace(",", ".")
        if "," in bruto and "." not in bruto and len(bruto.split(",")[1]) == 3:
            normal = bruto.replace(",", "")  # separador de miles: 1,024 → 1024
        x = float(normal)
        if x.is_integer() and 0 <= x <= 10:
            continue
        decimales = len(normal.split(".")[1]) if "." in normal else 0
        tolerancia = 0.5 * 10 ** (-decimales) + 1e-9
        if not any(abs(x - p) <= tolerancia for p in permitidos):
            sospechosos.append(bruto)
    return sospechosos


# --------------------------------------------------------------------------------------
# Clientes LLM (Anthropic Messages API y APIs compatibles con OpenAI: OpenAI, Groq, Gemini, Ollama)
# --------------------------------------------------------------------------------------
class ErrorLLM(RuntimeError):
    pass


def _llamar_anthropic(cfg: ConfiguracionLLM, usuario: str) -> str:
    url = f"{cfg.base_url or 'https://api.anthropic.com'}/v1/messages"
    r = httpx.post(
        url,
        headers={"x-api-key": cfg.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        json={
            "model": cfg.modelo,
            "max_tokens": 600,
            "temperature": 0,
            "system": SISTEMA,
            "messages": [{"role": "user", "content": usuario}],
        },
        timeout=cfg.timeout_s,
    )
    if r.status_code != 200:
        raise ErrorLLM(f"HTTP {r.status_code} del proveedor")
    bloques = r.json().get("content", [])
    return "".join(b.get("text", "") for b in bloques if b.get("type") == "text").strip()


def _llamar_openai(cfg: ConfiguracionLLM, usuario: str) -> str:
    url = f"{cfg.base_url or 'https://api.openai.com/v1'}/chat/completions"
    headers = {"content-type": "application/json"}
    if cfg.api_key:
        headers["authorization"] = f"Bearer {cfg.api_key}"
    r = httpx.post(
        url,
        headers=headers,
        json={
            "model": cfg.modelo,
            "temperature": 0,
            "max_tokens": 600,
            "messages": [{"role": "system", "content": SISTEMA}, {"role": "user", "content": usuario}],
        },
        timeout=cfg.timeout_s,
    )
    if r.status_code != 200:
        raise ErrorLLM(f"HTTP {r.status_code} del proveedor")
    return (r.json()["choices"][0]["message"]["content"] or "").strip()


def llamar_llm(cfg: ConfiguracionLLM, usuario: str) -> str:
    try:
        if cfg.proveedor == "anthropic":
            return _llamar_anthropic(cfg, usuario)
        return _llamar_openai(cfg, usuario)
    except httpx.TimeoutException as e:
        raise ErrorLLM(f"tiempo de espera agotado ({cfg.timeout_s:.0f} s)") from e
    except httpx.HTTPError as e:
        raise ErrorLLM(f"error de red: {type(e).__name__}") from e
    except (KeyError, IndexError, ValueError) as e:
        raise ErrorLLM("respuesta del proveedor con formato inesperado") from e


# --------------------------------------------------------------------------------------
# Punto de entrada
# --------------------------------------------------------------------------------------
def explicar(modulo: str, traza: dict, simular_desconexion: bool = False) -> dict:
    inicio = time.perf_counter()
    cfg = cargar_configuracion_llm()
    compacta = compactar(traza)
    texto_traza = json.dumps(compacta, ensure_ascii=False)[:MAX_CARACTERES_TRAZA]

    motivo: str | None = None
    if simular_desconexion or ESTADO.simulando_desconexion:
        motivo = "Desconexión del LLM simulada desde la interfaz."
    elif not cfg.habilitado:
        motivo = "No hay un proveedor LLM configurado (variables LLM_PROVIDER / LLM_API_KEY)."
    else:
        usuario = f"Módulo: {NOMBRES_MODULO.get(modulo, modulo)}\nTraza JSON determinista:\n{texto_traza}"
        try:
            texto = llamar_llm(cfg, usuario)
            if not texto:
                motivo = "El LLM respondió vacío."
            else:
                inventados = numeros_inventados(texto, traza)
                if inventados:
                    motivo = (
                        "Guardia anti-alucinación: el LLM mencionó cifras que no están en la traza "
                        f"({', '.join(inventados[:5])})."
                    )
                else:
                    return {
                        "explicacion": texto,
                        "fuente": "llm",
                        "proveedor": cfg.proveedor,
                        "modelo": cfg.modelo,
                        "motivo_respaldo": None,
                        "tiempo_ms": round((time.perf_counter() - inicio) * 1000, 2),
                    }
        except ErrorLLM as e:
            motivo = f"Fallo al consultar el LLM: {e}."

    return {
        "explicacion": explicar_con_plantilla(modulo, traza),
        "fuente": "plantilla",
        "proveedor": cfg.proveedor,
        "modelo": None,
        "motivo_respaldo": motivo,
        "tiempo_ms": round((time.perf_counter() - inicio) * 1000, 2),
    }


def estado() -> dict:
    cfg = cargar_configuracion_llm()
    return {
        "proveedor": cfg.proveedor,
        "modelo": cfg.modelo or None,
        "llm_configurado": cfg.habilitado,
        "simulando_desconexion": ESTADO.simulando_desconexion,
        "modo_activo": "llm" if cfg.habilitado and not ESTADO.simulando_desconexion else "plantilla",
    }
