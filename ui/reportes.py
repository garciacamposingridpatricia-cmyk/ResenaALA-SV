import sys
import sqlite3

from pathlib import Path
from datetime import datetime, timedelta, timezone

import streamlit as st
import pandas as pd
import altair as alt

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.negocios import obtener_negocios

from src.reportes import (
    generar_reporte,
    nombre_aspecto
)

from src.exportaciones import (
    exportar_pdf,
    exportar_excel,
    exportar_csv,
    obtener_opiniones_reporte,
    generar_nombre_archivo,
    formatear_periodo
)

from ui.componentes import (
    cargar_estilos,
    mostrar_encabezado,
    mostrar_pie_pagina,
    mostrar_sentimiento,
    mostrar_sector,
    formatear_porcentaje
)


COLORES_SENTIMIENTOS = {
    "Positivo": "#22C55E",
    "Negativo": "#EF4444",
    "Neutro": "#94A3B8",
    "Mixto": "#F59E0B",
    "Sin clasificar": "#64748B"
}


def guardar_filtro_reporte(clave):
    st.session_state[f"config_{clave}"] = st.session_state[clave]


def mostrar_configuracion(negocios):

    st.subheader("Configuración del reporte")

    negocios_por_id = {
        negocio["id"]: negocio
        for negocio in negocios
    }

    opciones = [None] + list(
        negocios_por_id.keys()
    )

    def nombre_negocio(negocio_id):

        if negocio_id is None:

            return "Todos los negocios"

        negocio = negocios_por_id[negocio_id]

        nombre = (
            f"{negocio['nombre']} "
            f"| ID: {negocio_id}"
        )

        if not negocio["activo"]:

            nombre += " | Inactivo"

        return nombre

    hoy = datetime.now(timezone.utc).date()

    valores_iniciales = {
        "reporte_negocio": None,
        "reporte_periodo": "Todo el historial",
        "reporte_agrupacion": "dia",
        "reporte_fecha_inicio": hoy - timedelta(days=29),
        "reporte_fecha_fin": hoy
    }

    for clave, valor in valores_iniciales.items():
        permanente = f"config_{clave}"
        if permanente not in st.session_state:
            st.session_state[permanente] = st.session_state.get(clave, valor)

    if st.session_state["config_reporte_negocio"] not in opciones:
        st.session_state["config_reporte_negocio"] = None

    for clave in valores_iniciales:
        st.session_state[clave] = st.session_state[f"config_{clave}"]

    columna1, columna2, columna3 = st.columns(3)

    with columna1:

        negocio_id = st.selectbox(
            "Negocio",
            opciones,
            format_func=nombre_negocio,
            key="reporte_negocio",
            on_change=guardar_filtro_reporte,
            args=("reporte_negocio",)
        )

    with columna2:

        periodo = st.selectbox(
            "Período",
            [
                "Todo el historial",
                "Últimos 7 días",
                "Últimos 15 días",
                "Últimos 30 días",
                "Últimos 90 días",
                "Personalizado"
            ],
            key="reporte_periodo",
            on_change=guardar_filtro_reporte,
            args=("reporte_periodo",)
        )

    with columna3:

        agrupacion = st.selectbox(
            "Agrupación temporal",
            ["dia", "mes"],
            format_func=lambda valor: (
                "Por día"
                if valor == "dia"
                else "Por mes"
            ),
            key="reporte_agrupacion",
            on_change=guardar_filtro_reporte,
            args=("reporte_agrupacion",)
        )

    fecha_inicio = None

    fecha_fin = None

    periodos = {
        "Últimos 7 días": 7,
        "Últimos 15 días": 15,
        "Últimos 30 días": 30,
        "Últimos 90 días": 90
    }

    if periodo in periodos:

        fecha_inicio = hoy - timedelta(
            days=periodos[periodo] - 1
        )

        fecha_fin = hoy

    elif periodo == "Personalizado":

        columna1, columna2 = st.columns(2)

        with columna1:

            fecha_inicio = st.date_input(
                "Fecha inicial",
                key="reporte_fecha_inicio",
                on_change=guardar_filtro_reporte,
                args=("reporte_fecha_inicio",)
            )

        with columna2:

            fecha_fin = st.date_input(
                "Fecha final",
                key="reporte_fecha_fin",
                on_change=guardar_filtro_reporte,
                args=("reporte_fecha_fin",)
            )

    st.caption(
        "Las fechas de los reportes "
        "utilizan la zona horaria UTC."
    )

    if (
        fecha_inicio is not None
        and fecha_fin is not None
        and fecha_inicio > fecha_fin
    ):

        st.error(
            "La fecha inicial no puede ser "
            "posterior a la fecha final."
        )

        return None

    return {
        "negocio_id": negocio_id,
        "fecha_inicio": (
            fecha_inicio.isoformat()
            if fecha_inicio else None
        ),
        "fecha_fin": (
            fecha_fin.isoformat()
            if fecha_fin else None
        ),
        "agrupacion": agrupacion
    }


