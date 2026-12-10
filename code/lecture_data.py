# ------------------------------
# # Leemos la instancia Loggi-n401-k23 (Belém, Brasil) en formato CVRPLIB:
#    - matriz de distancias por calles (formato LOWER_ROW),
#    - coordenadas de cada nodo (solo para graficar),
#    - demanda de cada cliente.
# Se toma un barrio de n clientes alejado del depósito.
# ------------------------------

import os            # rutas de archivos y carpetas (os.path.join, os.makedirs)
import numpy as np   # matriz de distancias, selección de la zona (argsort, ix_) y guardado en .npz

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
os.makedirs(carpeta_datos, exist_ok=True)     # crea la carpeta si no existe

archivo = os.path.join(carpeta_datos, "Loggi-n401-k23.vrp")
n = 20       # número de clientes de la submuestra
Q = 25       # capacidad de cada vehículo 

# Leer el archivo
with open(archivo) as f:
    lineas = [l.strip() for l in f]

for l in lineas:
    if l.startswith("DIMENSION"):
        dim = int(l.split(":")[1])      # número de nodos (depósito + clientes)

i_dist = lineas.index("EDGE_WEIGHT_SECTION")
i_coord = lineas.index("NODE_COORD_SECTION")
i_dem = lineas.index("DEMAND_SECTION")

# Matriz de distancias: en LOWER_ROW la fila i trae d(i,0), ..., d(i,i-1)
valores = []
for l in lineas[i_dist+1 : i_coord]:
    valores = valores + [float(v) for v in l.split()]

D_total = np.zeros((dim, dim))
k = 0
for i in range(1, dim):
    for j in range(i):
        D_total[i, j] = valores[k]
        D_total[j, i] = valores[k]      # la matriz es simétrica
        k = k + 1

# Coordenadas y demandas
coords_total = np.array([[float(v) for v in l.split()[1:3]]
                         for l in lineas[i_coord+1 : i_coord+1+dim]])
dem_total = np.array([int(l.split()[1]) for l in lineas[i_dem+1 : i_dem+1+dim]])

print("Instancia:", dim-1, "clientes, demanda total =", dem_total.sum())

# Submuestra: barrio alejado del depósito.
# Centro del barrio = cliente en el percentil 75 de distancia al depósito;
# Se toman los n clientes más cercanos a ese centro.
dist_deposito = D_total[0, 1:]
centro = np.argsort(dist_deposito)[int(0.75*len(dist_deposito))] + 1
orden = [j for j in np.argsort(D_total[centro]) if j != 0]
idx = [0] + orden[:n]          # depósito + puntos de la zona

D = D_total[np.ix_(idx, idx)]  # distancias de la submuestra
coords = coords_total[idx]
dem = dem_total[idx]

print("Submuestra:", n, "clientes, demanda total =", dem.sum(), ", capacidad Q =", Q)
print("Distancia del depósito al barrio: entre", D[0, 1:].min(), "y", D[0, 1:].max())

# Guardar los datos
ruta_salida = os.path.join(carpeta_datos, "datos.npz")
np.savez(ruta_salida, D=D, coords=coords, dem=dem, idx=idx, Q=Q)
print("Guardado:", ruta_salida)