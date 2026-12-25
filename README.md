# Composição do PIB dos municípios brasileiros

**O que move a economia de cada município brasileiro, e como isso mudou de 2002 a 2021?**

Análise dos dados do IBGE sobre os 5.570 municípios do país, em quatro setores: agropecuária, indústria, serviços e administração pública. A definição do estudo está em [docs/ficha.md](docs/ficha.md).

> Os serviços são metade da economia do país, mas o maior setor em menos de um terço dos municípios. A administração pública lidera em mais municípios do que qualquer outro setor, a maioria de economia pequena. A agropecuária domina boa parte do Centro-Oeste e do Sul, e a indústria está em poucos lugares.

## O retrato de 2021

| Setor | Peso na economia do país | É o maior setor em | PIB desses municípios, no total do país |
|---|---|---|---|
| Serviços | 50,7% | 30,1% dos municípios | 72,2% |
| Indústria | 25,8% | 9,3% | 17,3% |
| Administração pública | 15,8% | 34,0% | 3,7% |
| Agropecuária | 7,7% | 26,7% | 6,8% |

*Economia = valor adicionado bruto (VAB) do IBGE, o que cada setor produz, sem os impostos. "Administração pública" inclui educação e saúde públicas.*

### O maior setor muda com a região

Percentual de municípios em que cada setor é o maior:

| Região | Agropecuária | Indústria | Serviços | Administração pública |
|---|---|---|---|---|
| Norte | 33,8% | 5,6% | 11,8% | **48,9%** |
| Nordeste | 8,9% | 6,6% | 15,8% | **68,7%** |
| Sudeste | 15,5% | 11,6% | **49,3%** | 23,6% |
| Sul | **53,4%** | 11,9% | 33,8% | 0,8% |
| Centro-Oeste | **60,1%** | 8,6% | 23,8% | 7,5% |

### A riqueza é concentrada

| Achado | Número |
|---|---|
| Concentração | 87 municípios (1,6%) produzem metade do PIB, e 12 produzem um quarto |
| Desigualdade | Gini de 0,838 no PIB, contra 0,735 na população e 0,446 no PIB per capita |

## O que mudou de 2002 a 2021

Percentual de municípios em que cada setor é o maior:

| Setor | 2002 | 2010 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|
| Administração pública | 39,4% | 41,6% | 39,0% | 37,0% | 34,0% |
| Agropecuária | 26,7% | 20,2% | 16,0% | 21,6% | 26,7% |
| Serviços | 26,0% | 27,8% | 37,4% | 33,4% | 30,1% |
| Indústria | 8,0% | 10,4% | 7,6% | 8,0% | 9,3% |

- **Até 2019, os serviços avançaram** e a agropecuária recuou. Em 2020 e 2021, o movimento se inverteu.
- **2021 foi um ano atípico.** Ele não deve ser lido como o nível habitual.
- **1 em cada 4 municípios trocou de maior setor** entre 2002 e 2021: 1.496 dos 5.559 comparáveis (26,9%).

Os oito achados do estudo, com tabelas e cuidados, estão em [docs/insights.md](docs/insights.md).

## Pacotes para o site

| Pacote | Pergunta |
|---|---|
| [composicao-pib-municipios](entrega/composicao-pib-municipios/estudo.md) | O que move a economia de cada município, e como isso mudou? |
| [peso-administracao-publica](entrega/peso-administracao-publica/estudo.md) | Em quais estados a administração pública mais pesa? |

O primeiro usa cinco dos oito insights. Para importar no site, use [composicao-pib-municipios.zip](entrega/composicao-pib-municipios.zip), que reúne os arquivos do pacote.

## Como rodar

O projeto foi desenvolvido com Python 3.14. Os dados já estão no repositório, então os resultados podem ser gerados sem consultar o IBGE.

**1. Criar o ambiente e instalar as dependências** (PowerShell, na raiz do projeto)

~~~powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
~~~

No macOS ou Linux, a ativação é `source .venv/bin/activate`.

**2. Gerar os dados dos pacotes do site**

~~~powershell
python -m src.composicao
python -m src.estudo
~~~

