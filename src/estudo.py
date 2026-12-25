"""Pacote do estudo para o site: peso da administração pública por estado."""
import json
import re
import sys

import pandas as pd

from src.coleta import NIVEL_BRASIL, NIVEL_REGIAO, NIVEL_UF
from src.config import (
    ANO_INICIAL,
    ANO_REF,
    ENTREGA,
    TOLERANCIA_CONTABIL,
    arquivo_final,
)
from src.indicadores import setor_dominante
from src.serie import coletar, ler_origem, ler_serie
from src.territorio import UF

SAIDA = ENTREGA / "dados.json"

PESO = "peso-administracao-publica"
MUNICIPIOS = "municipios-administracao-publica"

ANOS = [str(a) for a in range(int(ANO_INICIAL), int(ANO_REF) + 1)]
SIGLAS = {cod: uf.sigla for cod, uf in UF.items()}

# Associar o código da região no IBGE à chave usada pelo site
REGIOES_SITE = {
    "1": "norte", "2": "nordeste", "3": "sudeste", "4": "sul", "5": "centro-oeste",
}

CASAS = 1
TOLERANCIA_PESO = 0.0051   # o IBGE publica o percentual com 2 casas


def validar_serie(serie):
    """Conferir cobertura, somas e o peso calculado contra o oficial."""
    # Conferir se cada território tem todos os anos, sem vazios
    esperado = {NIVEL_BRASIL: {"1"}, NIVEL_REGIAO: set(REGIOES_SITE), NIVEL_UF: set(UF)}
    for nivel, codigos in esperado.items():
        chaves = serie.loc[serie["nivel"] == nivel, ["cod", "ano"]]
        completo = {(c, a) for c in codigos for a in ANOS}
        if set(chaves.itertuples(index=False, name=None)) != completo:
            raise ValueError(f"Territórios ou anos faltando no nível {nivel}")
    if serie.isna().any(axis=None):
        raise ValueError("Há valores ausentes na série")

    # Conferir se regiões e estados somam o Brasil em cada ano
    colunas = ["vab_total", "vab_adm_publica"]
    soma = serie.groupby(["nivel", "ano"])[colunas].sum()
    for nivel in (NIVEL_REGIAO, NIVEL_UF):
        dif = (soma.loc[nivel] - soma.loc[NIVEL_BRASIL]).abs().max(axis=None)
        if dif > TOLERANCIA_CONTABIL:
            raise ValueError(f"O nível {nivel} não soma o Brasil: diferença {dif}")

    dif = (serie["peso"] - serie["peso_oficial"]).abs().max()
    if dif > TOLERANCIA_PESO:
        raise ValueError(f"Peso calculado difere do oficial em até {dif:.3f} ponto")


def municipios_publicos(mun):
    """Calcular, por UF e no Brasil, o % de municípios em que o setor é o maior."""
    # Município com setor negativo não tem setor dominante e sai da conta
    dominante = setor_dominante(mun).dropna()
    publico = dominante.eq("vab_adm_publica") * 100
    return publico.groupby(mun["uf_cod"]).mean(), publico.mean()


def _lista(serie, nivel, cod):
    """Listar o peso de um território, um valor por ano."""
    linhas = serie[(serie["nivel"] == nivel) & (serie["cod"] == cod)]
    return [round(v, CASAS) for v in linhas.set_index("ano")["peso"].loc[ANOS]]


def montar(serie, mun, origem):
    """Montar o dicionário no formato do dados.json do site."""
    comum = {
        "unidade": "%",
        "casas": CASAS,
        "fonte": {k: origem[k] for k in ("orgao", "endereco", "acesso")},
        "atualizado": origem["atualizado"],
    }
    por_uf, brasil = municipios_publicos(mun)

    return {"medidas": {
        PESO: {
            "medida": "Peso da administração pública na economia",
            **comum,
            "anos": ANOS,
            "rotuloBrasil": "no total do país",
            "brasil": _lista(serie, NIVEL_BRASIL, "1"),
            "regioes": {
                chave: _lista(serie, NIVEL_REGIAO, cod)
                for cod, chave in REGIOES_SITE.items()
            },
            "estados": {
                sigla: _lista(serie, NIVEL_UF, cod) for cod, sigla in SIGLAS.items()
            },
        },
        MUNICIPIOS: {
            "medida": "Municípios em que a administração pública é o maior setor",
            **comum,
            "anos": [ANO_REF],
            "rotuloBrasil": "no total dos municípios do país",
            "brasil": [round(brasil, CASAS)],
            "estados": {
                sigla: [round(por_uf[cod], CASAS)] for cod, sigla in SIGLAS.items()
            },
        },
    }}


def conferir_formato(dados):
    """Conferir as regras do site: campos, siglas, regiões, tamanhos e valores."""
    obrigatorios = {
        "medida", "unidade", "casas", "fonte", "atualizado", "anos", "brasil",
        "estados", "rotuloBrasil",
    }
    for chave, medida in dados["medidas"].items():
        faltam = obrigatorios - set(medida)
        if faltam:
            raise ValueError(f"{chave}: faltam os campos {sorted(faltam)}")
        if set(medida["estados"]) != set(SIGLAS.values()):
            raise ValueError(f"{chave}: as siglas não são as 27 do site")
        if "regioes" in medida and set(medida["regioes"]) != set(REGIOES_SITE.values()):
            raise ValueError(f"{chave}: as regiões não são as 5 do site")

        listas = [
            medida["brasil"], *medida["estados"].values(),
            *medida.get("regioes", {}).values(),
        ]
        if any(len(lista) != len(medida["anos"]) for lista in listas):
            raise ValueError(f"{chave}: há lista com tamanho diferente de anos")
        if not all(0 <= v <= 100 for lista in listas for v in lista):
            raise ValueError(f"{chave}: há percentual fora de 0 a 100")


def em_json(dados):
    """Escrever os dados em JSON, com cada lista em uma linha."""
    # allow_nan=False garante um JSON válido
    texto = json.dumps(dados, ensure_ascii=False, allow_nan=False, indent=2)
    return re.sub(r"\[[^\[\]]*\]", lambda m: " ".join(m[0].split()), texto) + "\n"


def gerar():
    """Ler os dados, validar e gravar o dados.json."""
    serie = ler_serie()
    validar_serie(serie)

    tipos = {"cod": str, "uf_cod": str}
    mun = pd.read_csv(arquivo_final("pib_municipios", "csv"), dtype=tipos)
    dados = montar(serie, mun, ler_origem())
    conferir_formato(dados)

    ENTREGA.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(em_json(dados), encoding="utf-8")
    print(f"Gerado: {SAIDA}")


if __name__ == "__main__":
    # Consultar o IBGE só quando pedido; sem a opção, usar os dados brutos gravados
    if "--coletar" in sys.argv[1:]:
        coletar()
    gerar()
