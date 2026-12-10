# ------------------------------
# Lectura de la instancia completa Loggi-n401-k23.
# Se usan todos los clientes y la capacidad original de la instancia.
# ------------------------------

import os            # rutas de archivos (os.path.join)
import numpy as np   # matriz de distancias y guardado en .npz

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
archivo = os.path.join(carpeta_datos, "Loggi-n401-k23.vrp")

with open(archivo) as f:
    lineas = [l.strip() for l in f]

for l in lineas:
    if l.startswith("DIMENSION"):
        dim = int(l.split(":")[1])
    if l.startswith("CAPACITY"):
        Q = int(l.split(":")[1])

i_dist = lineas.index("EDGE_WEIGHT_SECTION")
i_coord = lineas.index("NODE_COORD_SECTION")
i_dem = lineas.index("DEMAND_SECTION")

valores = []
for l in lineas[i_dist+1 : i_coord]:
    valores = valores + [float(v) for v in l.split()]

D = np.zeros((dim, dim))
k = 0
for i in range(1, dim):
    for j in range(i):
        D[i, j] = valores[k]
        D[j, i] = valores[k]
        k = k + 1

coords = np.array([[float(v) for v in l.split()[1:3]]
                   for l in lineas[i_coord+1 : i_coord+1+dim]])
dem = np.array([int(l.split()[1]) for l in lineas[i_dem+1 : i_dem+1+dim]])

print("Instancia:", dim-1, "clientes, demanda total =", dem.sum(), ", capacidad Q =", Q)
print("Vehículos mínimos (demanda total / Q):", int(np.ceil(dem.sum()/Q)))

np.savez(os.path.join(carpeta_datos, "datos_400.npz"), D=D, coords=coords, dem=dem, Q=Q)
print("Guardado: data/datos_400.npz")
