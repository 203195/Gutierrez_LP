import ast
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import PlainTextResponse
from app.schemas.retos import CodePayload

router = APIRouter()


def analizar_linea_por_linea(codigo_fuente: str):
    arbol_ast = ast.parse(codigo_fuente)
    lineas = codigo_fuente.splitlines()
    notaciones = ["O(1)"] * len(lineas)

    class VisitanteBucles(ast.NodeVisitor):

        def visit_For(self, nodo):
            for i in range(nodo.lineno - 1, nodo.end_lineno):
                if notaciones[i] == "O(1)":
                    notaciones[i] = "O(N)"
                elif notaciones[i] == "O(N)":
                    notaciones[i] = "O(N^2)"
            self.generic_visit(nodo)

        def visit_While(self, nodo):
            for i in range(nodo.lineno - 1, nodo.end_lineno):
                if notaciones[i] == "O(1)":
                    notaciones[i] = "O(N)"
                elif notaciones[i] == "O(N)":
                    notaciones[i] = "O(N^2)"
            self.generic_visit(nodo)

    VisitanteBucles().visit(arbol_ast)

    has_n2 = any("O(N^2)" in c for c in notaciones)
    has_n = any("O(N)" in c for c in notaciones)

    grado_maximo = "O(N^2)" if has_n2 else ("O(N)" if has_n else "O(1)")

    lineas_anotadas = []
    for idx, linea in enumerate(lineas):
        lineas_anotadas.append(f"{linea:<45} # {notaciones[idx]}")

    resumen = (
        "\n# "
        + "=" * 50
        + "\n"
        + "# RESUMEN DE COMPLEJIDAD IDENTIFICADA\n"
        + f"# Complejidad Dominante: {grado_maximo}\n"
        + "# "
        + "=" * 50
        + "\n"
    )

    return "\n".join(lineas_anotadas) + resumen, grado_maximo


@router.post("/analizar/archivo", response_class=PlainTextResponse)
async def analizar_archivo(file: UploadFile = File(...)):
    try:
        contenido = (await file.read()).decode("utf-8")
        codigo_anotado, _ = analizar_linea_por_linea(contenido)
        return codigo_anotado
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Error procesando archivo: {str(e)}"
        )


@router.post("/complejidad/peor-caso")
def peor_caso(payload: CodePayload):
    try:
        _, grado_max = analizar_linea_por_linea(payload.codigo)
        return {
            "notacion": "Big-O",
            "escenario": "Peor de los casos",
            "complejidad_dominante": grado_max,
        }
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Error en análisis peor caso: {str(e)}"
        )


@router.post("/complejidad/mejor-caso")
def mejor_caso(payload: CodePayload):
    return {
        "notacion": "Big-Omega (Ω)",
        "escenario": "Mejor de los casos",
        "complejidad_dominante": "Ω(1)",
    }
