import ast
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI(
    title="Analizador de Autómatas y Complejidad Algorítmica",
    description="API REST para evaluación de autómatas finitos y análisis asintótico de código fuente",
    version="2.0.0"
)

def analizar_linea_por_linea(code_str: str):
    tree = ast.parse(code_str)
    lines = code_str.splitlines()
    line_complexities = ["O(1)"] * len(lines)
    
    class LoopVisitor(ast.NodeVisitor):
        def visit_For(self, node):
            for l in range(node.lineno - 1, node.end_lineno):
                if line_complexities[l] == "O(1)":
                    line_complexities[l] = "O(N)"
                elif line_complexities[l] == "O(N)":
                    line_complexities[l] = "O(N^2)"
            self.generic_visit(node)

        def visit_While(self, node):
            for l in range(node.lineno - 1, node.end_lineno):
                if line_complexities[l] == "O(1)":
                    line_complexities[l] = "O(N)"
                elif line_complexities[l] == "O(N)":
                    line_complexities[l] = "O(N^2)"
            self.generic_visit(node)

    LoopVisitor().visit(tree)
    
    has_n2 = any("O(N^2)" in c for c in line_complexities)
    has_n = any("O(N)" in c for c in line_complexities)
    
    if has_n2:
        max_degree = "O(N^2)"
        sum_total = "O(N^2)"
    elif has_n:
        max_degree = "O(N)"
        sum_total = "O(N)"
    else:
        max_degree = "O(1)"
        sum_total = "O(1)"
        
    annotated_lines = []
    for idx, line in enumerate(lines):
        annotated_lines.append(f"{line:<45} # {line_complexities[idx]}")
        
    summary_block = (
        "\n# " + "="*50 + "\n"
        "# RESUMEN DE COMPLEJIDAD IDENTIFICADA\n"
        f"# Suma de complejidades individuales: {sum_total}\n"
        f"# Complejidad de mayor grado (Dominante): {max_degree}\n"
        "# " + "="*50 + "\n"
    )
    
    return "\n".join(annotated_lines) + summary_summary_block if False else "\n".join(annotated_lines) + summary_block, max_degree, sum_total

@app.post("/analizar/archivo", response_class=PlainTextResponse)
async def analizar_archivo(file: UploadFile = File(...)):
    try:
        content = (await file.read()).decode("utf-8")
        annotated_code, _, _ = analizar_linea_por_linea(content)
        return annotated_code
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al analizar archivo: {str(e)}")

class CodePayload(BaseModel):
    codigo: str

@app.post("/complejidad/peor-caso")
def peor_caso(payload: CodePayload):
    try:
        _, max_degree, sum_total = analizar_linea_por_linea(payload.codigo)
        return {
            "notacion": "Big-O",
            "caso": "Peor de los casos",
            "complejidad_dominante": max_degree,
            "suma_complejidades": sum_total
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error en analisis de peor caso: {str(e)}")

@app.post("/complejidad/mejor-caso")
def mejor_caso(payload: CodePayload):
    try:
        return {
            "notacion": "Big-Omega (Ω)",
            "caso": "Mejor de los casos",
            "complejidad_dominante": "Ω(1)",
            "suma_complejidades": "Ω(1)"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error en analisis de mejor caso: {str(e)}")
