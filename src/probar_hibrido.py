import ast

from pathlib import Path

from clasificador import analizar_comentario
from modelo import cargar_modelo


BASE_DIR = Path(__file__).resolve().parent

CATEGORIAS = [
    "positivo",
    "negativo",
    "neutro",
    "mixto"
]

METODOS = [
    "lexico",
    "machine_learning",
    "hibrido_fijo",
    "hibrido_adaptativo"
]


def cargar_pruebas(nombre_archivo):

    ruta = BASE_DIR / nombre_archivo

    contenido = ruta.read_text(encoding="utf-8-sig")

    arbol = ast.parse(contenido)

    for nodo in arbol.body:

        if isinstance(nodo, ast.Assign):

            for variable in nodo.targets:

                if (
                    isinstance(variable, ast.Name)
                    and variable.id == "pruebas"
                ):

                    return ast.literal_eval(nodo.value)

    raise ValueError(
        f"No se encontraron las pruebas en {nombre_archivo}"
    )


def clasificar_hibrido_fijo(
    probabilidades,
    sentimiento_lexico
):

    puntuaciones = {}

    for categoria in CATEGORIAS:

        voto_lexico = (
            1.0
            if categoria == sentimiento_lexico
            else 0.0
        )

        puntuaciones[categoria] = round(
            probabilidades.get(categoria, 0.0) * 0.70
            +
            voto_lexico * 0.30,
            4
        )

    return max(
        puntuaciones,
        key=puntuaciones.get
    )


def evaluar_pruebas(pruebas, modelo, nombre):

    aciertos = {
        metodo: 0
        for metodo in METODOS
    }

    fallos = {
        metodo: []
        for metodo in METODOS
    }

    errores = 0

    revisiones = 0

    errores_adaptativos = 0

    errores_detectados = 0

    revisiones_correctas = 0

    print("\n" + "=" * 70)
    print(nombre)
    print("=" * 70)

    for numero, prueba in enumerate(pruebas, 1):

        comentario, sector, esperado = prueba

        try:

            resultado = analizar_comentario(
                comentario,
                sector,
                modelo
            )

            lexico = resultado["analisis_lexico"]

            ml = resultado["analisis_ml"]

            predicciones = {

                "lexico":
                    lexico["sentimiento"],

                "machine_learning":
                    ml["sentimiento"],

                "hibrido_fijo":
                    clasificar_hibrido_fijo(
                        ml["probabilidades"],
                        lexico["sentimiento"]
                    ),

                "hibrido_adaptativo":
                    resultado["sentimiento"]
            }

            print(f"\nPRUEBA {numero}")

            print(f"Comentario: {comentario}")

            print(f"Sector: {sector}")

            print(f"Esperado: {esperado}")

            for metodo, obtenido in predicciones.items():

                correcto = obtenido == esperado

                if correcto:

                    aciertos[metodo] += 1

                else:

                    fallos[metodo].append({
                        "comentario": comentario,
                        "esperado": esperado,
                        "obtenido": obtenido
                    })

                estado = (
                    "CORRECTO"
                    if correcto
                    else "INCORRECTO"
                )

                print(
                    f"{metodo}: {obtenido} - {estado}"
                )

            revision = resultado["requiere_revision"]

            adaptativo_correcto = (
                predicciones["hibrido_adaptativo"]
                == esperado
            )

            if revision:

                revisiones += 1

                if adaptativo_correcto:

                    revisiones_correctas += 1

            if not adaptativo_correcto:

                errores_adaptativos += 1

                if revision:

                    errores_detectados += 1

            print(f"Requiere revision: {revision}")

            print(f"Metodo: {resultado['metodo']}")

            print("-" * 70)

        except Exception as error:

            errores += 1

            print(f"\nERROR EN PRUEBA {numero}: {error}")

    total = len(pruebas)

    print("\n" + "=" * 70)
    print("RESUMEN COMPARATIVO")
    print("=" * 70)

    print(f"Total de pruebas: {total}")

    print(f"Errores de ejecucion: {errores}")

    for metodo in METODOS:

        cantidad = aciertos[metodo]

        porcentaje = (
            cantidad / total * 100
            if total else 0
        )

        print(f"\n{metodo.upper()}")

        print(f"Aciertos: {cantidad}/{total}")

        print(f"Exactitud: {porcentaje:.2f}%")

    print("\n" + "=" * 70)
    print("EVALUACION DE REVISION HUMANA")
    print("=" * 70)

    print(f"Comentarios marcados: {revisiones}")

    print(
        f"Clasificaciones incorrectas del adaptativo: "
        f"{errores_adaptativos}"
    )

    print(
        f"Errores marcados para revision: "
        f"{errores_detectados}"
    )

    print(
        f"Errores no detectados: "
        f"{errores_adaptativos - errores_detectados}"
    )

    print(
        f"Clasificaciones correctas marcadas: "
        f"{revisiones_correctas}"
    )

    if errores_adaptativos:

        deteccion = (
            errores_detectados
            / errores_adaptativos
            * 100
        )

        print(
            f"Porcentaje de errores detectados: "
            f"{deteccion:.2f}%"
        )

    if revisiones:

        precision_revision = (
            errores_detectados
            / revisiones
            * 100
        )

        print(
            f"Precision de las alertas: "
            f"{precision_revision:.2f}%"
        )

    print("\n" + "=" * 70)
    print("FALLOS DEL HIBRIDO ADAPTATIVO")
    print("=" * 70)

    for fallo in fallos["hibrido_adaptativo"]:

        print(f"\nComentario: {fallo['comentario']}")

        print(f"Esperado: {fallo['esperado']}")

        print(f"Obtenido: {fallo['obtenido']}")

    return aciertos, total


def main():

    print("=" * 70)
    print("RESEÑAIA 2.0")
    print("EVALUACION COMPARATIVA DE CLASIFICADORES")
    print("=" * 70)

    modelo = cargar_modelo()

    pruebas_originales = cargar_pruebas(
        "probar_lexico.py"
    )

    pruebas_nuevas = cargar_pruebas(
        "probar_lexico_real.py"
    )

    resultados_originales, total_originales = (
        evaluar_pruebas(
            pruebas_originales,
            modelo,
            "GRUPO 1: PRUEBAS ORIGINALES"
        )
    )

    resultados_nuevos, total_nuevos = (
        evaluar_pruebas(
            pruebas_nuevas,
            modelo,
            "GRUPO 2: COMENTARIOS NUEVOS"
        )
    )

    total_general = (
        total_originales + total_nuevos
    )

    print("\n" + "=" * 70)
    print("RESULTADOS GENERALES")
    print("=" * 70)

    print(f"Total de comentarios: {total_general}")

    for metodo in METODOS:

        aciertos = (
            resultados_originales[metodo]
            +
            resultados_nuevos[metodo]
        )

        porcentaje = (
            aciertos / total_general * 100
        )

        print(
            f"{metodo.upper()}: "
            f"{aciertos}/{total_general} "
            f"({porcentaje:.2f}%)"
        )

    print("=" * 70)


if __name__ == "__main__":
    main()
