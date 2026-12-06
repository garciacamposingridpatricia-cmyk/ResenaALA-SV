import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)

try:
    from .procesamiento import normalizar_texto
except ImportError:
    from procesamiento import normalizar_texto



BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "data" / "dataset.csv"

MODELS_DIR = BASE_DIR / "models"

MODEL_PATH = MODELS_DIR / "modelo_sentimientos.joblib"


CATEGORIAS = [
    "positivo",
    "negativo",
    "neutro",
    "mixto"
]


def cargar_dataset():
    """
    Carga y valida el conjunto de datos.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"No se encontro el dataset: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH, encoding="utf-8")

    columnas_requeridas = {
        "comentario",
        "sentimiento",
        "sector"
    }

    if not columnas_requeridas.issubset(df.columns):
        raise ValueError(
            "El dataset no contiene todas las columnas requeridas."
        )

    df = df.dropna(
        subset=["comentario", "sentimiento", "sector"]
    ).copy()

    df["comentario"] = df["comentario"].astype(str)
    df["sentimiento"] = df["sentimiento"].str.lower().str.strip()
    df["sector"] = df["sector"].str.lower().str.strip()

    df = df[df["sentimiento"].isin(CATEGORIAS)]

    df = df.drop_duplicates(
        subset=["comentario", "sector"]
    )

    if df.empty:
        raise ValueError("El dataset no contiene datos validos.")

    categorias_encontradas = set(df["sentimiento"].unique())

    if categorias_encontradas != set(CATEGORIAS):
        raise ValueError(
            "El dataset debe contener las cuatro categorias: "
            + ", ".join(CATEGORIAS)
        )

    return df


def construir_modelo():
    """
    Crea un modelo combinando TF-IDF de palabras
    y TF-IDF de caracteres.
    """

    caracteristicas = FeatureUnion([
        (
            "palabras",
            TfidfVectorizer(
                analyzer="word",
                ngram_range=(1, 2),
                sublinear_tf=True,
                min_df=1,
                max_features=10000
            )
        ),
        (
            "caracteres",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                sublinear_tf=True,
                min_df=1,
                max_features=15000
            )
        )
    ])

    modelo = Pipeline([
        ("tfidf", caracteristicas),
        (
            "clasificador",
            LogisticRegression(
                max_iter=2000,
                random_state=42,
                class_weight="balanced"
            )
        )
    ])

    return modelo


def entrenar_modelo():

    print("\nCargando dataset...")

    df = cargar_dataset()

    print(f"Opiniones disponibles: {len(df)}")

    X = df["comentario"].apply(normalizar_texto)

    y = df["sentimiento"]

    X_entrenamiento, X_prueba, y_entrenamiento, y_prueba = (
        train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=42,
            stratify=y
        )
    )

    print("\nDistribucion de datos:")
    print(f"Entrenamiento: {len(X_entrenamiento)}")
    print(f"Prueba: {len(X_prueba)}")

    modelo = construir_modelo()

    print("\nEntrenando modelo...")

    modelo.fit(X_entrenamiento, y_entrenamiento)

    predicciones = modelo.predict(X_prueba)

    exactitud = accuracy_score(
        y_prueba,
        predicciones
    )

    print("\n===================================")
    print("       RESULTADOS DEL MODELO")
    print("===================================")

    print(f"\nExactitud (Accuracy): {exactitud:.4f}")

    print("\nReporte de clasificacion:")

    print(
        classification_report(
            y_prueba,
            predicciones,
            labels=CATEGORIAS,
            zero_division=0
        )
    )

    print("\nMatriz de confusion:")

    matriz = confusion_matrix(
        y_prueba,
        predicciones,
        labels=CATEGORIAS
    )

    print(
        pd.DataFrame(
            matriz,
            index=CATEGORIAS,
            columns=CATEGORIAS
        )
    )

    MODELS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(modelo, MODEL_PATH)

    print("\n===================================")
    print("       RESEÑAIA 2.0")
    print("===================================")

    print("Modelo entrenado correctamente.")
    print(f"Modelo guardado en: {MODEL_PATH}")


def cargar_modelo():
    """
    Carga el modelo previamente entrenado.
    """

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "No existe un modelo entrenado. "
            "Ejecuta primero modelo.py"
        )

    return joblib.load(MODEL_PATH)


def predecir_sentimiento(comentario, modelo=None):
    """
    Predice el sentimiento de un comentario.
    """

    if modelo is None:
        modelo = cargar_modelo()

    texto = normalizar_texto(comentario)

    if not texto:
        raise ValueError("El comentario esta vacio.")

    prediccion = modelo.predict([texto])[0]

    probabilidades = modelo.predict_proba([texto])[0]

    resultados = {
        categoria: round(float(probabilidad), 4)
        for categoria, probabilidad in zip(
            modelo.classes_,
            probabilidades
        )
    }

    return {
        "sentimiento": prediccion,
        "probabilidades": resultados,
        "confianza": round(float(max(probabilidades)), 4)
    }


if __name__ == "__main__":

    print("===================================")
    print("       RESEÑAIA 2.0")
    print("       MACHINE LEARNING")
    print("===================================")

    try:
        entrenar_modelo()

    except Exception as error:
        print("\nERROR DURANTE EL ENTRENAMIENTO:")
        print(error)
