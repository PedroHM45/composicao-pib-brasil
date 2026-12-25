# Pacote do estudo: composicao-pib-municipios

Arquivos de dados, na mesma pasta:

- `dados.json`: medidas por Brasil, região e estado, usadas nos enfoques 2 e 4.
- `comparacoes.json`: números por categoria, usados nos enfoques 1, 3 e 5. Cada item tem `categorias` e `series`, na mesma ordem.
- `municipios.csv`: uma linha por município, com o código do IBGE, o maior setor em 2002, 2010, 2019, 2020 e 2021, a participação dos quatro setores em 2021 (em %) e o PIB por habitante de 2021 (em reais).

## Identificação

- Pasta: `composicao-pib-municipios`
- Título do card: O que move a economia dos municípios brasileiros
- Descrição do card: Campo, fábricas, comércio ou serviços públicos: cada município tem um setor que pesa mais. Este estudo mostra qual é ele, onde isso acontece e o que mudou de 2002 a 2021.
- Pergunta (título da página): O que move a economia de cada município brasileiro, e como isso mudou de 2002 a 2021?
- Ícone: `economia`

## Enfoque 1: Tamanho da cidade

- Tipo: barras
- Comparação: `maior-setor-por-porte-2021`
- Título do visual: Nas cidades grandes, os serviços lideram; nas pequenas, a administração pública e o campo
- Subtítulo: Municípios em que cada setor é o maior, por número de habitantes, em 2021, em %

Observações:

1. Em 2021, os serviços eram o maior setor em 85,6% das cidades com 100 mil habitantes ou mais.
2. Nas cidades com menos de 20 mil habitantes, a administração pública liderava em 38,8% e a agropecuária em 34,8%.
3. Em 2019, o padrão era parecido: os serviços lideravam em 88,0% das cidades maiores, e a administração pública em 45,5% das menores.

Conclusão: O tamanho da cidade ajuda a entender o que move a economia dela. Quanto maior a população, mais comum é a liderança dos serviços. Nas cidades pequenas, o maior setor costuma ser o campo ou a administração pública, que inclui escolas e postos de saúde.

## Enfoque 2: Muitos municípios, pouca economia

- Tipo: mapa
- Medida: `pib-municipios-setor-publico`
- Título do visual: Um terço dos municípios, menos de 4% do PIB
- Subtítulo: Parte do PIB do estado que vem dos municípios em que a administração pública é o maior setor, em %

Observações:

1. Em 2021, a administração pública era o maior setor em 34,0% dos municípios. Juntos, eles somavam 3,7% do PIB do país.
2. As maiores partes estavam no Amapá (32,8%), no Piauí (26,6%) e na Paraíba (25,3%). Em nenhum estado elas chegavam a um terço do PIB.
3. No Amazonas, a administração pública liderava em 87,1% dos municípios, que somavam 14,7% do PIB do estado.

Conclusão: A administração pública lidera em mais municípios do que qualquer outro setor, mas a maioria deles tem economia pequena. Por isso, contar municípios e medir o PIB levam a retratos diferentes do mesmo país.

## Enfoque 3: PIB por habitante

- Tipo: barras
- Comparação: `pib-por-habitante-2021`
- Título do visual: Onde a indústria lidera, o PIB por habitante é quase cinco vezes maior
- Subtítulo: PIB por habitante mediano dos municípios, por maior setor, em 2021, em reais. A comparação do título é com os municípios em que a administração pública lidera

Observações:

1. Em 2021, metade dos municípios em que a indústria lidera tinha PIB por habitante acima de R$ 52.760.
2. Onde a administração pública lidera, esse valor do meio era de R$ 11.003. Nos municípios do campo, era de R$ 35.544, e nos de serviços, de R$ 28.213.
3. A ordem dos quatro grupos era a mesma em 2019.

Conclusão: O PIB por habitante muda muito conforme o setor que lidera. Isso não quer dizer que as pessoas ganhem mais nos municípios industriais: o PIB mede o que é produzido ali, e parte desse valor vai para empresas e pessoas de outros lugares.

## Enfoque 4: Quem nunca mudou

- Tipo: mapa
- Medida: `mesmo-maior-setor`
- Título do visual: Em quase metade dos municípios, o maior setor é o mesmo desde 2002
- Subtítulo: Municípios com o mesmo maior setor em todos os anos, de 2002 a 2021, em %

Observações:

