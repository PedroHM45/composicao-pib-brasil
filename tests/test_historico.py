"""Testes do histórico de 2002 a 2021 (respostas simuladas, sem internet)."""
import pandas as pd
import pytest

from src import historico
from src.coleta import TABELA_POP, VARIAVEIS
from src.config import SETORES, SOMAVEIS
from src.historico import (
    ANOS,
    AVISOS,
    AVISOS_FISCAIS,
    SAIDA_MUNICIPIOS,
    ORIGENS,
    SAIDA_TERRITORIOS,
    ajustar_populacao,
    coletar,
    consultas,
    ler_base,
    marcar_avisos,
    montar_territorios,
    organizar_pib,
    tratar_ano,
    usar_nomes_da_base,
    validar,
    validar_ajuste,
)
from src.territorio import UF

VALIDO = {
    "pib": "110", "vab_total": "100", "vab_agro": "10", "vab_industria": "20",
    "vab_servicos": "30", "vab_adm_publica": "40", "impostos": "10",
}


def linhas_pib(cod, nivel="6", ano="2005", nome="Teste - SP", **trocas):
    """Montar a resposta do SIDRA para um território e um ano."""
    valores = {**VALIDO, **trocas}
    return [
        {"NC": nivel, "D1C": cod, "D1N": nome, "D2C": ano, "D3C": var, "V": valores[v]}
        for var, v in VARIAVEIS.items()
    ]


def populacao(**valores):
    """Montar a resposta da população, com o código depois do 'm'."""
    return pd.DataFrame([{"D1C": c[1:], "V": v} for c, v in valores.items()])


@pytest.fixture(scope="module")
def mun():
    tipos = {"cod": str, "uf_cod": str, "ano": str, "aviso": str}
    return pd.read_csv(SAIDA_MUNICIPIOS, dtype=tipos)


@pytest.fixture(scope="module")
def ter():
    return pd.read_csv(SAIDA_TERRITORIOS, dtype={"cod": str, "ano": str})


@pytest.fixture(scope="module")
def base():
    return ler_base()


# --- Coleta -----------------------------------------------------------
def test_consultas_cobrem_todos_os_anos():
    lista = consultas()
    for ano in ANOS:
        assert lista[f"pib_{ano}"][3] == ano
        assert lista[f"populacao_{ano}"][3] == ano


def test_populacao_usa_contagem_e_censo_so_em_2007_e_2010():
    lista = consultas()
    assert lista["populacao_2007"][0] == "793"
    assert lista["populacao_2010"][0] == "1378"
    outros = {lista[f"populacao_{a}"][0] for a in ANOS if a not in ("2007", "2010")}
    assert outros == {TABELA_POP}


def test_coletar_grava_a_resposta_sem_alteracao(monkeypatch, tmp_path):
    bruto = pd.DataFrame(linhas_pib("3550308", pib="..."))
    monkeypatch.setattr(historico, "PASTA", tmp_path / "historico")
    monkeypatch.setattr(historico, "consultar", lambda *p: bruto)
    monkeypatch.setattr(historico, "baixar_projecao", lambda: b"planilha")
    coletar()
    assert len(list((tmp_path / "historico").glob("*.csv.gz"))) == len(consultas())
    assert (tmp_path / "historico" / historico.ARQ_PROJECAO).read_bytes() == b"planilha"
    pd.testing.assert_frame_equal(historico._ler("pib_2005"), bruto, check_dtype=False)


def test_coletar_com_falha_nao_grava_nada(monkeypatch, tmp_path):
    def consultar(tabela, nivel, variaveis, periodo):
        if periodo == "2015":
            raise OSError("sem resposta")
        return pd.DataFrame(linhas_pib("3550308"))

    monkeypatch.setattr(historico, "PASTA", tmp_path / "historico")
    monkeypatch.setattr(historico, "consultar", consultar)
    monkeypatch.setattr(historico, "baixar_projecao", lambda: b"planilha")
    monkeypatch.setattr(historico.time, "sleep", lambda s: None)
    with pytest.raises(OSError, match="sem resposta"):
        coletar()
    assert not (tmp_path / "historico").exists()


def test_tentar_repete_depois_de_uma_falha(monkeypatch):
    respostas = iter([OSError("falha"), "dados"])

    def consultar():
        r = next(respostas)
        if isinstance(r, Exception):
            raise r
        return r

    monkeypatch.setattr(historico.time, "sleep", lambda s: None)
    assert historico._tentar(consultar) == "dados"


def test_ler_sem_arquivo_explica_como_coletar(monkeypatch, tmp_path):
    monkeypatch.setattr(historico, "PASTA", tmp_path)
    with pytest.raises(FileNotFoundError, match="--coletar"):
        historico._ler("pib_2005")


