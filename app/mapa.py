"""Construção do mapa do Brasil."""
import plotly.graph_objects as go
import streamlit as st
from shapely.geometry import shape

from cores import TEXTO_FRACO
from dados import NIVEIS, carregar_base, carregar_malha
from estatico import garantir_malha
from mapa_base import (
    LIMITE_COR, LIMITE_LARGURA, escala_discreta, estilo_legenda, layout_mapa,
    traco_divisas, tracos_legenda,
)
from src.indicadores import setor_dominante
from src.visual import CORES_SETORES, NOMES_SETORES, ROTULO_SETOR

MALHA_DIVISA = {"Município": "Estado", "Estado": "Estado", "Região": "Região"}

# Definir rótulos por nível: coluna e tamanho (Município sem rótulo)
ROTULO_COLUNA = {"Estado": "uf_sigla", "Região": "regiao"}
ROTULO_TAMANHO = {"Estado": 11, "Região": 14}
ROTULO_ESCURO, ROTULO_CLARO = "#111111", "#f5f5f5"
LIMIAR_LUMINANCIA = 0.30   # acima disso, usar texto escuro

# Definir rótulos de estados pequenos: sigla -> (lon, lat) da chamada
ROTULO_FORA = {
    "Estado": {
        "RN": (-33.5, -4.5),
        "PB": (-33.5, -6.5),
        "PE": (-33.5, -8.5),
        "AL": (-33.5, -10.5),
        "SE": (-33.5, -12.5),
    },
    "Região": {},
}

# Afastar rótulos vizinhos (graus de longitude): o mapa esconde textos próximos
ROTULO_DESVIO = {"GO": -0.6}   # abre espaço para o DF

CHAMADA_COR, CHAMADA_LARGURA = TEXTO_FRACO, 0.8
CHAMADA_RECUO = 0.8        # graus a leste da ponta da linha, onde fica o texto
CHAMADA_TEXTO = "#ffffff"


def _com_setor_dominante(base):
    """Acrescentar o nome do setor dominante, só onde ele existe."""
    df = base.assign(setor_dominante=setor_dominante(base).map(ROTULO_SETOR))
    return df.dropna(subset=["setor_dominante"])


def _luminancia(cor_hex):
    """Calcular a luminância relativa de uma cor hexadecimal (0 a 1)."""
    canais = []
    for i in (1, 3, 5):
        c = int(cor_hex[i:i + 2], 16) / 255
        canais.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def _cor_texto(cor_fundo):
    """Escolher texto escuro ou claro conforme o contraste com o fundo."""
    if not isinstance(cor_fundo, str):
        return ROTULO_CLARO
    return ROTULO_ESCURO if _luminancia(cor_fundo) > LIMIAR_LUMINANCIA else ROTULO_CLARO


def _ponto_rotulo(geometria):
    """Calcular o ponto do rótulo: centroide do maior polígono (se estiver dentro)."""
    if geometria.geom_type == "MultiPolygon":
        geometria = max(geometria.geoms, key=lambda g: g.area)

    # Preferir o centro geométrico; recorrer ao ponto interno se cair fora
    centro = geometria.centroid
    return centro if geometria.contains(centro) else geometria.representative_point()


