# ------------------------------
# Generemos las gráficas
#   - Costo planeado vs. costo real y probabilidad de falla
#   - Mapas de rutas
# ------------------------------

import os                          # rutas de archivos y carpetas (os.path.join, os.makedirs)
import csv                         # leer la tabla de resultados
import json                        # leer las rutas de cada plan
import numpy as np                 # cargar las coordenadas y calcular márgenes
import matplotlib.pyplot as plt    # gráficas

omega_robusto = 1.0      # plan robusto que se va a dibujar

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"
os.makedirs(carpeta_resultados, exist_ok=True)

datos = np.load(os.path.join(carpeta_datos, "datos.npz"))
coords = datos["coords"]

with open(os.path.join(carpeta_resultados, "rutas.json")) as f:
    planes = json.load(f)

with open(os.path.join(carpeta_resultados, "resultados.csv")) as f:
    filas = list(csv.DictReader(f))

w = [float(f["omega"]) for f in filas]

# Gráfica de compromiso
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
ax1.plot(w, [float(f["costo_planeado"]) for f in filas], "-o", label="Costo planeado")
ax1.plot(w, [float(f["costo_real_esperado"]) for f in filas], "-o", label="Costo real esperado")
ax1.set_xlabel("ω")
ax1.set_ylabel("Distancia total")
ax1.set_title("Costo planeado vs. costo real esperado")
ax1.legend()
ax2.plot(w, [float(f["P_plan(falla)"]) for f in filas], "-o", label="P_plan(falla)")
ax2.plot(w, [float(f["P_ruta(falla)"]) for f in filas], "-o", label="P_ruta(falla)")
ax2.set_xlabel("ω")
ax2.set_ylabel("Probabilidad")
ax2.set_ylim(0, 1)
ax2.set_title("Probabilidad de falla")
ax2.legend()
fig.tight_layout()
fig.savefig(os.path.join(carpeta_resultados, "compromiso_omega.png"), dpi=150)

# Mapas de rutas: plan nominal (omega = 0) y plan robusto
colores = plt.cm.tab10.colors
cli = coords[1:]
margen = 0.15 * max(np.ptp(cli[:, 0]), np.ptp(cli[:, 1]), 1)

for plan in planes:
    if plan["omega"] == 0:
        titulo, archivo = "Plan nominal (ω = 0)", "rutas_nominal.png"
    elif plan["omega"] == omega_robusto:
        titulo, archivo = f"Plan robusto (ω = {omega_robusto:g})", "rutas_robusto.png"
    else:
        continue

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
    for ax in (ax1, ax2):
        for r in range(len(plan["rutas"])):
            xy = coords[plan["rutas"][r]]
            ax.plot(xy[:, 0], xy[:, 1], "-o", ms=4, lw=1.2, color=colores[r % 10],
                    label=f"Ruta {r+1}")
        ax.plot(*coords[0], "ks", ms=9, label="Depósito")
    ax2.set_xlim(cli[:, 0].min() - margen, cli[:, 0].max() + margen)
    ax2.set_ylim(cli[:, 1].min() - margen, cli[:, 1].max() + margen)
    for i in range(1, len(coords)):
        ax2.annotate(str(i), coords[i], fontsize=8, xytext=(3, 3), textcoords="offset points")
    ax1.set_title("Vista general (depósito y zona)")
    ax2.set_title("Acercamiento a la zona de clientes")
    ax2.legend(fontsize=7)
    fig.suptitle(titulo)
    fig.tight_layout()
    fig.savefig(os.path.join(carpeta_resultados, archivo), dpi=150)

print("Guardado en", carpeta_resultados + ":",
      "compromiso_omega.png, rutas_nominal.png, rutas_robusto.png")
plt.show()