# --- Tratamento -------------------------------------------------------
def test_organizar_pib_converte_simbolos_e_tira_quem_nao_existia():
    vazio = dict.fromkeys(VALIDO, "...")
    df = organizar_pib(pd.DataFrame(
        linhas_pib("3550308", vab_agro="-", impostos="X")
        + linhas_pib("1504752", **vazio)
    ))
    # Só sai quem não tem nenhum valor; o vazio isolado fica para a validação
    assert df["cod"].tolist() == ["3550308"]
    assert df["vab_agro"].iloc[0] == 0
    assert pd.isna(df["impostos"].iloc[0])


def test_organizar_pib_recusa_variavel_desconhecida():
    linhas = linhas_pib("3550308")
    linhas[0]["D3C"] = "999"
    with pytest.raises(ValueError, match="variável desconhecida"):
        organizar_pib(pd.DataFrame(linhas))


def test_tratar_ano_calcula_indicadores_e_territorio():
    df = tratar_ano(pd.DataFrame(linhas_pib("3550308")), populacao(m3550308="50"))
    r = df.iloc[0]
    assert r["pib_per_capita"] == 110 * 1000 / 50
    assert [r[f"part_{s}"] for s in SETORES] == pytest.approx([10, 20, 30, 40])
    assert (r["ano"], r["uf_sigla"], r["regiao"]) == ("2005", "SP", "Sudeste")


def test_tratar_ano_deixa_percentual_vazio_com_setor_negativo():
    pib = pd.DataFrame(linhas_pib("5204706", vab_industria="-20"))
    r = tratar_ano(pib, populacao(m5204706="50")).iloc[0]
    assert r["vab_negativo"]
    assert r["vab_industria"] == -20
    assert r[[f"part_{s}" for s in SETORES]].isna().all()


def test_usar_nomes_da_base_mantem_quem_nao_esta_nela():
    mun = pd.DataFrame({"cod": ["1", "2"], "nome": ["Novo", "Outro"]})
    base = pd.DataFrame({"cod": ["1"], "nome": ["Antigo"]})
    assert usar_nomes_da_base(mun, base)["nome"].tolist() == ["Antigo", "Outro"]


def test_territorios_somam_a_populacao_e_nao_confundem_os_codigos():
    # Brasil e Norte têm o mesmo código "1"
    pib = organizar_pib(pd.DataFrame(
        linhas_pib("1", "1", nome="Brasil") + linhas_pib("1", "2", nome="Norte")
        + linhas_pib("3", "2", nome="Sudeste") + linhas_pib("35", "3", nome="São Paulo")
    ))
    mun = pd.DataFrame({
        "cod": ["1100015", "3550308", "3509502"], "ano": "2005",
        "populacao": [5, 20, 30], "populacao_ajustada": [10, 40, 60],
    })
    ter = montar_territorios(pib, mun).set_index("nome")
    assert ter["populacao"].to_dict() == {
        "Brasil": 55, "Norte": 5, "Sudeste": 50, "São Paulo": 50,
    }
    assert ter.loc["Brasil", "populacao_ajustada"] == 110
    assert ter.loc["Brasil", "pib_per_capita_ajustado"] == 110 * 1000 / 110
    assert ter.loc["São Paulo", ["nivel", "uf_sigla", "regiao"]].tolist() == [
        "Estado", "SP", "Sudeste",
    ]
    assert ter.loc["Norte", "regiao"] == "Norte"
    assert pd.isna(ter.loc["Brasil", "regiao"])


# --- População ajustada ------------------------------------------------
def base_ajuste(populacoes, ausentes=()):
    """Montar o histórico com a mesma população em todos os anos."""
    return pd.DataFrame([
        {"cod": cod, "uf_cod": cod[:2], "ano": ano, "populacao": pop, "pib": 1000}
        for cod, pop in populacoes.items() for ano in ANOS
        if (cod, ano) not in ausentes
    ])


def projetar(uf, total=1000):
    """Montar uma projeção constante para o estado."""
    return pd.DataFrame({ano: {uf: total} for ano in ANOS})


def test_ajuste_ignora_salto_fora_das_ancoras():
    # O salto de 2007 some; a parte de cada município não muda
    mun = base_ajuste({"3550308": 60, "3509502": 40})
    mun.loc[(mun["cod"] == "3509502") & (mun["ano"] == "2007"), "populacao"] = 400
    censo = pd.DataFrame({"cod": ["3550308", "3509502"], "populacao": [60, 40]})
    r = ajustar_populacao(mun, censo, projetar("35"))
    assert set(r.loc[r["cod"] == "3509502", "populacao_ajustada"]) == {400}
    assert r["pib_per_capita_ajustado"].iloc[0] == 1000 * 1000 / 600
    assert r["populacao"].equals(mun["populacao"])


