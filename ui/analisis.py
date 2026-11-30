import streamlit as st
import pandas as pd


st.set_page_config(
    page_title="Análisis de opiniones | RESEÑAIA 2.0",
    page_icon="📊",
    layout="wide"
)


st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .titulo {
        font-size: 30px;
        font-weight: 700;
        color: #172554;
    }

    .subtitulo {
        color: #64748b;
        font-size: 15px;
    }

    .tarjeta {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    .resultado {
        background-color: #ecfdf5;
        padding: 18px;
        border-radius: 12px;
        border-left: 5px solid #10b981;
    }

    .resultado-negativo {
        background-color: #fef2f2;
        padding: 18px;
        border-radius: 12px;
        border-left: 5px solid #ef4444;
    }

    .resultado-mixto {
        background-color: #fffbeb;
        padding: 18px;
        border-radius: 12px;
        border-left: 5px solid #f59e0b;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)



st.markdown(
    '<div class="titulo">Análisis de opiniones</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitulo">Analiza las opiniones de tus clientes y descubre qué aspectos de tu negocio necesitan atención.</div>',
    unsafe_allow_html=True
)

st.write("")

st.info("Modo demostración: los resultados de esta pantalla son simulados y no representan un análisis real del modelo.")



st.markdown("### Nueva opinión")

col1, col2 = st.columns(2)

with col1:
    negocio = st.selectbox(
        "Seleccionar negocio",
        [
            "Restaurante El Buen Sabor",
            "Hotel Las Palmeras",
            "Comercial San Miguel",
            "Inmobiliaria Moderna",
            "Servicios Profesionales"
        ]
    )

with col2:
    sector = st.selectbox(
        "Sector del negocio",
        [
            "Restaurante",
            "Hotel",
            "Comercio",
            "Inmobiliaria",
            "Servicios"
        ]
    )

comentario = st.text_area(
    "Escribe la opinión del cliente",
    placeholder="Ejemplo: La comida estuvo deliciosa, pero el servicio fue lento y la atención poco amable...",
    height=140
)

col_boton, col_espacio = st.columns([1, 4])

with col_boton:
    analizar = st.button(
        "Analizar opinión",
        type="primary",
        use_container_width=True
    )


def analizar_demo(texto):

    texto = texto.lower()

    if any(p in texto for p in ["deliciosa", "excelente", "excelente", "buena", "amable"]):
        sentimiento = "Positivo"
        puntuacion = 85
        clase = "resultado"

    elif any(p in texto for p in ["horrible", "malo", "mala", "lento", "caro", "sucio"]):
        sentimiento = "Negativo"
        puntuacion = 25
        clase = "resultado-negativo"

    else:
        sentimiento = "Mixto"
        puntuacion = 58
        clase = "resultado-mixto"

    aspectos = []

    palabras = {
        "Comida": ["comida", "alimento", "sabor"],
        "Atención": ["atención", "personal", "empleados"],
        "Servicio": ["servicio", "entrega", "rapidez"],
        "Precio": ["precio", "costo", "caro"],
        "Limpieza": ["limpieza", "higiene"],
        "Calidad": ["calidad", "producto"],
        "Habitación": ["habitación", "cuarto", "cama"],
        "Construcción": ["construcción", "acabados", "obra"]
    }

    positivos = [
        "deliciosa", "excelente", "buena", "bueno",
        "amable", "bonita", "limpia", "profesional"
    ]

    negativos = [
        "horrible", "malo", "mala", "lento",
        "lenta", "caro", "sucio", "incomoda",
        "incómoda", "deficiente", "poco amable"
    ]

    for aspecto, terminos in palabras.items():

        if any(t in texto for t in terminos):

            if any(p in texto for p in negativos):
                estado = "Negativo"
            elif any(p in texto for p in positivos):
                estado = "Positivo"
            else:
                estado = "Neutro"

            aspectos.append({
                "Aspecto": aspecto,
                "Sentimiento": estado
            })

    if not aspectos:
        aspectos.append({
            "Aspecto": "General",
            "Sentimiento": sentimiento
        })

    return sentimiento, puntuacion, aspectos, clase


if analizar:

    if not comentario.strip():

        st.warning("Por favor, escribe una opinión antes de analizarla.")

    else:

        sentimiento, puntuacion, aspectos, clase = analizar_demo(comentario)

        st.session_state["resultado_demo"] = {
            "negocio": negocio,
            "sector": sector,
            "comentario": comentario,
            "sentimiento": sentimiento,
            "puntuacion": puntuacion,
            "aspectos": aspectos,
            "clase": clase
        }


if "resultado_demo" in st.session_state:

    resultado = st.session_state["resultado_demo"]

    st.divider()

    st.markdown("## Resultado del análisis")

    st.caption(
        f"Negocio: {resultado['negocio']} · Sector: {resultado['sector']}"
    )

    clase = resultado["clase"]

    if clase == "resultado":
        st.success(
            f"Sentimiento general: {resultado['sentimiento']}"
        )

    elif clase == "resultado-negativo":
        st.error(
            f"Sentimiento general: {resultado['sentimiento']}"
        )

    else:
        st.warning(
            f"Sentimiento general: {resultado['sentimiento']}"
        )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Sentimiento",
            resultado["sentimiento"]
        )

    with col2:
        st.metric(
            "Puntuación de demostración",
            f"{resultado['puntuacion']}/100"
        )

    with col3:
        st.metric(
            "Aspectos identificados",
            len(resultado["aspectos"])
        )

    st.markdown("### Opinión analizada")

    st.markdown(
        f"""
        <div class="tarjeta">
            {resultado['comentario']}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown("### Análisis por aspectos")

    df_aspectos = pd.DataFrame(resultado["aspectos"])

    st.dataframe(
        df_aspectos,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Distribución del análisis")

    conteo = df_aspectos["Sentimiento"].value_counts()

    st.bar_chart(conteo)

    st.caption(
        "Los valores y clasificaciones mostrados corresponden al motor de demostración."
    )


st.divider()

st.caption(
    "RESEÑAIA 2.0 | Sistema de análisis de opiniones de clientes"
)
