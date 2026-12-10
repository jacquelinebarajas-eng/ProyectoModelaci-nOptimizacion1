# ------------------------------
# Diferencia entre la demanda estimada y la verdadera, con la banda de
# dos errores estándar de cada punto.
# Si un punto queda dentro de su banda, su diferencia es la esperada por
# haber estimado el promedio con 100 días de historial.
# ------------------------------

import os                          # rutas de archivos (os.path.join)
import numpy as np                 # cargar los datos .npz y calcular el error estándar
import matplotlib.pyplot as plt    # gráficas

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"
dias = 100 # días de historial 

datos = np.load(os.path.join(carpeta_datos, "datos.npz"))
esc = np.load(os.path.join(carpeta_resultados, "escenarios.npz"))
mu = datos["dem"][1:]                 # media verdadera (sin el depósito)
lam = esc["lam"]                      # media estimada
n = len(mu)
puntos = np.arange(1, n+1)

diferencia = lam - mu
ee = np.sqrt(mu / dias)               # error estándar de cada punto
dentro = np.abs(diferencia) <= 2*ee

azul = "#257de0"
naranja = "#f47230"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc",
                     "xtick.color": "#666666", "ytick.color": "#666666"})

fig, ax = plt.subplots(figsize=(9, 4))
ax.axhline(0, color="#999999", linewidth=1)

# Banda de +-2 errores estándar de cada punto
ax.bar(puntos, 4*ee, bottom=-2*ee, width=0.6, color="#e3eefb",
       label="Banda $\\pm 2\\,$EE")

# Diferencias: azul si cae dentro de la banda, naranja si cae fuera
ax.scatter(puntos[dentro], diferencia[dentro], s=45, color=azul,
           edgecolors="white", linewidths=1, zorder=3,
           label="$\\hat{\\lambda}_i - \\mu_i$ dentro de la banda")
ax.scatter(puntos[~dentro], diferencia[~dentro], s=55, color=naranja,
           edgecolors="white", linewidths=1, zorder=3,
           label="$\\hat{\\lambda}_i - \\mu_i$ fuera de la banda")

lim = 1.1*max(2*ee.max(), np.abs(diferencia).max())
ax.set_ylim(-lim, lim)
ax.set_xticks(puntos)
ax.set_xlabel("Punto de entrega")
ax.set_ylabel("$\\hat{\\lambda}_i - \\mu_i$ (paquetes)")
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3,
          frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(carpeta_resultados, "banda_estimacion.png"), dpi=200)

print("Puntos dentro de la banda:", dentro.sum(), "de", n)
print("Puntos fuera de la banda:", list(puntos[~dentro]))
print("Guardado: result/banda_estimacion.png")