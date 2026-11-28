import re
import unicodedata


def eliminar_acentos(texto):
    """
    Elimina tildes y normaliza caracteres.
    Ejemplo: atención -> atencion
    """
    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caracter
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    return texto


def normalizar_texto(texto):
    """
    Limpia y normaliza un comentario.
    """

    if not isinstance(texto, str):
        return ""

    texto = texto.lower()

    texto = re.sub(r"https?://\S+|www\.\S+", " ", texto)

    texto = re.sub(r"@\w+", " ", texto)

    texto = texto.replace("#", "")

    texto = eliminar_acentos(texto)

    texto = re.sub(r"[^a-z0-9ñ\s]", " ", texto)

    texto = re.sub(r"\s+", " ", texto).strip()

    return texto


def tokenizar(texto):
    """
    Divide un comentario normalizado en palabras.
    """

    texto_normalizado = normalizar_texto(texto)

    if not texto_normalizado:
        return []

    return texto_normalizado.split()


def procesar_comentario(texto):
    """
    Devuelve el texto normalizado y sus palabras.
    """

    texto_normalizado = normalizar_texto(texto)
    palabras = tokenizar(texto_normalizado)

    return {
        "original": texto,
        "normalizado": texto_normalizado,
        "palabras": palabras,
        "cantidad_palabras": len(palabras)
    }


if __name__ == "__main__":

    ejemplos = [
        "¡La atención fue EXCELENTE!",
        "No me gustó la comida.",
        "El servicio fue pésimo y demasiado lento.",
        "Muy buena experiencia. Volvería pronto.",
        "Visita nuestra página: https://ejemplo.com"
    ]

    print("===================================")
    print("       RESEÑAIA 2.0")
    print("       PROCESAMIENTO DE TEXTO")
    print("===================================")

    for ejemplo in ejemplos:

        resultado = procesar_comentario(ejemplo)

        print("\nComentario original:")
        print(resultado["original"])

        print("\nTexto normalizado:")
        print(resultado["normalizado"])

        print("\nPalabras:")
        print(resultado["palabras"])

        print("\nCantidad de palabras:")
        print(resultado["cantidad_palabras"])

        print("-----------------------------------")
