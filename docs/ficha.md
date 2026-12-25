# Ficha do estudo: composição do PIB dos municípios

| Item | Definição |
|---|---|
| Tema | Composição do PIB dos municípios brasileiros |
| Pergunta | O que move a economia de cada município brasileiro, e como isso mudou de 2002 a 2021? |
| Hipótese | Não há. O estudo é descritivo, e os dados já eram conhecidos quando a pergunta foi definida |
| Público | Pessoas não técnicas e recrutadores |
| Destino | Site Um olhar sobre o Brasil |
| Situação | Pacote pronto em `entrega/composicao-pib-municipios/`. Falta incorporar ao site |
| Fonte | IBGE, PIB dos Municípios (SIDRA, tabela 5938) |
| Período | 2002 a 2021. O IBGE ainda não publicou os setores de 2022 e 2023 nessa tabela |
| Recorte | Todos os municípios: 5.560 em 2002 e 5.570 em 2021. Regiões, estados e Brasil servem de comparação |
| Setores | Agropecuária, indústria, serviços e administração pública |
| Métrica 1 | Participação: valor adicionado de cada setor ÷ valor adicionado total do município |
| Métrica 2 | Maior setor: o de maior participação no município |
| Métrica 3 | Municípios em que cada setor é o maior ÷ municípios com composição válida |
| Visuais | Dois mapas por estado, dois gráficos de barras (2021) e uma linha (2002 a 2021). O site não mostra municípios no mapa |
| Dados pessoais | Não há. Os dados são agregados por território |
| Natureza | Estatística oficial de todos os territórios (não é amostra), observacional. Teste de hipótese não se aplica |

## Cuidados

- **2021 foi um ano atípico:** a agropecuária e a indústria ganharam peso. Mostre a série junto do retrato de 2021.
- **Maior setor não quer dizer maioria:** em 56,3% dos municípios, ele tem menos da metade da economia (2021).
- **Valores nominais:** servem para comparar participações, não crescimento.
- **Peso da administração pública:** inclui educação e saúde públicas e não mede dependência de repasses.
- **Município citado pelo nome:** confira antes a coluna `aviso` e a lista descrita em [qualidade.md](qualidade.md).

## Recorte complementar

O pacote `entrega/peso-administracao-publica/` aprofunda um dos quatro setores, por estado. Ele responde a outra pergunta: em quais estados a administração pública mais pesa na economia?
