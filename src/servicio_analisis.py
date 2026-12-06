
from functools import lru_cache

try:
    from .negocios import obtener_negocio
    from .modelo import cargar_modelo
    from .clasificador import analizar_comentario
    from .aspectos import analizar_aspectos
    from .procesamiento import normalizar_texto
    from .resenas import guardar_resena, obtener_resena

except ImportError:
    from negocios import obtener_negocio
    from modelo import cargar_modelo
    from clasificador import analizar_comentario
    from aspectos import analizar_aspectos
    from procesamiento import normalizar_texto
    from resenas import guardar_resena, obtener_resena


LONGITUD_MAXIMA = 5000


@lru_cache(maxsize=1)
def obtener_modelo():

    return cargar_modelo()


def recargar_modelo():

    obtener_modelo.cache_clear()

    return obtener_modelo()


def validar_comentario(comentario):

    if not isinstance(comentario, str):

        raise ValueError(
            "El comentario debe ser texto."
        )

    if not comentario.strip():

        raise ValueError(
            "El comentario no puede estar vacio."
        )

    if len(comentario) > LONGITUD_MAXIMA:

        raise ValueError(
            f"El comentario no puede superar "
            f"{LONGITUD_MAXIMA} caracteres."
        )

    normalizado = normalizar_texto(comentario)

    if not normalizado.strip():

        raise ValueError(
            "El comentario no contiene texto "
            "valido para analizar."
        )

    return comentario


def validar_negocio(negocio_id):

    if (
        isinstance(negocio_id, bool)
        or not isinstance(negocio_id, int)
        or negocio_id <= 0
    ):

        raise ValueError(
            "El identificador del negocio no es valido."
        )

    negocio = obtener_negocio(negocio_id)

    if negocio is None:

        raise ValueError(
            "El negocio seleccionado no existe."
        )

    if negocio["activo"] != 1:

        raise ValueError(
            "El negocio seleccionado esta desactivado."
        )

    return negocio


def generar_resumen(
    resultado,
    resultado_aspectos
):

    aspectos = resultado_aspectos["aspectos"]

    distribucion = {
        "positivo": 0,
        "negativo": 0,
        "neutro": 0,
        "mixto": 0
    }

    for aspecto in aspectos:

        sentimiento = aspecto["sentimiento"]

        distribucion[sentimiento] += 1

    return {

        "sentimiento": resultado["sentimiento"],

        "puntuacion_hibrida":
            resultado["puntuacion_hibrida"],

        "puntuacion_porcentual": round(
            resultado["puntuacion_hibrida"] * 100,
            2
        ),

        "margen_decision":
            resultado["margen_decision"],

        "metodo":
            resultado["metodo"],

        "requiere_revision":
            resultado["requiere_revision"],

        "cantidad_aspectos":
            len(aspectos),

        "aspectos_positivos":
            distribucion["positivo"],

        "aspectos_negativos":
            distribucion["negativo"],

        "aspectos_neutros":
            distribucion["neutro"],

        "aspectos_mixtos":
            distribucion["mixto"],

        "cantidad_coincidencias": len(
            resultado["analisis_lexico"][
                "coincidencias"
            ]
        )
    }


def analizar_resena(
    negocio_id,
    comentario,
    modelo=None
):

    comentario = validar_comentario(
        comentario
    )

    negocio = validar_negocio(
        negocio_id
    )

    sector = negocio["sector"]

    if modelo is None:

        modelo = obtener_modelo()

    resultado = analizar_comentario(
        comentario,
        sector,
        modelo
    )

    resultado_aspectos = analizar_aspectos(
        comentario,
        sector
    )

    resumen = generar_resumen(
        resultado,
        resultado_aspectos
    )

    return {

        "guardada": False,

        "resena_id": None,

        "negocio": {

            "id": negocio["id"],

            "nombre": negocio["nombre"],

            "sector": sector
        },

        "comentario": comentario,

        "comentario_normalizado":
            normalizar_texto(comentario),

        "resumen": resumen,

        "analisis_sentimiento": resultado,

        "analisis_aspectos": resultado_aspectos,

        "registro": None
    }


def analizar_y_guardar(
    negocio_id,
    comentario,
    modelo=None
):

    analisis = analizar_resena(
        negocio_id,
        comentario,
        modelo
    )

    resena_id = guardar_resena(
        negocio_id,
        analisis["analisis_sentimiento"],
        analisis["analisis_aspectos"]
    )

    analisis["guardada"] = True

    analisis["resena_id"] = resena_id

    analisis["registro"] = obtener_resena(
        resena_id
    )

    return analisis
