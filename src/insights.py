"""Números dos insights sobre a composição do PIB dos municípios.

Lê só arquivos do repositório e não grava nada: mostra as tabelas que estão em
docs/insights.md. Os testes conferem se o documento bate com este cálculo.
"""
import pandas as pd

from src.config import RAIZ, SETORES, arquivo_final
from src.historico import SAIDA_MUNICIPIOS
from src.indicadores import n_para_participacao, setor_dominante
from src.territorio import REGIOES

ARQ_CONFERIR = RAIZ / "docs" / "conferir_antes_de_destacar.csv"
DOCUMENTO = RAIZ / "docs" / "insights.md"

NOMES = dict(zip(
    SETORES, ["Agropecuária", "Indústria", "Serviços", "Administração pública"],
))

# 2021 foi atípico: os retratos trazem também 2019, anterior à pandemia
ANOS_RETRATO = ["2019", "2021"]
ANOS_EVOLUCAO = ["2002", "2010", "2019", "2020", "2021"]

FAIXAS = {
    "Menos de 20 mil": 0,
    "20 mil a 100 mil": 20_000,
    "100 mil ou mais": 100_000,
}


def ler():
    """Ler o histórico e acrescentar o maior setor, o recorte e os suspeitos."""
    tipos = {"cod": str, "uf_cod": str, "ano": str, "aviso": str}
    mun = pd.read_csv(SAIDA_MUNICIPIOS, dtype=tipos)
    recortes = pd.read_csv(arquivo_final("recortes", "csv"), dtype={"cod": str})
    conferir = pd.read_csv(ARQ_CONFERIR, dtype=str)

    # Município com setor negativo fica sem maior setor
    mun["maior"] = setor_dominante(mun).map(NOMES)
    metropole = recortes.loc[recortes["em_metropole"], "cod"]
    mun["em_metropole"] = mun["cod"].isin(metropole)

    linhas = pd.MultiIndex.from_frame(mun[["cod", "ano"]])
    na_lista = linhas.isin(pd.MultiIndex.from_frame(conferir[["cod", "ano"]]))
    mun["suspeito"] = na_lista | mun["aviso"].notna()
    return mun


def percentual_por_setor(mun, grupo):
    """Calcular, em cada grupo, o % de municípios em que cada setor é o maior."""
    tabela = pd.crosstab(mun[grupo], mun["maior"], normalize="index") * 100
    return tabela.reindex(columns=NOMES.values(), fill_value=0.0)


def porte(mun):
    """1. Maior setor por tamanho da população."""
    limites = [*FAIXAS.values(), float("inf")]
    faixa = pd.cut(mun["populacao"], limites, labels=list(FAIXAS), right=False)
    partes = {
        ano: percentual_por_setor(mun.assign(faixa=faixa)[mun["ano"] == ano], "faixa")
        for ano in ANOS_RETRATO
    }
    tabela = pd.concat(partes).swaplevel().sort_index(level=0, sort_remaining=False)
    ordem = [(f, a) for f in FAIXAS for a in ANOS_RETRATO]
    tabela = tabela.loc[ordem]
    tabela.index = [f"{f}, {a}" for f, a in ordem]
    return tabela.rename_axis("População e ano")


def peso_economico(mun):
    """2. Municípios de cada maior setor e quanto somam do PIB do país."""
    colunas = {}
    for ano in ANOS_RETRATO:
        do_ano = mun[mun["ano"] == ano]
        colunas[f"Municípios, {ano}"] = (
            do_ano["maior"].value_counts(normalize=True) * 100
        )
        colunas[f"PIB, {ano}"] = (
            do_ano.groupby("maior")["pib"].sum() / do_ano["pib"].sum() * 100
        )
    return pd.DataFrame(colunas).loc[list(NOMES.values())].rename_axis("Maior setor")


def pib_por_habitante(mun):
    """3. PIB per capita mediano por maior setor, em reais de cada ano."""
    tabela = mun.groupby(["maior", "ano"])["pib_per_capita"].median().unstack()
    tabela = tabela.loc[list(NOMES.values()), ANOS_RETRATO]
    return tabela.round().astype(int).rename_axis("Maior setor").rename_axis(
        None, axis=1
    )


