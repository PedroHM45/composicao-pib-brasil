"""Testes que abrem as páginas do painel e trocam os filtros, sem navegador.

Usam os dados de data/processed. Verificam se a página roda e mostra o
conteúdo esperado, não a aparência.
"""
from functools import cache
from itertools import combinations
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from mapa import mapa_pronto
from mapa_base import ZOOM_INICIAL
from src.config import SETORES
from src.textos import PERGUNTAS
from src.visual import CORES_SETORES

APP = Path(__file__).resolve().parents[1] / "app"

# Descobrir as páginas pela pasta: uma página nova entra no teste sozinha
PAGINAS = sorted(p.stem for p in (APP / "paginas").glob("*.py"))

# Listar os gráficos de cada página de análise
GRAFICOS = {
    "concentracao": ["Curva de Lorenz", "Mapa de bolhas", "Regiões"],
    "dependencia": ["Mapa", "Região × porte", "Dependência × renda"],
    "estrutura": ["Valor × território", "Mapa do setor", "Especialização por estado"],
}


def conferir(at):
    """Falhar com a mensagem original se a página gerou erro."""
    assert not at.exception, [e.value for e in at.exception]
    return at


def abrir(pagina):
    """Executar uma página e conferir se não houve erro."""
    return conferir(
        AppTest.from_file(APP / "paginas" / f"{pagina}.py", default_timeout=60).run()
    )


@cache
def aberta(pagina):
    """Reaproveitar a página recém-aberta nos testes que só leem o conteúdo."""
    return abrir(pagina)


def filtro(at, rotulo):
    """Localizar um seletor da barra lateral pelo rótulo."""
    return next(r for r in at.sidebar.radio if r.label == rotulo)


def escolher(at, **valores):
    """Trocar seletores da barra lateral e executar a página uma vez."""
    for rotulo, valor in valores.items():
        filtro(at, rotulo).set_value(valor)
    return conferir(at.run())


def texto(at):
    """Reunir o HTML dos cartões da página."""
    return "\n".join(m.value for m in at.markdown)


# --- Abertura ---------------------------------------------------------
def test_main_abre_a_pagina_inicial():
    at = conferir(AppTest.from_file(APP / "main.py", default_timeout=60).run())
    assert at.sidebar.title[0].value == "Composição do PIB brasileiro"
    assert "COMPOSIÇÃO DO PIB" in texto(at)


@pytest.mark.parametrize("pagina", PAGINAS)
def test_pagina_abre_sem_erro(pagina):
    assert texto(aberta(pagina))


@pytest.mark.parametrize("pagina", GRAFICOS)
def test_pagina_de_analise_mostra_a_sua_pergunta(pagina):
    assert PERGUNTAS[pagina] in texto(aberta(pagina))


# --- Filtros das páginas de análise -----------------------------------
@pytest.mark.parametrize("pagina", GRAFICOS)
def test_lista_de_graficos_esta_completa(pagina):
    # Uma opção nova no painel precisa entrar em GRAFICOS para ser testada
    assert filtro(aberta(pagina), "Gráfico").options == GRAFICOS[pagina]


@pytest.mark.parametrize(
    "pagina, grafico", [(p, g) for p, lista in GRAFICOS.items() for g in lista]
)
def test_cada_grafico_e_exibido(pagina, grafico):
    at = escolher(abrir(pagina), Gráfico=grafico)
    assert len(at.get("plotly_chart")) == 1


@pytest.mark.parametrize("pagina", GRAFICOS)
@pytest.mark.parametrize("nivel, ufs_no_nome", [("Município", 1), ("Estado", 0)])
def test_ranking_tem_dez_linhas_em_cada_nivel(pagina, nivel, ufs_no_nome):
    html = texto(escolher(abrir(pagina), Ranking=nivel))
    assert html.count('<div class="lin">') == 10
    # Só o nome do município traz a UF, e uma única vez
    linha = html.split('<div class="lin">')[1]
    nome = linha.split('<span class="n"')[1].split(">")[1].split("<")[0]
    assert nome.count(" - ") == ufs_no_nome
    assert "(" not in nome


@pytest.mark.parametrize("setor", SETORES)
@pytest.mark.parametrize("grafico", ["Mapa do setor", "Especialização por estado"])
def test_estrutura_aceita_cada_setor(setor, grafico):
    at = escolher(abrir("estrutura"), Gráfico=grafico, Setor=setor)
    assert len(at.get("plotly_chart")) == 1


# --- Página Explorar --------------------------------------------------
@pytest.mark.parametrize(
    "nivel, territorio",
    [("Município", "Campinas - SP"), ("Estado", "Bahia"), ("Região", "Sul")],
)
def test_explorar_mostra_o_brasil_e_depois_o_territorio_buscado(nivel, territorio):
    at = escolher(abrir("explorar"), Nível=nivel)
    assert '<div class="nome">Brasil</div>' in texto(at)
    assert len(at.get("plotly_chart")) == 1

    at.sidebar.selectbox[0].set_value(territorio)
    html = texto(conferir(at.run()))
    assert f'<div class="nome">{territorio}</div>' in html
    assert '<div class="nome">Brasil</div>' not in html


@pytest.mark.parametrize("nivel", ["Município", "Estado", "Região"])
def test_mapa_explorar_tem_so_os_setores_na_legenda(nivel):
    # O traço dos territórios (o primeiro) não aparece na legenda por padrão
    _, *demais = mapa_pronto(nivel).data
    legenda = {t.name: t.marker.color for t in demais if t.showlegend is not False}
    assert legenda == CORES_SETORES


def test_siglas_dos_estados_tem_espaco_no_zoom_inicial():
    # O mapa esconde textos muito próximos; os limites são o tamanho de uma sigla
    px_por_grau = 512 / 360 * 2 ** ZOOM_INICIAL
    rotulos = [
        r for t in mapa_pronto("Estado").data if t.type == "scattermap" and t.mode == "text"
        for r in zip(t.text, t.lon, t.lat)
    ]
    assert len(rotulos) == 27
    juntos = [
        (a, b) for (a, xa, ya), (b, xb, yb) in combinations(rotulos, 2)
        if abs(xa - xb) * px_por_grau < 21 and abs(ya - yb) * px_por_grau < 17
    ]
    assert not juntos


def test_explorar_avisa_quando_nao_ha_composicao():
    # Cachoeira Dourada tem VAB negativo e fica sem participações
    at = abrir("explorar")
    at.sidebar.selectbox[0].set_value("Cachoeira Dourada - GO")
    assert "Composição indisponível" in texto(conferir(at.run()))
