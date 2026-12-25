"""Cartões de ranking: maiores PIBs e maior peso de um setor."""
import html

import streamlit as st

from componentes import mostrar_cartao
from dados import NIVEIS, carregar_base
from formato import br, pct
from src.config import PISO_POP_RANKING

# Em cartão estreito, o nome ocupa a primeira linha e os números, a segunda
CSS_RANK = """
<style>
.card .rk{margin-top:12px;font-size:.85rem;container-type:inline-size}
.card .rk .cab,.card .rk .lin{display:grid;
grid-template-columns:22px 1fr 50px 54px 50px;gap:6px;align-items:center}
.card .rk .cab{color:var(--texto-fraco);font-size:.68rem;letter-spacing:.08em;margin-bottom:6px}
.card .rk .lin{padding:7px 0;border-top:1px solid var(--borda)}
.card .rk .n{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .rk .v{text-align:right}
.card .rk .pos{color:var(--texto-fraco)}
.card .rk .dest{font-weight:700;color:var(--ouro)}
.card .rk .nota{color:var(--texto-fraco);font-size:.8rem;line-height:1.45;margin-top:14px}
@container (max-width:300px){
.card .rk .cab,.card .rk .lin{grid-template-columns:22px repeat(3,1fr)}
.card .rk .cab span:nth-child(2){display:none}
.card .rk .n{grid-column:2/-1}
.card .rk .dest{grid-column:2}
}
</style>
"""

# Ajustar o ranking por setor: outras colunas e nome em até duas linhas
CSS_RANK_SETOR = """
<style>
.card .rk.dep .cab,.card .rk.dep .lin{
  grid-template-columns:22px 1fr 52px 64px;align-items:center}
.card .rk.dep .lin{height:auto;min-height:0}
.card .rk.dep .n{
  font-size:.9rem;line-height:1.2;white-space:normal;
  overflow:visible;text-overflow:clip}
@container (max-width:300px){
.card .rk.dep .cab,.card .rk.dep .lin{grid-template-columns:22px repeat(2,1fr)}
}
</style>
"""

PLURAL = {"Município": "Municípios", "Estado": "Estados"}


def escolher_nivel():
    """Exibir o seletor de nível do ranking na barra lateral."""
    return st.sidebar.radio("Ranking", list(PLURAL), format_func=PLURAL.get)


def mostrar_ranking_pib(nivel, n=10):
    """Exibir o ranking dos maiores PIBs do nível escolhido."""
    cfg = NIVEIS[nivel]
    base = carregar_base(nivel)

    top = base.nlargest(n, "pib").copy()
    top["p_pib"] = top["pib"] / base["pib"].sum() * 100
    top["p_pop"] = top["populacao"] / base["populacao"].sum() * 100
    top["acum"] = top["p_pib"].cumsum()

    # Montar as linhas (o nome do município já traz a UF)
    linhas = ""
    for pos, (_, r) in enumerate(top.iterrows(), start=1):
        nome = html.escape(str(r[cfg["nome"]]))
        linhas += (
            f'<div class="lin"><span class="pos">{pos}</span>'
            f'<span class="n">{nome}</span>'
            f'<span class="v dest">{pct(r["p_pib"])}</span>'
            f'<span class="v">{pct(r["acum"])}</span>'
            f'<span class="v">{pct(r["p_pop"])}</span></div>'
        )

    ultimo = top.iloc[-1]
    corpo = (
        f'<div class="texto">Top {n} {PLURAL[nivel].lower()} por PIB, em % do total do Brasil.</div>'
        '<div class="rk"><div class="cab"><span>#</span><span></span>'
        '<span class="v">PIB</span><span class="v">ACUM.</span>'
        f'<span class="v">POP.</span></div>{linhas}'
        f'<div class="nota">Os {n} maiores somam {pct(ultimo["acum"])} do PIB '
        f'e {pct(top["p_pop"].sum())} da população.</div></div>'
    )
    mostrar_cartao("Maiores PIBs", corpo, CSS_RANK)


def mostrar_ranking_setor(nivel, setor, titulo, texto, n=10):
    """Exibir os territórios em que o setor mais pesa na economia."""
    cfg = NIVEIS[nivel]
    coluna = f"part_{setor}"
    df = carregar_base(nivel)

    if nivel == "Município":
        df = df[df["populacao"] >= PISO_POP_RANKING]
        nota = f"Municípios com pelo menos {br(PISO_POP_RANKING, 0)} habitantes."
    else:
        nota = "Todos os estados, incluindo o DF."
    nota += " PIB/hab. em R$ mil."

    # Montar as linhas (nlargest já ignora territórios sem composição)
    linhas = ""
    for pos, (_, r) in enumerate(df.nlargest(n, coluna).iterrows(), start=1):
        nome = html.escape(str(r[cfg["nome"]]))
        linhas += (
            f'<div class="lin"><span class="pos">{pos}</span>'
            f'<span class="n" title="{nome}">{nome}</span>'
            f'<span class="v dest">{pct(r[coluna])}</span>'
            f'<span class="v">{br(r["pib_per_capita"] / 1000, 1)}</span></div>'
        )

    corpo = (
        f'<div class="texto">{texto}</div>'
        '<div class="rk dep"><div class="cab"><span>#</span><span></span>'
        '<span class="v">PESO</span><span class="v">PIB/HAB.</span></div>'
        f'{linhas}<div class="nota">{nota}</div></div>'
    )
    mostrar_cartao(titulo, corpo, CSS_RANK + CSS_RANK_SETOR)