def concentracao_setorial(mun):
    """4. Quantos municípios geram metade de cada setor."""
    return pd.DataFrame({
        ano: {
            nome: n_para_participacao(mun.loc[mun["ano"] == ano, setor], 0.5)
            for setor, nome in NOMES.items()
        }
        for ano in ANOS_RETRATO
    }).rename_axis("Setor")


def estabilidade(mun):
    """5. Municípios em que o maior setor foi o mesmo em todos os anos."""
    # Só entram os que têm composição válida nos 20 anos
    por_municipio = mun.groupby("cod").agg(
        regiao=("regiao", "first"), anos=("maior", "count"), maiores=("maior", "nunique"),
    )
    completos = por_municipio[por_municipio["anos"] == mun["ano"].nunique()]
    mesmo = completos["maiores"].eq(1)

    tabela = pd.DataFrame({
        "Municípios comparáveis": mesmo.groupby(completos["regiao"]).size(),
        "Sempre o mesmo setor": mesmo.groupby(completos["regiao"]).mean() * 100,
    }).loc[REGIOES]
    tabela.loc["Brasil"] = [len(mesmo), mesmo.mean() * 100]
    return tabela.astype({"Municípios comparáveis": int}).rename_axis("Região")


def metropoles(mun):
    """6. Maior setor nos municípios metropolitanos (recorte de 2021)."""
    tabela = percentual_por_setor(mun[mun["em_metropole"]], "ano")
    return tabela.loc[ANOS_EVOLUCAO].T.rename_axis("Maior setor").rename_axis(
        None, axis=1
    )


def agropecuaria(mun):
    """7. % de municípios em que a agropecuária é o maior setor, por região."""
    validos = mun.dropna(subset="maior")
    agro = validos["maior"].eq(NOMES["vab_agro"]) * 100
    tabela = agro.groupby([validos["regiao"], validos["ano"]]).mean().unstack()
    tabela.loc["Brasil"] = agro.groupby(validos["ano"]).mean()
    return tabela.loc[[*REGIOES, "Brasil"], ANOS_EVOLUCAO].rename_axis(
        "Região"
    ).rename_axis(None, axis=1)


def concentracao_pib(mun):
    """8. Parte do PIB nos maiores municípios de cada ano."""
    return pd.DataFrame({
        ano: {
            f"{n} maiores": pib.nlargest(n).sum() / pib.sum() * 100 for n in (10, 100)
        }
        for ano, pib in mun.groupby("ano")["pib"] if ano in ANOS_EVOLUCAO
    }).rename_axis("Municípios")


INSIGHTS = {
    1: porte,
    2: peso_economico,
    3: pib_por_habitante,
    4: concentracao_setorial,
    5: estabilidade,
    6: metropoles,
    7: agropecuaria,
    8: concentracao_pib,
}


def sem_suspeitos(mun, numero):
    """Retirar os casos com aviso ou a conferir."""
    # A estabilidade usa os 20 anos: um ano suspeito retira o município inteiro
    if INSIGHTS[numero] is estabilidade:
        return mun[~mun["cod"].isin(mun.loc[mun["suspeito"], "cod"])]
    return mun[~mun["suspeito"]]


def em_markdown(tabela):
    """Escrever a tabela em markdown, com vírgula decimal e ponto de milhar."""
    def texto(valor):
        if isinstance(valor, float):
            return f"{valor:.1f}%".replace(".", ",")
        return f"{valor:,}".replace(",", ".")

    linhas = [[tabela.index.name, *tabela.columns]]
    for nome in tabela.index:
        # Ler por coluna, para não transformar os inteiros em decimais
        linhas.append([nome, *(texto(tabela[c].loc[nome].item()) for c in tabela)])
    cabecalho, *corpo = [f"| {' | '.join(linha)} |" for linha in linhas]
    return "\n".join([cabecalho, "|" + "---|" * len(linhas[0]), *corpo])


def main():
    """Mostrar as tabelas com todos os municípios e sem os suspeitos."""
    mun = ler()
    for numero, calcular in INSIGHTS.items():
        print(f"\n{calcular.__doc__}\n\n{em_markdown(calcular(mun))}")
        print("\nSem os casos suspeitos:\n")
        print(em_markdown(calcular(sem_suspeitos(mun, numero))))


if __name__ == "__main__":
    main()
