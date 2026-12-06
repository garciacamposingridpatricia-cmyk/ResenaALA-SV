import csv
import io
import unittest

from unittest.mock import patch
from openpyxl import load_workbook

try:
    from . import exportaciones
    from . import reportes
    from .probar_reportes import (
        crear_resumen,
        crear_dashboard
    )
except ImportError:
    import exportaciones
    import reportes

    from probar_reportes import (
        crear_resumen,
        crear_dashboard
    )


def crear_reporte_prueba(vacio=False):

    resumen = (
        crear_resumen()
        if vacio
        else crear_resumen(
            positivas=1,
            negativas=1,
            pendientes=1
        )
    )

    datos = crear_dashboard(resumen)

    with patch.object(
        reportes,
        "obtener_dashboard",
        return_value=datos
    ):

        return reportes.generar_reporte()


def crear_opiniones_prueba():

    return [
        {
            "id": 1,
            "negocio_id": 1,
            "negocio": "Restaurante Prueba",
            "sector": "restaurante",
            "comentario": "Excelente atención",
            "sentimiento_original": "negativo",
            "sentimiento": "positivo",
            "puntuacion_hibrida": 0.85,
            "estado_revision": "revisada",
            "fecha_analisis": "2026-12-01 10:00:00"
        },
        {
            "id": 2,
            "negocio_id": 1,
            "negocio": "Restaurante Prueba",
            "sector": "restaurante",
            "comentario": "El servicio fue lento",
            "sentimiento_original": "negativo",
            "sentimiento": "negativo",
            "puntuacion_hibrida": 0.65,
            "estado_revision": "pendiente",
            "fecha_analisis": "2026-12-01 11:00:00"
        }
    ]


def leer_csv(contenido):

    memoria = io.StringIO(
        contenido.decode("utf-8-sig")
    )

    return list(
        csv.DictReader(
            memoria,
            delimiter=";"
        )
    )


