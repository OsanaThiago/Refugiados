from pathlib import Path
import sys

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from dashboard.charts import (  # noqa: E402
    mostrar_comparacao,
    mostrar_distribuicao,
    mostrar_evolucao,
    mostrar_nascimentos,
    mostrar_resultados_decisoes,
)
from dashboard.data import carregar_decisoes, carregar_solicitacoes  # noqa: E402
from dashboard.filters import aplicar_filtros, mostrar_filtros  # noqa: E402

st.set_page_config(
    page_title="Solicitações de refúgio no Brasil",
    page_icon="🌎",
    layout="wide",
)
st.title("🌎 Panorama de solicitantes por país")
st.caption("Explore solicitações, decisões e a comparação entre as duas bases.")

visao = st.radio(
    "Escolha a visão",
    ["Solicitações", "Decisões", "Comparar"],
    horizontal=True,
    key="visao_painel",
)

arquivo_solicitacoes = PROJECT_DIR / "solicitacoes.parquet"
arquivo_decisoes = PROJECT_DIR / "decicoes.parquet"
dados = decisoes = None
if visao in ("Solicitações", "Comparar"):
    if not arquivo_solicitacoes.exists():
        st.error(f"Arquivo de solicitações não encontrado: {arquivo_solicitacoes}")
        st.stop()
    try:
        dados = carregar_solicitacoes(arquivo_solicitacoes)
    except Exception as erro:
        st.error(f"Não foi possível carregar solicitacoes.parquet: {erro}")
        st.stop()

if visao in ("Decisões", "Comparar"):
    if not arquivo_decisoes.exists():
        st.error(f"A base de decisões não foi encontrada: {arquivo_decisoes}")
        st.stop()
    try:
        decisoes = carregar_decisoes(arquivo_decisoes)
    except Exception as erro:
        st.error(f"Não foi possível carregar decicoes.parquet: {erro}")
        st.stop()

if visao == "Solicitações":
    obrigatorias = {"PAIS_DE_NASCIMENTO", "DATA_ENTRADA", "DATA_REGISTRO"}
    faltantes = obrigatorias.difference(dados.columns)
    if faltantes:
        st.error("Colunas obrigatórias ausentes: " + ", ".join(sorted(faltantes)))
        st.stop()

    filtros = mostrar_filtros(dados)
    recorte = aplicar_filtros(dados, filtros)
    if recorte.empty:
        st.warning("Nenhum registro encontrado com os filtros selecionados.")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total de pessoas", f"{len(recorte):,}".replace(",", "."))
    c2.metric("Países distintos", int(recorte["PAIS_DE_NASCIMENTO"].nunique()))
    c3.metric("Entradas com data", int(recorte["DATA_ENTRADA"].notna().sum()))
    c4.metric("Registros com data", int(recorte["DATA_REGISTRO"].notna().sum()))

    mostrar_evolucao(recorte)
    mostrar_distribuicao(recorte)
    mostrar_nascimentos(recorte)
    with st.expander("Ver ou baixar os dados filtrados das solicitações"):
        st.dataframe(recorte, use_container_width=True, hide_index=True)
        st.download_button(
            "Baixar recorte em CSV",
            recorte.to_csv(index=False).encode("utf-8-sig"),
            file_name="recorte_solicitacoes.csv",
            mime="text/csv",
        )
elif visao == "Decisões":
    mostrar_resultados_decisoes(decisoes)
else:
    mostrar_comparacao(dados, decisoes)
