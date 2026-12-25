"""Histórico de 2002 a 2021: coleta, tratamento e validação por município.

Módulo separado da análise de 2021: não altera os arquivos dela.
"""
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from src.coleta import (
    NIVEL_BRASIL,
    NIVEL_MUNICIPIO,
    NIVEL_REGIAO,
    NIVEL_UF,
    TABELA,
    TABELA_POP,
    VAR_POP,
    VARIAVEIS,
    consultar,
    converter,
)
from src.config import (
    ANO_INICIAL,
    ANO_REF,
    RAW,
    SETORES,
    SOMAVEIS,
    TOLERANCIA_CONTABIL,
    arquivo_final,
)
from src.territorio import UF
from src.tratamento import calcular_indicadores, integrar

PASTA = RAW / "historico"
PERIODO = f"{ANO_INICIAL}_{ANO_REF}"
ANOS = [str(a) for a in range(int(ANO_INICIAL), int(ANO_REF) + 1)]

SAIDA_MUNICIPIOS = arquivo_final("pib_municipios", "csv", PERIODO)
SAIDA_TERRITORIOS = arquivo_final("pib_territorios", "csv", PERIODO)

# A tabela de estimativas não tem 2007 (Contagem) nem 2010 (Censo)
POPULACAO = {"2007": ("793", "93"), "2010": ("1378", "93")}

# População ajustada: Censo 2022 e projeção por estado, revisão de 2024
CENSO_2022 = ("4709", NIVEL_MUNICIPIO, "93", "2022")
ENDERECO_PROJECAO = (
    "https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/"
    "projecoes_2024_tab4_indicadores.xlsx"
)
ARQ_PROJECAO = "projecao_uf_2024.xlsx"

# Anos em que a parte de cada município no estado é conhecida. A estimativa de
# 2002 é o Censo 2000 atualizado com os municípios e limites novos
ANCORAS = ["2002", "2010", "2022"]

# Municípios criados depois de 2002: de onde saíram e com que peso. Os pesos de
# Paraíso das Águas são aproximados, pela queda das estimativas das origens
ORIGENS = {
    "1504752": {"1506807": 1},      # Mojuí dos Campos, de Santarém
    "2200954": {"2208007": 1},      # Aroeiras do Itaim, de Picos
    "2206720": {"2211001": 1},      # Nazária, de Teresina
    "4212650": {"4209409": 1},      # Pescaria Brava, de Laguna
    "4220000": {"4207007": 1},      # Balneário Rincão, de Içara
    "4314548": {"4302105": 1},      # Pinto Bandeira, de Bento Gonçalves
    "5003900": {"5002605": 1},      # Figueirão, de Camapuã
    "5104526": {"5108006": 1},      # Ipiranga do Norte, de Tapurah
    "5104542": {"5108006": 1},      # Itanhangá, de Tapurah
    # Paraíso das Águas, de Costa Rica, Água Clara e Chapadão do Sul
    "5006275": {"5003256": 0.5, "5000203": 0.35, "5002951": 0.15},
}

