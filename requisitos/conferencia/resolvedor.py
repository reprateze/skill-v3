#!/usr/bin/env python3
"""
requisitos.conferencia.resolvedor — troca trechos literais de fala pelo ID e horário da fala.

A IA não copia IDs à mão. Em vez disso, escrevem a evidência como
um TRECHO LITERAL da fala, e este script encontra a fala que contém o trecho e põe
o ID e o horário oficiais. Copiar ID é onde o modelo mais erra; copiar texto da fala
ele faz bem — e o trecho precisa existir, então citação inventada não passa.

Formatos aceitos no rascunho:
  Markdown:  {{trecho literal da fala}}          ->  [T-123] [00:21:13]
             {{T-123|trecho}}  (desempate quando o trecho aparece em mais de uma fala;
                                o script confere se o trecho está mesmo em T-123)
  JSON:      "evidencias": [{"trecho": "..."}]  ->  {"id": "T-123", "horario": "00:21:13", "citacao": "..."}
             (também aceita {{trecho}} dentro de qualquer texto do JSON)

Regras de busca:
  - ignora maiúsculas/minúsculas, espaços repetidos, pontuação e muletas ("né", "tipo", "tá");
  - ignora marcas [VERIFICAR: ...] e [CONFIRMADO: ...];
  - o trecho precisa estar em UMA única fala (no intervalo da parte, se informado).
    Se aparecer em mais de um, o script pede um trecho mais longo;
  - se não aparecer em nenhum, o script mostra a fala mais parecida.

Uso:
  python -m requisitos.conferencia.resolvedor rascunho.md --base saida/transcricao.md --saida final.md
  python -m requisitos.conferencia.resolvedor rascunho/turno-1.json --base saida/transcricao.md --saida turno-1.json

Código de saída: 0 se tudo foi resolvido (e a saída foi gravada); 1 se houve trecho não
encontrado ou ambíguo (a saída NÃO é gravada; o relatório diz o que corrigir).
Sem dependências externas.
"""

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

RE_BLOCO = re.compile(r"^\[(T-\d{3,4})\](?:\s*\[(\d{2}:\d{2}:\d{2})\])?\s+(.+?):\s(.*)$")
RE_MARCA = re.compile(r"\[(?:VERIFICAR|CONFIRMADO)\s*:[^\]]*\]", re.I)
RE_CHAVES = re.compile(r"\{\{(.+?)\}\}", re.S)
MIN_PALAVRAS = 2
# Muletas da fala crua: ignoradas dos DOIS lados, só para casar o trecho. A IA recebe a fala sem limpeza e tende a
# citar "o relatório precisa sair" quando a fala é "o relatório, né, precisa sair". (O mesmo conjunto está no validador.)
MULETAS = {"né", "tipo", "hum", "hã", "ahn", "ãh", "éh", "ah", "assim", "aí", "tá", "sabe", "entendeu", "uhum", "aham"}
RE_MULETAS = r"(?:" + "|".join(sorted(MULETAS, key=len, reverse=True)) + r")"


def norm(s: str) -> str:
    s = RE_MARCA.sub(" ", s)
    s = unicodedata.normalize("NFC", s).lower()
    s = re.sub(r"[^\w<>%\s]", " ", s)
    return " ".join(w for w in s.split() if w not in MULETAS)


def ler_base(caminho: Path):
    if caminho.suffix.lower() == ".json":
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        return {b["id"]: (b.get("inicio", ""), b["texto"]) for b in (dados.get("falas") or dados["blocos"])}
    blocos, atual = {}, None
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        s = linha.strip()
        m = RE_BLOCO.match(s)
        if m:
            atual = m.group(1)
            blocos[atual] = (m.group(2) or "", m.group(4))
        elif atual and s and not s.startswith("#"):
            # fala que continua na linha seguinte: junta à fala atual
            h, t = blocos[atual]
            blocos[atual] = (h, t + " " + s)
        else:
            atual = None  # linha em branco ou título encerra a fala
    return blocos


