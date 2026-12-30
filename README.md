# DataPilot

Painel executivo de vendas em Python com um chat em português que responde perguntas sobre os dados. A regra do projeto é: **o Python calcula, a IA só explica**.

![Painel](prints/painel.png)
![Graficos](prints/graficos.png)

## O que o projeto faz

- Limpa e padroniza os dados de vendas com pandas (`src/preprocess.py`).
- Exibe um painel com **Receita total**, **Pedidos**, **Ticket médio**, **Clientes únicos** e **Taxa de cancelamento** em formato brasileiro (`R$ 1.234,56`).
- Apresenta gráficos de **Receita por mês**, **Categorias mais vendidas** e **Receita por canal**, com filtros combináveis por **categoria** e **canal de venda**.
- Inclui um chat em que o modelo de linguagem chama funções Python para responder usando apenas métricas calculadas.

## Tema e identidade visual

O painel utiliza o tema **Executivo (Azul)** sobre fundo **Branco Gelo** (`#F4F7FB`), com cards brancos (`#FFFFFF`), azul corporativo (`#0284C7` / `#0EA5E9`) e tipografia **Inter** (configurada em `.streamlit/config.toml`).

## De onde vêm os dados e créditos

- Este projeto parte da base licenciada sob a **Licença MIT** (`LICENSE`, `Copyright (c) 2026 vanessa-lauz`) e desenvolvida no contexto da DIO.
- O arquivo `data/sales.csv` contém dados fictícios gerados por IA, obtidos do repositório [namaca/data-pilot](https://github.com/namaca/data-pilot).

## Tecnologias

Python, pandas, Streamlit, Plotly e OpenRouter (API de modelos de linguagem).

## Como instalar

Na pasta do projeto (comandos para Windows):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install pandas streamlit plotly python-dotenv openrouter
```

## Como configurar o `.env`

1. Crie uma conta no [OpenRouter](https://openrouter.ai) e gere uma chave.
2. Copie o arquivo `.env.example` para `.env`.
3. Preencha:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

Nos testes originais foi usado o modelo `nvidia/nemotron-3.5-super-vl:free`. Se trocar de modelo, confira no OpenRouter se ele suporta chamada de ferramentas (*tool calling*).

O `.env` não deve ser enviado ao GitHub.

## Como rodar

```powershell
python src/preprocess.py
python -m streamlit run src/app.py
```

O primeiro comando gera o CSV limpo em `data_processed/sales_clean.csv`. O segundo abre o painel no navegador.

## Ferramentas que o modelo pode chamar

| Ferramenta | O que devolve |
|---|---|
| `sales_summary` | Pedidos, receita total, produtos vendidos, clientes únicos e ticket médio |
| `monthly_revenue` | Receita por mês |
| `cancellation_rate` | Taxa de cancelamento |
| `daily_revenue` | Receita por dia |
| `top_categories` | Categorias mais vendidas, por quantidade |

Modelos gratuitos possuem limite de uso, então uma resposta pode falhar ocasionalmente. Nesse caso, tente novamente.

## Melhorias e personalizações realizadas

Além da base original (`daily_revenue` e `top_categories`), esta versão inclui:

- **Tema Executivo (Azul — Branco Gelo)** e fonte **Inter** via `.streamlit/config.toml` e constantes de cor centralizadas em `src/app.py`.
- **Formatação brasileira** para moeda (`R$ 1.234,56`) e percentuais (`12,3%`).
- **Novos KPIs no painel**: `Clientes únicos` e `Taxa de cancelamento`, reutilizando funções de `src/metrics.py`.
- **Novo filtro por Canal de venda** na barra lateral (integrado também ao chat).
- **Novo gráfico `Receita por canal`** (`receita_por_canal` em `src/metrics.py`), alinhado em cards com **Categorias mais vendidas**.
- **Tratamento de filtro vazio** no painel e no chat, e arredondamento de receita (`round(2)`) com mensagem de saída corrigida em `src/preprocess.py`.
