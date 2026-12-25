# Composição do PIB brasileiro - 2021

**Como a riqueza se distribui entre os 5.570 municípios brasileiros, e de que setores ela vem?**

Dashboard interativo em Streamlit, construído com os dados do IBGE sobre o PIB dos municípios em 2021.

## A tese

> O Brasil é um país de economia desigual. A riqueza se concentra em poucos centros urbanos de serviços, enquanto um terço dos municípios depende da administração pública, a indústria está em poucos lugares e o agro ocupa boa parte do interior.

O fio condutor é a diferença entre **valor** e **território**. Pelo valor produzido (o PIB), o Brasil é urbano e de serviços. Pelo território (os municípios), é agrícola e dependente do setor público.

## Em números (2021)

| Achado | Número |
|---|---|
| Concentração | 87 municípios (1,6%) produzem metade do PIB, e 12 produzem um quarto |
| Desigualdade | Gini de 0,838 no PIB, contra 0,735 na população e 0,446 no PIB per capita |
| Serviços | 50,7% da economia do país (66,5% somando a administração pública) |
| Dependência | 34% dos municípios têm a administração pública como maior setor |
| Indústria | 25,8% da economia, mas é o maior setor em só 9,3% dos municípios |
| Agropecuária | 7,7% da economia, mas é o maior setor em 26,7% dos municípios |

*Economia = valor adicionado bruto (VAB) do IBGE, o que cada setor produz, sem os impostos. As definições completas estão na página Metodologia do painel.*

## O que o painel mostra

São cinco páginas, uma para cada passo da história. Todas seguem o mesmo desenho: controles na barra lateral, um painel de leitura à esquerda, o gráfico no centro e um ranking à direita.

| Página | Pergunta | O que mostra |
|---|---|---|
| **Explorar** | Onde está a riqueza e como ela se compõe? | Mapa dos 5.570 municípios, 27 estados ou 5 regiões, colorido pelo setor dominante. Ao clicar ou buscar um território, aparecem a composição do PIB, o PIB total e o PIB per capita |
| **Concentração** | Quão concentrada é a riqueza? | Curva de Lorenz, mapa de bolhas e comparação entre regiões. Ranking dos maiores PIBs, de municípios ou estados |
| **Dependência** | Quem depende da administração pública? | Mapa em faixas, comparação entre regiões e portes de município, e relação entre dependência e renda. Ranking dos territórios mais dependentes |
| **Estrutura produtiva** | Como se distribuem serviços, indústria e agro? | Contraste entre o valor (soma do país) e a mediana dos municípios, mapa do peso de cada setor e especialização dos estados. Ranking por setor |
| **Metodologia** | Como os números foram construídos e quais são os limites? | Fontes, definições, métodos e limites da análise |

## Como rodar

O projeto foi desenvolvido com Python 3.14. Os dados já tratados estão em `data/processed/`, então o painel roda sem refazer a coleta.

**1. Criar o ambiente e instalar as dependências** (PowerShell, na raiz do projeto)

~~~powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
~~~

No macOS ou Linux, a ativação é `source .venv/bin/activate`.

**2. Abrir o painel**

~~~powershell
streamlit run app\main.py
~~~

**3. Rodar os testes** (opcional)

~~~powershell
pip install -r requirements-dev.txt
pytest
~~~

**4. Regenerar os dados** (opcional)

~~~powershell
python -m src.pipeline
~~~

O pipeline coleta, trata e valida os dados e gera os arquivos de `data/processed/`. Ele confere antes se os arquivos originais do IBGE (malhas e recortes) estão em `data/raw/`. As planilhas de recortes ficam no repositório (são pequenas). As malhas não, por serem grandes. A lista completa está em [docs/fontes.md](docs/fontes.md).

**5. Exportar tudo em um único JSON** (opcional)

~~~powershell
python -m src.exportar
~~~

Gera `data/export/projeto_2021.json` a partir de `data/processed/`, com os indicadores, os rankings e os dados de municípios, estados e regiões. Serve para usar os resultados fora do painel. O arquivo não se atualiza sozinho: rode o comando de novo sempre que regenerar os dados.

## Estrutura do projeto

~~~
composicao-pib-brasil/
├── app/            painel em Streamlit (main.py e as páginas em app/paginas/)
├── src/            coleta, tratamento, indicadores, pipeline e exportação
├── data/
│   ├── raw/        arquivos originais do IBGE (só os recortes são versionados)
│   ├── processed/  bases prontas para o painel
│   └── export/     resultados reunidos em um JSON
├── notebooks/      análise exploratória (02_eda.ipynb, sem saídas: execute para gerar os gráficos)
├── tests/          testes automatizados (pytest)
└── docs/           fontes e fluxo da lógica do código
~~~

