import random
import time
import tracemalloc

def karatsuba(x: int, y: int) -> int:
    """
    Multiplicación de enteros gigantes mediante el algoritmo recursivo de Karatsuba.
    Estrategia Divide y Vencerás.
    """
    if x < 10 or y < 10:
        return x * y

    str_x, str_y = str(x), str(y)
    n = max(len(str_x), len(str_y))
    m = n // 2

    high1, low1 = divmod(x, 10**m)
    high2, low2 = divmod(y, 10**m)

    z2 = karatsuba(high1, high2)
    z0 = karatsuba(low1, low2)
    z1 = karatsuba(high1 + low1, high2 + low2) - z2 - z0

    return (z2 * 10**(2 * m)) + (z1 * 10**m) + z0

def tradicional_multiplication(x: int, y: int) -> int:
    """
    Simulación de la multiplicación estándar / por defecto de Python.
    """
    return x * y

def benchmark_multiplication(func, x: int, y: int):
    """
    Mide el tiempo de ejecución (ms) y el consumo pico de memoria (KB).
    """
    tracemalloc.start()
    start_time = time.perf_counter()

    result = func(x, y)

    end_time = time.perf_counter()
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    exec_time_ms = (end_time - start_time) * 1000.0
    peak_mem_kb = peak_mem / 1024.0

    return result, exec_time_ms, peak_mem_kb

if __name__ == "__main__":
    digit_counts = [20, 50, 100]
    
    print("=========================================================================================")
    print("EVALUACIÓN DE COMPARED: MULTIPLICACIÓN TRADICIONAL VS ALGORITMO KARATSUBA")
    print("=========================================================================================\n")

    for digits in digit_counts:
        x = random.randint(10**(digits - 1), (10**digits) - 1)
        y = random.randint(10**(digits - 1), (10**digits) - 1)

        res_trad, t_trad, m_trad = benchmark_multiplication(tradicional_multiplication, x, y)
        
        res_karat, t_karat, m_karat = benchmark_multiplication(karatsuba, x, y)

        correctness = "CORRECTO" if res_trad == res_karat else "INCORRECTO"

        print(f"--- Prueba para {digits} dígitos ---")
        print(f"Verificación de Solución: {correctness}")
        print(f"Tradicional -> Tiempo: {t_trad:.4f} ms | Memoria Pico S(N): {m_trad:.2f} KB")
        print(f"Karatsuba   -> Tiempo: {t_karat:.4f} ms | Memoria Pico S(N): {m_karat:.2f} KB\n")
