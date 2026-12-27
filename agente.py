import json
import os

import pandas as pd
import requests
from dotenv import load_dotenv

from src.metricas import (
    receita_media_por_cliente,
    receita_por_categoria,
    receita_por_mes,
    receita_total,
    ticket_medio,
    top_cidades,
    total_pedidos,
)

load_dotenv()


def _configuracao(nome: str, padrao: str | None = None) -> str | None:
    valor = os.getenv(nome)
    if valor:
        return valor
    try:
        import streamlit as st

        return st.secrets.get(nome, padrao)
    except Exception:
        return padrao


API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODELO = _configuracao("OPENROUTER_MODEL", "openrouter/free")


def _categoria_schema():
    return {
        "type": "object",
        "properties": {
            "categoria": {
                "type": ["string", "null"],
                "description": "Categoria opcional: Eletrônicos, Casa, Esporte, Beleza ou Livros. Use null para todas.",
            }
        },
        "additionalProperties": False,
    }


FERRAMENTAS = [
    {"type": "function", "function": {"name": "receita_total", "description": "Calcula a receita total dos pedidos concluídos, opcionalmente por categoria.", "parameters": _categoria_schema()}},
    {"type": "function", "function": {"name": "total_pedidos", "description": "Conta os pedidos concluídos, opcionalmente por categoria.", "parameters": _categoria_schema()}},
    {"type": "function", "function": {"name": "ticket_medio", "description": "Calcula o ticket médio dos pedidos concluídos, opcionalmente por categoria.", "parameters": _categoria_schema()}},
    {"type": "function", "function": {"name": "receita_media_por_cliente", "description": "Calcula a receita média por cliente nos pedidos concluídos, opcionalmente por categoria.", "parameters": _categoria_schema()}},
    {"type": "function", "function": {"name": "receita_por_mes", "description": "Retorna a receita mensal dos pedidos concluídos, opcionalmente por categoria.", "parameters": _categoria_schema()}},
    {"type": "function", "function": {"name": "receita_por_categoria", "description": "Retorna a receita total agrupada por categoria.", "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
    {"type": "function", "function": {"name": "top_cidades", "description": "Retorna as cidades com maior receita em pedidos concluídos.", "parameters": {"type": "object", "properties": {"limite": {"type": "integer", "description": "Quantidade de cidades, padrão 5."}}, "additionalProperties": False}}},
]


def executar_ferramenta(df: pd.DataFrame, nome: str, argumentos: dict):
    categoria = argumentos.get("categoria")
    if nome == "receita_total":
        return {"receita_total": round(receita_total(df, categoria), 2), "categoria": categoria or "Todas"}
    if nome == "total_pedidos":
        return {"total_pedidos": total_pedidos(df, categoria), "categoria": categoria or "Todas"}
    if nome == "ticket_medio":
        return {"ticket_medio": round(ticket_medio(df, categoria), 2), "categoria": categoria or "Todas"}
    if nome == "receita_media_por_cliente":
        return {"receita_media_por_cliente": round(receita_media_por_cliente(df, categoria), 2), "categoria": categoria or "Todas"}
    if nome == "receita_por_mes":
        dados = receita_por_mes(df, categoria)
        return {"receita_por_mes": [{"mes": d.strftime("%Y-%m"), "receita": round(float(v), 2)} for d, v in zip(dados["mes"], dados["receita"])]}
    if nome == "receita_por_categoria":
        dados = receita_por_categoria(df)
        return {"receita_por_categoria": [{"categoria": c, "receita": round(float(v), 2)} for c, v in zip(dados["categoria"], dados["receita"])]}
    if nome == "top_cidades":
        dados = top_cidades(df, int(argumentos.get("limite", 5)))
        return {"top_cidades": [{"cidade": c, "receita": round(float(v), 2)} for c, v in zip(dados["cidade"], dados["receita"])]}
    raise ValueError(f"Ferramenta desconhecida: {nome}")


def _chamar_modelo(mensagens: list[dict], usar_ferramentas: bool = True) -> dict:
    chave = _configuracao("OPENROUTER_API_KEY")
    if not chave:
        raise RuntimeError("OPENROUTER_API_KEY não encontrada. Copie .env.example para .env e preencha sua chave.")
    payload = {"model": MODELO, "messages": mensagens}
    if usar_ferramentas:
        payload["tools"] = FERRAMENTAS
        payload["tool_choice"] = "auto"
    resposta = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {chave}", "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]


def responder_pergunta(df: pd.DataFrame, pergunta: str) -> str:
    mensagens = [
        {
            "role": "system",
            "content": (
                "Você é o Data Pilot, um assistente de análise de vendas. "
                "Use as ferramentas para obter números; nunca invente valores. "
                "Responda em português, de forma curta e clara, citando a métrica calculada."
            ),
        },
        {"role": "user", "content": pergunta},
    ]
    mensagem = _chamar_modelo(mensagens)
    chamadas = mensagem.get("tool_calls") or []
    if not chamadas:
        return mensagem.get("content") or "Não consegui identificar uma métrica para essa pergunta."

    mensagens.append(mensagem)
    for chamada in chamadas:
        nome = chamada["function"]["name"]
        argumentos = json.loads(chamada["function"].get("arguments") or "{}")
        resultado = executar_ferramenta(df, nome, argumentos)
        mensagens.append(
            {
                "role": "tool",
                "tool_call_id": chamada["id"],
                "name": nome,
                "content": json.dumps(resultado, ensure_ascii=False),
            }
        )
    final = _chamar_modelo(mensagens, usar_ferramentas=False)
    return final.get("content") or "A métrica foi calculada, mas o modelo não devolveu uma explicação."