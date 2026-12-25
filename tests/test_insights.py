"""Testes dos insights: as contas e os números escritos em docs/insights.md."""
import re

import pandas as pd
import pytest

from src.insights import (
    ANOS_EVOLUCAO,
    ANOS_RETRATO,
    DOCUMENTO,
    INSIGHTS,
    agropecuaria,
    concentracao_pib,
    concentracao_setorial,
    em_markdown,
    estabilidade,
    ler,
    metropoles,
    peso_economico,
    pib_por_habitante,
    porte,
    sem_suspeitos,
)

AGRO, IND, SERV, ADM = "Agropecuária", "Indústria", "Serviços", "Administração pública"


@pytest.fixture(scope="module")
def mun():
    return ler()


@pytest.fixture(scope="module")
def texto():
    return DOCUMENTO.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def tabelas(mun):
    """Tabelas em markdown: com todos os municípios e sem os suspeitos."""
    return {
        n: (em_markdown(f(mun)), em_markdown(f(sem_suspeitos(mun, n))))
        for n, f in INSIGHTS.items()
    }


@pytest.fixture(scope="module", params=["todos", "sem suspeitos"])
def base(request, mun):
    """Devolver a função que escolhe os municípios de cada insight."""
    if request.param == "todos":
        return lambda numero: mun
    return lambda numero: sem_suspeitos(mun, numero)


def secao(texto, numero):
    """Recortar o trecho de um insight no documento."""
    return re.split(r"\n##+ ", texto.split(f"\n### {numero}. ")[1])[0]


# --- Leitura ----------------------------------------------------------
def test_ler_nao_muda_o_historico(mun):
    assert len(mun) == 111_326
    assert mun["em_metropole"].sum() > 0
    # Só as 43 linhas com setor negativo ficam sem maior setor
    assert mun["maior"].isna().sum() == 43
    assert mun.loc[mun["maior"].isna(), "vab_negativo"].all()


def test_suspeitos_incluem_os_avisos_e_a_lista(mun):
    assert mun.loc[mun["aviso"].notna(), "suspeito"].all()
    assert mun["suspeito"].sum() > mun["aviso"].notna().sum()


def test_estabilidade_retira_o_municipio_inteiro():
    dados = pd.DataFrame({"cod": ["1", "1", "2"], "suspeito": [True, False, False]})
    assert sem_suspeitos(dados, 5)["cod"].tolist() == ["2"]
    assert sem_suspeitos(dados, 1)["cod"].tolist() == ["1", "2"]


# --- Contas com valores conhecidos ------------------------------------
def test_porte_separa_as_faixas_no_limite():
    dados = pd.DataFrame({
        "ano": ANOS_RETRATO * 4,
        "populacao": [19_999] * 2 + [20_000] * 2 + [99_999] * 2 + [100_000] * 2,
        "maior": [ADM] * 2 + [AGRO] * 2 + [SERV] * 2 + [IND] * 2,
    })
    tabela = porte(dados)
    assert tabela.loc["Menos de 20 mil, 2021", ADM] == 100
    assert tabela.loc["20 mil a 100 mil, 2021", [AGRO, SERV]].tolist() == [50, 50]
    assert tabela.loc["100 mil ou mais, 2019", IND] == 100


def test_estabilidade_ignora_municipio_incompleto():
    regioes = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
    linhas = [(str(i), r, a, SERV) for i, r in enumerate(regioes) for a in "12"]
    # Um município muda de setor e outro tem um ano sem composição
    linhas += [("8", "Sul", "1", AGRO), ("8", "Sul", "2", SERV)]
    linhas += [("9", "Sul", "1", SERV), ("9", "Sul", "2", None)]
    tabela = estabilidade(pd.DataFrame(linhas, columns=["cod", "regiao", "ano", "maior"]))
    assert tabela.loc["Sul"].tolist() == [2, 50]
    assert tabela.loc["Brasil", "Municípios comparáveis"] == 6


def test_em_markdown_usa_formato_brasileiro():
    tabela = pd.DataFrame({"n": [1234], "p": [5.25]}, index=["x"]).rename_axis("Nome")
    assert em_markdown(tabela) == "| Nome | n | p |\n|---|---|---|\n| x | 1.234 | 5,2% |"


