import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DB_PATH = DATA_DIR / "resenaia.db"


def obtener_conexion():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    conexion = sqlite3.connect(DB_PATH)

    conexion.row_factory = sqlite3.Row

    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion


def crear_tablas():

    conexion = obtener_conexion()

    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS negocios (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nombre TEXT NOT NULL,

            sector TEXT NOT NULL DEFAULT 'general',

            descripcion TEXT,

            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            activo INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            nombre TEXT NOT NULL UNIQUE,

            codigo TEXT NOT NULL UNIQUE,

            descripcion TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS palabras_clave (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            palabra TEXT NOT NULL,

            categoria_id INTEGER NOT NULL,

            puntuacion REAL NOT NULL,

            sector TEXT NOT NULL DEFAULT 'general',

            activo INTEGER DEFAULT 1,

            FOREIGN KEY (categoria_id)
                REFERENCES categorias(id),

            UNIQUE (palabra, sector)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expresiones (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            expresion TEXT NOT NULL,

            categoria_id INTEGER NOT NULL,

            puntuacion REAL NOT NULL,

            sector TEXT NOT NULL DEFAULT 'general',

            activo INTEGER DEFAULT 1,

            FOREIGN KEY (categoria_id)
                REFERENCES categorias(id),

            UNIQUE (expresion, sector)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resenas (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            negocio_id INTEGER NOT NULL,

            comentario TEXT NOT NULL,

            comentario_normalizado TEXT,

            sentimiento_id INTEGER,

            puntuacion_lexica REAL DEFAULT 0,

            metodo TEXT,

            probabilidades TEXT,

            fecha_analisis TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (negocio_id)
                REFERENCES negocios(id),

            FOREIGN KEY (sentimiento_id)
                REFERENCES categorias(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS configuracion (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            clave TEXT NOT NULL UNIQUE,

            valor TEXT NOT NULL,

            descripcion TEXT
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_resenas_negocio
        ON resenas(negocio_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_resenas_sentimiento
        ON resenas(sentimiento_id)
    """)

    conexion.commit()

    conexion.close()


def insertar_datos_iniciales():

    conexion = obtener_conexion()

    cursor = conexion.cursor()

    categorias = [
        (
            "Positivo",
            "positivo",
            "Opiniones favorables del cliente"
        ),
        (
            "Negativo",
            "negativo",
            "Opiniones desfavorables del cliente"
        ),
        (
            "Neutro",
            "neutro",
            "Opiniones informativas o sin polaridad clara"
        ),
        (
            "Mixto",
            "mixto",
            "Opiniones que contienen sentimientos diferentes"
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO categorias
        (nombre, codigo, descripcion)
        VALUES (?, ?, ?)
    """, categorias)

    configuraciones = [
        (
            "umbral_positivo",
            "1.25",
            "Umbral inicial para clasificacion positiva"
        ),
        (
            "umbral_negativo",
            "-1.25",
            "Umbral inicial para clasificacion negativa"
        ),
        (
            "version",
            "2.0",
            "Version del sistema"
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO configuracion
        (clave, valor, descripcion)
        VALUES (?, ?, ?)
    """, configuraciones)

    conexion.commit()

    conexion.close()


def inicializar_base_datos():

    crear_tablas()

    insertar_datos_iniciales()

    print("===================================")
    print("       RESEÑAIA 2.0")
    print("===================================")

    print("Base de datos inicializada.")

    print(f"Ubicacion: {DB_PATH}")

    print("Tablas creadas correctamente.")


if __name__ == "__main__":

    inicializar_base_datos()
