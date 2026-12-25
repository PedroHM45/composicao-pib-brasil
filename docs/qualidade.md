# Qualidade dos dados: o que dá para analisar

Auditoria de 25/12/2026.

**Veredito:** os dados servem para analisar a composição do PIB (agropecuária, indústria, serviços e administração pública) no conjunto dos municípios, nos estados, nas regiões e no Brasil. Para falar de **um município em um ano**, é preciso conferir o caso antes.

## Que análise fazer com cada recorte

| Análise | Pode usar? | Cuidado |
|---|---|---|
| Participação dos quatro setores no conjunto dos municípios | Sim | 2021 foi um ano atípico: compare com os anteriores |
| Maior setor de cada município, em percentual do país ou do estado | Sim | Em estados com poucos municípios, um só muda muito o resultado: no Amapá, são 6 pontos |
| Composição por Brasil, região e estado, 2002 a 2021 | Sim | Use `pib_territorios_2002_2021.csv` |
| Medianas, distribuição e desigualdade entre municípios | Sim | Nenhum além dos limites abaixo |
| PIB per capita ao longo dos anos | Sim, com filtro | Use `pib_per_capita_ajustado`; os valores não descontam a inflação |
| Ranking de municípios | Com conferência | Confira cada nome do topo |
| Um município em um ano, ou a variação dele entre dois anos | Com conferência | Consulte `aviso` e a lista de casos a conferir |
| Indústria por município em 2012 | Evite | É o pior ano. Para o total do estado, use `pib_territorios_2002_2021.csv` |

## O que foi testado

**1. Os dados estão íntegros.** As 779.282 células de PIB, setores e impostos são iguais às publicadas hoje no SIDRA. Não há linhas repetidas nem vazias. Os setores somam o valor adicionado, e os municípios somam os estados (diferença máxima de 0,005%, por arredondamento).

**2. As distorções conhecidas quase não mudam os resultados gerais.** O teste trocou 662 valores (os 192 com aviso e todos os suspeitos, mesmo sem prova) pela média dos anos vizinhos e refez as contas. Eles estão em 636 linhas, 0,57% da base.

| Resultado, 2003 a 2021 | Maior mudança |
|---|---|
| Percentual de municípios em que cada setor é o maior, no país | 0,31 ponto (indústria, 2018) |
| O mesmo percentual, por estado | 6,3 pontos no Amapá (1 município em 16), 5,7 no Pará em 2012 e 2,8 em São Paulo em 2018; até 1,9 nos demais estados |
| Municípios que trocariam de maior setor em um ano | 28 de 5.570 (2015) |
| Mediana da participação de cada setor | 0,22 ponto (administração pública, 2012) |
| PIB per capita mediano | 0,2% |
| 20 maiores PIB per capita | Até 3 nomes trocados (2015) |
| 20 maiores indústrias | Nenhum nome trocado |

Em variações de um único município, o efeito é maior: entre 2012 e 2021, a variação da indústria mudaria mais de 25% em 95 municípios.

**3. Os setores de 2021 só puderam ser testados em parte.** O IBGE já publicou o PIB total de 2022 e 2023, mas não os setores. Em 155 municípios, o PIB de 2021 ficou mais de 40% fora da média de 2020 e 2022 (em 2019, 2020 e 2022 foram de 36 a 66).

- 92 são municípios do Rio Grande do Sul em que a agropecuária é o maior setor. O padrão combina com a safra de 2021, entre as secas de 2020 e 2022.
- 22 são municípios industriais de Minas Gerais e do Pará, vários deles mineradores. O padrão combina com a alta do minério.
- Os outros 41 não foram explicados.
- O efeito de retirar os 154 que entram na comparação entre setores está na tabela abaixo.

| Maior setor em 2021 | Todos os municípios | Sem os 154 |
|---|---|---|
| Administração pública | 34,0% | 34,9% |
| Serviços | 30,1% | 30,8% |
| Agropecuária | 26,7% | 25,5% |
| Indústria | 9,3% | 8,8% |

Também simulamos erros que não teríamos visto: com um setor triplicado ou reduzido a 30% em 5% dos municípios, o percentual nacional de municípios em que a administração pública é o maior setor muda até 0,4 ponto. No estado mais afetado, muda até 6,7 pontos.

## 2021 não representa um ano comum

Agropecuária e indústria ganharam espaço, e serviços e administração pública perderam:

| Setor | Peso no país, 2019 | 2020 | 2021 | É o maior setor em, 2019 | 2020 | 2021 |
|---|---|---|---|---|---|---|
| Agropecuária | 4,9% | 6,6% | 7,7% | 16,0% dos municípios | 21,6% | 26,7% |
| Indústria | 21,8% | 22,5% | 25,8% | 7,6% | 8,0% | 9,3% |
| Serviços | 55,9% | 53,5% | 50,7% | 37,4% | 33,4% | 30,1% |
| Administração pública | 17,4% | 17,4% | 15,8% | 39,0% | 37,0% | 34,0% |

São dados publicados, não erros, mas não devem ser lidos como o nível habitual.

## Limites

- As distorções foram procuradas por sinais: saltos de um ano, revisões do IBGE e dados fiscais. Um erro que dure vários anos pode não aparecer.
- A comparação entre edições do IBGE cobre 2011 a 2020. De 2002 a 2010, só foram testados os saltos.
- Trocar pela média dos vizinhos mede o tamanho do efeito. Não revela o valor correto.
- A população de 2021 é anterior ao Censo 2022: em 1.879 municípios, a estimativa difere mais de 10% do Censo.
- O IBGE prevê uma nova série para 2027, que pode mudar os valores.

## Casos a conferir

[conferir_antes_de_destacar.csv](conferir_antes_de_destacar.csv) reúne 625 casos **sem** aviso: 470 até 2020 e 155 de 2021. Estar na lista não significa erro. Só é preciso conferir um caso se ele for citado pelo nome, então a lista não precisa ser zerada antes da análise.
