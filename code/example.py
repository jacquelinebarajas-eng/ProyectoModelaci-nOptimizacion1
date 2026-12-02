# Problema de optimización: Minimizar la distancia total recorrida por los 
# vehículos que reparten desde una bodega a 7 clientes, sin exceder la 
# capacidad de cada vehículo.
# Variables de decisión:
#         {  1   si algún vehículo va directamente del nodo i al nodo j,
#  x_ij = {
#         {  0   en otro caso
#  u_i  = carga acumulada del vehículo al salir del cliente i.
# i,j=0,1,...,7  (0 es la bodega)
# NOTA: x_ij ∈ {0,1} para i ≠ j  y  q_i≤u_i≤Q
# ------------------------------

from docplex.mp.model import Model

m = Model("Problema de repartación en un barrio divido por un río")

n = 7      # número de clientes
Q = 10     # capacidad de cada vehículo
K = 4      # número máximo de vehículos

# Conjuntos
nodos = [i for i in range(0, n+1)]      # 0,..,7 
clientes = [i for i in range(1, n+1)]   # 1,..,7
arcos = [(i, j) for i in nodos for j in nodos if i != j]   # 56 arcos

# Parámetros
punto_entrega = {0: "Bodega", 1: "Punto1", 2: "Punto2", 3: "Punto3",
          4: "Punto4", 5: "Punto5", 6: "Punto6", 7: "Punto7"}
q = {1: 3, 2: 4, 3: 5, 4: 4, 5: 3, 6: 2, 7: 3}    # q_i : demanda del cliente i

# c_ij : distancia por calles del nodo i al nodo j (metros)
D = [[   0, 1100,  800,  800,  700,  500,  500,  600],
     [1100,    0,  300,  700,  400,  800, 1000,  500],
     [ 800,  300,    0,  400,  300,  500,  700,  200],
     [ 800,  700,  400,    0,  500,  500,  700,  200],
     [ 700,  400,  300,  500,    0,  400,  600,  300],
     [ 500,  800,  500,  500,  400,    0,  200,  300],
     [ 500, 1000,  700,  700,  600,  200,    0,  500],
     [ 600,  500,  200,  200,  300,  300,  500,    0]]
c = {(i, j): D[i][j] for (i, j) in arcos}

# Definir variables de decision
x = m.binary_var_dict(arcos, name='x')
u = m.continuous_var_dict(clientes, lb=0, name='u')

# Definir las restricciones
m.add_constraints(m.sum(x[i, j] for i in nodos if i != j) == 1 for j in clientes)
m.add_constraints(m.sum(x[i, j] for j in nodos if j != i) == 1 for i in clientes)
m.add_constraint(m.sum(x[0, j] for j in clientes) == m.sum(x[i, 0] for i in clientes))
m.add_constraint(m.sum(x[0, j] for j in clientes) <= K)
m.add_constraints(u[j] >= u[i] + q[j] - Q*(1 - x[i, j])
                  for i in clientes for j in clientes if i != j)
m.add_constraints(u[i] >= q[i] for i in clientes)
m.add_constraints(u[i] <= Q for i in clientes)

# Definir la funcion objetivo
m.minimize(m.sum(c[i, j]*x[i, j] for (i, j) in arcos))

# Resolver e imprimir solucion
solution = m.solve(log_output=True)
print(solution)

if solution:
    print("Distancia total = ", m.objective_value, "m")

    # arcos usados en la solución
    for (i, j) in arcos:
        if x[i, j].solution_value > 0.5:
            print("x[", i, ",", j, "] = 1  |", punto_entrega[i], "->", punto_entrega[j],
                  "| distancia =", c[i, j])

    # reconstruir las rutas siguiendo los arcos desde la bodega
    siguiente = {i: j for (i, j) in arcos if x[i, j].solution_value > 0.5}
    rutas = []
    for j in clientes:
        if x[0, j].solution_value > 0.5:
            ruta = [0, j]
            while ruta[-1] != 0:
                ruta.append(siguiente[ruta[-1]])
            rutas.append(ruta)
    rutas.sort(key=lambda ruta: -len(ruta))   # la ruta más larga primero

    for r in range(len(rutas)):
        ruta = rutas[r]
        carga = 0
        print("\nRuta", r+1, ":", " -> ".join(punto_entrega[k] for k in ruta))
        for k in ruta[1:-1]:
            carga = carga + q[k]
            print("   ", punto_entrega[k], "| demanda =", q[k], "| carga acumulada =", carga)
        print("    distancia de la ruta =",
              sum(c[ruta[t], ruta[t+1]] for t in range(len(ruta)-1)))

m.export_as_lp(path=".")