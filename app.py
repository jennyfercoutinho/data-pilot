import streamlit as st
import plotly.express as px
from metricas import (
    carregar_dados,
    receita_total,
    total_pedidos,
    ticket_medio,
    clientes_unicos,
    taxa_cancelamento,
    receita_por_mes,
    receita_media_por_cliente,
)

from agente import responder_pergunta

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")
st.title("📊 Data Pilot — Painel de Vendas")

df = carregar_dados()

# Menu lateral
menu = st.sidebar.radio("Menu", ["Painel de Vendas", "Chat com os Dados"])

if menu == "Painel de Vendas":
    categorias = ["Todas"] + sorted(df["categoria"].unique().tolist())
    categoria_escolhida = st.sidebar.selectbox("Filtrar por categoria", categorias)

    if categoria_escolhida == "Todas":
        df_filtrado = df
    else:
        df_filtrado = df[df["categoria"] == categoria_escolhida]

    st.subheader(f"Resumo — {categoria_escolhida}")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Receita Total", f"R$ {receita_total(df_filtrado):,.2f}")
    col2.metric("Pedidos Concluídos", total_pedidos(df_filtrado))
    col3.metric("Ticket Médio", f"R$ {ticket_medio(df_filtrado):,.2f}")
    col4.metric("Receita / Cliente", f"R$ {receita_media_por_cliente(df_filtrado):,.2f}")

    col5, col6 = st.columns(2)
    col5.metric("Clientes Únicos", clientes_unicos(df_filtrado))
    col6.metric("Taxa de Cancelamento", f"{taxa_cancelamento(df_filtrado)}%")

    st.subheader("Receita por Mês")
    mensal = receita_por_mes(df_filtrado)
    fig = px.bar(
        mensal,
        x="mes",
        y="receita",
        labels={"mes": "Mês", "receita": "Receita (R$)"},
        text_auto=".2f",
    )
    st.plotly_chart(fig)

    with st.expander("Ver dados filtrados"):
        st.dataframe(df_filtrado)

else:
    st.subheader("💬 Chat com os Dados")
    st.caption("Pergunte em português! A IA escolhe qual função Python chamar — sem inventar números.")
    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []
    for item in st.session_state.mensagens:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
            if item.get("ferramentas"):
                with st.expander("Ferramentas Python usadas"):
                    st.json(item["ferramentas"])
    pergunta = st.chat_input("Ex.: Qual a receita média por cliente? Ou qual a receita de Eletronicos?")
    if pergunta:
        st.session_state.mensagens.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)
        with st.chat_message("assistant"):
            with st.spinner("Consultando os dados..."):
                resposta, ferramentas = responder_pergunta(pergunta, df)
            st.markdown(resposta)
            if ferramentas:
                with st.expander("Ferramentas Python usadas"):
                    st.json(ferramentas)
        st.session_state.mensagens.append(
            {"role": "assistant", "content": resposta, "ferramentas": ferramentas}
        )