# Municípios com um setor provavelmente distorcido pela revisão do IBGE: o ano saiu
# normal, foi alterado em uma edição seguinte e ficou assim. A lista vem da
# comparação das edições de 2012 a 2021, explicada em docs/fontes.md
AVISOS = {
    # Pará: a revisão mudou a repartição da energia entre os municípios
    ("2012", "Indústria alta"): {
        "1501402": "Belém",
        "1502301": "Capitão Poço",
        "1502707": "Conceição do Araguaia",
        "1503002": "Faro",
        "1503309": "Igarapé-Miri",
        "1504000": "Limoeiro do Ajuru",
        "1504109": "Magalhães Barata",
        "1504406": "Marapanim",
        "1504604": "Mocajuba",
        "1505007": "Nova Timboteua",
        "1505031": "Novo Progresso",
        "1505106": "Óbidos",
        "1505700": "Ponta de Pedras",
        "1506203": "Salinópolis",
        "1506401": "Santa Cruz do Arari",
        "1506609": "Santa Maria do Pará",
        "1507102": "São Caetano de Odivelas",
        "1507458": "São Geraldo do Araguaia",
        "1507904": "Soure",
    },
    ("2012", "Indústria baixa"): {
        "1500131": "Abel Figueiredo",
        "1501006": "Aveiro",
        "1501105": "Bagre",
        "1501204": "Baião",
        "1501253": "Bannach",
        "1501451": "Belterra",
        "1501576": "Bom Jesus do Tocantins",
        "1501600": "Bonito",
        "1501725": "Brasil Novo",
        "1501758": "Brejo Grande do Araguaia",
        "1501782": "Breu Branco",
        "1501956": "Cachoeira do Piriá",
        "1502103": "Cametá",
        "1502608": "Colares",
        "1502764": "Cumaru do Norte",
        "1502806": "Curralinho",
        "1502855": "Curuá",
        "1502905": "Curuçá",
        "1503077": "Garrafão do Norte",
        "1503101": "Gurupá",
        "1503408": "Inhangapi",
        "1503507": "Irituia",
        "1503754": "Jacareacanga",
        "1504059": "Mãe do Rio",
        "1504307": "Maracanã",
        "1504455": "Medicilândia",
        "1504505": "Melgaço",
        "1504950": "Nova Esperança do Piriá",
        "1504976": "Nova Ipixuna",
        "1505494": "Palestina do Pará",
        "1505551": "Pau D'Arco",
        "1505635": "Piçarra",
        "1505650": "Placas",
        "1505908": "Porto de Moz",
        "1506104": "Primavera",
        "1506112": "Quatipuru",
        "1506138": "Redenção",
        "1506187": "Rondon do Pará",
        "1506195": "Rurópolis",
        "1506500": "Santa Izabel do Pará",
        "1506906": "Santarém Novo",
        "1507003": "Santo Antônio do Tauá",
        "1507151": "São Domingos do Araguaia",
        "1507201": "São Domingos do Capim",
        "1507466": "São João da Ponta",
        "1507474": "São João de Pirabas",
        "1507508": "São João do Araguaia",
        "1507607": "São Miguel do Guamá",
        "1507706": "São Sebastião da Boa Vista",
        "1507755": "Sapucaia",
        "1507805": "Senador José Porfírio",
        "1507961": "Terra Alta",
        "1508209": "Vigia",
        "1508357": "Vitória do Xingu",
    },
    ("2012", "Serviços altos"): {
        "3530805": "Mogi Mirim",
    },
    ("2015", "Indústria alta"): {
        "3500709": "Agudos",
        "3504404": "Avanhandava",
        "3505203": "Bariri",
        "3506805": "Bocaina",
        "3507753": "Brejo Alegre",
        "3516903": "General Salgado",
        "3518206": "Guararapes",
        "3519501": "Ibirarema",
        "3526001": "Junqueirópolis",
        "3528858": "Marapoama",
        "3529609": "Meridiano",
        "3530201": "Mirante do Paranapanema",
        "3535002": "Palestina",
        "3536406": "Paulicéia",
        "3541604": "Promissão",
        "3548054": "Santo Antônio do Aracanguá",
        "3551306": "Sebastianópolis do Sul",
        "3551900": "Severínia",
        "3552551": "Suzanápolis",
        "3553401": "Tanabi",
        "3554300": "Teodoro Sampaio",
        "3556305": "Valparaíso",
    },
    ("2015", "Indústria baixa"): {
        "3509254": "Cajati",
        "3527603": "Luís Antônio",
        "3531803": "Monte Mor",
        "3532827": "Nova Campina",
        "3546702": "Santa Gertrudes",
    },
    ("2016", "Indústria baixa"): {
        "3539608": "Planalto",
        "3552551": "Suzanápolis",
    },
    ("2016", "Serviços altos"): {
        "3509957": "Canas",
        "3513306": "Cruzália",
        "3516101": "Florínea",
        "3532157": "Nantes",
    },
    ("2016", "Serviços baixos"): {
        "3518305": "Guararema",
        "3534005": "Onda Verde",
        "3550704": "São Sebastião",
    },
    ("2018", "Indústria alta"): {
        "3521408": "Iracemápolis",
        "3544905": "Sales Oliveira",
    },
    ("2018", "Indústria baixa"): {
        "3534203": "Orindiúva",
        "3536307": "Patrocínio Paulista",
    },
}
TEXTO_AVISO = "{}: possível efeito da revisão do IBGE"

