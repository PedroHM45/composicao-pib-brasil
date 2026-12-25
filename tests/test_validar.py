"""Testes da validação dos dados integrados no pipeline."""
import logging

import pandas as pd
import pytest

from src import pipeline
from src.config import SETORES, TOLERANCIA_CONTABIL
from src.pipeline import validar
from src.tratamento import integrar


@pytest.fixture(autouse=True)
def tres_municipios(monkeypatch):
    """Reduzir a quantidade esperada ao tamanho da base de teste."""
    monkeypatch.setattr(pipeline, "N_MUNICIPIOS", 3)


def base(**trocas):
    """Montar a base integrada (dois municípios de SP e um de RO)."""
    pib = pd.DataFrame(
        {
            "cod": ["3550308", "3509502", "1100015"],
            "nome": ["São Paulo - SP", "Campinas - SP", "Alta Floresta D'Oeste - RO"],
            "ano": "2021",
            "vab_agro": [0.0, 1_000.0, 3_000.0],
            "vab_industria": [20_000.0, 4_000.0, 1_000.0],
            "vab_servicos": [60_000.0, 9_000.0, 2_000.0],
            "vab_adm_publica": [10_000.0, 2_000.0, 2_000.0],
            "vab_total": [90_000.0, 16_000.0, 8_000.0],
            "impostos": [10_000.0, 4_000.0, 1_000.0],
            "pib": [100_000.0, 20_000.0, 9_000.0],
        }
    ).assign(**trocas)
    pop = pd.DataFrame({"cod": pib["cod"], "populacao": [1000.0, 500.0, 100.0]})
    return integrar(pib, pop)


def estados(sp=120_000.0, ro=9_000.0):
    """Montar o PIB dos estados, como vem do SIDRA."""
    return pd.DataFrame({"cod": ["35", "11"], "pib": [sp, ro]})


def test_validar_aceita_base_consistente(caplog):
    with caplog.at_level(logging.INFO, logger="src.pipeline"):
        validar(base(), estados())
    assert caplog.text.count("ok:") == 3


def test_validar_recusa_quantidade_de_municipios():
    with pytest.raises(ValueError, match="Municípios: 2"):
        validar(base().iloc[:2], estados())


@pytest.mark.parametrize("coluna", ["populacao", "impostos", "uf_sigla"])
def test_validar_recusa_valor_ausente(coluna):
    mun = base()
    mun.loc[0, coluna] = None
    with pytest.raises(ValueError, match="valores ausentes"):
        validar(mun, estados())


def test_validar_recusa_participacao_ausente_sem_vab_negativo():
    mun = base()
    mun.loc[0, "part_vab_agro"] = None
    with pytest.raises(ValueError, match="sem VAB negativo"):
        validar(mun, estados())


def test_validar_aceita_vab_negativo_com_aviso(caplog):
    # Setor negativo com a soma correta: o município fica sem participações
    mun = base(vab_industria=[20_000.0, 4_000.0, -500.0],
               vab_servicos=[60_000.0, 9_000.0, 3_500.0])
    assert mun.loc[2, [f"part_{s}" for s in SETORES]].isna().all()
    validar(mun, estados())
    assert "Alta Floresta D'Oeste - RO" in caplog.text


# Cada caso desloca um valor e quebra uma única conta
CASOS = [
    pytest.param("vab_agro", "setores x VAB", id="setores"),
    pytest.param("impostos", "VAB + impostos x PIB", id="impostos"),
]


@pytest.mark.parametrize("coluna, teste", CASOS)
@pytest.mark.parametrize("sinal", [1, -1])
def test_validar_recusa_diferenca_acima_da_tolerancia(coluna, teste, sinal):
    mun = base()
    mun.loc[1, coluna] += sinal * (TOLERANCIA_CONTABIL + 1)
    with pytest.raises(ValueError) as erro:
        validar(mun, estados())
    assert teste in str(erro.value)


@pytest.mark.parametrize("coluna, teste", CASOS)
def test_validar_aceita_diferenca_igual_a_tolerancia(coluna, teste):
    mun = base()
    mun.loc[1, coluna] += TOLERANCIA_CONTABIL
    validar(mun, estados())


@pytest.mark.parametrize(
    "uf_sidra, codigos",
    [
        pytest.param(estados().iloc[:1], "11", id="falta um"),
        pytest.param(estados().iloc[:0], "11', '35", id="faltam todos"),
        pytest.param(estados(ro=float("nan")), "11", id="PIB vazio"),
        pytest.param(
            pd.concat([estados(), pd.DataFrame({"cod": ["33"], "pib": [1.0]})]),
            "33", id="sobra um",
        ),
    ],
)
def test_validar_recusa_estados_que_nao_coincidem(uf_sidra, codigos):
    # Sem esta conferência, o pandas ignoraria os vazios na diferença máxima
    with pytest.raises(ValueError) as erro:
        validar(base(), uf_sidra)
    assert f"['{codigos}']" in str(erro.value)


def test_validar_compara_municipios_com_estados():
    validar(base(), estados(sp=120_000.0 + TOLERANCIA_CONTABIL))
    with pytest.raises(ValueError, match="municípios x estados"):
        validar(base(), estados(sp=120_000.0 + TOLERANCIA_CONTABIL + 1))
