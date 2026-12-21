"""Obtención y limpieza de los datos de generación eléctrica.

La información se consulta con el método GET en la API REST pública de
datos.gob.cl. El conjunto de datos es "Generación Bruta" y lo publica la
Comisión Nacional de Energía.
"""

import json

import pandas as pd
import requests

URL_API = "https://datos.gob.cl/api/3/action/datastore_search"
ID_RECURSO = "389a1943-9c3d-4957-982a-58e3fb0c1bdb"
CAMPOS = "anio,mes,tecnologia,clasificacion,codigo_central,generacion_mwh"
REGISTROS_POR_PAGINA = 32000
ESPERA_MAXIMA = 60

# Las 13 tecnologías originales se reúnen en 7 grupos para facilitar la lectura.
GRUPOS = {
    "Hidráulica de Embalse": "Hidráulica",
    "Hidráulica de Pasada": "Hidráulica",
    "Mini Hidráulica de Pasada": "Hidráulica",
    "Gas Natural": "Gas natural",
    "Eólica": "Eólica",
    "Solar Fotovoltaica": "Solar",
    "Concentración Solar de Potencia": "Solar",
    "Petróleo Diesel": "Diésel",
    "Carbón": "Carbón",
}
GRUPO_RESTANTE = "Biomasa y otras"


class ErrorAPI(Exception):
    """Indica que la API no respondió o entregó una respuesta no válida."""


def consultar_pagina(inicio):
    """Solicita una página de registros a la API y devuelve su resultado."""
    parametros = {
        "resource_id": ID_RECURSO,
        "fields": CAMPOS,
        "sort": "_id",
        "limit": REGISTROS_POR_PAGINA,
        "offset": inicio,
    }
    try:
        respuesta = requests.get(URL_API, params=parametros, timeout=ESPERA_MAXIMA)
        respuesta.raise_for_status()
        contenido = json.loads(respuesta.text)
    except requests.RequestException as error:
        raise ErrorAPI("No fue posible conectar con datos.gob.cl.") from error
    except json.JSONDecodeError as error:
        raise ErrorAPI("La API entregó una respuesta que no es JSON.") from error

    if not contenido.get("success"):
        raise ErrorAPI("La API informó un error en la consulta.")
    return contenido["result"]


def descargar_registros():
    """Recorre todas las páginas de la API y reúne los registros."""
    registros = []
    while True:
        resultado = consultar_pagina(len(registros))
        registros.extend(resultado["records"])
        if not resultado["records"] or len(registros) >= resultado["total"]:
            break
    if not registros:
        raise ErrorAPI("La API no entregó registros.")
    return registros


def limpiar_datos(registros):
    """Convierte los registros en una tabla con tipos de datos correctos."""
    tabla = pd.DataFrame(registros).drop_duplicates()

    # La API entrega los números como texto y con coma decimal.
    texto = tabla["generacion_mwh"].astype(str).str.replace(",", ".", regex=False)
    tabla["generacion_mwh"] = pd.to_numeric(texto, errors="coerce")
    tabla["anio"] = pd.to_numeric(tabla["anio"], errors="coerce")
    tabla["mes"] = pd.to_numeric(tabla["mes"], errors="coerce")
    tabla = tabla.dropna(subset=["anio", "mes", "generacion_mwh"])
    tabla = tabla.astype({"anio": int, "mes": int})

    tabla["grupo"] = tabla["tecnologia"].map(GRUPOS).fillna(GRUPO_RESTANTE)
    tabla["generacion_gwh"] = tabla["generacion_mwh"] / 1000
    return tabla.reset_index(drop=True)


def cargar_datos():
    """Descarga y limpia el conjunto de datos completo."""
    return limpiar_datos(descargar_registros())