def mostrar_indicadores_reporte(resumen):

    total = resumen["total_resenas"]

    columnas = st.columns(4)

    columnas[0].metric(
        "Opiniones analizadas",
        total
    )

    columnas[1].metric(
        "Opiniones positivas",
        (
            f"{resumen['porcentaje_positivas']:.2f}%"
            if total else "Sin datos"
        )
    )

    columnas[2].metric(
        "Opiniones negativas",
        (
            f"{resumen['porcentaje_negativas']:.2f}%"
            if total else "Sin datos"
        )
    )

    columnas[3].metric(
        "Pendientes de revisión",
        resumen["pendientes_revision"]
    )

    columnas = st.columns(4)

    columnas[0].metric(
        "Positivas",
        resumen["positivas"]
    )

    columnas[1].metric(
        "Negativas",
        resumen["negativas"]
    )

    columnas[2].metric(
        "Neutras",
        resumen["neutras"]
    )

    columnas[3].metric(
        "Mixtas",
        resumen["mixtas"]
    )

    columnas = st.columns(4)

    columnas[0].metric(
        "Negocios",
        resumen["total_negocios"]
    )

    columnas[1].metric(
        "Opiniones revisadas",
        resumen["revisadas"]
    )

    columnas[2].metric(
        "Sin clasificar",
        resumen["sin_clasificar"]
    )

    columnas[3].metric(
        "Puntuación híbrida media",
        formatear_porcentaje(
            resumen["promedio_puntuacion"]
        )
    )

    st.caption(
        "La puntuación híbrida no representa "
        "la precisión del modelo."
    )


def mostrar_evaluacion_reporte(evaluacion):

    mensaje = (
        f"{evaluacion['titulo']}: "
        f"{evaluacion['descripcion']}"
    )

    nivel = evaluacion["nivel"]

    if nivel in [
        "muy_favorable",
        "favorable"
    ]:

        st.success(mensaje)

    elif nivel == "atencion_prioritaria":

        st.error(mensaje)

    elif nivel in [
        "variable",
        "muestra_insuficiente"
    ]:

        st.warning(mensaje)

    else:

        st.info(mensaje)


def mostrar_resumen_ejecutivo(reporte):

    st.subheader("Resumen ejecutivo")

    for parrafo in reporte[
        "resumen_ejecutivo"
    ].split("\n\n"):

        st.write(parrafo)

    st.divider()

    columna1, columna2 = st.columns(2)

    with columna1:

        st.subheader("Principal fortaleza")

        if reporte["fortalezas"]:

            aspecto = reporte["fortalezas"][0]

            st.success(
                nombre_aspecto(
                    aspecto["aspecto"]
                )
            )

            st.metric(
                "Valoraciones positivas",
                aspecto["positivas"]
            )

        else:

            st.info(
                "No se identificaron fortalezas."
            )

    with columna2:

        st.subheader("Principal oportunidad de mejora")

        if reporte["debilidades"]:

            aspecto = reporte["debilidades"][0]

            st.warning(
                nombre_aspecto(
                    aspecto["aspecto"]
                )
            )

            st.metric(
                "Valoraciones negativas",
                aspecto["negativas"]
            )

        else:

            st.info(
                "No se identificaron aspectos negativos."
            )


