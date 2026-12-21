"""Pruebas automáticas. Para ejecutarlas: python -m unittest pruebas.py"""

import unittest
from unittest.mock import patch

import requests
from streamlit.testing.v1 import AppTest

import analisis
import datos


def registro(anio, mes, tecnologia, clasificacion, central, generacion):
    """Crea un registro con la misma forma que entrega la API."""
    return {"anio": anio, "mes": mes, "tecnologia": tecnologia,
            "clasificacion": clasificacion, "codigo_central": central,
            "generacion_mwh": generacion}


REGISTROS = [
    registro("2024", "1", "Carbón", "Convencional", "A", "3000,5"),
    registro("2024", "1", "Solar Fotovoltaica", "ERNC", "B", "1000,5"),
    registro("2024", "1", "Solar Fotovoltaica", "ERNC", "B", "1000,5"),
    registro("2024", "2", "Cogeneración", "Convencional", "C", "sin dato"),
]


class PruebasDatos(unittest.TestCase):
    def test_limpieza(self):
        tabla = datos.limpiar_datos(REGISTROS)
        self.assertEqual(len(tabla), 2)
        self.assertEqual(tabla["generacion_mwh"].tolist(), [3000.5, 1000.5])
        self.assertEqual(tabla["grupo"].tolist(), ["Carbón", "Solar"])

    def test_error_de_conexion(self):
        with patch("datos.requests.get", side_effect=requests.ConnectionError):
            with self.assertRaises(datos.ErrorAPI):
                datos.descargar_registros()


class PruebasAnalisis(unittest.TestCase):
    def test_participacion_y_ernc(self):
        tabla = datos.limpiar_datos(REGISTROS)
        partes = analisis.participacion(analisis.generacion_anual(tabla))
        self.assertAlmostEqual(partes.loc[2024].sum(), 100)
        self.assertAlmostEqual(analisis.porcentaje_ernc(tabla)[2024], 1000.5 / 4001 * 100)

    def test_anio_incompleto(self):
        self.assertEqual(analisis.anios_completos(datos.limpiar_datos(REGISTROS)), [])


class PruebasAplicacion(unittest.TestCase):
    """Usa la API real, por lo que requiere conexión a internet."""

    @classmethod
    def setUpClass(cls):
        cls.app = AppTest.from_file("app.py", default_timeout=120).run()

    def test_carga_y_filtros(self):
        self.assertFalse(self.app.exception)
        self.app.button_group[0].set_value(["Solar"]).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.metric[2].value, "Solar")
        self.app.slider[0].set_value((2020, 2020)).run()
        self.assertFalse(self.app.exception)
        self.app.button_group[0].set_value([]).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(len(self.app.warning), 1)


if __name__ == "__main__":
    unittest.main()
