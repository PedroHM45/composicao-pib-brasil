"""Agregação nacional e rodapé de transparência do cartão do Brasil."""
import streamlit as st

from dados import carregar_base
from src.tratamento import agregar

# Definir as fontes e os avisos principais
FONTES = [
    "IBGE · PIB dos Municípios 2021 (SIDRA, tabela 5938)",
    "IBGE · Estimativas de população (SIDRA, tabela 6579)",
    "IBGE · Malhas territoriais 2021",
]
AVISOS = [
    "Retrato de 2021: não mostra tendência.",
    "Indústria inclui mineração, petróleo, construção e utilidades; "
    "adm. pública é separada de serviços.",
    "Os dados mostram associações, não causas.",
    "Sem composição setorial: Cachoeira Dourada (GO), pelo valor adicionado negativo. "
    "Boa Esperança do Norte (MT) não tem PIB em 2021.",
]


@st.cache_data
def linha_brasil():
    """Agregar os municípios em uma só linha, como nos estados e regiões."""
    base = carregar_base("Município")
    return agregar(base.assign(pais="Brasil"), "pais").iloc[0]


def texto_escala():
    """Devolver o texto da escala dos dados: territórios e população."""
    brasil = linha_brasil()
    n_mun = f"{len(carregar_base('Município')):,}".replace(",", ".")
    n_uf = len(carregar_base("Estado"))
    n_reg = len(carregar_base("Região"))
    pop = f"{brasil['populacao'] / 1e6:.1f}".replace(".", ",")
    return (
        f"{n_mun} municípios · {n_uf} estados · {n_reg} regiões · "
        f"{pop} mi de habitantes"
    )


def html_rodape():
    """Montar o HTML do rodapé: escala, fontes e avisos."""
    fontes = "".join(f"<li>{f}</li>" for f in FONTES)
    avisos = "".join(f"<li>{a}</li>" for a in AVISOS)
    return (
        f"<div>{texto_escala()}</div>"
        '<div class="sec">FONTES</div>'
        f"<ul>{fontes}</ul>"
        '<div class="sec">AVISOS</div>'
        f"<ul>{avisos}</ul>"
    )
