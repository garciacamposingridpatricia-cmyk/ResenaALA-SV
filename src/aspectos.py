import re

try:
    from .procesamiento import normalizar_texto
except ImportError:
    from procesamiento import normalizar_texto


ASPECTOS = {
    "comida": [
        "comida", "alimento", "alimentos",
        "platillo", "platillos", "menu",
        "sabor", "bebida", "bebidas"
    ],

    "atencion": [
        "atencion", "personal", "empleados",
        "trabajadores", "amabilidad"
    ],

    "servicio": [
        "servicio", "servicios", "rapidez",
        "entrega", "entregas", "demora"
    ],

    "precio": [
        "precio", "precios", "costo",
        "costos", "tarifa", "tarifas"
    ],

    "limpieza": [
        "limpieza", "higiene"
    ],

    "calidad": [
        "calidad", "producto", "productos",
        "material", "materiales"
    ],

    "ubicacion": [
        "ubicacion", "localizacion",
        "zona", "acceso"
    ],

    "habitacion": [
        "habitacion", "habitaciones",
        "cuarto", "cuartos", "cama", "camas"
    ],

    "instalaciones": [
        "instalaciones", "edificio",
        "espacio", "espacios", "local"
    ],

    "comunicacion": [
        "comunicacion", "respuesta",
        "respuestas", "informacion"
    ],

    "construccion": [
        "construccion", "obra", "obras",
        "acabado", "acabados", "diseno"
    ],

    "seguridad": [
        "seguridad", "proteccion",
        "vigilancia"
    ]
}


PALABRAS_POSITIVAS = [
    "bueno", "buena", "buenos", "buenas",
    "excelente", "excelentes",
    "delicioso", "deliciosa",
    "rico", "rica",
    "amable", "amables",
    "rapido", "rapida",
    "limpio", "limpia",
    "agradable", "agradables",
    "recomendable", "recomendado",
    "economico", "economica",
    "bonito", "bonita",
    "perfecto", "perfecta",
    "satisfecho", "satisfecha",
    "profesional", "profesionales",
    "eficiente", "eficientes",
    "atento", "atenta",
    "puntual", "puntuales"
]

EXPRESIONES_POSITIVAS = [
    "muy bueno",
    "muy buena",
    "excelente calidad",
    "muy amable",
    "buen servicio",
    "buena atencion",
    "muy recomendable"
]

PALABRAS_NEGATIVAS = [
    "malo", "mala", "malos", "malas",
    "horrible", "horribles",
    "terrible", "terribles",
    "lento", "lenta",
    "sucio", "sucia",
    "caro", "cara",
    "grosero", "grosera",
    "deficiente", "deficientes",
    "pesimo", "pesima",
    "desagradable", "desagradables",
    "incumplido", "incumplida",
    "incomodo", "incomoda",
    "roto", "rota",
    "insatisfecho", "insatisfecha",
    "irresponsable", "irresponsables"
]

EXPRESIONES_NEGATIVAS = [
    "muy malo",
    "muy mala",
    "poco amable",
    "mal servicio",
    "mala atencion",
    "mala calidad",
    "no recomiendo"
]

NEGACIONES = [
    "no", "nunca", "jamas", "tampoco"
]


PALABRAS_POSITIVAS += ["accesible", "accesibles", "razonable", "razonables", "comodo", "comoda"]
PALABRAS_NEGATIVAS += ["quemado", "quemada", "defectuoso", "defectuosa"]
EXPRESIONES_NEGATIVAS += ["nunca resolvio mi problema", "no resolvio mi problema", "no resolvieron mi problema"]


def buscar_coincidencias(texto, expresiones):
    return [e for e in expresiones if re.search(r"(?<!\w)" + re.escape(e) + r"(?!\w)", texto)]


def detectar_aspectos(tokens):
    return {a: [i for i, t in enumerate(tokens) if t in palabras]
            for a, palabras in ASPECTOS.items()
            if any(t in palabras for t in tokens)}


def sentimiento(positivas, negativas):
    if positivas and negativas:
        return "mixto"
    if positivas:
        return "positivo"
    if negativas:
        return "negativo"
    return "neutro"


def valoraciones(tokens, aspecto=None):
    diccionario = {e: 1 for e in PALABRAS_POSITIVAS + EXPRESIONES_POSITIVAS}
    diccionario.update({e: -1 for e in PALABRAS_NEGATIVAS + EXPRESIONES_NEGATIVAS})
    if aspecto == "comida" and not any(t in ("bebida", "bebidas") for t in tokens):
        diccionario.update({"fria": -1, "frio": -1, "frias": -1, "frios": -1})
    frases = sorted(diccionario, key=lambda e: len(e.split()), reverse=True)
    resultados = []
    i = 0
    while i < len(tokens):
        for frase in frases:
            partes = frase.split()
            if tokens[i:i + len(partes)] != partes:
                continue
            signo = diccionario[frase]
            anteriores = tokens[max(0, i - 4):i]
            # No extender la negacion a traves de otra valoracion o conjuncion.
            for j in range(len(anteriores) - 1, -1, -1):
                if anteriores[j] in ("y", "o", "pero", "aunque") or anteriores[j] in PALABRAS_POSITIVAS + PALABRAS_NEGATIVAS:
                    anteriores = anteriores[j + 1:]
                    break
            negada = any(t in NEGACIONES for t in anteriores)
            if negada and not any(t in NEGACIONES for t in partes):
                signo *= -1
            resultados.append((i, frase, signo))
            i += len(partes)
            break
        else:
            i += 1
    return resultados


