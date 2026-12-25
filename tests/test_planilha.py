"""Testes da planilha de exploração: tabelas, dicionário, textos e gravação."""
import openpyxl
import pandas as pd
import pytest

from src.config import SETORES, SOMAVEIS, arquivo_final
from src.planilha import (
    ABAS,
    DICIONARIO,
    NOMES_SETORES,
    PARTES,
    QLS,
    gravar,
    montar_dicionario,
    montar_leia_me,
    montar_tabelas,
)
from src.serie import ler_origem


@pytest.fixture(scope="module")
def tabelas():
    return montar_tabelas()


@pytest.fixture(scope="module")
def leia_me(tabelas):
    return montar_leia_me(tabelas, ler_origem())


@pytest.fixture(scope="module")
def livro(tmp_path_factory):
    """Gravar uma planilha pequena e abrir de novo."""
    dados = pd.DataFrame({
        "cod": ["0012345", "3550308"], "nome": ["=Teste", "São Paulo - SP"],
        "ano": [2020, 2021], "pib": [1234567, 10], "hhi": [None, 0.5],
    })
    vazia = pd.DataFrame({"cod": ["1"], "lei": pd.Series([None], dtype=object)})
    destino = tmp_path_factory.mktemp("planilha") / "nova" / "teste.xlsx"
    textos = [("titulo", "Título"), ("texto", ""), ("dados", "Descrição da aba")]
    gravar({"dados": dados, "vazia": vazia}, textos, destino)
    return openpyxl.load_workbook(destino)


# --- Tabelas ----------------------------------------------------------
def test_abas_na_ordem_e_com_dicionario_no_fim(tabelas):
    assert list(tabelas) == [*ABAS, "dicionario"]


def test_municipios_2021_iguais_a_base(tabelas):
    base = pd.read_csv(arquivo_final("pib_municipios", "csv"), dtype={"cod": str})
    atual = tabelas["municipios_2021"].set_index("cod")[SOMAVEIS]
    pd.testing.assert_frame_equal(
        atual, base.set_index("cod")[SOMAVEIS], check_dtype=False
    )


def test_ultimo_ano_do_historico_igual_a_aba_de_2021(tabelas):
    colunas = ["nome", *SOMAVEIS, "pib_per_capita", *PARTES, "setor_dominante", "hhi"]
    hist = tabelas["municipios_2002_2021"]
    pd.testing.assert_frame_equal(
        hist[hist["ano"] == 2021].set_index("cod")[colunas].sort_index(),
        tabelas["municipios_2021"].set_index("cod")[colunas].sort_index(),
        check_dtype=False,
    )


def test_uma_linha_por_territorio(tabelas):
    chaves = {
        "municipios_2002_2021": ["cod", "ano"], "municipios_2021": ["cod"],
        "estados_2021": ["uf_cod"], "regioes_2021": ["regiao"],
        "serie_2002_2021": ["nivel", "nome", "ano"],
    }
    for aba, chave in chaves.items():
        assert not tabelas[aba].duplicated(chave).any(), aba


def test_estados_e_regioes_somam_os_municipios(tabelas):
    mun = tabelas["municipios_2021"]
    for aba in ("estados_2021", "regioes_2021"):
        df = tabelas[aba]
        assert df["qtd_municipios"].sum() == len(mun)
        assert df["area_km2"].sum() == pytest.approx(mun["area_km2"].sum(), abs=0.1)
        assert df["populacao"].sum() == mun["populacao"].sum()


def test_indicadores_vazios_so_com_setor_negativo(tabelas):
    indicadores = [*PARTES, "setor_dominante", "hhi"]
    hist = tabelas["municipios_2002_2021"]
    negativo = (hist[SETORES] < 0).any(axis=1)
    for coluna in indicadores:
        assert hist[coluna].isna().equals(negativo), coluna

    mun = tabelas["municipios_2021"]
    assert mun[QLS].isna().any(axis=1).equals(mun["vab_negativo"] == "Sim")