def mostrar_distribucion_reporte(reporte):

    st.subheader("Distribución de sentimientos")

    datos = pd.DataFrame(
        reporte["distribucion"]
    )

    if datos.empty or datos["cantidad"].sum() == 0:

        st.info(
            "No existen opiniones para "
            "generar la distribución."
        )

        return

    datos["sentimiento"] = datos[
        "sentimiento"
    ].apply(mostrar_sentimiento)

    datos_grafico = datos[
        datos["cantidad"] > 0
    ]

    escala = alt.Scale(
        domain=list(
            COLORES_SENTIMIENTOS.keys()
        ),
        range=list(
            COLORES_SENTIMIENTOS.values()
        )
    )

    grafico = alt.Chart(
        datos_grafico
    ).mark_arc(
        innerRadius=65,
        outerRadius=110
    ).encode(
        theta=alt.Theta(
            "cantidad:Q"
        ),
        color=alt.Color(
            "sentimiento:N",
            scale=escala,
            title="Sentimiento",
            legend=alt.Legend(
                orient="bottom"
            )
        ),
        tooltip=[
            alt.Tooltip(
                "sentimiento:N",
                title="Sentimiento"
            ),
            alt.Tooltip(
                "cantidad:Q",
                title="Opiniones"
            ),
            alt.Tooltip(
                "porcentaje:Q",
                title="Porcentaje",
                format=".2f"
            )
        ]
    ).properties(
        height=300
    )

    st.altair_chart(
        grafico,
        use_container_width=True
    )

    datos["porcentaje"] = datos[
        "porcentaje"
    ].apply(
        lambda valor: f"{valor:.2f}%"
    )

    datos = datos.rename(columns={
        "sentimiento": "Sentimiento",
        "cantidad": "Opiniones",
        "porcentaje": "Porcentaje"
    })

    st.dataframe(
        datos,
        hide_index=True,
        use_container_width=True
    )


def mostrar_evolucion_reporte(reporte):

    st.subheader("Evolución temporal")

    datos = pd.DataFrame(
        reporte["evolucion"]
    )

    if datos.empty:

        st.info(
            "No existen datos de evolución temporal."
        )

        return

    categorias = [
        "positivo",
        "negativo",
        "neutro",
        "mixto",
        "sin_clasificar"
    ]

    datos = datos.melt(
        id_vars=["periodo"],
        value_vars=categorias,
        var_name="sentimiento",
        value_name="cantidad"
    )

    datos["sentimiento"] = datos[
        "sentimiento"
    ].apply(mostrar_sentimiento)

    datos["fecha"] = pd.to_datetime(
        datos["periodo"]
    )

    formato_fecha = (
        "%d/%m/%Y"
        if reporte["periodo"]["agrupacion"] == "dia"
        else "%m/%Y"
    )

    grafico = alt.Chart(
        datos
    ).mark_line(
        point=True,
        strokeWidth=2.5
    ).encode(
        x=alt.X(
            "fecha:T",
            title="Período",
            axis=alt.Axis(
                format=formato_fecha
            )
        ),
        y=alt.Y(
            "cantidad:Q",
            title="Opiniones",
            axis=alt.Axis(
                tickMinStep=1
            )
        ),
        color=alt.Color(
            "sentimiento:N",
            title="Sentimiento",
            scale=alt.Scale(
                domain=list(
                    COLORES_SENTIMIENTOS.keys()
                ),
                range=list(
                    COLORES_SENTIMIENTOS.values()
                )
            ),
            legend=alt.Legend(
                orient="bottom"
            )
        ),
        tooltip=[
            alt.Tooltip(
                "periodo:N",
                title="Período"
            ),
            alt.Tooltip(
                "sentimiento:N",
                title="Sentimiento"
            ),
            alt.Tooltip(
                "cantidad:Q",
                title="Opiniones"
            )
        ]
    ).properties(
        height=300
    )

    st.altair_chart(
        grafico,
        use_container_width=True
    )

    st.caption(
        "Se muestran únicamente los períodos "
        "que contienen opiniones."
    )


