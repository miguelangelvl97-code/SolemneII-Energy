"""Aplicación web: generación eléctrica en Chile.

Para ejecutarla: streamlit run app.py
"""

import streamlit as st

import analisis
import graficos
from datos import ErrorAPI, cargar_datos
from graficos import formato_numero

FUENTE = ("Fuente: Comisión Nacional de Energía, conjunto de datos Generación "
          "Bruta, consultado en la API de datos.gob.cl.")

st.set_page_config(page_title="Generación eléctrica en Chile", layout="wide")


@st.cache_data(ttl=86400, show_spinner="Consultando la API de datos.gob.cl...")
def obtener_datos():
    """Guarda los datos por un día para no repetir la consulta a la API."""
    return cargar_datos()


def mostrar_filtros(tabla):
    """Dibuja los filtros laterales y devuelve lo que eligió el usuario."""
    completos = analisis.anios_completos(tabla)
    with st.sidebar:
        st.header("Filtros")
        desde, hasta = st.slider("Período", min(completos), max(completos),
                                 (min(completos), max(completos)))
        grupos = st.pills("Tecnologías (presiona para activar o quitar)",
                          list(graficos.COLORES), selection_mode="multi",
                          default=list(graficos.COLORES))
        st.caption("Los filtros se aplican a todas las vistas. Solo se incluyen "
                   "los años con sus 12 meses de datos.")
        if st.button("Volver a consultar la API"):
            obtener_datos.clear()
            st.rerun()
    return desde, hasta, grupos


def vista_resumen(seleccion, anual, desde, hasta):
    """Presenta los indicadores principales y la composición anual."""
    total = anual.sum(axis=1)
    ernc = analisis.porcentaje_ernc(seleccion)
    partes = analisis.participacion(anual)
    lider = partes.loc[hasta].idxmax()

    columnas = st.columns(3)
    cambio_total = (total[hasta] / total[desde] - 1) * 100 if total[desde] else 0
    columnas[0].metric(f"Generación {hasta}", f"{formato_numero(total[hasta])} GWh",
                       f"{formato_numero(cambio_total, 1)} % desde {desde}")
    columnas[1].metric(f"Participación ERNC {hasta}", f"{formato_numero(ernc[hasta], 1)} %",
                       f"{formato_numero(ernc[hasta] - ernc[desde], 1)} puntos desde {desde}")
    columnas[2].metric(f"Principal tecnología {hasta}", lider,
                       f"{formato_numero(partes.loc[hasta, lider], 1)} % de lo seleccionado",
                       delta_color="off", delta_arrow="off")

    unidad = st.radio("Unidad", ["GWh", "Porcentaje"], horizontal=True)
    st.subheader("Generación anual por tecnología")
    datos_grafico = anual if unidad == "GWh" else partes
    st.pyplot(graficos.barras_apiladas(datos_grafico, unidad))


def vista_evolucion(seleccion, anual, desde, hasta):
    """Compara la trayectoria de las tecnologías y de la matriz."""
    st.subheader("Trayectoria de cada tecnología")
    st.pyplot(graficos.lineas_por_grupo(anual, "GWh"))

    izquierda, derecha = st.columns(2)
    with izquierda:
        st.subheader("Participación ERNC")
        st.pyplot(graficos.linea_simple(analisis.porcentaje_ernc(seleccion), "Porcentaje"))
    with derecha:
        st.subheader("Concentración de la matriz")
        st.pyplot(graficos.linea_simple(analisis.indice_concentracion(anual), "Índice HHI"))
        st.caption("Un índice HHI más bajo indica una matriz más diversificada.")

    st.subheader(f"Comparación entre {desde} y {hasta}")
    comparacion = analisis.comparar_anios(anual, desde, hasta)
    st.dataframe(comparacion.style.format(lambda valor: formato_numero(valor, 1)))


def vista_estacionalidad(seleccion):
    """Muestra en qué meses se genera más energía."""
    st.subheader("Generación por mes y año")
    presentes = [grupo for grupo in graficos.COLORES if grupo in set(seleccion["grupo"])]
    opcion = st.selectbox("Tecnología del mapa", ["Todas las seleccionadas"] + presentes)
    if opcion != "Todas las seleccionadas":
        seleccion = seleccion[seleccion["grupo"] == opcion]
    perfil = analisis.perfil_mensual(seleccion)
    st.pyplot(graficos.mapa_mensual(perfil))

    promedio = perfil.mean(axis=1)
    mayor, menor = promedio.idxmax(), promedio.idxmin()
    st.info(f"En promedio, el mes con más generación es {analisis.MESES[mayor - 1]} "
            f"({formato_numero(promedio[mayor])} GWh) y el mes con menos es "
            f"{analisis.MESES[menor - 1]} ({formato_numero(promedio[menor])} GWh).")


def vista_centrales(seleccion):
    """Muestra las centrales con mayor generación acumulada."""
    st.subheader("Centrales con mayor generación en el período")
    cantidad = st.slider("Cantidad de centrales", 5, 20, 10)
    st.pyplot(graficos.barras_ranking(analisis.ranking_centrales(seleccion, cantidad)))
    st.caption("Los nombres se muestran tal como los entrega la fuente. Algunas "
               "centrales aparecen con un código.")


def vista_datos(seleccion):
    """Permite buscar, revisar y descargar los registros filtrados."""
    st.subheader("Registros filtrados")
    buscado = st.text_input("Buscar una central", placeholder="Ejemplo: Ralco")
    if buscado:
        coincide = seleccion["codigo_central"].str.contains(buscado, case=False, regex=False)
        seleccion = seleccion[coincide]
    st.write(f"{formato_numero(len(seleccion))} registros")
    columnas = ["anio", "mes", "codigo_central", "tecnologia", "clasificacion", "generacion_mwh"]
    st.dataframe(seleccion[columnas], hide_index=True, column_config={
        "anio": st.column_config.NumberColumn("Año", format="%d"),
        "mes": "Mes",
        "codigo_central": "Central",
        "tecnologia": "Tecnología",
        "clasificacion": "Clasificación",
        "generacion_mwh": st.column_config.NumberColumn("Generación (MWh)", format="%.1f"),
    })
    st.download_button("Descargar en CSV",
                       seleccion[columnas].to_csv(index=False).encode("utf-8-sig"),
                       "generacion_filtrada.csv", "text/csv")


def main():
    """Organiza la página: título, filtros y vistas."""
    st.title("Generación eléctrica en Chile")
    st.write("Explora cómo ha cambiado la matriz del Sistema Eléctrico Nacional. "
             "Elige el período y las tecnologías en el panel de filtros.")
    try:
        tabla = obtener_datos()
    except ErrorAPI as error:
        st.error(f"{error} Revisa tu conexión a internet y recarga la página.")
        st.stop()

    desde, hasta, grupos = mostrar_filtros(tabla)
    if not grupos:
        st.warning("Elige al menos una tecnología en el panel de filtros.")
        st.stop()

    seleccion = analisis.filtrar(tabla, desde, hasta, grupos)
    anual = analisis.generacion_anual(seleccion)

    nombres = ["Resumen", "Evolución", "Estacionalidad", "Centrales", "Datos"]
    resumen, evolucion, estacionalidad, centrales, registros = st.tabs(nombres)
    with resumen:
        vista_resumen(seleccion, anual, desde, hasta)
    with evolucion:
        vista_evolucion(seleccion, anual, desde, hasta)
    with estacionalidad:
        vista_estacionalidad(seleccion)
    with centrales:
        vista_centrales(seleccion)
    with registros:
        vista_datos(seleccion)
    st.caption(FUENTE)


main()
