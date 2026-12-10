# ------------------------------
# Mapa de la zona de estudio dentro de la instancia completa.
# Se dibujan los 400 puntos de la instancia en gris, el depósito y los 20
# puntos de la zona seleccionada.
# Las coordenadas solo se usan para dibujar: las distancias del modelo son
# por calles (matriz de la instancia).
# ------------------------------

import os                          # rutas de archivos y carpetas (os.path.join, os.makedirs)
import numpy as np                 # coordenadas y datos guardados en .npz
import matplotlib.pyplot as plt    # gráficas

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"
os.makedirs(carpeta_resultados, exist_ok=True)

# Coordenadas de todos los nodos de la instancia
with open(os.path.join(carpeta_datos, "Loggi-n401-k23.vrp")) as f:
    lineas = [l.strip() for l in f]
for l in lineas:
    if l.startswith("DIMENSION"):
        dim = int(l.split(":")[1])
i_coord = lineas.index("NODE_COORD_SECTION")
coords_total = np.array([[float(v) for v in l.split()[1:3]]
                         for l in lineas[i_coord+1 : i_coord+1+dim]])

# Nodos de la zona (idx[0] es el depósito, idx[1:] son los 20 puntos)
datos = np.load(os.path.join(carpeta_datos, "datos.npz"))
idx = datos["idx"]
zona = idx[1:]

azul = "#257de0"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc",
                     "xtick.color": "#666666", "ytick.color": "#666666"})

fig, ax = plt.subplots(figsize=(6.5, 6))
ax.scatter(coords_total[1:, 0], coords_total[1:, 1], s=10, color="#c8c8c8",
           linewidths=0, label="Puntos de la instancia (400)")
ax.scatter(coords_total[zona, 0], coords_total[zona, 1], s=40, color=azul,
           edgecolors="white", linewidths=0.8, label="Zona de estudio (20)")
ax.scatter(coords_total[0, 0], coords_total[0, 1], s=150, marker="s",
           color="#191919", edgecolors="white", linewidths=1, label="Depósito")

ax.set_aspect("equal")
ax.set_xlabel("Coordenada $x$")
ax.set_ylabel("Coordenada $y$")
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.1), ncol=3,
          frameon=False, fontsize=9, handletextpad=0.3, columnspacing=1)
fig.tight_layout()
fig.savefig(os.path.join(carpeta_resultados, "mapa_zona.png"), dpi=200)
print("Guardado: result/mapa_zona.png")