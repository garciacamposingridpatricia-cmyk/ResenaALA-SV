import sys
import sqlite3
from pathlib import Path
from datetime import date, timedelta
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.negocios import obtener_negocios
from src.resenas import obtener_resenas, obtener_resena, revisar_resena, obtener_estadisticas_resenas


SENTIMIENTOS = {"positivo":"Positivo", "negativo":"Negativo", "neutro":"Neutro", "mixto":"Mixto"}
SECTORES = {"general":"General / Otro", "restaurante":"Restaurante", "hotel":"Hotel", "comercio":"Comercio", "inmobiliaria":"Inmobiliaria", "servicios":"Servicios"}
ESTADOS = {"pendiente":"Pendiente", "revisada":"Revisada", "no_requerida":"No requerida", "sin_evaluar":"Sin evaluar"}

def etiqueta(valor, mapa):
    return mapa.get(valor, str(valor).capitalize() if valor else "Sin datos")

def porcentaje(valor):
    return f"{valor * 100:.2f}%" if valor is not None else "Sin datos"

def cargar_registros(**filtros):
    registros = []
    while True:
        lote = obtener_resenas(**filtros, limite=500, desplazamiento=len(registros))
        registros.extend(lote)
        if len(lote) < 500:
            return registros

def fila_tabla(r):
    return {"ID":r["id"], "Negocio":r["negocio"], "Sector":etiqueta(r["sector"], SECTORES),
            "Fecha (UTC)":r["fecha_analisis"], "Opinión":r["comentario"],
            "Sentimiento original":etiqueta(r["sentimiento_original"], SENTIMIENTOS),
            "Sentimiento vigente":etiqueta(r["sentimiento"], SENTIMIENTOS),
            "Puntuación original":porcentaje(r["puntuacion_hibrida"]),
            "Revisión":etiqueta(r["estado_revision"], ESTADOS)}

def proteger_csv(valor):

    if isinstance(valor, str) and (valor.lstrip().startswith(("=", "+", "-", "@")) or valor.startswith(("\t", "\r", "\n"))):
        return "'" + valor
    return valor

from ui.componentes import cargar_estilos, mostrar_pie_pagina


