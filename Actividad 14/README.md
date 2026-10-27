# Actividad 11: Analizador de Complejidad Algorítmica (Big-O y Big-Omega)

## Bloque de Identificación
- **Nombre de la actividad:** Actividad 11. Analizador de complejidad
- **Nombres del estudiante:** Daniel Ricardo Gutierrez Gorospe
- **Número de cuenta:** 203195
- **Materia:** Lenguajes de Computación
- **Fecha:** Octubre 2026

---

## 1. Arquitectura y Escalabilidad del Backend

Para esta fase del proyecto, el backend desarrollado en FastAPI se extendió integrando un motor de análisis de código fuente. Mediante el módulo AST (Abstract Syntax Tree) de Python, la API examina la estructura algorítmica de fragmentos de código enviados por el usuario para deducir su rendimiento temporal.

Se exponen tres operaciones principales:
1. **Endpoint `/analizar/archivo`:** Recibe un archivo `.py`, inspecciona su sintaxis e inyecta la complejidad asintótica en cada línea operativa. Finaliza con un bloque resumen indicando la complejidad dominante.
2. **Endpoint `/complejidad/peor-caso`:** Recibe un payload JSON con código en texto plano y calcula el límite asintótico superior.
3. **Endpoint `/complejidad/mejor-caso`:** Evalúa el mismo código para estimar el escenario más favorable o límite inferior.

---

## 2. Documentación de los Endpoints

### POST `/analizar/archivo`
Procesa un script subido a través de `multipart/form-data`. El servidor devuelve el mismo código modificado con la evaluación línea por línea y el dictamen global.

**Respuesta Exitosa (`200 OK`):**
```python
def ordenar_burbuja(arr):                       # O(N^2)
    n = len(arr)                                # O(N^2)
    for i in range(n):                          # O(N^2)
        for j in range(0, n-i-1):               # O(N^2)
            if arr[j] > arr[j+1]:               # O(N^2)
                arr[j], arr[j+1] = arr[j+1], arr[j] # O(N^2)
    return arr                                  # O(1)

# ==================================================
# RESUMEN DE COMPLEJIDAD IDENTIFICADA
# Suma de complejidades individuales: O(N^2)
# Complejidad de mayor grado (Dominante): O(N^2)
# ==================================================
