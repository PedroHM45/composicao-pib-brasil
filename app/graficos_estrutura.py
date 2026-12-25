"""Gráficos da página de estrutura produtiva."""
import plotly.graph_objects as go
import streamlit as st

from cores import (
    AZUL_CLARO, FUNDO, FUNDO_LEGENDA, GRADE, OURO, QL_ABAIXO, QL_NEUTRO, TEXTO,
    TEXTO_ESCURO, TEXTO_SUAVE,
)
from dados import carregar_base
from formato import br
from mapa_base import ALTURA, mapa_faixas
from src.indicadores import (
    composicao_nacional, participacoes, quociente_locacional, setor_dominante,
)
from src.visual import COR_SETOR, ROTULO_SETOR

SETORES_POR_PESO = ["vab_servicos", "vab_industria", "vab_adm_publica", "vab_agro"]

# Definir as cores das séries (dourado = valor, azul = território)
COR_VALOR = OURO
COR_TERRITORIO = AZUL_CLARO

# Definir a margem superior que comporta o subtítulo de três linhas
MARGEM_TOPO = 84

# Definir as faixas do mapa (iguais para todos os setores)
FAIXAS_SETOR = [0, 10, 25, 40, 55, 101]

# Definir a rampa: 0 fundo escuro, PONTO_PLENO cor do setor, 1 claro
POSICOES = [0.20, 0.38, 0.58, 0.78, 1.00]
PONTO_PLENO = 0.60
CLAREAR = 0.45
BASE_ESCURA = (35, 40, 52)

# Definir a escala do QL: azul (<1), neutro (1), dourado (>1)
QL_MAX = 3.0
ESCALA_QL = [[0.0, QL_ABAIXO], [1 / QL_MAX, QL_NEUTRO], [1.0, OURO]]

# Definir texto das células: escuro no dourado forte, claro no resto
LIMIAR_DOURADO = 2.4


@st.cache_data
def resumo_setores():
    """Calcular peso nacional, mediana dos municípios e setor dominante."""
    base = carregar_base("Município")
    nacional = composicao_nacional(base) * 100

    # A mediana e o dominante ignoram municípios sem composição válida
    mediana = participacoes(base).median() * 100
    contagem = setor_dominante(base).value_counts(normalize=True) * 100
    dominante = contagem.reindex(SETORES_POR_PESO, fill_value=0.0)
    return nacional, mediana, dominante


def _subtitulo(fig, texto):
    """Adicionar um subtítulo alinhado à esquerda, acima da área do gráfico."""
    fig.add_annotation(
        xref="paper", yref="paper", x=0, y=1.0, xanchor="left", yanchor="bottom",
        showarrow=False, align="left", font=dict(size=12, color=TEXTO_SUAVE),
        text=texto,
    )


def fig_valor_territorio():
    """Criar barras agrupadas: peso nacional × mediana dos municípios."""
    nacional, mediana, _ = resumo_setores()
    nomes = [ROTULO_SETOR[s] for s in SETORES_POR_PESO]

    fig = go.Figure()
    series = [
        (
            "Brasil: soma de todos os municípios", nacional, COR_VALOR,
            "<b>%{x}</b><br>No país todo: %{y:.1f}% da economia<extra></extra>",
        ),
        (
            "Mediana dos municípios (metade acima, metade abaixo)", mediana,
            COR_TERRITORIO,
            "Mediana dos municípios: em metade deles o peso de <b>%{x}</b> "
            "é menor que %{y:.1f}%;<br>na outra metade, é maior.<extra></extra>",
        ),
    ]
    for nome, dados_serie, cor, dica in series:
        fig.add_trace(go.Bar(
            x=nomes, y=[dados_serie[s] for s in SETORES_POR_PESO], name=nome,
            marker_color=cor, texttemplate="%{y:.1f}%", textposition="outside",
            textfont=dict(color=TEXTO, size=13), hovertemplate=dica,
        ))

    # Explicar a barra azul em linhas curtas (cabem em qualquer largura)
    _subtitulo(fig, (
        "<b>Barra azul</b>: mediana dos municípios. Em metade deles o<br>"
        "setor pesa menos que isso; na outra metade, pesa mais.<br>"
        "Cada setor é calculado à parte, e as azuis não somam 100%."
    ))

    fig.update_layout(
        barmode="group", bargap=0.3, bargroupgap=0.06,
        height=ALTURA, separators=",.",
        paper_bgcolor=FUNDO, plot_bgcolor=FUNDO,
        font=dict(color=TEXTO_SUAVE), margin=dict(l=10, r=10, t=MARGEM_TOPO, b=10),
        # Ancorar a legenda no canto superior direito (área vazia)
        legend=dict(
            x=0.99, y=0.98, xanchor="right", yanchor="top",
            bgcolor=FUNDO_LEGENDA, font=dict(color=TEXTO),
        ),
        xaxis=dict(showgrid=False, tickfont=dict(size=14)),
        yaxis=dict(
            title="Participação na economia (%)", gridcolor=GRADE,
            zeroline=False, rangemode="tozero",
        ),
    )
    return fig


