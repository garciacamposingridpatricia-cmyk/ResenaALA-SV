from analisis_lexico import analizar_sentimiento
from pprint import pprint


pruebas = [

    # Sentimientos basicos

    ("La comida estuvo excelente", "restaurante", "positivo"),

    ("El servicio fue horrible", "servicios", "negativo"),

    ("El establecimiento abre de lunes a viernes", "general", "neutro"),

    # Negaciones

    ("La comida no estaba buena", "restaurante", "negativo"),

    ("La atencion no fue mala", "servicios", "positivo"),

    ("No me gusto la comida", "restaurante", "negativo"),

    ("El producto no tiene buena calidad", "comercio", "negativo"),

    ("No fue un buen servicio", "servicios", "negativo"),

    ("Nunca recomendaría este negocio", "general", "negativo"),

    # Intensificadores

    ("La atencion fue muy buena", "servicios", "positivo"),

    ("El personal fue poco amable", "servicios", "negativo"),

    ("El servicio fue demasiado lento", "servicios", "negativo"),

    ("La calidad fue sumamente buena", "comercio", "positivo"),

    # Sentimientos mixtos

    ("La comida fue deliciosa pero el servicio fue horrible",
     "restaurante", "mixto"),

    ("La atencion fue buena pero el precio es caro",
     "comercio", "mixto"),

    ("La habitacion estaba limpia pero la cama era incomoda",
     "hotel", "mixto"),

    ("El personal fue amable pero nunca resolvio mi problema",
     "servicios", "mixto"),

    # Limites del contexto

    ("La comida no estaba buena. El servicio fue excelente",
     "restaurante", "mixto"),

    ("No solo fue bueno sino excelente",
     "general", "positivo"),

    ("El servicio fue bueno y la atencion fue buena",
     "servicios", "positivo"),

    # Vocabulario por sector

    ("La comida estaba fria", "restaurante", "negativo"),

    ("El precio es accesible", "comercio", "positivo"),

    ("La construccion tiene malos acabados",
     "inmobiliaria", "negativo"),

    ("La habitacion estaba sucia", "hotel", "negativo"),

    ("El producto es defectuoso", "comercio", "negativo"),

    # Expresiones compuestas

    ("No lo recomiendo", "general", "negativo"),

    ("La empresa ofrece un excelente servicio",
     "servicios", "positivo"),

    ("El servicio no fue excelente",
     "servicios", "negativo"),

    # Comentarios neutrales

    ("El local tiene dos entradas", "general", "neutro"),

    ("El pedido llego a las tres de la tarde",
     "servicios", "neutro")
]


correctas = 0
incorrectas = 0
errores = 0

pruebas_fallidas = []



print("=" * 65)
print("RESEÑAIA 2.0")
print("PRUEBAS AVANZADAS DEL ANALISIS LEXICO")
print("=" * 65)


for numero, (comentario, sector, esperado) in enumerate(pruebas, 1):

    print(f"\nPRUEBA {numero}")
    print(f"Comentario: {comentario}")
    print(f"Sector: {sector}")

    try:

        resultado = analizar_sentimiento(comentario, sector)

        obtenido = resultado["sentimiento"]

        print(f"Esperado: {esperado}")
        print(f"Obtenido: {obtenido}")
        print(f"Puntuacion: {resultado['puntuacion']}")

        if obtenido == esperado:

            correctas += 1

            print("Estado: CORRECTO")

        else:

            incorrectas += 1

            print("Estado: INCORRECTO")

            pruebas_fallidas.append({
                "prueba": numero,
                "comentario": comentario,
                "sector": sector,
                "esperado": esperado,
                "obtenido": obtenido
            })

        print("\nCoincidencias:")

        pprint(
            resultado["coincidencias"],
            sort_dicts=False
        )

    except Exception as error:

        errores += 1

        print("Estado: ERROR")
        print(f"Detalle: {error}")

    print("-" * 65)


total = len(pruebas)

porcentaje = (correctas / total) * 100

print("\n" + "=" * 65)
print("RESUMEN DE RESULTADOS")
print("=" * 65)

print(f"Total de pruebas: {total}")
print(f"Pruebas correctas: {correctas}")
print(f"Pruebas incorrectas: {incorrectas}")
print(f"Errores de ejecucion: {errores}")
print(f"Porcentaje de aciertos: {porcentaje:.2f}%")


if pruebas_fallidas:

    print("\nPRUEBAS QUE NECESITAN CORRECCION")
    print("-" * 65)

    for prueba in pruebas_fallidas:

        print(f"\nPrueba {prueba['prueba']}")
        print(f"Comentario: {prueba['comentario']}")
        print(f"Esperado: {prueba['esperado']}")
        print(f"Obtenido: {prueba['obtenido']}")

print("\n" + "=" * 65)
