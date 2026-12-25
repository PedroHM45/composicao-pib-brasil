# Insights: o que move a economia dos municípios

Oito achados que respondem à pergunta do estudo: **o que move a economia de cada município brasileiro, e como isso mudou de 2002 a 2021?**

"Maior setor" é o de maior participação na economia do município, entre agropecuária, indústria, serviços e administração pública. Os retratos trazem 2019 e 2021, porque 2021 foi um ano atípico (ver [qualidade.md](qualidade.md)).

**Teste de resistência:** cada conta foi refeita sem os casos com `aviso` ou na lista a conferir. Os oito achados se mantiveram. A linha "Sem os casos suspeitos" mostra a mudança mais relevante para cada um.

## O que move os municípios

### 1. O tamanho da cidade ajuda a definir a economia

Nas cidades com 100 mil habitantes ou mais, os serviços lideram em mais de 80% dos casos. Nas menores de 20 mil, a administração pública e a agropecuária lideram, juntas, em cerca de 7 em cada 10.

| População e ano | Agropecuária | Indústria | Serviços | Administração pública |
|---|---|---|---|---|
| Menos de 20 mil, 2019 | 21,1% | 7,2% | 26,1% | 45,5% |
| Menos de 20 mil, 2021 | 34,8% | 8,3% | 18,2% | 38,8% |
| 20 mil a 100 mil, 2019 | 6,2% | 8,6% | 55,5% | 29,7% |
| 20 mil a 100 mil, 2021 | 11,9% | 11,7% | 48,2% | 28,3% |
| 100 mil ou mais, 2019 | 0,3% | 8,0% | 88,0% | 3,7% |
| 100 mil ou mais, 2021 | 0,3% | 10,7% | 85,6% | 3,4% |

- **Sem os casos suspeitos:** nas menores de 20 mil, a agropecuária passa de 34,8% para 33,2% em 2021.
- **Cuidado:** é uma associação. O tamanho não é a causa provada.

### 2. A administração pública lidera em muitos municípios, mas eles somam pouco do PIB

Em 2021, ela era o maior setor em 34,0% dos municípios, que somavam 3,7% do PIB do país.

| Maior setor | Municípios, 2019 | PIB, 2019 | Municípios, 2021 | PIB, 2021 |
|---|---|---|---|---|
| Agropecuária | 16,0% | 3,1% | 26,7% | 6,8% |
| Indústria | 7,6% | 12,7% | 9,3% | 17,3% |
| Serviços | 37,4% | 79,9% | 30,1% | 72,2% |
| Administração pública | 39,0% | 4,3% | 34,0% | 3,7% |

- **Sem os casos suspeitos:** 34,9% dos municípios e 3,9% do PIB. O PIB dos municípios industriais é o que mais muda: de 17,3% para 14,7%.
- **Cuidado:** a coluna do PIB soma toda a economia desses municípios, não só o maior setor.

### 3. O PIB por habitante muda muito com o maior setor

Onde a indústria lidera, o PIB por habitante mediano é quase cinco vezes o dos municípios em que a administração pública lidera.

| Maior setor | 2019 | 2021 |
|---|---|---|
| Agropecuária | 27.542 | 35.544 |
| Indústria | 44.271 | 52.760 |
| Serviços | 24.419 | 28.213 |
| Administração pública | 9.624 | 11.003 |

*Mediana, em reais de cada ano, sem descontar a inflação. Compare as linhas, não as colunas.*

- **Sem os casos suspeitos:** em 2021, a mediana da indústria passa de 52.760 para 51.545, e a ordem dos setores não muda.
- **Cuidado:** PIB por habitante não é renda das pessoas. A população de 2021 é uma estimativa anterior ao Censo 2022.

### 4. Serviços são o setor mais concentrado

Em 2021, bastavam 49 municípios para gerar metade dos serviços do país. Na agropecuária, eram 473.

| Setor | 2019 | 2021 |
|---|---|---|
| Agropecuária | 583 | 473 |
| Indústria | 85 | 79 |
| Serviços | 42 | 49 |
| Administração pública | 137 | 146 |

*Número de municípios que geram metade de cada setor.*

