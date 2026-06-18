import os
import subprocess
import csv
import matplotlib.pyplot as plt
import numpy as np

# Configuración de las pruebas
N = 800  # Tamaño de la matriz (800 es divisible por 1, 2, y 4)
REPeticiones = 2  # Número de repeticiones para promediar y mitigar ruido
procesos_mpi = [1, 2, 4]
hilos_openmp = [1, 2, 4, 8]

csv_file = "benchmark_results.csv"
executable = os.path.abspath("./matrix_mult.exe")

# Verificar que el ejecutable existe
if not os.path.exists(executable):
    if os.path.exists(executable + ".exe"):
        executable = executable + ".exe"
    else:
        print(f"Error: No se encontró el ejecutable '{executable}'. Compílalo primero.")
        exit(1)

print(f"Iniciando pruebas de rendimiento con N = {N}...")
print(f"Se ejecutarán combinaciones de Procesos MPI {procesos_mpi} e Hilos OpenMP {hilos_openmp}.")
print(f"Cada configuración se repetirá {REPeticiones} veces.")

results = []

# Encabezados de CSV
fields = ["N", "MPI_Procs", "OMP_Threads", "Total_Cores", "Total_Time_s", "Calc_Time_s"]

for procs in procesos_mpi:
    for threads in hilos_openmp:
        total_cores = procs * threads
        print(f"\nCorriendo: MPI={procs}, OpenMP={threads} (Total Cores={total_cores})...")
        
        total_times = []
        calc_times = []
        
        for r in range(REPeticiones):
            # Configurar variable de entorno para OpenMP
            env = os.environ.copy()
            env["OMP_NUM_THREADS"] = str(threads)
            
            # Comando mpiexec: pasamos N, ruta absoluta y directorio de trabajo para evitar bloqueos en Windows
            cwd = os.getcwd()
            cmd = ["mpiexec", "-wdir", cwd, "-n", str(procs), executable, str(N), "0"]
            
            try:
                res = subprocess.run(cmd, env=env, capture_output=True, text=True, check=True)
                # Buscar la línea RESULT
                result_line = None
                for line in res.stdout.splitlines():
                    if line.startswith("RESULT|"):
                        result_line = line
                        break
                
                if result_line:
                    # RESULT|N|procesos|hilos|tiempo_total|tiempo_calc_max|verificado
                    parts = result_line.strip().split("|")
                    total_time = float(parts[4])
                    calc_time = float(parts[5])
                    
                    total_times.append(total_time)
                    calc_times.append(calc_time)
                    print(f"  Repetición {r+1}: Total = {total_time:.4f}s, Cálculo = {calc_time:.4f}s")
                else:
                    print(f"  Error en repetición {r+1}: No se encontró salida 'RESULT'")
                    print("Salida estándar del programa:", res.stdout)
                    print("Salida de error:", res.stderr)
            except Exception as e:
                print(f"  Error ejecutando comando: {e}")
                
        if total_times:
            avg_total_time = sum(total_times) / len(total_times)
            avg_calc_time = sum(calc_times) / len(calc_times)
            results.append({
                "N": N,
                "MPI_Procs": procs,
                "OMP_Threads": threads,
                "Total_Cores": total_cores,
                "Total_Time_s": avg_total_time,
                "Calc_Time_s": avg_calc_time
            })
            print(f"-> Promedio: Total = {avg_total_time:.4f}s, Cálculo = {avg_calc_time:.4f}s")

# Guardar resultados en CSV
with open(csv_file, mode='w', newline='') as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    for row in results:
        writer.writerow(row)

print(f"\nResultados guardados en '{csv_file}'.")

# Leer los datos del CSV y calcular Speedup y Eficiencia
data = []
with open(csv_file, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
        data.append({
            "N": int(row["N"]),
            "MPI_Procs": int(row["MPI_Procs"]),
            "OMP_Threads": int(row["OMP_Threads"]),
            "Total_Cores": int(row["Total_Cores"]),
            "Total_Time_s": float(row["Total_Time_s"]),
            "Calc_Time_s": float(row["Calc_Time_s"])
        })

# Encontrar el tiempo base secuencial real (MPI=1, OMP=1)
base_time = next(d["Total_Time_s"] for d in data if d["MPI_Procs"] == 1 and d["OMP_Threads"] == 1)
base_calc_time = next(d["Calc_Time_s"] for d in data if d["MPI_Procs"] == 1 and d["OMP_Threads"] == 1)

print(f"\nTiempo base secuencial (1 MPI, 1 OpenMP): {base_time:.4f}s (Cálculo: {base_calc_time:.4f}s)")

# Agregar Speedup y Eficiencia
for d in data:
    d["Speedup"] = base_time / d["Total_Time_s"]
    d["Speedup_Calc"] = base_calc_time / d["Calc_Time_s"]
    d["Efficiency"] = d["Speedup"] / d["Total_Cores"]
    d["Efficiency_Calc"] = d["Speedup_Calc"] / d["Total_Cores"]

# Generar Gráficos
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 5))