def test_ajuste_chega_ao_censo_de_2022_aos_poucos():
    mun = base_ajuste({"3550308": 50, "3509502": 50})
    censo = pd.DataFrame({"cod": ["3550308", "3509502"], "populacao": [80, 20]})
    r = ajustar_populacao(mun, censo, projetar("35")).set_index(["cod", "ano"])
    maior = r.loc["3550308", "populacao_ajustada"]
    assert maior["2002"] == maior["2010"] == 500
    assert maior["2010":].is_monotonic_increasing
    assert 700 < maior["2021"] < 800


def test_ajuste_separa_municipio_novo_da_origem():
    # Mojuí dos Campos sai de Santarém em 2013; o terceiro não pode mudar
    novo, origem, outro = "1504752", "1506807", "1501402"
    antes = [(novo, a) for a in ANOS if a < "2013"]
    mun = base_ajuste({novo: 10, origem: 50, outro: 50}, antes)
    mun.loc[(mun["cod"] == origem) & (mun["ano"] >= "2013"), "populacao"] = 40
    censo = pd.DataFrame({"cod": [novo, origem, outro], "populacao": [10, 40, 50]})
    r = ajustar_populacao(mun, censo, projetar("15"))
    pop = r.pivot(index="ano", columns="cod", values="populacao_ajustada")
    assert set(pop[outro]) == {500}
    assert set(pop.loc[:"2012", origem]) == {500}
    assert set(pop.loc["2013":, origem]) == {400}
    assert set(pop.loc["2013":, novo]) == {100}


def test_pesos_das_origens_somam_um():
    assert all(sum(p.values()) == pytest.approx(1) for p in ORIGENS.values())


def test_origens_sao_do_mesmo_estado():
    assert all(o[:2] == novo[:2] for novo, p in ORIGENS.items() for o in p)


def test_origens_cobrem_todos_os_municipios_novos(mun):
    inicio = mun.groupby("cod")["ano"].min()
    assert set(inicio[inicio > "2002"].index) == set(ORIGENS)


def test_ajuste_gravado_nao_tem_saltos(mun, ter):
    # A população oficial do país cai em 2007; a ajustada cresce todo ano
    brasil = ter[ter["nivel"] == "Brasil"].set_index("ano")
    assert brasil["populacao"].diff()["2007"] < 0
    assert (brasil["populacao_ajustada"].diff().dropna() > 0).all()

    # Salto é mudança brusca de ritmo, não crescimento rápido. Ficam fora 2011
    # (o ritmo muda depois da âncora) e quem perdeu ou ganhou território
    ritmo = (
        mun.pivot(index="cod", columns="ano", values="populacao_ajustada")
        .drop(index=[*ORIGENS, *{o for p in ORIGENS.values() for o in p}])
        .pct_change(axis=1)
    )
    assert ritmo.diff(axis=1).drop(columns="2011").abs().max(axis=None) < 0.03


def test_validar_ajuste_recusa_soma_diferente_da_projecao():
    mun = pd.DataFrame({
        "uf_cod": ["35", "35"], "ano": "2005", "populacao_ajustada": [600, 500],
    })
    projecao = pd.DataFrame({"2005": {"35": 1000}})
    with pytest.raises(ValueError, match="difere da projeção"):
        validar_ajuste(mun, projecao)


# --- Avisos ------------------------------------------------------------
def test_marcar_avisos_so_preenche_o_municipio_e_o_ano_da_lista(monkeypatch):
    monkeypatch.setattr(historico, "AVISOS", {("2015", "Indústria alta"): {"1": "A"}})
    monkeypatch.setattr(
        historico, "AVISOS_FISCAIS", {("2016", "Serviços baixos"): {"1": "A"}}
    )
    mun = pd.DataFrame({
        "cod": ["2", "1", "1"], "ano": ["2015", "2015", "2016"], "pib": [1, 2, 3],
    }, index=[5, 6, 7])
    r = marcar_avisos(mun)
    assert r["aviso"].notna().tolist() == [False, True, True]
    assert r["aviso"][6] == "Indústria alta: possível efeito da revisão do IBGE"
    assert r["aviso"][7] == "Serviços baixos: o dado fiscal do estado não confirma"
    pd.testing.assert_frame_equal(r.drop(columns="aviso"), mun)


def test_marcar_avisos_recusa_caso_fora_do_historico(monkeypatch):
    monkeypatch.setattr(historico, "AVISOS", {("2015", "Indústria alta"): {"9": "A"}})
    with pytest.raises(ValueError, match="Avisos sem linha"):
        marcar_avisos(pd.DataFrame({"cod": ["1"], "ano": ["2015"]}))


