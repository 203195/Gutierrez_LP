"""Manejo centralizado de errores: respuestas JSON limpias y en español.

Ningún endpoint devuelve trazas de Python al cliente. Hay tres tipos de error:

* 422 ``Entrada inválida``: el payload no pasó la validación de Pydantic.
* 400 ``ErrorDominio``: el payload es válido en forma, pero no tiene sentido para el algoritmo
  (p. ej. una expresión regular mal formada o un nodo que no existe en el grafo).
* 500: error inesperado; se registra en el log del servidor y se responde con un mensaje genérico.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

log = logging.getLogger("algora")


class ErrorDominio(ValueError):
    """Error de reglas del problema (entrada válida en tipos pero imposible de procesar)."""


_PLANTILLAS = {
    "missing": "Campo obligatorio faltante.",
    "extra_forbidden": "Campo no permitido (no forma parte del esquema).",
    "string_type": "Debe ser texto.",
    "int_type": "Debe ser un número entero.",
    "float_type": "Debe ser un número.",
    "bool_type": "Debe ser verdadero o falso (true/false).",
    "list_type": "Debe ser una lista.",
    "dict_type": "Debe ser un objeto JSON.",
    "model_type": "Debe ser un objeto JSON.",
    "json_invalid": "El cuerpo de la petición no es JSON válido.",
    "string_too_short": "Debe tener al menos {min_length} caracter(es).",
    "string_too_long": "Debe tener como máximo {max_length} caracteres.",
    "too_short": "Debe tener al menos {min_length} elemento(s).",
    "too_long": "Debe tener como máximo {max_length} elementos.",
    "greater_than": "Debe ser mayor que {gt}.",
    "greater_than_equal": "Debe ser mayor o igual que {ge}.",
    "less_than": "Debe ser menor que {lt}.",
    "less_than_equal": "Debe ser menor o igual que {le}.",
    "string_pattern_mismatch": "Formato inválido.",
    "literal_error": "Valor no permitido. Opciones: {expected}.",
    "finite_number": "Debe ser un número finito.",
}


def _mensaje(error: dict[str, Any]) -> str:
    tipo = error.get("type", "")
    if tipo == "value_error":
        # Errores lanzados por nuestros validadores: "Value error, <mensaje>"
        return str(error.get("msg", "")).removeprefix("Value error, ")
    plantilla = _PLANTILLAS.get(tipo)
    if plantilla:
        try:
            return plantilla.format(**(error.get("ctx") or {}))
        except (KeyError, IndexError):
            return plantilla
    return str(error.get("msg", "Valor inválido."))


def _campo(loc: tuple | list) -> str:
    partes = [str(p) for p in loc if p != "body"]
    return ".".join(partes) or "cuerpo"


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def _validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
        detalles = [
            {"campo": _campo(e.get("loc", ())), "mensaje": _mensaje(e)} for e in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content={"error": "Entrada inválida", "detalles": detalles},
        )

    @app.exception_handler(ErrorDominio)
    async def _dominio(_: Request, exc: ErrorDominio) -> JSONResponse:
        return JSONResponse(status_code=400, content={"error": str(exc), "detalles": []})

    @app.exception_handler(Exception)
    async def _inesperado(_: Request, exc: Exception) -> JSONResponse:  # pragma: no cover
        log.exception("Error no controlado: %s", exc)
        return JSONResponse(
            status_code=500,
            content={"error": "Error interno del servidor. Revisa el log del backend.", "detalles": []},
        )
