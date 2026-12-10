# ------------------------------
# Evaluemos cada plan por simulación Monte Carlo.
# Se simulan M días con demandas Poisson Si en el cliente i la carga
# supera Q, la ruta falla y el vehículo hace un desvío al depósito.
# ------------------------------

import os            # rutas de archivos y carpetas (os.path.join, os.makedirs)
import csv           # guardar los resultados en un archivo .csv
import json          # leer las rutas de cada plan
import numpy as np   # simulación Poisson de la demanda y promedios

M = 1000         # días simulados
semilla = 2019

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"
os.makedirs(carpeta_resultados, exist_ok=True)

datos = np.load(os.path.join(carpeta_datos, "datos.npz"))
esc = np.load(os.path.join(carpeta_resultados, "escenarios.npz"))

D = datos["D"]
Q = float(datos["Q"])
lam = esc["lam"]

with open(os.path.join(carpeta_resultados, "rutas.json")) as f:
    planes = json.load(f)

costo_nominal = planes[0]["costo_planeado"]     # plan con omega = 0
filas = []

for plan in planes:
    rutas = plan["rutas"]
    rng = np.random.default_rng(semilla)        # mismos días para todos los planes

    costo_plan = sum(D[r[t], r[t+1]] for r in rutas for t in range(len(r)-1))
    dias_con_falla = 0
    rutas_con_falla = 0
    costo_real = np.zeros(M)

    for dia in range(M):
        demanda = np.concatenate(([0], rng.poisson(lam)))   # demanda real del día
        desvios = 0.0
        falla_dia = False
        for r in rutas:
            carga = 0.0
            falla_ruta = False
            for i in r[1:-1]:
                carga = carga + demanda[i]
                while carga > Q:                  # se agota la capacidad en i
                    desvios = desvios + 2*D[i, 0]  # ir al depósito y volver
                    carga = carga - Q
                    falla_ruta = True
            if falla_ruta:
                rutas_con_falla = rutas_con_falla + 1
                falla_dia = True
        if falla_dia:
            dias_con_falla = dias_con_falla + 1
        costo_real[dia] = costo_plan + desvios

    real = costo_real.mean()
    fila = {"omega": plan["omega"],
            "num_rutas": len(rutas),
            "P_plan(falla)": round(dias_con_falla / M, 3),
            "P_ruta(falla)": round(rutas_con_falla / (M*len(rutas)), 3),
            "costo_planeado": round(float(costo_plan)),
            "costo_extra": round(float(costo_plan / costo_nominal), 3),
            "costo_real_esperado": round(real),
            "DeltaD": round(real - costo_plan),
            "I": round(float(real / costo_plan), 3),
            "gap_CPLEX": round(plan["gap"], 4)}
    filas.append(fila)
    print(fila)

# Guardar los resultados
ruta_salida = os.path.join(carpeta_resultados, "resultados.csv")

with open(ruta_salida, "w", newline="") as f:
    escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
    escritor.writeheader()
    escritor.writerows(filas)
print("Guardado:", ruta_salida)