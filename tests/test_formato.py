"""Testes da formatação brasileira de números e rótulos."""
import pytest

from app.formato import br, pct, reais, reais_mil, rotulos_faixas


def test_br_troca_virgula_e_ponto():
    assert br(1234567.891, 2) == "1.234.567,89"
    assert br(5570, 0) == "5.570"


def test_pct_e_reais():
    assert pct(34.04) == "34,0%"
    assert reais(21556.26) == "R$ 21.556"


@pytest.mark.parametrize(
    "valor_mil, esperado",
    [
        (9_012_142_000, "R$ 9,0 tri"),
        (828_980_608, "R$ 829,0 bi"),
        (734_467, "R$ 734,5 mi"),
        (900, "R$ 900.000"),
    ],
)
def test_reais_mil_escolhe_a_escala(valor_mil, esperado):
    # A entrada vem em mil reais, como nos dados do IBGE
    assert reais_mil(valor_mil) == esperado


def test_rotulos_faixas_um_por_intervalo():
    assert rotulos_faixas([0, 15, 30, 45, 60, 101]) == [
        "Menos de 15%", "15% a 30%", "30% a 45%", "45% a 60%", "60% ou mais",
    ]
