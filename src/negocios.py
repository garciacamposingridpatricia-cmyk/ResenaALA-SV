try:
    from .database import obtener_conexion
except ImportError:
    from database import obtener_conexion


SECTORES = [
    "general",
    "restaurante",
    "comercio",
    "hotel",
    "inmobiliaria",
    "servicios"
]


def validar_datos_negocio(nombre, sector):

    if not isinstance(nombre, str):
        raise ValueError("El nombre debe ser texto.")

    nombre = nombre.strip()

    if len(nombre) < 2:
        raise ValueError(
            "El nombre debe tener al menos 2 caracteres."
        )

    if len(nombre) > 150:
        raise ValueError(
            "El nombre no puede superar 150 caracteres."
        )

    if not isinstance(sector, str):
        raise ValueError("El sector debe ser texto.")

    sector = sector.strip().lower()

    if sector not in SECTORES:
        raise ValueError(
            f"Sector no valido: {sector}"
        )

    return nombre, sector


def registrar_negocio(
    nombre,
    sector="general",
    descripcion=""
):

    nombre, sector = validar_datos_negocio(
        nombre,
        sector
    )

    descripcion = (descripcion or "").strip()

    conexion = obtener_conexion()

    try:

        conexion.execute("BEGIN IMMEDIATE")

        existente = conexion.execute("""
            SELECT id, activo
            FROM negocios
            WHERE LOWER(TRIM(nombre)) = LOWER(?)
            AND sector = ?
        """, (nombre, sector)).fetchone()

        if existente:

            if existente["activo"]:

                raise ValueError(
                    "Ya existe un negocio con ese "
                    "nombre y sector."
                )

            raise ValueError(
                "El negocio ya existe, pero esta "
                "desactivado. Puedes reactivarlo."
            )

        cursor = conexion.execute("""
            INSERT INTO negocios (
                nombre,
                sector,
                descripcion,
                activo
            )
            VALUES (?, ?, ?, 1)
        """, (
            nombre,
            sector,
            descripcion
        ))

        negocio_id = cursor.lastrowid

        conexion.commit()

        return negocio_id

    except Exception:

        conexion.rollback()

        raise

    finally:

        conexion.close()


def obtener_negocios(
    solo_activos=True,
    sector=None
):

    conexion = obtener_conexion()

    try:

        consulta = """
            SELECT
                n.*,
                (
                    SELECT COUNT(*)
                    FROM resenas r
                    WHERE r.negocio_id = n.id
                ) AS total_resenas
            FROM negocios n
            WHERE 1 = 1
        """

        parametros = []

        if solo_activos:

            consulta += " AND n.activo = 1"

        if sector is not None:

            sector = sector.strip().lower()

            if sector not in SECTORES:
                raise ValueError("Sector no valido.")

            consulta += " AND n.sector = ?"

            parametros.append(sector)

        consulta += " ORDER BY n.nombre COLLATE NOCASE"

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


def obtener_negocio(negocio_id):

    conexion = obtener_conexion()

    try:

        fila = conexion.execute("""
            SELECT
                n.*,
                (
                    SELECT COUNT(*)
                    FROM resenas r
                    WHERE r.negocio_id = n.id
                ) AS total_resenas
            FROM negocios n
            WHERE n.id = ?
        """, (negocio_id,)).fetchone()

        if fila is None:
            return None

        return dict(fila)

    finally:

        conexion.close()


def actualizar_negocio(
    negocio_id,
    nombre,
    sector,
    descripcion=""
):

    nombre, sector = validar_datos_negocio(
        nombre,
        sector
    )

    descripcion = (descripcion or "").strip()

    conexion = obtener_conexion()

    try:

        conexion.execute("BEGIN IMMEDIATE")

        existente = conexion.execute("""
            SELECT id
            FROM negocios
            WHERE id = ?
        """, (negocio_id,)).fetchone()

        if existente is None:

            raise ValueError(
                "El negocio no existe."
            )

        duplicado = conexion.execute("""
            SELECT id
            FROM negocios
            WHERE LOWER(TRIM(nombre)) = LOWER(?)
            AND sector = ?
            AND id != ?
        """, (
            nombre,
            sector,
            negocio_id
        )).fetchone()

        if duplicado:

            raise ValueError(
                "Ya existe otro negocio "
                "con ese nombre y sector."
            )

        conexion.execute("""
            UPDATE negocios
            SET
                nombre = ?,
                sector = ?,
                descripcion = ?
            WHERE id = ?
        """, (
            nombre,
            sector,
            descripcion,
            negocio_id
        ))

        conexion.commit()

        return True

    except Exception:

        conexion.rollback()

        raise

    finally:

        conexion.close()


def cambiar_estado_negocio(
    negocio_id,
    activo
):

    conexion = obtener_conexion()

    try:

        cursor = conexion.execute("""
            UPDATE negocios
            SET activo = ?
            WHERE id = ?
        """, (
            int(bool(activo)),
            negocio_id
        ))

        if cursor.rowcount == 0:

            raise ValueError(
                "El negocio no existe."
            )

        conexion.commit()

        return True

    except Exception:

        conexion.rollback()

        raise

    finally:

        conexion.close()


def desactivar_negocio(negocio_id):

    return cambiar_estado_negocio(
        negocio_id,
        False
    )


def reactivar_negocio(negocio_id):

    return cambiar_estado_negocio(
        negocio_id,
        True
    )


def buscar_negocios(
    texto,
    solo_activos=True
):

    texto = texto.strip()

    conexion = obtener_conexion()

    try:

        consulta = """
            SELECT *
            FROM negocios
            WHERE (
                nombre LIKE ?
                OR COALESCE(descripcion, '') LIKE ?
            )
        """

        parametros = [
            f"%{texto}%",
            f"%{texto}%"
        ]

        if solo_activos:

            consulta += " AND activo = 1"

        consulta += " ORDER BY nombre COLLATE NOCASE"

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


def obtener_estadisticas_negocios():

    conexion = obtener_conexion()

    try:

        fila = conexion.execute("""
            SELECT
                COUNT(*) AS total,
                COALESCE(
                    SUM(CASE WHEN activo = 1
                    THEN 1 ELSE 0 END), 0
                ) AS activos,
                COALESCE(
                    SUM(CASE WHEN activo = 0
                    THEN 1 ELSE 0 END), 0
                ) AS inactivos,
                COUNT(
                    DISTINCT CASE WHEN activo = 1
                    THEN sector END
                ) AS sectores
            FROM negocios
        """).fetchone()

        distribucion = conexion.execute("""
            SELECT
                sector,
                COUNT(*) AS cantidad
            FROM negocios
            WHERE activo = 1
            GROUP BY sector
            ORDER BY cantidad DESC
        """).fetchall()

        return {
            "total": fila["total"],
            "activos": fila["activos"],
            "inactivos": fila["inactivos"],
            "sectores": fila["sectores"],
            "distribucion_sectores": [
                dict(registro)
                for registro in distribucion
            ]
        }

    finally:

        conexion.close()
