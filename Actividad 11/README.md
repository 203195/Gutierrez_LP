# Actividad 11: Analizador de Complejidad Algorítmica (Big-O y Big-Omega)

## Datos de Identificación
* **Nombre de la actividad:** Actividad 11 - Analizador de Complejidad
* **Nombre del estudiante:** Daniel Ricardo Gutiérrez Gorospe
* **Número de cuenta:** 203195
* **Materia:** Lenguajes de Computación
* **Fecha:** 6 de Octubre 2026

---

## Descripción de la Escalación del Backend

Se han incorporado nuevos servicios web a la API REST previa (desarrollada en FastAPI) para el análisis de complejidad temporal en programas en código fuente Python[cite: 1, 3]. 

El analizador de complejidad procesa la estructura sintáctica del código enviado (mediante análisis AST) e identifica las cotas asintóticas de complejidad en:
1. **Peor de los casos (Big-O):** Anota la complejidad línea por línea mediante comentarios `# O(...)`, calcula el grado dominante y realiza la suma analítica de las complejidades. Devuelve un archivo estructurado `.py` anotado[cite: 3].
2. **Endpoint `/complejidad/peor-caso`:** Devuelve únicamente el análisis del peor de los casos (Cota Superior / Notación Big-O)[cite: 3].
3. **Endpoint `/complejidad/mejor-caso`:** Devuelve el análisis del mejor de los casos (Cota Inferior / Notación Big-Omega $\Omega$)[cite: 3].

---

## Documentación Operativa de los Endpoints

### 1. Endpoint: `POST /analizar/archivo`
Analiza un archivo fuente subido (`multipart/form-data`) y retorna el contenido del archivo con comentarios por línea y resumen final de complejidad[cite: 3].

* **Entrada:** Archivo `.py` adjunto.
* **Respuesta (`200 OK`):** Texto plano anotado[cite: 3].

#### Ejemplo de salida recibida:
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
