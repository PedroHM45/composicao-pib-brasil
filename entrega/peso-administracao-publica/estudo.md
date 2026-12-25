# Pacote do estudo: peso-administracao-publica

Dados em `dados.json`, na mesma pasta. Sem eventos e sem imagem do card.

## Identificação

- Pasta: `peso-administracao-publica`
- Título do card: Onde a administração pública mais pesa na economia
- Descrição do card: Escolas, hospitais e outros serviços públicos também fazem parte da economia. Este estudo mostra quanto eles pesam em cada estado e como esse peso mudou de 2002 a 2021.
- Pergunta (título da página): Em quais estados a administração pública mais pesa na economia?
- Ícone: `economia`

## Enfoque 1: Peso no estado

- Tipo: mapa
- Medida: `peso-administracao-publica`
- Título do visual: Amapá, Distrito Federal e Roraima têm os maiores pesos
- Subtítulo: Peso da administração pública na economia, em %

Observações:

1. Em 2021, a administração pública respondeu por 46,4% da economia do Amapá, o maior peso do país. Em seguida vieram o Distrito Federal (45,4%) e Roraima (44,0%).
2. Todos os estados do Norte e do Nordeste ficaram acima do total do país em 2021, que foi de 15,8%.
3. O menor peso de 2021 foi o de São Paulo: 9,2% da economia do estado.

Conclusão: A administração pública pesa mais no Amapá, no Distrito Federal e em Roraima, onde passa de 40% da economia. O peso também é maior que o do país em todo o Norte e o Nordeste. Fora dessas duas regiões, só o Distrito Federal, o Rio de Janeiro e o Mato Grosso do Sul superam o total nacional.

## Enfoque 2: Peso nos municípios

- Tipo: mapa
- Medida: `municipios-administracao-publica`
- Título do visual: Em um terço dos municípios, a administração pública é o maior setor
- Subtítulo: Municípios em que a administração pública é o maior setor, em %

Observações:

1. Em 2021, a administração pública era o maior setor da economia em 34,0% dos municípios do país.
2. No Amapá, no Amazonas, em Roraima e na Paraíba, isso acontecia em mais de 85% dos municípios. No Paraná, em 0,5%.
3. O Distrito Federal aparece com 0,0% porque conta como um só município, e nele o maior setor é o de serviços.

Conclusão: O peso no estado pode esconder a situação dos municípios. No Amazonas, a administração pública responde por 20,8% da economia do estado, mas é o maior setor em 87,1% dos municípios. Isso ocorre porque Manaus concentra a maior parte da economia e tem a indústria como principal setor.

## Enfoque 3: Evolução

- Tipo: linha
- Medida: `peso-administracao-publica`
- Título do visual: O peso no país mudou pouco em 20 anos e caiu em 2021
- Subtítulo: Peso da administração pública na economia, em %

Observações:

1. No Brasil, o peso era de 16,5% em 2002, chegou a 17,6% em 2017 e ficou em 15,8% em 2021.
2. De 2020 para 2021, o peso caiu em todas as regiões. No país, passou de 17,4% para 15,8%, uma queda de 1,6 ponto percentual.
3. De 2002 a 2021, Norte, Nordeste e Centro-Oeste ficaram acima do total do país em todos os anos. Sudeste e Sul ficaram sempre abaixo.

Conclusão: A diferença entre as regiões já existia em 2002 e se manteve por 20 anos. O peso caiu em 2021 porque o valor dos outros setores, somados, aumentou mais que o da administração pública. Isso não mostra se ela cresceu ou encolheu, pois os valores não descontam a inflação.

## Perguntas sobre o estudo

### De onde vêm os dados?

Os dados são do IBGE, da pesquisa Produto Interno Bruto dos Municípios (tabela 5938 do SIDRA). Eles cobrem os anos de 2002 a 2021 e foram consultados em 25/12/2026. A última atualização do IBGE para o ano de 2021 foi em 19/12/2025.

### Como os dados foram tratados?

- Aqui, economia é o que cada setor produz, sem os impostos. O IBGE chama isso de valor adicionado bruto.
- O peso é o valor da administração pública dividido pelo valor de todos os setores.
- Os totais do Brasil e das regiões são os publicados pelo IBGE. Não são médias dos estados.
- O maior setor de cada município foi escolhido entre quatro: agropecuária, indústria, serviços e administração pública.
- Um dos 5.570 municípios ficou fora dessa comparação: Cachoeira Dourada (GO), que tem valor negativo em um dos setores.

### Quais são os limites do estudo?

- O ano mais recente é 2021. Para 2022 e 2023, o IBGE ainda não publicou os valores por setor nessa tabela.
- Administração pública inclui educação e saúde públicas, defesa e seguridade social. O peso não mede quanto o estado recebe de repasses.
- O peso compara valores do mesmo ano, então não precisa descontar a inflação. Ele mostra a fatia de cada setor, não o crescimento.
- O valor produzido em cada município é uma estimativa do IBGE.
- Um peso alto pode vir de um setor público grande ou de poucas empresas na região. O estudo não separa as duas situações.

## Créditos

| Visual | Fonte | Período | Atualizado em |
|---|---|---|---|
| Peso no estado | IBGE, PIB dos Municípios | 2021 | 19/12/2025 |
| Peso nos municípios | IBGE, PIB dos Municípios | 2021 | 19/12/2025 |
| Evolução | IBGE, PIB dos Municípios | 2002 a 2021 | 19/12/2025 |
