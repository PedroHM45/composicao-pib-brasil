"""Pacote do estudo para o site: composição do PIB dos municípios.

Grava dados.json, com as medidas por estado, comparacoes.json, com os números por
categoria, e municipios.csv, com a composição de cada município. Reúne os três e
os textos em um zip, para importar no site.
"""
import zipfile

from src.config import ANO_INICIAL, ANO_REF, ENTREGA_COMPOSICAO, SETORES
from src.estudo import CASAS, SIGLAS, conferir_formato, em_json
from src.insights import (
    ANOS_EVOLUCAO,
    ANOS_RETRATO,
    FAIXAS,
    NOMES,
    ler,
    percentual_por_setor,
    pib_por_habitante,
    porte,
)
from src.serie import ler_origem

SAIDA_DADOS = ENTREGA_COMPOSICAO / "dados.json"
SAIDA_COMPARACOES = ENTREGA_COMPOSICAO / "comparacoes.json"
SAIDA_MUNICIPIOS = ENTREGA_COMPOSICAO / "municipios.csv"
SAIDA_ZIP = ENTREGA_COMPOSICAO.with_suffix(".zip")
ARQ_TEXTOS = ENTREGA_COMPOSICAO / "estudo.md"

ARQUIVOS = [ARQ_TEXTOS, SAIDA_DADOS, SAIDA_COMPARACOES, SAIDA_MUNICIPIOS]

PUBLICA = NOMES["vab_adm_publica"]
CHAVES_REGIOES = {
    "Norte": "norte", "Nordeste": "nordeste", "Centro-Oeste": "centro-oeste",
    "Sudeste": "sudeste", "Sul": "sul",
}

# Definir a origem da população e do recorte metropolitano
FONTE_POPULACAO = {
    "orgao": "IBGE",
    "endereco": "https://sidra.ibge.gov.br/tabela/6579",
    "acesso": "2026-12-25",
}
FONTE_METROPOLES = {
    "orgao": "IBGE",
    "endereco": (
        "https://www.ibge.gov.br/geociencias/organizacao-do-territorio/"
        "divisao-regional/18354-recortes-metropolitanos-e-aglomeracoes-urbanas.html"
    ),
    "edicao": ANO_REF,
}


def municipios_publicos(mun, grupo):
    """Calcular o % de municípios em que a administração pública é o maior setor."""
    # Município com setor negativo não tem maior setor e sai da conta
    validos = mun.dropna(subset="maior")
    publico = validos["maior"].eq(PUBLICA) * 100
    return publico.groupby(validos[grupo]).mean()


def pib_publicos(mun, grupo):
    """Calcular quanto do PIB está nesses municípios, em %."""
    pib = mun["pib"].where(mun["maior"].eq(PUBLICA), 0)
    return pib.groupby(mun[grupo]).sum() / mun.groupby(grupo)["pib"].sum() * 100


def sempre_o_mesmo(mun, grupo):
    """Calcular o % de municípios com o mesmo maior setor em todos os anos."""
    por_municipio = mun.groupby("cod").agg(
        grupo=(grupo, "first"), anos=("maior", "count"), maiores=("maior", "nunique"),
    )
    # Só entram os que têm composição válida em todos os anos
    completos = por_municipio[por_municipio["anos"] == mun["ano"].nunique()]
    return completos["maiores"].eq(1).groupby(completos["grupo"]).mean() * 100


def _medida(calcular, partes, anos):
    """Montar as listas de Brasil, regiões e estados, com um valor por parte."""
    def listas(grupo, chaves):
        valores = [calcular(parte, grupo) for parte in partes]
        return {
            chave: [round(float(v[nome]), CASAS) for v in valores]
            for nome, chave in chaves.items()
        }

    return {
        "anos": anos,
        "brasil": listas("pais", {"Brasil": "brasil"})["brasil"],
        "regioes": listas("regiao", CHAVES_REGIOES),
        "estados": listas("uf_sigla", {s: s for s in SIGLAS.values()}),
    }


def montar_dados(mun, origem):
    """Montar as medidas por estado, no formato do dados.json do site."""
    comum = {
        "unidade": "%",
        "casas": CASAS,
        "fonte": {k: origem[k] for k in ("orgao", "endereco", "acesso")},
        "atualizado": origem["atualizado"],
    }
    mun = mun.assign(pais="Brasil")
    retratos = [mun[mun["ano"] == ano] for ano in ANOS_RETRATO]

    return {"medidas": {
        "pib-municipios-setor-publico": {
            "medida": "PIB dos municípios em que a administração pública é o maior setor",
            **comum,
            "rotuloBrasil": "do PIB do país",
            **_medida(pib_publicos, retratos, ANOS_RETRATO),
        },
        "municipios-setor-publico": {
            "medida": "Municípios em que a administração pública é o maior setor",
            **comum,
            "rotuloBrasil": "no total dos municípios do país",
            **_medida(municipios_publicos, retratos, ANOS_RETRATO),
        },
        "mesmo-maior-setor": {
            "medida": (
                f"Municípios com o mesmo maior setor de {ANO_INICIAL} a {ANO_REF}"
            ),
            **comum,
            "rotuloBrasil": "no total dos municípios do país",
            **_medida(sempre_o_mesmo, [mun], [ANO_REF]),
        },
    }}