# Municípios em que o dado fiscal do estado não mostra o valor do setor, sem sinal de
# efeito da revisão. A maioria é de Santa Catarina, de 2010 a 2013, onde a causa
# provável é a repartição da indústria pelas saídas de mercadorias. Os de código que
# não começa com 42 são de outros estados. Também explicado em docs/fontes.md
AVISOS_FISCAIS = {
    ("2008", "Agropecuária alta"): {
        "4202099": "Barra Bonita",
    },
    ("2010", "Indústria alta"): {
        "4202578": "Bom Jesus do Oeste",
        "4205605": "Galvão",
        "4207858": "Irati",
        "4210555": "Marema",
        "4212270": "Passos Maia",
        "4213153": "Planalto Alegre",
        "4215208": "Romelândia",
        "4215752": "São Bernardino",
        "4217550": "Serra Alta",
        "4217758": "Sul Brasil",
        "4218855": "União do Oeste",
        "4219101": "Vargeão",
    },
    ("2010", "Serviços altos"): {
        "4211892": "Painel",
    },
    ("2011", "Indústria alta"): {
        "4200804": "Anchieta",
        "4202578": "Bom Jesus do Oeste",
        "4204103": "Caxambu do Sul",
        "4205175": "Entre Rios",
        "4205605": "Galvão",
        "4208450": "Itapoá",
        "4208955": "Jardinópolis",
        "4209201": "Lacerdópolis",
        "4210555": "Marema",
        "4211876": "Paial",
        "4213153": "Planalto Alegre",
        "4215208": "Romelândia",
        "4217550": "Serra Alta",
        "4217758": "Sul Brasil",
        "4218855": "União do Oeste",
        "4219101": "Vargeão",
    },
    ("2012", "Indústria alta"): {
        "3204807": "São José do Calçado",
        "4200507": "Águas de Chapecó",
        "4200556": "Águas Frias",
        "4200804": "Anchieta",
        "4202578": "Bom Jesus do Oeste",
        "4204103": "Caxambu do Sul",
        "4205175": "Entre Rios",
        "4205605": "Galvão",
        "4208450": "Itapoá",
        "4209201": "Lacerdópolis",
        "4209458": "Lajeado Grande",
        "4210555": "Marema",
        "4211876": "Paial",
        "4212239": "Paraíso",
        "4212700": "Petrolândia",
        "4213153": "Planalto Alegre",
        "4215208": "Romelândia",
        "4215356": "Saltinho",
        "4215752": "São Bernardino",
        "4217550": "Serra Alta",
        "4217758": "Sul Brasil",
        "4218855": "União do Oeste",
        "4219101": "Vargeão",
    },
    ("2012", "Indústria baixa"): {
        "1501303": "Barcarena",
    },
    ("2013", "Indústria alta"): {
        "4200556": "Águas Frias",
        "4200804": "Anchieta",
        "4202578": "Bom Jesus do Oeste",
        "4203253": "Capão Alto",
        "4204103": "Caxambu do Sul",
        "4205175": "Entre Rios",
        "4205605": "Galvão",
        "4206751": "Ibiam",
        "4208450": "Itapoá",
        "4209201": "Lacerdópolis",
        "4209458": "Lajeado Grande",
        "4210555": "Marema",
        "4211876": "Paial",
        "4212239": "Paraíso",
        "4213153": "Planalto Alegre",
        "4215208": "Romelândia",
        "4217550": "Serra Alta",
        "4217758": "Sul Brasil",
        "4218855": "União do Oeste",
        "4219101": "Vargeão",
    },
    ("2013", "Serviços altos"): {
        "4212205": "Papanduva",
    },
    ("2016", "Serviços altos"): {
        "5200308": "Alexânia",
    },
    ("2017", "Indústria baixa"): {
        "4203956": "Capivari de Baixo",
    },
    ("2019", "Indústria alta"): {
        "3204658": "São Domingos do Norte",
    },
}
TEXTO_AVISO_FISCAL = "{}: o dado fiscal do estado não confirma"

