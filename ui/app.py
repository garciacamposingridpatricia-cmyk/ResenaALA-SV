import streamlit as st

st.set_page_config(
    page_title="RESEÑAIA 2.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

with st.sidebar:
    st.title("RESEÑAIA")
    st.caption("Sistema inteligente de análisis")
    
    st.divider()

    st.subheader("Navegación")
    
    st.divider()
    st.caption("RESEÑAIA 2.0 | 2026")

st.title("Panel de control")
st.write(
    "Bienvenido a RESEÑAIA. "
    "Analiza opiniones y comprende la percepción "
    "de tus clientes."
)

st.divider()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Reseñas analizadas", "0")

with col2:
    st.metric("Opiniones positivas", "0")

with col3:
    st.metric("Opiniones negativas", "0")

with col4:
    st.metric("Opiniones neutras", "0")

st.divider()

st.subheader("Análisis de reseñas")

comentario = st.text_area(
    "Escribe una reseña para analizar:",
    placeholder="Ejemplo: La atención fue excelente, pero los precios son elevados..."
)

if st.button("Analizar reseña", type="primary"):
    if comentario.strip():
        st.info(
            "La interfaz está funcionando. "
            "El motor de análisis se integrará en una siguiente fase."
        )
    else:
        st.warning("Primero debes escribir una reseña.")
