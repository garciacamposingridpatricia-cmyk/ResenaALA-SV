
import json

try:
    from .database import obtener_conexion
    from .procesamiento import normalizar_texto
except ImportError:
    from database import obtener_conexion
    from procesamiento import normalizar_texto


VERSION_ANALISIS = "2.0-adaptativo"


def obtener_categorias(conexion):

    filas = conexion.execute("""
        SELECT id, codigo
        FROM categorias
    """).fetchall()

    return {
        fila["codigo"]: fila["id"]
        for fila in filas
    }


def convertir_booleano(valor):

    if valor is None:
        return None

    return int(bool(valor))


def guardar_resena(
    negocio_id,
    resultado,
    resultado_aspectos
):

    conexion = obtener_conexion()

    try:

        conexion.execute("BEGIN IMMEDIATE")

        negocio = conexion.execute("""
            SELECT id, sector, activo
            FROM negocios
            WHERE id = ?
        """, (negocio_id,)).fetchone()

        if negocio is None:
            raise ValueError("El negocio no existe.")

        if negocio["activo"] != 1:
            raise ValueError(
                "El negocio esta desactivado."
            )

        categorias = obtener_categorias(conexion)

        comentario = resultado["comentario"]

        if not isinstance(comentario, str):
            raise ValueError("Comentario invalido.")

        if not comentario.strip():
            raise ValueError("El comentario esta vacio.")

        sector = resultado["sector"]

        if sector != negocio["sector"]:
            raise ValueError(
                "El sector del analisis no coincide "
                "con el sector del negocio."
            )

        if (
            resultado_aspectos["comentario"] != comentario
            or resultado_aspectos["sector"] != sector
        ):
            raise ValueError(
                "El analisis por aspectos no coincide "
                "con el comentario o sector."
            )

        lexico = resultado["analisis_lexico"]

        ml = resultado["analisis_ml"]

        ponderacion = resultado["ponderacion"]

        requiere_revision = resultado["requiere_revision"]

        estado_revision = (
            "pendiente"
            if requiere_revision
            else "no_requerida"
        )

        cursor = conexion.execute("""
            INSERT INTO resenas (
                negocio_id,
                comentario,
                comentario_normalizado,
                sentimiento_id,
                puntuacion_lexica,
                metodo,
                sector,
                sentimiento_lexico,
                sentimiento_ml,
                puntuacion_hibrida,
                margen_decision,
                peso_ml,
                peso_lexico,
                nivel_evidencia,
                cantidad_coincidencias,
                intensidad_lexica,
                acuerdo_motores,
                requiere_revision,
                estado_revision,
                probabilidades_ml,
                puntuaciones_hibridas,
                version_analisis
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            negocio_id,
            comentario,
            normalizar_texto(comentario),
            categorias[resultado["sentimiento"]],
            lexico["puntuacion"],
            resultado["metodo"],
            sector,
            lexico["sentimiento"],
            ml["sentimiento"],
            resultado["puntuacion_hibrida"],
            resultado["margen_decision"],
            ponderacion["machine_learning"],
            ponderacion["lexico"],
            lexico["nivel_evidencia"],
            lexico["cantidad_coincidencias"],
            lexico["intensidad"],
            convertir_booleano(
                resultado["acuerdo_motores"]
            ),
            convertir_booleano(requiere_revision),
            estado_revision,
            json.dumps(
                ml["probabilidades"],
                ensure_ascii=False
            ),
            json.dumps(
                resultado["puntuaciones_hibridas"],
                ensure_ascii=False
            ),
            VERSION_ANALISIS
        ))

        resena_id = cursor.lastrowid

        # GUARDAR ASPECTOS

        for aspecto in resultado_aspectos["aspectos"]:

            conexion.execute("""
                INSERT INTO resena_aspectos (
                    resena_id,
                    aspecto,
                    sentimiento_id,
                    puntuacion,
                    menciones,
                    expresiones_positivas,
                    expresiones_negativas
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                resena_id,
                aspecto["aspecto"],
                categorias[aspecto["sentimiento"]],
                aspecto["puntuacion"],
                aspecto["menciones"],
                json.dumps(
                    aspecto["expresiones_positivas"],
                    ensure_ascii=False
                ),
                json.dumps(
                    aspecto["expresiones_negativas"],
                    ensure_ascii=False
                )
            ))

        # GUARDAR COINCIDENCIAS LEXICAS

        for coincidencia in lexico["coincidencias"]:

            conexion.execute("""
                INSERT INTO resena_coincidencias (
                    resena_id,
                    texto,
                    tipo,
                    sentimiento_id,
                    puntuacion
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                resena_id,
                coincidencia["texto"],
                coincidencia["tipo"],
                categorias[coincidencia["sentimiento"]],
                coincidencia["puntuacion"]
            ))

        conexion.commit()

        return resena_id

    except Exception:

        conexion.rollback()

        raise

    finally:

        conexion.close()


def consultar_aspectos(conexion, resena_id):

    filas = conexion.execute("""
        SELECT
            a.*,
            c.codigo AS sentimiento
        FROM resena_aspectos a
        JOIN categorias c
            ON a.sentimiento_id = c.id
        WHERE a.resena_id = ?
        ORDER BY a.aspecto
    """, (resena_id,)).fetchall()

    resultados = []

    for fila in filas:

        aspecto = dict(fila)

        for campo in (
            "expresiones_positivas",
            "expresiones_negativas"
        ):

            aspecto[campo] = json.loads(
                aspecto[campo] or "[]"
            )

        resultados.append(aspecto)

    return resultados


def obtener_aspectos_resena(resena_id):

    conexion = obtener_conexion()

    try:

        return consultar_aspectos(
            conexion,
            resena_id
        )

    finally:

        conexion.close()


def consultar_coincidencias(conexion, resena_id):

    filas = conexion.execute("""
        SELECT
            rc.*,
            c.codigo AS sentimiento
        FROM resena_coincidencias rc
        JOIN categorias c
            ON rc.sentimiento_id = c.id
        WHERE rc.resena_id = ?
        ORDER BY rc.id
    """, (resena_id,)).fetchall()

    return [
        dict(fila)
        for fila in filas
    ]


def obtener_coincidencias_resena(resena_id):

    conexion = obtener_conexion()

    try:

        return consultar_coincidencias(
            conexion,
            resena_id
        )

    finally:

        conexion.close()


def obtener_resena(resena_id):

    conexion = obtener_conexion()

    try:

        conexion.execute("BEGIN")

        fila = conexion.execute("""
            SELECT
                r.*,
                n.nombre AS negocio,
                c.codigo AS sentimiento_original,
                cc.codigo AS sentimiento_corregido,
                COALESCE(
                    cc.codigo,
                    c.codigo
                ) AS sentimiento
            FROM resenas r
            JOIN negocios n
                ON r.negocio_id = n.id
            LEFT JOIN categorias c
                ON r.sentimiento_id = c.id
            LEFT JOIN categorias cc
                ON r.sentimiento_corregido_id = cc.id
            WHERE r.id = ?
        """, (resena_id,)).fetchone()

        if fila is None:
            return None

        resultado = dict(fila)

        for campo in (
            "probabilidades_ml",
            "puntuaciones_hibridas"
        ):

            resultado[campo] = json.loads(
                resultado[campo] or "{}"
            )

        resultado["aspectos"] = consultar_aspectos(
            conexion,
            resena_id
        )

        resultado["coincidencias"] = consultar_coincidencias(
            conexion,
            resena_id
        )

        return resultado

    finally:

        conexion.close()


def obtener_resenas(
    negocio_id=None,
    sentimiento=None,
    sector=None,
    estado_revision=None,
    busqueda=None,
    limite=100,
    desplazamiento=0
):

    if limite < 1 or desplazamiento < 0:
        raise ValueError("Paginacion invalida.")

    conexion = obtener_conexion()

    try:

        consulta = """
            SELECT
                r.id,
                r.negocio_id,
                n.nombre AS negocio,
                r.comentario,
                r.sector,
                c.codigo AS sentimiento_original,
                COALESCE(
                    cc.codigo,
                    c.codigo
                ) AS sentimiento,
                r.puntuacion_hibrida,
                r.metodo,
                r.estado_revision,
                r.requiere_revision,
                r.fecha_analisis
            FROM resenas r
            JOIN negocios n
                ON r.negocio_id = n.id
            LEFT JOIN categorias c
                ON r.sentimiento_id = c.id
            LEFT JOIN categorias cc
                ON r.sentimiento_corregido_id = cc.id
            WHERE 1 = 1
        """

        parametros = []

        if negocio_id is not None:

            consulta += " AND r.negocio_id = ?"

            parametros.append(negocio_id)

        if sentimiento is not None:

            consulta += """
                AND COALESCE(cc.codigo, c.codigo) = ?
            """

            parametros.append(sentimiento)

        if sector is not None:

            consulta += " AND r.sector = ?"

            parametros.append(sector)

        if estado_revision is not None:

            consulta += " AND r.estado_revision = ?"

            parametros.append(estado_revision)

        if busqueda:

            consulta += """
                AND (
                    r.comentario LIKE ?
                    OR n.nombre LIKE ?
                )
            """

            parametros.extend([
                f"%{busqueda}%",
                f"%{busqueda}%"
            ])

        consulta += """
            ORDER BY r.fecha_analisis DESC, r.id DESC
            LIMIT ? OFFSET ?
        """

        parametros.extend([
            limite,
            desplazamiento
        ])

        filas = conexion.execute(
            consulta,
            parametros
        ).fetchall()

        return [
            dict(fila)
            for fila in filas
        ]

    finally:

        conexion.close()


def revisar_resena(
    resena_id,
    sentimiento,
    observacion=""
):

    conexion = obtener_conexion()

    try:

        conexion.execute("BEGIN IMMEDIATE")

        categorias = obtener_categorias(conexion)

        if sentimiento not in categorias:

            raise ValueError(
                "Sentimiento no valido."
            )

        cursor = conexion.execute("""
            UPDATE resenas
            SET
                sentimiento_corregido_id = ?,
                observacion_revision = ?,
                estado_revision = 'revisada',
                fecha_revision = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            categorias[sentimiento],
            observacion.strip(),
            resena_id
        ))

        if cursor.rowcount == 0:

            raise ValueError(
                "La resena no existe."
            )

        conexion.commit()

        return True

    except Exception:

        conexion.rollback()

        raise

    finally:

        conexion.close()


