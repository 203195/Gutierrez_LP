"""Módulo 1 — Autómatas: Regex → AFN-ε (Thompson) → AFD (construcción de subconjuntos).

Este archivo no conoce FastAPI: recibe tipos de Python y regresa diccionarios. El router solo
traduce HTTP ⇄ estas funciones (desacoplamiento).

Sintaxis de expresiones regulares soportada
-------------------------------------------
* Literales: cualquier carácter que no sea operador. ``\\`` escapa un operador (``\\*``).
* ``ε`` representa la cadena vacía.
* Operadores: ``|`` (unión), concatenación implícita, ``*`` (Kleene), ``+`` (una o más),
  ``?`` (opcional) y paréntesis.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from app.core.errors import ErrorDominio

EPSILON = "ε"
CONCAT = "·"
OPERADORES = set("|*+?()")
UNARIOS = {"*", "+", "?"}
PRECEDENCIA = {"|": 1, CONCAT: 2}
MAX_ESTADOS_AFD = 300


# --------------------------------------------------------------------------------------
# 1. Análisis léxico y sintáctico de la expresión regular
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Token:
    tipo: str  # "lit" | "eps" | "op"
    valor: str
    posicion: int


def tokenizar(regex: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    while i < len(regex):
        c = regex[i]
        if c == "\\":
            if i + 1 >= len(regex):
                raise ErrorDominio("La expresión termina con '\\' sin carácter que escapar.")
            tokens.append(Token("lit", regex[i + 1], i))
            i += 2
            continue
        if c.isspace():
            raise ErrorDominio(f"Espacio en blanco en la posición {i}: no está permitido.")
        if c == EPSILON:
            tokens.append(Token("eps", EPSILON, i))
        elif c in OPERADORES:
            tokens.append(Token("op", c, i))
        else:
            tokens.append(Token("lit", c, i))
        i += 1
    return tokens


def _es_fin_de_operando(t: Token) -> bool:
    return t.tipo in {"lit", "eps"} or (t.tipo == "op" and t.valor in UNARIOS | {")"})


def _es_inicio_de_operando(t: Token) -> bool:
    return t.tipo in {"lit", "eps"} or (t.tipo == "op" and t.valor == "(")


def insertar_concatenacion(tokens: list[Token]) -> list[Token]:
    salida: list[Token] = []
    for i, t in enumerate(tokens):
        if i > 0 and _es_fin_de_operando(tokens[i - 1]) and _es_inicio_de_operando(t):
            salida.append(Token("op", CONCAT, t.posicion))
        salida.append(t)
    return salida


def a_postfijo(tokens: list[Token]) -> list[Token]:
    """Algoritmo shunting-yard de Dijkstra (infijo → postfijo)."""
    salida: list[Token] = []
    pila: list[Token] = []
    previo: Token | None = None
    for t in tokens:
        if t.tipo in {"lit", "eps"}:
            salida.append(t)
        elif t.valor in UNARIOS:
            if previo is None or not _es_fin_de_operando(previo):
                raise ErrorDominio(f"El operador '{t.valor}' (posición {t.posicion}) no tiene operando.")
            salida.append(t)  # postfijo unario: ya está después de su operando
        elif t.valor == "(":
            pila.append(t)
        elif t.valor == ")":
            if previo is not None and previo.tipo == "op" and previo.valor == "(":
                raise ErrorDominio(f"Grupo vacío '()' en la posición {previo.posicion}. Usa ε.")
            while pila and pila[-1].valor != "(":
                salida.append(pila.pop())
            if not pila:
                raise ErrorDominio(f"Paréntesis de cierre sin apertura en la posición {t.posicion}.")
            pila.pop()
        else:  # binario: | o concatenación
            while pila and pila[-1].valor != "(" and PRECEDENCIA[pila[-1].valor] >= PRECEDENCIA[t.valor]:
                salida.append(pila.pop())
            pila.append(t)
        previo = t
    while pila:
        t = pila.pop()
        if t.valor == "(":
            raise ErrorDominio(f"Paréntesis de apertura sin cierre en la posición {t.posicion}.")
        salida.append(t)
    return salida


# --------------------------------------------------------------------------------------
# 2. Construcción de Thompson: postfijo → AFN-ε
# --------------------------------------------------------------------------------------
@dataclass
class AFN:
    transiciones: dict[int, list[tuple[str, int]]] = field(default_factory=dict)
    inicial: int = 0
    aceptacion: int = 0
    _siguiente: int = 0

    def nuevo_estado(self) -> int:
        e = self._siguiente
        self._siguiente += 1
        self.transiciones[e] = []
        return e

    def agregar(self, origen: int, simbolo: str, destino: int) -> None:
        self.transiciones[origen].append((simbolo, destino))


def thompson(postfijo: list[Token]) -> AFN:
    afn = AFN()
    pila: list[tuple[int, int]] = []  # fragmentos (inicio, fin)

    def sacar(op: str, cuantos: int) -> list[tuple[int, int]]:
        if len(pila) < cuantos:
            raise ErrorDominio(f"Expresión mal formada: al operador '{op}' le falta un operando.")
        return [pila.pop() for _ in range(cuantos)][::-1]

    for t in postfijo:
        if t.tipo in {"lit", "eps"}:
            s, f = afn.nuevo_estado(), afn.nuevo_estado()
            afn.agregar(s, EPSILON if t.tipo == "eps" else t.valor, f)
            pila.append((s, f))
        elif t.valor == CONCAT:
            (s1, f1), (s2, f2) = sacar("concatenación", 2)
            afn.agregar(f1, EPSILON, s2)
            pila.append((s1, f2))
        elif t.valor == "|":
            (s1, f1), (s2, f2) = sacar("|", 2)
            s, f = afn.nuevo_estado(), afn.nuevo_estado()
            afn.agregar(s, EPSILON, s1)
            afn.agregar(s, EPSILON, s2)
            afn.agregar(f1, EPSILON, f)
            afn.agregar(f2, EPSILON, f)
            pila.append((s, f))
        elif t.valor in UNARIOS:
            ((s1, f1),) = sacar(t.valor, 1)
            s, f = afn.nuevo_estado(), afn.nuevo_estado()
            afn.agregar(s, EPSILON, s1)
            afn.agregar(f1, EPSILON, f)
            if t.valor in {"*", "+"}:
                afn.agregar(f1, EPSILON, s1)  # repetir
            if t.valor in {"*", "?"}:
                afn.agregar(s, EPSILON, f)  # saltar (cero veces)
            pila.append((s, f))

    if len(pila) != 1:
        raise ErrorDominio("Expresión mal formada: sobran operandos sin operador que los una.")
    afn.inicial, afn.aceptacion = pila[0]
    return _renumerar(afn)


def _renumerar(afn: AFN) -> AFN:
    """Renombra los estados en orden BFS desde el inicial (q0, q1, ...) para mostrarlos bonito."""
    orden: dict[int, int] = {}
    cola = deque([afn.inicial])
    while cola:
        e = cola.popleft()
        if e in orden:
            continue
        orden[e] = len(orden)
        for _, d in afn.transiciones[e]:
            if d not in orden:
                cola.append(d)
    nuevo = AFN()
    for _ in orden:
        nuevo.nuevo_estado()
    for viejo, n in orden.items():
        for simbolo, d in afn.transiciones[viejo]:
            nuevo.agregar(n, simbolo, orden[d])
    nuevo.inicial, nuevo.aceptacion = orden[afn.inicial], orden[afn.aceptacion]
    return nuevo


# --------------------------------------------------------------------------------------
# 3. Construcción de subconjuntos: AFN-ε → AFD
# --------------------------------------------------------------------------------------
def cerradura_epsilon(afn: AFN, estados: frozenset[int]) -> frozenset[int]:
    pila = list(estados)
    cerradura = set(estados)
    while pila:
        e = pila.pop()
        for simbolo, d in afn.transiciones[e]:
            if simbolo == EPSILON and d not in cerradura:
                cerradura.add(d)
                pila.append(d)
    return frozenset(cerradura)


def mover(afn: AFN, estados: frozenset[int], simbolo: str) -> frozenset[int]:
    return frozenset(d for e in estados for s, d in afn.transiciones[e] if s == simbolo)


def alfabeto_de(afn: AFN) -> list[str]:
    return sorted({s for ts in afn.transiciones.values() for s, _ in ts if s != EPSILON})


@dataclass
class AFD:
    estados: list[frozenset[int]]
    transiciones: dict[int, dict[str, int]]
    inicial: int
    finales: set[int]
    alfabeto: list[str]


def subconjuntos(afn: AFN) -> AFD:
    alfabeto = alfabeto_de(afn)
    inicio = cerradura_epsilon(afn, frozenset({afn.inicial}))
    indice: dict[frozenset[int], int] = {inicio: 0}
    estados = [inicio]
    transiciones: dict[int, dict[str, int]] = {0: {}}
    cola = deque([inicio])
    while cola:
        actual = cola.popleft()
        i = indice[actual]
        for simbolo in alfabeto:
            destino = cerradura_epsilon(afn, mover(afn, actual, simbolo))
            if not destino:
                continue  # sin transición = estado de error implícito
            if destino not in indice:
                if len(estados) >= MAX_ESTADOS_AFD:
                    raise ErrorDominio(
                        f"El AFD superó {MAX_ESTADOS_AFD} estados (explosión de subconjuntos)."
                    )
                indice[destino] = len(estados)
                estados.append(destino)
                transiciones[indice[destino]] = {}
                cola.append(destino)
            transiciones[i][simbolo] = indice[destino]
    finales = {i for i, conj in enumerate(estados) if afn.aceptacion in conj}
    return AFD(estados, transiciones, 0, finales, alfabeto)


# --------------------------------------------------------------------------------------
# 4. Simulación de cadenas con traza de estados
# --------------------------------------------------------------------------------------
def _nombre_afd(i: int) -> str:
    return f"D{i}"


def _conjunto(conj: frozenset[int]) -> list[str]:
    return [f"q{e}" for e in sorted(conj)]


def simular(afd: AFD, cadena: str) -> dict:
    traza = []
    actual = afd.inicial
    paso = 0
    simbolos = [] if cadena == EPSILON else list(cadena)
    for simbolo in simbolos:
        paso += 1
        if simbolo not in afd.alfabeto:
            return {
                "cadena": cadena,
                "aceptada": False,
                "estado_final": None,
                "motivo": f"El símbolo '{simbolo}' no pertenece al alfabeto {afd.alfabeto}.",
                "traza": traza,
            }
        siguiente = afd.transiciones[actual].get(simbolo)
        if siguiente is None:
            traza.append(
                {"paso": paso, "desde": _nombre_afd(actual), "simbolo": simbolo, "hacia": None, "conjunto_afn": []}
            )
            return {
                "cadena": cadena,
                "aceptada": False,
                "estado_final": None,
                "motivo": f"No hay transición δ({_nombre_afd(actual)}, '{simbolo}'): la cadena cae en el estado de error.",
                "traza": traza,
            }
        traza.append(
            {
                "paso": paso,
                "desde": _nombre_afd(actual),
                "simbolo": simbolo,
                "hacia": _nombre_afd(siguiente),
                "conjunto_afn": _conjunto(afd.estados[siguiente]),
            }
        )
        actual = siguiente
    aceptada = actual in afd.finales
    return {
        "cadena": cadena,
        "aceptada": aceptada,
        "estado_final": _nombre_afd(actual),
        "motivo": (
            f"Termina en {_nombre_afd(actual)}, que es estado final."
            if aceptada
            else f"Termina en {_nombre_afd(actual)}, que NO es estado final."
        ),
        "traza": traza,
    }


# --------------------------------------------------------------------------------------
# 5. Orquestación completa
# --------------------------------------------------------------------------------------
def construir(regex: str) -> tuple[list[Token], AFN, AFD]:
    tokens = insertar_concatenacion(tokenizar(regex))
    postfijo = a_postfijo(tokens)
    afn = thompson(postfijo)
    afd = subconjuntos(afn)
    return postfijo, afn, afd


def serializar(regex: str, postfijo: list[Token], afn: AFN, afd: AFD, cadenas: list[str]) -> dict:
    return {
        "regex": regex,
        "postfijo": " ".join(t.valor for t in postfijo),
        "alfabeto": afd.alfabeto,
        "afn": {
            "estados": [f"q{e}" for e in sorted(afn.transiciones)],
            "inicial": f"q{afn.inicial}",
            "finales": [f"q{afn.aceptacion}"],
            "transiciones": [
                {"origen": f"q{o}", "simbolo": s, "destino": f"q{d}"}
                for o in sorted(afn.transiciones)
                for s, d in afn.transiciones[o]
            ],
        },
        "afd": {
            "estados": [
                {"id": _nombre_afd(i), "conjunto_afn": _conjunto(c), "es_final": i in afd.finales}
                for i, c in enumerate(afd.estados)
            ],
            "inicial": _nombre_afd(afd.inicial),
            "finales": [_nombre_afd(i) for i in sorted(afd.finales)],
            "transiciones": [
                {"origen": _nombre_afd(o), "simbolo": s, "destino": _nombre_afd(d)}
                for o in sorted(afd.transiciones)
                for s, d in sorted(afd.transiciones[o].items())
            ],
        },
        "cadenas": [simular(afd, c) for c in cadenas],
    }
