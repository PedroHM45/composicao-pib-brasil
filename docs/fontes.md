# Fontes e dados

O ano de referência é **2021**, o último com composição setorial do PIB dos municípios. O estudo por estado usa a série de **2002 a 2021**.

## 1. De onde vêm os dados

| Dado | Fonte | Onde |
|---|---|---|
| PIB e valor adicionado por setor | IBGE, PIB dos Municípios | [SIDRA, tabela 5938](https://sidra.ibge.gov.br/tabela/5938) |
| População | IBGE, Estimativas da População | [SIDRA, tabela 6579](https://sidra.ibge.gov.br/tabela/6579) |
| População de 2007 (só no histórico) | IBGE, Contagem da População | [SIDRA, tabela 793](https://sidra.ibge.gov.br/tabela/793) |
| População de 2010 (só no histórico) | IBGE, Censo Demográfico | [SIDRA, tabela 1378](https://sidra.ibge.gov.br/tabela/1378) |
| População de 2022 (só na população ajustada) | IBGE, Censo Demográfico | [SIDRA, tabela 4709](https://sidra.ibge.gov.br/tabela/4709) |
| População por estado (só na população ajustada) | IBGE, Projeções da População, revisão 2024 | [Arquivos da projeção](https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/) |
| Malhas (limites de municípios e estados) | IBGE, Malhas Territoriais | [Página das malhas](https://ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/15774-malhas.html) |
| Semiárido | Delimitação da Sudene (Resolução CONDEL/Sudene nº 150, de 13/12/2021), divulgada pelo IBGE | [Semiárido brasileiro](https://www.ibge.gov.br/geociencias/cartas-e-mapas/redes-geograficas/15974-semiarido-brasileiro.html) |
| MATOPIBA | Portaria nº 244/2015 do Ministério da Agricultura, divulgada pelo IBGE | [MATOPIBA](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/34329-matopiba.html) |
| Regiões metropolitanas, RIDEs e aglomerações urbanas | IBGE, edição 2021 | [Recortes metropolitanos](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/18354-recortes-metropolitanos-e-aglomeracoes-urbanas.html) |

A página dos recortes metropolitanos destaca hoje a edição mais recente. A edição 2021 consta na lista de edições da mesma página.

## 2. Arquivos originais (`data/raw/`)

A pasta `data/raw/` não é versionada, exceto `data/raw/recortes/` e `data/raw/sidra/` (arquivos pequenos, guardados para o projeto ser reproduzível). Para regenerar os dados, baixe cada arquivo que faltar, coloque-o no caminho abaixo **com o nome exato** (maiúsculas e minúsculas contam) e rode `python -m src.pipeline`. O pipeline confere a presença dos arquivos antes de começar.

| Arquivo | O que é | Tamanho |
|---|---|---|
| `data/raw/malha/BR_Municipios_2021.zip` | Malha municipal 2021 | 194 MB |
| `data/raw/malha/BR_UF_2021.zip` | Malha das unidades da federação 2021 | 13 MB |
| `data/raw/recortes/lista_municipios_Semiarido_2021.xls` | Municípios do Semiárido | 0,15 MB |
| `data/raw/recortes/MATOPIBA_2021.xls` | Municípios do MATOPIBA | 0,08 MB |
| `data/raw/recortes/Composicao_RMs_RIDEs_AglomUrbanas_2021_v2.xls` | Composição de RMs, RIDEs e aglomerações urbanas | 0,44 MB |

Os dados municipais de PIB e população não ficam em arquivo bruto: o pipeline os consulta direto no SIDRA.

A série do estudo é gravada por `python -m src.estudo --coletar`:

| Arquivo | O que é |
|---|---|
| `data/raw/sidra/serie_5938.csv` | Resposta do SIDRA, sem alteração: valor total, valor da administração pública e participação oficial, por Brasil, região e estado |
| `data/raw/sidra/origem.json` | Órgão, endereço, data de acesso e data de atualização no IBGE |

O histórico municipal é gravado por `python -m src.historico --coletar` em `data/raw/historico/`: 44 respostas do SIDRA, sem alteração, compactadas (`.csv.gz`), e a planilha da projeção da população. A pasta não é versionada. A última coleta foi em 25/12/2026.

## 3. Arquivos processados (`data/processed/`)

Estes arquivos alimentam o estudo, o notebook e a exportação. Estão no repositório, então não é preciso refazer a coleta.

| Arquivo | Conteúdo |
|---|---|
| `pib_municipios_2021.csv` | PIB, valor adicionado por setor e população dos municípios |
| `pib_uf_2021.csv` | Os mesmos indicadores, agregados por estado |
| `pib_regioes_2021.csv` | Os mesmos indicadores, agregados por região |
| `pib_municipios_2002_2021.csv` | Os mesmos indicadores dos municípios, de 2002 a 2021. Base de exploração |
| `pib_territorios_2002_2021.csv` | Os mesmos indicadores de Brasil, regiões e estados, de 2002 a 2021. Base de exploração |
| `perfis_2021.csv` | Código do município, número do grupo e nome do perfil econômico |
| `recortes_2021.csv` | Marcação dos municípios em MATOPIBA, Semiárido e metrópoles |
| `malha_municipios_2021.geojson` | Limites dos municípios |
| `malha_uf_2021.geojson` | Limites dos estados |
| `malha_regioes_2021.geojson` | Limites das regiões |

O índice de concentração setorial (HHI) e os quadrantes de concentração × renda não ficam em arquivo: `src/base.py` os calcula ao ler a base municipal.

### Setores negativos no histórico

O valor adicionado é o que o setor produz menos o que gasta para produzir. Fica negativo quando o gasto é maior. Em 2012, isso ocorreu na indústria de 31 municípios:

| Grupo | Municípios | Causa | Certeza |
|---|---|---|---|
| Refinarias | Paulínia (SP), Araucária (PR), São Francisco do Conde (BA) e Guamaré (RN) | Petróleo caro e preços dos derivados estáveis, de 2011 a 2014 | Explicado pelo IBGE |
| Usinas térmicas | Candiota (RS) e São Gonçalo do Amarante (CE) | Aumento de custos das térmicas | O IBGE explica a causa, mas não cita os municípios |
| Pará | 25 municípios pequenos, só em 2012 | Repartição da energia e dos resíduos entre os municípios, desequilibrada pela crise da distribuidora (Celpa). Entrou na revisão do IBGE. Ver "A indústria do Pará em 2012" | Forte indício |

Fonte: IBGE, [Análise do VAB dos grandes setores, 2010-2015](https://ftp.ibge.gov.br/Pib_Municipios/2015/Analise_do_VAB_dos_grandes_setores_de_atividades_2010_2015.pdf), p. 7.

### Saltos na população

As estimativas anuais não foram refeitas quando saíram novos Censos. Por isso, a série muda de nível em alguns anos, sem que a população tenha mudado de verdade.

| Ano | O que mudou | Municípios com variação acima de 5% no ano |
|---|---|---|
| 2007 | Entra a Contagem da População, que não pesquisou 129 municípios grandes | 2.905 |
| 2008 | Volta a estimativa | 621 |
| 2010 | Entra o Censo | 1.878 |
| 2013 | Estimativas passam a seguir a projeção de cada estado, já com o Censo 2010 | 836 |
| 2018 | Nova revisão das projeções | 374 |

Nos demais anos, são menos de 160, exceto em 2004 (688).

Por isso, o histórico traz também `populacao_ajustada` e `pib_per_capita_ajustado`. São um cálculo do projeto (`ajustar_populacao`, em `src/historico.py`), não um dado oficial:

1. Calcula a parte de cada município na população do estado em três anos: 2002 (estimativa, que já traz os municípios e limites novos), 2010 e 2022 (Censos).
2. Interpola essa parte nos anos intermediários, supondo um ritmo constante.
3. Multiplica pela população do estado na projeção do IBGE, revisão de 2024.

Dez municípios criados depois de 2002 são separados dos municípios de origem no ano em que passam a ter dados. No caso de Paraíso das Águas (MS), que saiu de três municípios, a divisão é aproximada.

Limites: o ajuste não capta mudanças rápidas entre as âncoras, nem mudanças de limites depois de 2002, além dos dez municípios novos.

Em 2021, a população oficial difere da ajustada em mais de 10% em 1.502 municípios, para mais ou para menos.

Fontes: IBGE, [estimativas de 2012](https://biblioteca.ibge.gov.br/visualizacao/livros/liv98614.pdf), [estimativas de 2013](https://biblioteca.ibge.gov.br/visualizacao/livros/liv97742.pdf), [projeções, revisão 2024](https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/) e Censos de 2010 (tabela 1378) e 2022 (tabela 4709).

### Valores extremos

Os valores são os publicados pelo IBGE e foram mantidos. A maioria tem causa econômica conhecida, mas um grupo parece ser efeito da revisão dos dados.

**Em 2021.** Usando a população ajustada, 41 municípios têm PIB per capita muito acima dos demais (mais de R$ 217 mil, limite de 1,5 intervalo interquartil em escala logarítmica). O maior é Catas Altas (MG). O IBGE explica os dez maiores por minério de ferro, petróleo e gás, refino e soja e algodão. Nenhum dos 41 tem a administração pública como maior setor. Sem eles, a parcela de municípios em que ela é o maior setor vai de 33,9% para 34,2%.

**No histórico.** Há 1.687 casos em que um setor dobra ou cai à metade, em relação ao país, e volta no ano seguinte. Em 394, a diferença passa de 25% do valor adicionado do município.

| Grupo | Exemplos | Causa | Certeza |
|---|---|---|---|
| Minério de ferro | Catas Altas, Itatiaiuçu e Itabira (MG), Canaã dos Carajás (PA), em 2021 | Alta do minério | O IBGE explica os maiores |
| Petróleo e gás | Maricá (RJ), Ilhabela (SP) e Presidente Kennedy (ES), em 2016 | Queda do valor da extração | O IBGE explica |
| Safra no Rio Grande do Sul | Quedas em 2005 e 2012; pico em 2021, entre as secas de 2020 e 2022 | Seca e recuperação | Fontes explicam o estado, não cada município |
| Energia no Piauí | Cerca de 130 municípios com queda na indústria em 2008 | Queda do setor de eletricidade, gás e água no estado, repartida entre os municípios | Provável. Os valores são pequenos |
| Revisão dos dados | 39 municípios de São Paulo, em 2015, 2016 e 2018 | Ano que ficou sem a correção feita no ano seguinte | Forte indício |
| Pará | Indústria de 73 municípios, em 2012 | Repartição da energia e dos resíduos, alterada na revisão do IBGE | Forte indício |
| Santa Catarina | 30 municípios, entre 2010 e 2013 e em 2017 | Repartição pelas saídas de mercadorias; em Capivari de Baixo, energia não atribuída ao município | Provável |
| Casos isolados | Barra Bonita (SC), 2008; Barcarena (PA) e São José do Calçado (ES), 2012; Alexânia (GO), 2016; São Domingos do Norte (ES), 2019 | O dado fiscal do estado não mostra a oscilação | Causa não encontrada |
| Mogi Mirim (SP), 2012 | Serviços de R$ 1,3 bi, R$ 8,6 bi e R$ 1,6 bi em 2011, 2012 e 2013 | Valor alterado pelo IBGE na edição de 2014 | Forte indício. O motivo da alteração não foi encontrado |

**O grupo da revisão.** O IBGE sempre revisa o último ano na edição seguinte. Comparando as edições de 2014 a 2021, estes casos seguem o mesmo caminho: o ano saiu normal, foi mudado na edição seguinte junto com o ano novo, e depois só o ano novo voltou ao normal. Exemplo, com a indústria de Brejo Alegre (SP), em R$ milhões:

| Ano | Edição 2015 | Edição 2016 | Edição 2017 em diante |
|---|---|---|---|
| 2014 | 97 | 97 | 97 |
| 2015 | 105 | **564** | **564** |
| 2016 | - | **641** | 92 |

O IBGE não declara que esses valores estão errados. Por isso, eles não foram corrigidos, só marcados na coluna `aviso` do histórico (`marcar_avisos`, em `src/historico.py`). O PIB e os percentuais dessas linhas também são afetados. Evite usar estes anos nestes municípios:

- **Indústria de 2015, valor alto:** Agudos, Avanhandava, Bariri, Bocaina, Brejo Alegre, General Salgado, Guararapes, Ibirarema, Junqueirópolis, Marapoama, Meridiano, Mirante do Paranapanema, Palestina, Paulicéia, Promissão, Santo Antônio do Aracanguá, Sebastianópolis do Sul, Severínia, Suzanápolis, Tanabi, Teodoro Sampaio e Valparaíso.
- **Indústria de 2015, valor baixo:** Cajati, Luís Antônio, Monte Mor, Nova Campina e Santa Gertrudes.
- **Indústria de 2016, valor baixo:** Planalto e Suzanápolis.
- **Serviços de 2016, valor alto:** Canas, Cruzália, Florínea e Nantes.
- **Serviços de 2016, valor baixo:** Guararema, Onda Verde e São Sebastião.
- **Indústria de 2018, valor alto:** Iracemápolis e Sales Oliveira.
- **Indústria de 2018, valor baixo:** Orindiúva e Patrocínio Paulista.

A lista só inclui diferenças acima de 25% do valor adicionado do município.

**Mogi Mirim em 2012.** O IBGE publicou esse ano com valores normais em duas edições. O salto entrou na edição de 2014 e não foi revisto depois. Valores em R$ milhões:

| Edição | Indústria | Serviços | Impostos | PIB |
|---|---|---|---|---|
| 2012 (metodologia anterior) | 944 | 1.537 | 463 | 3.022 |
| 2010-2013 | 945 | 1.302 | 503 | 3.091 |
| 2014 em diante | **1.235** | **8.579** | **1.773** | **11.928** |

O valor adicionado fiscal, que a Secretaria da Fazenda de São Paulo usa para repartir o ICMS, também não mostra o salto: foi de R$ 2,5 bilhões no ano-base 2012. A soma de agropecuária, indústria e serviços do IBGE dá 3,9 vezes esse valor, a maior razão entre os 110 municípios paulistas com mais de R$ 1 bilhão. Com a edição de 2010-2013, daria 0,9; a mediana é 1,2. As importações do município também não saltaram.

O salto está no comércio, que passou a ser a maior atividade do município só naquele ano. A linha também está marcada na coluna `aviso`. Não use 2012 para Mogi Mirim. O total de São Paulo não é afetado, porque o IBGE reparte entre os municípios um valor estadual já definido.

A comparação entre a edição de 2010-2013 e os valores atuais mostra outros sete casos parecidos, com desvios de R$ 10 milhões a R$ 202 milhões: Joanésia, Morro do Pilar e São Sebastião do Maranhão (MG) e Santana do Matos (RN), em 2010; Cezarina e Cocalzinho de Goiás (GO) e Pilões (RN), em 2011. Eles são avaliados a seguir.

**Casos parecidos, investigados um a um.** Outros 20 casos de 2010 a 2020 tinham parte do padrão acima: o valor também mudou em uma edição seguinte. Mudar não prova erro, porque a revisão pode ter captado um fato real. Resultado:

| Resultado | Caso | Evidência |
|---|---|---|
| Marcados na coluna `aviso` | Planalto e Suzanápolis (SP), indústria de 2016 | A indústria quase some no IBGE (R$ 9 mi e R$ 2 mi), mas o valor adicionado fiscal não cai: sobe 19% e 40% sobre 2015 |
| Explicados | Joanésia, Morro do Pilar e São Sebastião do Maranhão (MG), 2010 | Asfaltamento de estradas de acesso, do programa ProAcesso. Em maio de 2010, as obras estavam concluída, contratada e em andamento, nesta ordem |
| Explicados | Alto do Rodrigues (RN), 2014 | A termelétrica do município teve a maior geração de 2012 a 2016 |
| Explicados | Pirapora (MG), 2015 | Fábricas de ferroligas de Minas quase paradas pelo custo da energia |
| Explicados | Rio Quente (GO), 2020 | Turismo na pandemia |
| Explicados | Pitangueiras (SP), serviços de 2016 | O valor adicionado fiscal também sobe (30% sobre 2015) |
| Explicados | Jandaíra (RN), 2016, e Pindaí (BA), 2019 | Parques eólicos entraram em operação no ano: 4 e 7 |
| Explicação provável | Morro do Chapéu (BA), 2019 | Parques eólicos em 2018 e 2021; não há prova direta para 2019 |
| Explicação provável | Davinópolis (GO), 2014, e Conceição do Mato Dentro (MG), 2016 | Outras cidades com hidrelétrica, no primeiro caso, e com minério, no segundo, caem no mesmo ano |
| Explicação provável | Altinho (PE), 2019 | O IBGE informa que revisou 2019 em Pernambuco. O dado fiscal sobe no mesmo ano, mas menos |
| Sem distorção em 2016 | Avanhandava (SP) | O ano fora do padrão é 2015, já marcado |
| Inconclusivos | Cezarina e Cocalzinho de Goiás (GO), 2011; Santana do Matos, 2010, e Pilões, 2011 (RN) | Não foi encontrada fonte independente. Use com cautela |

**Conferência da lista com o dado fiscal.** O valor adicionado fiscal de São Paulo, dos anos-base 2015, 2016 e 2018, permitiu testar 33 das 35 linhas marcadas antes desta investigação e as duas novas. Em 34 das 35, ele não acompanha nem metade da variação do IBGE. A exceção é Mirante do Paranapanema em 2015, em que ele confirma parte da alta. Exemplo: em 2018, o IBGE soma R$ 3,2 bilhões para Sales Oliveira nos três setores, e o dado fiscal é de R$ 244 milhões. Os dados de 2016 são os preliminares.

**As outras 364 oscilações.** São os casos do histórico, de 2003 a 2020, em que a diferença passa de 25% do valor adicionado do município e que ainda não tinham sido conferidos um a um: 243 na agropecuária, 106 na indústria e 15 nos serviços. A lista completa, com o resultado e a evidência de cada um, está em [oscilacoes_364.csv](oscilacoes_364.csv).

| Resultado | Casos | O que significa |
|---|---|---|
| Confirmada | 242 | Outra fonte mostra pelo menos metade da oscilação, ou o IBGE informa a causa |
| Provável | 48 | Há causa compatível no município (minério, petróleo, usina, obra) ou outra fonte confirma um dos lados, sem prova do tamanho |
| Parcial | 16 | A produção medida pelo IBGE ou o dado fiscal vai na mesma direção, mas explica só de um quarto a metade |
| Inconclusiva | 39 | Não há fonte que confirme ou contradiga, ou as fontes discordam |
| Contradita | 15 | O dado fiscal do estado não mostra a oscilação |
| Vizinhos distorcidos | 4 | O ano é normal; os anos ao lado é que parecem inflados: Irati e Nova Itaberaba em 2012 e São Bernardino em 2011 (SC); Ribeirão Grande em 2015 (SP) |

As 15 contraditas estão marcadas na coluna `aviso`. As 10 primeiras estão abaixo, e as outras 5, na segunda conferência, adiante. Evite usar estes anos nestes municípios. Valores do IBGE em R$ milhões, no ano anterior, no ano e no seguinte:

| Caso | IBGE | Fonte que contradiz |
|---|---|---|
| Luís Antônio (SP), indústria de 2015 | 902, 382, 688 | Dado fiscal. Na primeira publicação do IBGE, 2015 era 883 |
| Onda Verde (SP), serviços de 2016 | 95, 40, 68 | Dado fiscal. Na primeira publicação, 2016 era 100 |
| Patrocínio Paulista (SP), indústria de 2018 | 380, 153, 278 | Dado fiscal. Na primeira publicação, 2018 era 291 |
| Orindiúva (SP), indústria de 2018 | 225, 76, 152 | Dado fiscal. Na primeira publicação, 2018 era 159 |
| Capivari de Baixo (SC), indústria de 2017 | 308, 15, 431 | Dado fiscal da energia (618, 580 e 644) e geração da termelétrica, que ficou estável: 4.228, 4.181 e 4.119 GWh |
| Ibiam (SC), indústria de 2013 | 3, 20, 4 | Dado fiscal total sem pico: 57, 69 e 74. O cadastro de empresas não mostra emprego na construção |
| Saltinho (SC), indústria de 2012 | 3, 25, 4 | Dado fiscal total sem pico: 36, 41 e 49 |
| São Bernardino (SC), indústria de 2012 | 4, 27, 5 | Dado fiscal total sem pico: 28, 35 e 38 |
| Papanduva (SC), serviços de 2013 | 134, 419, 157 | Dado fiscal total sem pico: 242, 333 e 364 |
| Painel (SC), serviços de 2010 | 5, 16, 7 | Dado fiscal total sem pico: 16, 20 e 23 |

Os 4 casos de São Paulo repetem o padrão da revisão e têm o mesmo texto de aviso. Os 6 de Santa Catarina são diferentes: já saíram assim na primeira publicação, e a causa provável está descrita abaixo. Por isso, o aviso deles diz "o dado fiscal do estado não confirma". A prova é mais forte nas quedas do que nas altas, porque o dado fiscal vem do ICMS e não registra a construção civil nem a maior parte dos serviços.

**A causa em Santa Catarina.** A investigação partiu de 7 casos com aviso, que não são isolados. Entre 2010 e 2013, a indústria de cidades pequenas, quase todas no Oeste do estado, fica cerca de R$ 20 milhões acima do normal, com valores muito parecidos entre elas. Serviços e impostos sobem junto, e tudo desaparece em 2014. Exemplo, com a indústria em R$ milhões:

| Município | 2010 | 2011 | 2012 | 2013 | 2014 | Série antiga do IBGE, 2012 |
|---|---|---|---|---|---|---|
| Entre Rios | 1,1 | **23,0** | **23,6** | **23,4** | 1,7 | 3,2 |
| Paial | 1,0 | **22,4** | **23,0** | **22,8** | 1,7 | 2,2 |
| Saltinho | 10,1 | 3,0 | **25,4** | 4,1 | 4,3 | 4,9 |
| São Bernardino | **19,1** | 4,0 | **26,7** | 4,5 | 7,2 | 7,4 |

A explicação mais provável está no método. O IBGE reparte a indústria e o comércio de cada estado pelo valor das saídas de mercadorias declaradas ao fisco, e não pelo valor adicionado. Em Santa Catarina, alimentos e bebidas formam um grupo à parte. Uma empresa pode registrar saídas em um município sem gerar renda ali. Os indícios:

- **Registro de abate:** todos os municípios com o acréscimo têm registro de abate e produtos de carne no dado fiscal (15 de 15 em 2010 e 16 de 16 em 2011). Entre os municípios sem acréscimo, são 49% e 32%.
- **Sem frigorífico:** o valor adicionado desse registro é quase zero na maioria, e o cadastro de empresas do IBGE não mostra unidade de abate em Entre Rios, Paial, Marema, Saltinho e São Bernardino.
- **Entrada e saída:** em São Bernardino e em Irati, o registro existe em 2010, com o acréscimo, e some em 2011.

Não foi possível provar a ligação, porque as saídas por município não são públicas, nem explicar por que a quantia é quase igual entre as cidades. A partir de 2012, registros muito pequenos deixam de aparecer no dado fiscal, então o teste só vale para 2010 e 2011.

| Caso investigado | Conclusão | Certeza |
|---|---|---|
| Saltinho e São Bernardino, 2012 | O ano recebeu o acréscimo | Forte indício |
| Irati, 2012 | O ano é normal, e o aviso foi retirado. Em 2012 a soma de indústria e serviços (R$ 7 mi) é parecida com a da série antiga (R$ 10 mi). Os inflados são os vizinhos, sobretudo 2010 (R$ 45 mi contra R$ 9 mi) | Forte indício |
| Nova Itaberaba, 2012 | Os vizinhos 2011 e 2013 é que parecem inflados, e o aviso foi retirado. Eles ficam sem aviso, porque não atingem o critério abaixo. A série antiga também cai em 2012, mas o dado fiscal não | Provável |
| Painel, 2010 | Comércio, também repartido pelas saídas. O atacado de alimentos tem pico no mesmo ano no dado fiscal, mas pequeno | Possível |
| Papanduva, 2013 | Comércio. O atacado de produtos agrícolas dobra no ano no dado fiscal, mas segue subindo depois | Possível |
| Capivari de Baixo, 2017 | A eletricidade sumiu das três maiores atividades só naquele ano, embora a usina tenha gerado o mesmo. O valor da geração parece não ter sido atribuído ao município. O motivo não foi encontrado | Forte indício |

O acréscimo está marcado na coluna `aviso` em 70 linhas de 27 municípios. O critério é a indústria ficar ao menos R$ 9 milhões acima da série antiga e do nível de 2014 e 2015, e em mais do dobro deste. Em nenhuma delas o dado fiscal explica mais de um quinto do acréscimo. Uma linha que atendia ao critério ficou fora: Águas de Chapecó em 2010, quando a construção era a maior atividade, com a [hidrelétrica Foz do Chapecó](https://www.alstom.com/pt/press-releases-news/2010/10/primeira-unidade-de-gera%C3%A7%C3%A3o-da-usina-Foz-do-Chapeco) em obras. Em Itapoá, Vargeão e Petrolândia, a diferença é maior, de R$ 44 milhões a R$ 95 milhões, exceto em Vargeão em 2010 (R$ 16 milhões). Evite usar estes anos nestes municípios:

- **2010:** Irati; Passos Maia.
- **2010, 2011, 2012, 2013:** Bom Jesus do Oeste; Galvão; Marema; Planalto Alegre; Romelândia; Serra Alta; Sul Brasil; União do Oeste; Vargeão.
- **2010, 2012:** São Bernardino.
- **2011:** Jardinópolis.
- **2011, 2012, 2013:** Anchieta; Caxambu do Sul; Entre Rios; Itapoá; Lacerdópolis; Paial.
- **2012:** Águas de Chapecó; Petrolândia; Saltinho.
- **2012, 2013:** Lajeado Grande; Paraíso; Águas Frias.
- **2013:** Capão Alto; Ibiam.

O teste de oscilações não pegou a maioria deles porque procura saltos de um ano só, e aqui o valor fica alto por até quatro anos seguidos.

**Segunda conferência das inconclusivas.** Os 59 casos sem resposta foram testados com novas fontes: o valor adicionado fiscal de outros estados e o emprego por atividade do cadastro de empresas do IBGE. O emprego na construção é a base que o IBGE usa para repartir esse setor, então ele explica o valor, mas não é prova independente. Vinte casos mudaram de resultado, e 39 seguem inconclusivos.

| Novo resultado | Casos |
|---|---|
| Confirmada (2) | Camutanga (PE), 2018; Morro do Chapéu (BA), 2020 |
| Provável (11) | Obra: Nova América da Colina (PR) e São Brás do Suaçuí (MG), 2009; Bocaina de Minas (MG), 2010; Inhapi (AL), 2012; Morro do Chapéu (BA), 2014; Afrânio (PE), 2020. Outras causas: Bacabeira (MA), 2008 e 2009; Pedra Branca do Amapari (AP), 2009; Uchoa (SP), 2017; Albertina (MG), 2019 |
| Parcial (1) | Engenheiro Paulo de Frontin (RJ), 2008 |
| Contradita (5) | Tabela abaixo |
| Vizinhos distorcidos (1) | Ribeirão Grande (SP), 2015. O ano parece normal. O que não bate é 2016: o IBGE publicou R$ 61 milhões, revisou para R$ 169 milhões, e o dado fiscal cai de 98 para 35 |

As 5 contraditas estão na coluna `aviso`, com o texto "o dado fiscal do estado não confirma". Evite usar estes anos nestes municípios. Valores em R$ milhões, no ano anterior, no ano e no seguinte:

| Caso | IBGE | Dado fiscal total do município | Certeza |
|---|---|---|---|
| Barcarena (PA), indústria de 2012 | 997, 364, 997 | 2.522, 2.591 e 2.746 | Forte |
| Alexânia (GO), serviços de 2016 | 359, 873, 379 | 483, 545 e 641 | Forte |
| São Domingos do Norte (ES), indústria de 2019 | 101, 237, 90 | 282, 212 e 274 | Forte. Os valores de 2019 e 2020 são provisórios |
| Barra Bonita (SC), agropecuária de 2008 | 9, 23, 10 | 9, 12 e 12 | Média. A produção de milho também sobe no ano, mas pouco |
| São José do Calçado (ES), indústria de 2012 | 25, 81, 20 | sem dado, 66 e 78 | Média. Falta 2011. A série antiga do IBGE também não mostra pico em 2012 |

O caso de Barcarena não é isolado. Em 2012, a indústria ficou mais de 40% abaixo da média dos anos vizinhos em 65 dos 144 municípios do Pará, contra 3 a 20 nos outros anos de 2008 a 2015. São também 25 com indústria negativa, o que não ocorre em nenhum outro ano no estado. A causa está descrita a seguir.

Nos 39 que restam, faltam dados fiscais do ano ou as fontes se contradizem. Exemplos: em Calmon (SC), em 2006, o emprego apoia a alta, mas o dado fiscal não; em Minaçu (GO), em 2015, o dado fiscal fica estável, mas pode não captar o preço da energia; em Itaocara (RJ), em 2014, o site da Fazenda do Rio bloqueou a consulta.

**A indústria do Pará em 2012.** A queda não aconteceu na economia: ela entrou na revisão do IBGE. Na primeira publicação (edição 2010-2013), só 6 municípios tinham a indústria mais de 40% abaixo dos anos vizinhos, e nenhum era negativo. Na edição seguinte, passaram a 65, com 25 negativos, e ficou assim.

| Verificação | Resultado | Certeza |
|---|---|---|
| O total do estado mudou? | Quase nada: R$ 32,3 bi para R$ 32,5 bi, só na extração mineral. Mudou a divisão entre os municípios | Fato |
| Outros anos mudaram assim? | Não. Em 85 dos 143 municípios, a indústria de 2012 mudou mais de 40%. Em 2010, 2011 e 2013, foram de 4 a 7 | Fato |
| O dado fiscal mostra a queda? | Não. Dos 64 municípios com queda e dado disponível, em nenhum ele cai mais de 40% | Fato |
| Quem perdeu? | Em 22 dos 25 negativos, a revisão tirou de R$ 550 a R$ 750 por MWh de energia consumida | Fato |
| Quem ganhou? | Sobretudo os municípios com água da Cosanpa, com Belém à frente (mais R$ 1,1 bi). Dos 25 negativos, 24 não têm essa água | Fato |

A explicação que se encaixa está no método do IBGE. A distribuição de energia é repartida pelo consumo de cada município, e a gestão de resíduos, pela soma de energia e água. Em 2012, a distribuidora Celpa entrou em recuperação judicial e teve Ebitda de R$ 355 milhões negativos. Com a energia negativa e a água positiva, a soma do estado pode ficar perto de zero, e a conta passa a dar valores enormes: negativos onde só há energia, positivos onde há água. Nos 109 municípios de indústria pequena, energia e água juntas explicam 65% da mudança; em 500 sorteios ao acaso, o máximo foi 12%. É um **forte indício**, não uma confirmação: o IBGE não publica essa conta por município, e não encontrei nota dele sobre o caso.

Nem tudo tem essa causa. A alta de Terra Santa aparece no dado fiscal. As mudanças de Breu Branco, Oriximiná, Xinguara e dos municípios de minério são maiores do que energia e água explicam. Barcarena já saiu baixa na primeira publicação (R$ 458 mi), e o motivo segue sem resposta.

Pelo critério de mudar mais de 40% na revisão, ficar mais de 40% fora dos anos vizinhos e o dado fiscal mostrar menos da metade da variação, são 72 municípios: 54 com indústria baixa, entre eles os 25 negativos, e 18 com indústria alta. Belém fica fora do critério, porque subiu 31%, mas é o maior acréscimo em valor. A lista está em [industria_para_2012.csv](industria_para_2012.csv). Os 72 e Belém estão na coluna `aviso`, com o texto "possível efeito da revisão do IBGE". Não compare a indústria dos municípios do Pará em 2012; o total do estado pode ser usado.

Limites da conferência:

- **Agropecuária:** a comparação foi com as pesquisas de produção do próprio IBGE (lavouras, silvicultura, extração vegetal e pecuária). Ela mostra que o PIB é coerente com essas pesquisas, não que elas estejam certas. O dado fiscal de Minas não serve de prova, porque cobre pouco a agropecuária.
- **Acaso:** em anos sorteados dos mesmos municípios, o teste daria "confirmada" em 12% dos casos agrícolas, 16% em Minas e 3% em Santa Catarina. Algumas confirmações podem ser coincidência.
- **Dado fiscal:** na primeira conferência, só foi usado para São Paulo (2012, 2015, 2016 e 2018), Minas (2004 a 2018) e Santa Catarina (2006 a 2019). Na segunda, entraram anos avulsos de outros oito estados, só para os casos inconclusivos.

O ano de 2021 já passou pela revisão de rotina: 27 municípios mudaram mais de 10%. O teste cobre os anos de 2014 a 2020. Ainda não dá para aplicá-lo a 2021, porque ele depende dos setores de 2022, que o IBGE não publicou. O IBGE prevê para 2027 uma nova série, desde 2002, que pode mudar todos estes valores.

Fontes: IBGE, [PIB dos Municípios 2021](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102057_informativo.pdf), [notas técnicas de 2021](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102057_notas_tecnicas.pdf), [PIB dos Municípios 2016](https://biblioteca.ibge.gov.br/visualizacao/livros/liv101630_informativo.pdf), [edição 2022-2023, com a previsão da nova série](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102283.pdf) e [bases de cada edição](https://ftp.ibge.gov.br/Pib_Municipios/). Mogi Mirim: Secretaria da Fazenda de São Paulo, [Resolução SF-83/2013](https://legislacao.fazenda.sp.gov.br/Documents/1461920/resf832013a.pdf), e [Comex Stat, importações por município](https://comexstat.mdic.gov.br/). Valor adicionado fiscal de São Paulo: resoluções [SF-95/2016](https://legislacao.fazenda.sp.gov.br/Documents/1493180/resf952016a.pdf), [SF-68/2017](https://legislacao.fazenda.sp.gov.br/Documents/1509086/resf682017a.pdf) e [SFP-105/2019](https://legislacao.fazenda.sp.gov.br/Paginas/Resolução-SFP-105-de-2019.aspx). Casos investigados: [obras do ProAcesso](https://www.udesc.br/arquivos/esag/id_cpmenu/2396/Transporte_e_Crescimento_Econ_mico_O_caso_do_ProAcesso_em_Minas_Gerais_Castro_Almeida_03_12_2019_15756411535632_2396.pdf), [geração por usina, ONS](https://dados.ons.org.br/dataset/geracao-usina-2), [cadastro de usinas, Aneel](https://dadosabertos.aneel.gov.br/), [ferroligas em 2015](https://www.infomet.com.br/site/noticias-ler.php?cod=108233) e [valor adicionado de Pernambuco](https://www.sefaz.pe.gov.br/Legislacao/Tributaria/Documents/Legislacao/Portarias/2021/Port098_2021.htm). As 364 oscilações: produção agrícola, silvicultura, extração vegetal e pecuária do IBGE ([tabelas 5457, 291, 289, 74 e 3939](https://sidra.ibge.gov.br/)); causas informadas pelo IBGE em [2014](https://agenciadenoticias.ibge.gov.br/media/com_mediaibge/arquivos/a7db050a17d0d200b3cacf1dd01d2516.pdf), [2016](https://biblioteca.ibge.gov.br/visualizacao/livros/liv101630_informativo.pdf) e [2018](https://biblioteca.ibge.gov.br/visualizacao/livros/liv101776_informativo.pdf); valor adicionado fiscal de [Minas Gerais](https://www.fazenda.mg.gov.br/governo/assuntos_municipais/vaf/indices/indicedefinitivo.html) (resoluções de 2007 a 2020) e de [Santa Catarina, por atividade](https://sef.sc.gov.br/api-portal/Documento/Ver/5496); geração por usina do ONS, já citada; obras em [Pontal do Paraná](https://www.gazetadopovo.com.br/economia/apesar-de-contrato-bilionario-futuro-da-techint-em-pontal-e-incerto-33cv2ftj512jgj0ggxrv91e86) e [São José do Norte](https://clickpetroleoegas.com.br/estaleiro-ebr-pode-fabricar-modulos-da-modec-este-ano/). Santa Catarina: [metodologia do PIB dos Municípios, referência 2010](https://biblioteca.ibge.gov.br/visualizacao/livros/liv97483.pdf), [série antiga, 1999-2012](https://ftp.ibge.gov.br/Pib_Municipios/2012/base/) e [Cadastro Central de Empresas, tabela 6450](https://sidra.ibge.gov.br/tabela/6450). Segunda conferência, valor adicionado fiscal: Pará, decretos [776/2013](https://bancodeleis.alepa.pa.gov.br/arquivos/lei776_2013_84768.pdf) e [1.089/2014](https://bancodeleis.alepa.pa.gov.br/arquivos/lei1089_2014_29431.pdf); Goiás, planilhas do índice de [2017](https://goias.gov.br/economia/ipm-2017/) e de [2018](https://goias.gov.br/economia/ipm-2018/); Espírito Santo, decretos [3.746-R/2014](https://www.legisweb.com.br/legislacao/?id=279500), [4.734-R/2020](https://www.normasbrasil.com.br/norma/decreto-4734-2020-es_401529.html) e [4.985-R/2021](https://www.normasbrasil.com.br/norma/decreto-4985-2021-es_421588.html); Pernambuco, portarias [107/2018](https://www.sefaz.pe.gov.br/Legislacao/Tributaria/Documents/Legislacao/Portarias/2018/Port107_2018.htm) e [173/2020](https://www.sefaz.pe.gov.br/Legislacao/Tributaria/Documents/Legislacao/Portarias/2020/Port173_2020.htm); Bahia, índices de [2022](https://www.sefaz.ba.gov.br/docs/financas-publicas/indices_2022.pdf) e de [2023](https://www.sefaz.ba.gov.br/docs/financas-publicas/indices_2023.pdf); Maranhão, [Portaria 260/2010](https://www.normasbrasil.com.br/norma/portaria-260-2010-ma_130158.html); Minas, resoluções [5.498/2021](https://www.fazenda.mg.gov.br/empresas/legislacao_tributaria/resolucoes/2021/rr5498_2021.html) e [5.529/2021](https://www.fazenda.mg.gov.br/empresas/legislacao_tributaria/resolucoes/2021/rr5529_2021.html); Rio de Janeiro, [decreto do índice de 2011](https://www.legisweb.com.br/legislacao/?id=159001). Emprego por atividade: IBGE, [Cempre, tabela 6450](https://sidra.ibge.gov.br/tabela/6450). Mina Amapari: [New Gold, janeiro de 2009](https://northernminer.com/news/new-gold-puts-amapari-mine-on-care-and-maintenance/1000089039). Canal do Sertão: [TCU](https://portal.tcu.gov.br/data/files/1B/45/E4/10/BA8B65105F3FD1652A2818A8/006.708%20canal%20do%20sert_o.pdf). Pará em 2012: Fapespa, [consumo de energia](https://fapespa.pa.gov.br/sistemas/anuario2015/relatorios/infraestrutura/Tabela4_in.htm) e [água](https://fapespa.pa.gov.br/sistemas/anuario2015/relatorios/infraestrutura/Tabela12_in.htm) por município; IBGE, [método de 2010](https://ftp.ibge.gov.br/Pib_Municipios/Notas_Metodologicas_2010/NotaMetodologicaPIB_MunicipiosRef2010.pdf) e Contas Regionais, edições de [2013](https://ftp.ibge.gov.br/Contas_Regionais/2013/xls/uf/pa.xls) e [2014](https://ftp.ibge.gov.br/Contas_Regionais/2014/xls/Conta_da_Producao_2010_2014_xls.zip); [resultado da Celpa em 2012](https://exame.com/negocios/celpa-tem-prejuizo-liquido-78-maior-em-2012-2/). Secas: [2005 e 2012](https://ihu.unisinos.br/noticias/507551-secafazaeconomiagauchadesabar), [2020 e 2021](https://www.estado.rs.gov.br/pib-do-rs-ultrapassa-o-do-pr-e-tem-o-maior-crescimento-do-pais-em-2021) e [2022](https://www.estado.rs.gov.br/estiagem-provoca-queda-de-5-1-do-pib-do-rs-em-2022).

## 4. Etapas do pipeline

O comando `python -m src.pipeline` executa as etapas em sequência.

| Etapa | O que faz |
|---|---|
| **Conferência** | Verifica se os arquivos originais estão em `data/raw/` antes de consultar o SIDRA |
| **Dados** | Consulta o SIDRA, trata os valores e valida o resultado: 5.570 municípios e consistência contábil, com tolerância de R$ 50 mil por causa do arredondamento do IBGE. Gera os arquivos de PIB por município, estado e região |
| **Malhas** | Lê os arquivos `.zip` e gera os três arquivos GeoJSON |
| **Recortes** | Lê as planilhas e marca os municípios do Semiárido, do MATOPIBA e das metrópoles. Metrópole é um recorte metropolitano cuja população somada passa de 1 milhão de habitantes |
| **Perfis** | Agrupa os municípios em 4 perfis econômicos (Agropecuário, Dependente do setor público, Industrial diversificado e Urbano de serviços) |