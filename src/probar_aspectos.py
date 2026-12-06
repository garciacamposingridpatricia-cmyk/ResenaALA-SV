from aspectos import analizar_aspectos
from pprint import pprint

pruebas = [
    (
        "La comida no estaba buena y el servicio fue excelente",
        "restaurante"
    ),
    (
        "La atencion no fue mala",
        "restaurante"
    ),
    (
        "La comida estaba fria y el precio demasiado caro",
        "restaurante"
    ),
    (
        "El personal fue amable pero nunca resolvio mi problema",
        "servicios"
    ),
    (
        "La habitacion estaba limpia pero la cama era horrible",
        "hotel"
    ),
    (
        "El producto no tiene buena calidad",
        "comercio"
    ),
    (
        "El precio es accesible y la calidad es excelente",
        "comercio"
    ),
    (
        "La construccion tiene malos acabados pero una excelente ubicacion",
        "inmobiliaria"
    ),
    (
        "La comida y el servicio fueron excelentes",
        "restaurante"
    ),
    (
        "La atencion fue buena al principio pero despues fue horrible",
        "servicios"
    ),
    (
        "El establecimiento abre de lunes a viernes",
        "general"
    ),
    (
        "No recomiendo este lugar",
        "general"
    )
]

print("=" * 60)
print("RESEÑAIA 2.0 - PRUEBAS AVANZADAS POR ASPECTOS")
print("=" * 60)

for numero, (comentario, sector) in enumerate(pruebas, 1):

    print(f"\nPRUEBA {numero}")
    print(f"Comentario: {comentario}")
    print(f"Sector: {sector}")
    print("\nResultado:")

    resultado = analizar_aspectos(comentario, sector)

    pprint(resultado, sort_dicts=False)

    print("-" * 60)