O primeiro comando grava os dados e o zip do pacote `composicao-pib-municipios`, a partir do histórico em `data/processed/`. O segundo trata da administração pública por estado: lê a série gravada em `data/raw/sidra/`, valida os números e grava `entrega/peso-administracao-publica/dados.json`. Para consultar o IBGE de novo, acrescente `--coletar`. Nesse caso, confira os textos de `estudo.md`: os testes apontam os números e as datas que mudaram.

**3. Rodar os testes** (opcional)

~~~powershell
pip install -r requirements-dev.txt
pytest
~~~

**4. Regenerar a base municipal de 2021** (opcional)

~~~powershell
python -m src.pipeline
~~~

O pipeline coleta, trata e valida os dados e gera os arquivos de `data/processed/`. Ele confere antes se os arquivos originais do IBGE (malhas e recortes) estão em `data/raw/`. As planilhas de recortes ficam no repositório (são pequenas). As malhas não, por serem grandes. A lista completa está em [docs/fontes.md](docs/fontes.md).

**5. Exportar a análise municipal em um único JSON** (opcional)

~~~powershell
python -m src.exportar
~~~

Gera `data/export/projeto_2021.json` a partir de `data/processed/`, com os indicadores, os rankings e os dados de municípios, estados e regiões. Tem outro formato: não é o arquivo do site. O arquivo não se atualiza sozinho: rode o comando de novo sempre que regenerar os dados.

**6. Gerar o histórico municipal de 2002 a 2021** (opcional)

~~~powershell
python -m src.historico --coletar
~~~

Consulta o IBGE (leva alguns minutos), aplica o mesmo tratamento de 2021 a cada ano, valida e grava `pib_municipios_2002_2021.csv` e `pib_territorios_2002_2021.csv` em `data/processed/`. Sem `--coletar`, usa as respostas já gravadas em `data/raw/historico/`. É a base da evolução dos quatro setores, dos insights e do pacote `composicao-pib-municipios`. O retrato de 2021 e o pacote `peso-administracao-publica` não dependem dela.

**7. Gerar a planilha de exploração** (opcional)

~~~powershell
python -m src.planilha
~~~

Reúne todas as bases em `data/export/base_completa_pib.xlsx`, uma aba por assunto, com dicionário de colunas. Lê só arquivos do repositório, sem consultar o IBGE. Substitui a planilha anterior: feche o Excel antes e guarde com outro nome o que tiver editado.

**8. Refazer as contas dos insights** (opcional)

~~~powershell
python -m src.insights
~~~

Mostra as tabelas de [docs/insights.md](docs/insights.md), com todos os municípios e sem os casos suspeitos. Não grava nada.

## Estrutura do projeto

~~~
composicao-pib-brasil/
├── entrega/        dois pacotes para o site (textos e dados em JSON)
├── src/            coleta, tratamento, indicadores, pacotes do site, pipeline, histórico, insights, exportação e planilha
├── data/
│   ├── raw/        arquivos originais do IBGE (só os recortes e a série são versionados)
│   ├── processed/  bases municipais, estaduais e regionais tratadas
│   └── export/     resultados reunidos em um JSON e em uma planilha
├── notebooks/      análise exploratória (02_eda.ipynb, sem saídas: execute para gerar os gráficos)
├── tests/          testes automatizados (pytest)
└── docs/           ficha, insights, qualidade dos dados, fontes, fluxo do código, progresso e erros
~~~

Para entender como o código funciona, comece por [docs/fluxo_logica.md](docs/fluxo_logica.md): ele mostra, em diagramas, o caminho dos dados do IBGE até os resultados e onde está cada regra de cálculo.

## Dicionário de dados

O `dados.json` de cada pacote do site tem uma lista de anos e, para cada território, uma lista de percentuais na mesma ordem. As tabelas abaixo descrevem a base municipal.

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

### `pib_municipios_2002_2021.csv` e `pib_territorios_2002_2021.csv`

Têm as mesmas colunas de valores das tabelas acima, mais as duas de população ajustada, com uma linha por território e ano. A primeira tem ainda a coluna `aviso`, preenchida em 192 linhas com valor suspeito. A segunda tabela reúne Brasil, regiões e estados: a coluna `nivel` diz qual é, e é preciso filtrar um só nível antes de somar.

