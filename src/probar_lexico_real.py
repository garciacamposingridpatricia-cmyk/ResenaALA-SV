from analisis_lexico import analizar_sentimiento


pruebas = [

    # RESTAURANTES

    ("La comida estaba muy sabrosa y el personal fue atento",
     "restaurante", "positivo"),

    ("La carne estaba cruda y las bebidas estaban buenas",
     "restaurante", "mixto"),

    ("Me sirvieron la comida despues de una hora de espera",
     "restaurante", "negativo"),

    ("La comida estaba bien rica, volveria sin pensarlo",
     "restaurante", "positivo"),

    # COMERCIOS

    ("El producto es economico pero de mala calidad",
     "comercio", "mixto"),

    ("El producto no estaba defectuoso",
     "comercio", "positivo"),

    ("Compre una camisa de color azul",
     "comercio", "neutro"),

    ("Me vendieron algo que no funciona",
     "comercio", "negativo"),

    # HOTELES

    ("Las habitaciones estaban limpias y las camas eran comodas",
     "hotel", "positivo"),

    ("No pude dormir por el ruido de los vecinos",
     "hotel", "negativo"),

    ("La habitacion era comoda pero el personal fue grosero",
     "hotel", "mixto"),

    ("La habitacion tiene dos camas y un televisor",
     "hotel", "neutro"),

    # INMOBILIARIAS

    ("La casa es amplia y tiene buenos acabados",
     "inmobiliaria", "positivo"),

    ("La propiedad tiene problemas de humedad",
     "inmobiliaria", "negativo"),

    ("La ubicacion es buena pero el precio es demasiado caro",
     "inmobiliaria", "mixto"),

    ("El terreno mide diez metros de frente",
     "inmobiliaria", "neutro"),

    # SERVICIOS

    ("Fueron puntuales y muy profesionales",
     "servicios", "positivo"),

    ("Me dejaron esperando y nunca llegaron",
     "servicios", "negativo"),

    ("El trabajador fue amable pero no cumplio lo prometido",
     "servicios", "mixto"),

    ("La cita esta programada para el martes",
     "servicios", "neutro"),

    # CONTEXTO Y NEGACIONES COMPLEJAS

    ("No fue malo, de hecho fue bastante bueno",
     "general", "positivo"),

    ("No fue bueno ni recomendable",
     "general", "negativo"),

    ("No tengo ninguna queja",
     "general", "positivo"),

    ("La calidad del producto",
     "comercio", "neutro"),

    ("Excelente, excelente, excelente",
     "general", "positivo"),

    # LENGUAJE COTIDIANO SALVADOREÑO

    ("Esta bien chivo el lugar",
     "general", "positivo"),

    ("Nombre, que mal servicio",
     "servicios", "negativo"),

    ("La comida estaba bien rica pero se tardaron un monton",
     "restaurante", "mixto"),

    ("Cabal lo que necesitaba",
     "comercio", "positivo"),

    ("No vuelvo a comprar ahi ni loco",
     "comercio", "negativo")
]


correctas = 0
fallidas = []
errores = 0

print("=" * 65)
print("RESEÑAIA 2.0")
print("VALIDACION CON COMENTARIOS NUEVOS")
print("=" * 65)


for numero, (comentario, sector, esperado) in enumerate(pruebas, 1):

    try:

        resultado = analizar_sentimiento(comentario, sector)

        obtenido = resultado["sentimiento"]

        correcto = obtenido == esperado

        if correcto:
            correctas += 1
        else:
            fallidas.append({
                "numero": numero,
                "comentario": comentario,
                "sector": sector,
                "esperado": esperado,
                "obtenido": obtenido,
                "coincidencias": resultado["coincidencias"]
            })

        print(f"\nPRUEBA {numero}")
        print(f"Comentario: {comentario}")
        print(f"Sector: {sector}")
        print(f"Esperado: {esperado}")
        print(f"Obtenido: {obtenido}")
        print(f"Puntuacion: {resultado['puntuacion']}")
        print(f"Evidencia lexica: {resultado.get('evidencia_lexica')}")
        print(f"Estado: {'CORRECTO' if correcto else 'INCORRECTO'}")

    except Exception as error:

        errores += 1

        print(f"\nPRUEBA {numero}")
        print(f"ERROR: {error}")

    print("-" * 65)


print("\n" + "=" * 65)
print("RESULTADOS GENERALES")
print("=" * 65)

print(f"Total de pruebas: {len(pruebas)}")
print(f"Correctas: {correctas}")
print(f"Incorrectas: {len(fallidas)}")
print(f"Errores: {errores}")
print(f"Aciertos: {correctas / len(pruebas) * 100:.2f}%")


print("\n" + "=" * 65)
print("DETALLE DE PRUEBAS FALLIDAS")
print("=" * 65)

for prueba in fallidas:

    print(f"\nPrueba {prueba['numero']}")
    print(f"Comentario: {prueba['comentario']}")
    print(f"Sector: {prueba['sector']}")
    print(f"Esperado: {prueba['esperado']}")
    print(f"Obtenido: {prueba['obtenido']}")
    print(f"Coincidencias: {prueba['coincidencias']}")
    print("-" * 65)
