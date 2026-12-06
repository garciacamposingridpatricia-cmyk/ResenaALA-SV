import sqlite3
import pandas as pd
import altair as alt
import streamlit as st

from datetime import datetime, timedelta, timezone

from src.negocios import obtener_negocios
from src.estadisticas import obtener_dashboard

from ui.componentes import (
    mostrar_encabezado,
    mostrar_pie_pagina,
    mostrar_sentimiento,
    mostrar_sector,
    formatear_porcentaje
)


COLORES_SENTIMIENTOS = {
    "Positivo": "#22c55e",
    "Negativo": "#ef4444",
    "Neutro": "#94a3b8",
    "Mixto": "#f59e0b",
    "Sin clasificar": "#64748b"
}


NOMBRES_REVISION = {
    "pendiente": "Pendiente",
    "revisada": "Revisada",
    "no_requerida": "No requerida",
    "sin_evaluar": "Sin evaluar"
}


def mostrar_aspecto(aspecto):

    nombres = {
        "comida": "Comida",
        "atencion": "Atención",
        "servicio": "Servicio",
        "precio": "Precio",
        "limpieza": "Limpieza",
        "calidad": "Calidad",
        "ubicacion": "Ubicación",
        "habitacion": "Habitación",
        "instalaciones": "Instalaciones",
        "comunicacion": "Comunicación",
        "construccion": "Construcción",
        "seguridad": "Seguridad"
    }

    return nombres.get(
        aspecto,
        str(aspecto).capitalize()
    )


def escala_sentimientos():

    return alt.Scale(
        domain=list(COLORES_SENTIMIENTOS.keys()),
        range=list(COLORES_SENTIMIENTOS.values())
    )


def mostrar_filtros(negocios):

    st.subheader("Filtros del dashboard")

    mapa_negocios = {
        negocio["id"]: negocio
        for negocio in negocios
    }

    def nombre_negocio(negocio_id):

        if negocio_id is None:
            return "Todos los negocios"

        negocio = mapa_negocios[negocio_id]

        estado = (
            ""
            if negocio["activo"]
            else " (Inactivo)"
        )

        return (
            f"{negocio['nombre']}"
            f" | ID {negocio_id}{estado}"
        )

    col1, col2, col3 = st.columns(3)

    with col1:

        negocio_id = st.selectbox(
            "Negocio",
            options=[None] + list(mapa_negocios.keys()),
            format_func=nombre_negocio,
            key="dashboard_negocio"
        )

    with col2:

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
            key="dashboard_periodo"
        )

    with col3:

        agrupacion = st.selectbox(
            "Agrupar evolución por",
            ["dia", "mes"],
            format_func=lambda valor: (
                "Día" if valor == "dia" else "Mes"
            ),
            key="dashboard_agrupacion"
        )

    hoy = datetime.now(timezone.utc).date()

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

        col1, col2 = st.columns(2)

        with col1:

            fecha_inicio = st.date_input(
                "Fecha inicial",
                value=hoy - timedelta(days=29),
                key="dashboard_fecha_inicio"
            )

        with col2:

            fecha_fin = st.date_input(
                "Fecha final",
                value=hoy,
                key="dashboard_fecha_fin"
            )

        if fecha_inicio > fecha_fin:

            st.error(
                "La fecha inicial no puede ser "
                "posterior a la fecha final."
            )

            return None

    st.caption(
        "Las fechas de análisis se consultan en UTC."
    )

    return {
        "negocio_id": negocio_id,
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "agrupacion": agrupacion
    }


def mostrar_indicadores(resumen):

    st.subheader("Resumen general")

    columnas = st.columns(4)

    columnas[0].metric(
        "Negocios registrados",
        resumen["total_negocios"]
    )

    columnas[1].metric(
        "Negocios activos",
        resumen["negocios_activos"]
    )

    columnas[2].metric(
        "Opiniones analizadas",
        resumen["total_resenas"]
    )

    columnas[3].metric(
        "Pendientes de revisión",
        resumen["pendientes_revision"]
    )

    columnas = st.columns(4)

    categorias = [
        ("Positivas", "positivas"),
        ("Negativas", "negativas"),
        ("Neutras", "neutras"),
        ("Mixtas", "mixtas")
    ]

    for columna, (titulo, clave) in zip(
        columnas,
        categorias
    ):

        cantidad = resumen[clave]

        porcentaje = resumen[
            f"porcentaje_{clave}"
        ]

        with columna:

            st.metric(titulo, cantidad)

            if resumen["total_resenas"]:

                st.caption(
                    f"{porcentaje:.2f}% del total"
                )

            else:

                st.caption("Sin opiniones")

    columnas = st.columns(4)

    columnas[0].metric(
        "Negocios inactivos",
        resumen["negocios_inactivos"]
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
        "La puntuación híbrida media corresponde "
        "a las predicciones originales y no "
        "representa la precisión del modelo. "
        "Los indicadores de negocios no dependen "
        "del período seleccionado."
    )


