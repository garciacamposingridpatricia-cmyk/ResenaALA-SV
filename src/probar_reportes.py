
import unittest

from datetime import date
from unittest.mock import patch

try:
    from . import reportes
except ImportError:
    import reportes


def crear_resumen(
    positivas=0,
    negativas=0,
    neutras=0,
    mixtas=0,
    sin_clasificar=0,
    pendientes=0
):

    total = (
        positivas
        + negativas
        + neutras
        + mixtas
        + sin_clasificar
    )

    resumen = {
        "total_resenas": total,
        "positivas": positivas,
        "negativas": negativas,
        "neutras": neutras,
        "mixtas": mixtas,
        "sin_clasificar": sin_clasificar,
        "pendientes_revision": pendientes,
        "revisadas": 0,
        "total_negocios": 1,
        "negocios_activos": 1,
        "negocios_inactivos": 0,
        "promedio_puntuacion": (
            0.75 if total else None
        )
    }

    for categoria in [
        "positivas",
        "negativas",
        "neutras",
        "mixtas"
    ]:

        resumen[f"porcentaje_{categoria}"] = (
            round(resumen[categoria] / total * 100, 2)
            if total else 0.0
        )

    return resumen


def crear_aspecto(
    aspecto,
    positivas=0,
    negativas=0,
    neutras=0,
    mixtas=0
):

    total = (
        positivas
        + negativas
        + neutras
        + mixtas
    )

    return {
        "aspecto": aspecto,
        "total": total,
        "menciones": total,
        "positivas": positivas,
        "negativas": negativas,
        "neutras": neutras,
        "mixtas": mixtas,
        "porcentaje_positivo": (
            positivas / total * 100
            if total else 0.0
        ),
        "porcentaje_negativo": (
            negativas / total * 100
            if total else 0.0
        ),
        "puntuacion_promedio": 0.0
    }


def crear_dashboard(resumen):

    distribucion = []

    equivalencias = {
        "positivo": "positivas",
        "negativo": "negativas",
        "neutro": "neutras",
        "mixto": "mixtas",
        "sin_clasificar": "sin_clasificar"
    }

    total = resumen["total_resenas"]

    for sentimiento, campo in equivalencias.items():

        cantidad = resumen[campo]

        distribucion.append({
            "sentimiento": sentimiento,
            "cantidad": cantidad,
            "porcentaje": (
                round(cantidad / total * 100, 2)
                if total else 0.0
            )
        })

    return {
        "resumen": resumen,
        "distribucion": distribucion,
        "evolucion": [],
        "comparacion": [],
        "aspectos": [],
        "fortalezas": [],
        "debilidades": [],
        "opiniones_recientes": [],
        "alertas": []
    }


