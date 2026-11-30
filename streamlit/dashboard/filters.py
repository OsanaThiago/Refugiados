import pandas as pd
import streamlit as st


TODOS_PAISES = "Todos os países"


def mostrar_filtros(dados: pd.DataFrame) -> dict:
    """Desenha os controles laterais e retorna as escolhas do usuário."""
    st.sidebar.header("Filtros")
    paises = sorted(dados["PAIS_DE_NASCIMENTO"].dropna().astype(str).unique())
    pais = st.sidebar.selectbox("País de nascimento", [TODOS_PAISES, *paises])
    sexos = sorted(dados["SEXO"].dropna().astype(str).unique()) if "SEXO" in dados else []
    sexo = st.sidebar.selectbox("Sexo", ["Todos", *sexos])
    ufresi = sorted(dados["UNIDADE_FEDERACAO_RESIDENCIA"].dropna().astype(str).unique()) if "UNIDADE_FEDERACAO_RESIDENCIA" in dados else []
    ufreceb = sorted(dados["UNIDADE_FEDERACAO_RECEBIMENTO"].dropna().astype(str).unique()) if "UNIDADE_FEDERACAO_RECEBIMENTO" in dados else []
    uf = st.sidebar.selectbox("UF de residência", ["Todas", *ufresi])
    uf_recebimento = st.sidebar.selectbox("UF de recebimento", ["Todas", *ufreceb])
    eixo = st.sidebar.selectbox(
        "Filtrar período pela data de", ["Entrada", "Registro", "Entrada ou registro"]
    )
    if eixo == "Entrada ou registro":
        datas = pd.concat([dados["DATA_ENTRADA"].dropna(), dados["DATA_REGISTRO"].dropna()])
    else:
        coluna_data = "DATA_ENTRADA" if eixo == "Entrada" else "DATA_REGISTRO"
        datas = dados[coluna_data].dropna()
    if datas.empty:
        st.warning("A base não contém datas válidas para filtrar.")
        st.stop()

    anos_disponiveis = sorted(datas.dt.year.unique().tolist(), reverse=True)
    anos = st.sidebar.multiselect(
        "Ano", options=anos_disponiveis, default=[anos_disponiveis[0]],
        format_func=lambda valor: str(valor),
        key="filtro_anos_padrao_2026",
        help="Por padrão, somente o ano mais recente vem selecionado.",
    )
    nomes_meses = [
        "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
    ]
    meses_disponiveis = sorted(datas[datas.dt.year.isin(anos)].dt.month.unique().tolist())
    mes_selecionado = st.sidebar.selectbox(
        "Mês (opcional)", options=[None, *meses_disponiveis],
        format_func=lambda valor: "Todos os meses" if valor is None else nomes_meses[valor - 1],
        key="filtro_mes_padrao_todos",
        help="Escolha um mês para restringir o período.",
    )
    meses = list(range(1, 13)) if mes_selecionado is None else [mes_selecionado]
    return {"pais": pais, "sexo": sexo, "uf": uf,
            "uf_recebimento": uf_recebimento, "eixo": eixo,
            "anos": anos, "meses": meses}


def aplicar_filtros(dados: pd.DataFrame, filtros: dict) -> pd.DataFrame:
    """Aplica filtros demográficos e de período em uma cópia da base."""
    recorte = dados.copy()
    if filtros["pais"] != TODOS_PAISES:
        recorte = recorte[recorte["PAIS_DE_NASCIMENTO"].astype(str).eq(filtros["pais"])]
    if filtros["sexo"] != "Todos" and "SEXO" in recorte:
        recorte = recorte[recorte["SEXO"].astype(str).eq(filtros["sexo"])]
    if filtros["uf"] != "Todas" and "UNIDADE_FEDERACAO_RESIDENCIA" in recorte:
        recorte = recorte[recorte["UNIDADE_FEDERACAO_RESIDENCIA"].astype(str).eq(filtros["uf"])]
    if filtros["uf_recebimento"] != "Todas" and "UNIDADE_FEDERACAO_RECEBIMENTO" in recorte:
        recorte = recorte[recorte["UNIDADE_FEDERACAO_RECEBIMENTO"].astype(str).eq(filtros["uf_recebimento"])]
    def corresponde_ao_periodo(coluna: str) -> pd.Series:
        datas = recorte[coluna]
        mascara = datas.dt.year.isin(filtros["anos"])
        if len(filtros["meses"]) < 12:
            mascara &= datas.dt.month.isin(filtros["meses"])
        return mascara

    if filtros["eixo"] == "Entrada ou registro":
        mascara = corresponde_ao_periodo("DATA_ENTRADA") | corresponde_ao_periodo("DATA_REGISTRO")
    else:
        coluna = "DATA_ENTRADA" if filtros["eixo"] == "Entrada" else "DATA_REGISTRO"
        mascara = corresponde_ao_periodo(coluna)
    return recorte.loc[mascara].copy()