def intervalo_da_parte(caminho: Path):
    m = re.search(r"(?:Blocos|Falas):\s*\d+\s*\((T-\d+)\s*a\s*(T-\d+)\)", caminho.read_text(encoding="utf-8"))
    if not m:
        sys.exit(f"Não achei a linha 'Falas: N (T-XXX a T-YYY)' em {caminho}")
    return m.group(1), m.group(2)


def citacao_literal(texto_bloco: str, trecho: str) -> str:
    """Devolve o trecho como está escrito na fala (maiúsculas, pontuação), não como o modelo escreveu."""
    palavras = norm(trecho).split()
    if not palavras:
        return trecho
    # aceita entre as palavras: pontuação, marcas [VERIFICAR: ...] e muletas ("né", "tipo")
    sep = r"(?:[^\w<>%]|\[(?:VERIFICAR|CONFIRMADO)\s*:[^\]]*\]|(?<!\w)" + RE_MULETAS + r"(?!\w))+"
    padrao = r"(?<!\w)" + sep.join(re.escape(p) for p in palavras) + r"(?!\w)"
    m = re.search(padrao, unicodedata.normalize("NFC", texto_bloco), re.I)
    return m.group(0) if m else trecho


class Resolvedor:
    def __init__(self, blocos, de=None, ate=None):
        n = lambda b: int(b.split("-")[1])
        self.todos_norm = {k: " " + norm(t) + " " for k, (h, t) in blocos.items()}
        self.blocos = {k: v for k, v in blocos.items()
                       if (de is None or n(k) >= n(de)) and (ate is None or n(k) <= n(ate))}
        self.norm = {k: self.todos_norm[k] for k in self.blocos}
        self.problemas = []
        self.resolvidos = 0

    def trecho_limpo(self, trecho: str) -> str:
        """Tira o prefixo de desempate 'T-123|' do trecho."""
        fixo = re.match(r"^\s*T-\d{3,4}\s*\|\s*(.+)$", trecho, re.S)
        return fixo.group(1) if fixo else trecho

    def achar(self, trecho: str, onde: str):
        fixo = re.match(r"^\s*(T-\d{3,4})\s*\|\s*(.+)$", trecho, re.S)
        if fixo:  # desempate: {{T-376|trecho}} — confere se o trecho está mesmo nessa fala
            bid, tr = fixo.group(1), fixo.group(2)
            if bid not in self.blocos:
                self.problemas.append(f"{onde}: {bid} não existe (ou está fora do intervalo): \"{tr}\"")
                return None
            if f" {norm(tr)} " not in self.norm[bid]:
                self.problemas.append(f"{onde}: o trecho não está em {bid}: \"{tr}\"")
                return None
            self.resolvidos += 1
            return bid
        alvo = norm(trecho)
        if len(alvo.split()) < MIN_PALAVRAS:
            self.problemas.append(f"{onde}: trecho curto demais (mínimo {MIN_PALAVRAS} palavras): \"{trecho}\"")
            return None
        hits = [k for k, t in self.norm.items() if f" {alvo} " in t]
        if len(hits) == 1:
            self.resolvidos += 1
            return hits[0]
        if not hits:
            fora = [k for k, t in self.todos_norm.items() if k not in self.norm and f" {alvo} " in t]
            if fora:
                self.problemas.append(f"{onde}: trecho está fora do intervalo desta parte ({', '.join(fora[:5])}); "
                                      f"\"{trecho}\"")
                return None
            sugestao = self._parecido(alvo)
            self.problemas.append(f"{onde}: trecho não encontrado: \"{trecho}\"" + (f" — mais parecido: {sugestao}" if sugestao else ""))
        else:
            self.problemas.append(f"{onde}: trecho aparece em {len(hits)} falas ({', '.join(hits[:5])}); use um trecho mais longo "
                                  f"ou indique a fala, ex.: {{{{{hits[0]}|{trecho}}}}}: \"{trecho}\"")
        return None

    def _parecido(self, alvo):
        melhor, nota = None, 0.0
        for k, t in self.norm.items():
            r = difflib.SequenceMatcher(None, alvo, t).find_longest_match(0, len(alvo), 0, len(t))
            score = r.size / max(len(alvo), 1)
            if score > nota:
                melhor, nota = k, score
        if melhor and nota >= 0.5:
            return f"{melhor} [{self.blocos[melhor][0]}] \"{self.blocos[melhor][1][:90]}\""
        return None

    def evidencia_md(self, trecho, onde):
        k = self.achar(trecho, onde)
        if not k:
            return "{{" + trecho + "}}"
        h = self.blocos[k][0]
        return f"[{k}] [{h}]" if h else f"[{k}]"


