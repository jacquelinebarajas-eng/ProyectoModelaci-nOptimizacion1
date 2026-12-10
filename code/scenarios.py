# ------------------------------
# Se debe generar la incertidumbre de la demanda. 
# 1-. Simulamos los 100 días de demanda y la ajustamos a una Poisson para
#     cada cliente. 
# 2-. Se generan S escenarios demanda usando Monte Carlo. 
# 3-. Se calcula la demanda robusta
# ------------------------------

import os            # rutas de archivos y carpetas (os.path.join, os.makedirs)
import numpy as np   # simulación Poisson, promedios y guardado en .npz

carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"         
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"  

semilla = 2018
dias = 100                                  # días de historial
S = 10                                      # número de escenarios
omegas = [0, 0.25, 0.5, 0.75, 1, 1.5, 2]    # valores de omega a probar

rng = np.random.default_rng(semilla)

datos = np.load(os.path.join(carpeta_datos, "datos.npz"))            
dem = datos["dem"]
Q = float(datos["Q"])
n = len(dem) - 1

# PASO 1
# La demanda de la instancia se toma como la media verdadera (desconocida para el modelo).
media_real = np.maximum(dem[1:], 0.5)
historial = rng.poisson(media_real, size=(dias, n))  
lam = historial.mean(axis=0)                          # MLE de Poisson: lambda = media

print("Error absoluto medio entre lambda y media real:",
      round(np.mean(np.abs(lam - dem[1:])), 3))

# PASO 2
esc = np.zeros((S, n))
esc[0] = lam
esc[1:] = rng.poisson(lam, size=(S-1, n))

# PASO 3
desviacion = np.abs(esc[1:] - esc[0]).sum(axis=0) / (S - 1)
d_rob = np.zeros((len(omegas), n))
for w in range(len(omegas)):
    d_rob[w] = esc[0] + omegas[w]*desviacion
    if (d_rob[w] > Q).any():
        print("omega =", omegas[w], ": clientes con demanda robusta > Q, se acotan a Q")
        d_rob[w] = np.minimum(d_rob[w], Q)
    print("omega =", omegas[w], "| demanda robusta total =", round(d_rob[w].sum(), 1))

# Guardar escenarios                                            
ruta_salida = os.path.join(carpeta_resultados, "escenarios.npz")
np.savez(ruta_salida, lam=lam, esc=esc, omegas=omegas, d_rob=d_rob)
print("Guardado:", ruta_salida)