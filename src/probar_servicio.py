
import sqlite3
import tempfile

from pathlib import Path
from pprint import pprint
from uuid import uuid4

import database

from negocios import (
    registrar_negocio,
    desactivar_negocio
)

from resenas import (
    obtener_resena,
    obtener_estadisticas_resenas
)

from servicio_analisis import (
    obtener_modelo,
    analizar_resena,
    analizar_y_guardar
)


def ejecutar_pruebas():

    correctas = 0
    fallidas = 0

    def verificar(nombre, condicion):

        nonlocal correctas, fallidas

        if condicion:

            correctas += 1

            print(f"[CORRECTO] {nombre}")

        else:

            fallidas += 1

            print(f"[INCORRECTO] {nombre}")

    def verificar_rechazo(nombre, operacion):

        try:

            operacion()

        except ValueError:

            verificar(nombre, True)

        else:

            verificar(nombre, False)

    print("=" * 65)
    print("RESEÑAIA 2.0")
    print("PRUEBAS DEL SERVICIO CENTRAL")
    print("=" * 65)

    negocio_id = registrar_negocio(
        f"Restaurante Prueba {uuid4().hex[:8]}",
        "restaurante",
        "Negocio temporal"
    )

    comentario = (
        "La comida estuvo deliciosa "
        "pero el servicio fue lento"
    )

    print("\n1. CARGA DEL MODELO")

    modelo1 = obtener_modelo()

    modelo2 = obtener_modelo()

    verificar(
        "Reutilizar modelo en memoria",
        modelo1 is modelo2
    )

    print("\n2. ANALISIS SIN ALMACENAMIENTO")

    resultado = analizar_resena(
        negocio_id,
        comentario
    )

    verificar(
        "Analizar sin guardar",
        resultado["guardada"] is False
        and resultado["resena_id"] is None
    )

    verificar(
        "No crear registros innecesarios",
        obtener_estadisticas_resenas(
            negocio_id
        )["total"] == 0
    )

    verificar(
        "Obtener sector automaticamente",
        resultado["negocio"]["sector"]
        == "restaurante"
    )

    verificar(
        "Conservar comentario original",
        resultado["comentario"] == comentario
    )

    verificar(
        "Generar sentimiento hibrido",
        resultado["resumen"]["sentimiento"]
        in (
            "positivo",
            "negativo",
            "neutro",
            "mixto"
        )
    )

    verificar(
        "Generar analisis por aspectos",
        resultado["resumen"]["cantidad_aspectos"]
        >= 2
    )

    verificar(
        "Generar coincidencias lexicas",
        resultado["resumen"]["cantidad_coincidencias"]
        > 0
    )

    verificar(
        "Generar resumen consistente",
        resultado["resumen"]["sentimiento"]
        == resultado["analisis_sentimiento"][
            "sentimiento"
        ]
    )

    print("\nRESUMEN DEL ANALISIS")

    pprint(resultado["resumen"])

    print("\n3. ANALISIS CON ALMACENAMIENTO")

    guardado = analizar_y_guardar(
        negocio_id,
        comentario
    )

    verificar(
        "Guardar analisis completo",
        guardado["guardada"] is True
        and guardado["resena_id"] is not None
    )

    registro = obtener_resena(
        guardado["resena_id"]
    )

    verificar(
        "Recuperar registro almacenado",
        registro is not None
        and registro["comentario"] == comentario
    )

    verificar(
        "Conservar resultado del clasificador",
        registro["sentimiento_original"]
        == guardado["resumen"]["sentimiento"]
    )

    verificar(
        "Conservar aspectos almacenados",
        len(registro["aspectos"])
        == guardado["resumen"]["cantidad_aspectos"]
    )

    verificar(
        "Conservar coincidencias almacenadas",
        len(registro["coincidencias"])
        == guardado["resumen"][
            "cantidad_coincidencias"
        ]
    )

    verificar(
        "Registrar una sola resena",
        obtener_estadisticas_resenas(
            negocio_id
        )["total"] == 1
    )

    print("\n4. VALIDACIONES")

    verificar_rechazo(
        "Rechazar comentario vacio",
        lambda: analizar_resena(
            negocio_id,
            ""
        )
    )

    verificar_rechazo(
        "Rechazar comentario con espacios",
        lambda: analizar_resena(
            negocio_id,
            "    "
        )
    )

    verificar_rechazo(
        "Rechazar comentario sin texto valido",
        lambda: analizar_resena(
            negocio_id,
            "!!!???"
        )
    )

    verificar_rechazo(
        "Rechazar comentario demasiado largo",
        lambda: analizar_resena(
            negocio_id,
            "a" * 5001
        )
    )

    verificar_rechazo(
        "Rechazar comentario no textual",
        lambda: analizar_resena(
            negocio_id,
            12345
        )
    )

    verificar_rechazo(
        "Rechazar identificador invalido",
        lambda: analizar_resena(
            -1,
            comentario
        )
    )

    verificar_rechazo(
        "Rechazar negocio inexistente",
        lambda: analizar_resena(
            999999999,
            comentario
        )
    )

    print("\n5. NEGOCIOS DESACTIVADOS")

    desactivar_negocio(negocio_id)

    verificar_rechazo(
        "Impedir analisis de negocio inactivo",
        lambda: analizar_y_guardar(
            negocio_id,
            comentario
        )
    )

    verificar(
        "Conservar historial existente",
        obtener_estadisticas_resenas(
            negocio_id
        )["total"] == 1
    )

    total = correctas + fallidas

    print("\n" + "=" * 65)
    print("RESULTADOS GENERALES")
    print("=" * 65)

    print(f"Total de pruebas: {total}")

    print(f"Correctas: {correctas}")

    print(f"Incorrectas: {fallidas}")

    print(
        f"Porcentaje de aciertos: "
        f"{correctas / total * 100:.2f}%"
    )

    print("=" * 65)

    return fallidas


def main():

    ruta_original = database.DB_PATH

    if not ruta_original.exists():

        raise FileNotFoundError(
            "No existe la base de datos principal."
        )

    with tempfile.TemporaryDirectory() as carpeta:

        ruta_temporal = (
            Path(carpeta) / "resenaia_pruebas.db"
        )

        origen = sqlite3.connect(ruta_original)

        destino = sqlite3.connect(ruta_temporal)

        try:

            origen.backup(destino)

        finally:

            destino.close()

            origen.close()

        database.DB_PATH = ruta_temporal

        try:

            fallidas = ejecutar_pruebas()

        finally:

            database.DB_PATH = ruta_original

    print("\nBase de datos temporal eliminada.")

    print(
        "La base de datos principal no fue modificada."
    )

    if fallidas:

        raise SystemExit(1)


if __name__ == "__main__":

    main()
