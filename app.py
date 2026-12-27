import plotly.express as px
import streamlit as st

from src.agente import responder_pergunta
from src.metricas import (
    carregar_dados,
    receita_media_por_cliente,
    receita_por_categoria,
    receita_por_mes,
    receita_total,
    ticket_medio,
    top_cidades,
    total_pedidos,
)

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")
st.title("📊 Data Pilot")
st.caption("Painel de vendas com conversa em linguagem natural. O Python calcula; a IA só explica.")

try:
    df = carregar_dados()
except FileNotFoundError:
    st.error("Arquivo tratado não encontrado. Rode primeiro: python scripts/preparar_dados.py")
    st.stop()

menu = st.sidebar.radio("Menu", ["Painel de vendas", "Conversar com os dados"])


def moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


if menu == "Painel de vendas":
    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    categoria = st.selectbox("Categoria", categorias)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Receita total", moeda(receita_total(df, categoria)))
    col2.metric("Pedidos concluídos", total_pedidos(df, categoria))
    col3.metric("Ticket médio", moeda(ticket_medio(df, categoria)))
    col4.metric("Receita média por cliente", moeda(receita_media_por_cliente(df, categoria)))

    mensal = receita_por_mes(df, categoria)
    figura_mensal = px.line(mensal, x="mes", y="receita", markers=True, title="Receita por mês")
    figura_mensal.update_layout(xaxis_title="Mês", yaxis_title="Receita (R$)")
    st.plotly_chart(figura_mensal, use_container_width=True)

    col_esq, col_dir = st.columns(2)
    por_categoria = receita_por_categoria(df)
    figura_categoria = px.bar(por_categoria, x="categoria", y="receita", title="Receita por categoria")
    col_esq.plotly_chart(figura_categoria, use_container_width=True)

    cidades = top_cidades(df, 5)
    figura_cidades = px.bar(cidades, x="receita", y="cidade", orientation="h", title="Top 5 cidades por receita")
    figura_cidades.update_layout(yaxis={"categoryorder": "total ascending"})
    col_dir.plotly_chart(figura_cidades, use_container_width=True)
else:
    st.subheader("Pergunte sobre as vendas")
    st.write("Exemplos: “Qual foi a receita total?”, “Qual é o ticket médio de Eletrônicos?”, “Qual é a receita média por cliente?”")

    if "historico" not in st.session_state:
        st.session_state.historico = []

    for autor, texto in st.session_state.historico:
        with st.chat_message(autor):
            st.write(texto)

    pergunta = st.chat_input("Digite sua pergunta em português")
    if pergunta:
        st.session_state.historico.append(("user", pergunta))
        with st.chat_message("user"):
            st.write(pergunta)
        with st.chat_message("assistant"):
            with st.spinner("Calculando com as ferramentas..."):
                try:
                    resposta = responder_pergunta(df, pergunta)
                except Exception as erro:
                    resposta = f"Não consegui responder agora: {erro}"
            st.write(resposta)
        st.session_state.historico.append(("assistant", resposta))