def test_aviso_so_na_aba_de_municipios_por_ano(tabelas):
    assert [aba for aba, df in tabelas.items() if "aviso" in df] == [
        "municipios_2002_2021"
    ]
    avisos = tabelas["municipios_2002_2021"].dropna(subset="aviso")
    assert len(avisos) == 192
    assert avisos.groupby("ano").size().to_dict() == {
        2008: 1, 2010: 13, 2011: 16, 2012: 98, 2013: 21,
        2015: 27, 2016: 10, 2017: 1, 2018: 4, 2019: 1,
    }


def test_setor_dominante_e_o_de_maior_percentual(tabelas):
    df = tabelas["estados_2021"]
    esperado = df[PARTES].idxmax(axis=1).str.removeprefix("part_").map(NOMES_SETORES)
    assert df["setor_dominante"].tolist() == esperado.tolist()


def test_coordenadas_dentro_do_brasil(tabelas):
    mun = tabelas["municipios_2021"]
    assert mun["latitude"].between(-34, 6).all()
    assert mun["longitude"].between(-74, -28).all()


def test_metropolitanas_aparecem_na_aba_de_municipios(tabelas):
    mun = tabelas["municipios_2021"]
    com_regiao = set(mun.loc[mun["regioes_metropolitanas"].notna(), "cod"])
    assert com_regiao == set(tabelas["regioes_metropolitanas"]["cod"])


# --- Dicionário e textos ----------------------------------------------
def test_dicionario_nao_tem_descricao_sobrando(tabelas):
    usadas = {c for aba in ABAS for c in tabelas[aba]}
    assert usadas == set(DICIONARIO)


def test_dicionario_recusa_coluna_sem_descricao():
    with pytest.raises(ValueError, match="coluna_nova"):
        montar_dicionario({"aba": pd.DataFrame({"cod": ["1"], "coluna_nova": [1]})})


def test_dicionario_explica_a_populacao_de_varios_anos(tabelas):
    dic = tabelas["dicionario"].set_index(["aba", "coluna"])["descricao"]
    assert "Contagem" in dic["municipios_2002_2021", "populacao"]
    assert "2021" in dic["municipios_2021", "populacao"]


def test_leia_me_traz_links_e_numeros_dos_dados(leia_me):
    tipos = [tipo for tipo, _ in leia_me]
    textos = " ".join(texto for _, texto in leia_me)
    assert set(ABAS) | {"dicionario"} <= set(tipos)
    assert "(111.326 linhas)" in textos
    assert "5.560 municípios em 2002 e 5.570 em 2021" in textos
    assert "43 linhas de 34 municípios, 31 delas em 2012" in textos
    assert "A coluna aviso marca 192 linhas" in textos


# --- Gravação ---------------------------------------------------------
def test_gravar_cria_as_abas_como_tabelas(livro):
    assert livro.sheetnames == ["leia_me", "dados", "vazia"]
    assert livro["dados"].tables["tb_dados"].ref == "A1:E3"
    assert livro["dados"].freeze_panes == "A2"


def test_gravar_mantem_codigos_textos_e_vazios(livro):
    linhas = list(livro["dados"].iter_rows(min_row=2, values_only=True))
    # O zero à esquerda fica, e o texto com "=" não vira fórmula
    assert linhas[0] == ("0012345", "=Teste", 2020, 1234567, None)
    assert linhas[1] == ("3550308", "São Paulo - SP", 2021, 10, 0.5)
    assert livro["dados"]["B2"].data_type == "s"


def test_gravar_usa_o_formato_de_cada_coluna(livro):
    aba = livro["dados"]
    assert aba["C3"].number_format == "0"
    assert aba["D3"].number_format == "#,##0"
    assert aba["E3"].number_format == "0.000"
    assert aba["A3"].font.name == "Arial"


def test_leia_me_leva_a_cada_aba(livro):
    link = livro["leia_me"]["A3"].hyperlink
    assert link.location == "'dados'!A1"
    assert livro["leia_me"]["B3"].value == "Descrição da aba"