def analizar_contexto(tokens, inicio, final):
    valores = valoraciones(tokens[inicio:final])
    positivas = [e for _, e, s in valores if s > 0]
    negativas = [e for _, e, s in valores if s < 0]
    return {"sentimiento": sentimiento(positivas, negativas),
            "puntuacion": len(positivas) - len(negativas),
            "positivas": positivas, "negativas": negativas}


def analizar_aspectos(comentario, sector="general"):
    if not comentario or not comentario.strip():
        raise ValueError("El comentario esta vacio.")
    registros = {}
    anteriores = []
    # Separar antes de normalizar para conservar la puntuacion.
    for segmento in re.split(r"[.!?;]+", comentario):
        anteriores = []
        texto = normalizar_texto(segmento)
        for clausula in re.split(r"\b(?:pero|aunque|sin embargo)\b", texto):
            tokens = clausula.split()
            if not tokens:
                continue
            # Separar conjunciones solo si ambos lados tienen aspectos y
            # el lado izquierdo ya contiene una valoracion propia.
            grupos = []
            inicio = 0
            for i, token in enumerate(tokens):
                if token != "y":
                    continue
                izquierda = tokens[inicio:i]
                derecha = tokens[i+1:]
                a = detectar_aspectos(izquierda)
                if a and detectar_aspectos(derecha) and any(valoraciones(izquierda, x) for x in a):
                    grupos.append(izquierda)
                    inicio = i + 1
            grupos.append(tokens[inicio:])
            for grupo in grupos:
                detectados = detectar_aspectos(grupo)
                activos = list(detectados) or anteriores
                if not activos:
                    continue
                for aspecto in activos:
                    registro = registros.setdefault(aspecto, {"menciones": 0, "positivas": [], "negativas": []})
                    registro["menciones"] += len(detectados.get(aspecto, []))
                    for pos, expresion, signo in valoraciones(grupo, aspecto):
                        if len(activos) > 1 and detectados:
                            # Compartir una valoracion posterior a sujetos coordinados.
                            posiciones = [p for ps in detectados.values() for p in ps]
                            compartida = "y" in grupo[:max(posiciones)] and pos > max(posiciones) and not any(v[0] < max(posiciones) for v in valoraciones(grupo, aspecto))
                            if not compartida:
                                cercano = min(activos, key=lambda a: min(abs(pos-p) for p in detectados[a]))
                                if aspecto != cercano:
                                    continue
                        registro["positivas" if signo > 0 else "negativas"].append(expresion)
                if detectados:
                    anteriores = list(detectados)
    resultados = []
    for aspecto, datos in registros.items():
        positivas, negativas = datos["positivas"], datos["negativas"]
        resultados.append({"aspecto": aspecto, "sentimiento": sentimiento(positivas, negativas),
                           "puntuacion": len(positivas)-len(negativas), "menciones": datos["menciones"],
                           "expresiones_positivas": list(dict.fromkeys(positivas)),
                           "expresiones_negativas": list(dict.fromkeys(negativas))})
    return {"comentario": comentario, "sector": sector, "cantidad_aspectos": len(resultados), "aspectos": resultados}


if __name__ == "__main__":

    print("===================================")
    print("       RESEÑAIA 2.0")
    print("       ANALISIS POR ASPECTOS")
    print("===================================")

    pruebas = [

        (
            "La comida estuvo deliciosa, pero el servicio fue lento y la atencion poco amable",
            "restaurante"
        ),

        (
            "La habitacion estaba limpia y bonita, pero la cama era incomoda",
            "hotel"
        ),

        (
            "El producto tiene excelente calidad, pero el precio es caro",
            "comercio"
        ),

        (
            "La construccion tiene buenos acabados y el personal fue profesional",
            "inmobiliaria"
        )

    ]

    for comentario, sector in pruebas:

        resultado = analizar_aspectos(
            comentario,
            sector
        )

        print("\nComentario:", comentario)
        print("Sector:", sector)

        print("\nAspectos identificados:")

        if not resultado["aspectos"]:
            print("No se identificaron aspectos.")

        for aspecto in resultado["aspectos"]:

            print(
                f"\n{aspecto['aspecto'].upper()}"
            )

            print(
                "Sentimiento:",
                aspecto["sentimiento"]
            )

            print(
                "Puntuacion:",
                aspecto["puntuacion"]
            )

            print(
                "Expresiones positivas:",
                aspecto["expresiones_positivas"]
            )

            print(
                "Expresiones negativas:",
                aspecto["expresiones_negativas"]
            )

        print("-----------------------------------")
