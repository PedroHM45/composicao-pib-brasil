"""Testes do pacote do site sobre a composição do PIB dos municípios."""
import json
import re
import zipfile
from copy import deepcopy

import pandas as pd
import pytest

from src.composicao import (
    ARQUIVOS,
    SAIDA_COMPARACOES,
    SAIDA_DADOS,
    SAIDA_MUNICIPIOS,
    SAIDA_ZIP,
    conferir_comparacoes,
    montar_comparacoes,
    montar_dados,
    montar_municipios,
    municipios_publicos,
    pib_publicos,
    sempre_o_mesmo,
)
from src.config import ENTREGA_COMPOSICAO
from src.estudo import conferir_formato
from src.insights import ler, sem_suspeitos
from src.serie import ler_origem

AGRO, IND, SERV, ADM = "Agropecuária", "Indústria", "Serviços", "Administração pública"
PIB_PUBLICO, PUBLICOS, MESMO = (
    "pib-municipios-setor-publico", "municipios-setor-publico", "mesmo-maior-setor",
)


@pytest.fixture(scope="module")
def mun():
    return ler()


@pytest.fixture(scope="module")
def limpo(mun):
    """Base sem os casos suspeitos."""
    return sem_suspeitos(mun, 1)


@pytest.fixture(scope="module")
def dados():
    return json.loads(SAIDA_DADOS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def comparacoes():
    return json.loads(SAIDA_COMPARACOES.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def texto():
    return (ENTREGA_COMPOSICAO / "estudo.md").read_text(encoding="utf-8")


# --- Contas com valores conhecidos ------------------------------------
def test_municipio_sem_maior_setor_sai_da_contagem_mas_nao_do_pib():
    dados = pd.DataFrame({
        "uf": ["AC"] * 3, "maior": [ADM, SERV, None], "pib": [10, 30, 60],
    })
    assert municipios_publicos(dados, "uf").to_dict() == {"AC": 50}
    assert pib_publicos(dados, "uf").to_dict() == {"AC": 10}


def test_sempre_o_mesmo_so_conta_municipio_com_todos_os_anos():
    linhas = [
        ("1", "1", ADM), ("1", "2", ADM), ("2", "1", ADM), ("2", "2", SERV),
        ("3", "1", ADM), ("3", "2", None),
    ]
    dados = pd.DataFrame(linhas, columns=["cod", "ano", "maior"]).assign(uf="AC")
    assert sempre_o_mesmo(dados, "uf").to_dict() == {"AC": 50}


# --- Arquivos ---------------------------------------------------------
def test_arquivos_correspondem_a_base(mun, dados, comparacoes):
    assert montar_dados(mun, ler_origem()) == dados
    assert montar_comparacoes(mun, ler_origem()) == comparacoes


def test_formatos_aceitam_o_pacote(dados, comparacoes):
    conferir_formato(dados)
    conferir_comparacoes(comparacoes)


def test_municipios_csv_corresponde_a_base(mun):
    gravado = pd.read_csv(SAIDA_MUNICIPIOS, dtype={"cod": str})
    pd.testing.assert_frame_equal(gravado, montar_municipios(mun), check_dtype=False)
    assert len(gravado) == gravado["cod"].nunique() == 5570
    # O maior setor é o de maior participação, salvo empate no arredondamento
    partes = gravado.filter(like="part_").dropna()
    maior = gravado["maior_setor_2021"].map(dict(zip((AGRO, IND, SERV, ADM), partes)))
    assert all(partes.loc[i, maior[i]] == linha.max() for i, linha in partes.iterrows())


def test_zip_traz_os_arquivos_atuais():
    with zipfile.ZipFile(SAIDA_ZIP) as pacote:
        nomes = [f"{ENTREGA_COMPOSICAO.name}/{a.name}" for a in ARQUIVOS]
        assert pacote.namelist() == nomes
        for nome, arquivo in zip(nomes, ARQUIVOS):
            assert pacote.read(nome) == arquivo.read_bytes()


@pytest.mark.parametrize("estragar, erro", [
    (lambda c: c.pop("fontes"), "faltam os campos"),
    (lambda c: c["series"][IND].pop(), "tamanho"),
    (lambda c: c["series"][IND].__setitem__(0, 90), "não soma 100%"),
])
def test_conferir_recusa_comparacao_com_erro(comparacoes, estragar, erro):
    copia = deepcopy(comparacoes)
    estragar(copia["comparacoes"]["maior-setor-metropoles"])
    with pytest.raises(ValueError, match=erro):
        conferir_comparacoes(copia)


# --- Textos -----------------------------------------------------------
def test_visuais_citados_existem_nos_arquivos(texto, dados, comparacoes):
    medidas = re.findall(r"- Medida: `(.+)`", texto)
    graficos = re.findall(r"- Comparação: `(.+)`", texto)
    assert len(medidas) == 2 and set(medidas) <= set(dados["medidas"])
    assert len(graficos) == 3 and set(graficos) <= set(comparacoes["comparacoes"])

    tipos = re.findall(r"- Tipo: (.+)\n- Comparação: `(.+)`", texto)
    assert all(comparacoes["comparacoes"][c]["tipo"] == tipo for tipo, c in tipos)


def test_numeros_dos_textos_existem_nos_arquivos(texto, dados, comparacoes):
    listas = [
        lista for m in dados["medidas"].values()
        for lista in [m["brasil"], *m["regioes"].values(), *m["estados"].values()]
    ]
    listas += [s for c in comparacoes["comparacoes"].values() for s in c["series"].values()]
    valores = {v for lista in listas for v in lista}

    percentuais = {float(n.replace(",", ".")) for n in re.findall(r"(\d+,\d+)%", texto)}
    reais = {int(n.replace(".", "")) for n in re.findall(r"R\$ (\d+\.\d{3})", texto)}
    assert percentuais and percentuais <= valores
    assert len(reais) == 4 and reais <= valores


def test_afirmacoes_dos_mapas(mun, limpo, dados):
    medidas = dados["medidas"]
    assert medidas[PUBLICOS]["brasil"][-1] == 34.0
    assert medidas[PIB_PUBLICO]["brasil"][-1] == 3.7

    # Enfoque 2: maiores partes e teto, com e sem os suspeitos
    for base in (mun, limpo):
        parte = pib_publicos(base[base["ano"] == "2021"], "uf_sigla")
        assert parte.nlargest(3).index.tolist() == ["AP", "PI", "PB"]
        assert parte.max() < 100 / 3
    amazonas = [medidas[m]["estados"]["AM"][-1] for m in (PUBLICOS, PIB_PUBLICO)]
    assert amazonas == [87.1, 14.7]

    # Enfoque 4: regiões e estados nos extremos, com e sem os suspeitos
    for base in (mun, sem_suspeitos(mun, 5)):
        regiao = sempre_o_mesmo(base, "regiao")
        assert (regiao.idxmax(), regiao.idxmin()) == ("Nordeste", "Centro-Oeste")
        uf = sempre_o_mesmo(base, "uf_sigla").drop("DF")
        assert set(uf[uf >= 80].index) == {"AP", "PB", "PI", "RR"}
        assert uf[["AL", "RO"]].max() < 30
    assert {u for u, v in medidas[MESMO]["estados"].items() if u != "DF" and v[0] < 30} == {
        "AL", "RO", "ES",
    }
    assert mun.loc[mun["uf_sigla"] == "DF", "cod"].nunique() == 1
    assert mun.loc[mun["uf_sigla"] == "DF", "maior"].nunique() > 1


def test_afirmacoes_dos_graficos(mun, comparacoes):
    graficos = comparacoes["comparacoes"]
    # Enfoque 1: a liderança dos serviços cresce com a população nos dois anos
    for ano in ("2019", "2021"):
        servicos = graficos[f"maior-setor-por-porte-{ano}"]["series"][SERV]
        assert servicos == sorted(servicos)

    # Enfoque 3: mesma ordem nos dois anos e quase cinco vezes em 2021
    atual, antes = (graficos[f"pib-por-habitante-{a}"] for a in ("2021", "2019"))
    assert atual["categorias"] == antes["categorias"] == [IND, AGRO, SERV, ADM]
    valores = atual["series"]["PIB por habitante"]
    assert 4.5 < valores[0] / valores[-1] < 5

    # Enfoque 5: pico, inversão depois de 2019 e a troca nos mesmos municípios
    metropoles = graficos["maior-setor-metropoles"]
    industria, servicos = (metropoles["series"][s] for s in (IND, SERV))
    anos = metropoles["categorias"]
    assert anos[industria.index(max(industria))] == "2005" and max(industria) == 28.3
    assert industria[-1] > industria[-3] and servicos[-1] < servicos[-3]
    por_ano = mun[mun["em_metropole"]].pivot(index="cod", columns="ano", values="maior")
    eram = por_ano[por_ano["2002"] == IND]
    assert len(eram) == 135 and (eram["2019"] == SERV).sum() == 81


def test_tratamento_descrito_nos_textos(mun):
    negativos = mun[mun["maior"].isna() & (mun["ano"] == "2021")]
    assert negativos["nome"].tolist() == ["Cachoeira Dourada - GO"]
    assert mun.groupby("cod")["maior"].count().eq(20).sum() == 5526


def test_textos_sem_marcadores_e_com_as_datas_da_origem(texto):
    assert not re.search(r"\[[^\]]*\]", texto)
    origem = ler_origem()
    for campo in ("acesso", "atualizado"):
        ano, mes, dia = origem[campo].split("-")
        assert f"{dia}/{mes}/{ano}" in texto
