import streamlit as st
import pandas as pd
from datetime import date, timedelta


st.set_page_config(
    page_title="Historial de opiniones | RESEÑAIA 2.0",
    page_icon="📋",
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

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 16px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)



if "historial_demo" not in st.session_state:

    hoy = date.today()

    st.session_state["historial_demo"] = [
        {
            "ID": 1,
            "Negocio": "Restaurante El Buen Sabor",
            "Sector": "Restaurante",
            "Fecha": hoy - timedelta(days=1),
            "Opinion": "La comida estuvo deliciosa y la atención fue excelente.",
            "Sentimiento": "Positivo",
            "Puntuacion": 92,
            "Aspectos": [
                {"Aspecto": "Comida", "Sentimiento": "Positivo"},
                {"Aspecto": "Atención", "Sentimiento": "Positivo"}
            ]
        },
        {
            "ID": 2,
            "Negocio": "Hotel Las Palmeras",
            "Sector": "Hotel",
            "Fecha": hoy - timedelta(days=2),
            "Opinion": "La habitación estaba sucia y el servicio fue muy lento.",
            "Sentimiento": "Negativo",
            "Puntuacion": 18,
            "Aspectos": [
                {"Aspecto": "Habitación", "Sentimiento": "Negativo"},
                {"Aspecto": "Servicio", "Sentimiento": "Negativo"}
            ]
        },
        {
            "ID": 3,
            "Negocio": "Comercial San Miguel",
            "Sector": "Comercio",
            "Fecha": hoy - timedelta(days=3),
            "Opinion": "Los productos tienen buena calidad, pero los precios son elevados.",
            "Sentimiento": "Mixto",
            "Puntuacion": 56,
            "Aspectos": [
                {"Aspecto": "Calidad", "Sentimiento": "Positivo"},
                {"Aspecto": "Precio", "Sentimiento": "Negativo"}
            ]
        },
        {
            "ID": 4,
            "Negocio": "Inmobiliaria Moderna",
            "Sector": "Inmobiliaria",
            "Fecha": hoy - timedelta(days=4),
            "Opinion": "La atención del personal fue muy profesional.",
            "Sentimiento": "Positivo",
            "Puntuacion": 89,
            "Aspectos": [
                {"Aspecto": "Atención", "Sentimiento": "Positivo"}
            ]
        },
        {
            "ID": 5,
            "Negocio": "Servicios Profesionales SV",
            "Sector": "Servicios",
            "Fecha": hoy - timedelta(days=5),
            "Opinion": "El servicio fue normal, sin nada destacable.",
            "Sentimiento": "Neutro",
            "Puntuacion": 50,
            "Aspectos": [
                {"Aspecto": "Servicio", "Sentimiento": "Neutro"}
            ]
        },
        {
            "ID": 6,
            "Negocio": "Restaurante El Buen Sabor",
            "Sector": "Restaurante",
            "Fecha": hoy - timedelta(days=7),
            "Opinion": "El servicio fue lento, pero la comida estuvo muy buena.",
            "Sentimiento": "Mixto",
            "Puntuacion": 61,
            "Aspectos": [
                {"Aspecto": "Servicio", "Sentimiento": "Negativo"},
                {"Aspecto": "Comida", "Sentimiento": "Positivo"}
            ]
        },
        {
            "ID": 7,
            "Negocio": "Hotel Las Palmeras",
            "Sector": "Hotel",
            "Fecha": hoy - timedelta(days=10),
            "Opinion": "Excelente ubicación y habitaciones muy cómodas.",
            "Sentimiento": "Positivo",
            "Puntuacion": 95,
            "Aspectos": [
                {"Aspecto": "Ubicación", "Sentimiento": "Positivo"},
                {"Aspecto": "Habitación", "Sentimiento": "Positivo"}
            ]
        },
        {
            "ID": 8,
            "Negocio": "Comercial San Miguel",
            "Sector": "Comercio",
            "Fecha": hoy - timedelta(days=12),
            "Opinion": "La atención fue deficiente y no resolvieron mi problema.",
            "Sentimiento": "Negativo",
            "Puntuacion": 15,
            "Aspectos": [
                {"Aspecto": "Atención", "Sentimiento": "Negativo"},
                {"Aspecto": "Servicio", "Sentimiento": "Negativo"}
            ]
        }
    ]



st.markdown(
    '<div class="titulo">Historial de opiniones</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitulo">Consulta, organiza y revisa las opiniones analizadas en tus negocios.</div>',
    unsafe_allow_html=True
)

st.write("")

st.info(
    "Modo demostración: los registros mostrados son datos ficticios y se almacenan temporalmente."
)



registros = st.session_state["historial_demo"]

total = len(registros)

positivas = sum(
    1 for r in registros if r["Sentimiento"] == "Positivo"
)

negativas = sum(
    1 for r in registros if r["Sentimiento"] == "Negativo"
)

