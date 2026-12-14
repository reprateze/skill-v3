"""
requisitos.conferencia.validador.leitura — lê as falas (falas.json ou transcrição) e guarda os achados
(erros e avisos) do relatório.
"""

import json
from pathlib import Path

from .texto import RE_FAIXA, RE_ID, RE_LINHA_BLOCO


# ---------------------------------------------------------------- leitura


def ler_blocos(caminho: Path):
    """Lê falas.json ou um .md no formato [T-001] [HH:MM:SS] Nome: fala."""
    if caminho.suffix.lower() == ".json":
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        lista = dados.get("falas") or dados["blocos"]
        return {b["id"]: b for b in lista}, [b["id"] for b in lista]
    blocos, ordem = {}, []
    for n, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        m = RE_LINHA_BLOCO.match(linha.strip())
        if m:
            bid = m.group(1)
            if bid in blocos:
                blocos[bid]["duplicado_linha"] = n
            blocos[bid] = {"id": bid, "inicio": m.group(2) or "", "falante": m.group(3), "texto": m.group(4),
                           "linha": n}
            ordem.append(bid)
    return blocos, ordem


def id_num(bid: str) -> int:
    return int(bid.split("-")[1])


def normalizar_id(num: str, largura: int) -> str:
    return f"T-{int(num):0{largura}d}"


# ---------------------------------------------------------------- relatório de achados


class Achados:
    def __init__(self):
        self.itens = []

    def erro(self, arq, linha, msg):
        self.itens.append(("ERRO", arq, linha, msg))

    def aviso(self, arq, linha, msg):
        self.itens.append(("AVISO", arq, linha, msg))

    @property
    def n_erros(self):
        return sum(1 for i in self.itens if i[0] == "ERRO")

    @property
    def n_avisos(self):
        return sum(1 for i in self.itens if i[0] == "AVISO")

    def markdown(self, arquivos):
        out = ["# Validação de rastreabilidade", "",
               f"Arquivos verificados: {', '.join(arquivos)}",
               f"Resultado: **{self.n_erros} erro(s)**, {self.n_avisos} aviso(s)", ""]
        if not self.itens:
            out.append("Nenhum problema encontrado.")
            return "\n".join(out) + "\n"
        out += ["| Nível | Arquivo | Linha | Problema |", "|---|---|---|---|"]
        for nivel, arq, linha, msg in sorted(self.itens, key=lambda i: (i[0] != "ERRO", i[1], i[2] if isinstance(i[2], int) else 0, str(i[2] or ""))):
            out.append(f"| {nivel} | {arq} | {linha or ''} | {msg.replace('|', '/')} |")
        return "\n".join(out) + "\n"


def largura(ordem):
    return 4 if any(len(b.split("-")[1]) == 4 for b in ordem) else 3


def ids_citados_texto(texto, larg):
    ids = {normalizar_id(n, larg) for n in RE_ID.findall(texto)}
    for a, b in RE_FAIXA.findall(texto):
        for k in range(int(a), int(b) + 1):
            ids.add(normalizar_id(k, larg))
    return ids
