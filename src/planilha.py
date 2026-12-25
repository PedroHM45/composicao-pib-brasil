"""Planilha com todas as bases do projeto, para exploração livre."""
import geopandas as gpd
import pandas as pd
import xlsxwriter

from src.base import carregar_municipios
from src.config import ARQ_METROPOLES, PROCESSED, RAIZ, SETORES, arquivo_final
from src.historico import SAIDA_MUNICIPIOS, SAIDA_TERRITORIOS
from src.indicadores import (
    composicao_nacional,
    hhi,
    quociente_locacional,
    setor_dominante,
)
from src.serie import ler_origem

SAIDA = RAIZ / "data" / "export" / "base_completa_pib.xlsx"

NOMES_SETORES = {
    "vab_agro": "Agropecuária",
    "vab_industria": "Indústria",
    "vab_servicos": "Serviços",
    "vab_adm_publica": "Administração pública",
}
PARTES = [f"part_{s}" for s in SETORES]
QLS = [s.replace("vab_", "ql_") for s in SETORES]
SIM_NAO = ["matopiba", "semiarido", "em_metropole", "fora", "vab_negativo"]

# Definir a ordem das colunas de valores em 2021 e nas abas com vários anos
VALORES_2021 = [
    "populacao", "area_km2", "densidade_hab_km2", "pib", "impostos", "vab_total",
    *SETORES, "pib_per_capita", *PARTES, "setor_dominante", *QLS, "hhi",
]
VALORES_ANOS = [
    "ano", "populacao", "populacao_ajustada", "pib", "impostos", "vab_total",
    *SETORES, "pib_per_capita", "pib_per_capita_ajustado", *PARTES,
    "setor_dominante", "hhi",
]

CASAS = {
    "pib_per_capita": 2, "pib_per_capita_ajustado": 2, "densidade_hab_km2": 2,
    "area_km2": 3, "hhi": 4, "latitude": 5, "longitude": 5,
    **dict.fromkeys([*PARTES, *QLS], 4),
}

