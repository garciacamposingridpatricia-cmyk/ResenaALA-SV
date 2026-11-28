from database import obtener_conexion
from procesamiento import normalizar_texto


NEGACIONES = {
    "no", "nunca", "jamas", "tampoco"
}

INTENSIFICADORES = {
    "muy": 1.5,
    "demasiado": 1.7,
    "bastante": 1.3,
    "sumamente": 1.8,
    "poco": 0.7
}


def cargar_vocabulario(sector="general"):
    """
    Obtiene palabras y expresiones desde SQLite.
    Incluye vocabulario general y del sector seleccionado.
    """

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT p.palabra, c.codigo, p.puntuacion
        FROM palabras_clave p
        JOIN categorias c ON p.categoria_id = c.id
        WHERE p.activo = 1
        AND p.sector IN ('general', ?)
    """, (sector,))

    palabras = cursor.fetchall()

    cursor.execute("""
        SELECT e.expresion, c.codigo, e.puntuacion
        FROM expresiones e
        JOIN categorias c ON e.categoria_id = c.id
        WHERE e.activo = 1
        AND e.sector IN ('general', ?)
    """, (sector,))

    expresiones = cursor.fetchall()

    conexion.close()

    return palabras, expresiones


def analizar_expresiones(texto, expresiones):
    """
    Busca primero expresiones completas para evitar
    contar sus palabras individuales dos veces.
    """

    puntuacion = 0
    coincidencias = []
    texto_trabajo = f" {texto} "

    expresiones_ordenadas = sorted(
        expresiones,
        key=lambda x: len(x["expresion"].split()),
        reverse=True
    )

    for expresion in expresiones_ordenadas:

        patron = f" {expresion['expresion']} "

        if patron in texto_trabajo:
            puntuacion += expresion["puntuacion"]
            coincidencias.append({
                "texto": expresion["expresion"],
                "tipo": "expresion",
                "sentimiento": expresion["codigo"],
                "puntuacion": expresion["puntuacion"]
            })

            texto_trabajo = texto_trabajo.replace(
                patron,
                " " * len(patron)
            )

    return puntuacion, coincidencias, texto_trabajo.strip()


def analizar_palabras(texto, palabras):
    """
    Analiza palabras individuales y considera negaciones
    e intensificadores cercanos.
    """

    tokens = texto.split()
    puntuacion = 0
    coincidencias = []

    for i, palabra in enumerate(tokens):

        coincidencia = next(
            (p for p in palabras if p["palabra"] == palabra),
            None
        )

        if not coincidencia:
            continue

        valor = coincidencia["puntuacion"]

        contexto = tokens[max(0, i - 3):i]

        if any(token in NEGACIONES for token in contexto):

            valor *= -1

        if i > 0 and tokens[i - 1] in INTENSIFICADORES:
            valor *= INTENSIFICADORES[tokens[i - 1]]

        puntuacion += valor

        sentimiento = (
            "positivo" if valor > 0
            else "negativo" if valor < 0
            else "neutro"
        )

        coincidencias.append({
            "texto": palabra,
            "tipo": "palabra",
            "sentimiento": sentimiento,
            "puntuacion": round(valor, 2)
        })

    return puntuacion, coincidencias


def clasificar_puntuacion(puntuacion, positivos, negativos):
    """
    Clasifica el comentario según su puntuación.
    """

    if positivos > 0 and negativos > 0:
        return "mixto"

    if puntuacion >= 1.5:
        return "positivo"

    if puntuacion <= -1.5:
        return "negativo"

    return "neutro"


def analizar_sentimiento(comentario, sector="general"):
    """
    Ejecuta el análisis léxico completo.
    """

    texto = normalizar_texto(comentario)

    palabras_db, expresiones_db = cargar_vocabulario(sector)

    palabras = [
        {
            "palabra": fila["palabra"],
            "codigo": fila["codigo"],
            "puntuacion": fila["puntuacion"]
        }
        for fila in palabras_db
    ]

    expresiones = [
        {
            "expresion": fila["expresion"],
            "codigo": fila["codigo"],
            "puntuacion": fila["puntuacion"]
        }
        for fila in expresiones_db
    ]

    puntuacion_exp, coincidencias_exp, texto_restante = (
        analizar_expresiones(texto, expresiones)
    )

    puntuacion_pal, coincidencias_pal = analizar_palabras(
        texto_restante,
        palabras
    )

    puntuacion_total = puntuacion_exp + puntuacion_pal

    coincidencias = coincidencias_exp + coincidencias_pal

    positivos = sum(
        1 for c in coincidencias
        if c["sentimiento"] == "positivo"
    )

    negativos = sum(
        1 for c in coincidencias
        if c["sentimiento"] == "negativo"
    )

    sentimiento = clasificar_puntuacion(
        puntuacion_total,
        positivos,
        negativos
    )

    return {
        "comentario": comentario,
        "normalizado": texto,
        "sentimiento": sentimiento,
        "puntuacion": round(puntuacion_total, 2),
        "coincidencias": coincidencias
    }


if __name__ == "__main__":

    pruebas = [
        "La comida está buena",
        "La comida no está buena",
        "La comida no está nada buena",
        "La comida no está mala",
        "La atención fue horrible",
        "El servicio fue excelente",
        "No me gustó nada",
        "La atención fue buena pero la comida fue horrible"
    ]

    print("===================================")
    print("       RESEÑAIA 2.0")
    print("       MOTOR DE ANALISIS")
    print("===================================")

    for comentario in pruebas:

        resultado = analizar_sentimiento(comentario)

        print("\nComentario:", comentario)
        print("Sentimiento:", resultado["sentimiento"])
        print("Puntuación:", resultado["puntuacion"])
        print("Coincidencias:", resultado["coincidencias"])
        print("-----------------------------------")
