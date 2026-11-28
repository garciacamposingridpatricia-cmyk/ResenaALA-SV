from database import obtener_conexion


def insertar_vocabulario():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT codigo, id FROM categorias")
    categorias = {
        fila["codigo"]: fila["id"]
        for fila in cursor.fetchall()
    }

    palabras = [
        # Positivas generales
        ("excelente", "positivo", 3, "general"),
        ("bueno", "positivo", 2, "general"),
        ("buena", "positivo", 2, "general"),
        ("increible", "positivo", 3, "general"),
        ("amable", "positivo", 2, "general"),
        ("recomendable", "positivo", 3, "general"),
        ("satisfecho", "positivo", 2, "general"),
        ("satisfecha", "positivo", 2, "general"),
        ("rapido", "positivo", 1, "general"),
        ("profesional", "positivo", 2, "general"),
        ("calidad", "positivo", 2, "general"),
        ("perfecto", "positivo", 3, "general"),
        ("agradable", "positivo", 2, "general"),
        ("maravilloso", "positivo", 3, "general"),

        # Negativas generales
        ("malo", "negativo", -2, "general"),
        ("mala", "negativo", -2, "general"),
        ("horrible", "negativo", -3, "general"),
        ("pesimo", "negativo", -3, "general"),
        ("fea", "negativo", -2, "general"),
        ("terrible", "negativo", -3, "general"),
        ("grosero", "negativo", -2, "general"),
        ("grosera", "negativo", -2, "general"),
        ("lento", "negativo", -1, "general"),
        ("deficiente", "negativo", -2, "general"),
        ("decepcionante", "negativo", -3, "general"),
        ("caro", "negativo", -1, "general"),
        ("sucio", "negativo", -2, "general"),
        ("sucia", "negativo", -2, "general"),

        # Restaurantes
        ("delicioso", "positivo", 3, "restaurante"),
        ("sabroso", "positivo", 2, "restaurante"),
        ("fresco", "positivo", 2, "restaurante"),
        ("quemado", "negativo", -2, "restaurante"),
        ("insipido", "negativo", -2, "restaurante"),
        ("crudo", "negativo", -2, "restaurante"),

        # Comercios
        ("economico", "positivo", 2, "comercio"),
        ("barato", "positivo", 2, "comercio"),
        ("defectuoso", "negativo", -3, "comercio"),
        ("danado", "negativo", -2, "comercio"),

        # Hoteles
        ("comodo", "positivo", 2, "hotel"),
        ("limpio", "positivo", 2, "hotel"),
        ("incomodo", "negativo", -2, "hotel"),
        ("ruidoso", "negativo", -2, "hotel"),

        # Inmobiliarias
        ("espacioso", "positivo", 2, "inmobiliaria"),
        ("amplio", "positivo", 2, "inmobiliaria"),
        ("deteriorado", "negativo", -2, "inmobiliaria"),
        ("pequeno", "negativo", -1, "inmobiliaria"),

        # Servicios
        ("puntual", "positivo", 2, "servicios"),
        ("responsable", "positivo", 2, "servicios"),
        ("irresponsable", "negativo", -3, "servicios"),
        ("impuntual", "negativo", -2, "servicios"),
    ]

    for palabra, codigo, puntuacion, sector in palabras:
        cursor.execute("""
            INSERT OR IGNORE INTO palabras_clave
            (palabra, categoria_id, puntuacion, sector)
            VALUES (?, ?, ?, ?)
        """, (
            palabra,
            categorias[codigo],
            puntuacion,
            sector
        ))

    expresiones = [
        ("muy bueno", "positivo", 3, "general"),
        ("muy buena", "positivo", 3, "general"),
        ("muy malo", "negativo", -3, "general"),
        ("muy mala", "negativo", -3, "general"),
        ("no me gusto", "negativo", -3, "general"),
        ("no me gusto nada", "negativo", -3, "general"),
        ("no lo recomiendo", "negativo", -3, "general"),
        ("no la recomiendo", "negativo", -3, "general"),
        ("excelente atencion", "positivo", 3, "general"),
        ("mal servicio", "negativo", -3, "general"),
        ("buena atencion", "positivo", 3, "general"),
        ("mala atencion", "negativo", -3, "general"),
        ("volveria a comprar", "positivo", 3, "general"),
        ("no volveria", "negativo", -3, "general"),
        ("vale la pena", "positivo", 2, "general"),
        ("perdi mi dinero", "negativo", -3, "general"),

        # Restaurantes
        ("comida deliciosa", "positivo", 3, "restaurante"),
        ("comida fria", "negativo", -2, "restaurante"),
        ("mal sabor", "negativo", -3, "restaurante"),

        # Comercios
        ("buena calidad", "positivo", 3, "comercio"),
        ("mala calidad", "negativo", -3, "comercio"),
        ("producto defectuoso", "negativo", -3, "comercio"),

        # Hoteles
        ("habitacion limpia", "positivo", 3, "hotel"),
        ("habitacion sucia", "negativo", -3, "hotel"),

        # Inmobiliarias
        ("excelente ubicacion", "positivo", 3, "inmobiliaria"),
        ("mal estado", "negativo", -3, "inmobiliaria"),

        # Servicios
        ("atencion profesional", "positivo", 3, "servicios"),
        ("servicio deficiente", "negativo", -3, "servicios"),
    ]

    for expresion, codigo, puntuacion, sector in expresiones:
        cursor.execute("""
            INSERT OR IGNORE INTO expresiones
            (expresion, categoria_id, puntuacion, sector)
            VALUES (?, ?, ?, ?)
        """, (
            expresion,
            categorias[codigo],
            puntuacion,
            sector
        ))

    conexion.commit()

    cursor.execute("SELECT COUNT(*) FROM palabras_clave")
    total_palabras = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM expresiones")
    total_expresiones = cursor.fetchone()[0]

    conexion.close()

    print("===================================")
    print("       RESEÑAIA 2.0")
    print("===================================")
    print("Vocabulario inicial cargado.")
    print(f"Palabras registradas: {total_palabras}")
    print(f"Expresiones registradas: {total_expresiones}")


if __name__ == "__main__":
    insertar_vocabulario()
