"""Testes dos indicadores de concentração e especialização."""
import numpy as np
import pandas as pd
import pytest

from src.config import (
    QUADRANTE_CONC_ALTA,
    QUADRANTE_CONC_BAIXA,
    QUADRANTE_DIV_ALTA,
    QUADRANTE_DIV_BAIXA,
    SETORES,
)
from src.indicadores import (
    classificar_quadrante,
    composicao_nacional,
    correlacao_renda,
    curva_lorenz,
    gini,
    hhi,
    n_para_participacao,
    participacoes,
    quociente_locacional,
    setor_dominante,
)


def setores(*linhas):
    """Montar DataFrame com os 4 setores a partir de listas."""
    return pd.DataFrame(list(linhas), columns=SETORES, dtype=float)


# --- Gini -------------------------------------------------------------
def test_gini_igualdade_perfeita():
    # Valores iguais não geram desigualdade
    assert gini([5, 5, 5, 5]) == pytest.approx(0)


def test_gini_concentracao_maxima():
    # Um só território com tudo: Gini = (n - 1) / n
    assert gini([0] * 9 + [10]) == pytest.approx(0.9)


def test_gini_ignora_ordem():
    # A ordem de entrada não altera o resultado
    assert gini([1, 2, 3, 10]) == pytest.approx(gini([10, 3, 1, 2]))


# --- Lorenz e número de territórios -----------------------------------
def test_lorenz_igualdade_coincide_com_diagonal():
    x, y = curva_lorenz([1, 1, 1, 1])
    assert np.allclose(x, y)


def test_lorenz_concentracao_maxima_fica_em_zero_ate_o_fim():
    x, y = curva_lorenz([0, 0, 0, 10])
    assert np.allclose(y[:-1], 0)
    assert y[-1] == pytest.approx(100)


def test_lorenz_comeca_em_zero_e_termina_em_cem():
    x, y = curva_lorenz([5, 1, 3])
    assert (x[0], y[0]) == (0, 0)
    assert x[-1] == pytest.approx(100)
    assert y[-1] == pytest.approx(100)
    assert len(x) == len(y) == 4


def test_lorenz_ignora_ordem_da_entrada():
    a = curva_lorenz([5, 1, 3])
    b = curva_lorenz([1, 3, 5])
    assert np.allclose(a[0], b[0])
    assert np.allclose(a[1], b[1])


def test_n_para_participacao_conta_os_maiores():
    valores = [50, 30, 20]
    assert n_para_participacao(valores, 0.5) == 1
    assert n_para_participacao(valores, 0.51) == 2
    assert n_para_participacao(valores, 0.8) == 2
    assert n_para_participacao(valores, 1.0) == 3


def test_n_para_participacao_ignora_ordem_da_entrada():
    assert n_para_participacao([20, 50, 30], 0.8) == 2


# --- Participações ----------------------------------------------------
def test_participacoes_somam_um():
    df = setores([10, 20, 30, 40], [1, 1, 1, 1])
    assert np.allclose(participacoes(df).sum(axis=1), 1)


def test_participacoes_anula_setor_negativo():
    # Setor negativo invalida a linha inteira
    df = setores([10, 20, 30, 40], [10, -5, 30, 40])
    part = participacoes(df)
    assert part.iloc[0].notna().all()
    assert part.iloc[1].isna().all()


# --- Setor dominante --------------------------------------------------
def test_setor_dominante_e_o_de_maior_peso():
    df = setores([70, 10, 10, 10], [10, 70, 10, 10], [10, 10, 10, 70])
    assert setor_dominante(df).tolist() == ["vab_agro", "vab_industria", "vab_adm_publica"]


def test_setor_dominante_vazio_com_setor_negativo():
    # O índice original é mantido, com vazio onde não há composição
    df = setores([10, -5, 30, 40], [10, 20, 60, 10])
    df.index = [7, 3]
    dom = setor_dominante(df)
    assert dom.index.tolist() == [7, 3]
    assert dom.isna().tolist() == [True, False]
    assert dom.loc[3] == "vab_servicos"


