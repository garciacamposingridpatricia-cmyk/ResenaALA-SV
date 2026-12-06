import sys
import sqlite3
from pathlib import Path

import streamlit as st
import pandas as pd



BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))




from src.negocios import (
    SECTORES,
    registrar_negocio,
    obtener_negocios,
    obtener_negocio,
    actualizar_negocio,
    desactivar_negocio,
    reactivar_negocio,
    obtener_estadisticas_negocios
)







NOMBRES_SECTORES = {
    "general": "General / Otro",
    "restaurante": "Restaurante",
    "comercio": "Comercio",
    "hotel": "Hotel",
    "inmobiliaria": "Inmobiliaria",
    "servicios": "Servicios"
}


def mostrar_sector(sector):

    return NOMBRES_SECTORES.get(
        sector,
        sector.capitalize()
    )


def mostrar_estado(activo):

    return "Activo" if activo else "Inactivo"


def notificar(mensaje):

    st.session_state["mensaje_negocios"] = mensaje

    st.rerun()

from ui.componentes import cargar_estilos, mostrar_pie_pagina


def mostrar_negocios():
    st.markdown(
        '<div class="titulo">Gestión de negocios</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="subtitulo">
            Administra los negocios registrados en
            RESEÑAIA 2.0 y organiza sus datos.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")



    if "mensaje_negocios" in st.session_state:

        st.success(
            st.session_state.pop("mensaje_negocios")
        )



    try:

        negocios = obtener_negocios(
            solo_activos=False
        )

        estadisticas = obtener_estadisticas_negocios()

    except sqlite3.Error as error:

        st.error(
            f"No fue posible consultar la base de datos: "
            f"{error}"
        )

        st.stop()



    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Total de negocios",
            estadisticas["total"]
        )

    with col2:

        st.metric(
            "Negocios activos",
            estadisticas["activos"]
        )

    with col3:

        st.metric(
            "Negocios inactivos",
            estadisticas["inactivos"]
        )

    with col4:

        st.metric(
            "Sectores activos",
            estadisticas["sectores"]
        )


    st.write("")


    tab1, tab2 = st.tabs([
        "📋 Listado de negocios",
        "➕ Registrar negocio"
    ])



    with tab1:

        st.markdown("### Negocios registrados")

        col_busqueda, col_sector, col_estado = st.columns(
            [2, 1, 1]
        )

        with col_busqueda:

            busqueda = st.text_input(
                "Buscar negocio",
                placeholder="Nombre o descripción..."
            )

        with col_sector:

            filtro_sector = st.selectbox(
                "Filtrar por sector",
                ["todos"] + list(SECTORES),
                format_func=lambda sector: (
                    "Todos"
                    if sector == "todos"
                    else mostrar_sector(sector)
                )
            )

        with col_estado:

            filtro_estado = st.selectbox(
                "Filtrar por estado",
                ["Todos", "Activo", "Inactivo"]
            )


        negocios_filtrados = negocios.copy()



        if busqueda.strip():

            texto = busqueda.strip().casefold()

            negocios_filtrados = [
                negocio
                for negocio in negocios_filtrados
                if (
                    texto in negocio["nombre"].casefold()
                    or texto in (
                        negocio["descripcion"] or ""
                    ).casefold()
                )
            ]



        if filtro_sector != "todos":

            negocios_filtrados = [
                negocio
                for negocio in negocios_filtrados
                if negocio["sector"] == filtro_sector
            ]



        if filtro_estado != "Todos":

            negocios_filtrados = [
                negocio
                for negocio in negocios_filtrados
                if mostrar_estado(
                    negocio["activo"]
                ) == filtro_estado
            ]



        if negocios_filtrados:

            datos_tabla = [

                {
                    "ID": negocio["id"],
                    "Nombre": negocio["nombre"],
                    "Sector": mostrar_sector(
                        negocio["sector"]
                    ),
                    "Estado": mostrar_estado(
                        negocio["activo"]
                    ),
                    "Reseñas": negocio["total_resenas"],
                    "Fecha de registro": negocio[
                        "fecha_creacion"
                    ]
                }

                for negocio in negocios_filtrados
            ]

            df = pd.DataFrame(datos_tabla)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={

                    "ID": st.column_config.NumberColumn(
                        "ID",
                        format="%d"
                    ),

                    "Reseñas": st.column_config.NumberColumn(
                        "Reseñas",
                        format="%d"
                    ),

                    "Estado": st.column_config.TextColumn(
                        "Estado"
                    )
                }
            )

            st.caption(
                f"Mostrando {len(negocios_filtrados)} "
                f"de {len(negocios)} negocios."
            )

        elif not negocios:

            st.info(
                "Todavía no hay negocios registrados. "
                "Utiliza la pestaña Registrar negocio "
                "para agregar el primero."
            )

        else:

            st.warning(
                "No se encontraron negocios "
                "con esos criterios."
            )



        if negocios_filtrados:

            st.write("")

            st.markdown("### Información del negocio")

            opciones = {
                negocio["id"]: negocio["nombre"]
                for negocio in negocios_filtrados
            }

            seleccionado = st.selectbox(
                "Seleccionar negocio para consultar",
                list(opciones.keys()),
                format_func=lambda negocio_id: (
                    f"{negocio_id} - "
                    f"{opciones[negocio_id]}"
                )
            )

            negocio = obtener_negocio(seleccionado)

            if negocio is not None:

                with st.container(border=True):

                    st.subheader(negocio["nombre"])

                    c1, c2, c3 = st.columns(3)

                    with c1:

                        st.write(
                            "**Sector:**",
                            mostrar_sector(
                                negocio["sector"]
                            )
                        )

                        st.write(
                            "**ID:**",
                            negocio["id"]
                        )

                    with c2:

                        st.write(
                            "**Estado:**",
                            mostrar_estado(
                                negocio["activo"]
                            )
                        )

                        st.write(
                            "**Fecha de registro:**",
                            negocio["fecha_creacion"]
                        )

                    with c3:

                        st.metric(
                            "Reseñas registradas",
                            negocio["total_resenas"]
                        )

                    st.write("**Descripción:**")

                    st.text(
                        negocio["descripcion"]
                        or "Sin descripción registrada."
                    )



                with st.expander("✏️ Editar información"):

                    with st.form(
                        f"editar_negocio_{negocio['id']}"
                    ):

                        nombre_editado = st.text_input(
                            "Nombre del negocio",
                            value=negocio["nombre"],
                            max_chars=150
                        )

                        sector_editado = st.selectbox(
                            "Sector comercial",
                            SECTORES,
                            index=SECTORES.index(
                                negocio["sector"]
                            ),
                            format_func=mostrar_sector
                        )

                        descripcion_editada = st.text_area(
                            "Descripción del negocio",
                            value=negocio["descripcion"] or ""
                        )

                        if negocio["total_resenas"] > 0:

                            st.caption(
                                "Cambiar el sector afectará "
                                "los análisis futuros. "
                                "Las reseñas anteriores "
                                "conservarán su sector original."
                            )

                        guardar_cambios = (
                            st.form_submit_button(
                                "Guardar cambios",
                                type="primary",
                                use_container_width=True
                            )
                        )

                        if guardar_cambios:

                            try:

                                actualizar_negocio(
                                    negocio["id"],
                                    nombre_editado,
                                    sector_editado,
                                    descripcion_editada
                                )

                            except (ValueError, sqlite3.Error) as error:

                                st.error(str(error))

                            else:

                                notificar(
                                    "Información actualizada "
                                    "correctamente."
                                )




                with st.expander("⚙️ Administrar estado"):

                    if negocio["activo"]:

                        st.warning(
                            "Desactivar este negocio impedirá "
                            "registrar nuevas reseñas, pero "
                            "conservará todo su historial."
                        )

                        confirmar = st.checkbox(
                            "Confirmo que deseo desactivar "
                            "este negocio.",
                            key=f"confirmar_{negocio['id']}"
                        )

                        if st.button(
                            "Desactivar negocio",
                            disabled=not confirmar,
                            key=f"desactivar_{negocio['id']}"
                        ):

                            try:

                                desactivar_negocio(
                                    negocio["id"]
                                )

                            except (ValueError, sqlite3.Error) as error:

                                st.error(str(error))

                            else:

                                notificar(
                                    "Negocio desactivado "
                                    "correctamente."
                                )

                    else:

                        st.info(
                            "Este negocio está inactivo. "
                            "Puedes reactivarlo para volver "
                            "a registrar nuevas reseñas."
                        )

                        if st.button(
                            "Reactivar negocio",
                            type="primary",
                            key=f"reactivar_{negocio['id']}"
                        ):

                            try:

                                reactivar_negocio(
                                    negocio["id"]
                                )

                            except (ValueError, sqlite3.Error) as error:

                                st.error(str(error))

                            else:

                                notificar(
                                    "Negocio reactivado "
                                    "correctamente."
                                )



    with tab2:

        st.markdown("### Registrar nuevo negocio")

        st.write(
            "Completa los siguientes datos para "
            "agregar un negocio al sistema."
        )

        with st.form(
            "formulario_negocio",
            clear_on_submit=False
        ):

            nombre = st.text_input(
                "Nombre del negocio *",
                placeholder="Ej. Restaurante El Buen Sabor",
                max_chars=150
            )

            sector = st.selectbox(
                "Sector comercial *",
                SECTORES,
                format_func=mostrar_sector
            )

            descripcion = st.text_area(
                "Descripción del negocio",
                placeholder=(
                    "Describe brevemente la actividad "
                    "del negocio..."
                )
            )

            st.caption(
                "Los negocios nuevos se registran "
                "automáticamente como activos."
            )

            enviado = st.form_submit_button(
                "Guardar negocio",
                type="primary",
                use_container_width=True
            )

            if enviado:

                try:

                    negocio_id = registrar_negocio(
                        nombre,
                        sector,
                        descripcion
                    )

                except (ValueError, sqlite3.Error) as error:

                    st.error(str(error))

                else:

                    notificar(
                        f"El negocio '{nombre.strip()}' "
                        f"fue registrado correctamente. "
                        f"ID asignado: {negocio_id}."
                    )
    mostrar_pie_pagina()


if __name__ == "__main__":
    st.set_page_config(page_title="RESEÑAIA 2.0", page_icon="📊", layout="wide")
    cargar_estilos()
    mostrar_negocios()