def mostrar_comparacion_reporte(reporte):

    st.subheader("Comparación de negocios")

    datos = pd.DataFrame(
        reporte["comparacion"]
    )

    if datos.empty:

        st.info(
            "No existen negocios para comparar."
        )

        return

    datos["sector"] = datos[
        "sector"
    ].apply(mostrar_sector)

    datos["activo"] = datos[
        "activo"
    ].apply(
        lambda valor: (
            "Activo" if valor else "Inactivo"
        )
    )

    datos["sin_clasificar"] = (
        datos["total"]
        - datos["positivas"]
        - datos["negativas"]
        - datos["neutras"]
        - datos["mixtas"]
    )

    datos["porcentaje_positivo"] = datos.apply(
        lambda fila: (
            f"{fila['porcentaje_positivo']:.2f}%"
            if fila["total"] > 0
            else "Sin datos"
        ),
        axis=1
    )

    datos["porcentaje_negativo"] = datos.apply(
        lambda fila: (
            f"{fila['porcentaje_negativo']:.2f}%"
            if fila["total"] > 0
            else "Sin datos"
        ),
        axis=1
    )

    datos = datos.rename(columns={
        "negocio_id": "ID",
        "negocio": "Negocio",
        "sector": "Sector",
        "activo": "Estado",
        "total": "Opiniones",
        "positivas": "Positivas",
        "negativas": "Negativas",
        "neutras": "Neutras",
        "mixtas": "Mixtas",
        "sin_clasificar": "Sin clasificar",
        "porcentaje_positivo": "% Positivo",
        "porcentaje_negativo": "% Negativo",
        "pendientes_revision": "Pendientes"
    })

    st.dataframe(
        datos,
        hide_index=True,
        use_container_width=True
    )


def mostrar_tabla_aspectos_reporte(
    aspectos,
    tipo
):

    if not aspectos:

        st.info(
            "No existen aspectos registrados "
            "para esta selección."
        )

        return

    datos = pd.DataFrame(aspectos)

    datos["aspecto"] = datos[
        "aspecto"
    ].apply(nombre_aspecto)

    if tipo == "fortalezas":

        campos = [
            "aspecto",
            "positivas",
            "total",
            "porcentaje_positivo"
        ]

    elif tipo == "debilidades":

        campos = [
            "aspecto",
            "negativas",
            "total",
            "porcentaje_negativo"
        ]

    else:

        campos = [
            "aspecto",
            "total",
            "menciones",
            "positivas",
            "negativas",
            "neutras",
            "mixtas",
            "porcentaje_positivo",
            "porcentaje_negativo",
            "puntuacion_promedio"
        ]

    datos = datos[campos].copy()

    for campo in [
        "porcentaje_positivo",
        "porcentaje_negativo"
    ]:

        if campo in datos.columns:

            datos[campo] = datos[campo].apply(
                lambda valor: f"{valor:.2f}%"
            )

    datos = datos.rename(columns={
        "aspecto": "Aspecto",
        "total": "Opiniones",
        "menciones": "Menciones",
        "positivas": "Positivas",
        "negativas": "Negativas",
        "neutras": "Neutras",
        "mixtas": "Mixtas",
        "porcentaje_positivo": "% Positivo",
        "porcentaje_negativo": "% Negativo",
        "puntuacion_promedio": "Puntuación media"
    })

    st.dataframe(
        datos,
        hide_index=True,
        use_container_width=True
    )


def mostrar_aspectos_reporte(reporte):

    columna1, columna2 = st.columns(2)

    with columna1:

        st.subheader("Fortalezas")

        mostrar_tabla_aspectos_reporte(
            reporte["fortalezas"],
            "fortalezas"
        )

    with columna2:

        st.subheader("Oportunidades de mejora")

        mostrar_tabla_aspectos_reporte(
            reporte["debilidades"],
            "debilidades"
        )

    st.divider()

    st.subheader("Estadísticas completas por aspecto")

    mostrar_tabla_aspectos_reporte(
        reporte["aspectos"],
        "general"
    )

    st.caption(
        "Los aspectos corresponden al análisis "
        "automático original. Las correcciones "
        "del sentimiento general no modifican "
        "automáticamente estos resultados."
    )


def mostrar_recomendaciones_reporte(reporte):

    st.subheader("Recomendaciones empresariales")

    recomendaciones = reporte[
        "recomendaciones"
    ]

    columnas = st.columns(3)

    for columna, prioridad in zip(
        columnas,
        ["alta", "media", "baja"]
    ):

        cantidad = sum(
            recomendacion["prioridad"] == prioridad
            for recomendacion in recomendaciones
        )

        columna.metric(
            f"Prioridad {prioridad}",
            cantidad
        )

    for indice, recomendacion in enumerate(
        recomendaciones,
        start=1
    ):

        with st.container(border=True):

            st.text(
                f"{indice}. "
                f"{recomendacion['titulo']}"
            )

            prioridad = recomendacion[
                "prioridad"
            ]

            if prioridad == "alta":

                st.error("Prioridad alta")

            elif prioridad == "media":

                st.warning("Prioridad media")

            else:

                st.info("Prioridad baja")

            st.text(
                recomendacion["descripcion"]
            )

            if recomendacion["aspecto"]:

                st.caption(
                    "Aspecto relacionado: "
                    + nombre_aspecto(
                        recomendacion["aspecto"]
                    )
                )

    st.caption(
        "Las recomendaciones se generan mediante "
        "reglas estadísticas y deben interpretarse "
        "como sugerencias orientativas."
    )


