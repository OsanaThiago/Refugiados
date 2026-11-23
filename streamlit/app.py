from pathlib import Path
import sys

import streamlit as st

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from dashboard.charts import (mostrar_distribuicao, mostrar_evolucao, mostrar_idades)
from dashboard.data import carregar_dados
from dashboard.filters import aplicar_filtros, mostrar_filtros

st.set_page_config(page_title="Panorama por país", page_icon="\U0001F30E", layout="wide")
st.title("\U0001F30E Panorama de solicitantes por país")
st.caption("Explore a evolução das entradas e dos registros e o perfil das pessoas.")

arquivo = PROJECT_DIR / "dados.parquet"
if not arquivo.exists():
    st.error(f"Arquivo não encontrado: {arquivo}")
    st.stop()

try:
    dados = carregar_dados(arquivo)
except Exception as erro:
    st.error(f"Não foi possível carregar a base: {erro}")
    st.stop()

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
c1.metric("Pessoas no recorte", f"{len(recorte):,}".replace(",", "."))
c2.metric("Países de nascimento", int(recorte["PAIS_DE_NASCIMENTO"].nunique()))
c3.metric("Entradas com data", int(recorte["DATA_ENTRADA"].notna().sum()))
c4.metric("Registros com data", int(recorte["DATA_REGISTRO"].notna().sum()))

mostrar_evolucao(recorte)
mostrar_distribuicao(recorte)
mostrar_idades(recorte, filtros["ano_referencia"])
