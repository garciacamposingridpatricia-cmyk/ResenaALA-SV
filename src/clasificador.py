try:
    from .analisis_lexico import analizar_sentimiento
    from .modelo import cargar_modelo, predecir_sentimiento
except ImportError:
    from analisis_lexico import analizar_sentimiento
    from modelo import cargar_modelo, predecir_sentimiento


CATEGORIAS = [
    "positivo",
    "negativo",
    "neutro",
    "mixto"
]


def evaluar_evidencia_lexica(resultado_lexico):
    """
    Evalua la cantidad e intensidad de la evidencia
    encontrada por el motor lexico.
    """

    coincidencias = [
        coincidencia
        for coincidencia in resultado_lexico["coincidencias"]
        if coincidencia["puntuacion"] != 0
    ]

    cantidad = len(coincidencias)

    intensidad = sum(
        abs(coincidencia["puntuacion"])
        for coincidencia in coincidencias
    )

    evidencia = resultado_lexico.get(
        "evidencia_lexica",
        cantidad > 0
    )

    if not evidencia or cantidad == 0:

        nivel = "inexistente"
        peso_ml = 1.0
        peso_lexico = 0.0

    elif cantidad >= 2 and intensidad >= 5:

        nivel = "fuerte"
        peso_ml = 0.50
        peso_lexico = 0.50

    elif intensidad >= 2:

        nivel = "moderada"
        peso_ml = 0.70
        peso_lexico = 0.30

    else:

        nivel = "debil"
        peso_ml = 0.80
        peso_lexico = 0.20

    return {
        "nivel": nivel,
        "cantidad_coincidencias": cantidad,
        "intensidad": round(intensidad, 4),
        "peso_ml": peso_ml,
        "peso_lexico": peso_lexico
    }


def calcular_puntuaciones(
    probabilidades_ml,
    sentimiento_lexico,
    peso_ml,
    peso_lexico
):
    """
    Combina las probabilidades del modelo con
    el voto del motor lexico.
    """

    puntuaciones = {}

    for categoria in CATEGORIAS:

        probabilidad_ml = probabilidades_ml.get(
            categoria,
            0.0
        )

        voto_lexico = (
            1.0
            if sentimiento_lexico == categoria
            else 0.0
        )

        puntuaciones[categoria] = (
            probabilidad_ml * peso_ml
            +
            voto_lexico * peso_lexico
        )

    return puntuaciones


def analizar_comentario(
    comentario,
    sector="general",
    modelo=None
):
    """
    Analiza un comentario mediante un sistema
    hibrido con ponderacion adaptativa.
    """

    if not isinstance(comentario, str):
        raise TypeError(
            "El comentario debe ser una cadena de texto."
        )

    if not comentario.strip():
        raise ValueError(
            "El comentario no puede estar vacio."
        )

    sector = sector.strip().lower()


    resultado_lexico = analizar_sentimiento(
        comentario,
        sector
    )

    sentimiento_lexico = resultado_lexico["sentimiento"]


    resultado_ml = predecir_sentimiento(
        comentario,
        modelo
    )

    sentimiento_ml = resultado_ml["sentimiento"]

    probabilidades_ml = resultado_ml["probabilidades"]


    evidencia = evaluar_evidencia_lexica(
        resultado_lexico
    )

    peso_ml = evidencia["peso_ml"]

    peso_lexico = evidencia["peso_lexico"]


    puntuaciones = calcular_puntuaciones(
        probabilidades_ml,
        sentimiento_lexico,
        peso_ml,
        peso_lexico
    )


    resultados_ordenados = sorted(
        puntuaciones.items(),
        key=lambda elemento: (
            elemento[1],
            probabilidades_ml.get(elemento[0], 0.0)
        ),
        reverse=True
    )

    sentimiento_final = resultados_ordenados[0][0]

    puntuacion_final = resultados_ordenados[0][1]

    segunda_puntuacion = resultados_ordenados[1][1]

    margen = puntuacion_final - segunda_puntuacion


    if peso_lexico == 0:

        acuerdo = None

        metodo = "Machine Learning"

    else:

        acuerdo = sentimiento_lexico == sentimiento_ml

        metodo = (
            f"Hibrido adaptativo "
            f"({peso_ml:.0%} ML + "
            f"{peso_lexico:.0%} lexico)"
        )


    requiere_revision = (
        puntuacion_final < 0.45
        or margen < 0.10
        or acuerdo is False
    )


    return {
        "comentario": comentario,
        "sector": sector,
        "sentimiento": sentimiento_final,

        "confianza": round(puntuacion_final, 4),

        "puntuacion_hibrida": round(
            puntuacion_final, 4
        ),

        "margen_decision": round(margen, 4),

        "requiere_revision": requiere_revision,

        "metodo": metodo,

        "acuerdo_motores": acuerdo,

        "ponderacion": {
            "machine_learning": peso_ml,
            "lexico": peso_lexico
        },

        "analisis_lexico": {
            "sentimiento": sentimiento_lexico,

            "puntuacion": resultado_lexico["puntuacion"],

            "coincidencias": resultado_lexico["coincidencias"],

            "evidencia_lexica": peso_lexico > 0,

            "nivel_evidencia": evidencia["nivel"],

            "cantidad_coincidencias":
                evidencia["cantidad_coincidencias"],

            "intensidad": evidencia["intensidad"]
        },

        "analisis_ml": {
            "sentimiento": sentimiento_ml,

            "probabilidades": probabilidades_ml,

            "confianza": resultado_ml["confianza"]
        },

        "puntuaciones_hibridas": {
            categoria: round(valor, 4)
            for categoria, valor in puntuaciones.items()
        }
    }