def montar_comparacoes(mun, origem):
    """Montar os gráficos por categoria: porte, PIB por habitante e metrópoles."""
    pib = {k: origem[k] for k in ("orgao", "endereco", "acesso")}
    comum = {"atualizado": origem["atualizado"]}
    tabela_porte, tabela_pib = porte(mun), pib_por_habitante(mun)
    metropoles = percentual_por_setor(mun[mun["em_metropole"]], "ano")

    comparacoes = {}
    for ano in ANOS_RETRATO:
        comparacoes[f"maior-setor-por-porte-{ano}"] = {
            "comparacao": "Maior setor dos municípios, por tamanho da população",
            "tipo": "barras",
            "unidade": "%",
            "casas": CASAS,
            "periodo": ano,
            "fontes": [pib, FONTE_POPULACAO],
            **comum,
            "categorias": list(FAIXAS),
            "series": {
                setor: [
                    round(float(tabela_porte.loc[f"{faixa}, {ano}", setor]), CASAS)
                    for faixa in FAIXAS
                ]
                for setor in NOMES.values()
            },
        }
        ordem = tabela_pib[ano].sort_values(ascending=False)
        comparacoes[f"pib-por-habitante-{ano}"] = {
            "comparacao": "PIB por habitante mediano, por maior setor do município",
            "tipo": "barras",
            "unidade": "R$",
            "casas": 0,
            "periodo": ano,
            "fontes": [pib, FONTE_POPULACAO],
            **comum,
            "categorias": ordem.index.tolist(),
            "series": {"PIB por habitante": [int(v) for v in ordem]},
        }

    comparacoes["maior-setor-metropoles"] = {
        "comparacao": "Maior setor dos municípios metropolitanos",
        "tipo": "linha",
        "unidade": "%",
        "casas": CASAS,
        "periodo": f"{ANO_INICIAL}-{ANO_REF}",
        "fontes": [pib, FONTE_METROPOLES],
        **comum,
        "categorias": metropoles.index.tolist(),
        "series": {
            setor: [round(float(v), CASAS) for v in metropoles[setor]]
            for setor in NOMES.values()
        },
    }
    return {"comparacoes": comparacoes}


def montar_municipios(mun):
    """Montar uma linha por município, com o maior setor e a composição de 2021."""
    maiores = mun.pivot(index="cod", columns="ano", values="maior")
    colunas = {f"maior_setor_{ano}": maiores[ano] for ano in ANOS_EVOLUCAO}

    atual = mun[mun["ano"] == ANO_REF].set_index("cod")
    identificacao = ["nome", "uf_sigla", "regiao"]
    partes = [f"part_{setor}" for setor in SETORES]
    tabela = atual[identificacao].assign(**colunas)
    tabela[partes] = atual[partes].round(CASAS)
    tabela["pib_per_capita"] = atual["pib_per_capita"].round().astype(int)
    return tabela.reset_index()


def conferir_comparacoes(dados):
    """Conferir campos, tamanhos e valores dos gráficos por categoria."""
    obrigatorios = {
        "comparacao", "tipo", "unidade", "casas", "periodo", "fontes", "atualizado",
        "categorias", "series",
    }
    for chave, item in dados["comparacoes"].items():
        faltam = obrigatorios - set(item)
        if faltam:
            raise ValueError(f"{chave}: faltam os campos {sorted(faltam)}")
        if any(len(s) != len(item["categorias"]) for s in item["series"].values()):
            raise ValueError(f"{chave}: há série com tamanho diferente das categorias")
        if item["unidade"] != "%":
            continue

        # Os quatro setores somam 100% em cada categoria, salvo o arredondamento
        somas = [sum(valores) for valores in zip(*item["series"].values())]
        if any(abs(soma - 100) > 0.05 * len(SETORES) + 1e-9 for soma in somas):
            raise ValueError(f"{chave}: há categoria que não soma 100%")


def gerar():
    """Ler os dados, conferir e gravar os arquivos do pacote e o zip."""
    mun, origem = ler(), ler_origem()
    dados, comparacoes = montar_dados(mun, origem), montar_comparacoes(mun, origem)
    conferir_formato(dados)
    conferir_comparacoes(comparacoes)

    ENTREGA_COMPOSICAO.mkdir(parents=True, exist_ok=True)
    for saida, conteudo in ((SAIDA_DADOS, dados), (SAIDA_COMPARACOES, comparacoes)):
        saida.write_text(em_json(conteudo), encoding="utf-8")
    montar_municipios(mun).to_csv(SAIDA_MUNICIPIOS, index=False)

    with zipfile.ZipFile(SAIDA_ZIP, "w", zipfile.ZIP_DEFLATED) as pacote:
        for arquivo in ARQUIVOS:
            pacote.write(arquivo, f"{ENTREGA_COMPOSICAO.name}/{arquivo.name}")
    print(f"Gerado: {SAIDA_ZIP}")


if __name__ == "__main__":
    gerar()
