import pandas as pd
import plotly.express as px
import streamlit as st

TEMA = "plotly_white"


def mostrar_evolucao(dados: pd.DataFrame) -> None:
    st.subheader("Evolu\u00e7\u00e3o mensal")
    series = []
    for coluna, rotulo in (("DATA_ENTRADA", "Entradas"), ("DATA_REGISTRO", "Registros")):
        mensal = (dados.dropna(subset=[coluna]).set_index(coluna).resample("MS").size()
                  .rename(rotulo).rename_axis("M\u00eas").reset_index())
        series.append(mensal)
    evolucao = series[0].merge(series[1], on="M\u00eas", how="outer").fillna(0).sort_values("M\u00eas")
    if evolucao.empty:
        st.info("N\u00e3o h\u00e1 datas de entrada ou registro neste recorte.")
        return
    figura = px.line(evolucao, x="M\u00eas", y=["Entradas", "Registros"], markers=True,
                     title="Entradas e registros por m\u00eas", template=TEMA)
    figura.update_layout(xaxis_title="M\u00eas", yaxis_title="Pessoas", legend_title="Evento")
    st.plotly_chart(figura, use_container_width=True)


def mostrar_barras(dados: pd.DataFrame, coluna: str, titulo: str, limite: int = 12) -> None:
    if coluna not in dados:
        st.info(f"A coluna {coluna} n\u00e3o est\u00e1 dispon\u00edvel na base.")
        return
    contagem = (dados[coluna].fillna("N\u00e3o informado").value_counts().head(limite)
                .rename_axis("Categoria").reset_index(name="Pessoas"))
    if contagem.empty:
        st.info("N\u00e3o h\u00e1 dados para exibir neste recorte.")
        return
    figura = px.bar(contagem.sort_values("Pessoas"), x="Pessoas", y="Categoria",
                    orientation="h", text="Pessoas", title=titulo, template=TEMA)
    figura.update_layout(xaxis_title="Pessoas", yaxis_title="")
    st.plotly_chart(figura, use_container_width=True)


def mostrar_distribuicao(dados: pd.DataFrame) -> None:
    st.subheader("Perfil das pessoas")
    esquerda, direita = st.columns(2)
    with esquerda:
        mostrar_barras(dados, "MUN_RESIDENCIA", "Munic\u00edpios de resid\u00eancia mais comuns")
        mostrar_barras(dados, "EST_CIV", "Estado civil")
    with direita:
        mostrar_barras(dados, "SEXO", "Distribui\u00e7\u00e3o por sexo")
        mostrar_barras(dados, "UNIDADE_FEDERACAO_RESIDENCIA", "UF de resid\u00eancia")


def mostrar_idades(dados: pd.DataFrame, ano_referencia: int) -> None:
    st.subheader("Idade estimada e ano de nascimento")
    if "ANONASCIMENTO" not in dados:
        st.info("A coluna ANONASCIMENTO n\u00e3o est\u00e1 dispon\u00edvel na base.")
        return
    etaria = dados.dropna(subset=["ANONASCIMENTO"]).copy()
    etaria["IDADE_ESTIMADA"] = ano_referencia - etaria["ANONASCIMENTO"]
    etaria = etaria[etaria["IDADE_ESTIMADA"].between(0, 120)]
    if etaria.empty:
        st.info("N\u00e3o h\u00e1 anos de nascimento v\u00e1lidos neste recorte.")
        return
    col1, col2 = st.columns(2)
    with col1:
        figura = px.histogram(etaria, x="IDADE_ESTIMADA", nbins=30,
                              title=f"Idade estimada em {ano_referencia}", template=TEMA)
        figura.update_layout(xaxis_title="Idade (anos)", yaxis_title="Pessoas")
        st.plotly_chart(figura, use_container_width=True)
    with col2:
        anos = (etaria["ANONASCIMENTO"].astype(int).value_counts().sort_index()
                .rename_axis("Ano de nascimento").reset_index(name="Pessoas"))
        figura = px.line(anos, x="Ano de nascimento", y="Pessoas", markers=True,
                         title="Pessoas por ano de nascimento", template=TEMA)
        st.plotly_chart(figura, use_container_width=True)
    st.caption(f"Idade mediana estimada: {etaria['IDADE_ESTIMADA'].median():.0f} anos. Estimativa baseada apenas no ano de nascimento.")
