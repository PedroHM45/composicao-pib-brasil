"""Testes dos recortes: MATOPIBA, Semiárido e metrópoles."""
import pandas as pd
import pytest

from src.recortes import LIMITE_METROPOLE, metropoles, montar_recortes


def municipios():
    """Montar cinco municípios: A e B, somados, passam do limite."""
    return pd.DataFrame(
        {
            "cod": ["A", "B", "C", "D", "E"],
            "populacao": [900_000, 200_000, 1_000_000, 5_000, 5_000],
        }
    )


def planilha_rm(*linhas):
    """Montar a planilha metropolitana: (código do recorte, nome, município)."""
    return pd.DataFrame(
        linhas, columns=["COD_RECMETROPOL", "NOME_RECMETROPOL", "COD_MUN"]
    )


def lista(*codigos):
    """Montar a planilha de um recorte simples."""
    return pd.DataFrame({"CD_MUN": list(codigos)}, dtype=str)


RM = planilha_rm(
    ("001", "Recorte Metropolitano de Grande", "A"),
    ("001", "Recorte Metropolitano de Grande", "B"),
    ("002", "Recorte Metropolitano de Limite", "C"),
)


# --- Metrópoles -------------------------------------------------------
def test_metropole_soma_a_populacao_do_recorte():
    # A e B só passam do limite juntos
    out = metropoles(RM, municipios())
    assert out["cod"].tolist() == ["A", "B"]


def test_metropole_exige_mais_que_o_limite():
    # C tem exatamente o limite e fica fora
    assert municipios().set_index("cod").loc["C", "populacao"] == LIMITE_METROPOLE
    assert "C" not in metropoles(RM, municipios())["cod"].tolist()


def test_metropole_nao_conta_municipio_repetido():
    # A planilha do IBGE repete municípios no mesmo recorte
    rm = planilha_rm(("001", "Recorte Metropolitano de X", "A"),
                     ("001", "Recorte Metropolitano de X", "A"))
    assert metropoles(rm, municipios()).empty


@pytest.mark.parametrize(
    "nome, esperado",
    [
        ("Recorte Metropolitano de São Paulo", "São Paulo"),
        ("Recorte Metropolitano do Rio de Janeiro", "Rio de Janeiro"),
        ("Recorte Metropolitano da Baixada Santista", "Baixada Santista"),
    ],
)
def test_metropole_simplifica_o_nome(nome, esperado):
    rm = planilha_rm(("001", nome, "A"), ("001", nome, "B"))
    assert set(metropoles(rm, municipios())["metropole"]) == {esperado}


def test_metropole_reune_nomes_de_municipio_em_dois_recortes():
    rm = planilha_rm(
        ("001", "Recorte Metropolitano de Zeta", "A"),
        ("001", "Recorte Metropolitano de Zeta", "B"),
        ("002", "Recorte Metropolitano de Alfa", "A"),
        ("002", "Recorte Metropolitano de Alfa", "C"),
    )
    out = metropoles(rm, municipios()).set_index("cod")["metropole"]
    assert out.to_dict() == {"A": "Alfa; Zeta", "B": "Zeta", "C": "Alfa"}


# --- Tabela de recortes -----------------------------------------------
def test_montar_recortes_marca_cada_municipio():
    # A e D estão em dois recortes; B e C, em um só; E, em nenhum
    out = montar_recortes(municipios(), semi=lista("D", "A", "C"), mato=lista("D"), rm=RM)
    out = out.set_index("cod")
    assert out.index.tolist() == ["A", "B", "C", "D", "E"]
    assert out.index[out["semiarido"]].tolist() == ["A", "C", "D"]
    assert out.index[out["matopiba"]].tolist() == ["D"]
    assert out.index[out["em_metropole"]].tolist() == ["A", "B"]
    # "Fora" só vale para quem não está em nenhum recorte
    assert out.index[out["fora"]].tolist() == ["E"]


@pytest.mark.parametrize("campo", ["semi", "mato"])
def test_montar_recortes_recusa_lista_com_repetidos(campo):
    listas = {"semi": lista("D"), "mato": lista("D"), campo: lista("D", "D")}
    with pytest.raises(ValueError, match="repetidos"):
        montar_recortes(municipios(), rm=RM, **listas)


@pytest.mark.parametrize("campo", ["semi", "mato", "rm"])
def test_montar_recortes_recusa_codigo_fora_da_base(campo):
    estranho = planilha_rm(("001", "X", "Z")) if campo == "rm" else lista("Z")
    listas = {"semi": lista("D"), "mato": lista("D"), "rm": RM, campo: estranho}
    with pytest.raises(ValueError, match="1 códigos fora da base"):
        montar_recortes(municipios(), **listas)
