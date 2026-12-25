"""Testes do pacote do estudo: validação da série, medidas, formato e textos."""
import json
import re
from copy import deepcopy

import pandas as pd
import pytest

from src.config import ENTREGA, SETORES, arquivo_final
from src.estudo import (
    MUNICIPIOS,
    PESO,
    conferir_formato,
    montar,
    municipios_publicos,
    validar_serie,
)
from src.serie import ler_origem, ler_serie


@pytest.fixture(scope="module")
def serie():
    return ler_serie()


@pytest.fixture(scope="module")
def mun():
    tipos = {"cod": str, "uf_cod": str}
    return pd.read_csv(arquivo_final("pib_municipios", "csv"), dtype=tipos)


@pytest.fixture(scope="module")
def dados():
    return json.loads((ENTREGA / "dados.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def texto():
    return (ENTREGA / "estudo.md").read_text(encoding="utf-8")


# --- Série ------------------------------------------------------------
def test_serie_gravada_passa_na_validacao(serie):
    validar_serie(serie)


def test_validar_recusa_ano_faltando(serie):
    with pytest.raises(ValueError, match="faltando"):
        validar_serie(serie.iloc[1:])


def test_validar_recusa_valor_ausente(serie):
    com_vazio = serie.copy()
    com_vazio.loc[5, "vab_total"] = None
    with pytest.raises(ValueError, match="ausentes"):
        validar_serie(com_vazio)


def test_validar_recusa_soma_diferente_do_brasil(serie):
    alterada = serie.copy()
    alterada.loc[alterada["nivel"] == "3", "vab_total"] += 1000
    with pytest.raises(ValueError, match="não soma o Brasil"):
        validar_serie(alterada)


def test_validar_recusa_peso_diferente_do_oficial(serie):
    alterada = serie.assign(peso=serie["peso"] + 0.02)
    with pytest.raises(ValueError, match="oficial"):
        validar_serie(alterada)


# --- Municípios -------------------------------------------------------
def test_municipios_publicos_ignora_setor_negativo():
    # AC: 1 de 2 municípios; SP: o negativo sai da conta e resta 1 de 1
    linhas = [
        ("12", 1, 1, 1, 7), ("12", 7, 1, 1, 1), ("35", 1, 1, 2, 6), ("35", -5, 1, 9, 1),
    ]
    por_uf, brasil = municipios_publicos(pd.DataFrame(linhas, columns=["uf_cod", *SETORES]))
    assert por_uf.to_dict() == {"12": 50, "35": 100}
    assert brasil == pytest.approx(200 / 3)


# --- Pacote -----------------------------------------------------------
def test_dados_json_corresponde_aos_dados_brutos(serie, mun, dados):
    assert montar(serie, mun, ler_origem()) == dados


def test_formato_aceita_o_pacote(dados):
    conferir_formato(dados)


@pytest.mark.parametrize("estragar, erro", [
    (lambda m: m.pop("rotuloBrasil"), "faltam os campos"),
    (lambda m: m["estados"].pop("AC"), "siglas"),
    (lambda m: m["regioes"].pop("sul"), "regiões"),
    (lambda m: m["brasil"].pop(), "tamanho"),
    (lambda m: m["brasil"].__setitem__(0, 101), "0 a 100"),
])
def test_formato_recusa_pacote_incompleto(dados, estragar, erro):
    copia = deepcopy(dados)
    estragar(copia["medidas"][PESO])
    with pytest.raises(ValueError, match=erro):
        conferir_formato(copia)


# --- Textos -----------------------------------------------------------
def test_percentuais_dos_textos_existem_no_dados_json(dados, texto):
    # Percentuais redondos ("mais de 85%") são conferidos no teste das afirmações
    valores = {
        v for m in dados["medidas"].values()
        for lista in [m["brasil"], *m["estados"].values(), *m.get("regioes", {}).values()]
        for v in lista
    }
    citados = {float(n.replace(",", ".")) for n in re.findall(r"(\d+,\d+)%", texto)}
    assert citados and citados <= valores


def test_afirmacoes_dos_textos(dados, serie, mun):
    peso, publicos = dados["medidas"][PESO], dados["medidas"][MUNICIPIOS]
    uf = {s: v[-1] for s, v in peso["estados"].items()}
    brasil, regioes = peso["brasil"], peso["regioes"]
    ordem = sorted(uf, key=uf.get, reverse=True)

    # Enfoque 1: maiores, menor e quem supera o país
    assert ordem[:3] == ["AP", "DF", "RR"] and ordem[-1] == "SP"
    assert [s for s in uf if uf[s] > 40] == ["RR", "AP", "DF"]
    norte_nordeste = set("RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA".split())
    assert {s for s in uf if uf[s] > brasil[-1]} == norte_nordeste | {"DF", "RJ", "MS"}

    # Enfoque 2: extremos, Distrito Federal e Manaus
    pct = {s: v[0] for s, v in publicos["estados"].items()}
    assert {s for s in pct if pct[s] > 85} == {"AP", "AM", "RR", "PB"}
    assert min((v, s) for s, v in pct.items() if s != "DF") == (0.5, "PR")
    por_cod = mun.set_index("cod")
    assert (mun["uf_sigla"] == "DF").sum() == 1
    assert por_cod.loc["5300108", SETORES].astype(float).idxmax() == "vab_servicos"
    assert por_cod.loc["1302603", SETORES].astype(float).idxmax() == "vab_industria"
    assert por_cod.loc["1302603", "pib"] > mun.loc[mun["uf_sigla"] == "AM", "pib"].sum() / 2
    assert mun.loc[mun["vab_negativo"], "nome"].tolist() == ["Cachoeira Dourada - GO"]
    assert len(mun) == 5570

    # Enfoque 3: pico, queda de 2021 e posição das regiões em todos os anos
    assert max(brasil) == 17.6 and peso["anos"][brasil.index(17.6)] == "2017"
    assert round(brasil[-2] - brasil[-1], 1) == 1.6
    assert all(lista[-1] < lista[-2] for lista in regioes.values())
    for nome in ("norte", "nordeste", "centro-oeste"):
        assert all(r > b for r, b in zip(regioes[nome], brasil))
    for nome in ("sudeste", "sul"):
        assert all(r < b for r, b in zip(regioes[nome], brasil))
    pais = serie[serie["nivel"] == "1"].set_index("ano")[["vab_total", "vab_adm_publica"]]
    cresceu = pais.loc["2021"] / pais.loc["2020"]
    assert 1 < cresceu["vab_adm_publica"] < cresceu["vab_total"]


def test_textos_sem_marcadores_e_com_as_datas_da_origem(texto):
    assert not re.search(r"\[[^\]]*\]", texto)
    origem = ler_origem()
    for campo in ("acesso", "atualizado"):
        ano, mes, dia = origem[campo].split("-")
        assert f"{dia}/{mes}/{ano}" in texto
