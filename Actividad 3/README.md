# Práctica: Operaciones de Cadenas y Lenguajes con FastAPI

### Datos de Identificación
* **Nombre del Alumno:** Daniel Ricardo Gutiérrez Gorospe
* **Número de Cuenta:** 203195
* **Nombre de la Actividad:** Implementación de operaciones con cadenas y lenguajes

---

## Definiciones Iniciales
* **Alfabeto ($\Sigma$):** $\{'a', 'b'\}$
* **Lenguaje $L$:** $\{\lambda, 'a', 'b'\} \rightarrow \{\text{""}, 'a', 'b'\}$
* **Lenguaje $M$:** $\{'b', 'aa'\}$

*(Nota: $\lambda$ representa la cadena vacía `""`)*

---

## Resultados de los Ejercicios

### 1. Operaciones de Conjuntos
* **$L \cup M$ (Unión):**
  * `POST /lenguajes/union`
  * **Resultado:** `{"", "a", "b", "aa"}`
* **$L \cap M$ (Intersección):**
  * `POST /lenguajes/interseccion`
  * **Resultado:** `{"b"}`
* **$L - M$ (Diferencia L - M):**
  * `POST /lenguajes/diferencia`
  * **Resultado:** `{"", "a"}`
* **$M - L$ (Diferencia M - L):**
  * `POST /lenguajes/diferencia`
  * **Resultado:** `{"aa"}`

---

### 2. Operaciones sobre Cadenas
* **$L \cdot M$ (Concatenación $L$ con $M$):**
  * `POST /lenguajes/concatenar`
  * **Cálculo:** $\{\lambda \cdot b, \lambda \cdot aa, a \cdot b, a \cdot aa, b \cdot b, b \cdot aa\}$
  * **Resultado:** `{"b", "aa", "ab", "aaa", "bb", "baa"}`
* **$M \cdot L$ (Concatenación $M$ con $L$):**
  * `POST /lenguajes/concatenar`
  * **Cálculo:** $\{b \cdot \lambda, b \cdot a, b \cdot b, aa \cdot \lambda, aa \cdot a, aa \cdot b\}$
  * **Resultado:** `{"b", "ba", "bb", "aa", "aaa", "aab"}`
* **$M^2$ (Potencia 2 de $M$):**
  * `POST /lenguajes/potencia` con `k=2`
  * **Cálculo:** $\{b, aa\} \cdot \{b, aa\}$
  * **Resultado:** `{"bb", "baa", "aab", "aaaa"}`

---

### 3. Clausura de Kleene y Combinación
* **$L^*$ (Primeros 8 elementos):**
  * `POST /lenguajes/clausura-kleene` con `k=8`
  * Como $L = \{\lambda, 'a', 'b'\}$, $L^*$ genera todas las cadenas posibles sobre $\{a, b\}$.
  * **Resultado:** `["", "a", "b", "aa", "ab", "ba", "bb", "aaa"]`
* **$M^*$ (Primeros 8 elementos):**
  * `POST /lenguajes/clausura-kleene` con `k=8`
  * Generado por potencias de $\{b, aa\}$ ordenadas por longitud:
    * $M^0 = \{\lambda\}$
    * $M^1 = \{b, aa\}$
    * $M^2 = \{bb, baa, aab, aaaa\}$
    * $M^3 = \{bbb, \dots\}$
  * **Resultado:** `["", "b", "aa", "bb", "aab", "baa", "aaaa", "bbb"]`
* **Operación combinada $(L \cdot M) \cup (M^* \cap L^2)$:**
  * **Paso A:** $L \cdot M = \{\text{"b"}, \text{"aa"}, \text{"ab"}, \text{"aaa"}, \text{"bb"}, \text{"baa"}\}$
  * **Paso B:** $L^2 = \{\lambda, a, b\}^2 = \{\text{""}, \text{"a"}, \text{"b"}, \text{"aa"}, \text{"ab"}, \text{"ba"}, \text{"bb"}\}$
  * **Paso C:** $M^* \cap L^2 = \{\text{""}, \text{"b"}, \text{"aa"}, \text{"bb"}\}$
  * **Paso D:** $(L \cdot M) \cup (M^* \cap L^2)$
  * **Resultado Final:** `{"", "b", "aa", "ab", "ba", "bb", "aaa", "baa"}`