# Municípios com dados: o número muda no ano em que o IBGE inclui os novos
N_POR_ANO = {"2002": 5560, "2005": 5564, "2009": 5565, "2013": 5570}

NIVEIS = {NIVEL_BRASIL: "Brasil", NIVEL_REGIAO: "Região", NIVEL_UF: "Estado"}
VALORES = [c for c in SOMAVEIS if c != "populacao"]
POPULACOES = ["populacao", "populacao_ajustada"]

CONSULTAS_SIMULTANEAS = 4   # limite para não sobrecarregar o SIDRA
TENTATIVAS = 3


def consultas():
    """Listar as consultas ao SIDRA: nome do arquivo e parâmetros."""
    variaveis = ",".join(VARIAVEIS)
    lista = {
        f"pib_nivel{n}": (TABELA, n, variaveis, f"{ANO_INICIAL}-{ANO_REF}")
        for n in NIVEIS
    }
    for ano in ANOS:
        tabela, variavel = POPULACAO.get(ano, (TABELA_POP, VAR_POP))
        lista[f"pib_{ano}"] = (TABELA, NIVEL_MUNICIPIO, variaveis, ano)
        lista[f"populacao_{ano}"] = (tabela, NIVEL_MUNICIPIO, variavel, ano)
    lista["populacao_2022"] = CENSO_2022
    return lista


def _tentar(funcao, *parametros, espera=5):
    """Chamar uma função de coleta, repetindo em caso de falha."""
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            return funcao(*parametros)
        except Exception:
            if tentativa == TENTATIVAS:
                raise
            time.sleep(espera * tentativa)


def baixar_projecao():
    """Baixar a planilha da projeção da população, sem alteração."""
    with urllib.request.urlopen(ENDERECO_PROJECAO, timeout=60) as resposta:
        return resposta.read()


def coletar():
    """Baixar todos os anos e gravar as respostas como vieram."""
    lista = consultas()
    with ThreadPoolExecutor(CONSULTAS_SIMULTANEAS) as grupo:
        respostas = list(grupo.map(lambda p: _tentar(consultar, *p), lista.values()))
    projecao = _tentar(baixar_projecao)

    # Gravar só no fim: uma falha não mistura coletas de datas diferentes
    PASTA.mkdir(parents=True, exist_ok=True)
    for nome, bruto in zip(lista, respostas):
        bruto.to_csv(PASTA / f"{nome}.csv.gz", index=False)
    (PASTA / ARQ_PROJECAO).write_bytes(projecao)


def _caminho(arquivo):
    """Devolver o caminho de um arquivo bruto, conferindo se existe."""
    arq = PASTA / arquivo
    if not arq.exists():
        raise FileNotFoundError(
            f"Falta {arq.name}: rode python -m src.historico --coletar"
        )
    return arq


def _ler(nome):
    """Ler uma resposta gravada, com tudo em texto."""
    return pd.read_csv(_caminho(f"{nome}.csv.gz"), dtype=str, keep_default_na=False)


def ler_projecao():
    """Ler a população projetada: uma linha por UF e uma coluna por ano."""
    df = pd.read_excel(
        _caminho(ARQ_PROJECAO), header=6, usecols=["ANO", "SIGLA", "POP_T"]
    )
    codigos = {uf.sigla: cod for cod, uf in UF.items()}
    df = df[df["SIGLA"].isin(codigos)]
    df = df.assign(uf_cod=df["SIGLA"].map(codigos), ano=df["ANO"].astype(str))
    return df.pivot(index="uf_cod", columns="ano", values="POP_T")


