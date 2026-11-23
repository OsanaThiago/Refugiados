from pathlib import Path

import pandas as pd
import streamlit as st


@st.cache_data
def carregar_dados(caminho: Path) -> pd.DataFrame:
    """Carrega e padroniza os campos usados no painel."""
    if caminho.suffix.lower() == ".parquet":
        dados = pd.read_parquet(caminho)
    else:
        dados = pd.read_csv(caminho, sep=";", encoding="utf-8", low_memory=False)

    for coluna in ("DATA_ENTRADA", "DATA_REGISTRO"):
        if coluna in dados:
            dados[coluna] = pd.to_datetime(dados[coluna], errors="coerce")
    for coluna in dados.select_dtypes(include=["object", "string"]).columns:
        dados[coluna] = dados[coluna].astype("string").str.strip()
        dados[coluna] = dados[coluna].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    if "ANONASCIMENTO" in dados:
        dados["ANONASCIMENTO"] = pd.to_numeric(dados["ANONASCIMENTO"], errors="coerce")
    return dados