# Descrever cada coluna: significado, unidade e origem
DICIONARIO = {
    "cod": ("Código do município no IBGE (7 dígitos). Importar como texto", "texto", "IBGE"),
    "nome": ("Nome do território", "texto", "IBGE"),
    "uf_cod": ("Código do estado no IBGE. Importar como texto", "texto", "IBGE"),
    "uf_sigla": ("Sigla do estado", "texto", "IBGE"),
    "uf_nome": ("Nome do estado", "texto", "IBGE"),
    "regiao": ("Grande região", "texto", "IBGE"),
    "nivel": ("Nível do território: Brasil, Região ou Estado. Filtre um só nível antes de somar", "texto", "Calculado"),
    "ano": ("Ano de referência", "ano", "IBGE"),
    "latitude": ("Latitude de um ponto dentro do município, para mapas. Não é a sede", "graus", "Calculado"),
    "longitude": ("Longitude de um ponto dentro do município, para mapas. Não é a sede", "graus", "Calculado"),
    "qtd_municipios": ("Quantidade de municípios", "municípios", "Calculado"),
    "populacao": ("População residente estimada em 2021", "habitantes", "IBGE"),
    "populacao_ajustada": ("População sem os saltos da série: parte do município no estado, interpolada entre 2002, 2010 e 2022, vezes a projeção do estado (revisão 2024). Cálculo do projeto, não é dado oficial", "habitantes", "Calculado"),
    "area_km2": ("Área territorial em 2021. Em estados e regiões, soma dos municípios (sem a Lagoa dos Patos e a Lagoa Mirim, no RS)", "km²", "IBGE"),
    "densidade_hab_km2": ("População ÷ área", "habitantes por km²", "Calculado"),
    "pib": ("Produto Interno Bruto: valor adicionado mais impostos", "mil reais", "IBGE"),
    "impostos": ("Impostos sobre produtos, líquidos de subsídios", "mil reais", "IBGE"),
    "vab_total": ("Valor adicionado bruto de todos os setores, sem impostos", "mil reais", "IBGE"),
    "vab_agro": ("Valor adicionado da agropecuária", "mil reais", "IBGE"),
    "vab_industria": ("Valor adicionado da indústria, com mineração, construção e utilidades", "mil reais", "IBGE"),
    "vab_servicos": ("Valor adicionado dos serviços, sem a administração pública", "mil reais", "IBGE"),
    "vab_adm_publica": ("Valor adicionado da administração, defesa, educação e saúde públicas e seguridade social", "mil reais", "IBGE"),
    "pib_per_capita": ("PIB ÷ população. Não é renda dos moradores", "reais por habitante", "Calculado"),
    "pib_per_capita_ajustado": ("PIB ÷ população ajustada. Use para comparar anos. Cálculo do projeto, não é dado oficial", "reais por habitante", "Calculado"),
    "setor_dominante": ("Setor com o maior percentual entre os quatro", "texto", "Calculado"),
    "hhi": ("Concentração da economia em poucos setores (HHI normalizado): 0 = quatro setores iguais, 1 = um só setor", "0 a 1", "Calculado"),
    "quadrante": ("Concentração setorial × PIB per capita, divididos pelas medianas dos municípios", "texto", "Calculado"),
    "perfil": ("Perfil econômico, por agrupamento estatístico (K-means, 4 grupos)", "texto", "Calculado"),
    "matopiba": ("Pertence ao MATOPIBA", "Sim ou Não", "IBGE"),
    "semiarido": ("Pertence ao Semiárido", "Sim ou Não", "IBGE"),
    "em_metropole": ("Pertence a recorte metropolitano com mais de 1 milhão de habitantes", "Sim ou Não", "Calculado"),
    "metropole": ("Nome do recorte com mais de 1 milhão de habitantes; vazio se não houver", "texto", "Calculado"),
    "regioes_metropolitanas": ("Regiões metropolitanas, RIDEs e aglomerações urbanas de qualquer tamanho; vazio se não houver", "texto", "IBGE"),
    "fora": ("Não pertence ao MATOPIBA, ao Semiárido nem a metrópole", "Sim ou Não", "Calculado"),
    "aviso": ("Setor com valor provavelmente distorcido no ano, pela revisão dos dados do IBGE ou porque o dado fiscal do estado não o confirma. O PIB e os percentuais da linha também são afetados. Vazio se não houver aviso. É um indício apurado pelo projeto, não uma informação do IBGE", "texto", "Calculado"),
    "vab_negativo": ("Tem setor com valor negativo; nesse caso, percentuais e indicadores ficam vazios", "Sim ou Não", "Calculado"),
    "recorte": ("Recorte metropolitano ou da aglomeração urbana", "texto", "IBGE"),
    "categoria": ("Nome oficial da região metropolitana, RIDE ou aglomeração urbana", "texto", "IBGE"),
    "categoria_curta": ("Nome curto da categoria", "texto", "IBGE"),
    "subcategoria": ("Subdivisão, como colar ou área de expansão; vazio se não houver", "texto", "IBGE"),
    "lei": ("Lei que define a composição", "texto", "IBGE"),
    "data_lei": ("Data da lei, como publicada pelo IBGE", "texto", "IBGE"),
}
for _setor, _nome in NOMES_SETORES.items():
    DICIONARIO[f"part_{_setor}"] = (
        f"Participação de {_nome.lower()} na soma dos quatro setores",
        "% (0 a 100)", "Calculado",
    )
    DICIONARIO[_setor.replace("vab_", "ql_")] = (
        f"Quociente locacional de {_nome.lower()}: peso no território ÷ peso no "
        "país. Acima de 1 = mais especializado que o país", "razão", "Calculado",
    )

# Nas abas com vários anos, a população vem de fontes diferentes
POPULACAO_ANOS = (
    "População residente: estimativas do IBGE, exceto 2007 (Contagem) e 2010 "
    "(Censo). Em Brasil, regiões e estados, soma dos municípios"
)

ABAS = {
    "municipios_2002_2021": "Um município por ano: PIB, impostos, quatro setores, população e indicadores. É a aba para estudar mudanças ao longo do tempo",
    "municipios_2021": "Um município por linha, só 2021, com área, coordenadas, perfil econômico e recortes. É a aba com mais colunas",
    "estados_2021": "Um estado por linha, com os mesmos valores e indicadores",
    "regioes_2021": "Uma região por linha, com os mesmos valores e indicadores",
    "serie_2002_2021": "Os mesmos valores por ano, com os quatro setores, para Brasil, regiões e estados",
    "regioes_metropolitanas": "Municípios de cada região metropolitana, RIDE e aglomeração urbana. Um município pode aparecer mais de uma vez",
}

# Quantas colunas ficam fixas ao rolar cada aba
FIXAS = {
    "municipios_2002_2021": 2, "municipios_2021": 2, "estados_2021": 3,
    "regioes_2021": 1, "serie_2002_2021": 2,
}


