# Painel Streamlit: panorama por país

Aplicativo para explorar os registros de `dados.parquet`, localizado na raiz do projeto.

## Estrutura

- `app.py`: ponto de entrada e composição da página.
- `dashboard/data.py`: carregamento e limpeza da base.
- `dashboard/filters.py`: controles e aplicação dos filtros.
- `dashboard/charts.py`: indicadores visuais e gráficos.

## Executar

Na raiz do repositório:

```bash
pip install -r streamlit/requirements.txt
streamlit run streamlit/app.py
```

Filtros disponíveis: país de nascimento, sexo, UF de residência e período por data de entrada, registro ou ambas. A idade é estimada a partir do ano de nascimento informado.