Cuidados com os anos anteriores a 2021:

- **Inflação:** os valores não a descontam. Entre anos, compare percentuais.
- **População:** vem de estimativas, menos em 2007 (Contagem) e 2010 (Censo). A troca de método causa saltos em 2007, 2010, 2013 e 2018, que afetam o PIB per capita. Para comparar anos, use `populacao_ajustada` e `pib_per_capita_ajustado`, que são um cálculo do projeto, não um dado oficial. Os detalhes estão em [docs/fontes.md](docs/fontes.md).
- **Municípios novos:** são 5.560 em 2002 e 5.570 a partir de 2013.
- **Setor negativo:** 43 linhas ficam sem percentuais, 31 delas em 2012, sempre na indústria. São valores publicados pelo IBGE, não erros de coleta: 4 municípios com refinaria, 2 com usina térmica e 25 pequenos municípios do Pará. A explicação está em [docs/fontes.md](docs/fontes.md).
- **Indústria de 2011 a 2014:** o refino de petróleo teve valor muito baixo ou negativo nesses anos. Não use um deles como ponto de partida ou de chegada para medir industrialização.
- **Valores extremos:** a maioria vem de minério, petróleo ou safra. Em 40 municípios de São Paulo, porém, um setor em 2012, 2015, 2016 ou 2018 parece distorcido pela revisão dos dados do IBGE. O mesmo ocorre na indústria de 73 municípios do Pará em 2012. Em 31 de Santa Catarina, o dado fiscal do estado não confirma um setor em 2008, entre 2010 e 2013 ou em 2017. Também não confirma em Barcarena (PA) e São José do Calçado (ES) em 2012, Alexânia (GO) em 2016 e São Domingos do Norte (ES) em 2019. A coluna `aviso` marca essas linhas, sem mudar os valores. O PIB e os percentuais delas também são afetados. A lista está em [docs/fontes.md](docs/fontes.md).
- **Sem perfis nem recortes:** esses dados existem só para 2021.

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

- **PIB dos Municípios, 2002 a 2021:** [SIDRA, tabela 5938](https://sidra.ibge.gov.br/tabela/5938)
- **Estimativas da População, 2021:** [SIDRA, tabela 6579](https://sidra.ibge.gov.br/tabela/6579)
- **Malhas Territoriais, 2021:** limites de municípios, estados e regiões
- Recortes territoriais: ver [docs/fontes.md](docs/fontes.md)

Para saber quais análises os dados permitem, veja [docs/qualidade.md](docs/qualidade.md).

O que a análise **não** diz:

- Só a composição por setor tem a evolução de 2002 a 2021. Perfis, recortes territoriais e concentração são um retrato de **2021**.
- O maior setor de um município pode ter **menos da metade** da economia dele. Isso ocorre em 56,3% dos municípios (2021).
- O IBGE ainda não publicou os valores por setor de 2022 e 2023 nessa tabela.
- Os valores não descontam a inflação. A evolução mostra a **fatia** de cada setor, não o crescimento.
- O PIB municipal é uma **estimativa** do IBGE, e o PIB per capita não é renda da população.
- A população de 2021 é uma estimativa anterior ao Censo 2022. O total do país está próximo da revisão do IBGE (1,5% acima), mas em cerca de 1.500 municípios a diferença passa de 10%. Isso afeta o PIB per capita deles.
- "Administração pública" inclui educação e saúde públicas: mede o **peso da atividade pública** na economia local, não a dependência fiscal.
- As relações mostradas são **associações, não causas**.

As decisões de cálculo estão em [docs/progresso.md](docs/progresso.md).

## Uso de IA

O projeto teve apoio do Claude Code, da Anthropic.

- **O autor decidiu:** a retirada do painel, a pergunta do estudo, as ferramentas e o que manter da análise municipal.
- **A IA executou:** as propostas de pergunta e de plano, os scripts da série e do estudo, os testes, os textos e a conferência dos números.

## Feito com

Python, pandas, GeoPandas, scikit-learn e Plotly.