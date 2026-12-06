
import sqlite3
import tempfile
import unittest

from pathlib import Path

try:
    from . import estadisticas
except ImportError:
    import estadisticas


class PruebasEstadisticas(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.temporal = tempfile.TemporaryDirectory()

        cls.ruta = Path(
            cls.temporal.name
        ) / "pruebas_estadisticas.db"

        cls.conexion_original = estadisticas.obtener_conexion

        conexion = sqlite3.connect(cls.ruta)

        conexion.executescript("""
            CREATE TABLE negocios (
                id INTEGER PRIMARY KEY,
                nombre TEXT,
                sector TEXT,
                activo INTEGER
            );

            CREATE TABLE categorias (
                id INTEGER PRIMARY KEY,
                codigo TEXT
            );

            CREATE TABLE resenas (
                id INTEGER PRIMARY KEY,
                negocio_id INTEGER,
                comentario TEXT,
                sector TEXT,
                sentimiento_id INTEGER,
                sentimiento_corregido_id INTEGER,
                puntuacion_hibrida REAL,
                estado_revision TEXT,
                fecha_analisis TEXT
            );

            CREATE TABLE resena_aspectos (
                id INTEGER PRIMARY KEY,
                resena_id INTEGER,
                aspecto TEXT,
                sentimiento_id INTEGER,
                puntuacion REAL,
                menciones INTEGER
            );
        """)

        conexion.executemany("""
            INSERT INTO categorias VALUES (?, ?)
        """, [
            (1, "positivo"),
            (2, "negativo"),
            (3, "neutro"),
            (4, "mixto")
        ])

        conexion.executemany("""
            INSERT INTO negocios VALUES (?, ?, ?, ?)
        """, [
            (1, "Restaurante Prueba", "restaurante", 1),
            (2, "Hotel Prueba", "hotel", 1),
            (3, "Comercio Prueba", "comercio", 0),
            (4, "Negocio sin opiniones", "servicios", 1)
        ])

        conexion.executemany("""
            INSERT INTO resenas
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                1, 1, "Excelente comida",
                "restaurante", 1, None, 0.90,
                "no_requerida", "2026-11-01 10:00:00"
            ),
            (
                2, 1, "Servicio horrible",
                "restaurante", 2, None, 0.85,
                "no_requerida", "2026-11-02 10:00:00"
            ),
            (
                3, 1, "Abren a las ocho",
                "restaurante", 3, None, 0.70,
                "no_requerida", "2026-11-03 10:00:00"
            ),
            (
                4, 1, "Buena comida pero cara",
                "restaurante", 4, None, 0.65,
                "pendiente", "2026-11-04 10:00:00"
            ),
            (
                5, 2, "Me encanto el hotel",
                "hotel", 2, 1, 0.35,
                "revisada", "2026-11-05 10:00:00"
            ),
            (
                6, 2, "Excelente habitacion",
                "hotel", 1, None, 0.95,
                "no_requerida", "2026-11-06 10:00:00"
            ),
            (
                7, 2, "Muy mala limpieza",
                "hotel", 2, None, 0.80,
                "pendiente", "2026-11-07 10:00:00"
            ),
            (
                8, 3, "Buena atencion",
                "comercio", 1, None, 0.75,
                "no_requerida", "2026-12-01 10:00:00"
            ),
            (
                9, 3, "El local tiene dos entradas",
                "comercio", 3, None, 0.60,
                "no_requerida", "2026-12-02 10:00:00"
            ),
            (
                10, 3, "Opinion sin clasificar",
                "comercio", None, None, None,
                "sin_evaluar", "2026-12-03 10:00:00"
            )
        ])

        conexion.executemany("""
            INSERT INTO resena_aspectos
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, 1, "comida", 1, 3.0, 1),
            (2, 2, "servicio", 2, -3.0, 1),
            (3, 4, "comida", 1, 2.0, 1),
            (4, 4, "precio", 2, -2.0, 1),
            (5, 6, "habitacion", 1, 3.0, 1),
            (6, 7, "limpieza", 2, -3.0, 1),
            (7, 8, "atencion", 1, 2.0, 2)
        ])

        conexion.commit()
        conexion.close()

        def obtener_conexion_temporal():

            conexion = sqlite3.connect(cls.ruta)

            conexion.row_factory = sqlite3.Row

            return conexion

        estadisticas.obtener_conexion = (
            obtener_conexion_temporal
        )

        cls.addClassCleanup(cls.temporal.cleanup)

        cls.addClassCleanup(
            setattr,
            estadisticas,
            "obtener_conexion",
            cls.conexion_original
        )

    def test_01_total_negocios(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["total_negocios"], 4)

    def test_02_negocios_activos(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["negocios_activos"], 3)

    def test_03_negocios_inactivos(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["negocios_inactivos"], 1)

    def test_04_total_resenas(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["total_resenas"], 10)

    def test_05_distribucion_sentimientos(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["positivas"], 4)
        self.assertEqual(resumen["negativas"], 2)
        self.assertEqual(resumen["neutras"], 2)
        self.assertEqual(resumen["mixtas"], 1)
        self.assertEqual(resumen["sin_clasificar"], 1)

    def test_06_porcentajes(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["porcentaje_positivas"], 40)
        self.assertEqual(resumen["porcentaje_negativas"], 20)
        self.assertEqual(resumen["porcentaje_neutras"], 20)
        self.assertEqual(resumen["porcentaje_mixtas"], 10)

    def test_07_revisiones_pendientes(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["pendientes_revision"], 2)

    def test_08_resenas_revisadas(self):

        resumen = estadisticas.obtener_resumen_general()

        self.assertEqual(resumen["revisadas"], 1)

    def test_09_promedio_puntuacion(self):

        resumen = estadisticas.obtener_resumen_general()

        esperado = round(
            sum([
                0.90, 0.85, 0.70,
                0.65, 0.35, 0.95,
                0.80, 0.75, 0.60
            ]) / 9,
            4
        )

        self.assertAlmostEqual(
            resumen["promedio_puntuacion"],
            esperado,
            places=4
        )

    def test_10_filtro_negocio(self):

        resumen = estadisticas.obtener_resumen_general(
            negocio_id=1
        )

        self.assertEqual(resumen["total_resenas"], 4)
        self.assertEqual(resumen["total_negocios"], 1)

    def test_11_filtro_fecha_inicio(self):

        resumen = estadisticas.obtener_resumen_general(
            fecha_inicio="2026-12-01"
        )

        self.assertEqual(resumen["total_resenas"], 3)

    def test_12_filtro_fecha_fin(self):

        resumen = estadisticas.obtener_resumen_general(
            fecha_fin="2026-11-30"
        )

        self.assertEqual(resumen["total_resenas"], 7)

    def test_13_rango_fechas(self):

        resumen = estadisticas.obtener_resumen_general(
            fecha_inicio="2026-11-02",
            fecha_fin="2026-11-04"
        )

        self.assertEqual(resumen["total_resenas"], 3)

    def test_14_filtros_combinados(self):

        resumen = estadisticas.obtener_resumen_general(
            negocio_id=1,
            fecha_inicio="2026-11-02",
            fecha_fin="2026-11-03"
        )

        self.assertEqual(resumen["total_resenas"], 2)

    def test_15_sentimiento_corregido(self):

        opiniones = estadisticas.obtener_opiniones_recientes(
            negocio_id=2
        )

        opinion = next(
            fila for fila in opiniones
            if fila["id"] == 5
        )

        self.assertEqual(
            opinion["sentimiento_original"],
            "negativo"
        )

        self.assertEqual(
            opinion["sentimiento"],
            "positivo"
        )

    def test_16_distribucion_total(self):

        distribucion = (
            estadisticas.obtener_distribucion_sentimientos()
        )

        self.assertEqual(
            sum(fila["cantidad"] for fila in distribucion),
            10
        )

        self.assertAlmostEqual(
            sum(fila["porcentaje"] for fila in distribucion),
            100.0
        )

    def test_17_evolucion_diaria(self):

        evolucion = estadisticas.obtener_evolucion_temporal(
            agrupacion="dia"
        )

        self.assertEqual(len(evolucion), 10)

        self.assertEqual(
            sum(fila["total"] for fila in evolucion),
            10
        )

    def test_18_evolucion_mensual(self):

        evolucion = estadisticas.obtener_evolucion_temporal(
            agrupacion="mes"
        )

        self.assertEqual(len(evolucion), 2)
        self.assertEqual(evolucion[0]["total"], 7)
        self.assertEqual(evolucion[1]["total"], 3)

    def test_19_agrupacion_invalida(self):

        with self.assertRaises(ValueError):

            estadisticas.obtener_evolucion_temporal(
                agrupacion="semana"
            )

    def test_20_comparacion_negocios(self):

        negocios = estadisticas.obtener_comparacion_negocios()

        self.assertEqual(len(negocios), 4)

        self.assertEqual(
            sum(fila["total"] for fila in negocios),
            10
        )

    def test_21_comparacion_activos(self):

        negocios = estadisticas.obtener_comparacion_negocios(
            solo_activos=True
        )

        self.assertEqual(len(negocios), 3)

        self.assertTrue(
            all(fila["activo"] == 1 for fila in negocios)
        )

    def test_22_negocio_inactivo_con_historial(self):

        resumen = estadisticas.obtener_resumen_general(
            negocio_id=3
        )

        self.assertEqual(resumen["total_resenas"], 3)
        self.assertEqual(resumen["negocios_inactivos"], 1)

    def test_23_negocio_sin_opiniones(self):

        resumen = estadisticas.obtener_resumen_general(
            negocio_id=4
        )

        self.assertEqual(resumen["total_resenas"], 0)
        self.assertEqual(resumen["porcentaje_positivas"], 0)
        self.assertIsNone(resumen["promedio_puntuacion"])

    def test_24_comparacion_por_fecha(self):

        negocios = estadisticas.obtener_comparacion_negocios(
            fecha_inicio="2026-12-01"
        )

        self.assertEqual(len(negocios), 4)

        self.assertEqual(
            sum(fila["total"] for fila in negocios),
            3
        )

    def test_25_estadisticas_aspectos(self):

        aspectos = estadisticas.obtener_estadisticas_aspectos()

        self.assertEqual(len(aspectos), 6)

        comida = next(
            fila for fila in aspectos
            if fila["aspecto"] == "comida"
        )

        self.assertEqual(comida["total"], 2)
        self.assertEqual(comida["positivas"], 2)
        self.assertEqual(comida["porcentaje_positivo"], 100)
        self.assertEqual(comida["puntuacion_promedio"], 2.5)

    def test_26_aspectos_por_negocio(self):

        aspectos = estadisticas.obtener_estadisticas_aspectos(
            negocio_id=2
        )

        nombres = {
            fila["aspecto"]
            for fila in aspectos
        }

        self.assertEqual(
            nombres,
            {"habitacion", "limpieza"}
        )

    def test_27_cantidad_menciones(self):

        aspectos = estadisticas.obtener_estadisticas_aspectos(
            negocio_id=3
        )

        self.assertEqual(aspectos[0]["menciones"], 2)
        self.assertEqual(aspectos[0]["total"], 1)

    def test_28_opiniones_recientes(self):

        opiniones = estadisticas.obtener_opiniones_recientes(
            limite=3
        )

        self.assertEqual(
            [fila["id"] for fila in opiniones],
            [10, 9, 8]
        )

    def test_29_limite_invalido(self):

        with self.assertRaises(ValueError):

            estadisticas.obtener_opiniones_recientes(
                limite=0
            )

        with self.assertRaises(ValueError):

            estadisticas.obtener_alertas(
                limite=0
            )

    def test_30_alertas(self):

        alertas = estadisticas.obtener_alertas()

        self.assertEqual(len(alertas), 3)

        self.assertEqual(
            {fila["id"] for fila in alertas},
            {2, 4, 7}
        )

    def test_31_alerta_doble(self):

        alertas = estadisticas.obtener_alertas()

        alerta = next(
            fila for fila in alertas
            if fila["id"] == 7
        )

        self.assertEqual(
            set(alerta["tipos_alerta"]),
            {
                "revision_pendiente",
                "opinion_negativa"
            }
        )

    def test_32_prioridad_alertas(self):

        alertas = estadisticas.obtener_alertas()

        self.assertEqual(
            alertas[0]["estado_revision"],
            "pendiente"
        )

        self.assertEqual(
            alertas[1]["estado_revision"],
            "pendiente"
        )

    def test_33_fortalezas(self):

        dashboard = estadisticas.obtener_dashboard()

        self.assertEqual(
            dashboard["fortalezas"][0]["aspecto"],
            "comida"
        )

    def test_34_debilidades(self):

        dashboard = estadisticas.obtener_dashboard()

        nombres = {
            fila["aspecto"]
            for fila in dashboard["debilidades"]
        }

        self.assertEqual(
            nombres,
            {"servicio", "precio", "limpieza"}
        )

    def test_35_dashboard_completo(self):

        dashboard = estadisticas.obtener_dashboard()

        self.assertEqual(
            set(dashboard.keys()),
            {
                "resumen",
                "distribucion",
                "evolucion",
                "comparacion",
                "aspectos",
                "fortalezas",
                "debilidades",
                "opiniones_recientes",
                "alertas"
            }
        )

    def test_36_dashboard_filtrado(self):

        dashboard = estadisticas.obtener_dashboard(
            negocio_id=2
        )

        self.assertEqual(
            dashboard["resumen"]["total_resenas"],
            3
        )

        self.assertEqual(
            len(dashboard["comparacion"]),
            1
        )

        self.assertTrue(
            all(
                fila["negocio_id"] == 2
                for fila in dashboard["opiniones_recientes"]
            )
        )

    def test_37_dashboard_sin_resultados(self):

        dashboard = estadisticas.obtener_dashboard(
            fecha_inicio="2030-01-01"
        )

        self.assertEqual(
            dashboard["resumen"]["total_resenas"],
            0
        )

        self.assertEqual(dashboard["evolucion"], [])
        self.assertEqual(dashboard["aspectos"], [])
        self.assertEqual(dashboard["fortalezas"], [])
        self.assertEqual(dashboard["debilidades"], [])
        self.assertEqual(dashboard["opiniones_recientes"], [])
        self.assertEqual(dashboard["alertas"], [])


if __name__ == "__main__":

    unittest.main(verbosity=2)
