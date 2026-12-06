import sqlite3
import tempfile

from pathlib import Path
from pprint import pprint
from uuid import uuid4

import database

from negocios import (
    registrar_negocio,
    obtener_negocios,
    obtener_negocio,
    actualizar_negocio,
    desactivar_negocio,
    reactivar_negocio,
    buscar_negocios,
    obtener_estadisticas_negocios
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

    print("=" * 65)
    print("RESEÑAIA 2.0")
    print("PRUEBAS DE GESTION DE NEGOCIOS")
    print("=" * 65)

    identificador = uuid4().hex[:8]

    nombre1 = f"Restaurante Prueba {identificador}"

    nombre2 = f"Hotel Prueba {identificador}"

    nombre3 = f"Comercio Prueba {identificador}"

    print("\n1. REGISTRAR NEGOCIOS")

    id1 = registrar_negocio(
        nombre1,
        "restaurante",
        "Restaurante de prueba"
    )

    id2 = registrar_negocio(
        nombre2,
        "hotel",
        "Hotel de prueba"
    )

    id3 = registrar_negocio(
        nombre3,
        "comercio",
        "Comercio de prueba"
    )

    verificar(
        "Registro de tres negocios",
        len({id1, id2, id3}) == 3
    )

    print("\n2. CONSULTAR NEGOCIOS")

    negocio = obtener_negocio(id1)

    verificar(
        "Consultar negocio por ID",
        negocio is not None
        and negocio["nombre"] == nombre1
    )

    activos = obtener_negocios()

    verificar(
        "Listado de negocios activos",
        {id1, id2, id3}.issubset(
            {n["id"] for n in activos}
        )
    )

    restaurantes = obtener_negocios(
        sector="restaurante"
    )

    verificar(
        "Filtrar negocios por sector",
        any(
            n["id"] == id1
            for n in restaurantes
        )
        and all(
            n["sector"] == "restaurante"
            for n in restaurantes
        )
    )

    print("\n3. ACTUALIZAR NEGOCIO")

    nuevo_nombre = (
        f"Restaurante Actualizado {identificador}"
    )

    actualizar_negocio(
        id1,
        nuevo_nombre,
        "restaurante",
        "Descripcion actualizada"
    )

    negocio = obtener_negocio(id1)

    verificar(
        "Actualizar nombre y descripcion",
        negocio["nombre"] == nuevo_nombre
        and negocio["descripcion"]
        == "Descripcion actualizada"
    )

    print("\n4. BUSCAR NEGOCIOS")

    resultados = buscar_negocios(
        identificador
    )

    verificar(
        "Buscar por nombre",
        len(resultados) == 3
    )

    print("\n5. DESACTIVAR NEGOCIO")

    desactivar_negocio(id2)

    negocio = obtener_negocio(id2)

    verificar(
        "Desactivacion logica",
        negocio["activo"] == 0
    )

    activos = obtener_negocios()

    verificar(
        "Excluir negocios inactivos",
        all(
            n["id"] != id2
            for n in activos
        )
    )

    todos = obtener_negocios(
        solo_activos=False
    )

    verificar(
        "Conservar negocio desactivado",
        any(
            n["id"] == id2
            for n in todos
        )
    )

    print("\n6. REACTIVAR NEGOCIO")

    reactivar_negocio(id2)

    verificar(
        "Reactivacion correcta",
        obtener_negocio(id2)["activo"] == 1
    )

    print("\n7. VALIDACIONES")

    try:

        registrar_negocio(
            nuevo_nombre,
            "restaurante"
        )

        verificar(
            "Impedir negocios duplicados",
            False
        )

    except ValueError:

        verificar(
            "Impedir negocios duplicados",
            True
        )

    try:

        registrar_negocio(
            "",
            "general"
        )

        verificar(
            "Rechazar nombre vacio",
            False
        )

    except ValueError:

        verificar(
            "Rechazar nombre vacio",
            True
        )

    try:

        registrar_negocio(
            "Negocio invalido",
            "sector_inexistente"
        )

        verificar(
            "Rechazar sector invalido",
            False
        )

    except ValueError:

        verificar(
            "Rechazar sector invalido",
            True
        )

    verificar(
        "Consultar negocio inexistente",
        obtener_negocio(-1) is None
    )

    print("\n8. ESTADISTICAS")

    estadisticas = obtener_estadisticas_negocios()

    pprint(estadisticas)

    verificar(
        "Generar estadisticas",
        estadisticas["total"] >= 3
        and estadisticas["activos"] >= 3
        and estadisticas["sectores"] >= 3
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

            ejecutar_pruebas()

        finally:

            database.DB_PATH = ruta_original

    print("\nBase de datos temporal eliminada.")

    print(
        "La base de datos principal no fue modificada."
    )


if __name__ == "__main__":

    main()
