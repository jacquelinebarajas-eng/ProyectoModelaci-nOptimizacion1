# Planeación robusta de rutas con demanda estocástica

Proyecto final de la materia **Modelación y Optimización 1** (Maestría en Modelación y Optimización de Procesos, CIMAT).

Se aplica el enfoque de planeación robusta de Bernardo y Pannek (2018) al **problema de enrutamiento de vehículos con capacidad y demanda estocástica**, en una zona de 20 puntos de la instancia de reparto de Loggi en Belém, Brasil (`Loggi-n401-k23`). La demanda de cada punto se modela con una distribución Poisson, se calcula una demanda robusta controlada por un parámetro de protección ω, se resuelve un CVRP con CPLEX para cada ω y los planes se evalúan con simulación Monte Carlo.

**Autora.** Jacqueline Barajas Gamas

## Estructura del repositorio

```
ProyectoModelaci-nOptimizacion1/
├── code/        Códigos del proyecto
├── data/        Instancia de Loggi y datos de la zona de estudio
├── result/      Resultados (archivos .npz, .json, .csv) y gráficas
└── reference/   Artículos y libros consultados
```

## Requisitos

- Python 3.10 o superior
- `numpy`
- `matplotlib`
- `docplex` y `cplex`

```bash
pip install numpy matplotlib docplex cplex
```

La versión de CPLEX que se instala con `pip` es la edición Community, que admite modelos de hasta 1000 variables y 1000 restricciones. El modelo de la zona de 20 puntos tiene 440 variables y 612 restricciones, por lo que se puede resolver con esta versión.

## Antes de ejecutar

Los códigos usan rutas absolutas a las carpetas `data` y `result`. Si el repositorio está en otra ubicación, hay que cambiar estas líneas al inicio de cada código.

```python
carpeta_datos = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\data"
carpeta_resultados = r"C:\Users\LENOVO\ProyectoModelaci-nOptimizacion1\result"
```

El archivo `data/Loggi-n401-k23.vrp` es la instancia de Loggi en formato CVRPLIB, tomada de LoggiBUD (https://github.com/loggi/loggibud) y del reto DIMACS 2021.

## Orden de ejecución

Los códigos siguen los pasos de la metodología y deben ejecutarse en este orden, ya que cada uno usa los archivos que genera el anterior.

| Paso | Código | Qué hace | Lee | Genera |
| --- | --- | --- | --- | --- |
| 1 | `lecture_data.py` | Lee la instancia y selecciona la zona de estudio de 20 puntos alejada del depósito, con capacidad Q = 25 | `data/Loggi-n401-k23.vrp` | `data/datos.npz` |
| 2 | `scenarios.py` | Genera el historial de 100 días, estima la demanda promedio (Poisson), genera S = 10 escenarios y calcula la demanda robusta para cada ω | `data/datos.npz` | `result/escenarios.npz` |
| 3 | `model.py` | Resuelve el CVRP con CPLEX para cada valor de ω usando la demanda robusta (límite de 120 s por modelo) | `datos.npz`, `escenarios.npz` | `result/rutas.json` |
| 4 | `evaluation.py` | Evalúa cada plan con simulación Monte Carlo de M = 1000 días y calcula las métricas | `datos.npz`, `escenarios.npz`, `rutas.json` | `result/resultados.csv` |
| 5 | `plots.py` | Gráfica de compromiso costo–confiabilidad y mapas de rutas | `datos.npz`, `rutas.json`, `resultados.csv` | `compromiso_omega.png`, `rutas_nominal.png`, `rutas_robusto.png` |

### Códigos complementarios

| Código | Qué hace | Genera |
| --- | --- | --- |
| `model_determinist.py` | Resuelve el CVRP determinista de la zona con la demanda de la instancia, sin demanda robusta, para compararlo con los planes robustos | `result/cvrp_determinista.json` |
| `zone_plot.py` | Mapa de la zona de estudio dentro de la instancia completa | `result/mapa_zona.png` |
| `heatmap_plot.py` | Mapa de calor de los escenarios de demanda | `result/mapa_calor_escenarios.png` |
| `band_plot.py` | Diferencia entre la demanda estimada y la verdadera con su banda de ±2 errores estándar | `result/banda_estimacion.png` |
| `example.py` | Ejemplo ilustrativo del CVRP en un barrio con 7 clientes, usado en el marco teórico | — |
| `lecture_data_400.py` | Lee la instancia completa de 400 puntos. El modelo con 400 puntos tiene más de 160,000 variables y no se puede resolver con CPLEX Community | `data/datos_400.npz` |

## Parámetros principales

| Parámetro | Valor | Dónde se define |
| --- | --- | --- |
| Número de puntos de la zona (n) | 20 | `lecture_data.py` |
| Capacidad del vehículo (Q) | 25 | `lecture_data.py` |
| Días de historial | 100 | `scenarios.py` |
| Número de escenarios (S) | 10 | `scenarios.py` |
| Valores de ω | 0, 0.25, 0.5, 0.75, 1, 1.5, 2 | `scenarios.py` |
| Límite de tiempo de CPLEX | 120 s por modelo | `model.py`, `model_determinist.py` |
| Días simulados (M) | 1000 | `evaluation.py` |
| Semillas | 2018 (historial y escenarios), 2019 (evaluación) | `scenarios.py`, `evaluation.py` |

## Resultados

En la carpeta `result` se encuentran los archivos generados.

- `escenarios.npz` contiene la demanda promedio estimada (`lam`), los escenarios (`esc`), los valores de ω (`omegas`) y la demanda robusta (`d_rob`).
- `rutas.json` contiene las rutas, la distancia planeada, la brecha y el tiempo de CPLEX de cada plan.
- `resultados.csv` contiene, para cada ω, el número de rutas, la probabilidad de falla del plan y por ruta, la distancia planeada, el costo extra, el costo real esperado, el costo de recurso esperado (`DeltaD`) y el índice de incremento `I`.

## Referencia principal

M. Bernardo y J. Pannek, "Robust solution approach for the dynamic and stochastic vehicle routing problem," *Journal of Advanced Transportation*, vol. 2018, art. 9848104, 2018. doi: 10.1155/2018/9848104.
