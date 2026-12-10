# ------------------------------
# CVRP determinista de la zona de 20 puntos.
# Se resuelve el mismo modelo que en la construcción del plan, pero con la
# demanda de la instancia (mu_i), sin escenarios ni demanda robusta. 
#  ------------------------------

import os                            # rutas de archivos y carpetas (os.path.join, os.makedirs)
import json                          # guardar las rutas en un archivo .json
import math                          # math.ceil para el número mínimo de vehículos
import time                          # medir el tiempo de ejecución
import numpy as np                   # cargar los datos guardados en .npz
from docplex.mp.model import Model   # construir y resolver el modelo con CPLEX

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"
os.makedirs(carpeta_resultados, exist_ok=True)

tiempo_limite = 120      # segundos, igual que en los planes robustos

datos = np.load(os.path.join(carpeta_datos, "datos.npz"))
D = datos["D"]
q = datos["dem"].astype(float)      # demanda de la instancia (q[0] = 0, depósito)
Q = float(datos["Q"])
n = D.shape[0] - 1

# Conjuntos
N = range(1, n+1)                    # puntos de entrega
V = range(0, n+1)                    # depósito + puntos
A = [(i, j) for i in V for j in V if i != j]

# Modelo
m = Model(name="CVRP_determinista")

# Variables de decisión
x = m.binary_var_dict(A, name="x")
u = {i: m.continuous_var(lb=q[i], ub=Q, name="u_%d" % i) for i in N}

# Función objetivo: distancia total
m.minimize(m.sum(D[i, j]*x[i, j] for (i, j) in A))

# A cada punto llega y sale exactamente un vehículo
for j in N:
    m.add_constraint(m.sum(x[i, j] for i in V if i != j) == 1)
for i in N:
    m.add_constraint(m.sum(x[i, j] for j in V if j != i) == 1)

# Los vehículos que salen del depósito son los mismos que regresan
m.add_constraint(m.sum(x[0, j] for j in N) == m.sum(x[i, 0] for i in N))

# Capacidad redondeada
m.add_constraint(m.sum(x[0, j] for j in N) >= math.ceil(q[1:].sum() / Q))

# Ciclos de dos puntos
for i in N:
    for j in N:
        if i < j:
            m.add_constraint(x[i, j] + x[j, i] <= 1)

# MTZ de carga reforzada
for i in N:
    for j in N:
        if i != j:
            m.add_constraint(u[j] >= u[i] + q[j] - Q*(1 - x[i, j])
                             + (Q - q[i] - q[j])*x[j, i])

m.parameters.timelimit = tiempo_limite

t0 = time.perf_counter()
sol = m.solve(log_output=False)
tiempo = time.perf_counter() - t0

sig = {i: j for (i, j) in A if x[i, j].solution_value > 0.5}
inicios = [j for j in N if x[0, j].solution_value > 0.5]
rutas = []
for j in inicios:
    ruta = [0, j]
    while ruta[-1] != 0:
        ruta.append(sig[ruta[-1]])
    rutas.append([int(v) for v in ruta])

costo = m.objective_value
gap = m.solve_details.mip_relative_gap
print("Variables:", m.number_of_variables, "| restricciones:", m.number_of_constraints)
print("Estado:", m.solve_details.status)
print("Rutas:", len(rutas), "| distancia =", round(costo),
      "| brecha CPLEX =", round(100*gap, 2), "% | tiempo =", round(tiempo, 2), "s")
for r in rutas:
    print("  carga =", int(sum(q[c] for c in r[1:-1])), "| ruta:", r)

with open(os.path.join(carpeta_resultados, "cvrp_determinista.json"), "w") as f:
    json.dump({"rutas": rutas, "costo": costo, "gap": gap, "tiempo": tiempo}, f)
print("Guardado: result/cvrp_determinista.json")