def mostrar_opiniones_reporte(reporte):

    st.subheader("Opiniones recientes")

    opiniones = reporte[
        "opiniones_recientes"
    ]

    if opiniones:

        datos = pd.DataFrame(opiniones)

        for campo in [
            "sentimiento_original",
            "sentimiento"
        ]:

            datos[campo] = datos[
                campo
            ].apply(mostrar_sentimiento)

        datos["puntuacion_hibrida"] = datos[
            "puntuacion_hibrida"
        ].apply(
            lambda valor: (
                formatear_porcentaje(valor)
                if pd.notna(valor)
                else "No disponible"
            )
        )

        datos["estado_revision"] = datos[
            "estado_revision"
        ].apply(
            lambda valor: (
                str(valor)
                .replace("_", " ")
                .capitalize()
            )
        )

        datos = datos[[
            "id",
            "negocio",
            "comentario",
            "sentimiento_original",
            "sentimiento",
            "puntuacion_hibrida",
            "estado_revision",
            "fecha_analisis"
        ]]

        datos = datos.rename(columns={
            "id": "ID",
            "negocio": "Negocio",
            "comentario": "Opinión",
            "sentimiento_original": "Original",
            "sentimiento": "Vigente",
            "puntuacion_hibrida": "Puntuación original",
            "estado_revision": "Revisión",
            "fecha_analisis": "Fecha (UTC)"
        })

        st.dataframe(
            datos,
            hide_index=True,
            use_container_width=True
        )

    else:

        st.info(
            "No existen opiniones recientes."
        )

    st.caption(
        "La vista previa muestra hasta 10 opiniones. "
        "Los archivos Excel y CSV incluyen todas "
        "las opiniones del reporte."
    )

    st.divider()

    st.subheader("Alertas")

    if not reporte["alertas"]:

        st.success(
            "No se encontraron alertas "
            "en la selección actual."
        )

    for alerta in reporte["alertas"]:

        with st.container(border=True):

            st.text(
                f"Opinión #{alerta['id']} "
                f"| {alerta['negocio']}"
            )

            st.caption(
                alerta["fecha_analisis"] + " UTC"
            )

            st.text(
                alerta["comentario"]
            )

            if (
                "revision_pendiente"
                in alerta["tipos_alerta"]
            ):

                st.warning(
                    "Revisión humana pendiente"
                )

            if (
                "opinion_negativa"
                in alerta["tipos_alerta"]
            ):

                st.error(
                    "Opinión negativa"
                )

    st.caption(
        "Se muestran hasta 10 alertas priorizadas."
    )


def mostrar_metodologia_reporte(reporte):

    st.subheader("Metodología y limitaciones")

    for indice, limitacion in enumerate(
        reporte["limitaciones"],
        start=1
    ):

        st.write(
            f"{indice}. {limitacion}"
        )


def preparar_archivos(reporte):

    opiniones = obtener_opiniones_reporte(
        reporte
    )

    if len(opiniones) != reporte[
        "resumen"
    ]["total_resenas"]:

        raise ValueError(
            "Los datos cambiaron durante la generación. "
            "Vuelve a generar el reporte."
        )

    return {
        "pdf": exportar_pdf(reporte),
        "xlsx": exportar_excel(
            reporte,
            opiniones
        ),
        "csv": exportar_csv(
            reporte,
            opiniones
        )
    }


def mostrar_descargas(reporte, archivos):

    st.subheader("Descargar reporte")

    st.caption(
        "Los archivos corresponden al reporte "
        "generado y mostrado en pantalla."
    )

    columna1, columna2, columna3 = st.columns(3)

    with columna1:

        st.download_button(
            label="Descargar PDF",
            data=archivos["pdf"],
            file_name=generar_nombre_archivo(
                reporte,
                "pdf"
            ),
            mime="application/pdf",
            use_container_width=True,
            key="descargar_reporte_pdf"
        )

        st.caption(
            "Documento ejecutivo empresarial."
        )

    with columna2:

        st.download_button(
            label="Descargar Excel",
            data=archivos["xlsx"],
            file_name=generar_nombre_archivo(
                reporte,
                "xlsx"
            ),
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
            use_container_width=True,
            key="descargar_reporte_excel"
        )

        st.caption(
            "Estadísticas y opiniones completas."
        )

    with columna3:

        st.download_button(
            label="Descargar CSV",
            data=archivos["csv"],
            file_name=generar_nombre_archivo(
                reporte,
                "csv"
            ),
            mime="text/csv",
            use_container_width=True,
            key="descargar_reporte_csv"
        )

        st.caption(
            "Registros de opiniones para análisis externo."
        )


