
import streamlit as st


def cargar_estilos():

    st.markdown("""
    <style>

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        .titulo {
            font-size: 30px;
            font-weight: 700;
            color: var(--text-color, inherit);
        }

        .subtitulo {
            font-size: 15px;
            color: var(--text-color, inherit);
            opacity: 0.8;
        }

        div[data-testid="stMetric"] {
            background-color: var(
                --secondary-background-color,
                transparent
            );
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #64748b;
            min-height: 110px;
        }

        div[data-testid="stMetricLabel"] p {
            color: var(--text-color, inherit) !important;
            font-size: 15px !important;
            font-weight: 500 !important;
            opacity: 0.9;
        }

        div[data-testid="stMetricValue"] {
            color: var(--text-color, inherit) !important;
            font-size: 36px !important;
            font-weight: 700 !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 12px;
        }

        div[data-testid="stDataFrame"] {
            border-radius: 10px;
        }

        div[data-testid="stExpander"] {
            border-radius: 10px;
        }

        .stButton button {
            border-radius: 8px;
            font-weight: 500;
        }

    </style>
    """, unsafe_allow_html=True)


def mostrar_encabezado(titulo, subtitulo=""):

    st.title(titulo)

    if subtitulo:
        st.caption(subtitulo)

    st.write("")


def mostrar_pie_pagina():

    st.divider()

    st.caption(
        "RESEÑAIA 2.0 | "
        "Sistema de análisis de opiniones de clientes"
    )


def mostrar_sentimiento(sentimiento):

    nombres = {
        "positivo": "Positivo",
        "negativo": "Negativo",
        "neutro": "Neutro",
        "mixto": "Mixto",
        "sin_clasificar": "Sin clasificar"
    }

    return nombres.get(
        sentimiento,
        str(sentimiento or "Sin clasificar").capitalize()
    )


def mostrar_sector(sector):

    nombres = {
        "general": "General / Otro",
        "restaurante": "Restaurante",
        "comercio": "Comercio",
        "hotel": "Hotel",
        "inmobiliaria": "Inmobiliaria",
        "servicios": "Servicios"
    }

    return nombres.get(
        sector,
        str(sector or "Sin sector").capitalize()
    )


def mostrar_alerta_sentimiento(sentimiento):

    mensaje = (
        f"Sentimiento general: "
        f"{mostrar_sentimiento(sentimiento)}"
    )

    if sentimiento == "positivo":
        st.success(mensaje)

    elif sentimiento == "negativo":
        st.error(mensaje)

    elif sentimiento == "mixto":
        st.warning(mensaje)

    else:
        st.info(mensaje)


def formatear_porcentaje(valor, decimales=2):

    if valor is None:
        return "No disponible"

    return f"{float(valor) * 100:.{decimales}f}%"