# --- Tabelas ----------------------------------------------------------
def _completar(df, referencia=None):
    """Acrescentar setor dominante, HHI e, se pedido, quociente locacional."""
    out = df.assign(
        setor_dominante=setor_dominante(df).map(NOMES_SETORES), hhi=hhi(df)
    )
    if referencia is not None:
        out["densidade_hab_km2"] = out["populacao"] / out["area_km2"]
        out[QLS] = quociente_locacional(df, referencia).to_numpy()
    return out.round({c: n for c, n in CASAS.items() if c in out})


def ler_metropolitanas(mun):
    """Ler regiões metropolitanas, RIDEs e aglomerações: uma linha por vínculo."""
    metropolitanas, aglomeracoes = pd.read_excel(
        ARQ_METROPOLES, sheet_name=None, dtype=str
    ).values()

    # As duas abas têm a mesma estrutura, com nomes de colunas diferentes
    partes = []
    for df, rec, cat, sub in (
        (metropolitanas, "RECMETROPOL", "CATMETROPOL", "SUBCATMETROPOL"),
        (aglomeracoes, "RECAU", "CATAU", "SUBCATAU"),
    ):
        partes.append(pd.DataFrame({
            "cod": df["COD_MUN"],
            "recorte": df[f"NOME_{rec}"],
            "categoria": df[f"NOME_{cat}"],
            "categoria_curta": df[f"LABEL_{cat}"],
            "subcategoria": df[f"NOME_{sub}"].replace("NÃO TEM", None),
            "lei": df["LEG"],
            "data_lei": df["DATA"],
        }))
    vinculos = pd.concat(partes, ignore_index=True)
    identificacao = mun[["cod", "nome", "uf_sigla", "regiao"]]
    out = vinculos.merge(identificacao, on="cod", validate="many_to_one")
    if len(out) != len(vinculos):
        raise ValueError("Há municípios metropolitanos fora da base")
    return out[[*identificacao, *vinculos.columns.drop("cod")]]


def montar_2021():
    """Montar as abas de 2021: municípios, estados, regiões e metropolitanas."""
    mun = carregar_municipios()
    referencia = composicao_nacional(mun)

    # Área oficial e um ponto interno de cada município, para mapas
    malha = gpd.read_file(arquivo_final("malha_municipios", "geojson")).set_index("cod")
    ponto = malha.geometry.representative_point()
    mun["area_km2"] = mun["cod"].map(malha["area_km2"])
    mun["latitude"] = mun["cod"].map(ponto.y)
    mun["longitude"] = mun["cod"].map(ponto.x)

    metropolitanas = ler_metropolitanas(mun)
    nomes = metropolitanas.groupby("cod")["categoria_curta"].agg(
        lambda s: "; ".join(sorted(set(s)))
    )
    mun["regioes_metropolitanas"] = mun["cod"].map(nomes)

    uf = pd.read_csv(arquivo_final("pib_uf", "csv"), dtype={"uf_cod": str})
    uf["regiao"] = uf["uf_cod"].map(mun.groupby("uf_cod")["regiao"].first())
    reg = pd.read_csv(PROCESSED / "pib_regioes_2021.csv")
    for df, chave in ((uf, "uf_cod"), (reg, "regiao")):
        grupos = mun.groupby(chave)["area_km2"]
        df["area_km2"] = df[chave].map(grupos.sum())
        df["qtd_municipios"] = df[chave].map(grupos.size())

    mun, uf, reg = (_completar(df, referencia) for df in (mun, uf, reg))
    for coluna in SIM_NAO:
        mun[coluna] = mun[coluna].map({True: "Sim", False: "Não"})

    return {
        "municipios_2021": mun[[
            "cod", "nome", "uf_cod", "uf_sigla", "uf_nome", "regiao", "latitude",
            "longitude", *VALORES_2021, "quadrante", "perfil", "matopiba",
            "semiarido", "em_metropole", "metropole", "regioes_metropolitanas",
            "fora", "vab_negativo",
        ]],
        "estados_2021": uf[[
            "uf_cod", "uf_sigla", "uf_nome", "regiao", "qtd_municipios", *VALORES_2021,
        ]],
        "regioes_2021": reg[["regiao", "qtd_municipios", *VALORES_2021]],
        "regioes_metropolitanas": metropolitanas,
    }


def montar_anos():
    """Montar as abas de 2002 a 2021, a partir dos arquivos do histórico."""
    mun, ter = (
        _completar(pd.read_csv(arq, dtype={"cod": str, "uf_cod": str, "aviso": str}))
        for arq in (SAIDA_MUNICIPIOS, SAIDA_TERRITORIOS)
    )
    return {
        "municipios_2002_2021": mun[[
            "cod", "nome", "uf_sigla", "regiao", *VALORES_ANOS, "aviso",
        ]],
        "serie_2002_2021": ter[["nivel", "nome", "uf_sigla", "regiao", *VALORES_ANOS]],
    }