def organizar_pib(bruto):
    """Passar a resposta do PIB para uma linha por território e ano."""
    df = bruto.assign(
        valor=converter(bruto["V"]), variavel=bruto["D3C"].map(VARIAVEIS)
    )
    if df["variavel"].isna().any():
        raise ValueError("O SIDRA devolveu uma variável desconhecida")

    largo = df.pivot(
        index=["NC", "D1C", "D1N", "D2C"], columns="variavel", values="valor"
    ).reset_index()
    largo.columns.name = None
    largo = largo.rename(
        columns={"NC": "nivel", "D1C": "cod", "D1N": "nome", "D2C": "ano"}
    )

    # Tirar só o território sem nenhum dado no ano (ainda não existia)
    return largo.dropna(subset=VALORES, how="all").reset_index(drop=True)


def organizar_populacao(bruto):
    """Passar a resposta da população para código e valor."""
    return pd.DataFrame({"cod": bruto["D1C"], "populacao": converter(bruto["V"])})


def tratar_ano(pib, pop):
    """Tratar um ano com as mesmas funções usadas em 2021."""
    pib = organizar_pib(pib).drop(columns="nivel")
    return integrar(pib, organizar_populacao(pop))


def usar_nomes_da_base(mun, base):
    """Usar os nomes da base de 2021, para juntar as tabelas sem diferenças."""
    nomes = mun["cod"].map(base.set_index("cod")["nome"])
    return mun.assign(nome=nomes.fillna(mun["nome"]))


def _parte_na_uf(populacao):
    """Calcular a parte de cada município na população do estado."""
    return populacao / populacao.groupby(populacao.index.str[:2]).transform("sum")


def _interpolar_partes(partes, ano, existentes):
    """Estimar a parte de cada município no estado, em um ano entre duas âncoras."""
    inicio, fim = next(
        (i, f) for i, f in zip(ANCORAS, ANCORAS[1:]) if i <= ano <= f
    )
    peso = (int(ano) - int(inicio)) / (int(fim) - int(inicio))

    # Somar o município novo às suas origens, para comparar o mesmo território
    novos = [
        n for n in ORIGENS
        if n in partes.index
        and pd.isna(partes.at[n, inicio]) and pd.notna(partes.at[n, fim])
    ]
    total = partes[fim].copy()
    for novo in novos:
        for origem, fracao in ORIGENS[novo].items():
            total[origem] += fracao * partes.at[novo, fim]

    conjunto = partes[inicio] ** (1 - peso) * total ** peso
    out = conjunto.copy()

    # Separar o novo da origem só a partir do ano em que ele tem dados
    for novo in novos:
        if novo in existentes:
            cessao = {
                origem: conjunto[origem] * fracao * partes.at[novo, fim] / total[origem]
                for origem, fracao in ORIGENS[novo].items()
            }
            out[novo] = sum(cessao.values())
            for origem, valor in cessao.items():
                out[origem] -= valor
    return out.reindex(existentes)


def ajustar_populacao(mun, censo_2022, projecao):
    """Acrescentar população e PIB per capita ajustados, sem os saltos da série.

    Multiplica a parte de cada município no estado, interpolada entre as
    âncoras, pela população projetada do estado. É um cálculo do projeto, não um
    dado oficial.
    """
    largo = mun.pivot(index="cod", columns="ano", values="populacao")
    largo["2022"] = censo_2022.set_index("cod")["populacao"]
    partes = pd.DataFrame({a: _parte_na_uf(largo[a]) for a in ANCORAS})

    ajustada = pd.Series(np.nan, index=mun.index)
    for ano, linhas in mun.groupby("ano"):
        parte = _interpolar_partes(partes, ano, linhas["cod"].tolist())
        parte = _parte_na_uf(parte)   # refazer a soma de 100% em cada estado
        valores = parte * parte.index.str[:2].map(projecao[ano])
        ajustada.loc[linhas.index] = valores.round().to_numpy()

    return mun.assign(
        populacao_ajustada=ajustada,
        pib_per_capita_ajustado=mun["pib"] * 1000 / ajustada,
    )


