"""Peças reutilizáveis das páginas."""
import streamlit as st

from cores import (
    AVISO, BORDA, CARTAO, OURO, TEXTO, TEXTO_CORPO, TEXTO_FRACO, TEXTO_SUAVE,
)
from mapa_base import ALTURA
from src.textos import PERGUNTAS, TESE_DETALHE, TESE_FRASE

TITULO_PERGUNTAS = "DOS DADOS COLETADOS SURGEM ESTAS PERGUNTAS"

ALTURA_CARD = ALTURA        # igualar à altura do mapa

# Definir as variáveis de cor (usadas como var(--nome) em todos os cartões)
# O título encolhe em cartão estreito (cqi), para não quebrar no meio da palavra
CSS_CARD = """
<style>
.card{--ouro:__OURO__;--texto-suave:__SUAVE__;--texto-fraco:__FRACO__;
--borda:__BORDA__;--aviso:__AVISO__;
background:__CARTAO__;color:__TEXTO__;border-radius:16px;
padding:20px 22px;height:__ALTURA__px;box-sizing:border-box;overflow:auto;
container-type:inline-size}
.card .nome{font-size:clamp(1rem,14cqi,1.5rem);font-weight:700;margin-bottom:6px}
.card .texto{font-size:1rem;line-height:1.55;color:__CORPO__;margin-top:14px}
.card .sec{font-weight:700;letter-spacing:.12em;font-size:.75rem;
color:var(--texto-suave);margin:18px 0 8px}
.card ul,.card ol{margin:0;padding-left:18px}
.card li{margin:5px 0;line-height:1.45}
</style>
"""
SUBSTITUICOES = {
    "__ALTURA__": str(ALTURA_CARD), "__OURO__": OURO, "__SUAVE__": TEXTO_SUAVE,
    "__FRACO__": TEXTO_FRACO, "__BORDA__": BORDA, "__AVISO__": AVISO,
    "__CARTAO__": CARTAO, "__TEXTO__": TEXTO, "__CORPO__": TEXTO_CORPO,
}
for chave, valor in SUBSTITUICOES.items():
    CSS_CARD = CSS_CARD.replace(chave, valor)


def cabecalho(titulo, pergunta):
    """Exibir o título da página e a pergunta que ela responde."""
    st.title(titulo)
    st.caption(f"Pergunta: {pergunta}")


def mostrar_cartao(titulo, corpo, css_extra=""):
    """Exibir um cartão (estilo, título e corpo em um só elemento)."""
    st.markdown(
        CSS_CARD + css_extra
        + f'<div class="card"><div class="nome">{titulo}</div>{corpo}</div>',
        unsafe_allow_html=True,
    )


def mostrar_tese():
    """Exibir a tese e as perguntas do projeto em um cartão."""
    perguntas = "".join(f"<li>{p}</li>" for p in PERGUNTAS.values())
    corpo = (
        f'<div class="texto"><b>{TESE_FRASE}</b> {TESE_DETALHE}</div>'
        f'<div class="sec">{TITULO_PERGUNTAS}</div>'
        f"<ol>{perguntas}</ol>"
    )
    mostrar_cartao("A tese", corpo)