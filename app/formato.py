"""Formatação de números e rótulos no padrão brasileiro (funções puras)."""


def br(valor, casas=1):
    """Formatar número (vírgula decimal, ponto de milhar)."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "§").replace(".", ",").replace("§", ".")


def pct(valor, casas=1):
    """Formatar percentual (o valor já vem em %)."""
    return br(valor, casas) + "%"


def reais(valor):
    """Formatar reais, sem centavos."""
    return f"R$ {br(valor, 0)}"


def reais_mil(valor_mil):
    """Abreviar um valor em mil reais (tri, bi, mi)."""
    valor = valor_mil * 1000
    for limite, sufixo in [(1e12, "tri"), (1e9, "bi"), (1e6, "mi")]:
        if valor >= limite:
            return f"R$ {br(valor / limite, 1)} {sufixo}"
    return reais(valor)


def rotulos_faixas(faixas):
    """Descrever faixas de % a partir dos limites (o último só fecha a escala)."""
    _, primeiro, *meio, _ = faixas
    limites = [primeiro, *meio]
    return [
        f"Menos de {primeiro}%",
        *[f"{a}% a {b}%" for a, b in zip(limites, limites[1:])],
        f"{limites[-1]}% ou mais",
    ]
