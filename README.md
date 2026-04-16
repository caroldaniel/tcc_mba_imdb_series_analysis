# TCC Series Streaming

Projeto de pesquisa em desenvolvimento voltado à análise da relação entre desempenho de séries televisivas e engajamento digital entre 2008 e 2024, com foco nas transformações do consumo audiovisual na era do streaming.

## Objetivo do projeto

Investigar como a mudança de uma experiência de consumo mais coletiva e sincronizada para uma experiência mais individualizada e fragmentada pode ter alterado a dinâmica de engajamento das séries ao longo do tempo.

A hipótese central do trabalho é que, com a consolidação das plataformas de streaming e do consumo sob demanda, o engajamento do público deixou de se concentrar em poucos títulos e passou a se distribuir de forma mais pulverizada entre um número maior de produções.

## Estrutura do projeto

```text
tcc_series_streaming/
├── data_processed/
│   ├── analytics/
│   └── universe/
├── data_raw/
│   ├── imdb/
│       ├── title.basics.tsv
│       └── title.ratings.tsv
│   ├── reddit/
│   └── trends/
├── docs/
├── notebooks/
│   └── 01_imdb_universe_analysis.ipynb
├── outputs/
│   ├── figures/
│   └── tables/
├── scripts/
│   └── 01_build_imdb_universe.py
├── requirements.txt
└── README.md
```

## Descrição das pastas

### `data_raw/`

Armazena os dados brutos utilizados no projeto.

* `imdb/`: arquivos originais extraídos do IMDb
* `reddit/`: dados brutos coletados do Reddit
* `trends/`: dados brutos coletados do Google Trends

### `data_processed/`

Armazena os dados tratados e preparados para análise.

* `analytics/`: bases analíticas intermediárias e tabelas derivadas
* `universe/`: universo principal de séries após limpeza, filtro e consolidação

### `notebooks/`

Contém os notebooks de análise exploratória e modelagem.

* `01_imdb_universe_analysis.ipynb`: notebook principal com análises preliminares do universo de séries, incluindo estatísticas descritivas, análise temporal, concentração de engajamento e exploração inicial de hipóteses

### `scripts/`

Contém scripts auxiliares para construção e processamento das bases.

* `01_build_imdb_universe.py`: script para construção da base principal a partir dos dados do IMDb

### `outputs/`

Armazena os resultados gerados ao longo das análises.

* `figures/`: gráficos produzidos no projeto
* `tables/`: tabelas consolidadas para interpretação e possível uso no TCC

### `docs/`

Espaço reservado para documentos de apoio ao projeto, como versões de proposta, anotações metodológicas, textos de apoio e materiais para orientação.

## Base de dados principal

A base principal do projeto é construída a partir de dados do IMDb, contendo títulos de séries lançadas entre 2008 e 2024.

Entre as principais variáveis analisadas estão:

* `tconst`: identificador único do título no IMDb
* `primaryTitle`: título principal
* `originalTitle`: título original
* `startYear`: ano de estreia
* `genres`: gêneros originais atribuídos pelo IMDb
* `genre_group`: agrupamento analítico de gênero
* `averageRating`: nota média do título no IMDb
* `numVotes`: número de votos registrados
* `log_numVotes`: transformação logarítmica do número de votos
* `public_reception_index`: índice sintético de recepção pública
* `time_bucket`: agrupamento temporal dos títulos
* `reception_bucket`: faixa de recepção

## Direcionamento metodológico atual

A pesquisa está organizada, neste momento, em quatro frentes principais:

### 1. Construção e tratamento da base

* coleta e consolidação de dados do IMDb
* limpeza da base
* filtragem de títulos relevantes
* criação de variáveis derivadas para análise

### 2. Análise exploratória de dados

* distribuição temporal dos títulos
* comportamento de notas e votos
* análise de dispersão e concentração do engajamento
* comparação entre períodos históricos

### 3. Modelagem estatística

* regressão linear simples
* regressão múltipla
* análise da relação entre desempenho, tempo, gênero e engajamento

### 4. Enriquecimento com fontes externas

* uso complementar de dados do Google Trends
* uso complementar de dados do Reddit
* comparação entre métricas de engajamento dentro e fora do IMDb

## Insight preliminar que orienta o projeto

As análises exploratórias iniciais indicaram uma redução da concentração do engajamento em poucos títulos ao longo do tempo.

Em termos práticos, o share dos votos das séries mais votadas diminui de forma significativa entre os períodos iniciais e mais recentes, sugerindo uma fragmentação progressiva da atenção do público.

Esse achado fundamenta o refinamento do escopo do TCC, que passa a investigar se a mudança no padrão de consumo audiovisual ajuda a explicar transformações na relação entre desempenho das séries e engajamento digital.

## Perguntas centrais da pesquisa

* Séries melhor avaliadas recebem mais engajamento?
* Essa relação se mantém constante ao longo do tempo?
* O aumento da oferta de séries alterou a concentração da atenção do público?
* O engajamento recente está mais fragmentado do que no período anterior à consolidação do streaming?
* Métricas externas, como Google Trends e Reddit, reforçam essa interpretação?

## Ferramentas utilizadas

O projeto vem sendo desenvolvido em Python, com apoio de bibliotecas voltadas para manipulação de dados, visualização e modelagem estatística.

Principais bibliotecas:

* pandas
* numpy
* matplotlib
* statsmodels
* jupyter
* openpyxl

## Como executar o projeto

### 1. Criar e ativar um ambiente virtual

No Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

No macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 3. Executar o notebook principal

Abra o Jupyter Notebook ou VS Code e execute:

```text
notebooks/01_imdb_universe_analysis.ipynb
```

## Status do projeto

Projeto em desenvolvimento.

A estrutura, as bases e as análises ainda estão sendo refinadas conforme o avanço da investigação e a consolidação do escopo metodológico.

## Observação

Este repositório reúne materiais de trabalho e análise em andamento. Os resultados presentes neste estágio são preliminares e servem como base para definição e teste das hipóteses centrais do TCC.
