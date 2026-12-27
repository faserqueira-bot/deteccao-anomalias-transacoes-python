from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
ARQUIVO_TRATADO = BASE / "data" / "sales_tratado.csv"


def carregar_dados() -> pd.DataFrame:
    df = pd.read_csv(ARQUIVO_TRATADO, sep=";", decimal=",", parse_dates=["data"])
    return df


def pedidos_concluidos(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    dados = df[df["status"] == "concluido"].copy()
    if categoria and categoria != "Todas":
        dados = dados[dados["categoria"] == categoria]
    return dados


def receita_total(df: pd.DataFrame, categoria: str | None = None) -> float:
    return float(pedidos_concluidos(df, categoria)["receita"].sum())


def total_pedidos(df: pd.DataFrame, categoria: str | None = None) -> int:
    return int(pedidos_concluidos(df, categoria)["pedido_id"].nunique())


def ticket_medio(df: pd.DataFrame, categoria: str | None = None) -> float:
    pedidos = total_pedidos(df, categoria)
    return receita_total(df, categoria) / pedidos if pedidos else 0.0


def receita_media_por_cliente(df: pd.DataFrame, categoria: str | None = None) -> float:
    dados = pedidos_concluidos(df, categoria)
    clientes = dados["cliente_id"].nunique()
    return float(dados["receita"].sum() / clientes) if clientes else 0.0


def receita_por_mes(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    dados = pedidos_concluidos(df, categoria)
    resultado = (
        dados.assign(mes=dados["data"].dt.to_period("M").dt.to_timestamp())
        .groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )
    return resultado


def receita_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    dados = pedidos_concluidos(df)
    return (
        dados.groupby("categoria", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
    )


def top_cidades(df: pd.DataFrame, limite: int = 5) -> pd.DataFrame:
    dados = pedidos_concluidos(df)
    return (
        dados.groupby("cidade", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
        .head(limite)
    )
