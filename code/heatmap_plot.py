# ------------------------------
# Mapa de calor de los escenarios de demanda.
# Cada fila es un escenario (s = 0 es el promedio, s = 1,...,9 son días
# simulados) y cada columna es un punto de entrega. El color indica el
# número de paquetes.
# ------------------------------

import os                          # rutas de archivos (os.path.join)
import numpy as np                 # cargar los escenarios guardados en .npz
import matplotlib.pyplot as plt    # gráficas

carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"

esc = np.load(os.path.join(carpeta_resultados, "escenarios.npz"))
escenarios = esc["esc"]               # S x n  (filas: escenarios, columnas: puntos)
S, n = escenarios.shape
puntos = np.arange(1, n+1)

plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc",
                     "xtick.color": "#666666", "ytick.color": "#666666"})

fig, ax = plt.subplots(figsize=(9, 3.8))
im = ax.imshow(escenarios, cmap="Blues", aspect="auto")

# Valor de cada celda (con un decimal en el escenario promedio)
for s in range(S):
    for i in range(n):
        valor = escenarios[s, i]
        if s == 0:
            etiqueta = "%.1f" % valor
        else:
            etiqueta = "%d" % valor
        if valor > 12:
            color = "white"           # texto blanco en celdas oscuras
        else:
            color = "#191919"
        ax.text(i, s, etiqueta, ha="center", va="center", fontsize=7, color=color)

# Ejes
ax.set_xticks(range(n))
ax.set_xticklabels(puntos)
ax.set_yticks(range(S))
ax.set_yticklabels(["0 (promedio)"] + [str(s) for s in range(1, S)])
ax.set_xlabel("Punto de entrega")
ax.set_ylabel("Escenario $s$")

# Línea que separa el escenario promedio de los simulados
ax.axhline(0.5, color="white", linewidth=3)

# Barra de color
barra = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
barra.set_label("Paquetes")

fig.tight_layout()
fig.savefig(os.path.join(carpeta_resultados, "mapa_calor_escenarios.png"), dpi=200)
print("Guardado: result/mapa_calor_escenarios.png")