import pandas as pd
import plotly.express as px
import streamlit as st

TEMA = "plotly_white"


def mostrar_evolucao(dados: pd.DataFrame) -> None:
    st.subheader("Evolução mensal")
    series = []
    for coluna, rotulo in (("DATA_ENTRADA", "Entradas"), ("DATA_REGISTRO", "Registros")):
        mensal = (dados.dropna(subset=[coluna]).set_index(coluna).resample("MS").size()
                  .rename(rotulo).rename_axis("Mês").reset_index())
        series.append(mensal)
    evolucao = series[0].merge(series[1], on="Mês", how="outer").fillna(0).sort_values("Mês")
    if evolucao.empty:
        st.info("Não há datas de entrada ou registro neste recorte.")
        return
    figura = px.line(evolucao, x="Mês", y=["Entradas", "Registros"], markers=True,
                     title="Entradas e registros por mês", template=TEMA)
    figura.update_layout(xaxis_title="Mês", yaxis_title="Pessoas", legend_title="Evento")
    st.plotly_chart(figura, use_container_width=True)


def mostrar_barras(dados: pd.DataFrame, coluna: str, titulo: str, limite: int = 12) -> None:
    if coluna not in dados:
        st.info(f"A coluna {coluna} não está disponível na base.")
        return
    contagem = (dados[coluna].fillna("Não informado").value_counts().head(limite)
                .rename_axis("Categoria").reset_index(name="Pessoas"))
    if contagem.empty:
        st.info("Não há dados para exibir neste recorte.")
        return
    figura = px.bar(contagem.sort_values("Pessoas"), x="Pessoas", y="Categoria",
                    orientation="h", text="Pessoas", title=titulo, template=TEMA)
    figura.update_layout(xaxis_title="Pessoas", yaxis_title="")
    st.plotly_chart(figura, use_container_width=True)


def mostrar_distribuicao(dados: pd.DataFrame) -> None:
    st.subheader("Perfil das pessoas")
    esquerda, direita = st.columns(2)
    with esquerda:
        mostrar_barras(dados, "MUN_RESIDENCIA", "Municípios de residência mais comuns")
        mostrar_barras(dados, "EST_CIV", "Estado civil")
    with direita:
        mostrar_barras(dados, "SEXO", "Distribuição por sexo")
        mostrar_barras(dados, "UNIDADE_FEDERACAO_RESIDENCIA", "UF de residência")
        mostrar_barras(dados, "UNIDADE_FEDERACAO_RECEBIMENTO", "UF de recebimento")


def mostrar_nascimentos(dados: pd.DataFrame) -> None:
    """Mostra o perfil etário disponível sem estimar idade a partir do ano."""
    st.subheader("Perfil etário")
    if "ANONASCIMENTO" not in dados:
        st.info("A coluna de ano de nascimento não está disponível na base de solicitações.")
        return
    nascimentos = dados.dropna(subset=["ANONASCIMENTO"]).copy()
    nascimentos["ANONASCIMENTO"] = pd.to_numeric(nascimentos["ANONASCIMENTO"], errors="coerce")
    nascimentos = nascimentos[nascimentos["ANONASCIMENTO"].between(1900, pd.Timestamp.today().year)]
    if nascimentos.empty:
        st.info("Não há anos de nascimento válidos para exibir.")
        return
    contagem = (nascimentos["ANONASCIMENTO"].astype(int).value_counts().sort_index()
                .rename_axis("Ano de nascimento").reset_index(name="Solicitações"))
    figura = px.bar(contagem, x="Ano de nascimento", y="Solicitações",
                    title="Solicitações por ano de nascimento", template=TEMA)
    figura.update_layout(xaxis_title="Ano de nascimento", yaxis_title="Solicitações")
    st.plotly_chart(figura, use_container_width=True)


def mostrar_idades(dados: pd.DataFrame) -> None:
    st.subheader("Distribuição por idade")
    if "IDADE" not in dados:
        st.info("A coluna IDADE não está disponível na base de decisões.")
        return
    etaria = dados.dropna(subset=["IDADE"]).copy()
    etaria = etaria[etaria["IDADE"].between(0, 120)]
    if etaria.empty:
        st.info("Não há idades válidas para exibir.")
        return
    figura = px.histogram(etaria, x="IDADE", nbins=30,
                          title="Idades registradas nas decisões", template=TEMA)
    figura.update_layout(xaxis_title="Idade (anos)", yaxis_title="Registros")
    st.plotly_chart(figura, use_container_width=True)