def resolver_md(texto, R: Resolvedor):
    linhas = texto.split("\n")
    for i, linha in enumerate(linhas):
        linhas[i] = RE_CHAVES.sub(lambda m: R.evidencia_md(m.group(1).strip(), f"linha {i + 1}"), linha)
    return "\n".join(linhas)


def resolver_json(dados, R: Resolvedor, caminho="$"):
    if isinstance(dados, dict):
        if "trecho" in dados and "id" not in dados:
            tr = dados.pop("trecho")
            k = R.achar(tr, caminho)
            if k:
                dados["id"], dados["horario"] = k, R.blocos[k][0]
                dados.setdefault("citacao", citacao_literal(R.blocos[k][1], R.trecho_limpo(tr)))
            else:
                dados["trecho"] = tr
        for chave, v in list(dados.items()):
            dados[chave] = resolver_json(v, R, f"{caminho}.{chave}")
        return dados
    if isinstance(dados, list):
        return [resolver_json(v, R, f"{caminho}[{i}]") for i, v in enumerate(dados)]
    if isinstance(dados, str) and "{{" in dados:
        return RE_CHAVES.sub(lambda m: R.evidencia_md(m.group(1).strip(), caminho), dados)
    return dados


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rascunho", help="arquivo .md ou .json com evidências em {{trecho}} ou {\"trecho\": ...}")
    ap.add_argument("--base", required=True, help="transcrição enviada à IA (saida/transcricao.md) ou falas.json")
    ap.add_argument("--saida", required=True, help="arquivo final com os IDs resolvidos")
    ap.add_argument("--parte", help="arquivo partes/parte-NN.md: limita a busca ao intervalo dessa parte")
    ap.add_argument("--de", help="primeiro ID do intervalo de busca (ex.: T-160)")
    ap.add_argument("--ate", help="último ID do intervalo de busca (ex.: T-335)")
    ap.add_argument("--saida-relatorio", help="grava os problemas encontrados neste arquivo")
    a = ap.parse_args()

    de, ate = (intervalo_da_parte(Path(a.parte)) if a.parte else (a.de, a.ate))
    R = Resolvedor(ler_base(Path(a.base)), de, ate)
    if not R.blocos:
        sys.exit("Nenhuma fala no formato [T-XXX] [HH:MM:SS] Nome: fala na base (ou intervalo vazio).")
    txt = Path(a.rascunho).read_text(encoding="utf-8")
    if a.rascunho.lower().endswith(".json"):
        bloco = re.search(r"```(?:json)?\s*(\{.*\})\s*```", txt, re.S)
        saida = json.dumps(resolver_json(json.loads(bloco.group(1) if bloco else txt), R), ensure_ascii=False, indent=2)
    else:
        saida = resolver_md(txt, R)

    faixa = f" (intervalo {de} a {ate})" if de or ate else ""
    if R.problemas:
        rel = [f"# Evidências não resolvidas{faixa}", "", f"{R.resolvidos} resolvidas, {len(R.problemas)} com problema. "
               "Troque cada trecho abaixo por um trecho copiado literalmente de uma fala do arquivo anexado.", ""]
        rel += [f"- {p}" for p in R.problemas]
        texto = "\n".join(rel) + "\n"
        if a.saida_relatorio:
            Path(a.saida_relatorio).write_text(texto, encoding="utf-8")
        print(texto)
        sys.exit(1)
    Path(a.saida).write_text(saida if saida.endswith("\n") else saida + "\n", encoding="utf-8")
    print(f"OK: {R.resolvidos} evidências resolvidas{faixa}. Gravado em {a.saida}")


if __name__ == "__main__":
    main()