def marcar_avisos(mun):
    """Acrescentar o aviso dos casos suspeitos, sem mudar nenhum valor."""
    avisos = pd.Series({
        (cod, ano): texto.format(caso)
        for lista, texto in (
            (AVISOS, TEXTO_AVISO), (AVISOS_FISCAIS, TEXTO_AVISO_FISCAL),
        )
        for (ano, caso), municipios in lista.items() for cod in municipios
    })
    linhas = pd.MultiIndex.from_frame(mun[["cod", "ano"]])
    faltam = avisos.index.difference(linhas)
    if len(faltam):
        raise ValueError(f"Avisos sem linha no histórico: {faltam.tolist()}")
    return mun.assign(aviso=avisos.reindex(linhas).to_numpy())


def montar_territorios(pib, mun):
    """Montar Brasil, regiões e estados, com a população somada dos municípios."""
    out = pib.copy()
    siglas = {cod: uf.sigla for cod, uf in UF.items()}
    regioes = {cod: uf.regiao for cod, uf in UF.items()}
    e_uf, e_regiao = out["nivel"] == NIVEL_UF, out["nivel"] == NIVEL_REGIAO

    out["uf_sigla"] = out["cod"].map(siglas).where(e_uf)
    out["regiao"] = out["cod"].map(regioes).where(e_uf, out["nome"].where(e_regiao))

    # O primeiro dígito do código do município é a região; os dois primeiros, a UF
    chaves = {
        NIVEL_BRASIL: pd.Series("1", index=mun.index),
        NIVEL_REGIAO: mun["cod"].str[0],
        NIVEL_UF: mun["cod"].str[:2],
    }
    pop = pd.concat(
        mun.assign(nivel=nivel, cod=chave)
        .groupby(["nivel", "cod", "ano"], as_index=False)[POPULACOES].sum()
        for nivel, chave in chaves.items()
    )
    out = out.merge(
        pop, on=["nivel", "cod", "ano"], how="left", validate="one_to_one"
    )
    ajustada = out.pop("populacao_ajustada")
    out = calcular_indicadores(out).assign(
        populacao_ajustada=ajustada,
        pib_per_capita_ajustado=out["pib"] * 1000 / ajustada,
    )
    out = out.sort_values(["nivel", "cod", "ano"])
    return out.assign(nivel=out["nivel"].map(NIVEIS)).reset_index(drop=True)


def _esperados(ano):
    """Informar quantos municípios têm dados no ano."""
    return N_POR_ANO[max(a for a in N_POR_ANO if a <= ano)]


def _conferir_soma(partes, total, nome):
    """Conferir se as partes somam o total em cada ano e valor."""
    dif = (partes - total).abs()
    if partes.shape != total.shape or dif.isna().any(axis=None):
        raise ValueError(f"{nome}: territórios ou anos faltando")
    if dif.max(axis=None) > TOLERANCIA_CONTABIL:
        raise ValueError(f"{nome}: diferença de {dif.max(axis=None):.0f} mil reais")


def validar_ajuste(mun, projecao):
    """Conferir se a população ajustada soma a projeção de cada estado."""
    soma = mun.pivot_table(
        index="uf_cod", columns="ano", values="populacao_ajustada", aggfunc="sum"
    )
    dif = (soma - projecao[soma.columns]).abs().max(axis=None)

    # Cada município é arredondado: a soma pode variar meio habitante por município
    if not dif <= mun.groupby(["uf_cod", "ano"]).size().max() / 2:
        raise ValueError(f"População ajustada difere da projeção em {dif:.0f}")


