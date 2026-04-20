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
* `02_imdb_sintatic_analysis.ipynb`: notebook para análise aprofundada do universo de séries, incluindo modelagem estatística e análise de variáveis explicativas, com base mais enxuta (WIP)

### `scripts/`

Contém scripts auxiliares para construção e processamento das bases.

* `01_build_imdb_universe.py`: script para construção da base principal a partir dos dados do IMDb
* `02_build_episode_base.py`: script para construção da base de episódios a partir do universo de séries
* `03_build_episode_features.py`: script para enriquecimento da base de episódios com variáveis derivadas
* `04_build_tmdb_enrichment.py`: script para enriquecimento da base de séries com dados do TMDb sobre lingua e país de origem
* `05_build_series_analysis_base.py`: script para enriquecimento da base de séries com variáveis analíticas

### `outputs/`

Armazena os resultados gerados ao longo das análises.

* `figures/`: gráficos produzidos no projeto
* `tables/`: tabelas consolidadas para interpretação e possível uso no TCC

### `docs/`

Espaço reservado para documentos de apoio ao projeto, como versões de proposta, anotações metodológicas, textos de apoio e materiais para orientação.

## Base de dados principal

Arquivo: `05_series_analysis_base.csv`

A base analítica final combina informações estruturais do IMDb, métricas de recepção pública, dados de episódios e enriquecimento complementar via TMDb. Cada linha representa uma série ou minissérie.

| Variável | Tipo de dado | Descrição | Papel na análise |
|---|---|---|---|
| `tconst` | texto | Identificador único do título no IMDb. | Chave primária / identificação |
| `titleType` | categórico/texto | Tipo do título segundo o IMDb, como `tvSeries` ou `tvMiniSeries`. | Variável descritiva / filtro |
| `primaryTitle` | texto | Título principal da série no IMDb. | Identificação |
| `originalTitle` | texto | Título original da série. | Identificação |
| `startYear` | numérico/inteiro | Ano de estreia da série. | Variável temporal / controle |
| `endYear` | numérico/inteiro | Ano de encerramento da série. Valores ausentes indicam série em andamento ou ausência de informação. | Variável estrutural |
| `is_ongoing` | binário/inteiro | Indica se a série está em andamento. `1` = em andamento; `0` = encerrada. | Variável de controle |
| `runtimeMinutes` | numérico/decimal | Duração média do título em minutos, quando disponível. | Controle estrutural |
| `genres` | lista/texto | Lista de gêneros atribuídos ao título no IMDb. | Variável de origem para agrupamento de gênero |
| `genre_count` | numérico/inteiro | Número de gêneros atribuídos ao título. | Variável descritiva / estrutural |
| `averageRating` | numérico/decimal | Nota média dos usuários no IMDb. | Proxy de recepção pública / qualidade percebida |
| `numVotes` | numérico/inteiro | Número de votos recebidos no IMDb. | Proxy de engajamento / visibilidade na plataforma |
| `log_numVotes` | numérico/decimal | Transformação logarítmica do número de votos. | Variável dependente principal nos modelos de regressão |
| `episode_count` | numérico/inteiro | Número total de episódios vinculados à série nos dados do IMDb. | Controle estrutural |
| `season_count` | numérico/inteiro | Número de temporadas com ao menos um episódio listado. | Controle estrutural |
| `min_episode_count` | numérico/inteiro | Menor número de episódios observado em uma temporada. | Variável estrutural / descritiva |
| `max_episode_count` | numérico/inteiro | Maior número de episódios observado em uma temporada. | Variável estrutural / descritiva |
| `avg_episode_count` | numérico/decimal | Média de episódios por temporada. | Controle estrutural |
| `tmdb_id` | numérico/inteiro | Identificador do título no TMDb. | Identificador externo |
| `tmdb_name` | texto | Nome do título retornado pelo TMDb. | Validação do pareamento / identificação |
| `tmdb_original_language` | categórico/texto | Código do idioma original da série segundo o TMDb, como `en`, `es`, `ko`, `ja`. | Controle de idioma |
| `tmdb_spoken_languages` | lista/texto | Idiomas falados associados ao título no TMDb. | Variável descritiva / controle complementar |
| `tmdb_origin_country` | lista/texto | País ou países de origem segundo o TMDb, como `US`, `GB`, `KR`. | Controle de país/origem |
| `tmdb_status_match` | categórico/texto | Status do pareamento com o TMDb. Na base final, espera-se o valor `matched`. | Critério de qualidade / inclusão |

## Interpretação Analítica das Variáveis

### Variável dependente principal

A principal variável dependente utilizada nas análises de regressão é:

