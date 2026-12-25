"""Série anual da administração pública: coleta e leitura dos dados brutos."""
import json
import urllib.request
from datetime import date, datetime

import pandas as pd

from src.coleta import (
    NIVEL_BRASIL,
    NIVEL_MUNICIPIO,
    NIVEL_REGIAO,
    NIVEL_UF,
    TABELA,
    baixar_pib,
    consultar,
    converter,
)
from src.config import (
    ANO_INICIAL,
    ANO_REF,
    ARQ_ORIGEM,
    ARQ_SERIE,
    SETORES,
    arquivo_final,
)

# Definir as variáveis (o peso oficial serve só para conferir o cálculo)
VARIAVEIS_SERIE = {
    "498": "vab_total",
    "525": "vab_adm_publica",
    "528": "peso_oficial",
}

ENDERECO = f"https://sidra.ibge.gov.br/tabela/{TABELA}"
PERIODOS = f"https://servicodados.ibge.gov.br/api/v3/agregados/{TABELA}/periodos"


def data_atualizacao(ano=ANO_REF):
    """Consultar quando o IBGE atualizou os dados do ano (AAAA-MM-DD)."""
    with urllib.request.urlopen(PERIODOS, timeout=60) as resposta:
        periodos = json.load(resposta)

    texto = next(p["modificacao"] for p in periodos if p["id"] == ano)
    return datetime.strptime(texto, "%d/%m/%Y").date().isoformat()


def conferir_municipios():
    """Conferir se a base municipal do projeto é igual à publicada hoje no SIDRA."""
    tipos = {"cod": str}
    base = pd.read_csv(arquivo_final("pib_municipios", "csv"), dtype=tipos)
    atual = baixar_pib(NIVEL_MUNICIPIO).set_index("cod")[SETORES].sort_index()
    if not atual.eq(base.set_index("cod")[SETORES].sort_index()).all(axis=None):
        raise ValueError("A base municipal mudou no SIDRA: rode python -m src.pipeline")


def coletar():
    """Baixar a série do SIDRA e gravar os dados brutos, com a origem."""
    conferir_municipios()

    # Guardar a resposta como veio, um nível territorial após o outro
    bruto = pd.concat(
        consultar(TABELA, nivel, ",".join(VARIAVEIS_SERIE), f"{ANO_INICIAL}-{ANO_REF}")
        for nivel in (NIVEL_BRASIL, NIVEL_REGIAO, NIVEL_UF)
    )
    origem = {
        "orgao": "IBGE",
        "endereco": ENDERECO,
        "acesso": date.today().isoformat(),
        "atualizado": data_atualizacao(),
    }

    ARQ_SERIE.parent.mkdir(parents=True, exist_ok=True)
    bruto.to_csv(ARQ_SERIE, index=False)
    ARQ_ORIGEM.write_text(
        json.dumps(origem, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def ler_serie():
    """Ler os dados brutos e devolver uma linha por território e ano, com o peso."""
    bruto = pd.read_csv(ARQ_SERIE, dtype=str, keep_default_na=False)
    bruto["valor"] = converter(bruto["V"])
    bruto["variavel"] = bruto["D3C"].map(VARIAVEIS_SERIE)

    # Pivotar: a chave inclui o nível, pois Brasil e Norte têm o mesmo código
    serie = bruto.pivot(
        index=["NC", "D1C", "D2C"], columns="variavel", values="valor"
    ).reset_index()
    serie = serie.rename(columns={"NC": "nivel", "D1C": "cod", "D2C": "ano"})
    serie.columns.name = None

    return serie.assign(peso=serie["vab_adm_publica"] / serie["vab_total"] * 100)


def ler_origem():
    """Ler a origem dos dados: órgão, endereço, acesso e atualização."""
    return json.loads(ARQ_ORIGEM.read_text(encoding="utf-8"))
