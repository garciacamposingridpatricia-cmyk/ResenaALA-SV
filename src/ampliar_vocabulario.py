from database import obtener_conexion


def ampliar_vocabulario():

    conexion = obtener_conexion()

    try:

        cursor = conexion.cursor()

        cursor.execute("SELECT codigo, id FROM categorias")

        categorias = {
            fila["codigo"]: fila["id"]
            for fila in cursor.fetchall()
        }

        palabras = [

            # GENERALES POSITIVAS

            ("buen", "positivo", 2, "general"),
            ("buenos", "positivo", 2, "general"),
            ("buenas", "positivo", 2, "general"),
            ("excelentes", "positivo", 3, "general"),
            ("amables", "positivo", 2, "general"),
            ("recomendaria", "positivo", 3, "general"),
            ("recomiendo", "positivo", 3, "general"),
            ("rapida", "positivo", 1, "general"),
            ("eficiente", "positivo", 2, "general"),
            ("atento", "positivo", 2, "general"),
            ("atenta", "positivo", 2, "general"),
            ("perfecta", "positivo", 3, "general"),
            ("fantastico", "positivo", 3, "general"),
            ("fantastica", "positivo", 3, "general"),

            # GENERALES NEGATIVAS

            ("mal", "negativo", -2, "general"),
            ("malos", "negativo", -2, "general"),
            ("malas", "negativo", -2, "general"),
            ("pesima", "negativo", -3, "general"),
            ("lenta", "negativo", -1, "general"),
            ("cara", "negativo", -1, "general"),
            ("horribles", "negativo", -3, "general"),
            ("insatisfecho", "negativo", -2, "general"),
            ("insatisfecha", "negativo", -2, "general"),
            ("inaceptable", "negativo", -3, "general"),
            ("desagradable", "negativo", -2, "general"),
            ("ineficiente", "negativo", -2, "general"),

            # RESTAURANTES

            ("deliciosa", "positivo", 3, "restaurante"),
            ("deliciosos", "positivo", 3, "restaurante"),
            ("deliciosas", "positivo", 3, "restaurante"),
            ("sabrosa", "positivo", 2, "restaurante"),
            ("sabrosos", "positivo", 2, "restaurante"),
            ("sabrosas", "positivo", 2, "restaurante"),
            ("fresca", "positivo", 2, "restaurante"),
            ("quemada", "negativo", -2, "restaurante"),
            ("insipida", "negativo", -2, "restaurante"),
            ("cruda", "negativo", -2, "restaurante"),
            ("grasosa", "negativo", -1, "restaurante"),

            # COMERCIOS

            ("economica", "positivo", 2, "comercio"),
            ("barata", "positivo", 2, "comercio"),
            ("duradero", "positivo", 2, "comercio"),
            ("duradera", "positivo", 2, "comercio"),
            ("defectuosa", "negativo", -3, "comercio"),
            ("danada", "negativo", -2, "comercio"),
            ("roto", "negativo", -2, "comercio"),
            ("rota", "negativo", -2, "comercio"),

            # HOTELES

            ("limpia", "positivo", 2, "hotel"),
            ("limpios", "positivo", 2, "hotel"),
            ("limpias", "positivo", 2, "hotel"),
            ("comoda", "positivo", 2, "hotel"),
            ("comodas", "positivo", 2, "hotel"),
            ("comodos", "positivo", 2, "hotel"),
            ("acogedor", "positivo", 2, "hotel"),
            ("acogedora", "positivo", 2, "hotel"),
            ("incomoda", "negativo", -2, "hotel"),
            ("incomodas", "negativo", -2, "hotel"),
            ("incomodos", "negativo", -2, "hotel"),
            ("ruidosa", "negativo", -2, "hotel"),

            # INMOBILIARIAS

            ("espaciosa", "positivo", 2, "inmobiliaria"),
            ("amplia", "positivo", 2, "inmobiliaria"),
            ("deteriorada", "negativo", -2, "inmobiliaria"),
            ("danada", "negativo", -2, "inmobiliaria"),

            # SERVICIOS

            ("puntuales", "positivo", 2, "servicios"),
            ("responsables", "positivo", 2, "servicios"),
            ("respetuoso", "positivo", 2, "servicios"),
            ("respetuosa", "positivo", 2, "servicios"),
            ("irresponsables", "negativo", -3, "servicios"),
            ("impuntuales", "negativo", -2, "servicios"),
            ("incumplimiento", "negativo", -3, "servicios"),
        ]

        expresiones = [

            # GENERALES

            ("buen servicio", "positivo", 3, "general"),
            ("excelente servicio", "positivo", 3, "general"),
            ("excelente calidad", "positivo", 3, "general"),
            ("poco amable", "negativo", -2, "general"),
            ("poco atento", "negativo", -2, "general"),
            ("poco profesional", "negativo", -2, "general"),
            ("precio accesible", "positivo", 2, "general"),
            ("precio es accesible", "positivo", 2, "general"),
            ("precio razonable", "positivo", 2, "general"),
            ("precios razonables", "positivo", 2, "general"),
            ("precio elevado", "negativo", -2, "general"),
            ("mala experiencia", "negativo", -3, "general"),
            ("buena experiencia", "positivo", 3, "general"),
            ("nunca resolvio mi problema", "negativo", -3, "general"),
            ("no resolvieron mi problema", "negativo", -3, "general"),
            ("resolvieron mi problema", "positivo", 3, "general"),
            ("no vale la pena", "negativo", -3, "general"),

            # RESTAURANTES

            ("comida estaba fria", "negativo", -2, "restaurante"),
            ("comida llego fria", "negativo", -2, "restaurante"),
            ("comida quemada", "negativo", -2, "restaurante"),
            ("comida sin sabor", "negativo", -2, "restaurante"),
            ("buen sabor", "positivo", 2, "restaurante"),
            ("comida recien hecha", "positivo", 3, "restaurante"),

            # COMERCIOS

            ("producto de calidad", "positivo", 2, "comercio"),
            ("producto en mal estado", "negativo", -3, "comercio"),
            ("producto danado", "negativo", -3, "comercio"),
            ("buena relacion calidad precio", "positivo", 3, "comercio"),

            # HOTELES

            ("cama comoda", "positivo", 2, "hotel"),
            ("cama incomoda", "negativo", -2, "hotel"),
            ("buen descanso", "positivo", 2, "hotel"),
            ("mal olor", "negativo", -2, "hotel"),
            ("habitacion comoda", "positivo", 2, "hotel"),

            # INMOBILIARIAS

            ("buenos acabados", "positivo", 3, "inmobiliaria"),
            ("malos acabados", "negativo", -3, "inmobiliaria"),
            ("buena ubicacion", "positivo", 2, "inmobiliaria"),
            ("mala ubicacion", "negativo", -2, "inmobiliaria"),
            ("buena distribucion", "positivo", 2, "inmobiliaria"),
            ("problemas de humedad", "negativo", -3, "inmobiliaria"),

            # SERVICIOS

            ("buena comunicacion", "positivo", 2, "servicios"),
            ("mala comunicacion", "negativo", -2, "servicios"),
            ("respuesta rapida", "positivo", 2, "servicios"),
            ("respuesta lenta", "negativo", -2, "servicios"),
            ("cumplio lo prometido", "positivo", 3, "servicios"),
            ("no cumplio lo prometido", "negativo", -3, "servicios"),
        ]

        nuevas_palabras = 0
        nuevas_expresiones = 0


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

            nuevas_palabras += cursor.rowcount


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

            nuevas_expresiones += cursor.rowcount


        cursor.execute("""
            UPDATE palabras_clave
            SET activo = 0
            WHERE palabra = 'calidad'
            AND sector = 'general'
            AND activo = 1
        """)

        palabras_corregidas = cursor.rowcount


        conexion.commit()

        cursor.execute("""
            SELECT COUNT(*)
            FROM palabras_clave
            WHERE activo = 1
        """)

        total_palabras = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM expresiones
            WHERE activo = 1
        """)

        total_expresiones = cursor.fetchone()[0]

        print("=" * 50)
        print("RESEÑAIA 2.0")
        print("AMPLIACION DEL VOCABULARIO")
        print("=" * 50)

        print(f"Nuevas palabras: {nuevas_palabras}")
        print(f"Nuevas expresiones: {nuevas_expresiones}")
        print(f"Palabras corregidas: {palabras_corregidas}")

        print("-" * 50)

        print(f"Total de palabras activas: {total_palabras}")
        print(f"Total de expresiones activas: {total_expresiones}")

        print("-" * 50)
        print("Vocabulario actualizado correctamente.")

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()


if __name__ == "__main__":
    ampliar_vocabulario()
