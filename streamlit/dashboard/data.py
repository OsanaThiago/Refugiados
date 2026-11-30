from pathlib import Path

import pandas as pd
import streamlit as st


ESTADOS = {
    11: "Rondônia", 12: "Acre", 13: "Amazonas", 14: "Roraima",
    15: "Pará", 16: "Amapá", 17: "Tocantins", 21: "Maranhão",
    22: "Piauí", 23: "Ceará", 24: "Rio Grande do Norte",
    25: "Paraíba", 26: "Pernambuco", 27: "Alagoas", 28: "Sergipe",
    29: "Bahia", 31: "Minas Gerais", 32: "Espírito Santo",
    33: "Rio de Janeiro", 35: "São Paulo", 41: "Paraná",
    42: "Santa Catarina", 43: "Rio Grande do Sul",
    50: "Mato Grosso do Sul", 51: "Mato Grosso", 52: "Goiás",
    53: "Distrito Federal",
}


def _ler_parquet(caminho: Path) -> pd.DataFrame:
    return pd.read_parquet(caminho)


@st.cache_data
def carregar_solicitacoes(caminho: Path) -> pd.DataFrame:
    """Lê e prepara a base de pedidos de refúgio."""
    dados = _ler_parquet(caminho)
    for coluna in ("DATA_ENTRADA", "DATA_REGISTRO"):
        if coluna in dados:
            dados[coluna] = pd.to_datetime(dados[coluna], dayfirst=True, errors="coerce")
    for coluna in dados.select_dtypes(include=["object", "string"]).columns:
        dados[coluna] = dados[coluna].astype("string").str.strip()
        dados[coluna] = dados[coluna].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA, "X": "Não respondeu"})
    if "SEXO" in dados:
        dados["SEXO"] = dados["SEXO"].replace({"M": "Masculino", "F": "Feminino"})
    if "ANONASCIMENTO" in dados:
        dados["ANONASCIMENTO"] = pd.to_numeric(dados["ANONASCIMENTO"], errors="coerce")
    return dados


@st.cache_data
def carregar_decisoes(caminho: Path) -> pd.DataFrame:
    """Lê e prepara a base independente de decisões do CONARE."""
    dados = _ler_parquet(caminho)
    for coluna in dados.select_dtypes(include=["object", "string"]).columns:
        dados[coluna] = dados[coluna].astype("string").str.strip()
    if "CIDADE_edit" in dados:
        dados["CIDADE_edit"] = dados["CIDADE_edit"].replace({"x": "Não informada", "X": "Não informada"})
    if "UF" in dados:
        dados["UF"] = dados["UF"].map(
            lambda valor: ESTADOS.get(int(valor), str(valor))
            if pd.notna(valor) and str(valor).isdigit() else valor
        )
    if "ANO_DECISAO" in dados:
        dados["ANO_DECISAO"] = pd.to_numeric(dados["ANO_DECISAO"], errors="coerce")
    if "IDADE" in dados:
        dados["IDADE"] = pd.to_numeric(dados["IDADE"], errors="coerce")
    return dados