def mostrar_reportes():

    mostrar_encabezado(
        "Reportes empresariales",
        "Genera informes y recomendaciones "
        "a partir de las opiniones de tus clientes."
    )

    try:

        negocios = obtener_negocios(
            solo_activos=False
        )

    except sqlite3.Error as error:

        st.error(
            f"No fue posible consultar "
            f"los negocios: {error}"
        )

        mostrar_pie_pagina()

        return

    if "reporte_generado" not in st.session_state:

        st.session_state.reporte_generado = None

    filtros = mostrar_configuracion(
        negocios
    )

    if filtros is None:

        mostrar_pie_pagina()

        return

    if st.button(
        "Generar reporte",
        type="primary",
        use_container_width=True,
        key="generar_reporte_empresarial"
    ):

        st.session_state.reporte_generado = None

        try:

            with st.spinner(
                "Generando reporte y archivos..."
            ):

                reporte = generar_reporte(
                    **filtros
                )

                archivos = preparar_archivos(
                    reporte
                )

                st.session_state.reporte_generado = {
                    "reporte": reporte,
                    "archivos": archivos,
                    "filtros": filtros.copy(),
                    "periodo_seleccionado": st.session_state["config_reporte_periodo"]
                }

            st.success(
                "Reporte generado correctamente."
            )

        except Exception as error:

            st.error(
                f"No fue posible generar "
                f"el reporte: {error}"
            )

    resultado = st.session_state.reporte_generado

    if resultado is None:

        st.info(
            "Configura los filtros y presiona "
            "Generar reporte para visualizar "
            "los resultados."
        )

        mostrar_pie_pagina()

        return

    if (
        resultado["filtros"] != filtros
        or resultado.get("periodo_seleccionado", st.session_state["config_reporte_periodo"])
        != st.session_state["config_reporte_periodo"]
    ):

        st.warning(
            "La configuración ha cambiado. "
            "Genera un nuevo reporte para "
            "actualizar los resultados."
        )

        mostrar_pie_pagina()

        return

    reporte = resultado["reporte"]

    archivos = resultado["archivos"]

    st.divider()

    st.subheader(
        reporte["negocio"]
    )

    st.caption(
        "Período: "
        + formatear_periodo(
            reporte["periodo"]
        )
        + " | Generado: "
        + reporte["fecha_generacion"]
        + " UTC"
    )

    mostrar_indicadores_reporte(
        reporte["resumen"]
    )

    mostrar_evaluacion_reporte(
        reporte["evaluacion"]
    )

    st.divider()

    pestanas = st.tabs([
        "Resumen ejecutivo",
        "Estadísticas",
        "Aspectos",
        "Recomendaciones",
        "Opiniones y alertas",
        "Metodología"
    ])

    with pestanas[0]:

        mostrar_resumen_ejecutivo(
            reporte
        )

    with pestanas[1]:

        columna1, columna2 = st.columns(2)

        with columna1:

            mostrar_distribucion_reporte(
                reporte
            )

        with columna2:

            mostrar_evolucion_reporte(
                reporte
            )

        st.divider()

        mostrar_comparacion_reporte(
            reporte
        )

    with pestanas[2]:

        mostrar_aspectos_reporte(
            reporte
        )

    with pestanas[3]:

        mostrar_recomendaciones_reporte(
            reporte
        )

    with pestanas[4]:

        mostrar_opiniones_reporte(
            reporte
        )

    with pestanas[5]:

        mostrar_metodologia_reporte(
            reporte
        )

    st.divider()

    mostrar_descargas(
        reporte,
        archivos
    )

    mostrar_pie_pagina()


if __name__ == "__main__":

    st.set_page_config(
        page_title="Reportes | RESEÑAIA 2.0",
        page_icon="📊",
        layout="wide"
    )

    cargar_estilos()

    mostrar_reportes()
