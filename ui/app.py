import sys
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

st.set_page_config(
    page_title="RESEÑAIA 2.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

from ui.componentes import cargar_estilos
from ui.dashboard import mostrar_dashboard
from ui.analisis import mostrar_analisis
from ui.negocios import mostrar_negocios
from ui.historial import mostrar_historial
from ui.reportes import mostrar_reportes

cargar_estilos()

pantallas = {
    "Dashboard": mostrar_dashboard,
    "Analizar reseñas": mostrar_analisis,
    "Negocios": mostrar_negocios,
    "Historial": mostrar_historial,
    "Reportes": mostrar_reportes
}

with st.sidebar:
    st.title("RESEÑAIA")
    st.caption("Sistema inteligente de análisis")
    st.divider()
    st.subheader("Navegación")
    pagina = st.radio(
        "Selecciona una sección:",
        list(pantallas),
        key="pagina"
    )
    st.divider()
    st.caption("RESEÑAIA 2.0 | 2026")

pantallas[pagina]()
