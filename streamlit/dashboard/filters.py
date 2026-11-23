import pandas as pd
import streamlit as st


TODOS_PAISES = "Todos os pa\u00edses"


def mostrar_filtros(dados: pd.DataFrame) -> dict:
    """Desenha os controles laterais e retorna as escolhas do usu\u00e1rio."""
    st.sidebar.header("Filtros")
    paises = sorted(dados["PAIS_DE_NASCIMENTO"].dropna().astype(str).unique())
    pais = st.sidebar.selectbox("Pa\u00eds de nascimento", [TODOS_PAISES, *paises])
    sexos = sorted(dados["SEXO"].dropna().astype(str).unique()) if "SEXO" in dados else []
    sexo = st.sidebar.selectbox("Sexo", ["Todos", *sexos])
    ufs = sorted(dados["UNIDADE_FEDERACAO_RESIDENCIA"].dropna().astype(str).unique()) if "UNIDADE_FEDERACAO_RESIDENCIA" in dados else []
    uf = st.sidebar.selectbox("UF de resid\u00eancia", ["Todas", *ufs])
    eixo = st.sidebar.selectbox(
        "Filtrar per\u00edodo pela data de", ["Entrada", "Registro", "Entrada ou registro"]
    )
    if eixo == "Entrada ou registro":
        datas = pd.concat([dados["DATA_ENTRADA"].dropna(), dados["DATA_REGISTRO"].dropna()])
    else:
        coluna_data = "DATA_ENTRADA" if eixo == "Entrada" else "DATA_REGISTRO"
        datas = dados[coluna_data].dropna()
    if datas.empty:
        st.warning("A base n\u00e3o cont\u00e9m datas v\u00e1lidas para filtrar.")
        st.stop()

    anos_disponiveis = sorted(datas.dt.year.unique().tolist(), reverse=True)
    anos = st.sidebar.multiselect(
        "Ano", options=anos_disponiveis, default=[anos_disponiveis[0]],
        format_func=lambda valor: str(valor),
        key="filtro_anos_padrao_2026",
        help="Por padr\u00e3o, somente o ano mais recente vem selecionado.",
    )
    nomes_meses = [
        "Janeiro", "Fevereiro", "Mar\u00e7o", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
    ]
    meses_disponiveis = sorted(datas[datas.dt.year.isin(anos)].dt.month.unique().tolist())
    mes_selecionado = st.sidebar.selectbox(
        "M\u00eas (opcional)", options=[None, *meses_disponiveis],
        format_func=lambda valor: "Todos os meses" if valor is None else nomes_meses[valor - 1],
        key="filtro_mes_padrao_todos",
        help="Escolha um m\u00eas para restringir o per\u00edodo.",
    )
    meses = list(range(1, 13)) if mes_selecionado is None else [mes_selecionado]
    ano = pd.Timestamp.today().year
    referencia = st.sidebar.number_input(
        "Ano de refer\u00eancia para estimar idade", min_value=1900,
        max_value=ano + 1, value=ano, step=1,
    )
    return {"pais": pais, "sexo": sexo, "uf": uf, "eixo": eixo,
            "anos": anos, "meses": meses, "ano_referencia": int(referencia)}


def aplicar_filtros(dados: pd.DataFrame, filtros: dict) -> pd.DataFrame:
    """Aplica filtros demogr\u00e1ficos e de per\u00edodo em uma c\u00f3pia da base."""
    recorte = dados.copy()
    if filtros["pais"] != TODOS_PAISES:
        recorte = recorte[recorte["PAIS_DE_NASCIMENTO"].astype(str).eq(filtros["pais"])]
    if filtros["sexo"] != "Todos" and "SEXO" in recorte:
        recorte = recorte[recorte["SEXO"].astype(str).eq(filtros["sexo"])]
    if filtros["uf"] != "Todas" and "UNIDADE_FEDERACAO_RESIDENCIA" in recorte:
        recorte = recorte[recorte["UNIDADE_FEDERACAO_RESIDENCIA"].astype(str).eq(filtros["uf"])]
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
