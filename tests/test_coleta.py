"""Testes da coleta no SIDRA (respostas simuladas, sem internet)."""
import pandas as pd
import pytest

from src import coleta
from src.coleta import (
    NIVEL_MUNICIPIO,
    NIVEL_UF,
    TABELA,
    TABELA_POP,
    VAR_POP,
    VARIAVEIS,
    baixar_pib,
    baixar_populacao,
)

# A primeira linha do SIDRA descreve as colunas e deve ser descartada
CABECALHO = {
    "V": "Valor", "D1C": "Município (Código)", "D1N": "Município",
    "D2C": "Ano (Código)", "D3C": "Variável (Código)",
}


def linha(cod, var, valor, nome="Teste - SP"):
    """Montar uma linha no formato do SIDRA (tudo em texto)."""
    return {"V": valor, "D1C": cod, "D1N": nome, "D2C": "2021", "D3C": var}


def linhas_pib(cod, **trocas):
    """Montar as linhas de todas as variáveis do PIB de um território."""
    return [linha(cod, var, trocas.get(nome, "100")) for var, nome in VARIAVEIS.items()]


@pytest.fixture
def sidra(monkeypatch):
    """Trocar a consulta ao SIDRA por linhas fixas e guardar os parâmetros."""
    chamadas = []

    def preparar(linhas):
        def get_table(**parametros):
            chamadas.append(parametros)
            return pd.DataFrame([CABECALHO, *linhas])

        monkeypatch.setattr(coleta.sidrapy, "get_table", get_table)
        return chamadas

    return preparar


# --- PIB --------------------------------------------------------------
def test_baixar_pib_devolve_uma_linha_por_territorio(sidra):
    sidra(linhas_pib("3550308", pib="900") + linhas_pib("3509502", pib="50"))
    df = baixar_pib(NIVEL_MUNICIPIO).set_index("cod")
    assert set(df.columns) == {"nome", "ano", *VARIAVEIS.values()}
    assert df["pib"].to_dict() == {"3550308": 900, "3509502": 50}


def test_baixar_pib_associa_cada_codigo_a_sua_coluna(sidra):
    # Códigos da tabela 5938, escritos aqui para travar o mapeamento
    codigos = {
        "37": "pib", "498": "vab_total", "513": "vab_agro", "517": "vab_industria",
        "6575": "vab_servicos", "525": "vab_adm_publica", "543": "impostos",
    }
    sidra([linha("3550308", codigo, codigo) for codigo in codigos])
    r = baixar_pib(NIVEL_MUNICIPIO).iloc[0]
    assert {str(r[coluna]): coluna for coluna in codigos.values()} == codigos


def test_baixar_pib_consulta_tabela_nivel_e_variaveis(sidra):
    chamadas = sidra(linhas_pib("35"))
    baixar_pib(NIVEL_UF, periodo="2020")
    assert chamadas == [{
        "table_code": TABELA, "territorial_level": NIVEL_UF,
        "ibge_territorial_code": "all", "variable": ",".join(VARIAVEIS),
        "period": "2020",
    }]


def test_baixar_pib_converte_simbolos(sidra, caplog):
    # "-" é zero absoluto; "..", "..." e "X" são valores indisponíveis
    sidra(linhas_pib(
        "3550308", vab_agro="-", vab_industria="..", vab_servicos="...", impostos="X",
    ))
    r = baixar_pib(NIVEL_MUNICIPIO).iloc[0]
    assert r["vab_agro"] == 0
    assert r[["vab_industria", "vab_servicos", "impostos"]].isna().all()
    assert "3 valores ausentes" in caplog.text


def test_baixar_pib_mantem_valor_negativo(sidra, caplog):
    # O VAB negativo é válido (caso de Cachoeira Dourada) e não gera aviso
    sidra(linhas_pib("5204706", vab_industria="-250"))
    assert baixar_pib(NIVEL_MUNICIPIO)["vab_industria"].iloc[0] == -250
    assert caplog.text == ""


def test_baixar_pib_recusa_texto_inesperado(sidra):
    sidra(linhas_pib("3550308", pib="erro"))
    with pytest.raises(ValueError):
        baixar_pib(NIVEL_MUNICIPIO)


def test_baixar_pib_recusa_variavel_desconhecida(sidra):
    sidra(linhas_pib("3550308") + [linha("3550308", "999", "1")])
    with pytest.raises(ValueError, match="variável desconhecida"):
        baixar_pib(NIVEL_MUNICIPIO)


def test_baixar_pib_recusa_codigo_de_outro_nivel(sidra):
    # Código de estado (2 dígitos) em consulta de municípios (7 dígitos)
    sidra(linhas_pib("35"))
    with pytest.raises(ValueError, match="Códigos fora do formato"):
        baixar_pib(NIVEL_MUNICIPIO)


# --- População --------------------------------------------------------
def test_baixar_populacao_devolve_codigo_e_valor(sidra):
    chamadas = sidra([
        linha("3550308", VAR_POP, "12396372"), linha("3509502", VAR_POP, "..."),
    ])
    df = baixar_populacao(NIVEL_MUNICIPIO)
    assert df.columns.tolist() == ["cod", "populacao"]
    assert df["cod"].tolist() == ["3550308", "3509502"]
    assert df["populacao"].iloc[0] == 12396372
    assert pd.isna(df["populacao"].iloc[1])
    assert chamadas[0]["table_code"] == TABELA_POP
    assert chamadas[0]["variable"] == VAR_POP


def test_baixar_populacao_recusa_codigo_de_outro_nivel(sidra):
    sidra([linha("35", VAR_POP, "1")])
    with pytest.raises(ValueError, match="Códigos fora do formato"):
        baixar_populacao(NIVEL_MUNICIPIO)
