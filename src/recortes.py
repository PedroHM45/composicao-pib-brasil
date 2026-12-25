"""Funções de montagem dos recortes econômicos."""

LIMITE_METROPOLE = 1_000_000


def _validar_lista(codigos, base, nome, unicos=True):
    """Conferir se os códigos existem na base e, se pedido, não se repetem."""
    if unicos and codigos.duplicated().any():
        raise ValueError(f"Lista '{nome}' com municípios repetidos")

    fora = set(codigos) - set(base)
    if fora:
        raise ValueError(f"Lista '{nome}' com {len(fora)} códigos fora da base")


def metropoles(rm, mun, limite=LIMITE_METROPOLE):
    """Selecionar municípios de recortes metropolitanos acima do limite."""
    # A planilha do IBGE repete alguns municípios no mesmo recorte
    pares = rm[["COD_RECMETROPOL", "NOME_RECMETROPOL", "COD_MUN"]].drop_duplicates()

    pares = pares.merge(
        mun[["cod", "populacao"]],
        left_on="COD_MUN",
        right_on="cod",
        validate="many_to_one",
    )

    total = pares.groupby("COD_RECMETROPOL")["populacao"].transform("sum")
    grandes = pares[total > limite].copy()
    grandes["NOME_RECMETROPOL"] = grandes["NOME_RECMETROPOL"].str.replace(
        r"^Recorte Metropolitano (?:de|da|do|dos|das) ", "", regex=True
    )

    # Um município pode estar em mais de um recorte
    return (
        grandes.groupby("cod")["NOME_RECMETROPOL"]
        .agg(lambda s: "; ".join(sorted(s)))
        .rename("metropole")
        .reset_index()
    )


def montar_recortes(mun, semi, mato, rm):
    """Montar tabela de recortes por município."""
    _validar_lista(mato["CD_MUN"], mun["cod"], "MATOPIBA")
    _validar_lista(semi["CD_MUN"], mun["cod"], "Semiárido")
    _validar_lista(rm["COD_MUN"], mun["cod"], "Metropolitanos", unicos=False)

    out = mun[["cod"]].copy()
    out["matopiba"] = out["cod"].isin(mato["CD_MUN"])
    out["semiarido"] = out["cod"].isin(semi["CD_MUN"])
    out = out.merge(metropoles(rm, mun), on="cod", how="left", validate="one_to_one")
    out["em_metropole"] = out["metropole"].notna()
    out["fora"] = ~(out["matopiba"] | out["semiarido"] | out["em_metropole"])

    return out