mixtas = sum(
    1 for r in registros if r["Sentimiento"] == "Mixto"
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total de opiniones", total)

with col2:
    st.metric("Positivas", positivas)

with col3:
    st.metric("Negativas", negativas)

with col4:
    st.metric("Mixtas", mixtas)


st.write("")


st.markdown("### Buscar y filtrar opiniones")

col1, col2, col3 = st.columns(3)

with col1:

    negocios_disponibles = ["Todos"] + sorted(
        set(r["Negocio"] for r in registros)
    )

    filtro_negocio = st.selectbox(
        "Negocio",
        negocios_disponibles
    )

with col2:

    filtro_sentimiento = st.selectbox(
        "Sentimiento",
        [
            "Todos",
            "Positivo",
            "Negativo",
            "Neutro",
            "Mixto"
        ]
    )

with col3:

    filtro_sector = st.selectbox(
        "Sector",
        [
            "Todos",
            "Restaurante",
            "Hotel",
            "Comercio",
            "Inmobiliaria",
            "Servicios"
        ]
    )


col4, col5 = st.columns([2, 1])

with col4:

    busqueda = st.text_input(
        "Buscar opinión",
        placeholder="Escribe una palabra o frase..."
    )

with col5:

    periodo = st.selectbox(
        "Período",
        [
            "Todos",
            "Últimos 7 días",
            "Últimos 15 días",
            "Últimos 30 días"
        ]
    )


filtrados = registros.copy()

if filtro_negocio != "Todos":

    filtrados = [
        r for r in filtrados
        if r["Negocio"] == filtro_negocio
    ]

if filtro_sentimiento != "Todos":

    filtrados = [
        r for r in filtrados
        if r["Sentimiento"] == filtro_sentimiento
    ]

if filtro_sector != "Todos":

    filtrados = [
        r for r in filtrados
        if r["Sector"] == filtro_sector
    ]

if busqueda:

    filtrados = [
        r for r in filtrados
        if busqueda.lower() in r["Opinion"].lower()
        or busqueda.lower() in r["Negocio"].lower()
    ]

if periodo != "Todos":

    dias = {
        "Últimos 7 días": 7,
        "Últimos 15 días": 15,
        "Últimos 30 días": 30
    }[periodo]

    fecha_limite = date.today() - timedelta(days=dias)

    filtrados = [
        r for r in filtrados
        if r["Fecha"] >= fecha_limite
    ]



st.divider()

st.markdown("### Registro de opiniones")

st.caption(
    f"Se encontraron {len(filtrados)} registros con los filtros seleccionados."
)

if filtrados:

    datos_tabla = []

    for r in filtrados:

        datos_tabla.append({
            "ID": r["ID"],
            "Negocio": r["Negocio"],
            "Sector": r["Sector"],
            "Fecha": r["Fecha"].strftime("%d/%m/%Y"),
            "Opinión": r["Opinion"],
            "Sentimiento": r["Sentimiento"],
            "Puntuación": f"{r['Puntuacion']}/100"
        })

    df = pd.DataFrame(datos_tabla)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Opinión": st.column_config.TextColumn(
                "Opinión",
                width="large"
            ),
            "Sentimiento": st.column_config.TextColumn(
                "Sentimiento",
                width="medium"
            )
        }
    )

else:

    st.warning("No se encontraron opiniones con los filtros seleccionados.")



st.divider()

st.markdown("### Detalle de opinión")

if filtrados:

    opciones = {
        f"#{r['ID']} - {r['Negocio']}": r
        for r in filtrados
    }

    seleccion = st.selectbox(
        "Selecciona una opinión para consultar",
        list(opciones.keys())
    )

    detalle = opciones[seleccion]

    with st.container(border=True):

        st.markdown(f"#### {detalle['Negocio']}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.write("**Fecha:**", detalle["Fecha"].strftime("%d/%m/%Y"))

        with col2:
            st.write("**Sector:**", detalle["Sector"])

        with col3:
            st.write("**ID de registro:**", detalle["ID"])

        st.markdown("**Comentario del cliente**")

        st.write(detalle["Opinion"])

        st.write("")

        if detalle["Sentimiento"] == "Positivo":
            st.success(
                f"Sentimiento: {detalle['Sentimiento']}"
            )

        elif detalle["Sentimiento"] == "Negativo":
            st.error(
                f"Sentimiento: {detalle['Sentimiento']}"
            )

        elif detalle["Sentimiento"] == "Mixto":
            st.warning(
                f"Sentimiento: {detalle['Sentimiento']}"
            )

        else:
            st.info(
                f"Sentimiento: {detalle['Sentimiento']}"
            )

        st.metric(
            "Puntuación de demostración",
            f"{detalle['Puntuacion']}/100"
        )

        st.markdown("**Análisis por aspectos**")

        df_aspectos = pd.DataFrame(detalle["Aspectos"])

        st.dataframe(
            df_aspectos,
            use_container_width=True,
            hide_index=True
        )



st.divider()

st.markdown("### Exportar historial")

st.write(
    "Descarga los registros que coinciden con los filtros seleccionados."
)

if filtrados:

    df_exportar = pd.DataFrame([
        {
            "ID": r["ID"],
            "Negocio": r["Negocio"],
            "Sector": r["Sector"],
            "Fecha": r["Fecha"].strftime("%Y-%m-%d"),
            "Opinion": r["Opinion"],
            "Sentimiento": r["Sentimiento"],
            "Puntuacion": r["Puntuacion"]
        }
        for r in filtrados
    ])

    csv = df_exportar.to_csv(
        index=False,
        encoding="utf-8-sig"
    )

    st.download_button(
        label="📥 Descargar historial en CSV",
        data=csv,
        file_name="historial_resenas_reseñaia.csv",
        mime="text/csv",
        type="primary"
    )

else:

    st.info("No hay registros para exportar.")



st.divider()

st.caption(
    "RESEÑAIA 2.0 | Sistema de análisis de opiniones de clientes"
)