def mostrar_historial():
    st.markdown('<div class="titulo">Historial de opiniones</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitulo">Consulta, organiza y revisa las opiniones analizadas en tus negocios.</div>', unsafe_allow_html=True)
    if "mensaje_revision" in st.session_state:
        st.success(st.session_state.pop("mensaje_revision"))
    try:
        negocios = obtener_negocios(solo_activos=False)
        estadisticas = obtener_estadisticas_resenas()
    except sqlite3.Error as error:
        st.error(f"Error al consultar SQLite: {error}")
        st.stop()

    st.subheader("Estadísticas generales")
    st.caption("Incluye todos los negocios y utiliza el sentimiento vigente después de la revisión humana.")
    for columnas, datos in [(st.columns(4), [("Total de opiniones", estadisticas["total"]), ("Positivas", estadisticas["distribucion"]["positivo"]), ("Negativas", estadisticas["distribucion"]["negativo"]), ("Mixtas", estadisticas["distribucion"]["mixto"])]), (st.columns(4), [("Neutras", estadisticas["distribucion"]["neutro"]), ("Pendientes", estadisticas["pendientes_revision"]), ("Revisadas", estadisticas["revisadas"]), ("Sin clasificar", estadisticas["distribucion"]["sin_clasificar"])])]:
        for col, (nombre, valor) in zip(columnas, datos):
            col.metric(nombre, valor)

    st.divider()
    st.subheader("Buscar y filtrar opiniones")
    mapa_negocios = {n["id"]: n for n in negocios}
    def nombre_negocio(i):
        if i is None:
            return "Todos"
        n = mapa_negocios[i]
        return f"{n['nombre']} (#{i})" + (" — Inactivo" if not n["activo"] else "")

    c1, c2, c3 = st.columns(3)
    negocio_id = c1.selectbox("Negocio", [None] + list(mapa_negocios), format_func=nombre_negocio)
    sentimiento = c2.selectbox("Sentimiento vigente", [None] + list(SENTIMIENTOS), format_func=lambda v: etiqueta(v, SENTIMIENTOS) if v else "Todos")
    sector = c3.selectbox("Sector", [None] + list(SECTORES), format_func=lambda v: etiqueta(v, SECTORES) if v else "Todos")
    c1, c2, c3 = st.columns(3)
    busqueda = c1.text_input("Buscar opinión", placeholder="Palabra, frase o negocio")
    estado = c2.selectbox("Estado de revisión", [None] + list(ESTADOS), format_func=lambda v: etiqueta(v, ESTADOS) if v else "Todos")
    periodo = c3.selectbox("Período (UTC)", [0, 7, 15, 30, -1], format_func=lambda v: "Todos" if v == 0 else "Personalizado" if v == -1 else f"Últimos {v} días")
    inicio = fin = None
    hoy = pd.Timestamp.now(tz="UTC").date()
    if periodo == -1:
        c1, c2 = st.columns(2)
        inicio = c1.date_input("Desde", hoy - timedelta(days=29))
        fin = c2.date_input("Hasta", hoy)
        if inicio > fin:
            st.warning("La fecha inicial no puede ser posterior a la final.")
            st.stop()
    elif periodo:
        inicio, fin = hoy - timedelta(days=periodo-1), hoy
    try:
        registros = cargar_registros(negocio_id=negocio_id, sentimiento=sentimiento, sector=sector, estado_revision=estado, busqueda=busqueda.strip() or None)
    except (sqlite3.Error, ValueError) as error:
        st.error(f"No fue posible consultar las reseñas: {error}")
        st.stop()
    if inicio is not None:
        def dentro_periodo(r):
            fecha = pd.to_datetime(r["fecha_analisis"], errors="coerce", utc=True)
            return not pd.isna(fecha) and inicio <= fecha.date() <= fin
        registros = [r for r in registros if dentro_periodo(r)]

    st.subheader("Registro de opiniones")
    st.caption(f"{len(registros)} registros coinciden con los filtros.")
    if registros:
        cantidad = st.selectbox("Registros por página", [10, 25, 50, 100])
        paginas = (len(registros) + cantidad - 1) // cantidad
        firma = (negocio_id, sentimiento, sector, estado, busqueda, periodo, inicio, fin, cantidad, paginas)
        if st.session_state.get("firma_historial") != firma:
            st.session_state["pagina_historial"] = 1
            st.session_state["firma_historial"] = firma
        pagina = st.number_input("Página", min_value=1, max_value=paginas, step=1, key="pagina_historial")
        visibles = registros[(pagina-1)*cantidad:pagina*cantidad]
        st.dataframe(pd.DataFrame([fila_tabla(r) for r in visibles]), hide_index=True, use_container_width=True)
        st.caption(f"Página {pagina} de {paginas}")
        st.divider()
        st.subheader("Detalle de opinión")
        opciones = {r["id"]:r for r in visibles}
        seleccionado = st.selectbox("Selecciona una opinión", list(opciones), format_func=lambda i: f"#{i} — {opciones[i]['negocio']} — {opciones[i]['comentario'][:70]}")
        try:
            detalle = obtener_resena(seleccionado)
        except (sqlite3.Error, ValueError) as error:
            st.error(f"No se pudo recuperar el detalle: {error}")
            st.stop()
        if detalle is None:
            st.warning("La reseña ya no está disponible.")
            st.stop()
        with st.container(border=True):
            st.text(detalle["negocio"])
            st.caption(f"ID: {seleccionado} · {etiqueta(detalle['sector'], SECTORES)} · {detalle['fecha_analisis']} UTC")
            st.write("**Comentario del cliente**")
            st.text(detalle["comentario"])
            c1, c2, c3 = st.columns(3)
            c1.metric("Predicción original", etiqueta(detalle["sentimiento_original"], SENTIMIENTOS))
            c2.metric("Sentimiento vigente", etiqueta(detalle["sentimiento"], SENTIMIENTOS))
            c3.metric("Puntuación original", porcentaje(detalle["puntuacion_hibrida"]))
            st.caption("La puntuación híbrida corresponde al análisis original; no es una garantía de exactitud ni cambia con la revisión.")
            if detalle["estado_revision"] == "pendiente":
                st.warning("Pendiente de revisión humana.")
            else:
                st.info("Estado: " + etiqueta(detalle["estado_revision"], ESTADOS))
            t1, t2, t3, t4 = st.tabs(["Aspectos", "Coincidencias léxicas", "Motores de análisis", "Revisión humana"])
            with t1:
                aspectos = detalle["aspectos"]
                if aspectos:
                    st.dataframe(pd.DataFrame([{"Aspecto":a["aspecto"].capitalize(), "Sentimiento":etiqueta(a["sentimiento"], SENTIMIENTOS), "Puntuación":a["puntuacion"], "Menciones":a["menciones"], "Expresiones positivas":", ".join(a["expresiones_positivas"]), "Expresiones negativas":", ".join(a["expresiones_negativas"])} for a in aspectos]), hide_index=True, use_container_width=True)
                else:
                    st.info("No hay aspectos almacenados.")
            with t2:
                if detalle["coincidencias"]:
                    st.dataframe(pd.DataFrame([{"Texto":c["texto"], "Tipo":c["tipo"], "Sentimiento":etiqueta(c["sentimiento"], SENTIMIENTOS), "Puntuación":c["puntuacion"]} for c in detalle["coincidencias"]]), hide_index=True, use_container_width=True)
                else:
                    st.info("No hay coincidencias almacenadas.")
                st.write("**Comentario normalizado**")
                st.text(detalle["comentario_normalizado"] or "Sin datos")
            with t3:
                st.write("**Método:**", detalle["metodo"] or "Sin datos")
                c1, c2 = st.columns(2)
                c1.metric("Peso Machine Learning", porcentaje(detalle["peso_ml"]))
                c2.metric("Peso léxico", porcentaje(detalle["peso_lexico"]))
                st.write("**Sentimiento ML:**", etiqueta(detalle["sentimiento_ml"], SENTIMIENTOS))
                st.write("**Sentimiento léxico:**", etiqueta(detalle["sentimiento_lexico"], SENTIMIENTOS))
                st.write("**Margen de decisión:**", porcentaje(detalle["margen_decision"]))
                for campo, titulo in [("probabilidades_ml", "Probabilidades ML"), ("puntuaciones_hibridas", "Puntuaciones híbridas")]:
                    st.markdown(f"**{titulo}**")
                    if not detalle[campo]:
                        st.info("Sin datos almacenados.")
                    for s, valor in detalle[campo].items():
                        st.write(f"{etiqueta(s, SENTIMIENTOS)}: {porcentaje(valor)}")
                        st.progress(max(0.0, min(1.0, float(valor))))
            with t4:
                st.write("Confirma o corrige el sentimiento sin modificar la predicción original.")
                if detalle["estado_revision"] == "revisada":
                    st.write("**Última revisión (UTC):**", detalle["fecha_revision"])
                    st.write("**Observación anterior:**")
                    st.text(detalle["observacion_revision"] or "Sin observación")
                categorias = list(SENTIMIENTOS)
                vigente = detalle["sentimiento"]
                with st.form(f"revision_{seleccionado}"):
                    nuevo = st.selectbox("Sentimiento validado", categorias, index=categorias.index(vigente) if vigente in categorias else None, format_func=lambda s: SENTIMIENTOS[s])
                    observacion = st.text_area("Observación de la revisión", value=detalle["observacion_revision"] or "")
                    guardar = st.form_submit_button("Guardar revisión", type="primary")
                if guardar:
                    if nuevo is None:
                        st.warning("Selecciona un sentimiento.")
                    else:
                        try:
                            revisar_resena(seleccionado, nuevo, observacion)
                        except (sqlite3.Error, ValueError) as error:
                            st.error(f"No se pudo guardar la revisión: {error}")
                        else:
                            st.session_state["mensaje_revision"] = f"Revisión de la reseña #{seleccionado} guardada correctamente."
                            st.rerun()
        st.divider()
        st.subheader("Exportar historial")
        st.write("Descarga todos los registros filtrados, no solo los de la página actual.")
        df = pd.DataFrame([{k:proteger_csv(v) for k,v in fila_tabla(r).items()} for r in registros])
        st.download_button("📥 Descargar historial en CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name="historial_resenas_resenaia.csv", mime="text/csv", type="primary")
    else:
        st.info("No se encontraron opiniones con los filtros seleccionados. Guarda una opinión desde la pantalla de análisis o cambia los filtros.")
    mostrar_pie_pagina()


if __name__ == "__main__":
    st.set_page_config(page_title="RESEÑAIA 2.0", page_icon="📊", layout="wide")
    cargar_estilos()
    mostrar_historial()