def mostrar_resultados_decisoes(decisoes: pd.DataFrame) -> None:
    """Resume os desfechos publicados, sem associá-los a pedidos individuais."""
    st.subheader("Resultados das decisões de refúgio")
    mostrar_idades(decisoes)
    if "TIPO_PROCESSO" not in decisoes:
        st.warning(
            "O arquivo decicoes.parquet ainda não contém a base de decisões. "
            "Execute as células de preparação do notebook exp-trat.ipynb para atualizá-lo."
        )
        return

    resultados = decisoes["TIPO_PROCESSO"].fillna("Não informado").value_counts()
    total = int(resultados.sum())
    favoraveis = int(resultados[resultados.index.astype(str).str.startswith(("DEFERIDO", "EXTENSÃO DEFERIDA"), na=False)].sum())
    m1, m2, m3 = st.columns(3)
    m1.metric("Decisões na base", f"{total:,}".replace(",", "."))
    m2.metric("Deferimentos", f"{favoraveis:,}".replace(",", "."))
    m3.metric("Percentual deferido", f"{favoraveis / total:.1%}" if total else "?")

    contagem = resultados.rename_axis("Resultado").reset_index(name="Decisões")
    fig = px.bar(contagem.sort_values("Decisões"), x="Decisões", y="Resultado",
                 orientation="h", text="Decisões", title="Decisões por resultado",
                 template=TEMA)
    fig.update_layout(xaxis_title="Decisões", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    if "ANO_DECISAO" in decisoes:
        por_ano = (decisoes.dropna(subset=["ANO_DECISAO"]).groupby(
            ["ANO_DECISAO", "TIPO_PROCESSO"], as_index=False
        ).size().rename(columns={"size": "Decisões"}))
        if not por_ano.empty:
            fig = px.line(por_ano, x="ANO_DECISAO", y="Decisões", color="TIPO_PROCESSO",
                          markers=True, title="Resultados por ano da decisão", template=TEMA)
            fig.update_layout(xaxis_title="Ano da decisão", yaxis_title="Decisões",
                              legend_title="Resultado")
            st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "As decisões são exibidas como uma base agregada independente. "
        "Os arquivos não possuem identificador comum para vincular cada decisão a uma solicitação individual."
    )


def mostrar_comparacao(solicitacoes: pd.DataFrame, decisoes: pd.DataFrame) -> None:
    """Compara volumes publicados sem tratar as bases independentes como coorte."""
    st.subheader("Solicitações e decisões lado a lado")
    solicitacoes_validas = solicitacoes.dropna(subset=["DATA_ENTRADA"])
    total_decisoes = len(decisoes)
    if "TIPO_PROCESSO" in decisoes:
        deferidas = decisoes["TIPO_PROCESSO"].astype("string").str.startswith(
            ("DEFERIDO", "EXTENSÃO DEFERIDA"), na=False
        )
        n_deferidas = int(deferidas.sum())
    else:
        n_deferidas = 0

    m1, m2, m3 = st.columns(3)
    m1.metric("Solicitações na base", f"{len(solicitacoes):,}".replace(",", "."))
    m2.metric("Decisões na base", f"{total_decisoes:,}".replace(",", "."))
    m3.metric(
        "Deferimentos", f"{n_deferidas:,}".replace(",", "."),
        help="Contagem de resultados deferidos na base de decisões.",
    )

    solicitacoes_ano = (solicitacoes_validas.assign(Ano=solicitacoes_validas["DATA_ENTRADA"].dt.year)
                        .groupby("Ano").size().rename("Solicitações"))
    if "ANO_DECISAO" in decisoes:
        decisoes_ano = (decisoes.dropna(subset=["ANO_DECISAO"])
                        .groupby("ANO_DECISAO").size().rename("Decisões"))
        decisoes_ano.index = decisoes_ano.index.astype(int)
    else:
        decisoes_ano = pd.Series(dtype="int64", name="Decisões")
    serie = pd.concat([solicitacoes_ano, decisoes_ano], axis=1).fillna(0).sort_index()
    if serie.empty:
        st.info("Não há anos válidos para comparar nas duas bases.")
    else:
        serie.index.name = "Ano"
        comparacao = serie.reset_index().melt(
            id_vars="Ano", var_name="Base", value_name="Quantidade"
        )
        fig = px.bar(
            comparacao, x="Ano", y="Quantidade", color="Base", barmode="group",
            title="Solicitações por ano de entrada e decisões por ano da decisão",
            template=TEMA,
        )
        fig.update_layout(xaxis_title="Ano", yaxis_title="Registros", legend_title="")
        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "As bases não compartilham identificador de pessoa ou processo. "
        "O gráfico compara volumes anuais publicados (ano de entrada versus ano da decisão); "
        "ele não indica quantas solicitações receberam decisão nem uma taxa de deferimento por coorte."
    )