def _misturar(a, b, t):
    """Interpolar duas cores RGB (t=0 devolve a, t=1 devolve b)."""
    return [round(x + (y - x) * t) for x, y in zip(a, b)]


def _cor_faixa(cor_hex, u):
    """Calcular a cor de uma faixa: fundo escuro → cor do setor → tom claro."""
    rgb = [int(cor_hex[i:i + 2], 16) for i in (1, 3, 5)]
    claro = _misturar(rgb, (255, 255, 255), CLAREAR)
    if u <= PONTO_PLENO:
        mix = _misturar(BASE_ESCURA, rgb, u / PONTO_PLENO)
    else:
        mix = _misturar(rgb, claro, (u - PONTO_PLENO) / (1 - PONTO_PLENO))
    return "#{:02x}{:02x}{:02x}".format(*mix)


@st.cache_resource(show_spinner="Montando o mapa...")
def mapa_setor(setor):
    """Criar o mapa do peso de um setor na economia, em faixas."""
    cores = [_cor_faixa(COR_SETOR[setor], u) for u in POSICOES]
    titulo = f"Peso de {ROTULO_SETOR[setor].lower()} na economia"
    return mapa_faixas(setor, FAIXAS_SETOR, cores, titulo)


@st.cache_data
def tabela_ql():
    """Calcular o QL por estado e setor, além dos pesos (estado e país)."""
    base = carregar_base("Município")

    uf = base.groupby("uf_sigla")[SETORES_POR_PESO].sum()
    peso_br = composicao_nacional(base)
    ql = quociente_locacional(uf, peso_br)
    return ql, participacoes(uf) * 100, peso_br * 100


def fig_ql(setor):
    """Criar o mapa de calor do QL (estados × setores), ordenado pelo setor."""
    ql, peso_uf, peso_br = tabela_ql()

    ordem = list(ql[setor].sort_values(ascending=False).index)
    z = ql.loc[ordem, SETORES_POR_PESO]
    valores = z.values
    x = [f"{ROTULO_SETOR[s]}<br>(país: {br(peso_br[s], 1)}%)" for s in SETORES_POR_PESO]

    fig = go.Figure(go.Heatmap(
        z=valores, x=x, y=ordem,
        colorscale=ESCALA_QL, zmin=0, zmax=QL_MAX, showscale=False,
        xgap=2, ygap=2, hoverongaps=False,
        customdata=peso_uf.loc[ordem, SETORES_POR_PESO].values,
        hovertemplate=(
            "<b>%{y} · %{x}</b><br>QL: %{z:.2f}"
            "<br>Peso no estado: %{customdata:.1f}%<extra></extra>"
        ),
    ))

    # Escrever o QL em cada célula (cor do texto conforme o fundo), tudo de uma
    # vez: com add_annotation, o Plotly revalida a lista inteira a cada célula
    fig.update_layout(annotations=[
        dict(
            x=j, y=i, text=br(v, 2), showarrow=False,
            font=dict(size=13, color=TEXTO_ESCURO if v >= LIMIAR_DOURADO else TEXTO),
        )
        for i, linha in enumerate(valores)
        for j, v in enumerate(linha)
    ])

    _subtitulo(fig, (
        "<b>QL</b> = peso do setor no estado ÷ peso no país.<br>"
        "Dourado: acima de 1 (mais especializado); azul: abaixo.<br>"
        "Estados ordenados pelo setor escolhido na barra lateral."
    ))

    fig.update_layout(
        height=ALTURA, separators=",.",
        paper_bgcolor=FUNDO, plot_bgcolor=FUNDO,
        font=dict(color=TEXTO_SUAVE), margin=dict(l=10, r=10, t=MARGEM_TOPO, b=10),
        xaxis=dict(side="bottom", tickfont=dict(size=12)),
        yaxis=dict(
            type="category", autorange="reversed", tickmode="array",
            tickvals=ordem, ticktext=ordem, tickfont=dict(size=12),
        ),
    )
    return fig
