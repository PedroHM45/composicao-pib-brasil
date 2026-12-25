"""Exportar os dados e estudos do projeto em um único JSON."""
import json

import pandas as pd

from src.base import carregar_municipios
from src.config import (
    ANO_REF,
    PISO_POP_RANKING,
    PROCESSED,
    RAIZ,
    SETORES,
    arquivo_final,
)
from src.indicadores import (
    composicao_nacional,
    curva_lorenz,
    gini,
    n_para_participacao,
)
from src.textos import FONTES, PERGUNTAS, TESE_DETALHE, TESE_FRASE

SAIDA = RAIZ / "data" / "export" / f"projeto_{ANO_REF}.json"

CHAVES = {s: s.removeprefix("vab_") for s in SETORES}


def _num(valor, casas=2):
    """Arredondar um número; valor ausente vira null."""
    return None if pd.isna(valor) else round(float(valor), casas)


def _territorios(df, codigo, nome):
    """Converter uma tabela em uma lista de territórios."""
    return [
        {
            "codigo": str(r[codigo]),
            "nome": r[nome],
            "pib_mil_reais": _num(r["pib"], 0),
            "populacao": _num(r["populacao"], 0),
            "pib_per_capita": _num(r["pib_per_capita"]),
            "setores_pct": {CHAVES[s]: _num(r[f"part_{s}"]) for s in SETORES},
        }
        for r in df.to_dict("records")
    ]


def _ranking(df, coluna, codigo, n=10):
    """Listar os códigos dos n maiores na coluna."""
    return [str(c) for c in df.nlargest(n, coluna)[codigo]]


def _rankings(df, codigo):
    """Montar os rankings de PIB e de peso de cada setor."""
    saida = {"pib": _ranking(df, "pib", codigo)}
    base = df[df["populacao"] >= PISO_POP_RANKING] if codigo == "cod" else df
    for s in SETORES:
        saida[CHAVES[s]] = _ranking(base, f"part_{s}", codigo)
    return saida


def _lorenz(valores, pontos=101):
    """Reduzir a curva de Lorenz a poucos pontos [x, y], em %."""
    x, y = curva_lorenz(valores)
    passo = (len(x) - 1) / (pontos - 1)
    indices = [round(i * passo) for i in range(pontos)]
    return [[_num(x[i]), _num(y[i])] for i in indices]


def montar():
    """Montar o dicionário completo do projeto."""
    mun = carregar_municipios()
    uf = pd.read_csv(arquivo_final("pib_uf", "csv"), dtype={"uf_cod": str})
    reg = pd.read_csv(PROCESSED / f"pib_regioes_{ANO_REF}.csv")

    composicao = composicao_nacional(mun) * 100

    return {
        "projeto": {
            "titulo": f"Composição do PIB brasileiro - {ANO_REF}",
            "ano": int(ANO_REF),
            "fontes": FONTES,
        },
        "estudos": {
            "tese": f"{TESE_FRASE} {TESE_DETALHE}",
            "perguntas": list(PERGUNTAS.values()),
            "limites": [
                "Retrato de um único ano: não mostra tendência.",
                "O PIB municipal é uma estimativa do IBGE.",
                "Administração pública não é o mesmo que dependência fiscal.",
                "Os dados mostram associações, não causas.",
            ],
        },
        "indicadores": {
            "gini_pib": _num(gini(mun["pib"]), 3),
            "gini_populacao": _num(gini(mun["populacao"]), 3),
            "gini_pib_per_capita": _num(gini(mun["pib_per_capita"].dropna()), 3),
            "municipios_metade_pib": n_para_participacao(mun["pib"], 0.5),
            "municipios_quarto_pib": n_para_participacao(mun["pib"], 0.25),
            "setores_brasil_pct": {
                CHAVES[s]: _num(composicao[s]) for s in SETORES
            },
            "lorenz_pib": _lorenz(mun["pib"]),
            "lorenz_populacao": _lorenz(mun["populacao"]),
        },
        "rankings": {
            "municipios": _rankings(mun, "cod"),
            "estados": _rankings(uf, "uf_cod"),
        },
        "territorios": {
            "municipios": _territorios(mun, "cod", "nome"),
            "estados": _territorios(uf, "uf_cod", "uf_nome"),
            "regioes": _territorios(reg, "regiao", "regiao"),
        },
    }


if __name__ == "__main__":
    SAIDA.parent.mkdir(parents=True, exist_ok=True)

    # allow_nan=False garante um JSON válido (sem NaN)
    texto = json.dumps(montar(), ensure_ascii=False, allow_nan=False)
    SAIDA.write_text(texto, encoding="utf-8")
    print(f"Gerado: {SAIDA} ({SAIDA.stat().st_size / 1e6:.1f} MB)")
