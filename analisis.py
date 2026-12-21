"""Cálculos sobre la tabla de generación eléctrica."""

import pandas as pd

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def filtrar(tabla, desde, hasta, grupos):
    """Conserva los años y los grupos de tecnología elegidos."""
    condicion = tabla["anio"].between(desde, hasta) & tabla["grupo"].isin(grupos)
    return tabla[condicion]


def anios_completos(tabla):
    """Entrega los años que tienen datos en sus 12 meses."""
    meses = tabla.groupby("anio")["mes"].nunique()
    return meses[meses == 12].index.tolist()


def generacion_anual(tabla):
    """Suma la generación en GWh por año y grupo de tecnología."""
    return tabla.pivot_table(index="anio", columns="grupo",
                             values="generacion_gwh", aggfunc="sum", fill_value=0)


def participacion(anual):
    """Expresa cada grupo como porcentaje del total de su año."""
    return anual.div(anual.sum(axis=1), axis=0) * 100


def porcentaje_ernc(tabla):
    """Calcula el porcentaje anual de energía renovable no convencional."""
    total = tabla.groupby("anio")["generacion_gwh"].sum()
    ernc = tabla[tabla["clasificacion"] == "ERNC"].groupby("anio")["generacion_gwh"].sum()
    return (ernc.reindex(total.index, fill_value=0) / total * 100).rename("ERNC")


def indice_concentracion(anual):
    """Calcula el índice HHI: suma de los cuadrados de las participaciones.

    Un valor más bajo indica una matriz más diversificada.
    """
    return (participacion(anual) ** 2).sum(axis=1).rename("HHI")


def perfil_mensual(tabla):
    """Suma la generación en GWh por mes (filas) y año (columnas)."""
    perfil = tabla.pivot_table(index="mes", columns="anio",
                               values="generacion_gwh", aggfunc="sum")
    return perfil.reindex(range(1, 13))


def ranking_centrales(tabla, cantidad):
    """Ordena las centrales según su generación acumulada."""
    ranking = tabla.groupby(["codigo_central", "grupo"], as_index=False)["generacion_gwh"].sum()
    return ranking.nlargest(cantidad, "generacion_gwh").reset_index(drop=True)


def comparar_anios(anual, inicial, final):
    """Compara la generación y la participación de dos años."""
    partes = participacion(anual)
    comparacion = pd.DataFrame({
        f"GWh {inicial}": anual.loc[inicial],
        f"GWh {final}": anual.loc[final],
        "Diferencia GWh": anual.loc[final] - anual.loc[inicial],
        f"% {inicial}": partes.loc[inicial],
        f"% {final}": partes.loc[final],
    })
    comparacion.index.name = "Tecnología"
    return comparacion.sort_values("Diferencia GWh", ascending=False)
