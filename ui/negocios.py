import streamlit as st
import pandas as pd


st.set_page_config(
    page_title="Gestión de negocios | RESEÑAIA 2.0",
    page_icon="🏢",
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

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: white;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)



if "negocios_demo" not in st.session_state:

    st.session_state["negocios_demo"] = [
        {
            "ID": 1,
            "Nombre": "Restaurante El Buen Sabor",
            "Sector": "Restaurante",
            "Contacto": "2222-1000",
            "Correo": "contacto@buensabor.com",
            "Estado": "Activo"
        },
        {
            "ID": 2,
            "Nombre": "Hotel Las Palmeras",
            "Sector": "Hotel",
            "Contacto": "2661-2000",
            "Correo": "reservas@laspalmeras.com",
            "Estado": "Activo"
        },
        {
            "ID": 3,
            "Nombre": "Comercial San Miguel",
            "Sector": "Comercio",
            "Contacto": "2661-3000",
            "Correo": "ventas@comercial.com",
            "Estado": "Activo"
        },
        {
            "ID": 4,
            "Nombre": "Inmobiliaria Moderna",
            "Sector": "Inmobiliaria",
            "Contacto": "7000-4000",
            "Correo": "info@inmobiliariamoderna.com",
            "Estado": "Activo"
        },
        {
            "ID": 5,
            "Nombre": "Servicios Profesionales SV",
            "Sector": "Servicios",
            "Contacto": "2222-5000",
            "Correo": "contacto@serviciossv.com",
            "Estado": "Activo"
        }
    ]



st.markdown(
    '<div class="titulo">Gestión de negocios</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitulo">Administra los negocios registrados en RESEÑAIA 2.0 y organiza sus datos.</div>',
    unsafe_allow_html=True
)

st.write("")

st.info(
    "Modo demostración: los registros se almacenan temporalmente mientras la aplicación está abierta."
)



negocios = st.session_state["negocios_demo"]

total = len(negocios)
activos = sum(1 for n in negocios if n["Estado"] == "Activo")
sectores = len(set(n["Sector"] for n in negocios))

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total de negocios", total)

with col2:
    st.metric("Negocios activos", activos)

with col3:
    st.metric("Sectores registrados", sectores)


st.write("")



tab1, tab2 = st.tabs([
    "📋 Listado de negocios",
    "➕ Registrar negocio"
])


with tab1:

    st.markdown("### Negocios registrados")

    col_busqueda, col_sector = st.columns([2, 1])

    with col_busqueda:
        busqueda = st.text_input(
            "Buscar negocio",
            placeholder="Escribe el nombre del negocio..."
        )

    with col_sector:
        filtro_sector = st.selectbox(
            "Filtrar por sector",
            [
                "Todos",
                "Restaurante",
                "Hotel",
                "Comercio",
                "Inmobiliaria",
                "Servicios"
            ]
        )

    negocios_filtrados = negocios.copy()

    if busqueda:
        negocios_filtrados = [
            n for n in negocios_filtrados
            if busqueda.lower() in n["Nombre"].lower()
        ]

    if filtro_sector != "Todos":
        negocios_filtrados = [
            n for n in negocios_filtrados
            if n["Sector"] == filtro_sector
        ]

    if negocios_filtrados:

        df = pd.DataFrame(negocios_filtrados)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID"),
                "Estado": st.column_config.TextColumn("Estado")
            }
        )

    else:
        st.warning("No se encontraron negocios con esos criterios.")

    st.write("")

    st.markdown("### Información del negocio")

    if negocios_filtrados:

        opciones = {
            f"{n['ID']} - {n['Nombre']}": n
            for n in negocios_filtrados
        }

        seleccionado = st.selectbox(
            "Seleccionar negocio para consultar",
            list(opciones.keys())
        )

        negocio_seleccionado = opciones[seleccionado]

        with st.container(border=True):

            st.markdown(f"#### {negocio_seleccionado['Nombre']}")

            c1, c2 = st.columns(2)

            with c1:
                st.write("**Sector:**", negocio_seleccionado["Sector"])
                st.write("**Teléfono:**", negocio_seleccionado["Contacto"])

            with c2:
                st.write("**Correo:**", negocio_seleccionado["Correo"])
                st.write("**Estado:**", negocio_seleccionado["Estado"])

            if st.button(
                "Eliminar negocio de demostración",
                type="secondary"
            ):

                st.session_state["negocios_demo"] = [
                    n for n in st.session_state["negocios_demo"]
                    if n["ID"] != negocio_seleccionado["ID"]
                ]

                st.success("Negocio eliminado de la demostración.")
                st.rerun()



with tab2:

    st.markdown("### Registrar nuevo negocio")

    st.write(
        "Completa los siguientes datos para agregar un negocio al sistema."
    )

    with st.form("formulario_negocio"):

        nombre = st.text_input(
            "Nombre del negocio *",
            placeholder="Ej. Restaurante El Buen Sabor"
        )

        col1, col2 = st.columns(2)

        with col1:

            sector = st.selectbox(
                "Sector comercial *",
                [
                    "Restaurante",
                    "Hotel",
                    "Comercio",
                    "Inmobiliaria",
                    "Servicios",
                    "Construcción",
                    "Otro"
                ]
            )

            telefono = st.text_input(
                "Número de contacto",
                placeholder="Ej. 2661-0000"
            )

        with col2:

            correo = st.text_input(
                "Correo electrónico",
                placeholder="Ej. contacto@negocio.com"
            )

            estado = st.selectbox(
                "Estado del negocio",
                ["Activo", "Inactivo"]
            )

        descripcion = st.text_area(
            "Descripción del negocio",
            placeholder="Describe brevemente la actividad del negocio..."
        )

        enviado = st.form_submit_button(
            "Guardar negocio",
            type="primary",
            use_container_width=True
        )

        if enviado:

            if not nombre.strip():

                st.error("El nombre del negocio es obligatorio.")

            else:

                nombres_existentes = [
                    n["Nombre"].lower()
                    for n in st.session_state["negocios_demo"]
                ]

                if nombre.strip().lower() in nombres_existentes:

                    st.error("Este negocio ya se encuentra registrado.")

                else:

                    nuevo_id = max(
                        [n["ID"] for n in st.session_state["negocios_demo"]],
                        default=0
                    ) + 1

                    nuevo_negocio = {
                        "ID": nuevo_id,
                        "Nombre": nombre.strip(),
                        "Sector": sector,
                        "Contacto": telefono if telefono else "No registrado",
                        "Correo": correo if correo else "No registrado",
                        "Estado": estado,
                        "Descripción": descripcion
                    }

                    st.session_state["negocios_demo"].append(
                        nuevo_negocio
                    )

                    st.success(
                        f"El negocio '{nombre}' fue registrado correctamente."
                    )



st.divider()

st.caption(
    "RESEÑAIA 2.0 | Sistema de análisis de opiniones de clientes"
)