def montar_dicionario(tabelas):
    """Descrever cada coluna de cada aba."""
    faltam = {c for df in tabelas.values() for c in df} - set(DICIONARIO)
    if faltam:
        raise ValueError(f"Colunas sem descrição no dicionário: {sorted(faltam)}")

    dic = pd.DataFrame(
        [(aba, c, *DICIONARIO[c]) for aba, df in tabelas.items() for c in df],
        columns=["aba", "coluna", "descricao", "unidade", "origem"],
    )
    varios_anos = dic["aba"].str.endswith("2002_2021") & (dic["coluna"] == "populacao")
    dic.loc[varios_anos, "descricao"] = POPULACAO_ANOS
    return dic


def montar_tabelas():
    """Montar todas as abas de dados, na ordem da planilha."""
    tabelas = {**montar_2021(), **montar_anos()}
    tabelas = {aba: tabelas[aba] for aba in ABAS}
    return {**tabelas, "dicionario": montar_dicionario(tabelas)}


# --- Textos -----------------------------------------------------------
def _milhar(valor):
    return f"{valor:,}".replace(",", ".")


def _data(iso):
    return "/".join(reversed(iso.split("-")))


def montar_leia_me(tabelas, origem):
    """Montar os textos da primeira aba: pares de tipo (ou nome da aba) e texto."""
    hist = tabelas["municipios_2002_2021"]
    por_ano = hist.groupby("ano").size()
    novos = por_ano[2021] - por_ano[2002]
    negativos = hist[hist["hhi"].isna()]
    avisos = hist[hist["aviso"].notna()]

    abas = [
        (aba, f"{texto} ({_milhar(len(tabelas[aba]))} linhas)")
        for aba, texto in ABAS.items()
    ]
    cuidados = [
        "PIB, impostos e valores por setor estão em mil reais. Só o PIB per capita está em reais.",
        "Os valores não descontam a inflação. Entre anos, compare fatias (%), não o crescimento em reais.",
        "Os percentuais vão de 0 a 100: 15,8 significa 15,8%.",
        "Não faça média de percentuais, de PIB per capita ou de densidade entre territórios. Some os valores e divida de novo.",
        "Nas abas com vários anos, filtre um ano antes de somar. Em serie_2002_2021, filtre também um nível: Brasil, regiões e estados se repetem.",
        f"Há {novos} municípios sem dados nos primeiros anos. São {_milhar(por_ano[2002])} municípios em 2002 e {_milhar(por_ano[2021])} em 2021.",
        "A população oficial tem saltos em 2007, 2010, 2013 e 2018, por mudança de método, e a de 2021 é anterior ao Censo 2022.",
        "Para comparar o PIB per capita entre anos, use as colunas ajustadas, que não têm esses saltos. Elas são um cálculo do projeto, não um dado oficial.",
        f"Quando um setor tem valor negativo, os percentuais e indicadores ficam vazios. São {len(negativos)} linhas de {negativos['cod'].nunique()} municípios, {(negativos['ano'] == 2012).sum()} delas em 2012.",
        f"A coluna aviso marca {len(avisos)} linhas em que um setor parece distorcido. Os valores foram mantidos. Para excluí-las, filtre as linhas com aviso vazio.",
        "O peso da administração pública inclui educação e saúde públicas. Não mede dependência de repasses.",
        "Os dados mostram associações entre variáveis, não causas.",
    ]
    fontes = [
        f"IBGE, PIB dos Municípios (SIDRA, tabela 5938): {origem['endereco']}. Acesso em {_data(origem['acesso'])}; dados de 2021 atualizados pelo IBGE em {_data(origem['atualizado'])}.",
        "IBGE, população (SIDRA): Estimativas (tabela 6579), Contagem da População 2007 (tabela 793), Censos de 2010 (tabela 1378) e 2022 (tabela 4709).",
        "IBGE, Projeções da População, revisão 2024 (usada só na população ajustada).",
        "IBGE, Malhas Territoriais 2021; Semiárido, MATOPIBA e recortes metropolitanos, edições de 2021.",
    ]
    return [
        ("titulo", "PIB dos municípios brasileiros: base completa para exploração"),
        ("texto", "Cada aba é uma tabela, com os nomes das colunas na primeira linha. Para juntar abas de municípios, use a coluna cod."),
        ("texto", ""),
        ("secao", "Abas"),
        *abas,
        ("dicionario", "O que significa cada coluna, com unidade e origem"),
        ("texto", ""),
        ("secao", "Cuidados ao analisar"),
        *(("texto", t) for t in cuidados),
        ("texto", ""),
        ("secao", "Fontes"),
        *(("texto", t) for t in fontes),
    ]


