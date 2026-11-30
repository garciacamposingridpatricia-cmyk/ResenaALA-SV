
import streamlit as st

from ui.dashboard import mostrar_dashboard


# ==========================================
# CONFIGURACIÓN GENERAL
# ==========================================

st.set_page_config(
    page_title="RESEÑAIA 2.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# ESTILOS
# ==========================================

from ui.componentes import (
    cargar_estilos,
    mostrar_pie_pagina
)

cargar_estilos()


# ==========================================
# NAVEGACIÓN
# ==========================================

if "pagina" not in st.session_state:
    st.session_state.pagina = "Dashboard"


with st.sidebar:

    st.title("RESEÑAIA")

    st.caption(
        "Sistema inteligente de análisis"
    )

    st.divider()

    st.subheader("Navegación")

    pagina = st.radio(
        "Selecciona una sección:",
        [
            "Dashboard",
            "Analizar reseñas",
            "Negocios",
            "Historial",
            "Reportes"
        ],
        key="pagina"
    )

    st.divider()

    st.caption("RESEÑAIA 2.0 | 2026")


# ==========================================
# CARGAR PANTALLAS
# ==========================================

if pagina == "Dashboard":

    mostrar_dashboard()


elif pagina == "Analizar reseñas":

    st.title("Analizar reseñas")

    st.write(
        "Analiza comentarios de tus clientes "
        "mediante el motor de inteligencia artificial."
    )

    st.info(
        "Esta sección se conectará con el clasificador híbrido."
    )


elif pagina == "Negocios":

    st.title("Gestión de negocios")

    st.write(
        "Administra los negocios registrados en RESEÑAIA."
    )

    st.info(
        "Esta sección se conectará con la gestión de negocios."
    )


elif pagina == "Historial":

    st.title("Historial de reseñas")

    st.write(
        "Consulta las reseñas analizadas anteriormente."
    )

    st.info(
        "Esta sección se conectará con el historial de SQLite."
    )


elif pagina == "Reportes":

    st.title("Reportes")

    st.write(
        "Consulta y genera reportes de los resultados obtenidos."
    )

    st.info(
        "Esta sección se conectará con el módulo de reportes."
    )


# ==========================================
# PIE DE PÁGINA
# ==========================================

if pagina != "Dashboard":
    mostrar_pie_pagina()