def test_avisos_gravados_sao_os_da_lista(mun):
    gravados = mun[mun["aviso"].notna()]
    lista = {
        (cod, ano, f"{nome} - {UF[cod[:2]].sigla}", caso, texto)
        for avisos, texto in (
            (AVISOS, "possível efeito da revisão do IBGE"),
            (AVISOS_FISCAIS, "o dado fiscal do estado não confirma"),
        )
        for (ano, caso), municipios in avisos.items()
        for cod, nome in municipios.items()
    }
    partes = gravados["aviso"].str.split(": ")
    assert len(gravados) == 192
    assert set(zip(
        gravados["cod"], gravados["ano"], gravados["nome"],
        partes.str[0], partes.str[1],
    )) == lista


def test_avisos_apontam_o_sentido_certo(mun):
    # O setor precisa estar acima (ou abaixo) dos dois anos vizinhos
    setores = {
        "Agropecuária": "vab_agro",
        "Indústria": "vab_industria",
        "Serviços": "vab_servicos",
    }
    valores = mun.set_index(["cod", "ano"])
    # Em Santa Catarina, a indústria fica alta por até quatro anos seguidos, então
    # a comparação é com 2014 e 2015, quando ela já voltou ao normal
    for (ano, caso), municipios in [*AVISOS.items(), *AVISOS_FISCAIS.items()]:
        setor, sentido = caso.split()
        for cod in municipios:
            if cod.startswith("42") and caso == "Indústria alta":
                normal = max(
                    valores.at[(cod, a), "vab_industria"] for a in ("2014", "2015")
                )
                assert valores.at[(cod, ano), "vab_industria"] > 2 * normal, (cod, ano)
                continue
            antes, atual, depois = (
                valores.at[(cod, str(int(ano) + d)), setores[setor]] for d in (-1, 0, 1)
            )
            if sentido.startswith("alt"):
                assert atual > max(antes, depois), cod
            else:
                assert atual < min(antes, depois), cod


# --- Validação das tabelas gravadas -----------------------------------
def test_historico_gravado_passa_na_validacao(mun, ter, base):
    validar(mun, ter, base)


def test_2021_tem_os_mesmos_indicadores_da_base(mun, base):
    colunas = ["nome", "uf_sigla", "regiao", "vab_negativo", "pib_per_capita",
               *SOMAVEIS, *[f"part_{s}" for s in SETORES]]
    atual = mun[mun["ano"] == "2021"].set_index("cod")[colunas]
    pd.testing.assert_frame_equal(
        atual.sort_index(), base.set_index("cod")[colunas].sort_index(),
        check_dtype=False,
    )


def test_validar_recusa_municipio_faltando(mun, ter, base):
    with pytest.raises(ValueError, match="Número de municípios"):
        validar(mun.iloc[1:], ter, base)


def test_validar_recusa_municipio_repetido(mun, ter, base):
    with pytest.raises(ValueError, match="repetidos"):
        validar(pd.concat([mun, mun.iloc[:1]]), ter, base)


@pytest.mark.parametrize("coluna, erro", [
    ("populacao", "ausentes no histórico"),
    ("part_vab_agro", "Participações ausentes"),
])
def test_validar_recusa_valor_ausente(mun, ter, base, coluna, erro):
    com_vazio = mun.copy()
    com_vazio.loc[0, coluna] = None
    with pytest.raises(ValueError, match=erro):
        validar(com_vazio, ter, base)


@pytest.mark.parametrize("colunas, erro", [
    (["vab_agro"], "setores não somam"),
    (["impostos"], "não somam o PIB"),
    (["pib", "impostos"], "Municípios x estados"),
])
def test_validar_recusa_soma_errada(mun, ter, base, colunas, erro):
    alterada = mun.copy()
    alterada.loc[0, colunas] += 1000
    with pytest.raises(ValueError, match=erro):
        validar(alterada, ter, base)


@pytest.mark.parametrize("nivel, erro", [
    ("Brasil", "Estados x Brasil"), ("Região", "Regiões x Brasil"),
])
def test_validar_recusa_territorio_faltando(mun, ter, base, nivel, erro):
    faltando = ter.drop(ter.index[ter["nivel"] == nivel][0])
    with pytest.raises(ValueError, match=erro):
        validar(mun, faltando, base)


def test_validar_recusa_2021_diferente_da_base(mun, ter, base):
    alterada = base.copy()
    alterada.loc[0, "populacao"] += 1
    with pytest.raises(ValueError, match="difere da base"):
        validar(mun, ter, alterada)
