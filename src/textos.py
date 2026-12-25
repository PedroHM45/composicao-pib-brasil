"""Textos do projeto usados no painel e na exportação."""
from src.config import ANO_REF

# Definir a tese (a primeira frase aparece em destaque no painel)
TESE_FRASE = "O Brasil é um país de economia desigual."
TESE_DETALHE = (
    "A riqueza se concentra em poucos centros urbanos de serviços, enquanto um "
    "terço dos municípios depende da administração pública, a indústria está em "
    "poucos lugares e o agro ocupa boa parte do interior."
)

# Definir a pergunta de cada página de análise, na ordem do roteiro
PERGUNTAS = {
    "concentracao": "Quão concentrada é a riqueza no território?",
    "dependencia": "Quem depende da administração pública?",
    "estrutura": "Como se distribuem serviços, indústria e agro?",
}

FONTES = [
    f"IBGE · PIB dos Municípios {ANO_REF} (SIDRA, tabela 5938)",
    "IBGE · Estimativas de população (SIDRA, tabela 6579)",
    f"IBGE · Malhas territoriais {ANO_REF}",
]