def validar(mun, ter, base):
    """Conferir cobertura, vazios, somas e a igualdade com a base de 2021."""
    if mun.duplicated(["cod", "ano"]).any():
        raise ValueError("Há municípios repetidos no mesmo ano")

    contagem = mun.groupby("ano").size().to_dict()
    if contagem != {ano: _esperados(ano) for ano in ANOS}:
        raise ValueError(f"Número de municípios inesperado: {contagem}")

    # Percentual vazio só é aceito quando algum setor é negativo. O aviso é vazio
    # na maioria das linhas
    partes = [f"part_{s}" for s in SETORES]
    if mun.drop(columns=[*partes, "aviso"]).isna().any(axis=None):
        raise ValueError("Há valores ausentes no histórico")
    if mun.loc[~mun["vab_negativo"], partes].isna().any(axis=None):
        raise ValueError("Participações ausentes sem VAB negativo")

    if (mun[SETORES].sum(axis=1) - mun["vab_total"]).abs().max() > TOLERANCIA_CONTABIL:
        raise ValueError("Os setores não somam o VAB")
    contas = mun["vab_total"] + mun["impostos"] - mun["pib"]
    if contas.abs().max() > TOLERANCIA_CONTABIL:
        raise ValueError("VAB e impostos não somam o PIB")

    uf = ter[ter["nivel"] == NIVEIS[NIVEL_UF]]
    regiao = ter[ter["nivel"] == NIVEIS[NIVEL_REGIAO]]
    brasil = ter[ter["nivel"] == NIVEIS[NIVEL_BRASIL]].set_index("ano")[VALORES]
    _conferir_soma(
        mun.groupby(["uf_cod", "ano"])[VALORES].sum(),
        uf.set_index(["cod", "ano"])[VALORES].rename_axis(["uf_cod", "ano"]),
        "Municípios x estados",
    )
    _conferir_soma(uf.groupby("ano")[VALORES].sum(), brasil, "Estados x Brasil")
    _conferir_soma(regiao.groupby("ano")[VALORES].sum(), brasil, "Regiões x Brasil")

    # O último ano precisa ser igual à base que o projeto já usa
    atual = mun[mun["ano"] == ANO_REF].set_index("cod")[SOMAVEIS].sort_index()
    if not atual.eq(base.set_index("cod")[SOMAVEIS].sort_index()).all(axis=None):
        raise ValueError(f"{ANO_REF} difere da base municipal do projeto")


def ler_base():
    """Ler a base municipal de 2021, sem alterá-la."""
    tipos = {"cod": str, "uf_cod": str, "ano": str}
    return pd.read_csv(arquivo_final("pib_municipios", "csv"), dtype=tipos)


def gerar():
    """Tratar, validar e gravar as duas tabelas do histórico."""
    base = ler_base()
    mun = pd.concat(
        (tratar_ano(_ler(f"pib_{a}"), _ler(f"populacao_{a}")) for a in ANOS),
        ignore_index=True,
    )
    mun = usar_nomes_da_base(mun, base)
    mun = mun.sort_values(["cod", "ano"], ignore_index=True)

    projecao = ler_projecao()
    mun = ajustar_populacao(mun, organizar_populacao(_ler("populacao_2022")), projecao)
    validar_ajuste(mun, projecao)
    mun = marcar_avisos(mun)

    pib = pd.concat(
        (organizar_pib(_ler(f"pib_nivel{n}")) for n in NIVEIS), ignore_index=True
    )
    ter = montar_territorios(pib, mun)
    validar(mun, ter, base)

    mun.to_csv(SAIDA_MUNICIPIOS, index=False)
    ter.to_csv(SAIDA_TERRITORIOS, index=False)
    print(f"Gerado: {SAIDA_MUNICIPIOS} ({len(mun)} linhas)")
    print(f"Gerado: {SAIDA_TERRITORIOS} ({len(ter)} linhas)")


if __name__ == "__main__":
    # Consultar o IBGE só quando pedido (leva alguns minutos)
    if "--coletar" in sys.argv[1:]:
        coletar()
    gerar()
