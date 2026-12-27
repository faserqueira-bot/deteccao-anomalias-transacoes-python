from pathlib import Path
import unicodedata

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
ENTRADA = BASE / "data" / "sales.csv"
SAIDA = BASE / "data" / "sales_tratado.csv"


def normalizar_status(valor: str) -> str:
    texto = unicodedata.normalize("NFKD", str(valor).strip().lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto


def preparar_dados() -> pd.DataFrame:
    df = pd.read_csv(ENTRADA)
    df = df.drop_duplicates().copy()
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["status"] = df["status"].apply(normalizar_status)
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0)
    df["receita"] = df["quantidade"] * df["preco_unitario"]
    df = df.dropna(subset=["data"]).sort_values("data")
    df.to_csv(SAIDA, index=False, sep=";", decimal=",", encoding="utf-8")
    return df


if __name__ == "__main__":
    dados = preparar_dados()
    print(f"Arquivo tratado salvo em {SAIDA} com {len(dados)} linhas.")
