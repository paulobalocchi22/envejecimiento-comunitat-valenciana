"""Envejecer en la Comunitat Valenciana: aplicación Streamlit (punto de entrada).

Ejecutar desde la carpeta del proyecto:  streamlit run app.py
"""
import streamlit as st

from utils import estilo

st.set_page_config(
    page_title="Envejecer en la Comunitat Valenciana",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="collapsed",
)
estilo()

paginas = [
    st.Page("paginas/datos_metodologia.py", title="Datos y metodología", default=True),
    st.Page("paginas/resultados.py", title="Resultados"),
]
st.navigation(paginas, position="top").run()
