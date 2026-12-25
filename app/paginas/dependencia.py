"""Página 3: dependência da administração pública (ato 2)."""
import streamlit as st

from componentes import mostrar_cartao
from dados import carregar_base
from formato import br
from graficos_dependencia import (
    COL_ADM, fig_dispersao, fig_regiao_porte, mapa_dependencia,
)
from ranking import escolher_nivel, mostrar_ranking_setor
from src.indicadores import correlacao_renda, setor_dominante
from src.textos import PERGUNTAS

CSS_LEITURA = """
<style>
.card .num{font-size:2.2rem;font-weight:700;color:var(--ouro);line-height:1.1;margin-top:14px}
.card .rot{color:var(--texto-suave);font-size:.95rem;margin-top:2px}
.card .peq{color:var(--texto-fraco);font-size:.82rem;margin-top:2px;line-height:1.45}
</style>
"""

grafico = st.sidebar.radio("Gráfico", ["Mapa", "Região × porte", "Dependência × renda"])
nivel_ranking = escolher_nivel()

base = carregar_base("Município")
dominante = setor_dominante(base).dropna()
n_dom = int((dominante == "vab_adm_publica").sum())
p_dom = n_dom / len(dominante) * 100

# Identificar o perfil dependente: o de maior peso médio da adm. pública
perfil_dep = base.groupby("perfil")[COL_ADM].mean().idxmax()
dep = base[base["perfil"] == perfil_dep]
n_dep = len(dep)
p_pop = dep["populacao"].sum() / base["populacao"].sum() * 100
p_pib = dep["pib"].sum() / base["pib"].sum() * 100
mediana = base["pib_per_capita"].median()
p_abaixo = (dep["pib_per_capita"] < mediana).mean() * 100

medianas = base.groupby("regiao")[COL_ADM].median().sort_values(ascending=False)
por_regiao = " · ".join(f"{r} {br(v, 1)}%" for r, v in medianas.items())

rho = correlacao_renda(base, COL_ADM)

col_leitura, col_grafico, col_ranking = st.columns([1, 2.4, 1.3])

with col_grafico:
    if grafico == "Mapa":
        st.plotly_chart(mapa_dependencia(), width="stretch", key="mapa_dependencia")
    elif grafico == "Região × porte":
        st.plotly_chart(fig_regiao_porte(), width="stretch", key="barras_regiao_porte")
    else:
        st.plotly_chart(fig_dispersao(), width="stretch", key="dispersao_dependencia")

with col_leitura:
    corpo = (
        f'<div class="texto">{PERGUNTAS["dependencia"]}</div>'
        f'<div class="num">{br(p_dom, 1)}%</div>'
        f'<div class="rot">dos municípios ({br(n_dom, 0)}) têm a adm. pública como maior setor</div>'
        f'<div class="num">{br(n_dep, 0)}</div>'
        f'<div class="rot">municípios no perfil “{perfil_dep}”</div>'
        f'<div class="peq">{br(p_pop, 1)}% da população · {br(p_pib, 1)}% do PIB</div>'
        f'<div class="num">{br(p_abaixo, 0)}%</div>'
        '<div class="rot">deles têm PIB per capita abaixo da mediana do país</div>'
        '<div class="sec">LEITURA</div>'
        f'<div class="peq">Peso mediano por região: {por_regiao}.</div>'
        '<div class="peq" style="margin-top:8px">Onde falta atividade privada, a adm. '
        f"pública ocupa o espaço (Spearman {br(rho, 2)} com a renda). Associação, não "
        "causa. Inclui educação, saúde e seguridade públicas.</div>"
    )
    mostrar_cartao("Dependência", corpo, CSS_LEITURA)

with col_ranking:
    mostrar_ranking_setor(
        nivel_ranking, "vab_adm_publica", "Maior dependência",
        "Maior peso da adm. pública na economia.",
    )