def mostrar_distribucion(distribucion):

    st.subheader("Distribución de sentimientos")

    datos = pd.DataFrame(distribucion)

    if datos.empty or datos["cantidad"].sum() == 0:

        st.info(
            "No existen opiniones para mostrar."
        )

        return

    datos["Sentimiento"] = datos[
        "sentimiento"
    ].apply(mostrar_sentimiento)

    datos = datos[datos["cantidad"] > 0]

    grafico = alt.Chart(datos).mark_arc(
        innerRadius=65,
        outerRadius=110
    ).encode(

        theta=alt.Theta(
            "cantidad:Q"
        ),

        color=alt.Color(
            "Sentimiento:N",
            scale=escala_sentimientos(),
            legend=alt.Legend(
                orient="bottom",
                title=None
            )
        ),

        tooltip=[
            alt.Tooltip("Sentimiento:N"),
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

    ).properties(height=300)

    st.altair_chart(
        grafico,
        use_container_width=True
    )

    tabla = datos[
        ["Sentimiento", "cantidad", "porcentaje"]
    ].rename(columns={
        "cantidad": "Opiniones",
        "porcentaje": "Porcentaje (%)"
    })

    st.dataframe(
        tabla,
        hide_index=True,
        use_container_width=True
    )


def mostrar_evolucion(evolucion, agrupacion):

    st.subheader("Evolución de opiniones")

    if not evolucion:

        st.info(
            "No hay datos disponibles "
            "para el período seleccionado."
        )

        return

    datos = pd.DataFrame(evolucion)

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

    datos["Sentimiento"] = datos[
        "sentimiento"
    ].apply(mostrar_sentimiento)

    formato = (
        "%Y-%m-%d"
        if agrupacion == "dia"
        else "%Y-%m"
    )

    datos["Fecha"] = pd.to_datetime(
        datos["periodo"],
        format=formato,
        errors="coerce"
    )

    datos = datos.dropna(subset=["Fecha"])

    grafico = alt.Chart(datos).mark_line(
        point=True,
        strokeWidth=2.5
    ).encode(

        x=alt.X(
            "Fecha:T",
            title="Período",
            axis=alt.Axis(
                format=(
                    "%d/%m/%Y"
                    if agrupacion == "dia"
                    else "%m/%Y"
                )
            )
        ),

        y=alt.Y(
            "cantidad:Q",
            title="Opiniones",
            axis=alt.Axis(tickMinStep=1)
        ),

        color=alt.Color(
            "Sentimiento:N",
            scale=escala_sentimientos(),
            legend=alt.Legend(
                orient="bottom",
                title=None
            )
        ),

        tooltip=[
            alt.Tooltip(
                "periodo:N",
                title="Período"
            ),
            alt.Tooltip("Sentimiento:N"),
            alt.Tooltip(
                "cantidad:Q",
                title="Opiniones"
            )
        ]

    ).properties(height=300)

    st.altair_chart(
        grafico,
        use_container_width=True
    )

    st.caption(
        "Se muestran los períodos que contienen "
        "opiniones registradas."
    )


def mostrar_comparacion(comparacion):

    st.subheader("Comparación entre negocios")

    if not comparacion:

        st.info("No hay negocios registrados.")

        return

    datos = pd.DataFrame(comparacion)

    datos["Negocio"] = datos.apply(
        lambda fila: (
            f"{fila['negocio']} "
            f"(#{fila['negocio_id']})"
        ),
        axis=1
    )

    datos["Sector"] = datos[
        "sector"
    ].apply(mostrar_sector)

    datos["Estado"] = datos["activo"].apply(
        lambda valor: (
            "Activo" if valor else "Inactivo"
        )
    )

    datos["sin_clasificar"] = (
        datos["total"]
        - datos[
            [
                "positivas",
                "negativas",
                "neutras",
                "mixtas"
            ]
        ].sum(axis=1)
    )

    grafico_datos = datos.melt(
        id_vars=["Negocio"],
        value_vars=[
            "positivas",
            "negativas",
            "neutras",
            "mixtas",
            "sin_clasificar"
        ],
        var_name="sentimiento",
        value_name="cantidad"
    )

    equivalencias = {
        "positivas": "Positivo",
        "negativas": "Negativo",
        "neutras": "Neutro",
        "mixtas": "Mixto",
        "sin_clasificar": "Sin clasificar"
    }

    grafico_datos["Sentimiento"] = (
        grafico_datos["sentimiento"].map(
            equivalencias
        )
    )

    if datos["total"].sum() > 0:

        grafico = alt.Chart(
            grafico_datos
        ).mark_bar(
            cornerRadiusEnd=3
        ).encode(

            y=alt.Y(
                "Negocio:N",
                title=None,
                sort="-x"
            ),

            x=alt.X(
                "cantidad:Q",
                title="Cantidad de opiniones",
                stack="zero"
            ),

            color=alt.Color(
                "Sentimiento:N",
                scale=escala_sentimientos(),
                legend=alt.Legend(
                    orient="bottom",
                    title=None
                )
            ),

            tooltip=[
                alt.Tooltip("Negocio:N"),
                alt.Tooltip("Sentimiento:N"),
                alt.Tooltip(
                    "cantidad:Q",
                    title="Opiniones"
                )
            ]

        ).properties(
            height=max(180, len(datos) * 45)
        )

        st.altair_chart(
            grafico,
            use_container_width=True
        )

    else:

        st.info(
            "Los negocios todavía no tienen "
            "opiniones en este período."
        )

    tabla = datos[[
        "Negocio",
        "Sector",
        "Estado",
        "total",
        "positivas",
        "negativas",
        "neutras",
        "mixtas",
        "sin_clasificar",
        "porcentaje_positivo",
        "pendientes_revision"
    ]].rename(columns={
        "total": "Opiniones",
        "positivas": "Positivas",
        "negativas": "Negativas",
        "neutras": "Neutras",
        "mixtas": "Mixtas",
        "sin_clasificar": "Sin clasificar",
        "porcentaje_positivo": "Positivas (%)",
        "pendientes_revision": "Pendientes"
    })

    tabla.loc[
        tabla["Opiniones"] == 0,
        "Positivas (%)"
    ] = None

    st.dataframe(
        tabla,
        hide_index=True,
        use_container_width=True
    )


def mostrar_ranking_aspectos(
    aspectos,
    tipo
):

    es_positivo = tipo == "positivo"

    titulo = (
        "Principales fortalezas"
        if es_positivo
        else "Aspectos que necesitan atención"
    )

    st.subheader(titulo)

    if not aspectos:

        st.info(
            "No se han identificado "
            "aspectos positivos."
            if es_positivo
            else
            "No se han identificado "
            "aspectos negativos."
        )

        return

    datos = pd.DataFrame(aspectos[:5])

    datos["Aspecto"] = datos[
        "aspecto"
    ].apply(mostrar_aspecto)

    campo = (
        "positivas"
        if es_positivo
        else "negativas"
    )

    campo_porcentaje = (
        "porcentaje_positivo"
        if es_positivo
        else "porcentaje_negativo"
    )

    color = (
        "#22c55e"
        if es_positivo
        else "#ef4444"
    )

    grafico = alt.Chart(datos).mark_bar(
        color=color,
        cornerRadiusEnd=4
    ).encode(

        y=alt.Y(
            "Aspecto:N",
            sort="-x",
            title=None
        ),

        x=alt.X(
            f"{campo}:Q",
            title="Opiniones",
            axis=alt.Axis(tickMinStep=1)
        ),

        tooltip=[
            alt.Tooltip("Aspecto:N"),
            alt.Tooltip(
                f"{campo}:Q",
                title="Opiniones"
            ),
            alt.Tooltip(
                "total:Q",
                title="Total del aspecto"
            ),
            alt.Tooltip(
                f"{campo_porcentaje}:Q",
                title="Porcentaje",
                format=".2f"
            )
        ]

    ).properties(height=240)

    st.altair_chart(
        grafico,
        use_container_width=True
    )


def mostrar_tabla_aspectos(aspectos):

    if not aspectos:
        return

    with st.expander(
        "Ver estadísticas completas por aspecto"
    ):

        datos = pd.DataFrame(aspectos)

        datos["aspecto"] = datos[
            "aspecto"
        ].apply(mostrar_aspecto)

        tabla = datos[[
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
        ]].rename(columns={
            "aspecto": "Aspecto",
            "total": "Opiniones",
            "menciones": "Menciones",
            "positivas": "Positivas",
            "negativas": "Negativas",
            "neutras": "Neutras",
            "mixtas": "Mixtas",
            "porcentaje_positivo": "Positivas (%)",
            "porcentaje_negativo": "Negativas (%)",
            "puntuacion_promedio": "Puntuación media"
        })

        st.dataframe(
            tabla,
            hide_index=True,
            use_container_width=True
        )


def mostrar_opiniones_recientes(opiniones):

    st.subheader("Opiniones recientes")

    if not opiniones:

        st.info(
            "No hay opiniones recientes "
            "para mostrar."
        )

        return

    filas = []

    for opinion in opiniones:

        filas.append({
            "ID": opinion["id"],
            "Negocio": opinion["negocio"],
            "Opinión": opinion["comentario"],
            "Original": mostrar_sentimiento(
                opinion["sentimiento_original"]
            ),
            "Vigente": mostrar_sentimiento(
                opinion["sentimiento"]
            ),
            "Puntuación original": (
                formatear_porcentaje(
                    opinion["puntuacion_hibrida"]
                )
            ),
            "Revisión": NOMBRES_REVISION.get(
                opinion["estado_revision"],
                "Sin evaluar"
            ),
            "Fecha (UTC)": opinion["fecha_analisis"]
        })

    st.dataframe(
        pd.DataFrame(filas),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Se muestran hasta las 10 opiniones "
        "más recientes del período seleccionado."
    )


def mostrar_alertas(alertas, resumen):

    st.subheader("Alertas y seguimiento")

    col1, col2 = st.columns(2)

    with col1:

        pendientes = resumen[
            "pendientes_revision"
        ]

        if pendientes:

            st.warning(
                f"{pendientes} opiniones "
                "pendientes de revisión humana."
            )

        else:

            st.success(
                "No hay revisiones pendientes."
            )

    with col2:

        negativas = resumen["negativas"]

        if negativas:

            st.error(
                f"{negativas} opiniones "
                "negativas registradas."
            )

        else:

            st.info(
                "No hay opiniones negativas "
                "en la selección actual."
            )

    if not alertas:

        st.info(
            "No existen alertas que mostrar."
        )

        return

    for alerta in alertas:

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.text(
                    f"#{alerta['id']} | "
                    f"{alerta['negocio']}"
                )

            with col2:

                st.caption(
                    alerta["fecha_analisis"]
                )

            st.text(alerta["comentario"])

            tipos = alerta["tipos_alerta"]

            if "revision_pendiente" in tipos:

                st.warning(
                    "Revisión humana pendiente"
                )

            if "opinion_negativa" in tipos:

                st.error("Opinión negativa")

    st.caption(
        "Se muestran hasta 10 alertas, "
        "priorizando las revisiones pendientes."
    )


def mostrar_dashboard():

    mostrar_encabezado(
        "Dashboard",
        "Panel de inteligencia y análisis "
        "de opiniones empresariales."
    )

    try:

        negocios = obtener_negocios(
            solo_activos=False
        )

        filtros = mostrar_filtros(negocios)

        if filtros is None:

            mostrar_pie_pagina()

            return

        datos = obtener_dashboard(**filtros)

    except (sqlite3.Error, ValueError) as error:

        st.error(
            f"No fue posible cargar "
            f"el dashboard: {error}"
        )

        return

    st.divider()

    resumen = datos["resumen"]

    mostrar_indicadores(resumen)

    if resumen["total_resenas"] == 0:

        st.info(
            "No existen opiniones en la selección "
            "actual. Los indicadores de sentimientos "
            "se actualizarán cuando existan datos."
        )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        mostrar_distribucion(
            datos["distribucion"]
        )

    with col2:

        mostrar_evolucion(
            datos["evolucion"],
            filtros["agrupacion"]
        )

    st.divider()

    mostrar_comparacion(
        datos["comparacion"]
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        mostrar_ranking_aspectos(
            datos["fortalezas"],
            "positivo"
        )

    with col2:

        mostrar_ranking_aspectos(
            datos["debilidades"],
            "negativo"
        )

    mostrar_tabla_aspectos(
        datos["aspectos"]
    )

    st.caption(
        "Las estadísticas por aspectos corresponden "
        "al análisis automático original. "
        "Una corrección del sentimiento general "
        "no modifica los aspectos individuales."
    )

    st.divider()

    mostrar_alertas(
        datos["alertas"],
        resumen
    )

    st.divider()

    mostrar_opiniones_recientes(
        datos["opiniones_recientes"]
    )

    mostrar_pie_pagina()
