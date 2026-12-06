import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_DATASET = BASE_DIR / "data" / "dataset.csv"

df = pd.read_csv(RUTA_DATASET, encoding="utf-8")

print("===================================")
print("       RESEÑAIA 2.0")
print("       VALIDACION DEL DATASET")
print("===================================")

print("\nTotal de opiniones:", len(df))

print("\nOpiniones por sentimiento:")
print(df["sentimiento"].value_counts())

print("\nOpiniones por sector:")
print(df["sector"].value_counts())

print("\nValores faltantes:")
print(df.isnull().sum())

print("\nDuplicados:", df.duplicated(subset=["comentario"]).sum())

print("\nCategorías:")
print(sorted(df["sentimiento"].unique()))

print("\nDataset cargado correctamente.")
