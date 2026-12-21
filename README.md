# Generación eléctrica en Chile

Aplicación web de la Solemne II de Taller de Programación II. Consulta la API
REST pública de datos.gob.cl y permite explorar la generación bruta mensual del
Sistema Eléctrico Nacional. 

## Cómo ejecutarla

Se necesita Python 3.10 o superior y conexión a internet.

1. Abrir una terminal en esta carpeta.
2. Instalar las librerías: `python -m pip install -r requirements.txt`
3. Iniciar la aplicación: `python -m streamlit run app.py`
4. Abrir http://localhost:8501 si el navegador no se abre solo.

Para cerrarla, presionar Ctrl + C en la terminal.

## Archivos

- `app.py`: interfaz de usuario y vistas.
- `datos.py`: consulta GET a la API y limpieza de datos.
- `analisis.py`: cálculos e indicadores.
- `graficos.py`: gráficos con matplotlib.
- `pruebas.py`: pruebas automáticas. Se ejecutan con `python -m unittest pruebas.py`
- `requirements.txt`: librerías necesarias.