# --- Gravação ---------------------------------------------------------
FONTE = {"font_name": "Arial", "font_size": 10}
AZUL = "#1F3864"


def _formato(coluna):
    """Escolher o formato numérico da coluna."""
    if coluna in ("latitude", "longitude"):
        return "0.00000"
    if coluna in [*PARTES, *QLS] or CASAS.get(coluna) == 2:
        return "#,##0.00"
    return {"ano": "0", "area_km2": "#,##0.0", "hhi": "0.000"}.get(coluna, "#,##0")


def _gravar_leia_me(livro, linhas):
    """Gravar a aba de apresentação, com links para as outras."""
    formatos = {
        "titulo": {"bold": True, "font_size": 15, "font_color": AZUL},
        "secao": {"bold": True, "font_size": 12, "font_color": AZUL},
        "texto": {"text_wrap": True, "valign": "top"},
        "link": {"font_color": "#0563C1", "underline": 1, "valign": "top"},
    }
    formatos = {n: livro.add_format({**FONTE, **f}) for n, f in formatos.items()}

    aba = livro.add_worksheet("leia_me")
    aba.hide_gridlines(2)
    aba.set_column(0, 0, 27)
    aba.set_column(1, 1, 110)
    for i, (tipo, texto) in enumerate(linhas):
        if tipo in ("titulo", "secao"):
            aba.write_string(i, 0, texto, formatos[tipo])
        elif tipo == "texto":
            if texto:
                aba.merge_range(i, 0, i, 1, texto, formatos["texto"])
        else:
            aba.write_url(i, 0, f"internal:'{tipo}'!A1", formatos["link"], tipo)
            aba.write_string(i, 1, texto, formatos["texto"])

        # Dar duas linhas de altura ao texto que não cabe em uma
        if len(texto) > (160 if tipo == "texto" else 130):
            aba.set_row(i, 27)


def _gravar_tabela(livro, nome, df):
    """Gravar uma aba de dados como tabela do Excel."""
    aba = livro.add_worksheet(nome)
    maximo = 110 if nome == "dicionario" else 48
    for j, coluna in enumerate(df.columns):
        if pd.api.types.is_numeric_dtype(df[coluna]):
            numero, largura = _formato(coluna), 14
        else:
            numero = "@" if coluna in ("cod", "uf_cod") else "General"
            textos = df[coluna].dropna().drop_duplicates().str.len()
            largura = 0 if textos.empty else int(textos.quantile(0.98)) + 2
        largura = min(max(len(coluna) + 5, largura), maximo)
        aba.set_column(j, j, largura, livro.add_format({**FONTE, "num_format": numero}))

    cabecalho = livro.add_format({
        **FONTE, "bold": True, "font_color": "#FFFFFF", "bg_color": AZUL,
        "valign": "vcenter",
    })
    aba.add_table(0, 0, len(df), len(df.columns) - 1, {
        "name": f"tb_{nome}",
        "style": "Table Style Light 1",
        "columns": [{"header": c, "header_format": cabecalho} for c in df.columns],
    })
    linhas = df.astype(object).where(df.notna(), None)
    for i, linha in enumerate(linhas.itertuples(index=False, name=None), 1):
        aba.write_row(i, 0, linha)

    aba.freeze_panes(1, FIXAS.get(nome, 0))
    if {"cod", "uf_cod"} & set(df.columns):
        aba.ignore_errors({"number_stored_as_text": f"A2:C{len(df) + 1}"})


def gravar(tabelas, leia_me, destino):
    """Gravar a planilha, com a apresentação na primeira aba."""
    destino.parent.mkdir(parents=True, exist_ok=True)

    # Gravar códigos e textos como vieram, sem virar número, fórmula ou link
    opcoes = {
        "strings_to_numbers": False, "strings_to_formulas": False,
        "strings_to_urls": False,
    }
    with xlsxwriter.Workbook(str(destino), opcoes) as livro:
        _gravar_leia_me(livro, leia_me)
        for nome, df in tabelas.items():
            _gravar_tabela(livro, nome, df)


def gerar():
    """Montar e gravar a planilha."""
    tabelas = montar_tabelas()
    gravar(tabelas, montar_leia_me(tabelas, ler_origem()), SAIDA)
    print(f"Gerado: {SAIDA} ({SAIDA.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    gerar()