1. Em 48,0% dos municípios do país, o maior setor foi o mesmo em todos os anos de 2002 a 2021.
2. No Nordeste, isso aconteceu em 59,1% dos municípios, a maior parte entre as regiões. No Centro-Oeste, em 37,4%, a menor.
3. No Amapá, na Paraíba, no Piauí e em Roraima, o setor não mudou em pelo menos 80% dos municípios. Em Alagoas e em Rondônia, em menos de 30%. O Distrito Federal aparece com 0,0% porque conta como um só município, e nele o maior setor mudou.

Conclusão: Para quase metade dos municípios, a base da economia é a mesma há 20 anos. Isso não quer dizer que nada mudou: o setor pode ter continuado na frente e perdido espaço para os outros.

## Enfoque 5: Metrópoles

- Tipo: linha
- Comparação: `maior-setor-metropoles`
- Título do visual: Nas metrópoles, os serviços tomaram o lugar da indústria
- Subtítulo: Municípios metropolitanos em que cada setor é o maior, em %

Observações:

1. A indústria era o maior setor em 22,2% dos municípios metropolitanos em 2002. Chegou a 28,3% em 2005 e caiu para 11,8% em 2019.
2. No mesmo período, a liderança dos serviços passou de 47,0% para 67,6% dos municípios.
3. A indústria liderava em 135 municípios metropolitanos em 2002. Em 81 deles, os serviços já estavam na frente em 2019.

Conclusão: De 2002 a 2019, os serviços avançaram sobre a indústria nas metrópoles. Em 2020 e 2021, parte desse movimento se inverteu, mas ainda não dá para saber se é uma mudança duradoura.

## Perguntas sobre o estudo

### De onde vêm os dados?

Os dados são do IBGE. O PIB e os setores vêm do Produto Interno Bruto dos Municípios (tabela 5938 do SIDRA), de 2002 a 2021. A população vem das Estimativas da População (tabela 6579). As duas tabelas foram consultadas em 25/12/2026. A última atualização do IBGE para o PIB de 2021 foi em 19/12/2025. A lista de municípios metropolitanos é a edição de 2021 do IBGE.

### O que quer dizer maior setor?

É o setor que mais produz no município, entre quatro: agropecuária, indústria, serviços e administração pública. Ele não precisa ser a maioria: em muitos municípios, o maior setor tem menos da metade da economia.

### Como os dados foram tratados?

- Os setores são comparados pelo que cada um produz, sem os impostos. O IBGE chama isso de valor adicionado bruto.
- Um município com valor negativo em algum setor fica fora da comparação naquele ano. Em 2021, foi só Cachoeira Dourada (GO).
- No enfoque 3, o valor de cada grupo é a mediana: metade dos municípios fica acima dela e metade, abaixo.
- No enfoque 4, entram os 5.526 municípios com dados válidos nos 20 anos.
- No enfoque 5, a lista de municípios metropolitanos de 2021 vale para todos os anos. São as áreas com mais de 1 milhão de habitantes.
- As contas foram refeitas sem os casos com valores suspeitos, e as conclusões se mantiveram.

### Quais são os limites do estudo?

- O ano de 2021 foi atípico: a agropecuária e a indústria ganharam peso. Por isso, os enfoques 1 e 3 também foram conferidos com 2019.
- No enfoque 5, parte da alta da indústria em 2021 vem de municípios com valores que ainda precisam ser conferidos.
- O ano mais recente é 2021. Para 2022 e 2023, o IBGE ainda não publicou os valores por setor nessa tabela.
- Administração pública inclui educação e saúde públicas, defesa e seguridade social. O estudo não mede quanto o município recebe de repasses.
- PIB por habitante não é a renda das pessoas. A população de 2021 é uma estimativa anterior ao Censo 2022.
- Os valores em cada município são estimativas do IBGE e não descontam a inflação.
- O estudo mostra o que acontece junto, não a causa.

## Créditos

| Visual | Fonte | Período | Atualizado em |
|---|---|---|---|
| Tamanho da cidade | IBGE, PIB dos Municípios e Estimativas da População | 2021 | 19/12/2025 |
| Muitos municípios, pouca economia | IBGE, PIB dos Municípios | 2021 | 19/12/2025 |
| PIB por habitante | IBGE, PIB dos Municípios e Estimativas da População | 2021 | 19/12/2025 |
| Quem nunca mudou | IBGE, PIB dos Municípios | 2002 a 2021 | 19/12/2025 |
| Metrópoles | IBGE, PIB dos Municípios e Recortes Metropolitanos | 2002 a 2021 | 19/12/2025 |