def obtener_estadisticas_resenas(negocio_id=None):

    conexion = obtener_conexion()

    try:

        conexion.execute("BEGIN")

        condicion = ""

        parametros = []

        if negocio_id is not None:

            condicion = " WHERE r.negocio_id = ?"

            parametros.append(negocio_id)

        consulta = """
            SELECT
                COALESCE(
                    cc.codigo,
                    c.codigo
                ) AS sentimiento,
                COUNT(*) AS cantidad
            FROM resenas r
            LEFT JOIN categorias c
                ON r.sentimiento_id = c.id
            LEFT JOIN categorias cc
                ON r.sentimiento_corregido_id = cc.id
        """

        consulta += condicion

        consulta += """
            GROUP BY COALESCE(cc.codigo, c.codigo)
        """

        filas = conexion.execute(
            consulta,
            parametros
        ).fetchall()

        distribucion = {
            "positivo": 0,
            "negativo": 0,
            "neutro": 0,
            "mixto": 0,
            "sin_clasificar": 0
        }

        for fila in filas:

            categoria = (
                fila["sentimiento"]
                or "sin_clasificar"
            )

            distribucion[categoria] = fila["cantidad"]

        total = sum(distribucion.values())

        porcentajes = {
            categoria: round(
                cantidad / total * 100, 2
            ) if total else 0.0
            for categoria, cantidad
            in distribucion.items()
        }

        consulta_revision = """
            SELECT
                COALESCE(SUM(
                    CASE WHEN estado_revision = 'pendiente'
                    THEN 1 ELSE 0 END
                ), 0) AS pendientes,
                COALESCE(SUM(
                    CASE WHEN estado_revision = 'revisada'
                    THEN 1 ELSE 0 END
                ), 0) AS revisadas
            FROM resenas r
        """

        revision = conexion.execute(
            consulta_revision + condicion,
            parametros
        ).fetchone()

        return {
            "total": total,
            "distribucion": distribucion,
            "porcentajes": porcentajes,
            "pendientes_revision": revision["pendientes"],
            "revisadas": revision["revisadas"]
        }

    finally:

        conexion.close()
