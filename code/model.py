# Problema de optimización: para cada omega, minimizar la distancia
# total de las rutas usando la demanda robusta d_rob como demanda q_i.
# Variables de decisión:
#         {  1   si algún vehículo va directamente del nodo i al nodo j,
#  x_ij = {
#         {  0   en otro caso
#  u_i  = carga acumulada del vehículo al salir del cliente i.
# i,j = 0,1,...,n  (0 es el depósito)
# NOTA: x_ij ∈ {0,1} para i ≠ j  y  q_i ≤ u_i ≤ Q

import os                            # rutas de archivos y carpetas (os.path.join, os.makedirs)
import math                          # math.ceil para el número mínimo de vehículos
import json                          # guardar las rutas en un archivo .json
import time                          # medir el tiempo de ejecución
import numpy as np                   # cargar los datos guardados en .npz
from docplex.mp.model import Model   # construir y resolver el modelo con CPLEX

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"
os.makedirs(carpeta_resultados, exist_ok=True)

tiempo_max = 120     # segundos de CPLEX por modelo

datos = np.load(os.path.join(carpeta_datos, "datos.npz"))
esc = np.load(os.path.join(carpeta_resultados, "escenarios.npz"))
D = datos["D"]
Q = float(datos["Q"])
omegas = list(esc["omegas"])
d_rob = esc["d_rob"]
n = len(D) - 1

# Conjuntos
# V = 0,1,2...20, donde 0 es la bodega y 1,2,..,20 son los puntos de entrega
nodos = [i for i in range(0, n+1)]  
# Puntos de entrega = 1,2,..20 
clientes = [i for i in range(1, n+1)]
# Cada arco $(i, j)$ representa el viaje directo del nodo i al nodo j
# Son ordenados porque (3, 5) y (5, 3) son arcos distintos, uno de ida y otro de regreso.
arcos = [(i, j) for i in nodos for j in nodos if i != j]

# Parámetros fijos
c = {(i, j): D[i, j] for (i, j) in arcos}     # c_ij : distancia por calles

resultados = []
inicio_total = time.perf_counter()            # inicia el cronómetro total

for w in range(len(omegas)):
    inicio = time.perf_counter()              # inicia el cronómetro de este omega

    q = {i: d_rob[w][i-1] for i in clientes}  # q_i : demanda robusta con este omega

    m = Model("CVRP_omega_" + str(omegas[w]))

    # Definir variables de decision
    x = m.binary_var_dict(arcos, name='x')
    u = m.continuous_var_dict(clientes, lb=q, ub=Q, name='u')

    # Definir las restricciones
    m.add_constraints(m.sum(x[i, j] for i in nodos if i != j) == 1 for j in clientes)
    m.add_constraints(m.sum(x[i, j] for j in nodos if j != i) == 1 for i in clientes)
    m.add_constraint(m.sum(x[0, j] for j in clientes) == m.sum(x[i, 0] for i in clientes))
    m.add_constraint(m.sum(x[0, j] for j in clientes) >= math.ceil(sum(q.values())/Q))
    m.add_constraints(x[i, j] + x[j, i] <= 1
                      for i in clientes for j in clientes if i < j)
    m.add_constraints(u[j] >= u[i] + q[j] - Q*(1 - x[i, j]) + (Q - q[i] - q[j])*x[j, i]
                      for i in clientes for j in clientes if i != j)

    # Definir la funcion objetivo
    m.minimize(m.sum(c[i, j]*x[i, j] for (i, j) in arcos))

    # Resolver
    m.parameters.timelimit = tiempo_max
    solution = m.solve(log_output=False)

    # Reconstruir las rutas siguiendo los arcos desde el depósito
    siguiente = {i: j for (i, j) in arcos if x[i, j].solution_value > 0.5}
    rutas = []
    for j in clientes:
        if x[0, j].solution_value > 0.5:
            ruta = [0, j]
            while ruta[-1] != 0:
                ruta.append(siguiente[ruta[-1]])
            rutas.append(ruta)

    tiempo_omega = time.perf_counter() - inicio      # tiempo total de este omega
    tiempo_cplex = m.solve_details.time              # tiempo que tardó solo CPLEX
    gap = m.solve_details.mip_relative_gap

    print("omega =", omegas[w], "| rutas =", len(rutas),
          "| costo planeado =", round(m.objective_value),
          "| brecha CPLEX =", round(100*gap, 2), "%",
          "| tiempo CPLEX =", round(tiempo_cplex, 2), "s",
          "| tiempo total =", round(tiempo_omega, 2), "s")

    resultados.append({"omega": float(omegas[w]), "rutas": rutas,
                       "costo_planeado": float(m.objective_value), "gap": float(gap),
                       "tiempo_cplex": float(tiempo_cplex),
                       "tiempo_total": float(tiempo_omega)})

tiempo_total = time.perf_counter() - inicio_total
print("\nTiempo total de ejecución:", round(tiempo_total, 2), "s",
      "(", round(tiempo_total/60, 2), "min )")

# Guardar las rutas
ruta_salida = os.path.join(carpeta_resultados, "rutas.json")
with open(ruta_salida, "w") as f:
    json.dump(resultados, f, indent=1)
print("Guardado:", ruta_salida)