# --- Achados, com todos os municípios e sem os suspeitos --------------
def test_1_servicos_nas_grandes_e_publica_com_agro_nas_pequenas(base):
    tabela = porte(base(1))
    for ano in ANOS_RETRATO:
        assert tabela.loc[f"100 mil ou mais, {ano}", SERV] > 80
        assert 65 < tabela.loc[f"Menos de 20 mil, {ano}", [AGRO, ADM]].sum() < 75


def test_2_publica_lidera_em_muitos_municipios_com_pouco_pib(base):
    tabela = peso_economico(base(2))
    for ano in ANOS_RETRATO:
        assert tabela[f"Municípios, {ano}"].idxmax() == ADM
        assert tabela.loc[ADM, f"PIB, {ano}"] < 5
        assert tabela[f"Municípios, {ano}"].sum() == pytest.approx(100)


def test_3_ordem_do_pib_por_habitante(base):
    tabela = pib_por_habitante(base(3))
    for ano in ANOS_RETRATO:
        assert tabela[ano].sort_values().index.tolist() == [ADM, SERV, AGRO, IND]
        assert 4.5 < tabela.loc[IND, ano] / tabela.loc[ADM, ano] < 5


def test_4_servicos_sao_o_setor_mais_concentrado(base):
    tabela = concentracao_setorial(base(4))
    assert (tabela.idxmin() == SERV).all()
    assert (tabela.idxmax() == AGRO).all()


def test_5_quase_metade_nunca_mudou(base):
    tabela = estabilidade(base(5))["Sempre o mesmo setor"]
    assert 47 < tabela["Brasil"] < 51
    assert tabela.idxmax() == "Nordeste"


def test_6_metropoles_trocaram_industria_por_servicos(base):
    tabela = metropoles(base(6))
    assert tabela.loc[IND, "2019"] < tabela.loc[IND, "2002"] - 10
    assert tabela.loc[SERV, "2019"] > tabela.loc[SERV, "2002"] + 20
    # Parte do movimento se inverte, sem voltar ao ponto de partida
    assert tabela.loc[IND, "2019"] < tabela.loc[IND, "2021"] < tabela.loc[IND, "2002"]
    assert tabela.loc[SERV, "2002"] < tabela.loc[SERV, "2021"] < tabela.loc[SERV, "2019"]


def test_7_agropecuaria_cai_ate_2019_e_volta_a_subir(base):
    tabela = agropecuaria(base(7))
    assert (tabela["2019"] < tabela["2002"]).all()
    assert (tabela["2019"] < tabela["2021"]).all()


def test_8_pib_menos_concentrado(base):
    tabela = concentracao_pib(base(8))
    assert (tabela["2002"] > tabela["2019"]).all()
    assert (tabela["2019"] > tabela["2021"]).all()
    assert tabela.loc["100 maiores"].min() > 50


# --- Documento --------------------------------------------------------
@pytest.mark.parametrize("numero", INSIGHTS)
def test_documento_traz_a_tabela_atual(numero, texto, tabelas):
    assert tabelas[numero][0] in secao(texto, numero)


@pytest.mark.parametrize("numero", INSIGHTS)
def test_numeros_do_texto_estao_nas_tabelas(numero, texto, tabelas):
    todos, sem = tabelas[numero]
    frases = secao(texto, numero).replace(todos, "")
    # Conferir os percentuais com decimal e os valores com ponto de milhar
    numeros = re.findall(r"\d+,\d%|\d+\.\d{3}", frases)
    faltam = [n for n in numeros if n not in todos and n not in sem]
    assert not faltam


def test_municipios_citados_no_insight_4(texto, mun):
    trecho = secao(texto, 4)
    todos = concentracao_setorial(mun)["2021"]
    sem = concentracao_setorial(sem_suspeitos(mun, 4))["2021"]
    assert f"{todos[SERV]} municípios" in trecho and f"eram {todos[AGRO]}." in trecho
    assert f"{sem[SERV]} municípios nos serviços e {sem[AGRO]}" in trecho


def test_anos_de_evolucao_cobrem_o_periodo():
    assert (ANOS_EVOLUCAO[0], ANOS_EVOLUCAO[-1]) == ("2002", "2021")
