import os
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_DIR / "data_processed" / "sales_clean.csv"

# Extração dos dados - E
df = pd.read_csv(PROJECT_DIR / "data" / "sales.csv")

# Diagnóstico
print(df.head())
print(df.shape)
print(df.dtypes)
print("-" * 30)

# Transformação - T
df["data"] = pd.to_datetime(df["data"], errors="coerce")
df["mes"] = df["data"].dt.to_period("M").astype(str)
df["status"] = df["status"].str.strip().str.lower()
df = df.drop_duplicates()
df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)

# Carregamento dos dados - L
os.makedirs(OUTPUT_PATH.parent, exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False, decimal=",", sep=";")
print(f"Operação concluída com sucesso! Dado limpo salvo em '{OUTPUT_PATH}'")