class PruebasReportes(unittest.TestCase):

    def test_01_sin_datos(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen()
        )

        self.assertEqual(
            resultado["nivel"],
            "sin_datos"
        )

        self.assertFalse(
            resultado["muestra_suficiente"]
        )

    def test_02_muestra_insuficiente(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(positivas=9)
        )

        self.assertEqual(
            resultado["nivel"],
            "muestra_insuficiente"
        )

    def test_03_muestra_minima(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(positivas=10)
        )

        self.assertTrue(
            resultado["muestra_suficiente"]
        )

    def test_04_muy_favorable(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=85,
                negativas=5,
                neutras=10
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "muy_favorable"
        )

    def test_05_limite_muy_favorable(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=80,
                negativas=10,
                neutras=10
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "muy_favorable"
        )

    def test_06_favorable(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=70,
                negativas=20,
                neutras=10
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "favorable"
        )

    def test_07_limite_favorable(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=60,
                negativas=25,
                neutras=15
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "favorable"
        )

    def test_08_percepcion_variable(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=45,
                negativas=30,
                neutras=15,
                mixtas=10
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "variable"
        )

    def test_09_atencion_prioritaria(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=30,
                negativas=60,
                neutras=10
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "atencion_prioritaria"
        )

    def test_10_limite_atencion_prioritaria(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=60,
                negativas=40
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "atencion_prioritaria"
        )

    def test_11_opiniones_sin_clasificar(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=8,
                sin_clasificar=20
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "muestra_insuficiente"
        )

    def test_12_porcentaje_sobre_clasificadas(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                positivas=8,
                negativas=1,
                neutras=1,
                sin_clasificar=10
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "muy_favorable"
        )

    def test_13_todas_sin_clasificar(self):

        resultado = reportes.evaluar_resultados(
            crear_resumen(
                sin_clasificar=20
            )
        )

        self.assertEqual(
            resultado["nivel"],
            "muestra_insuficiente"
        )

    def test_14_resumen_ejecutivo_sin_datos(self):

        resumen = crear_resumen()

        texto = reportes.generar_resumen_ejecutivo(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        self.assertIn(
            "no se encontraron opiniones",
            texto
        )

    def test_15_resumen_ejecutivo_porcentajes(self):

        resumen = crear_resumen(
            positivas=80,
            negativas=20
        )

        texto = reportes.generar_resumen_ejecutivo(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        self.assertIn("80.00%", texto)
        self.assertIn("20.00%", texto)

    def test_16_resumen_ejecutivo_aspectos(self):

        resumen = crear_resumen(
            positivas=15,
            negativas=5
        )

        fortalezas = [
            crear_aspecto(
                "comida",
                positivas=10
            )
        ]

        debilidades = [
            crear_aspecto(
                "servicio",
                negativas=5
            )
        ]

        texto = reportes.generar_resumen_ejecutivo(
            resumen,
            reportes.evaluar_resultados(resumen),
            fortalezas,
            debilidades
        )

        self.assertIn("comida", texto)
        self.assertIn("servicio", texto)

    def test_17_resumen_revisiones_pendientes(self):

        resumen = crear_resumen(
            positivas=10,
            pendientes=3
        )

        texto = reportes.generar_resumen_ejecutivo(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        self.assertIn(
            "3 opiniones pendientes",
            texto
        )

    def test_18_resumen_sin_clasificar(self):

        resumen = crear_resumen(
            positivas=10,
            sin_clasificar=2
        )

        texto = reportes.generar_resumen_ejecutivo(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        self.assertIn(
            "2 opiniones sin clasificar",
            texto
        )

    def test_19_recomendaciones_sin_datos(self):

        resumen = crear_resumen()

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        self.assertEqual(len(resultado), 1)

        self.assertEqual(
            resultado[0]["titulo"],
            "Recopilar opiniones"
        )

    def test_20_recomendacion_muestra_pequena(self):

        resumen = crear_resumen(
            positivas=3
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        titulos = [
            item["titulo"]
            for item in resultado
        ]

        self.assertIn(
            "Ampliar la cantidad de opiniones",
            titulos
        )

    def test_21_prioridad_revision_humana(self):

        resumen = crear_resumen(
            positivas=20,
            pendientes=4
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        self.assertEqual(
            resultado[0]["prioridad"],
            "alta"
        )

        self.assertEqual(
            resultado[0]["titulo"],
            "Completar las revisiones pendientes"
        )

    def test_22_recomendacion_opiniones_negativas(self):

        resumen = crear_resumen(
            positivas=20,
            negativas=30
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        recomendacion = next(
            item for item in resultado
            if item["titulo"] ==
            "Dar seguimiento a opiniones negativas"
        )

        self.assertEqual(
            recomendacion["prioridad"],
            "alta"
        )

    def test_23_recomendacion_aspecto_negativo(self):

        resumen = crear_resumen(
            positivas=10,
            negativas=10
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            [
                crear_aspecto(
                    "limpieza",
                    positivas=2,
                    negativas=8
                )
            ]
        )

        recomendacion = next(
            item for item in resultado
            if item["aspecto"] == "limpieza"
        )

        self.assertEqual(
            recomendacion["prioridad"],
            "alta"
        )

        self.assertIn(
            "limpieza",
            recomendacion["descripcion"]
        )

    def test_24_recomendacion_aspecto_positivo(self):

        resumen = crear_resumen(
            positivas=20
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [
                crear_aspecto(
                    "atencion",
                    positivas=10
                )
            ],
            []
        )

        recomendacion = next(
            item for item in resultado
            if item["aspecto"] == "atencion"
        )

        self.assertEqual(
            recomendacion["titulo"],
            "Conservar: Atención"
        )

        self.assertEqual(
            recomendacion["prioridad"],
            "baja"
        )

    def test_25_recomendacion_aspecto_desconocido(self):

        resumen = crear_resumen(
            negativas=10
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            [
                crear_aspecto(
                    "otro_aspecto",
                    negativas=5
                )
            ]
        )

        recomendacion = next(
            item for item in resultado
            if item["aspecto"] == "otro_aspecto"
        )

        self.assertIn(
            "Investigar",
            recomendacion["descripcion"]
        )

    def test_26_recomendacion_sin_clasificar(self):

        resumen = crear_resumen(
            positivas=10,
            sin_clasificar=5
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [],
            []
        )

        self.assertTrue(
            any(
                item["titulo"] ==
                "Clasificar opiniones pendientes"
                for item in resultado
            )
        )

    def test_27_orden_prioridades(self):

        resumen = crear_resumen(
            positivas=20,
            negativas=20,
            pendientes=5
        )

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            [
                crear_aspecto(
                    "comida",
                    positivas=10
                )
            ],
            [
                crear_aspecto(
                    "servicio",
                    negativas=10
                )
            ]
        )

        prioridades = {
            "alta": 0,
            "media": 1,
            "baja": 2
        }

        valores = [
            prioridades[item["prioridad"]]
            for item in resultado
        ]

        self.assertEqual(
            valores,
            sorted(valores)
        )

    def test_28_limite_recomendaciones_aspectos(self):

        resumen = crear_resumen(
            positivas=50,
            negativas=50
        )

        fortalezas = [
            crear_aspecto(
                f"fortaleza_{i}",
                positivas=5
            )
            for i in range(10)
        ]

        debilidades = [
            crear_aspecto(
                f"debilidad_{i}",
                negativas=5
            )
            for i in range(10)
        ]

        resultado = reportes.generar_recomendaciones(
            resumen,
            reportes.evaluar_resultados(resumen),
            fortalezas,
            debilidades
        )

        positivas = [
            item for item in resultado
            if item["titulo"].startswith("Conservar:")
        ]

        negativas = [
            item for item in resultado
            if item["titulo"].startswith("Revisar:")
        ]

        self.assertEqual(len(positivas), 3)
        self.assertEqual(len(negativas), 5)

    def test_29_normalizar_fecha(self):

        self.assertEqual(
            reportes.normalizar_fecha("2026-12-01"),
            "2026-12-01"
        )

        self.assertEqual(
            reportes.normalizar_fecha(
                date(2026, 12, 1)
            ),
            "2026-12-01"
        )

        self.assertIsNone(
            reportes.normalizar_fecha(None)
        )

    def test_30_fecha_invalida(self):

        with self.assertRaises(ValueError):

            reportes.normalizar_fecha(
                "2026-02-30"
            )

        with self.assertRaises(ValueError):

            reportes.normalizar_fecha(
                "fecha incorrecta"
            )

    def test_31_rango_invalido(self):

        with self.assertRaises(ValueError):

            reportes.generar_reporte(
                fecha_inicio="2026-12-31",
                fecha_fin="2026-12-01"
            )

    def test_32_identificador_invalido(self):

        for valor in [
            0,
            -1,
            True,
            "1",
            1.5
        ]:

            with self.subTest(valor=valor):

                with self.assertRaises(ValueError):

                    reportes.generar_reporte(
                        negocio_id=valor
                    )

    def test_33_negocio_inexistente(self):

        with patch.object(
            reportes,
            "obtener_negocio",
            return_value=None
        ):

            with self.assertRaises(ValueError):

                reportes.generar_reporte(
                    negocio_id=999
                )

    def test_34_reporte_general(self):

        datos = crear_dashboard(
            crear_resumen(
                positivas=20,
                negativas=5
            )
        )

        with patch.object(
            reportes,
            "obtener_dashboard",
            return_value=datos
        ):

            resultado = reportes.generar_reporte()

        self.assertEqual(
            resultado["tipo"],
            "general"
        )

        self.assertEqual(
            resultado["negocio"],
            "Todos los negocios"
        )

        self.assertEqual(
            resultado["resumen"]["total_resenas"],
            25
        )

    def test_35_reporte_individual(self):

        datos = crear_dashboard(
            crear_resumen(
                positivas=15
            )
        )

        negocio = {
            "id": 1,
            "nombre": "Restaurante Prueba",
            "activo": 1
        }

        with patch.object(
            reportes,
            "obtener_negocio",
            return_value=negocio
        ):

            with patch.object(
                reportes,
                "obtener_dashboard",
                return_value=datos
            ):

                resultado = reportes.generar_reporte(
                    negocio_id=1
                )

        self.assertEqual(
            resultado["tipo"],
            "individual"
        )

        self.assertEqual(
            resultado["negocio"],
            "Restaurante Prueba"
        )

        self.assertEqual(
            resultado["negocio_id"],
            1
        )

    def test_36_reporte_negocio_inactivo(self):

        datos = crear_dashboard(
            crear_resumen(
                positivas=10
            )
        )

        negocio = {
            "id": 2,
            "nombre": "Negocio Inactivo",
            "activo": 0
        }

        with patch.object(
            reportes,
            "obtener_negocio",
            return_value=negocio
        ):

            with patch.object(
                reportes,
                "obtener_dashboard",
                return_value=datos
            ):

                resultado = reportes.generar_reporte(
                    negocio_id=2
                )

        self.assertEqual(
            resultado["negocio"],
            "Negocio Inactivo"
        )

    def test_37_transferencia_filtros(self):

        datos = crear_dashboard(
            crear_resumen()
        )

        with patch.object(
            reportes,
            "obtener_dashboard",
            return_value=datos
        ) as consulta:

            resultado = reportes.generar_reporte(
                fecha_inicio="2026-11-01",
                fecha_fin="2026-11-30",
                agrupacion="mes"
            )

            consulta.assert_called_once_with(
                negocio_id=None,
                fecha_inicio="2026-11-01",
                fecha_fin="2026-11-30",
                agrupacion="mes"
            )

        self.assertEqual(
            resultado["periodo"]["agrupacion"],
            "mes"
        )

    def test_38_estructura_reporte(self):

        datos = crear_dashboard(
            crear_resumen()
        )

        with patch.object(
            reportes,
            "obtener_dashboard",
            return_value=datos
        ):

            resultado = reportes.generar_reporte()

        campos = {
            "titulo",
            "sistema",
            "tipo",
            "negocio",
            "negocio_id",
            "fecha_generacion",
            "zona_horaria",
            "periodo",
            "evaluacion",
            "resumen_ejecutivo",
            "recomendaciones",
            "resumen",
            "distribucion",
            "evolucion",
            "comparacion",
            "aspectos",
            "fortalezas",
            "debilidades",
            "opiniones_recientes",
            "alertas",
            "limitaciones"
        }

        self.assertEqual(
            set(resultado.keys()),
            campos
        )

    def test_39_limitaciones_reporte(self):

        datos = crear_dashboard(
            crear_resumen()
        )

        with patch.object(
            reportes,
            "obtener_dashboard",
            return_value=datos
        ):

            resultado = reportes.generar_reporte()

        self.assertEqual(
            len(resultado["limitaciones"]),
            6
        )

        self.assertEqual(
            resultado["zona_horaria"],
            "UTC"
        )

    def test_40_reporte_completo_sin_datos(self):

        datos = crear_dashboard(
            crear_resumen()
        )

        with patch.object(
            reportes,
            "obtener_dashboard",
            return_value=datos
        ):

            resultado = reportes.generar_reporte()

        self.assertEqual(
            resultado["evaluacion"]["nivel"],
            "sin_datos"
        )

        self.assertEqual(
            resultado["resumen"]["total_resenas"],
            0
        )

        self.assertEqual(
            resultado["fortalezas"],
            []
        )

        self.assertEqual(
            resultado["debilidades"],
            []
        )

        self.assertEqual(
            resultado["recomendaciones"][0]["titulo"],
            "Recopilar opiniones"
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
