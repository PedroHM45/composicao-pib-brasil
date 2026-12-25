# Fluxo da lógica do código

O projeto tem duas partes, que rodam separadas e trocam dados pelos arquivos de `data/processed/`:

- **Pipeline** (`src/`): roda sob demanda, busca e trata os dados do IBGE e grava os arquivos.
- **Painel** (`app/`): lê os arquivos prontos e desenha as páginas. Não consulta o SIDRA.

Os cálculos ficam em `src/` (sobretudo em `src/indicadores.py`), e o painel os importa. O contrário não acontece: `src/` nunca importa de `app/`.

## 1. Visão geral

```mermaid
flowchart LR
    A["SIDRA<br/>PIB e população"] --> P
    B["data/raw<br/>malhas e planilhas de recortes"] --> P
    P["Pipeline<br/>python -m src.pipeline"] --> D["data/processed<br/>CSV e GeoJSON"]
    D --> S["Painel Streamlit<br/>streamlit run app/main.py"]
    S --> U(["Usuário"])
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

## 3. Carga dos dados no painel

```mermaid
flowchart TD
    N{"carregar_base(nível)"}
    N -- Município --> M["base.py<br/>une PIB + recortes + perfis"]
    M --> Q["acrescenta HHI e quadrante"]
    N -- "Estado ou Região" --> E["lê o CSV agregado<br/>e acrescenta HHI"]
    Q --> K["cache do Streamlit"]
    E --> K

    G["carregar_malha(nível)"] --> S["mantém só o código,<br/>simplifica e arredonda"]
    S --> H["garantir_malha grava em app/static<br/>se faltar ou estiver velha"]
    H --> URL["o mapa busca a geometria por URL,<br/>e a figura fica leve"]
```

## 4. Navegação

`app/main.py` configura a página e executa a escolhida no menu.

```mermaid
flowchart TD
    M["main.py"] --> P1["Explorar<br/>(padrão)"]
    M --> P2["Concentração"]
    M --> P3["Dependência"]
    M --> P4["Estrutura produtiva"]
    M --> P5["Metodologia"]

    P2 --> G2["Lorenz, mapa de bolhas<br/>ou regiões"]
    P3 --> G3["Mapa em faixas, região x porte<br/>ou dependência x renda"]
    P4 --> G4["Valor x território, mapa do setor<br/>ou QL por estado"]
    P5 --> G5["Abas: fontes, definições,<br/>métodos e limites"]
```

Concentração, Dependência e Estrutura seguem o mesmo desenho:

```mermaid
flowchart LR
    A["Barra lateral<br/>gráfico, ranking, setor"] --> B["carregar_base"]
    B --> C["Coluna 1<br/>números e leitura"]
    B --> D["Coluna 2<br/>gráfico escolhido"]
    B --> E["Coluna 3<br/>ranking top 10"]
```

Cada mudança na barra lateral faz o Streamlit executar a página de novo. O cache evita refazer a leitura dos dados e os mapas.

## 5. Página Explorar

```mermaid
flowchart TD
    A["Escolhe o nível:<br/>Município, Estado ou Região"] --> B["mapa_pronto<br/>colorido pelo setor dominante"]
    B --> C{"Há nome na busca?"}
    C -- sim --> T["Seleciona o território buscado"]
    C -- não --> D{"Clicou no mapa?"}
    D -- sim --> U["Seleciona o território clicado"]
    D -- não --> BR["linha_brasil<br/>soma todos os municípios"]
    T --> P["mostrar_painel<br/>composição, PIB e PIB per capita"]
    U --> P
    BR --> P
    CL["Um novo clique no mapa"] -. limpa a busca .-> C
```

## 6. Regras que explicam os números

| Regra | Como funciona | Onde |
|---|---|---|
| Participação por setor | setor ÷ soma dos 4 setores (VAB, sem impostos) | `src/indicadores.py` |
| VAB negativo | o território fica sem participações, HHI e perfil | `src/indicadores.py` |
| Agregação | soma os valores e recalcula; não faz média de percentuais | `src/tratamento.py` |
| Metrópole | recorte metropolitano com mais de 1 milhão de habitantes | `src/recortes.py` |
| Setor dominante | o maior percentual entre os 4 | `src/indicadores.py` |
| Rankings de dependência e estrutura | só municípios com 10 mil habitantes ou mais | `app/ranking.py`, com o piso em `src/config.py` |
| Gini e Lorenz | medem a concentração entre municípios | `src/indicadores.py` |
| QL | peso do setor no estado ÷ peso no país | `src/indicadores.py` |