# --- HHI --------------------------------------------------------------
def test_hhi_um_setor_vale_um():
    assert hhi(setores([100, 0, 0, 0])).iloc[0] == pytest.approx(1)


def test_hhi_setores_iguais_vale_zero():
    assert hhi(setores([25, 25, 25, 25])).iloc[0] == pytest.approx(0)


def test_hhi_sem_normalizar_tem_piso():
    # Sem normalizar, o piso é 1 / n = 0,25
    assert hhi(setores([25, 25, 25, 25]), normalizar=False).iloc[0] == pytest.approx(0.25)


def test_hhi_negativo_fica_vazio():
    # Território com setor negativo não recebe HHI
    assert np.isnan(hhi(setores([10, -5, 30, 40])).iloc[0])


def test_hhi_fica_entre_zero_e_um():
    rng = np.random.default_rng(0)
    df = pd.DataFrame(rng.random((200, 4)), columns=SETORES)
    h = hhi(df)
    assert h.min() >= 0 and h.max() <= 1


# --- Composição e QL --------------------------------------------------
def test_composicao_nacional_soma_um():
    df = setores([10, 20, 30, 40], [5, 5, 5, 5])
    assert composicao_nacional(df).sum() == pytest.approx(1)


def test_ql_do_proprio_pais_vale_um():
    # Território idêntico ao país tem QL = 1 em todos os setores
    df = setores([10, 20, 30, 40], [30, 20, 10, 0])
    ref = composicao_nacional(df)
    pais = df.sum().to_frame().T
    assert np.allclose(quociente_locacional(pais, ref).iloc[0], 1)


def test_ql_maximo_e_o_inverso_da_participacao_nacional():
    # Território 100% agro: QL agro = 1 / participação nacional do agro
    df = setores([100, 0, 0, 0], [0, 100, 100, 100])
    ref = composicao_nacional(df)
    ql = quociente_locacional(df, ref)
    assert ql.loc[0, "vab_agro"] == pytest.approx(1 / ref["vab_agro"])


def test_composicao_nacional_pondera_pelo_valor():
    # O município grande domina: 90 / 110, e não a média simples de 50%
    df = setores([90, 0, 10, 0], [0, 0, 10, 0])
    assert composicao_nacional(df)["vab_agro"] == pytest.approx(90 / 110)


# --- Correlação com a renda -------------------------------------------
def test_correlacao_renda_usa_a_ordem():
    # Relação decrescente e não linear: Spearman = -1
    df = pd.DataFrame({"peso": [10, 20, 30, 40], "pib_per_capita": [9000, 500, 40, 3]})
    assert correlacao_renda(df, "peso") == pytest.approx(-1)


def test_correlacao_renda_ignora_vazio_e_renda_nao_positiva():
    df = pd.DataFrame(
        {
            "peso": [10, 20, 30, np.nan, 0],
            "pib_per_capita": [300, 200, 100, 999, -5],
        }
    )
    assert correlacao_renda(df, "peso") == pytest.approx(-1)


# --- Quadrantes -------------------------------------------------------
def test_quadrantes_cobrem_as_quatro_combinacoes():
    df = pd.DataFrame(
        {
            "hhi": [0.1, 0.1, 0.9, 0.9],
            "pib_per_capita": [10, 100, 10, 100],
        }
    )
    q = classificar_quadrante(df)
    assert q.tolist() == [
        QUADRANTE_DIV_BAIXA,
        QUADRANTE_DIV_ALTA,
        QUADRANTE_CONC_BAIXA,
        QUADRANTE_CONC_ALTA,
    ]


def test_quadrante_vazio_sem_hhi():
    df = pd.DataFrame({"hhi": [0.1, np.nan, 0.9], "pib_per_capita": [10, 50, 100]})
    q = classificar_quadrante(df)
    assert q.isna().tolist() == [False, True, False]