- **Sem os casos suspeitos:** 46 municípios nos serviços e 457 na agropecuária.

## O que mudou de 2002 a 2021

### 5. Em quase metade dos municípios, o maior setor nunca mudou

Ele foi o mesmo em todos os 20 anos em 48,0% dos municípios. No Nordeste, foram 59,1%.

| Região | Municípios comparáveis | Sempre o mesmo setor |
|---|---|---|
| Norte | 424 | 41,7% |
| Nordeste | 1.788 | 59,1% |
| Centro-Oeste | 462 | 37,4% |
| Sudeste | 1.666 | 42,6% |
| Sul | 1.186 | 45,1% |
| Brasil | 5.526 | 48,0% |

- **Sem os casos suspeitos:** 50,3% no país.
- **Cuidado:** entram só os municípios com dados válidos nos 20 anos. O setor pode ter seguido na frente e, ainda assim, perdido participação.

### 6. As metrópoles trocaram indústria por serviços

A indústria liderava em 22,2% dos municípios metropolitanos em 2002 e em 11,8% em 2019. Os serviços foram de 47,0% para 67,6%. Em 2020 e 2021, parte do movimento se inverteu.

| Maior setor | 2002 | 2010 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|
| Agropecuária | 13,8% | 8,6% | 6,9% | 9,4% | 10,0% |
| Indústria | 22,2% | 23,8% | 11,8% | 13,7% | 15,5% |
| Serviços | 47,0% | 50,5% | 67,6% | 63,8% | 61,5% |
| Administração pública | 17,0% | 17,1% | 13,7% | 13,2% | 13,0% |

- **Sem os casos suspeitos:** a indústria fica em 13,8% em 2021, e não em 15,5%. A volta da indústria é a parte mais frágil deste achado.
- **Cuidado:** a lista de municípios metropolitanos é a de 2021, aplicada a todos os anos.

### 7. A liderança da agropecuária oscila muito

No Centro-Oeste, ela era o maior setor em 45,8% dos municípios em 2002, em 34,0% em 2019 e em 60,1% em 2021.

| Região | 2002 | 2010 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|
| Norte | 19,8% | 17,4% | 19,1% | 26,4% | 33,8% |
| Nordeste | 13,2% | 5,6% | 5,4% | 7,1% | 8,9% |
| Centro-Oeste | 45,8% | 38,0% | 34,0% | 48,4% | 60,1% |
| Sudeste | 17,9% | 14,1% | 6,9% | 11,3% | 15,5% |
| Sul | 54,5% | 44,9% | 36,6% | 45,5% | 53,4% |
| Brasil | 26,7% | 20,2% | 16,0% | 21,6% | 26,7% |

*Percentual de municípios em que a agropecuária é o maior setor.*

- **Sem os casos suspeitos:** no Sul, 2021 passa de 53,4% para 49,5%. No Centro-Oeste, quase não muda.
- **Cuidado:** apresente como oscilação, não como tendência de crescimento. Os valores são nominais, então preço e safra pesam no resultado.

### 8. O PIB ficou menos concentrado nos maiores municípios

Os 100 maiores de cada ano tinham 60,0% do PIB em 2002, 55,1% em 2019 e 52,2% em 2021.

| Municípios | 2002 | 2010 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|
| 10 maiores | 31,1% | 29,3% | 26,6% | 25,0% | 23,5% |
| 100 maiores | 60,0% | 59,4% | 55,1% | 52,9% | 52,2% |

- **Sem os casos suspeitos:** 53,3% em 2021.
- **Cuidado:** a lista dos maiores muda a cada ano. Mesmo com a queda, 100 municípios ainda têm mais da metade do PIB.

## Como contar a história

A sequência sugerida é **1, 2, 3, 5 e 6**: ela responde às duas partes da pergunta. Os outros três servem de apoio.

Nenhum achado prova causa. Os dados mostram o que acontece junto, não o porquê.

## Como refazer as contas

~~~powershell
python -m src.insights
~~~

O comando mostra as oito tabelas, com todos os municípios e sem os casos suspeitos. Os testes em `tests/test_insights.py` conferem se os números deste documento batem com os dados.