# Colores y marcadores para los distintos números de procesos MPI
colors = {1: '#1f77b4', 2: '#ff7f0e', 4: '#2ca02c'}
markers = {1: 'o', 2: 's', 4: '^'}

# 1. Gráfico de Tiempo de Ejecución
for procs in procesos_mpi:
    subset = [d for d in data if d["MPI_Procs"] == procs]
    subset = sorted(subset, key=lambda x: x["OMP_Threads"])
    threads_list = [s["OMP_Threads"] for s in subset]
    times_list = [s["Total_Time_s"] for s in subset]
    
    ax1.plot(threads_list, times_list, marker=markers[procs], color=colors[procs], 
             linewidth=2, label=f'{procs} Proceso(s) MPI')

ax1.set_title(f'Tiempo Total de Ejecución vs Hilos (N={N})', fontsize=12, fontweight='bold')
ax1.set_xlabel('Hilos OpenMP por Proceso', fontsize=10)
ax1.set_ylabel('Tiempo de Ejecución (segundos)', fontsize=10)
ax1.set_xticks(hilos_openmp)
ax1.legend(loc='upper right')
ax1.grid(True, linestyle='--', alpha=0.7)

# 2. Gráfico de Speedup
for procs in procesos_mpi:
    subset = [d for d in data if d["MPI_Procs"] == procs]
    subset = sorted(subset, key=lambda x: x["OMP_Threads"])
    threads_list = [s["OMP_Threads"] for s in subset]
    speedups = [s["Speedup"] for s in subset]
    
    ax2.plot(threads_list, speedups, marker=markers[procs], color=colors[procs], 
             linewidth=2, label=f'{procs} Proceso(s) MPI')

# Línea de Speedup Ideal (para hilos * procesos)
# Para graficar el speedup ideal respecto a cores totales, podemos dibujar una referencia
# Pero aquí el eje X es hilos por proceso. Para MPI=1, ideal es threads. Para MPI=2, ideal es 2 * threads.
# Dibujaremos la referencia ideal de MPI=1
ax2.plot(hilos_openmp, hilos_openmp, linestyle='--', color='gray', alpha=0.7, label='Ideal (1 MPI)')

ax2.set_title('Speedup del Sistema vs Hilos', fontsize=12, fontweight='bold')
ax2.set_xlabel('Hilos OpenMP por Proceso', fontsize=10)
ax2.set_ylabel('Speedup (T_seq / T_par)', fontsize=10)
ax2.set_xticks(hilos_openmp)
ax2.legend(loc='upper left')
ax2.grid(True, linestyle='--', alpha=0.7)

# 3. Gráfico de Eficiencia
for procs in procesos_mpi:
    subset = [d for d in data if d["MPI_Procs"] == procs]
    subset = sorted(subset, key=lambda x: x["OMP_Threads"])
    threads_list = [s["OMP_Threads"] for s in subset]
    efficiencies = [s["Efficiency"] for s in subset]
    
    ax3.plot(threads_list, efficiencies, marker=markers[procs], color=colors[procs], 
             linewidth=2, label=f'{procs} Proceso(s) MPI')

ax3.axhline(y=1.0, linestyle='--', color='gray', alpha=0.7, label='Eficiencia Ideal (100%)')
ax3.set_title('Eficiencia del Sistema vs Hilos', fontsize=12, fontweight='bold')
ax3.set_xlabel('Hilos OpenMP por Proceso', fontsize=10)
ax3.set_ylabel('Eficiencia (Speedup / Cores Totales)', fontsize=10)
ax3.set_xticks(hilos_openmp)
ax3.set_ylim(0, 1.2)
ax3.legend(loc='lower left')
ax3.grid(True, linestyle='--', alpha=0.7)

plt.tight_layout()
plot_file = "performance_charts.png"
plt.savefig(plot_file, dpi=300)
print(f"Gráficas de rendimiento guardadas en '{plot_file}'.")
plt.close()
