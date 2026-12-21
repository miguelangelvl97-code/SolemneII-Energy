"""Gráficos de la aplicación, construidos con matplotlib."""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from analisis import MESES

# Cada grupo conserva siempre el mismo color, aunque cambien los filtros.
COLORES = {
    "Hidráulica": "#257de0",
    "Gas natural": "#f47230",
    "Eólica": "#00b894",
    "Solar": "#f2a600",
    "Diésel": "#ee7fac",
    "Biomasa y otras": "#008a17",
    "Carbón": "#6a4ce2",
}
TINTA = "#1f2933"
GRIS = "#6b7785"
AZUL = "#257de0"

plt.rcParams["font.family"] = ["Arial", "Liberation Sans", "DejaVu Sans"]


def formato_numero(valor, decimales=0):
    """Escribe un número con punto de miles y coma decimal."""
    texto = f"{valor:,.{decimales}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def crear_figura(ancho=9.5, alto=4.6):
    """Prepara una figura con un estilo común y sobrio."""
    figura = Figure(figsize=(ancho, alto), dpi=150, layout="constrained")
    eje = figura.subplots()
    for borde in ("top", "right", "left"):
        eje.spines[borde].set_visible(False)
    eje.spines["bottom"].set_color("#c5ccd3")
    eje.tick_params(colors=GRIS, length=0)
    eje.set_axisbelow(True)
    return figura, eje


def eje_con_miles(eje_numerico):
    """Aplica el formato chileno a las marcas de un eje."""
    eje_numerico.set_major_formatter(FuncFormatter(lambda valor, _: formato_numero(valor)))


def barras_apiladas(tabla, unidad):
    """Muestra la composición de la matriz en cada año."""
    figura, eje = crear_figura()
    base = [0] * len(tabla)
    etiquetas = tabla.index.astype(str)
    for grupo in [nombre for nombre in COLORES if nombre in tabla.columns]:
        eje.bar(etiquetas, tabla[grupo], bottom=base, width=0.72, label=grupo,
                color=COLORES[grupo], edgecolor="white", linewidth=1)
        base = base + tabla[grupo].to_numpy()
    eje.set_ylabel(unidad, color=GRIS)
    eje.grid(axis="y", color="#e6eaee")
    eje_con_miles(eje.yaxis)
    figura.legend(loc="outside upper center", ncols=4, frameon=False, labelcolor=TINTA)
    return figura


def lineas_por_grupo(tabla, unidad):
    """Muestra la trayectoria de cada grupo de tecnología."""
    figura, eje = crear_figura()
    for grupo in [nombre for nombre in COLORES if nombre in tabla.columns]:
        eje.plot(tabla.index, tabla[grupo], color=COLORES[grupo], linewidth=2,
                 marker="o", markersize=5, label=grupo)
    eje.set_xticks(tabla.index)
    eje.set_ylim(bottom=0)
    eje.set_ylabel(unidad, color=GRIS)
    eje.grid(axis="y", color="#e6eaee")
    eje_con_miles(eje.yaxis)
    figura.legend(loc="outside upper center", ncols=4, frameon=False, labelcolor=TINTA)
    return figura


def linea_simple(serie, unidad):
    """Muestra una sola serie anual y rotula su inicio y su final."""
    figura, eje = crear_figura(ancho=5.6, alto=3.4)
    eje.plot(serie.index, serie, color=AZUL, linewidth=2, marker="o", markersize=5)
    for anio in {serie.index[0], serie.index[-1]}:
        eje.annotate(formato_numero(serie[anio], 1), (anio, serie[anio]),
                     xytext=(0, 9), textcoords="offset points",
                     ha="center", color=TINTA, fontweight="bold")
    eje.set_xticks(serie.index[::2] if len(serie) > 7 else serie.index)
    eje.set_ylim(0, serie.max() * 1.18)
    eje.set_ylabel(unidad, color=GRIS)
    eje.grid(axis="y", color="#e6eaee")
    eje_con_miles(eje.yaxis)
    return figura


def mapa_mensual(perfil):
    """Muestra la generación de cada mes y año con intensidad de color."""
    figura, eje = crear_figura(alto=5)
    imagen = eje.imshow(perfil, aspect="auto", cmap="Blues")
    eje.set_xticks(range(len(perfil.columns)), perfil.columns)
    eje.set_yticks(range(12), MESES)
    eje.spines["bottom"].set_visible(False)
    barra = figura.colorbar(imagen, ax=eje, pad=0.02)
    barra.set_label("GWh", color=GRIS)
    barra.outline.set_visible(False)
    barra.ax.tick_params(colors=GRIS, length=0)
    eje_con_miles(barra.ax.yaxis)
    return figura


def barras_ranking(ranking):
    """Muestra las centrales con mayor generación, de mayor a menor."""
    figura, eje = crear_figura(alto=1.2 + 0.36 * len(ranking))
    posiciones = range(len(ranking))
    for grupo in [nombre for nombre in COLORES if nombre in set(ranking["grupo"])]:
        filas = ranking[ranking["grupo"] == grupo]
        eje.barh(filas.index, filas["generacion_gwh"], height=0.66,
                 color=COLORES[grupo], label=grupo)
    for posicion, valor in zip(posiciones, ranking["generacion_gwh"]):
        eje.annotate(formato_numero(valor), (valor, posicion), xytext=(5, 0),
                     textcoords="offset points", va="center", color=TINTA)
    eje.set_yticks(posiciones, ranking["codigo_central"], color=TINTA)
    eje.invert_yaxis()
    eje.margins(x=0.1)
    eje.set_xlabel("GWh acumulados", color=GRIS)
    eje.grid(axis="x", color="#e6eaee")
    eje_con_miles(eje.xaxis)
    figura.legend(loc="outside upper center", ncols=4, frameon=False, labelcolor=TINTA)
    return figura
