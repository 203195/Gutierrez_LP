"""Módulo 3a — Auditoría estática de complejidad con el módulo ``ast`` de Python.

El código del usuario **nunca se ejecuta**: solo se convierte en un Árbol de Sintaxis Abstracta
(``ast.parse``) y se recorre con un ``ast.NodeVisitor``.

Reglas de la auditoría (heurísticas, explicables en la defensa):

* Cada ``for`` / ``while`` / comprensión aporta un **factor** a las líneas que contiene.
  - ``for _ in range(<constante>)`` → factor 1 (no depende de la entrada).
  - ``for _ in permutations(...)`` → factor n! (enumeración de permutaciones).
  - ``while`` cuyo cuerpo divide o multiplica la variable de control (``i //= 2``, ``i *= 2``,
    ``i = i // 2``, ``i >>= 1``) o que hace búsqueda binaria (``mid = (lo + hi) // 2`` y
    reasigna ``lo``/``hi``) → factor log n.
  - Cualquier otro bucle → factor n.
* La complejidad de una línea es el **producto** de los factores de los bucles que la rodean,
  así que dos bucles anidados dan O(n^2), tres O(n^3), etc.
* Se detecta recursión (una función que se llama a sí misma). Con 2 o más llamadas recursivas en
  el cuerpo se advierte un posible crecimiento exponencial O(2^n).
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field

from app.core.errors import ErrorDominio


@dataclass(frozen=True, order=True)
class Cota:
    """Representa n!^f · n^a · log^b n. El orden de la tupla es el orden de dominancia."""

    factorial: int = 0
    potencia: int = 0
    log: int = 0

    def por(self, otra: "Cota") -> "Cota":
        return Cota(self.factorial + otra.factorial, self.potencia + otra.potencia, self.log + otra.log)

    def texto(self) -> str:
        partes = []
        if self.factorial:
            partes.append("n!" if self.factorial == 1 else f"(n!)^{self.factorial}")
        if self.potencia:
            partes.append("n" if self.potencia == 1 else f"n^{self.potencia}")
        if self.log:
            partes.append("log n" if self.log == 1 else f"log^{self.log} n")
        return f"O({' · '.join(partes)})" if partes else "O(1)"


UNO = Cota()
N = Cota(potencia=1)
LOG = Cota(log=1)
FACT = Cota(factorial=1)


def _nombre_llamada(nodo: ast.AST) -> str | None:
    if isinstance(nodo, ast.Call):
        f = nodo.func
        if isinstance(f, ast.Name):
            return f.id
        if isinstance(f, ast.Attribute):
            return f.attr
    return None


def _factor_for(iterable: ast.AST) -> tuple[Cota, str]:
    nombre = _nombre_llamada(iterable)
    if nombre == "range" and isinstance(iterable, ast.Call):
        if all(isinstance(a, ast.Constant) for a in iterable.args):
            return UNO, "range con límites constantes → no depende de n"
    if nombre in {"permutations"}:
        return FACT, "itera sobre todas las permutaciones → n!"
    return N, "recorre una colección/rango que crece con n"


def _divide_o_multiplica(test: ast.expr, cuerpo: list[ast.stmt]) -> bool:
    """¿El rango de búsqueda del while se reduce/crece geométricamente en cada vuelta?

    Casos reconocidos:
    * ``i //= 2``, ``i *= 2``, ``i >>= 1`` (asignación aumentada geométrica).
    * ``i = i // 2`` (la variable se usa en su propio cálculo geométrico).
    * Búsqueda binaria: se calcula ``mid = (lo + hi) // 2`` y se reasigna alguna variable de
      la condición del while (``lo = mid + 1`` / ``hi = mid - 1``).
    """
    ops_geometricas = (ast.FloorDiv, ast.Div, ast.Mult, ast.RShift, ast.LShift)
    vars_test = {n.id for n in ast.walk(test) if isinstance(n, ast.Name)}
    hay_punto_medio = False
    reasigna_test = False
    for nodo in (n for s in cuerpo for n in ast.walk(s)):
        if isinstance(nodo, ast.AugAssign) and isinstance(nodo.op, ops_geometricas):
            return True
        if isinstance(nodo, ast.Assign):
            objetivos = {n.id for t in nodo.targets for n in ast.walk(t) if isinstance(n, ast.Name)}
            reasigna_test |= bool(objetivos & vars_test)
            if isinstance(nodo.value, ast.BinOp) and isinstance(nodo.value.op, ops_geometricas):
                usados = {n.id for n in ast.walk(nodo.value) if isinstance(n, ast.Name)}
                if objetivos & usados:
                    return True
                if len(usados & vars_test) >= 2:
                    hay_punto_medio = True
    return hay_punto_medio and reasigna_test


@dataclass
class InfoFuncion:
    nombre: str
    linea: int
    cota: Cota = UNO
    profundidad_max: int = 0
    llamadas_recursivas: int = 0


@dataclass
class Auditor(ast.NodeVisitor):
    total_lineas: int
    cotas_linea: list[Cota] = field(default_factory=list)
    profundidad_linea: list[int] = field(default_factory=list)
    bucles: list[dict] = field(default_factory=list)
    funciones: list[InfoFuncion] = field(default_factory=list)
    _pila_factores: list[Cota] = field(default_factory=list)
    _pila_funciones: list[InfoFuncion] = field(default_factory=list)
    nodos_visitados: int = 0

    def __post_init__(self) -> None:
        self.cotas_linea = [UNO] * self.total_lineas
        self.profundidad_linea = [0] * self.total_lineas

    # -- utilidades ---------------------------------------------------------------
    def _cota_actual(self) -> Cota:
        c = UNO
        for f in self._pila_factores:
            c = c.por(f)
        return c

    def _marcar(self, nodo: ast.AST) -> None:
        inicio = getattr(nodo, "lineno", None)
        fin = getattr(nodo, "end_lineno", inicio)
        if inicio is None:
            return
        cota = self._cota_actual()
        prof = sum(1 for f in self._pila_factores if f != UNO)
        for i in range(inicio - 1, min(fin, self.total_lineas)):
            if cota > self.cotas_linea[i]:
                self.cotas_linea[i] = cota
            self.profundidad_linea[i] = max(self.profundidad_linea[i], prof)
        for fn in self._pila_funciones:
            if cota > fn.cota:
                fn.cota = cota
            fn.profundidad_max = max(fn.profundidad_max, prof)

    def _bucle(self, nodo: ast.AST, tipo: str, factor: Cota, razon: str, cuerpo: list[ast.AST]) -> None:
        self._pila_factores.append(factor)
        self.bucles.append(
            {
                "linea": nodo.lineno,
                "tipo": tipo,
                "factor": factor.texto(),
                "anidamiento": sum(1 for f in self._pila_factores if f != UNO),
                "razon": razon,
            }
        )
        self._marcar(nodo)
        for hijo in cuerpo:
            self.visit(hijo)
        self._pila_factores.pop()

    # -- visitantes ---------------------------------------------------------------
    def generic_visit(self, nodo: ast.AST) -> None:
        self.nodos_visitados += 1
        super().generic_visit(nodo)

    def visit_FunctionDef(self, nodo: ast.FunctionDef) -> None:
        info = InfoFuncion(nodo.name, nodo.lineno)
        self.funciones.append(info)
        self._pila_funciones.append(info)
        pila_previa, self._pila_factores = self._pila_factores, []  # una función reinicia el contexto
        self.generic_visit(nodo)
        self._pila_factores = pila_previa
        self._pila_funciones.pop()

    visit_AsyncFunctionDef = visit_FunctionDef  # type: ignore[assignment]

    def visit_For(self, nodo: ast.For) -> None:
        self.nodos_visitados += 1
        self.visit(nodo.iter)
        factor, razon = _factor_for(nodo.iter)
        self._bucle(nodo, "for", factor, razon, [nodo.target, *nodo.body, *nodo.orelse])

    visit_AsyncFor = visit_For  # type: ignore[assignment]

    def visit_While(self, nodo: ast.While) -> None:
        self.nodos_visitados += 1
        self.visit(nodo.test)
        if _divide_o_multiplica(nodo.test, nodo.body):
            factor, razon = LOG, "la variable de control se divide/multiplica en cada vuelta → log n"
        else:
            factor, razon = N, "while que avanza de forma lineal (o no acotada) → n"
        self._bucle(nodo, "while", factor, razon, [*nodo.body, *nodo.orelse])

    def _comprension(self, nodo: ast.AST, generadores: list[ast.comprehension], elementos: list[ast.AST]) -> None:
        self.nodos_visitados += 1
        empujados = 0
        for g in generadores:
            self.visit(g.iter)
            factor, razon = _factor_for(g.iter)
            self._pila_factores.append(factor)
            empujados += 1
            self.bucles.append(
                {
                    "linea": nodo.lineno,
                    "tipo": "comprensión",
                    "factor": factor.texto(),
                    "anidamiento": sum(1 for f in self._pila_factores if f != UNO),
                    "razon": razon,
                }
            )
            for cond in g.ifs:
                self.visit(cond)
        self._marcar(nodo)
        for e in elementos:
            self.visit(e)
        for _ in range(empujados):
            self._pila_factores.pop()

    def visit_ListComp(self, nodo: ast.ListComp) -> None:
        self._comprension(nodo, nodo.generators, [nodo.elt])

    visit_SetComp = visit_ListComp  # type: ignore[assignment]
    visit_GeneratorExp = visit_ListComp  # type: ignore[assignment]

    def visit_DictComp(self, nodo: ast.DictComp) -> None:
        self._comprension(nodo, nodo.generators, [nodo.key, nodo.value])

    def visit_Call(self, nodo: ast.Call) -> None:
        nombre = _nombre_llamada(nodo)
        if self._pila_funciones and nombre == self._pila_funciones[-1].nombre:
            self._pila_funciones[-1].llamadas_recursivas += 1
        self.generic_visit(nodo)


def auditar(codigo: str) -> dict:
    try:
        arbol = ast.parse(codigo)
    except SyntaxError as e:
        raise ErrorDominio(f"Error de sintaxis en la línea {e.lineno}: {e.msg}.") from e

    lineas = codigo.splitlines()
    auditor = Auditor(total_lineas=len(lineas))
    auditor.visit(arbol)

    funciones = []
    for f in auditor.funciones:
        advertencia = None
        if f.llamadas_recursivas >= 2:
            advertencia = (
                f"Función recursiva con {f.llamadas_recursivas} llamadas a sí misma: "
                "el número de llamadas puede crecer como O(2^n) si no hay memoización."
            )
        elif f.llamadas_recursivas == 1:
            advertencia = "Función recursiva lineal: añade un factor n por la profundidad de la recursión."
        funciones.append(
            {
                "nombre": f.nombre,
                "linea": f.linea,
                "complejidad": f.cota.texto(),
                "anidamiento_max": f.profundidad_max,
                "recursiva": f.llamadas_recursivas > 0,
                "llamadas_recursivas": f.llamadas_recursivas,
                "advertencia": advertencia,
            }
        )

    global_cota = max(auditor.cotas_linea, default=UNO)
    global_txt = global_cota.texto()
    if any(f["llamadas_recursivas"] >= 2 for f in funciones):
        global_txt += " + recursión múltiple (posible O(2^n))"

    return {
        "complejidad_global": global_txt,
        "anidamiento_max": max(auditor.profundidad_linea, default=0),
        "nodos_ast": sum(1 for _ in ast.walk(arbol)),
        "lineas": [
            {
                "numero": i + 1,
                "codigo": texto,
                "anidamiento": auditor.profundidad_linea[i],
                "complejidad": auditor.cotas_linea[i].texto(),
            }
            for i, texto in enumerate(lineas)
        ],
        "bucles": sorted(auditor.bucles, key=lambda b: b["linea"]),
        "funciones": funciones,
    }