if __name__ == "__main__":

    print("=" * 60)
    print("RESEÑAIA 2.0")
    print("CLASIFICADOR HIBRIDO ADAPTATIVO")
    print("=" * 60)

    modelo = cargar_modelo()

    pruebas = [

        (
            "La comida estuvo deliciosa y la atencion fue excelente",
            "restaurante"
        ),

        (
            "El servicio fue horrible y no lo recomiendo",
            "servicios"
        ),

        (
            "El establecimiento abre de lunes a sabado",
            "comercio"
        ),

        (
            "La comida estuvo deliciosa pero el servicio fue lento",
            "restaurante"
        ),

        (
            "La habitacion estaba sucia y el personal fue grosero",
            "hotel"
        ),

        (
            "Me vendieron algo que no funciona",
            "comercio"
        ),

        (
            "Me dejaron esperando y nunca llegaron",
            "servicios"
        ),

        (
            "Esta bien chivo el lugar",
            "general"
        ),

        (
            "No fue bueno ni recomendable",
            "general"
        ),

        (
            "El servicio fue lento",
            "servicios"
        )
    ]

    for numero, (comentario, sector) in enumerate(pruebas, 1):

        resultado = analizar_comentario(
            comentario,
            sector,
            modelo
        )

        print(f"\nPRUEBA {numero}")

        print("Comentario:", resultado["comentario"])

        print("Sector:", resultado["sector"])

        print("\nANALISIS LEXICO")

        lexico = resultado["analisis_lexico"]

        print("Sentimiento:", lexico["sentimiento"])

        print("Puntuacion:", lexico["puntuacion"])

        print("Evidencia:", lexico["nivel_evidencia"])

        print("Coincidencias:", lexico["cantidad_coincidencias"])

        print("Intensidad:", lexico["intensidad"])

        print("\nMACHINE LEARNING")

        print(
            "Sentimiento:",
            resultado["analisis_ml"]["sentimiento"]
        )

        print("\nRESULTADO FINAL")

        print("Sentimiento:", resultado["sentimiento"])

        print("Metodo:", resultado["metodo"])

        print(
            "Puntuacion hibrida:",
            f"{resultado['puntuacion_hibrida']:.2%}"
        )

        print(
            "Margen de decision:",
            f"{resultado['margen_decision']:.2%}"
        )

        print(
            "Acuerdo entre motores:",
            resultado["acuerdo_motores"]
        )

        print(
            "Requiere revision:",
            resultado["requiere_revision"]
        )

        print("\nPUNTUACIONES POR CATEGORIA")

        for categoria, valor in resultado[
            "puntuaciones_hibridas"
        ].items():

            print(f"  {categoria}: {valor:.2%}")

        print("-" * 60)
