import sqlite3

from datetime import datetime

try:
    from .database import obtener_conexion, DB_PATH
except ImportError:
    from database import obtener_conexion, DB_PATH


VERSION_ESQUEMA = 2


def crear_respaldo():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            "No se encontro la base de datos."
        )

    fecha = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    carpeta = DB_PATH.parent / "respaldos"

    carpeta.mkdir(
        parents=True,
        exist_ok=True
    )

    ruta_respaldo = carpeta / (
        f"resenaia_{fecha}.db"
    )

    origen = sqlite3.connect(DB_PATH)

    destino = sqlite3.connect(ruta_respaldo)

    try:

        origen.backup(destino)

    finally:

        destino.close()

        origen.close()

    return ruta_respaldo


def obtener_columnas(conexion, tabla):

    filas = conexion.execute(
        f"PRAGMA table_info({tabla})"
    ).fetchall()

    return {
        fila["name"]
        for fila in filas
    }


def agregar_columna(
    conexion,
    tabla,
    nombre,
    definicion
):

    columnas = obtener_columnas(
        conexion,
        tabla
    )

    if nombre in columnas:

        print(
            f"[EXISTENTE] {tabla}.{nombre}"
        )

        return

    conexion.execute(
        f"ALTER TABLE {tabla} "
        f"ADD COLUMN {nombre} {definicion}"
    )

    print(
        f"[AGREGADA] {tabla}.{nombre}"
    )


def ampliar_tabla_resenas(conexion):

    columnas = {

        "sector":
            "TEXT",

        "sentimiento_lexico":
            "TEXT",

        "sentimiento_ml":
            "TEXT",

        "puntuacion_hibrida":
            "REAL",

        "margen_decision":
            "REAL",

        "peso_ml":
            "REAL",

        "peso_lexico":
            "REAL",

        "nivel_evidencia":
            "TEXT",

        "cantidad_coincidencias":
            "INTEGER",

        "intensidad_lexica":
            "REAL",

        "acuerdo_motores":
            "INTEGER CHECK "
            "(acuerdo_motores IN (0, 1))",

        "requiere_revision":
            "INTEGER CHECK "
            "(requiere_revision IN (0, 1))",

        "estado_revision":
            "TEXT NOT NULL DEFAULT 'sin_evaluar' "
            "CHECK (estado_revision IN "
            "('sin_evaluar', 'no_requerida', "
            "'pendiente', 'revisada'))",

        "sentimiento_corregido_id":
            "INTEGER REFERENCES categorias(id)",

        "observacion_revision":
            "TEXT",

        "fecha_revision":
            "TIMESTAMP",

        "probabilidades_ml":
            "TEXT",

        "puntuaciones_hibridas":
            "TEXT",

        "version_analisis":
            "TEXT"
    }

    for nombre, definicion in columnas.items():

        agregar_columna(
            conexion,
            "resenas",
            nombre,
            definicion
        )


def crear_tabla_aspectos(conexion):

    conexion.execute("""
        CREATE TABLE IF NOT EXISTS resena_aspectos (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            resena_id INTEGER NOT NULL,

            aspecto TEXT NOT NULL,

            sentimiento_id INTEGER NOT NULL,

            puntuacion REAL DEFAULT 0,

            menciones INTEGER DEFAULT 1,

            expresiones_positivas TEXT
                NOT NULL DEFAULT '[]',

            expresiones_negativas TEXT
                NOT NULL DEFAULT '[]',

            FOREIGN KEY (resena_id)
                REFERENCES resenas(id)
                ON DELETE CASCADE,

            FOREIGN KEY (sentimiento_id)
                REFERENCES categorias(id),

            UNIQUE (resena_id, aspecto)
        )
    """)

    print(
        "[OK] Tabla resena_aspectos"
    )


def crear_tabla_coincidencias(conexion):

    conexion.execute("""
        CREATE TABLE IF NOT EXISTS resena_coincidencias (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            resena_id INTEGER NOT NULL,

            texto TEXT NOT NULL,

            tipo TEXT NOT NULL
                CHECK (
                    tipo IN ('palabra', 'expresion')
                ),

            sentimiento_id INTEGER NOT NULL,

            puntuacion REAL NOT NULL,

            FOREIGN KEY (resena_id)
                REFERENCES resenas(id)
                ON DELETE CASCADE,

            FOREIGN KEY (sentimiento_id)
                REFERENCES categorias(id)
        )
    """)

    print(
        "[OK] Tabla resena_coincidencias"
    )


