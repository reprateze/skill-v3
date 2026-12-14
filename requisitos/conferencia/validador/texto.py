"""
requisitos.conferencia.validador.texto — padrões e listas fechadas (enums) e as funções de texto:
normalizar, contar negações e números, achar marcadores.
"""

import re
import unicodedata
from collections import Counter


RE_LINHA_BLOCO = re.compile(r"^\[(T-\d{3,4})\](?:\s*\[(\d{2}:\d{2}:\d{2})\])?\s+(.+?):\s(.*)$")
RE_ID = re.compile(r"T-(\d{3,4})")
RE_FAIXA = re.compile(r"T-(\d{3,4})\]?\s*(?:a|até|ate|–|—)\s*\[?T-(\d{3,4})")
RE_ID_HORA = re.compile(r"\[?T-(\d{3,4})\]?\s*[\]\s/|,(\-–]*\s*\[?(\d{2}:\d{2}:\d{2})\]?")
RE_ASPAS = re.compile(r'"([^"\n]+?)"|“([^”\n]+?)”')
RE_MARCA_ANALISE = re.compile(r"\[(?:VERIFICAR|CONFIRMADO)\s*:[^\]]*\]", re.I)
RE_MARCADOR = re.compile(r"<[A-Z][A-Z0-9_]*>|\[REDACTED\]|\[inaud[ií]vel\]|\[m[uú]sica\]", re.I)
RE_NUMERO = re.compile(r"\d+(?:[.,]\d+)*\s?%?")
RE_CABECALHO = re.compile(r"\s*(\*\*)?(intervalo|base|base utilizada|reunião)(\*\*)?\s*:", re.I)

NEGACOES = ["não", "nunca", "nenhum", "nenhuma", "jamais", "nada", "nem"]
NUMEROS_POR_EXTENSO = [
    "dois", "duas", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze",
    "treze", "quatorze", "catorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove", "vinte",
    "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa", "cem", "cento",
    "duzentos", "trezentos", "quinhentos", "mil", "milhão", "milhões", "meia", "metade", "dobro",
    "primeiro", "primeira", "segundo", "segunda", "terceiro", "terceira",
]

ENUMS = {
    "status_regra": {"Definida", "Provisória", "Divergente", "Em aberto"},
    "tipo_pendencia": {"Pendência", "Dúvida", "Divergência", "Risco", "Lacuna de fala",
                       "Termo a verificar", "Recomendação"},
    "classificacao_escopo": {"Escopo previsto", "Fora do roteiro", "Fase 2", "Fora do escopo",
                             "Já encaminhado/esclarecido"},
    "cobertura": {"Respondida", "Parcial", "Não abordada"},
    "fase": {"Levantamento", "Entrega", "A definir"},
    "tipo_apontamento": {"Omissão", "Status", "Valor", "Interpretação", "Evidência"},
    "categoria_rnf": {"Origem e camadas", "Campos e chaves", "Qualidade e retenção", "Governança e homologação",
                      "Disponibilidade", "Desempenho", "Volumetria", "Auditoria", "Integração",
                      "Segurança", "Contingência", "Usabilidade", "Infraestrutura"},
}


# ---------------------------------------------------------------- texto


# Muletas ignoradas ao comparar citações (o mesmo conjunto do resolver_evidencias.py): a IA recebe a fala crua.
MULETAS = {"né", "tipo", "hum", "hã", "ahn", "ãh", "éh", "ah", "assim", "aí", "tá", "sabe", "entendeu", "uhum", "aham"}


def norm(s: str, muletas=True) -> str:
    s = RE_MARCA_ANALISE.sub(" ", s)
    s = unicodedata.normalize("NFC", s).lower()
    s = s.replace("’", "'").replace("‘", "'")
    s = re.sub(r"[^\w<>%'\s]", " ", s)
    return " ".join(w for w in s.split() if not (muletas and w in MULETAS))


def palavras(s: str):
    return norm(s, muletas=False).split()


def contar_palavras(s: str, lista):
    c = Counter(palavras(s))
    return {w: c[w] for w in lista if c[w]}


def numeros(s: str):
    s = RE_MARCA_ANALISE.sub(" ", s)
    return Counter(re.sub(r"\s", "", n) for n in RE_NUMERO.findall(s))


def marcadores(s: str):
    return Counter(m.lower() for m in RE_MARCADOR.findall(s))
