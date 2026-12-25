# Fluxo da lógica do código

O projeto tem quatro comandos principais, que rodam separados:

- **Pipeline** (`src/pipeline.py`): busca e trata os dados municipais e grava os arquivos de `data/processed/`.
- **Estudo** (`src/estudo.py`): calcula o peso da administração pública por estado e grava o `dados.json` do pacote `peso-administracao-publica`.
- **Composição** (`src/composicao.py`): reúne cinco insights sobre os quatro setores e grava os dados e o zip do pacote `composicao-pib-municipios`. Usa o histórico, os recortes e as contas de `src/insights.py`.
- **Histórico** (`src/historico.py`): coleta e trata os municípios de 2002 a 2021, para os insights, a composição e a exploração. Usa as funções de tratamento do pipeline e não altera os arquivos dele.

A **planilha** (`src/planilha.py`) reúne os arquivos do pipeline e do histórico em um Excel, sem consultar o IBGE. Os **insights** (`src/insights.py`) leem o histórico, os recortes e a lista de casos a conferir e mostram as tabelas de [insights.md](insights.md), sem gravar nada.

## 1. Visão geral

```mermaid
flowchart LR
    A["SIDRA<br/>PIB e população"] --> P
    B["data/raw<br/>malhas e planilhas de recortes"] --> P
    P["Pipeline<br/>python -m src.pipeline"] --> D["data/processed<br/>CSV e GeoJSON"]
    D --> E["Estudo<br/>python -m src.estudo"]
    T["SIDRA<br/>série de 2002 a 2021"] --> R["data/raw/sidra<br/>série e origem"]
    R --> E
    E --> J["entrega/<br/>dados.json"]
    J --> W(["Site Um olhar<br/>sobre o Brasil"])
    D --> N["Notebook e exportação<br/>análise municipal"]
```

## 2. Pipeline (`src/pipeline.py`)

```mermaid
flowchart TD
    I(["rodar()"]) --> C{"Os 5 arquivos originais<br/>existem, com o nome exato?"}
    C -- não --> E1["Para com FileNotFoundError"]
    C -- sim --> D1

    subgraph E_DADOS ["Etapa 1: dados"]
        D1["coleta.py<br/>PIB de municípios e estados,<br/>população dos municípios"]
        D2["tratamento.integrar<br/>une PIB e população,<br/>acrescenta UF e região"]
        D3["calcular_indicadores<br/>PIB per capita e % por setor"]
        V{"validar<br/>5.570 municípios, sem vazios,<br/>somas batem (até R$ 50 mil)?"}
        D4["tratamento.agregar<br/>soma por estado e por região<br/>e recalcula os indicadores"]
        D1 --> D2 --> D3 --> V
        V -- sim --> D4
    end

    V -- não --> E2["Para com ValueError"]
    D4 --> F1[("pib_municipios, pib_uf,<br/>pib_regioes (.csv)")]
    D4 --> M["Etapa 2: malha.py<br/>reprojeta, simplifica e valida<br/>a geometria"]
    M --> F2[("malha_municipios, malha_uf,<br/>malha_regioes (.geojson)")]
    M --> R["Etapa 3: recortes.py<br/>marca MATOPIBA, Semiárido,<br/>metrópoles e fora"]
    R --> F3[("recortes_2021.csv")]
    R --> G["Etapa 4: agrupamento.py<br/>perfis econômicos"]
    G --> F4[("perfis_2021.csv")]
```

### 2.1 Como os perfis são calculados

```mermaid
flowchart LR
    A["Municípios sem<br/>VAB negativo"] --> B["% de cada setor,<br/>com piso de 0,1%"]
    B --> C["CLR<br/>log-razão centrada"]
    C --> D["Padronização"]
    D --> E["K-means<br/>4 grupos, semente 42"]
    E --> F["Nomeia na ordem:<br/>Agropecuário, Setor público,<br/>Industrial; o que sobra é<br/>Urbano de serviços"]
    E --> H{"Repete com semente 7.<br/>Concordância (ARI) >= 0,9?"}
    H -- sim --> OK["Registra: estável"]
    H -- não --> W["Só avisa,<br/>não interrompe"]
```

## 3. Estudo (`src/estudo.py`)

```mermaid
flowchart TD
    I(["python -m src.estudo"]) --> C{"Usou a opção --coletar?"}
    C -- sim --> M{"A base municipal é igual<br/>à publicada no SIDRA?"}
    M -- não --> E1["Para com ValueError"]
    M -- sim --> B["serie.coletar<br/>grava a série e a origem"]
    B --> L
    C -- não --> L["serie.ler_serie<br/>uma linha por território e ano,<br/>com o peso em %"]
    L --> V{"validar_serie<br/>todos os anos, somas batem e<br/>peso igual ao oficial?"}
    V -- não --> E2["Para com ValueError"]
    V -- sim --> P["municipios_publicos<br/>% de municípios em que<br/>o setor é o maior"]
    P --> J["montar<br/>duas medidas no formato do site"]
    J --> F{"conferir_formato<br/>campos, siglas e tamanhos<br/>corretos?"}
    F -- não --> E3["Para com ValueError"]
    F -- sim --> S[("dados.json")]
```

## 4. Regras que explicam os números

| Regra | Como funciona | Onde |
|---|---|---|
| Participação por setor | setor ÷ soma dos 4 setores (VAB, sem impostos) | `src/indicadores.py` |
| VAB negativo | o território fica sem participações, HHI e perfil | `src/indicadores.py` |
| Agregação | soma os valores e recalcula; não faz média de percentuais | `src/tratamento.py` |
| Metrópole | recorte metropolitano com mais de 1 milhão de habitantes | `src/recortes.py` |
| Setor dominante | o maior percentual entre os 4 | `src/indicadores.py` |
| Peso da administração pública | valor da administração pública ÷ valor total, com os totais oficiais | `src/serie.py` |
| Municípios em que o setor é o maior | contagem por estado, sem o município com VAB negativo | `src/estudo.py` |
| Rankings de peso setorial | só municípios com 10 mil habitantes ou mais | `src/exportar.py`, com o piso em `src/config.py` |
| Gini e Lorenz | medem a concentração entre municípios | `src/indicadores.py` |
| QL | peso do setor no estado ÷ peso no país | `src/indicadores.py` |