def crear_indices(conexion):

    indices = [

        """
        CREATE INDEX IF NOT EXISTS
        idx_resenas_fecha
        ON resenas(fecha_analisis)
        """,

        """
        CREATE INDEX IF NOT EXISTS
        idx_resenas_revision
        ON resenas(estado_revision)
        """,

        """
        CREATE INDEX IF NOT EXISTS
        idx_resenas_sector
        ON resenas(sector)
        """,

        """
        CREATE INDEX IF NOT EXISTS
        idx_aspectos_resena
        ON resena_aspectos(resena_id)
        """,

        """
        CREATE INDEX IF NOT EXISTS
        idx_aspectos_nombre
        ON resena_aspectos(aspecto)
        """,

        """
        CREATE INDEX IF NOT EXISTS
        idx_coincidencias_resena
        ON resena_coincidencias(resena_id)
        """
    ]

    for consulta in indices:

        conexion.execute(consulta)

    print("[OK] Indices actualizados")


def contar_registros(conexion):

    tablas = [

        "negocios",
        "categorias",
        "palabras_clave",
        "expresiones",
        "resenas",
        "configuracion"
    ]

    conteos = {}

    for tabla in tablas:

        conteos[tabla] = conexion.execute(
            f"SELECT COUNT(*) FROM {tabla}"
        ).fetchone()[0]

    conteos["palabras_activas"] = (
        conexion.execute("""
            SELECT COUNT(*)
            FROM palabras_clave
            WHERE activo = 1
        """).fetchone()[0]
    )

    conteos["expresiones_activas"] = (
        conexion.execute("""
            SELECT COUNT(*)
            FROM expresiones
            WHERE activo = 1
        """).fetchone()[0]
    )

    return conteos


def verificar_integridad(conexion):

    integridad = conexion.execute(
        "PRAGMA integrity_check"
    ).fetchall()

    if any(
        fila[0] != "ok"
        for fila in integridad
    ):

        raise RuntimeError(
            "La base de datos presenta "
            "problemas de integridad."
        )

    errores_fk = conexion.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if errores_fk:

        raise RuntimeError(
            "Se encontraron errores "
            "en las claves foraneas."
        )

    print("[OK] Integridad de SQLite")

    print("[OK] Claves foraneas")


def mostrar_tablas(conexion):

    tablas = conexion.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """).fetchall()

    print("\nTABLAS DISPONIBLES")

    for tabla in tablas:

        nombre = tabla["name"]

        cantidad = conexion.execute(
            f'SELECT COUNT(*) FROM "{nombre}"'
        ).fetchone()[0]

        print(
            f"  {nombre}: {cantidad} registros"
        )


def migrar_base_datos():

    print("=" * 65)
    print("RESEÑAIA 2.0")
    print("MIGRACION DE BASE DE DATOS")
    print("=" * 65)

    respaldo = crear_respaldo()

    print("\nRESPALDO CREADO")

    print(respaldo)

    conexion = obtener_conexion()

    try:

        conexion.execute("BEGIN IMMEDIATE")

        version_actual = conexion.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        if version_actual > VERSION_ESQUEMA:

            raise RuntimeError(
                "La base de datos tiene una "
                "version de esquema superior."
            )

        registros_antes = contar_registros(
            conexion
        )

        print("\nACTUALIZANDO TABLA RESENAS")

        ampliar_tabla_resenas(conexion)

        print("\nCREANDO TABLAS ADICIONALES")

        crear_tabla_aspectos(conexion)

        crear_tabla_coincidencias(conexion)

        print("\nCREANDO INDICES")

        crear_indices(conexion)

        conexion.execute(
            f"PRAGMA user_version = "
            f"{VERSION_ESQUEMA}"
        )

        print("\nVERIFICANDO INTEGRIDAD")

        verificar_integridad(conexion)

        registros_despues = contar_registros(
            conexion
        )

        if registros_antes != registros_despues:

            raise RuntimeError(
                "Los conteos de registros "
                "no coinciden."
            )

        conexion.commit()

        print(
            "[OK] Registros originales conservados"
        )

        mostrar_tablas(conexion)

        print("\nVOCABULARIO CONSERVADO")

        print(
            "Palabras activas:",
            registros_despues["palabras_activas"]
        )

        print(
            "Expresiones activas:",
            registros_despues["expresiones_activas"]
        )

        print(
            "Total de vocabulario activo:",
            registros_despues["palabras_activas"]
            +
            registros_despues["expresiones_activas"]
        )

        print("\n" + "=" * 65)

        print("MIGRACION COMPLETADA CORRECTAMENTE")

        print(
            f"Version del esquema: "
            f"{VERSION_ESQUEMA}"
        )

        print("=" * 65)

    except Exception as error:

        conexion.rollback()

        print("\nERROR DURANTE LA MIGRACION")

        print(error)

        print(
            "Se intento revertir la transaccion."
        )

        print(
            f"Respaldo disponible: {respaldo}"
        )

        raise

    finally:

        conexion.close()


if __name__ == "__main__":

    migrar_base_datos()
