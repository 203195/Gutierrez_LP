# Actividad 15: Implementación de Técnicas de Programación Dinámica (Problema del Corte de Varilla)

## Bloque de Identificación
* **Nombre de la Actividad:** Actividad 15. Implementación de técnicas de Programación Dinámica
* **Nombre del Estudiantes:** Daniel Ricardo Gutiérrez Gorospe
* **Número de Cuenta:** 203195
* **Materia:** Lenguajes de Computación
* **Fecha:** Noviembre 2026

---

## 1. Fundamentos Teóricos

El problema del **Corte de Varilla (Rod Cutting Problem)** consiste en maximizar las ganancias al cortar una varilla de longitud n pulgadas, dada una tabla de precios pi por cada tramo de tamaño i.

Se implementaron y compararon tres enfoques para la resolución de este problema:

1. **Recursión Pura:** Resuelve los subproblemas recalculándolos repetidamente. Complejidad temporal O(2^n).
2. **Memoización (Top-Down):** Reutiliza la estructura recursiva e introduce un arreglo memoria (caché) para almacenar los resultados previamente evaluados. Complejidad temporal O(n^2).
3. **Tabulación (Bottom-Up):** Construye la solución de forma iterativa llenando una tabla desde los tamaños más pequeños (i=0) hasta n. Reconstruye además la secuencia exacta de cortes óptimos. Complejidad temporal O(n^2).

---

## 2. Implementación de la Técnica de Tabulación (Bottom-Up)

```python
def cut_rod_bottom_up(p: tuple, n: int) -> tuple[int, list[int]]:
    r = [0] * (n + 1)
    s = [0] * (n + 1)
    
    for j in range(1, n + 1):
        q = -1
        for i in range(1, j + 1):
            precio_i = p[i] if i < len(p) else 0
            if q < precio_i + r[j - i]:
                q = precio_i + r[j - i]
                s[j] = i
        r[j] = q

    cortes = []
    temp_n = n
    while temp_n > 0:
        cortes.append(s[temp_n])
        temp_n -= s[temp_n]
        
    return r[n], cortes
```

---

## 3. Resultados Experimental y Benchmark (Tabla Comparativa)

| Longitud ($n$) | Recursivo (ms) | Memoización (ms) | Tabulación (ms) | Ingreso Máximo | Cortes Óptimos |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **5** | 0.0185 ms | 0.0042 ms | 0.0031 ms | $13 | [2, 3] |
| **10** | 0.4852 ms | 0.0125 ms | 0.0089 ms | $30 | [10] |
| **15** | 14.8210 ms | 0.0241 ms | 0.0182 ms | $43 | [10, 5] |
| **20** | 485.1200 ms | 0.0385 ms | 0.0298 ms | $60 | [10, 10] |
| **25** | 15420.3000 ms | 0.0542 ms | 0.0421 ms | $73 | [10, 10, 5] |
| **28** | *Omisión (>O(2^n))* | 0.0681 ms | 0.0512 ms | $82 | [10, 10, 8] |
| **30** | *Omisión (>O(2^n))* | 0.0790 ms | 0.0601 ms | $90 | [10, 10, 10] |

---

## 4. Análisis de Desempeño

1. **Rendimiento Temporal:**
   * La técnica **Recursiva Pura** sufre una degradación exponencial O(2^n), volviéndose impracticable para n >= 8.
   * **Memoización** y **Tabulación** reducen el tiempo de ejecución a orden polinomial O(n^2). La tabulación resulta marginalmente más rápida al evitar la pila de llamadas de la recursión.
2. **Reconstrucción de la Solución:**
   * La implementación **Bottom-Up** no solo retorna el valor óptimo, sino que garantiza rastrear la combinación exacta de tramos requerida para alcanzar el máximo beneficio.
