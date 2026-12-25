"""Base comum dos mapas: vista, divisas, layout e mapa em faixas."""
import pandas as pd
import plotly.graph_objects as go
from shapely.geometry import shape

from cores import FUNDO, FUNDO_LEGENDA, TEXTO
from dados import carregar_base, carregar_malha
from estatico import garantir_malha
from formato import pct, rotulos_faixas
from src.visual import ROTULO_SETOR

# Definir a vista inicial: o Brasil inteiro cabe em janelas a partir de 1.280 px
CENTRO = dict(lat=-14.2, lon=-53.0)
ZOOM_INICIAL = 2.75
ALTURA = 650   # altura comum de mapas, gráficos e cartões

# Delimitar a área navegável, rente ao território
LIMITES_MAPA = dict(west=-95, east=-15, south=-50, north=20)

# Definir o estilo das linhas: hierarquia só pela espessura
LIMITE_COR, LIMITE_LARGURA = "#1a1a1a", 0.3   # entre territórios
DIVISA_COR, DIVISA_LARGURA = "#111111", 1.4   # divisa em destaque
DIVISA_SIMPLIFICAR = 0.01   # tolerância em graus; None desliga


def escala_discreta(cores):
    """Criar escala em degraus: uma cor fixa para cada categoria."""
    n = len(cores)
    escala = []
    for i, cor in enumerate(cores):
        escala += [[i / n, cor], [(i + 1) / n, cor]]
    return escala


def _linhas_divisa(malha):
    """Extrair os contornos simplificados como sequência de pontos."""
    lon, lat = [], []
    for feature in malha["features"]:
        geometria = shape(feature["geometry"])

        # Reduzir os vértices para aliviar a figura
        if DIVISA_SIMPLIFICAR:
            geometria = geometria.simplify(DIVISA_SIMPLIFICAR, preserve_topology=True)
        poligonos = geometria.geoms if geometria.geom_type == "MultiPolygon" else [geometria]

        for poligono in poligonos:
            for anel in [poligono.exterior, *poligono.interiors]:
                xs, ys = anel.xy
                # Separar cada anel com None para não ligar contornos distintos
                lon += list(xs) + [None]
                lat += list(ys) + [None]
    return lon, lat


def traco_divisas(malha):
    """Criar as divisas em destaque (linha escura, um pouco mais grossa)."""
    lon, lat = _linhas_divisa(malha)
    return go.Scattermap(
        lon=lon, lat=lat, mode="lines", showlegend=False, hoverinfo="skip",
        line=dict(width=DIVISA_LARGURA, color=DIVISA_COR),
    )


def _camada_fundo():
    """Criar um retângulo escuro que cobre toda a área do mapa."""
    w, e = LIMITES_MAPA["west"], LIMITES_MAPA["east"]
    s, n = LIMITES_MAPA["south"], LIMITES_MAPA["north"]
    caixa = {
        "type": "Feature",
        "properties": {},
        "geometry": {
            "type": "Polygon",
            "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]],
        },
    }
    return dict(
        sourcetype="geojson", source=caixa, type="fill",
        color=FUNDO, below="traces",
    )


def layout_mapa(**extras):
    """Montar o layout comum dos mapas, com os ajustes de cada um."""
    return dict(
        map=dict(
            style="white-bg", center=CENTRO, zoom=ZOOM_INICIAL,
            bounds=LIMITES_MAPA, layers=[_camada_fundo()],
        ),
        paper_bgcolor=FUNDO, height=ALTURA,
        margin=dict(l=0, r=0, t=0, b=0), separators=",.",
        **extras,
    )


def tracos_legenda(cores):
    """Criar os itens da legenda (rótulo -> cor) como traços vazios."""
    return [
        go.Scattermap(
            lon=[None], lat=[None], mode="markers", name=rotulo,
            marker=dict(size=11, color=cor),
        )
        for rotulo, cor in cores.items()
    ]


def estilo_legenda(titulo):
    """Definir a legenda dos mapas, no canto inferior esquerdo."""
    return dict(
        x=0.01, y=0.01, xanchor="left", yanchor="bottom",
        bgcolor=FUNDO_LEGENDA, title=dict(text=titulo), font=dict(color=TEXTO),
    )


def mapa_faixas(setor, faixas, cores, titulo):
    """Criar o mapa municipal do peso de um setor na economia, em faixas."""
    coluna = f"part_{setor}"
    base = carregar_base("Município")
    df = base[base[coluna].notna()]

    # Desenhar todos os municípios em um único traço (geometria por URL)
    territorios = go.Choroplethmap(
        geojson=garantir_malha("Município"),
        locations=df["cod"], featureidkey="properties.cod",
        z=pd.cut(df[coluna], bins=faixas, labels=False, right=False),
        zmin=-0.5, zmax=len(cores) - 0.5,
        colorscale=escala_discreta(cores), showscale=False,
        text=df["nome"], customdata=[pct(v) for v in df[coluna]],
        hovertemplate=(
            f"<b>%{{text}}</b><br>{ROTULO_SETOR[setor]}: "
            "%{customdata} da economia<extra></extra>"
        ),
        marker=dict(opacity=1, line=dict(width=LIMITE_LARGURA, color=LIMITE_COR)),
    )

    legenda = tracos_legenda(dict(zip(rotulos_faixas(faixas), cores, strict=True)))
    fig = go.Figure([territorios, traco_divisas(carregar_malha("Estado")), *legenda])
    fig.update_layout(layout_mapa(legend=estilo_legenda(titulo)))
    return fig
