# Painel Streamlit: solicitações e decisões de refúgio

O aplicativo lê dois parquets independentes na raiz do projeto:

- `solicitacoes.parquet`: base principal dos pedidos, usada nos filtros, indicadores e gráficos de perfil. Substitui o antigo `dados.parquet`.
- `decicoes.parquet`: base agregada de decisões do CONARE, usada para resumir os resultados e sua evolução.

As fontes não possuem chave de pessoa/processo em comum. O painel apresenta os resultados das decisões em separado, sem atribuí-los a solicitações individuais.

## Preparar ou atualizar os parquets

Execute as células de `exp-trat.ipynb`, a partir da raiz do projeto. O notebook consolida os CSVs de `data/solicitacao/` e `data/decisao/` e grava os dois arquivos parquet na raiz.

## Estrutura do aplicativo

- `app.py`: ponto de entrada e composição da página.
- `dashboard/data.py`: leitura e preparação separada das duas bases.
- `dashboard/filters.py`: filtros para as solicitações.
- `dashboard/charts.py`: gráficos de solicitações e resultados agregados das decisões.

## Executar

Na raiz do repositório:

```bash
pip install -r streamlit/requirements.txt
streamlit run streamlit/app.py
```