| Variável | Interpretação |
|---|---|
| `log_numVotes` | Proxy de engajamento digital e visibilidade da série no IMDb |

O uso de `log_numVotes` se justifica porque a distribuição de votos no IMDb tende a ser altamente assimétrica, com poucos títulos acumulando volumes muito elevados de votos e a maioria dos títulos concentrada em faixas menores. A transformação logarítmica reduz essa assimetria e torna os modelos estatísticos mais estáveis.

### Variável explicativa principal

A principal variável explicativa associada ao desempenho percebido é:

| Variável | Interpretação |
|---|---|
| `averageRating` | Proxy de recepção pública ou qualidade percebida |

Neste trabalho, a nota média do IMDb não é tratada como medida direta de qualidade artística, audiência ou desempenho comercial. Ela é interpretada como uma medida aproximada de recepção pública na plataforma.

### Variável temporal

| Variável | Interpretação |
|---|---|
| `startYear` | Ano de estreia da série, utilizado como variável temporal contínua |

O uso de `startYear` como variável contínua permite observar tendências ao longo do tempo sem impor, inicialmente, agrupamentos temporais arbitrários. A criação de agrupamentos por período pode ser realizada posteriormente, caso os dados indiquem inflexões relevantes.

### Variáveis de controle

As variáveis de controle foram incluídas para reduzir viés de especificação e capturar diferenças estruturais entre as séries.

| Variável | Justificativa |
|---|---|
| `titleType` | Diferencia séries regulares de minisséries. |
| `is_ongoing` | Séries em andamento podem acumular votos de forma diferente de séries encerradas. |
| `runtimeMinutes` | A duração média pode refletir diferenças de formato. |
| `genre_count` | Séries associadas a múltiplos gêneros podem alcançar públicos mais diversos. |
| `episode_count` | Séries mais longas possuem maior exposição e mais oportunidades de acumular votos. |
| `season_count` | Controla a longevidade da série. |
| `avg_episode_count` | Captura diferenças estruturais no formato das temporadas. |
| `tmdb_original_language` | O idioma pode influenciar alcance internacional, distribuição e visibilidade. |
| `tmdb_origin_country` | O país de origem pode afetar circulação global, acesso a plataformas e escala de público. |

## Variáveis Derivadas no Notebook

Algumas variáveis analíticas não são armazenadas diretamente na base final, mas podem ser criadas no notebook de análise. Isso permite manter a base consolidada mais próxima dos dados originais e deixar as decisões analíticas explícitas no código.

| Variável derivada | Baseada em | Descrição |
|---|---|---|
| `genre_group` | `genres` | Agrupamento simplificado de gênero, como Drama, Comedy, Crime/Thriller ou Sci-Fi/Fantasy. |
| `main_country` | `tmdb_origin_country` | Primeiro país listado como origem da série. |
| `country_group` | `main_country` | Agrupamento de países, mantendo os mais frequentes e reunindo os demais como `Other`. |
| `main_language` | `tmdb_original_language` | Idioma original principal da série. |
| `language_group` | `main_language` | Agrupamento dos idiomas mais frequentes. |
| `is_english` | `main_language` | Variável binária: `1` para séries em inglês; `0` para séries em outros idiomas. |
| `is_us_origin` | `main_country` | Variável binária: `1` para séries de origem estadunidense; `0` para demais países. |
| `log_episode_count` | `episode_count` | Transformação logarítmica do número de episódios, útil caso a variável apresente forte assimetria. |
| `log_runtimeMinutes` | `runtimeMinutes` | Transformação logarítmica da duração média, útil caso a variável apresente forte assimetria. |

## Observações Metodológicas

Os dados do IMDb são utilizados como proxies de recepção pública e engajamento na plataforma, e não como medidas diretas de audiência, receita ou desempenho comercial em plataformas de streaming.

A variável `averageRating` representa a avaliação média dos usuários do IMDb, enquanto `numVotes` representa o volume de participação dos usuários na avaliação daquele título. Portanto, `log_numVotes` é interpretado como uma aproximação de engajamento digital e visibilidade dentro da plataforma.

O enriquecimento via TMDb permite adicionar informações relevantes de idioma e país de origem, respondendo à necessidade de controlar fatores externos que podem influenciar a visibilidade e a recepção das séries. Essas variáveis ajudam a reduzir viés nos modelos de regressão, especialmente considerando que idioma, origem e circulação internacional podem afetar o volume de votos e a popularidade percebida de uma produção.

Títulos sem informações de episódios ou sem pareamento válido com o TMDb foram excluídos da base analítica final quando essas informações eram necessárias para os modelos. Essa exclusão foi tratada como critério de completude dos dados, não como evidência de ausência real de episódios ou de menor relevância dos títulos.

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
