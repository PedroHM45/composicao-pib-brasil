"""Testes do preparo das malhas (geometrias pequenas, sem os arquivos do IBGE)."""
import geopandas as gpd
import pytest
from shapely.geometry import Point, Polygon, box

from src.malha import (
    AREAS_ESPECIAIS,
    CRS_WEB,
    preparar_malha_municipal,
    preparar_malha_regional,
    preparar_malha_uf,
)

CRS_IBGE = "EPSG:4674"   # SIRGAS 2000, o CRS das malhas originais


def malha_municipal(codigos, geometrias=None, crs=CRS_IBGE):
    """Montar uma malha municipal com as colunas do IBGE."""
    n = len(codigos)
    return gpd.GeoDataFrame(
        {
            "CD_MUN": codigos,
            "NM_MUN": [f"Mun {c}" for c in codigos],
            "SIGLA": ["RS"] * n,
            "AREA_KM2": [1.0] * n,
        },
        geometry=geometrias or [box(-50 + i, -30, -49 + i, -29) for i in range(n)],
        crs=crs,
    )


def malha_uf():
    """Montar três estados vizinhos: PR e SC (Sul) e SP (Sudeste)."""
    return gpd.GeoDataFrame(
        {"CD_UF": ["41", "42", "35"], "NM_UF": ["x", "x", "x"]},
        geometry=[box(-54, -26, -48, -23), box(-54, -29, -48, -26), box(-53, -23, -44, -20)],
        crs=CRS_IBGE,
    )


# --- Municípios -------------------------------------------------------
def test_malha_municipal_remove_lagoas_e_renomeia():
    gdf = preparar_malha_municipal(malha_municipal([*AREAS_ESPECIAIS, "4314902"]))
    assert gdf["cod"].tolist() == ["4314902"]
    assert gdf.index.tolist() == [0]
    assert {"cod", "nome", "uf_sigla", "area_km2", "geometry"} == set(gdf.columns)


def test_malha_municipal_converte_para_graus():
    # Entrada em metros (Web Mercator); a saída deve voltar às coordenadas originais
    metros = malha_municipal(["4314902"]).to_crs("EPSG:3857")
    gdf = preparar_malha_municipal(metros)
    assert gdf.crs == CRS_WEB
    assert gdf.total_bounds == pytest.approx([-50, -30, -49, -29])


def test_malha_municipal_simplifica_conforme_a_tolerancia():
    # Um círculo tem muitos vértices; a simplificação remove a maior parte
    circulo = Point(-50, -30).buffer(1, quad_segs=200)
    malha = malha_municipal(["4314902"], [circulo])
    gdf = preparar_malha_municipal(malha)
    vertices = len(gdf.geometry.iloc[0].exterior.coords)
    assert 4 < vertices < len(circulo.exterior.coords) / 5
    assert gdf.geometry.iloc[0].area == pytest.approx(circulo.area, rel=0.02)


def test_malha_municipal_nao_altera_a_entrada():
    malha = malha_municipal(["4314902"])
    preparar_malha_municipal(malha)
    assert "CD_MUN" in malha.columns
    assert malha.crs == CRS_IBGE


@pytest.mark.parametrize(
    "geometria",
    [Polygon(), Polygon([(0, 0), (1, 1), (1, 0), (0, 1)])],
    ids=["vazia", "laço"],
)
def test_malha_recusa_geometria_vazia_ou_invalida(geometria):
    # Tolerância zero mantém a geometria como veio
    with pytest.raises(ValueError, match="vazias ou inválidas"):
        preparar_malha_municipal(malha_municipal(["4314902"], [geometria]), tolerancia=0)


# --- Estados e regiões ------------------------------------------------
def test_malha_uf_usa_o_dicionario_de_estados():
    gdf = preparar_malha_uf(malha_uf()).set_index("uf_cod")
    assert gdf["uf_sigla"].to_dict() == {"41": "PR", "42": "SC", "35": "SP"}
    assert gdf.loc["35", "uf_nome"] == "São Paulo"
    assert gdf["regiao"].tolist() == ["Sul", "Sul", "Sudeste"]
    assert gdf.crs == CRS_WEB


def test_malha_regional_une_os_estados():
    gdf = preparar_malha_regional(malha_uf()).set_index("regiao")
    assert sorted(gdf.index) == ["Sudeste", "Sul"]
    # A divisa interna some: PR e SC viram um só polígono, com a área dos dois
    sul = gdf.loc["Sul", "geometry"]
    assert sul.geom_type == "Polygon"
    assert sul.area == pytest.approx(6 * 3 + 6 * 3)