class PruebasExportaciones(unittest.TestCase):

    def setUp(self):

        self.reporte = crear_reporte_prueba()

        self.opiniones = crear_opiniones_prueba()

    def abrir_excel(self, opiniones=None):

        if opiniones is None:

            opiniones = self.opiniones

        contenido = exportaciones.exportar_excel(
            self.reporte,
            opiniones
        )

        libro = load_workbook(
            io.BytesIO(contenido)
        )

        self.addCleanup(libro.close)

        return libro

    def test_01_periodo_completo(self):

        resultado = exportaciones.formatear_periodo({
            "inicio": "2026-11-01",
            "fin": "2026-11-30"
        })

        self.assertEqual(
            resultado,
            "Desde 2026-11-01 hasta 2026-11-30"
        )

    def test_02_periodo_sin_fechas(self):

        resultado = exportaciones.formatear_periodo({
            "inicio": None,
            "fin": None
        })

        self.assertEqual(
            resultado,
            "Todo el historial"
        )

    def test_03_periodo_fecha_inicial(self):

        resultado = exportaciones.formatear_periodo({
            "inicio": "2026-12-01",
            "fin": None
        })

        self.assertEqual(
            resultado,
            "Desde 2026-12-01"
        )

    def test_04_periodo_fecha_final(self):

        resultado = exportaciones.formatear_periodo({
            "inicio": None,
            "fin": "2026-12-31"
        })

        self.assertEqual(
            resultado,
            "Hasta 2026-12-31"
        )

    def test_05_nombre_archivo_pdf(self):

        nombre = exportaciones.generar_nombre_archivo(
            self.reporte,
            "pdf"
        )

        self.assertTrue(
            nombre.startswith("resenaia_")
        )

        self.assertTrue(
            nombre.endswith(".pdf")
        )

    def test_06_nombre_archivo_excel(self):

        nombre = exportaciones.generar_nombre_archivo(
            self.reporte,
            "xlsx"
        )

        self.assertTrue(
            nombre.endswith(".xlsx")
        )

    def test_07_nombre_archivo_csv(self):

        nombre = exportaciones.generar_nombre_archivo(
            self.reporte,
            "csv"
        )

        self.assertTrue(
            nombre.endswith(".csv")
        )

    def test_08_extension_invalida(self):

        with self.assertRaises(ValueError):

            exportaciones.generar_nombre_archivo(
                self.reporte,
                "exe"
            )

    def test_09_nombre_archivo_seguro(self):

        self.reporte["negocio"] = (
            "Restaurante / Prueba: 2026"
        )

        nombre = exportaciones.generar_nombre_archivo(
            self.reporte,
            "pdf"
        )

        self.assertNotIn("/", nombre)
        self.assertNotIn(":", nombre)

    def test_10_proteccion_formulas(self):

        valores = [
            "=1+1",
            "+SUM(A1:A2)",
            "-1+2",
            "@SUM(A1:A2)",
            "   =1+1",
            "\t=1+1",
            "\r=1+1",
            "\n=1+1"
        ]

        for valor in valores:

            with self.subTest(valor=valor):

                resultado = exportaciones.proteger_texto(
                    valor
                )

                self.assertTrue(
                    resultado.startswith("'")
                )

    def test_11_texto_normal(self):

        texto = "Excelente atención"

        self.assertEqual(
            exportaciones.proteger_texto(texto),
            texto
        )

    def test_12_valores_numericos(self):

        self.assertEqual(
            exportaciones.proteger_texto(123),
            123
        )

        self.assertIsNone(
            exportaciones.proteger_texto(None)
        )

    def test_13_limpiar_caracteres_excel(self):

        resultado = exportaciones.limpiar_texto_excel(
            "Hola\x00mundo"
        )

        self.assertEqual(
            resultado,
            "Holamundo"
        )

    def test_14_serializar_listas(self):

        resultado = exportaciones.limpiar_texto_excel(
            ["revision_pendiente", "opinion_negativa"]
        )

        self.assertIsInstance(
            resultado,
            str
        )

        self.assertIn(
            "revision_pendiente",
            resultado
        )

    def test_15_csv_tipo_bytes(self):

        resultado = exportaciones.exportar_csv(
            self.reporte,
            self.opiniones
        )

        self.assertIsInstance(
            resultado,
            bytes
        )

    def test_16_csv_codificacion(self):

        resultado = exportaciones.exportar_csv(
            self.reporte,
            self.opiniones
        )

        self.assertTrue(
            resultado.startswith(b"\xef\xbb\xbf")
        )

        self.assertIn(
            "Excelente atención",
            resultado.decode("utf-8-sig")
        )

    def test_17_csv_encabezados(self):

        contenido = exportaciones.exportar_csv(
            self.reporte,
            self.opiniones
        )

        memoria = io.StringIO(
            contenido.decode("utf-8-sig")
        )

        lector = csv.DictReader(
            memoria,
            delimiter=";"
        )

        self.assertEqual(
            lector.fieldnames,
            exportaciones.CAMPOS_OPINIONES
        )

    def test_18_csv_cantidad_opiniones(self):

        contenido = exportaciones.exportar_csv(
            self.reporte,
            self.opiniones
        )

        filas = leer_csv(contenido)

        self.assertEqual(
            len(filas),
            2
        )

    def test_19_csv_sentimiento_corregido(self):

        contenido = exportaciones.exportar_csv(
            self.reporte,
            self.opiniones
        )

        filas = leer_csv(contenido)

        self.assertEqual(
            filas[0]["sentimiento_original"],
            "negativo"
        )

        self.assertEqual(
            filas[0]["sentimiento"],
            "positivo"
        )

    def test_20_csv_sin_opiniones(self):

        contenido = exportaciones.exportar_csv(
            self.reporte,
            []
        )

        filas = leer_csv(contenido)

        self.assertEqual(filas, [])

        self.assertIn(
            "comentario",
            contenido.decode("utf-8-sig")
        )

    def test_21_csv_caracteres_especiales(self):

        comentario = (
            'Comida excelente; "muy buena"\n'
            "Volvería nuevamente."
        )

        self.opiniones[0]["comentario"] = comentario

        contenido = exportaciones.exportar_csv(
            self.reporte,
            self.opiniones
        )

        filas = leer_csv(contenido)

        self.assertEqual(
            filas[0]["comentario"],
            comentario
        )

    def test_22_csv_proteccion_formula(self):

        self.opiniones[0]["comentario"] = "=1+1"

        contenido = exportaciones.exportar_csv(
            self.reporte,
            self.opiniones
        )

        filas = leer_csv(contenido)

        self.assertEqual(
            filas[0]["comentario"],
            "'=1+1"
        )

    def test_23_excel_tipo_bytes(self):

        resultado = exportaciones.exportar_excel(
            self.reporte,
            self.opiniones
        )

        self.assertIsInstance(
            resultado,
            bytes
        )

        self.assertTrue(
            resultado.startswith(b"PK")
        )

    def test_24_excel_hojas(self):

        libro = self.abrir_excel()

        esperadas = [
            "Resumen",
            "Sentimientos",
            "Evolución",
            "Negocios",
            "Aspectos",
            "Fortalezas",
            "Debilidades",
            "Recomendaciones",
            "Opiniones",
            "Alertas",
            "Metodología"
        ]

        self.assertEqual(
            libro.sheetnames,
            esperadas
        )

    def test_25_excel_cantidad_opiniones(self):

        libro = self.abrir_excel()

        hoja = libro["Opiniones"]

        self.assertEqual(
            hoja.max_row,
            3
        )

        self.assertEqual(
            hoja.max_column,
            10
        )

    def test_26_excel_sentimiento_corregido(self):

        libro = self.abrir_excel()

        hoja = libro["Opiniones"]

        self.assertEqual(
            hoja["F2"].value,
            "negativo"
        )

        self.assertEqual(
            hoja["G2"].value,
            "positivo"
        )

    def test_27_excel_grafico(self):

        libro = self.abrir_excel()

        hoja = libro["Sentimientos"]

        self.assertEqual(
            len(hoja._charts),
            1
        )

    def test_28_excel_filtros(self):

        libro = self.abrir_excel()

        hoja = libro["Opiniones"]

        self.assertEqual(
            hoja.auto_filter.ref,
            "A1:J3"
        )

    def test_29_excel_encabezado_fijo(self):

        libro = self.abrir_excel()

        self.assertEqual(
            libro["Opiniones"].freeze_panes,
            "A2"
        )

    def test_30_excel_proteccion_formula(self):

        self.opiniones[0]["comentario"] = "=1+1"

        libro = self.abrir_excel()

        celda = libro["Opiniones"]["E2"]

        self.assertNotEqual(
            celda.data_type,
            "f"
        )

        self.assertEqual(
            celda.value,
            "'=1+1"
        )

    def test_31_excel_sin_datos(self):

        self.reporte = crear_reporte_prueba(
            vacio=True
        )

        libro = self.abrir_excel(
            opiniones=[]
        )

        self.assertEqual(
            libro["Opiniones"].max_row,
            1
        )

        self.assertEqual(
            len(libro["Sentimientos"]._charts),
            0
        )

    def test_32_excel_caracteres_especiales(self):

        comentario = (
            "Excelente atención, comida y café."
        )

        self.opiniones[0]["comentario"] = comentario

        libro = self.abrir_excel()

        self.assertEqual(
            libro["Opiniones"]["E2"].value,
            comentario
        )

    def test_33_pdf_tipo_bytes(self):

        resultado = exportaciones.exportar_pdf(
            self.reporte
        )

        self.assertIsInstance(
            resultado,
            bytes
        )

    def test_34_pdf_encabezado(self):

        resultado = exportaciones.exportar_pdf(
            self.reporte
        )

        self.assertTrue(
            resultado.startswith(b"%PDF")
        )

    def test_35_pdf_finalizacion(self):

        resultado = exportaciones.exportar_pdf(
            self.reporte
        )

        self.assertTrue(
            resultado.rstrip().endswith(b"%%EOF")
        )

    def test_36_pdf_sin_datos(self):

        reporte = crear_reporte_prueba(
            vacio=True
        )

        resultado = exportaciones.exportar_pdf(
            reporte
        )

        self.assertTrue(
            resultado.startswith(b"%PDF")
        )

    def test_37_pdf_caracteres_especiales(self):

        self.reporte["negocio"] = (
            "Café & Restaurante <Prueba>"
        )

        resultado = exportaciones.exportar_pdf(
            self.reporte
        )

        self.assertTrue(
            resultado.startswith(b"%PDF")
        )

    def test_38_pdf_grafico_sin_datos(self):

        resultado = exportaciones.crear_grafico_sentimientos(
            [
                {
                    "sentimiento": "positivo",
                    "cantidad": 0,
                    "porcentaje": 0
                }
            ]
        )

        self.assertIsNone(resultado)

    def test_39_pdf_grafico_con_datos(self):

        resultado = exportaciones.crear_grafico_sentimientos(
            self.reporte["distribucion"]
        )

        self.assertIsNotNone(resultado)

    def test_40_transferencia_filtros(self):

        self.reporte["negocio_id"] = 1

        self.reporte["periodo"]["inicio"] = (
            "2026-11-01"
        )

        self.reporte["periodo"]["fin"] = (
            "2026-11-30"
        )

        with patch.object(
            exportaciones,
            "obtener_opiniones_exportacion",
            return_value=self.opiniones
        ) as consulta:

            resultado = exportaciones.obtener_opiniones_reporte(
                self.reporte
            )

            consulta.assert_called_once_with(
                negocio_id=1,
                fecha_inicio="2026-11-01",
                fecha_fin="2026-11-30"
            )

        self.assertEqual(
            resultado,
            self.opiniones
        )

    def test_41_csv_sin_limite_diez(self):

        opiniones = [
            {
                **self.opiniones[0],
                "id": indice
            }
            for indice in range(1, 26)
        ]

        contenido = exportaciones.exportar_csv(
            self.reporte,
            opiniones
        )

        self.assertEqual(
            len(leer_csv(contenido)),
            25
        )

    def test_42_excel_sin_limite_diez(self):

        opiniones = [
            {
                **self.opiniones[0],
                "id": indice
            }
            for indice in range(1, 26)
        ]

        libro = self.abrir_excel(
            opiniones=opiniones
        )

        self.assertEqual(
            libro["Opiniones"].max_row,
            26
        )

    def test_43_csv_consulta_automatica(self):

        with patch.object(
            exportaciones,
            "obtener_opiniones_reporte",
            return_value=self.opiniones
        ) as consulta:

            contenido = exportaciones.exportar_csv(
                self.reporte
            )

            consulta.assert_called_once_with(
                self.reporte
            )

        self.assertEqual(
            len(leer_csv(contenido)),
            2
        )

    def test_44_excel_consulta_automatica(self):

        with patch.object(
            exportaciones,
            "obtener_opiniones_reporte",
            return_value=self.opiniones
        ) as consulta:

            contenido = exportaciones.exportar_excel(
                self.reporte
            )

            consulta.assert_called_once_with(
                self.reporte
            )

        libro = load_workbook(
            io.BytesIO(contenido)
        )

        self.addCleanup(libro.close)

        self.assertEqual(
            libro["Opiniones"].max_row,
            3
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