def _criar_rotulos(malha, base, df, cfg, coluna, tamanho, fora):
    """Criar os rótulos do nível: dentro do território ou em chamada no oceano."""
    # Manter a coluna do id (drop=False): no nível Região, id e texto coincidem
    textos = base.set_index(cfg["id"], drop=False)[coluna]
    cores = df.set_index(cfg["id"])["setor_dominante"].map(CORES_SETORES)

    # Separar os rótulos internos (por cor do texto) dos rótulos em chamada
    grupos = {ROTULO_ESCURO: ([], [], []), ROTULO_CLARO: ([], [], [])}
    ch_lon, ch_lat = [], []              # linhas das chamadas
    f_lon, f_lat, f_texto = [], [], []   # textos das chamadas

    for feature in malha["features"]:
        id_ = feature["properties"][cfg["id"]]
        ponto = _ponto_rotulo(shape(feature["geometry"]))
        texto = str(textos.get(id_, ""))

        # Mandar o rótulo para o oceano quando o território for pequeno
        if texto in fora:
            lon_fim, lat_fim = fora[texto]
            ch_lon += [ponto.x, lon_fim, None]
            ch_lat += [ponto.y, lat_fim, None]
            f_lon.append(lon_fim + CHAMADA_RECUO)
            f_lat.append(lat_fim)
            f_texto.append(texto)
            continue

        lon, lat, lista = grupos[_cor_texto(cores.get(id_))]
        lon.append(ponto.x + ROTULO_DESVIO.get(texto, 0))
        lat.append(ponto.y)
        lista.append(texto)

    # Criar um traço por cor de texto (o Plotly aceita uma cor por traço)
    tracos = [
        go.Scattermap(
            lon=lon, lat=lat, mode="text", text=lista,
            textfont=dict(size=tamanho, color=cor), hoverinfo="skip",
            showlegend=False,
        )
        for cor, (lon, lat, lista) in grupos.items() if lon
    ]

    # Criar as chamadas: linha fina e texto claro sobre o fundo escuro
    if f_texto:
        tracos.append(go.Scattermap(
            lon=ch_lon, lat=ch_lat, mode="lines",
            line=dict(width=CHAMADA_LARGURA, color=CHAMADA_COR), hoverinfo="skip",
            showlegend=False,
        ))
        tracos.append(go.Scattermap(
            lon=f_lon, lat=f_lat, mode="text", text=f_texto,
            textfont=dict(size=tamanho, color=CHAMADA_TEXTO), hoverinfo="skip",
            showlegend=False,
        ))
    return tracos


def criar_mapa(base, url_malha, nivel, malha_divisa, malha_rotulo):
    """Criar o mapa do Brasil, colorido pelo setor dominante."""
    cfg = NIVEIS[nivel]
    df = _com_setor_dominante(base)

    posicao = {nome: i for i, nome in enumerate(NOMES_SETORES)}
    z = df["setor_dominante"].map(posicao)

    # Desenhar todos os territórios em um único traço (geometria por URL)
    territorios = go.Choroplethmap(
        geojson=url_malha,
        locations=df[cfg["id"]],
        featureidkey=f"properties.{cfg['id']}",
        z=z,
        zmin=-0.5,
        zmax=len(NOMES_SETORES) - 0.5,
        colorscale=escala_discreta(CORES_SETORES.values()),
        showscale=False,
        text=df[cfg["nome"]],
        customdata=df["setor_dominante"],
        hovertemplate="<b>%{text}</b><br>Setor dominante: %{customdata}<extra></extra>",
        marker=dict(
            opacity=1,
            line=dict(width=LIMITE_LARGURA, color=LIMITE_COR),
        ),
        selected=dict(marker=dict(opacity=1)),
        unselected=dict(marker=dict(opacity=0.55)),
    )

    camadas = [territorios, traco_divisas(malha_divisa)]

    # Criar os rótulos do nível (siglas nos estados, nomes nas regiões)
    if malha_rotulo is not None:
        camadas.extend(_criar_rotulos(
            malha_rotulo, base, df, cfg,
            ROTULO_COLUNA[nivel], ROTULO_TAMANHO[nivel], ROTULO_FORA[nivel],
        ))

    # Montar a figura (a ordem define a sobreposição)
    fig = go.Figure([*camadas, *tracos_legenda(CORES_SETORES)])

    # A legenda só informa: clicar nela não esconde nada no mapa
    legenda = estilo_legenda("Setor dominante")
    legenda.update(itemclick=False, itemdoubleclick=False)
    fig.update_layout(layout_mapa(legend=legenda, uirevision=nivel))
    return fig


@st.cache_resource(show_spinner="Montando o mapa...")
def mapa_pronto(nivel):
    """Montar o mapa uma vez por nível e reaproveitar nos cliques."""
    malha_rotulo = carregar_malha(nivel) if nivel in ROTULO_COLUNA else None
    return criar_mapa(
        carregar_base(nivel), garantir_malha(nivel), nivel,
        carregar_malha(MALHA_DIVISA[nivel]), malha_rotulo,
    )
