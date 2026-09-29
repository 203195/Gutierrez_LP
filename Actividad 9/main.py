import time
import tracemalloc
import random
import matplotlib.pyplot as plt

def insertion_sort(arr):
    """Ordenamiento por Inserción (In-place)."""
    data = list(arr)
    for i in range(1, len(data)):
        key = data[i]
        j = i - 1
        while j >= 0 and data[j] > key:
            data[j + 1] = data[j]
            j -= 1
        data[j + 1] = key
    return data

def merge_sort(arr):
    """Ordenamiento por Mezcla (Merge Sort)."""
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    
    return _merge(left, right)

def _merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def benchmark_algorithm(algorithm, dataset):
    """Mide el tiempo de ejecución (s) y memoria máxima (KB) empleada."""
    tracemalloc.start()
    start_time = time.perf_counter()
    
    _ = algorithm(dataset)
    
    end_time = time.perf_counter()
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    execution_time = end_time - start_time
    peak_memory_kb = peak_mem / 1024.0
    return execution_time, peak_memory_kb

sizes = [1000, 100000, 1000000]
results = []

for size in sizes:
    data_no_rep = list(range(1, size + 1))
    random.shuffle(data_no_rep)
    
    data_with_rep = [random.randint(1, size) for _ in range(size)]
    
    datasets = [
        (size, "Sin repetición", data_no_rep),
        (size, "Con repetición", data_with_rep)
    ]
    
    for sz, condition, data in datasets:
        if sz <= 1000:
            t_ins, m_ins = benchmark_algorithm(insertion_sort, data)
            results.append({
                "algorithm": "Inserción",
                "size": sz,
                "condition": condition,
                "time_sec": t_ins,
                "memory_kb": m_ins
            })
        else:
            results.append({
                "algorithm": "Inserción",
                "size": sz,
                "condition": condition,
                "time_sec": None,
                "memory_kb": None
            })
            
        t_merge, m_merge = benchmark_algorithm(merge_sort, data)
        results.append({
            "algorithm": "Mezcla",
            "size": sz,
            "condition": condition,
            "time_sec": t_merge,
            "memory_kb": m_merge
        })

print(f"| {'Nombre del Algoritmo':<20} | {'Tamaño':<10} | {'Condición':<18} | {'Tiempo Total (s)':<18} | {'Memoria Máxima (KB)':<20} |")
print("|" + "-"*22 + "|" + "-"*12 + "|" + "-"*20 + "|" + "-"*20 + "|" + "-"*22 + "|")
for r in results:
    t_str = f"{r['time_sec']:.6f}" if r['time_sec'] is not None else "N/A (>10 min)"
    m_str = f"{r['memory_kb']:.2f}" if r['memory_kb'] is not None else "N/A"
    print(f"| {r['algorithm']:<20} | {r['size']:<10} | {r['condition']:<18} | {t_str:<18} | {m_str:<20} |")

res_1k = [r for r in results if r['size'] == 1000]
labels_1k = [f"{r['algorithm']}\n({r['condition']})" for r in res_1k]
times_1k = [r['time_sec'] for r in res_1k]
mem_1k = [r['memory_kb'] for r in res_1k]

plt.figure(figsize=(10, 5))
plt.bar(labels_1k, times_1k, color=['#4C72B0', '#55A868', '#C44E52', '#8172B0'])
plt.title("Gráfica 1. Comparación de Tiempo de Ejecución (N = 1,000)")
plt.xlabel("Tipo de Algoritmo y Condición")
plt.ylabel("Tiempo de Ejecución (Segundos)")
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()

plt.figure(figsize=(10, 5))
plt.bar(labels_1k, mem_1k, color=['#4C72B0', '#55A868', '#C44E52', '#8172B0'])
plt.title("Gráfica 2. Comparación de Consumo de Memoria (N = 1,000)")
plt.xlabel("Tipo de Algoritmo y Condición")
plt.ylabel("Memoria Máxima Utilizada (KB)")
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()

merge_times = [r['time_sec'] for r in results if r['algorithm'] == 'Mezcla' and r['condition'] == 'Sin repetición']
sizes_plot = [1000, 100000, 1000000]

plt.figure(figsize=(10, 5))
plt.plot(sizes_plot, merge_times, marker='o', linewidth=2, label='Mezcla (Merge Sort)', color='#55A868')
plt.title("Gráfica 3. Escalabilidad de Merge Sort con el Aumento de Datos")
plt.xlabel("Tamaño del Conjunto de Datos (N)")
plt.ylabel("Tiempo de Ejecución (Segundos)")
plt.xscale('log')
plt.grid(True, which="both", linestyle='--', alpha=0.7)
plt.legend()
plt.tight_layout()
plt.show()
