
import sqlite3
import tempfile

from pathlib import Path
from pprint import pprint
from copy import deepcopy
from uuid import uuid4

import database

from negocios import (
    registrar_negocio,
    desactivar_negocio
)

from modelo import cargar_modelo

from clasificador import analizar_comentario

from aspectos import analizar_aspectos

from resenas import (
    guardar_resena,
    obtener_resena,
    obtener_resenas,
    obtener_aspectos_resena,
    obtener_coincidencias_resena,
    revisar_resena,
    obtener_estadisticas_resenas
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

        except (
            ValueError,
            KeyError,
            sqlite3.IntegrityError
        ):

            verificar(nombre, True)

        else:

            verificar(nombre, False)

    print("=" * 65)
    print("RESEÑAIA 2.0")
    print("PRUEBAS DE ALMACENAMIENTO DE RESENAS")
    print("=" * 65)

    modelo = cargar_modelo()

    identificador = uuid4().hex[:8]

    negocio_id = registrar_negocio(
        f"Restaurante Prueba {identificador}",
        "restaurante",
        "Negocio temporal para pruebas"
    )

    sector = "restaurante"

    comentarios = [

        "La comida estuvo deliciosa y la atencion fue excelente",

        "La comida estaba fria y el servicio fue horrible",

        "La comida estuvo deliciosa pero el servicio fue lento",

        "El establecimiento abre de lunes a sabado"

    ]

    registros = []

    print("\n1. ANALIZAR Y GUARDAR RESENAS")

    for comentario in comentarios:

        resultado = analizar_comentario(
            comentario,
            sector,
            modelo
        )

        aspectos = analizar_aspectos(
            comentario,
            sector
        )

        resena_id = guardar_resena(
            negocio_id,
            resultado,
            aspectos
        )

        registros.append({
            "id": resena_id,
            "resultado": resultado,
            "aspectos": aspectos
        })

        print(f"\nResena ID: {resena_id}")

        print(f"Comentario: {comentario}")

        print(
            f"Sentimiento: "
            f"{resultado['sentimiento']}"
        )

    ids = [
        registro["id"]
        for registro in registros
    ]

    verificar(
        "Guardar cuatro resenas",
        len(set(ids)) == 4
        and all(i > 0 for i in ids)
    )

    print("\n2. RECUPERAR INFORMACION")

    primera = obtener_resena(ids[0])

    original = registros[0]["resultado"]

    verificar(
        "Recuperar resena por ID",
        primera is not None
        and primera["id"] == ids[0]
    )

    verificar(
        "Conservar comentario original",
        primera["comentario"] == comentarios[0]
    )

    verificar(
        "Conservar sentimiento original",
        primera["sentimiento_original"]
        == original["sentimiento"]
    )

    verificar(
        "Conservar puntuacion hibrida",
        primera["puntuacion_hibrida"]
        == original["puntuacion_hibrida"]
    )

    verificar(
        "Recuperar probabilidades ML",
        primera["probabilidades_ml"]
        == original["analisis_ml"]["probabilidades"]
    )

    verificar(
        "Recuperar puntuaciones hibridas",
        primera["puntuaciones_hibridas"]
        == original["puntuaciones_hibridas"]
    )

    verificar(
        "Conservar ponderaciones",
        primera["peso_ml"]
        == original["ponderacion"]["machine_learning"]
        and primera["peso_lexico"]
        == original["ponderacion"]["lexico"]
    )

    verificar(
        "Conservar estado inicial de revision",
        primera["estado_revision"] == (
            "pendiente"
            if original["requiere_revision"]
            else "no_requerida"
        )
    )

    print("\n3. ASPECTOS Y COINCIDENCIAS")

    aspectos_guardados = obtener_aspectos_resena(
        ids[0]
    )

    aspectos_originales = registros[0][
        "aspectos"
    ]["aspectos"]

    verificar(
        "Guardar aspectos identificados",
        len(aspectos_guardados) > 0
        and len(aspectos_guardados)
        == len(aspectos_originales)
    )

    campos_aspectos = (
        "aspecto",
        "sentimiento",
        "puntuacion",
        "menciones",
        "expresiones_positivas",
        "expresiones_negativas"
    )

    def comparar_aspectos(elementos):

        return {
            elemento["aspecto"]: {
                campo: elemento[campo]
                for campo in campos_aspectos
            }
            for elemento in elementos
        }

    verificar(
        "Conservar contenido de los aspectos",
        comparar_aspectos(aspectos_guardados)
        == comparar_aspectos(aspectos_originales)
    )

    coincidencias = obtener_coincidencias_resena(
        ids[0]
    )

    coincidencias_originales = original[
        "analisis_lexico"
    ]["coincidencias"]

    verificar(
        "Guardar coincidencias lexicas",
        len(coincidencias) > 0
        and len(coincidencias)
        == len(coincidencias_originales)
    )

    campos_coincidencias = (
        "texto",
        "tipo",
        "sentimiento",
        "puntuacion"
    )

    verificar(
        "Conservar contenido de coincidencias",
        [
            {
                campo: elemento[campo]
                for campo in campos_coincidencias
            }
            for elemento in coincidencias
        ]
        == coincidencias_originales
    )

    print("\nASPECTOS GUARDADOS")

    pprint(aspectos_guardados)

    print("\nCOINCIDENCIAS GUARDADAS")

    pprint(coincidencias)

    print("\n4. LISTADO Y FILTROS")

    resenas = obtener_resenas(
        negocio_id=negocio_id
    )

    verificar(
        "Listar resenas por negocio",
        len(resenas) == 4
    )

    sentimiento = original["sentimiento"]

    filtradas = obtener_resenas(
        negocio_id=negocio_id,
        sentimiento=sentimiento
    )

    cantidad_esperada = sum(
        registro["resultado"]["sentimiento"]
        == sentimiento
        for registro in registros
    )

    verificar(
        "Filtrar por sentimiento",
        len(filtradas) == cantidad_esperada
        and all(
            r["sentimiento"] == sentimiento
            for r in filtradas
        )
    )

    filtradas_sector = obtener_resenas(
        negocio_id=negocio_id,
        sector="restaurante"
    )

    verificar(
        "Filtrar por sector",
        len(filtradas_sector) == 4
        and all(
            r["sector"] == "restaurante"
            for r in filtradas_sector
        )
    )

    buscadas = obtener_resenas(
        negocio_id=negocio_id,
        busqueda="deliciosa"
    )

    verificar(
        "Buscar comentarios por texto",
        len(buscadas) == 2
        and all(
            "deliciosa" in r["comentario"]
            for r in buscadas
        )
    )

    pagina1 = obtener_resenas(
        negocio_id=negocio_id,
        limite=2,
        desplazamiento=0
    )

    pagina2 = obtener_resenas(
        negocio_id=negocio_id,
        limite=2,
        desplazamiento=2
    )

    verificar(
        "Paginacion de resultados",
        len(pagina1) == 2
        and len(pagina2) == 2
        and {
            r["id"] for r in pagina1
        }.isdisjoint({
            r["id"] for r in pagina2
        })
    )

    print("\n5. REVISION HUMANA")

    resena_id = ids[2]

    antes = obtener_resena(resena_id)

    sentimiento_original = antes[
        "sentimiento_original"
    ]

    sentimiento_corregido = (
        "positivo"
        if sentimiento_original != "positivo"
        else "negativo"
    )

    revisar_resena(
        resena_id,
        sentimiento_corregido,
        "Correccion manual de prueba"
    )

    despues = obtener_resena(resena_id)

    verificar(
        "Guardar correccion humana",
        despues["sentimiento"]
        == sentimiento_corregido
        and despues["sentimiento_corregido"]
        == sentimiento_corregido
    )

    verificar(
        "Conservar prediccion original",
        despues["sentimiento_original"]
        == sentimiento_original
    )

    verificar(
        "Actualizar estado de revision",
        despues["estado_revision"] == "revisada"
    )

    verificar(
        "Guardar observacion de revision",
        despues["observacion_revision"]
        == "Correccion manual de prueba"
    )

    verificar(
        "Registrar fecha de revision",
        despues["fecha_revision"] is not None
    )

    revisadas = obtener_resenas(
        negocio_id=negocio_id,
        estado_revision="revisada"
    )

    verificar(
        "Filtrar resenas revisadas",
        len(revisadas) == 1
        and revisadas[0]["id"] == resena_id
    )

    print("\n6. ESTADISTICAS")

    estadisticas = obtener_estadisticas_resenas(
        negocio_id
    )

    pprint(estadisticas)

    verificar(
        "Total de resenas correcto",
        estadisticas["total"] == 4
    )

    distribucion_esperada = {
        "positivo": 0,
        "negativo": 0,
        "neutro": 0,
        "mixto": 0,
        "sin_clasificar": 0
    }

    for registro in registros:

        categoria = registro[
            "resultado"
        ]["sentimiento"]

        if registro["id"] == resena_id:

            categoria = sentimiento_corregido

        distribucion_esperada[categoria] += 1

    verificar(
        "Estadisticas incluyen correccion humana",
        estadisticas["distribucion"]
        == distribucion_esperada
    )

    verificar(
        "Porcentajes correctos",
        abs(
            sum(
                estadisticas["porcentajes"].values()
            ) - 100
        ) < 0.01
    )

    verificar(
        "Contabilizar resenas revisadas",
        estadisticas["revisadas"] == 1
    )

    print("\n7. VALIDACIONES")

    verificar(
        "Consultar resena inexistente",
        obtener_resena(-1) is None
    )

    verificar_rechazo(
        "Rechazar negocio inexistente",
        lambda: guardar_resena(
            -1,
            original,
            registros[0]["aspectos"]
        )
    )

    verificar_rechazo(
        "Rechazar sentimiento invalido",
        lambda: revisar_resena(
            ids[0],
            "sentimiento_invalido"
        )
    )

    resultado_invalido = deepcopy(original)

    resultado_invalido["sector"] = "hotel"

    verificar_rechazo(
        "Rechazar sector incompatible",
        lambda: guardar_resena(
            negocio_id,
            resultado_invalido,
            registros[0]["aspectos"]
        )
    )

    print("\n8. INTEGRIDAD DE TRANSACCIONES")

    aspectos_invalidos = deepcopy(
        registros[0]["aspectos"]
    )

    aspectos_invalidos["aspectos"].append({
        "aspecto": "aspecto_invalido",
        "sentimiento": "categoria_inexistente",
        "puntuacion": 1,
        "menciones": 1,
        "expresiones_positivas": [],
        "expresiones_negativas": []
    })

    def contar_tablas():

        conexion = database.obtener_conexion()

        try:

            return {
                tabla: conexion.execute(
                    f"SELECT COUNT(*) FROM {tabla}"
                ).fetchone()[0]

                for tabla in (
                    "resenas",
                    "resena_aspectos",
                    "resena_coincidencias"
                )
            }

        finally:

            conexion.close()

    conteos_antes = contar_tablas()

    verificar_rechazo(
        "Rechazar almacenamiento incompleto",
        lambda: guardar_resena(
            negocio_id,
            original,
            aspectos_invalidos
        )
    )

    verificar(
        "Revertir transaccion completa",
        contar_tablas() == conteos_antes
    )

    print("\n9. NEGOCIOS DESACTIVADOS")

    desactivar_negocio(negocio_id)

    verificar_rechazo(
        "Impedir nuevas resenas en negocio inactivo",
        lambda: guardar_resena(
            negocio_id,
            original,
            registros[0]["aspectos"]
        )
    )

    verificar(
        "Conservar historial del negocio inactivo",
        len(
            obtener_resenas(
                negocio_id=negocio_id
            )
        ) == 4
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
            Path(carpeta)
            / "resenaia_pruebas.db"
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
