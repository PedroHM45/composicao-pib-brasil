# Progresso: composição do PIB dos municípios

## Situação atual
Etapa: análise concluída e dois pacotes prontos: `entrega/composicao-pib-municipios/` (principal) e `entrega/peso-administracao-publica/` (recorte).
Próximo passo: incorporar os pacotes ao site, na sessão do site.

## Etapas
- [x] Definição
- [x] Coleta
- [x] Entendimento
- [x] Limpeza
- [x] Análise
- [x] Validação
- [x] Visualização e narrativa
- [x] Documentação e entrega

## Histórico
| Data | O que foi feito | Decisões e motivo | Pendências |
|---|---|---|---|
| 25/12/2026 | Série de 2002 a 2021, `dados.json`, textos e testes. Retirada do painel Streamlit | Pergunta por estado, porque o site não mostra municípios. Pandas mantido, porque o cálculo já estava testado. Análises municipais mantidas como apoio | Conferir os visuais no site. Decidir se a base municipal adota o novo nome de um município no IBGE: Governador Edison Lobão (MA) consta agora como Ribeirãozinho do Maranhão. Nenhum valor mudou |
| 25/12/2026 | Histórico municipal de 2002 a 2021 em `src/historico.py`, com testes | Módulo separado, para não alterar a análise de 2021. Mesmas funções de tratamento em todos os anos | Explorar os anos anteriores antes de publicar conclusões |
| 25/12/2026 | Investigação dos setores negativos de 2012 | Valores mantidos como o IBGE publicou: têm explicação econômica e não são erro de coleta | Confirmar a causa no Pará |
| 25/12/2026 | Investigação dos saltos de população | População mantida como o IBGE publicou. As conclusões gerais de 2021 se mantêm, mas o PIB per capita de parte dos municípios está distorcido | Nenhuma |
| 25/12/2026 | Colunas `populacao_ajustada` e `pib_per_capita_ajustado` no histórico | Colunas à parte, para manter as oficiais. Base de 2021 sem mudança | Nenhuma |
| 25/12/2026 | Planilha de exploração gerada por `src/planilha.py`, com testes | Lê só arquivos do repositório, para ser refeita sem consultar o IBGE | Nenhuma |
| 25/12/2026 | Investigação dos valores extremos do histórico | Mantidos os valores do IBGE. 34 casos de São Paulo com indício de distorção foram listados em `docs/fontes.md` | Nenhuma |
| 25/12/2026 | Coluna `aviso` no histórico e na planilha, em 34 linhas | Marca os casos suspeitos sem mudar os valores do IBGE | Rever a lista quando o IBGE publicar a nova série, prevista para 2027 |
| 25/12/2026 | Investigação de Mogi Mirim em 2012 | O salto entrou na edição de 2014 do IBGE; as anteriores e o dado fiscal do estado mostram valor normal. Valores mantidos | Nenhuma |
| 25/12/2026 | Mogi Mirim 2012 na coluna `aviso`, que passa a 35 linhas | Duas edições do IBGE e o dado fiscal do estado contradizem o valor atual | Nenhuma |
| 25/12/2026 | Investigação de 20 casos suspeitos, de 2010 a 2020 | 2 marcados na coluna `aviso`, que passa a 37 linhas; 14 têm explicação ou não são distorção; 4 inconclusivos. Critério: só marcar com fonte independente que contrarie o valor | Achar o valor adicionado fiscal de Goiás e do Rio Grande do Norte de 2010 e 2011, para os 4 inconclusivos |
| 25/12/2026 | Investigação das 364 oscilações restantes do histórico | 240 confirmadas, 37 prováveis, 15 parciais, 61 inconclusivas e 11 contraditas pelo dado fiscal. Lista em `docs/oscilacoes_364.csv`. Valores e coluna `aviso` mantidos | Nenhuma |
| 25/12/2026 | As 11 oscilações contraditas na coluna `aviso`, que passa a 48 linhas | Texto próprio para as 7 de Santa Catarina, que não são efeito da revisão. Valores mantidos | Nenhuma |
| 25/12/2026 | Investigação da causa dos 7 casos de Santa Catarina | Causa provável: repartição da indústria e do comércio pelas saídas de mercadorias. O acréscimo atinge ao menos 71 linhas de 27 municípios, de 2010 a 2013. Valores e avisos mantidos | Nenhuma |
| 25/12/2026 | Correção da coluna `aviso`, que passa a 114 linhas | Saem Irati e Nova Itaberaba em 2012, porque os anos ao lado é que parecem inflados. Entram 68 linhas de Santa Catarina. Águas de Chapecó em 2010 ficou fora: a construção da hidrelétrica explica o valor | Confirmar a causa com o IBGE ou com a Fazenda de Santa Catarina |
| 25/12/2026 | Segunda conferência das 59 oscilações inconclusivas | 2 confirmadas, 11 prováveis, 1 parcial, 5 contraditas, 1 com vizinho distorcido e 39 ainda inconclusivas. Valores e coluna `aviso` mantidos | Investigar a indústria do Pará em 2012 |
| 25/12/2026 | As 5 novas contraditas na coluna `aviso`, que passa a 119 linhas | Mesmo texto dos casos de Santa Catarina: o dado fiscal do estado não confirma. Valores mantidos | Nenhuma |
| 25/12/2026 | Investigação da indústria do Pará em 2012 | A queda entrou na revisão do IBGE, que mudou a divisão entre os municípios. Forte indício: energia e resíduos, com a crise da Celpa. Atinge 72 municípios pelo critério, além de Belém. Lista em `docs/industria_para_2012.csv`. Valores e coluna `aviso` mantidos | Nenhuma |
| 25/12/2026 | Indústria de 2012 de 73 municípios do Pará na coluna `aviso`, que passa a 192 linhas | Os 72 do critério e Belém, com o texto do efeito da revisão. Valores mantidos | Rever a lista quando o IBGE publicar a nova série, prevista para 2027 |
| 25/12/2026 | Auditoria da qualidade dos dados, em `docs/qualidade.md` | Os dados servem para país, regiões, estados e conjunto dos municípios. Um município em um ano só com conferência. Valores e `aviso` mantidos | Conferir os casos de `docs/conferir_antes_de_destacar.csv` só quando forem citados pelo nome |
| 25/12/2026 | Ficha e README reescritos para a composição do PIB dos municípios | O tema do estudo são os quatro setores. A administração pública por estado virou um recorte já pronto | Montar o pacote do site com os quatro setores |
| 25/12/2026 | Oito insights em `docs/insights.md`, com `src/insights.py` e testes | Cada conta foi refeita sem os casos suspeitos, e os oito se mantiveram | Escolher os que entram no pacote do site |
| 25/12/2026 | Pacote `composicao-pib-municipios`, com os insights 1, 2, 3, 5 e 6 | O site não mostra municípios, então os insights 2 e 5 viraram mapas por estado. Os outros três foram para `comparacoes.json`, para não mudar o formato do `dados.json` | Importar `entrega/composicao-pib-municipios.zip` na sessão do site |

## Decisões de cálculo
| Decisão | Motivo | Alternativa | Quando usar a alternativa |
|---|---|---|---|
| Usar os totais do IBGE para Brasil e regiões | A média simples dos estados daria o mesmo peso a São Paulo e a Roraima | Média ou mediana dos estados | Para descrever o estado típico, e não o país |
| Deixar Cachoeira Dourada (GO) fora da comparação entre setores | Um setor negativo impede calcular participações. Afeta 1 de 5.570 municípios | Contar o município pelo maior valor | Se houvesse muitos casos, com o efeito informado |
| Não corrigir pela inflação | A medida é uma razão entre valores do mesmo ano | Corrigir pelo IPCA | Para comparar valores em reais entre anos |
