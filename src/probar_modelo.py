
from modelo import predecir_sentimiento

pruebas = [
    "La atención fue excelente y muy amable",
    "El servicio fue horrible y no lo recomiendo",
    "El establecimiento abre de lunes a sábado",
    "La comida estuvo deliciosa pero el servicio fue lento"
]

print("===================================")
print("       PRUEBAS DE RESEÑAIA")
print("===================================")

for comentario in pruebas:

    resultado = predecir_sentimiento(comentario)

    print("\nComentario:", comentario)
    print("Sentimiento:", resultado["sentimiento"])
    print("Confianza:", resultado["confianza"])

    print("Probabilidades:")

    for categoria, probabilidad in resultado["probabilidades"].items():
        print(f"  {categoria}: {probabilidad:.2%}")

    print("-----------------------------------")
