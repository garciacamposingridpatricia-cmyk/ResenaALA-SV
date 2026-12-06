import sys
import sqlite3
from pathlib import Path

import streamlit as st
import pandas as pd



BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))



from src.negocios import obtener_negocios

from src.servicio_analisis import (
    analizar_resena,
    analizar_y_guardar,
    LONGITUD_MAXIMA
)







NOMBRES_SECTORES = {
    "general": "General / Otro",
    "restaurante": "Restaurante",
    "comercio": "Comercio",
    "hotel": "Hotel",
    "inmobiliaria": "Inmobiliaria",
    "servicios": "Servicios"
}


NOMBRES_SENTIMIENTOS = {
    "positivo": "Positivo",
    "negativo": "Negativo",
    "neutro": "Neutro",
    "mixto": "Mixto"
}


NOMBRES_ASPECTOS = {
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


NIVELES_EVIDENCIA = {
    "inexistente": "Inexistente",
    "debil": "Débil",
    "moderada": "Moderada",
    "fuerte": "Fuerte"
}


COLORES_SENTIMIENTOS = {
    "Positivo": "#16a34a",
    "Negativo": "#ef4444",
    "Neutro": "#64748b",
    "Mixto": "#f59e0b"
}



def mostrar_sector(sector):

    return NOMBRES_SECTORES.get(
        sector,
        sector.capitalize()
    )


def mostrar_sentimiento(sentimiento):

    return NOMBRES_SENTIMIENTOS.get(
        sentimiento,
        sentimiento.capitalize()
    )


def mostrar_aspecto(aspecto):

    return NOMBRES_ASPECTOS.get(
        aspecto,
        aspecto.capitalize()
    )


def mostrar_alerta_sentimiento(sentimiento):

    mensaje = (
        "Sentimiento general: "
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

from ui.componentes import cargar_estilos, mostrar_pie_pagina


def mostrar_analisis():
    st.markdown(
        '<div class="titulo">Análisis de opiniones</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="subtitulo">
            Analiza las opiniones de tus clientes y
            descubre qué aspectos de tu negocio
            necesitan atención.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")



    try:

        negocios = obtener_negocios(
            solo_activos=True
        )

    except sqlite3.Error as error:

        st.error(
            f"No fue posible consultar los negocios: "
            f"{error}"
        )

        st.stop()



    st.markdown("### Nueva opinión")

    if not negocios:

        st.warning(
            "No hay negocios activos registrados. "
            "Registra o reactiva un negocio desde "
            "la pantalla de gestión de negocios."
        )

    else:

        opciones_negocios = {
            negocio["id"]: negocio
            for negocio in negocios
        }

        col1, col2 = st.columns(2)

        with col1:

            negocio_id = st.selectbox(
                "Seleccionar negocio",
                list(opciones_negocios.keys()),
                format_func=lambda identificador: (
                    opciones_negocios[identificador]["nombre"]
                    + f" (ID: {identificador})"
                )
            )

        negocio_seleccionado = opciones_negocios[
            negocio_id
        ]

        with col2:

            st.text_input(
                "Sector del negocio",
                value=mostrar_sector(
                    negocio_seleccionado["sector"]
                ),
                disabled=True
            )

        st.caption(
            "El sector se obtiene automáticamente "
            "del negocio seleccionado."
        )

        comentario = st.text_area(
            "Escribe la opinión del cliente",
            placeholder=(
                "Ejemplo: La comida estuvo deliciosa, "
                "pero el servicio fue lento..."
            ),
            height=160,
            max_chars=LONGITUD_MAXIMA
        )

        st.caption(
            f"{len(comentario)} / "
            f"{LONGITUD_MAXIMA} caracteres"
        )

        col_boton1, col_boton2, col_espacio = (
            st.columns([1, 1, 2])
        )

        with col_boton1:

            analizar = st.button(
                "Analizar opinión",
                use_container_width=True
            )

        with col_boton2:

            analizar_guardar = st.button(
                "Analizar y guardar",
                type="primary",
                use_container_width=True
            )



        if analizar or analizar_guardar:

            st.session_state.pop(
                "resultado_analisis_real",
                None
            )

            try:

                with st.spinner(
                    "Analizando opinión del cliente..."
                ):

                    if analizar_guardar:

                        resultado = analizar_y_guardar(
                            negocio_id,
                            comentario
                        )

                    else:

                        resultado = analizar_resena(
                            negocio_id,
                            comentario
                        )

                st.session_state[
                    "resultado_analisis_real"
                ] = resultado

            except ValueError as error:

                st.warning(str(error))

            except FileNotFoundError:

                st.error(
                    "No se encontró el modelo entrenado. "
                    "Comprueba la carpeta models."
                )

            except sqlite3.Error as error:

                st.error(
                    f"Error de base de datos: {error}"
                )

            except Exception as error:

                st.error(
                    f"No fue posible completar "
                    f"el análisis: {error}"
                )



    if "resultado_analisis_real" in st.session_state:

        resultado = st.session_state[
            "resultado_analisis_real"
        ]

        resumen = resultado["resumen"]

        analisis = resultado[
            "analisis_sentimiento"
        ]

        analisis_lexico = analisis[
            "analisis_lexico"
        ]

        analisis_ml = analisis[
            "analisis_ml"
        ]

        aspectos = resultado[
            "analisis_aspectos"
        ]["aspectos"]

        ponderacion = analisis[
            "ponderacion"
        ]


        st.divider()

        st.markdown("## Resultado del análisis")

        st.caption(
            f"Negocio: {resultado['negocio']['nombre']} "
            f"· Sector: "
            f"{mostrar_sector(resultado['negocio']['sector'])}"
        )




        if resultado["guardada"]:

            st.success(
                "Opinión almacenada correctamente. "
                f"ID de reseña: {resultado['resena_id']}"
            )

        else:

            st.info(
                "Análisis de consulta. "
                "Esta opinión no ha sido almacenada."
            )



        mostrar_alerta_sentimiento(
            resumen["sentimiento"]
        )



        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Sentimiento",
                mostrar_sentimiento(
                    resumen["sentimiento"]
                )
            )

        with col2:

            st.metric(
                "Puntuación híbrida",
                f"{resumen['puntuacion_porcentual']:.2f}%"
            )

        with col3:

            st.metric(
                "Aspectos identificados",
                resumen["cantidad_aspectos"]
            )

        with col4:

            st.metric(
                "Coincidencias léxicas",
                resumen["cantidad_coincidencias"]
            )

        st.caption(
            "La puntuación híbrida representa el "
            "resultado combinado de ambos motores. "
            "No garantiza el porcentaje de exactitud "
            "de la clasificación."
        )



        if resumen["requiere_revision"]:

            st.warning(
                "Esta opinión requiere revisión humana "
                "debido a la incertidumbre o desacuerdo "
                "detectado durante el análisis."
            )

        else:

            st.success(
                "El clasificador no detectó necesidad "
                "de revisión humana."
            )



        st.markdown("### Opinión analizada")

        with st.container(border=True):

            st.text(
                resultado["comentario"]
            )



        tab1, tab2, tab3, tab4 = st.tabs([

            "📊 Análisis general",

            "🔍 Análisis por aspectos",

            "🤖 Motores de análisis",

            "📝 Coincidencias léxicas"

        ])



        with tab1:

            st.markdown(
                "### Distribución de puntuaciones híbridas"
            )

            puntuaciones = analisis[
                "puntuaciones_hibridas"
            ]

            for sentimiento, puntuacion in (
                puntuaciones.items()
            ):

                st.write(
                    f"**{mostrar_sentimiento(sentimiento)}:** "
                    f"{puntuacion * 100:.2f}%"
                )

                st.progress(
                    max(0.0, min(1.0, float(puntuacion)))
                )

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Margen de decisión",
                    f"{resumen['margen_decision'] * 100:.2f}%"
                )

            with col2:

                acuerdo = analisis[
                    "acuerdo_motores"
                ]

                if acuerdo is None:

                    estado_acuerdo = "No aplica"

                elif acuerdo:

                    estado_acuerdo = "Sí"

                else:

                    estado_acuerdo = "No"

                st.metric(
                    "Acuerdo entre motores",
                    estado_acuerdo
                )

            st.write(
                "**Método utilizado:**",
                resumen["metodo"]
            )

            st.caption(
                "El margen de decisión representa "
                "la diferencia entre las dos "
                "puntuaciones híbridas más altas."
            )



        with tab2:

            st.markdown(
                "### Aspectos identificados"
            )

            if aspectos:

                c1, c2, c3, c4 = st.columns(4)

                with c1:

                    st.metric(
                        "Positivos",
                        resumen["aspectos_positivos"]
                    )

                with c2:

                    st.metric(
                        "Negativos",
                        resumen["aspectos_negativos"]
                    )

                with c3:

                    st.metric(
                        "Neutros",
                        resumen["aspectos_neutros"]
                    )

                with c4:

                    st.metric(
                        "Mixtos",
                        resumen["aspectos_mixtos"]
                    )


                datos_aspectos = [

                    {
                        "Aspecto": mostrar_aspecto(
                            aspecto["aspecto"]
                        ),

                        "Sentimiento": mostrar_sentimiento(
                            aspecto["sentimiento"]
                        ),

                        "Puntuación": aspecto[
                            "puntuacion"
                        ],

                        "Menciones": aspecto[
                            "menciones"
                        ],

                        "Expresiones positivas": (
                            ", ".join(
                                aspecto[
                                    "expresiones_positivas"
                                ]
                            ) or "—"
                        ),

                        "Expresiones negativas": (
                            ", ".join(
                                aspecto[
                                    "expresiones_negativas"
                                ]
                            ) or "—"
                        )
                    }

                    for aspecto in aspectos
                ]

                df_aspectos = pd.DataFrame(
                    datos_aspectos
                )

                st.dataframe(
                    df_aspectos,
                    use_container_width=True,
                    hide_index=True
                )



                st.markdown(
                    "### Distribución de sentimientos"
                )

                df_distribucion = pd.DataFrame({

                    "Sentimiento": [
                        "Positivo",
                        "Negativo",
                        "Neutro",
                        "Mixto"
                    ],

                    "Cantidad": [
                        resumen["aspectos_positivos"],
                        resumen["aspectos_negativos"],
                        resumen["aspectos_neutros"],
                        resumen["aspectos_mixtos"]
                    ]

                })

                st.bar_chart(
                    df_distribucion,
                    x="Sentimiento",
                    y="Cantidad",
                    color="#3b82f6"
                )



                st.markdown(
                    "### Detalle de cada aspecto"
                )

                for aspecto in aspectos:

                    nombre = mostrar_aspecto(
                        aspecto["aspecto"]
                    )

                    sentimiento = mostrar_sentimiento(
                        aspecto["sentimiento"]
                    )

                    with st.expander(
                        f"{nombre} — {sentimiento}"
                    ):

                        st.write(
                            "**Puntuación:**",
                            aspecto["puntuacion"]
                        )

                        st.write(
                            "**Menciones:**",
                            aspecto["menciones"]
                        )

                        st.write(
                            "**Expresiones positivas:**",
                            ", ".join(
                                aspecto[
                                    "expresiones_positivas"
                                ]
                            ) or "Ninguna"
                        )

                        st.write(
                            "**Expresiones negativas:**",
                            ", ".join(
                                aspecto[
                                    "expresiones_negativas"
                                ]
                            ) or "Ninguna"
                        )

            else:

                st.info(
                    "No se identificaron aspectos "
                    "específicos en esta opinión."
                )



        with tab3:

            st.markdown(
                "### Ponderación de los motores"
            )

            peso_ml = ponderacion[
                "machine_learning"
            ]

            peso_lexico = ponderacion[
                "lexico"
            ]

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Machine Learning",
                    f"{peso_ml * 100:.0f}%"
                )

                st.progress(
                    float(peso_ml)
                )

            with col2:

                st.metric(
                    "Motor léxico",
                    f"{peso_lexico * 100:.0f}%"
                )

                st.progress(
                    float(peso_lexico)
                )

            st.caption(
                "La ponderación cambia automáticamente "
                "según la evidencia léxica encontrada."
            )

            st.divider()


            col_ml, col_lexico = st.columns(2)

            with col_ml:

                with st.container(border=True):

                    st.markdown(
                        "#### 🤖 Machine Learning"
                    )

                    st.write(
                        "**Sentimiento detectado:**",
                        mostrar_sentimiento(
                            analisis_ml["sentimiento"]
                        )
                    )

                    st.metric(
                        "Probabilidad máxima ML",
                        f"{analisis_ml['confianza'] * 100:.2f}%"
                    )

                    st.markdown(
                        "**Probabilidades por categoría**"
                    )

                    for sentimiento, probabilidad in (
                        analisis_ml[
                            "probabilidades"
                        ].items()
                    ):

                        st.write(
                            f"{mostrar_sentimiento(sentimiento)}: "
                            f"{probabilidad * 100:.2f}%"
                        )

                        st.progress(
                            max(
                                0.0,
                                min(1.0, float(probabilidad))
                            )
                        )



            with col_lexico:

                with st.container(border=True):

                    st.markdown(
                        "#### 📖 Motor léxico"
                    )

                    st.write(
                        "**Sentimiento detectado:**",
                        mostrar_sentimiento(
                            analisis_lexico["sentimiento"]
                        )
                    )

                    st.metric(
                        "Puntuación léxica",
                        f"{analisis_lexico['puntuacion']:.2f}"
                    )

                    nivel = analisis_lexico[
                        "nivel_evidencia"
                    ]

                    st.write(
                        "**Nivel de evidencia:**",
                        NIVELES_EVIDENCIA.get(
                            nivel,
                            nivel
                        )
                    )

                    st.write(
                        "**Coincidencias con puntuación:**",
                        analisis_lexico[
                            "cantidad_coincidencias"
                        ]
                    )

                    st.write(
                        "**Intensidad léxica:**",
                        analisis_lexico[
                            "intensidad"
                        ]
                    )

                    if not analisis_lexico[
                        "evidencia_lexica"
                    ]:

                        st.info(
                            "No existe evidencia léxica "
                            "suficiente. El resultado "
                            "depende de Machine Learning."
                        )



        with tab4:

            st.markdown(
                "### Palabras y expresiones identificadas"
            )

            coincidencias = analisis_lexico[
                "coincidencias"
            ]

            if coincidencias:

                datos_coincidencias = [

                    {
                        "Texto": coincidencia["texto"],

                        "Tipo": (
                            "Palabra"
                            if coincidencia["tipo"] == "palabra"
                            else "Expresión"
                        ),

                        "Sentimiento": mostrar_sentimiento(
                            coincidencia["sentimiento"]
                        ),

                        "Puntuación": coincidencia[
                            "puntuacion"
                        ]
                    }

                    for coincidencia in coincidencias
                ]

                df_coincidencias = pd.DataFrame(
                    datos_coincidencias
                )

                st.dataframe(
                    df_coincidencias,
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Las puntuaciones consideran las "
                    "reglas de negación e intensificación "
                    "aplicadas por el motor léxico."
                )

            else:

                st.info(
                    "No se encontraron coincidencias "
                    "en el vocabulario léxico."
                )

            st.divider()

            st.markdown(
                "### Procesamiento del comentario"
            )

            st.write(
                "**Comentario normalizado:**"
            )

            st.code(
                resultado["comentario_normalizado"],
                language="text"
            )
    mostrar_pie_pagina()


if __name__ == "__main__":
    st.set_page_config(page_title="RESEÑAIA 2.0", page_icon="📊", layout="wide")
    cargar_estilos()
    mostrar_analisis()