Para entender como o código funciona, comece por [docs/fluxo_logica.md](docs/fluxo_logica.md): ele mostra, em diagramas, o caminho dos dados do IBGE até o painel e onde está cada regra de cálculo.

## Dicionário de dados

Os arquivos ficam em `data/processed/`, em CSV. **PIB, valor adicionado e impostos estão em mil reais** (em valores correntes de 2021); só o PIB per capita está em reais.

**PIB × VAB.** O valor adicionado bruto (VAB) é o que os setores produzem. O PIB é o VAB mais os impostos sobre produtos. As participações por setor usam o VAB, sem impostos.

### `pib_municipios_2021.csv`, `pib_uf_2021.csv` e `pib_regioes_2021.csv`

Cada linha é um município, um estado ou uma região. As colunas de valores são as mesmas nos três arquivos; as de identificação mudam conforme o nível.

| Coluna | Descrição | Unidade |
|---|---|---|
| `cod` | Código do município no IBGE (só em municípios) | texto, 7 dígitos |
| `nome` | Nome do município com a UF, como "Campinas - SP" (só em municípios) | texto |
| `ano` | Ano de referência (só em municípios) | ano |
| `uf_cod`, `uf_sigla`, `uf_nome` | Código, sigla e nome do estado (em municípios e estados) | texto |
| `regiao` | Grande região (em municípios e regiões) | texto |
| `pib` | Produto Interno Bruto | mil reais |
| `vab_total` | Valor adicionado bruto de todos os setores | mil reais |
| `vab_agro` | VAB da agropecuária | mil reais |
| `vab_industria` | VAB da indústria, com mineração, construção e utilidades | mil reais |
| `vab_servicos` | VAB dos serviços, sem a administração pública | mil reais |
| `vab_adm_publica` | VAB da administração, defesa, educação e saúde públicas e seguridade social | mil reais |
| `impostos` | Impostos sobre produtos, líquidos de subsídios | mil reais |
| `populacao` | População residente estimada | habitantes |
| `pib_per_capita` | PIB dividido pela população | reais por habitante |
| `vab_negativo` | Indica se algum setor tem VAB negativo | verdadeiro ou falso |
| `part_vab_agro`, `part_vab_industria`, `part_vab_servicos`, `part_vab_adm_publica` | Participação de cada setor na soma dos quatro; vazia quando `vab_negativo` é verdadeiro | % (0 a 100) |

### `perfis_2021.csv`

| Coluna | Descrição | Unidade |
|---|---|---|
| `cod` | Código do município no IBGE | texto, 7 dígitos |
| `grupo` | Número do grupo no K-means; é só um identificador, sem ordem | inteiro |
| `perfil` | Nome do perfil: Agropecuário, Dependente do setor público, Industrial diversificado ou Urbano de serviços | texto |

O município com VAB negativo fica sem grupo e sem perfil.

### `recortes_2021.csv`

| Coluna | Descrição | Unidade |
|---|---|---|
| `cod` | Código do município no IBGE | texto, 7 dígitos |
| `matopiba` | Pertence ao MATOPIBA | verdadeiro ou falso |
| `semiarido` | Pertence ao Semiárido | verdadeiro ou falso |
| `metropole` | Nome da metrópole; separado por ";" se houver mais de uma e vazio se não houver | texto |
| `em_metropole` | Pertence a um recorte metropolitano com mais de 1 milhão de habitantes | verdadeiro ou falso |
| `fora` | Não pertence a nenhum dos três recortes | verdadeiro ou falso |

Ao abrir os CSV, leia `cod` e `uf_cod` como texto. Os mapas (`malha_*.geojson`) usam os mesmos códigos e estão descritos em [docs/fontes.md](docs/fontes.md).

## Fontes e limites

Os dados vêm do IBGE:

- **PIB dos Municípios, 2021:** [SIDRA, tabela 5938](https://sidra.ibge.gov.br/tabela/5938)
- **Estimativas da População, 2021:** [SIDRA, tabela 6579](https://sidra.ibge.gov.br/tabela/6579)
- **Malhas Territoriais, 2021:** limites de municípios, estados e regiões
- Recortes territoriais: ver [docs/fontes.md](docs/fontes.md)

O que a análise **não** diz:

- É um retrato de **um único ano** (2021), sem evolução no tempo.
- O PIB municipal é uma **estimativa** do IBGE, e o PIB per capita não é renda da população.
- "Administração pública" inclui educação e saúde públicas: mede o **peso da atividade pública** na economia local, não a dependência fiscal.
- As relações mostradas são **associações, não causas**.

Os detalhes estão na página **Metodologia** do painel.

## Feito com

Python, pandas, GeoPandas, scikit-learn, Plotly e Streamlit.