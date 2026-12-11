#!/usr/bin/env python3
"""
validar_rastreabilidade.py — validador determinístico entre as etapas do fluxo.

Confere, sem LLM, o que as "Conferências antes de entregar" das skills pedem:

  Transcrição enviada x base (Etapa 0):
    - todo [T-XXX] da transcrição enviada existe na base, na mesma ordem, com o mesmo horário e falante;
    - falas removidas estão registradas no limpeza.md;
    - números, negações, marcadores do Presidio e [inaudível] continuam presentes;
    - palavras que não existiam na fala original (sinal de reescrita).

  Saídas da IA e documento (JSON ou Markdown):
    - todo [T-XXX] citado existe (e não aponta para fala removida);
    - o horário citado junto do ID bate com a base;
    - todo trecho entre aspas existe literalmente na fala citada na mesma linha;
    - linhas de tabela sem nenhuma evidência [T-XXX];
    - no JSON: estrutura, listas fechadas (status/tipos/fase), evidências obrigatórias e coerência
      (critério aponta para requisito existente; requisito em aberto tem pendência ligada).

Uso:
  python validar_rastreabilidade.py --base saida/falas.json \\
      --preparada saida/transcricao.md --relatorio-preparacao saida/limpeza.md \\
      requisitos.json levantamento-requisitos.md \\
      --saida-relatorio validacao.md

Código de saída: 0 sem erros, 1 com erros (avisos não falham).
Sem dependências externas.
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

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


# ---------------------------------------------------------------- transcrição enviada x base


def validar_preparada(base, ordem_base, prep, ordem_prep, rel_texto, arq, A: Achados):
    vistos = set()
    ultimo = 0
    for bid in ordem_prep:
        b = prep[bid]
        ln = b["linha"]
        if bid in vistos or "duplicado_linha" in b:
            A.erro(arq, ln, f"{bid} aparece mais de uma vez (não juntar nem dividir falas)")
        vistos.add(bid)
        if bid not in base:
            A.erro(arq, ln, f"{bid} não existe na transcrição base (ID inventado ou renumerado)")
            continue
        if id_num(bid) < ultimo:
            A.erro(arq, ln, f"{bid} fora da ordem original")
        ultimo = id_num(bid)
        o = base[bid]
        if (o.get("inicio") or "") != (b.get("inicio") or ""):
            A.erro(arq, ln, f"{bid}: horário {b.get('inicio') or '(vazio)'} difere da base ({o.get('inicio') or '(vazio)'})")
        if o["falante"].split(" (")[0].strip() != b["falante"].split(" (")[0].strip():
            A.erro(arq, ln, f"{bid}: falante '{b['falante']}' difere da base ('{o['falante']}')")

        # números
        nb, np_ = numeros(o["texto"]), numeros(b["texto"])
        for n, q in nb.items():
            if np_[n] == 0:
                A.erro(arq, ln, f"{bid}: número '{n}' da fala original sumiu")
            elif np_[n] < q:
                A.aviso(arq, ln, f"{bid}: número '{n}' aparece {q}x na base e {np_[n]}x na enviada (confirme se era repetição)")
        # números por extenso e negações
        for lista, rotulo in ((NEGACOES, "negação"), (NUMEROS_POR_EXTENSO, "número por extenso")):
            cb, cp = contar_palavras(o["texto"], lista), contar_palavras(b["texto"], lista)
            for w, q in cb.items():
                if cp.get(w, 0) == 0:
                    A.erro(arq, ln, f"{bid}: {rotulo} '{w}' da fala original sumiu")
                elif cp[w] < q:
                    A.aviso(arq, ln, f"{bid}: {rotulo} '{w}' aparece {q}x na base e {cp[w]}x na enviada (confirme se era gaguejo/repetição)")
        # marcadores
        mb, mp = marcadores(o["texto"]), marcadores(b["texto"])
        for mk, q in mb.items():
            if mp[mk] < q:
                A.erro(arq, ln, f"{bid}: marcador {mk} sumiu ou foi alterado ({q}x na base, {mp[mk]}x na enviada)")
        # palavras novas = possível reescrita
        orig = set(palavras(o["texto"]))
        novas = [w for w in palavras(b["texto"]) if w not in orig]
        if novas:
            A.aviso(arq, ln, f"{bid}: palavras que não estão na fala original (possível reescrita): {', '.join(sorted(set(novas))[:10])}")

    removidos = [bid for bid in ordem_base if bid not in prep]
    if removidos:
        registrados = ids_citados_texto(rel_texto, largura(ordem_base)) if rel_texto is not None else set()
        for bid in removidos:
            if rel_texto is None:
                A.aviso(arq, None, f"{bid} foi removido (sem limpeza.md para conferir o registro)")
            elif bid not in registrados:
                A.erro(arq, None, f"{bid} foi removido mas não está registrado no limpeza.md")


def largura(ordem):
    return 4 if any(len(b.split("-")[1]) == 4 for b in ordem) else 3


def ids_citados_texto(texto, larg):
    ids = {normalizar_id(n, larg) for n in RE_ID.findall(texto)}
    for a, b in RE_FAIXA.findall(texto):
        for k in range(int(a), int(b) + 1):
            ids.add(normalizar_id(k, larg))
    return ids


# ---------------------------------------------------------------- saídas das skills


def checar_id(bid, base, prep, arq, ln, A):
    if bid not in base:
        A.erro(arq, ln, f"{bid} citado não existe na transcrição base")
        return False
    if prep is not None and bid not in prep:
        A.aviso(arq, ln, f"{bid} citado foi removido na preparação (fala de ruído?)")
    return True


def texto_bloco(bid, base, prep):
    if prep is not None and bid in prep:
        return prep[bid]["texto"]
    return base[bid]["texto"] if bid in base else ""


def checar_citacao(cit, ids_linha, base, prep, arq, ln, A):
    trechos = [t for t in re.split(r"\.\.\.|…|\[\.\.\.\]", cit) if len(palavras(t)) >= 1]
    if len(palavras(cit)) < 2 or not trechos:
        return  # palavra isolada entre aspas (rótulo), não é citação de fala
    def contem(texto):
        alvo = " " + norm(texto) + " "
        return all((" " + norm(t) + " ") in alvo for t in trechos)
    if ids_linha:
        if any(contem(texto_bloco(b, base, prep)) for b in ids_linha):
            return
        if prep is not None and any(contem(base[b]["texto"]) for b in ids_linha if b in base):
            A.aviso(arq, ln, f'citação "{cit[:60]}" bate com a fala original, mas essa fala não foi enviada à IA')
            return
    fonte = prep if prep is not None else base
    achou = [b for b, v in fonte.items() if contem(v["texto"])]
    if achou:
        if ids_linha:
            A.erro(arq, ln, f'citação "{cit[:60]}" não está em {", ".join(sorted(ids_linha))}; aparece em {", ".join(achou[:3])}')
        else:
            A.aviso(arq, ln, f'citação "{cit[:60]}" sem [T-XXX] na linha; aparece em {", ".join(achou[:3])}')
    else:
        A.erro(arq, ln, f'citação "{cit[:60]}" não existe literalmente na transcrição (inventada ou parafraseada)')


def validar_linha(linha, ln, base, prep, larg, arq, A, exigir_evidencia):
    ids = ids_citados_texto(linha, larg)
    explicitos = {normalizar_id(n, larg) for n in RE_ID.findall(linha)}
    for bid in sorted(ids):
        if bid in explicitos:
            checar_id(bid, base, prep, arq, ln, A)
        elif bid not in base:  # interior de faixa "T-010 a T-015": só confere existência
            A.erro(arq, ln, f"{bid} (dentro de faixa citada) não existe na transcrição base")
    for num, hora in RE_ID_HORA.findall(linha):
        bid = normalizar_id(num, larg)
        if bid in base and base[bid].get("inicio") and base[bid]["inicio"] != hora:
            A.erro(arq, ln, f"{bid} citado com horário {hora}, mas na base é {base[bid]['inicio']}")
    for m in RE_ASPAS.finditer(linha):
        checar_citacao(m.group(1) or m.group(2), ids, base, prep, arq, ln, A)
    if exigir_evidencia and not ids:
        A.aviso(arq, ln, "linha de tabela sem nenhuma evidência [T-XXX]")


def validar_markdown(caminho, base, prep, larg, A):
    arq = caminho.name
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    dentro_codigo = False
    for i, linha in enumerate(linhas):
        ln = i + 1
        if linha.strip().startswith("```"):
            dentro_codigo = not dentro_codigo
            continue
        if linha.lstrip().startswith("#"):
            continue  # títulos de seção (ex.: Escopo e "Não inclui") não são citações
        eh_tabela = linha.strip().startswith("|")
        if eh_tabela:
            if re.fullmatch(r"\s*\|[\s\-:|]+\|\s*", linha):
                continue  # separador
            prox = linhas[i + 1] if i + 1 < len(linhas) else ""
            if re.fullmatch(r"\s*\|[\s\-:|]+\|\s*", prox):
                continue  # cabeçalho
        # linhas sem [T-XXX] aceitas: cobertura "Não abordada", "nenhum item" e evidência de documento ("Sem ID [T-XXX] — Ref.: ...")
        livre = re.search(r"não abordada|nenhum[ao]? \w+|sem id|^\|\s*-\s*\|", linha, re.I)
        if RE_CABECALHO.match(linha):
            # cabeçalho ("Intervalo: [T-001] a [T-159] (00:00:04 a 00:20:01)"): só existência dos IDs
            for bid in ids_citados_texto(linha, larg):
                if bid not in base:
                    A.erro(arq, ln, f"{bid} citado no cabeçalho não existe na transcrição base")
            continue
        validar_linha(linha, ln, base, prep, larg, arq, A, exigir_evidencia=eh_tabela and not livre)


def extrair_json(texto):
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", texto, re.S)
    return json.loads(m.group(1) if m else texto)


def validar_json(caminho, base, prep, larg, A):
    arq = caminho.name
    try:
        d = extrair_json(caminho.read_text(encoding="utf-8"))
    except Exception as e:
        A.erro(arq, None, f"JSON inválido: {e}")
        return

    def ev(item, onde):
        evs = item.get("evidencias")
        if not evs:
            A.erro(arq, None, f"{onde}: sem evidências [T-XXX]")
            return []
        textos = []
        for e in evs:
            bid = e.get("id", "")
            if not re.fullmatch(r"T-\d{3,4}", bid or ""):
                A.erro(arq, None, f"{onde}: evidência com ID mal formatado: {bid!r}")
                continue
            if not checar_id(bid, base, prep, arq, None, A):
                continue
            h = e.get("horario")
            if h and base[bid].get("inicio") and h != base[bid]["inicio"]:
                A.erro(arq, None, f"{onde}: {bid} com horário {h}, na base é {base[bid]['inicio']}")
            cit = e.get("citacao")
            if cit:
                checar_citacao(cit, {bid}, base, prep, arq, f"{onde}", A)
                textos.append(cit)
            textos.append(texto_bloco(bid, base, prep))
        return textos

    def enum(valor, chave, onde):
        if valor not in ENUMS[chave]:
            A.erro(arq, None, f"{onde}: valor '{valor}' fora da lista permitida ({', '.join(sorted(ENUMS[chave]))})")

    reqs = d.get("requisitos")
    if not isinstance(reqs, list) and "criterios_aceite" in d and "requisitos" not in d:
        reqs = []  # turno de critérios conferido sozinho (o passo.py confere o conjunto depois)
    elif not isinstance(reqs, list):
        A.erro(arq, None, "campo 'requisitos' ausente ou não é lista")
        reqs = []
    ids_req = set()
    for r in reqs:
        rid = r.get("id", "?")
        onde = f"requisito {rid}"
        if not re.fullmatch(r"(RF|RNF)-\d{2,}", rid):
            A.erro(arq, None, f"{onde}: ID fora do padrão RF-XX / RNF-XX")
        if rid in ids_req:
            A.erro(arq, None, f"{onde}: ID duplicado")
        ids_req.add(rid)
        if r.get("tipo") and not rid.startswith(r["tipo"] + "-"):
            A.erro(arq, None, f"{onde}: tipo '{r.get('tipo')}' não bate com o prefixo do ID")
        enum(r.get("status"), "status_regra", onde)
        if rid.startswith("RNF-"):
            enum(r.get("categoria"), "categoria_rnf", onde)
        textos = ev(r, onde)
        if r.get("status") == "Definida" and any(re.search(r"\[VERIFICAR|\[inaud", t, re.I) for t in textos):
            A.aviso(arq, None, f"{onde}: status 'Definida' mas a evidência tem [VERIFICAR]/[inaudível]")

    com_ca = set()
    for k, c in enumerate(d.get("criterios_aceite", []), 1):
        onde = f"critério #{k} ({c.get('requisito', '?')})"
        if c.get("requisito") not in ids_req:
            A.erro(arq, None, f"{onde}: requisito vinculado não existe")
        com_ca.add(c.get("requisito"))
        for campo in ("dado", "quando", "entao"):
            if not str(c.get(campo, "")).strip():
                A.erro(arq, None, f"{onde}: campo '{campo}' vazio")
        ev(c, onde)
    ligadas = {p.get("requisito") for p in d.get("pendencias", []) if isinstance(p, dict)}
    ligadas |= {r for p in d.get("pendencias", []) if isinstance(p, dict) for r in (p.get("requisitos") or [])}
    for rid in sorted(ids_req - com_ca) if "criterios_aceite" in d else []:  # no turno 1 ainda não há critérios
        if rid.startswith("RF-") and rid not in ligadas:
            A.erro(arq, None, f"requisito {rid} sem critério de aceite e sem pendência explicando por quê: "
                              "escreva os critérios dele (ou, se não der para verificar, a pendência no turno 1)")
        elif rid.startswith("RF-"):
            A.aviso(arq, None, f"requisito {rid} sem critério de aceite (tem pendência ligada)")

    for k, c in enumerate(d.get("contexto", []), 1):
        ev(c, f"contexto #{k} ({c.get('topico', '?')})")
    for k, p in enumerate(d.get("pendencias", []), 1):
        onde = f"pendência #{k}"
        enum(p.get("tipo"), "tipo_pendencia", onde)
        ev(p, onde)
    for k, e in enumerate(d.get("escopo", []), 1):
        onde = f"escopo #{k}"
        enum(e.get("classificacao"), "classificacao_escopo", onde)
        ev(e, onde)
    for k, c in enumerate(d.get("cobertura_roteiro", []), 1):
        onde = f"cobertura {c.get('pergunta', '#' + str(k))}"
        enum(c.get("cobertura"), "cobertura", onde)
        if c.get("cobertura") != "Não abordada":
            ev(c, onde)

    # revisão independente (opcional): só aponta, não muda os itens
    for k, ap in enumerate(d.get("apontamentos_revisao", []), 1):
        onde = f"apontamento #{k} ({ap.get('item') or 'sem item'})"
        enum(ap.get("tipo"), "tipo_apontamento", onde)
        if ap.get("item") and ap["item"] not in ids_req:
            A.erro(arq, None, f"{onde}: item '{ap['item']}' não existe (use o ID de um requisito ou null)")
        if not str(ap.get("descricao", "")).strip():
            A.erro(arq, None, f"{onde}: campo 'descricao' vazio")
        ev(ap, onde)

    # coerência entre as partes do JSON (cada turno chega separado; aqui é o conjunto)
    obj = d.get("objetivo")
    if "objetivo" in d and not (isinstance(obj, dict) and str(obj.get("levantamento", "")).strip()
                                and str(obj.get("entrega", "")).strip()):
        A.aviso(arq, None, "objetivo sem 'levantamento' e 'entrega' preenchidos")
    if "demanda_de_dados" in d and not isinstance(d["demanda_de_dados"], bool):
        A.erro(arq, None, "demanda_de_dados deve ser true ou false")
    for k, c in enumerate(d.get("criterios_aceite", []), 1):
        if "fase" in c:
            enum(c.get("fase"), "fase", f"critério #{k} ({c.get('requisito', '?')})")
    for r in reqs:
        if r.get("status") in ("Provisória", "Divergente", "Em aberto") and r.get("id") not in ligadas:
            A.aviso(arq, None, f"requisito {r.get('id')} está '{r.get('status')}' e nenhuma pendência aponta para ele "
                               "(campo 'requisito' da pendência)")
    for k, p in enumerate(d.get("pendencias", []), 1):
        if isinstance(p, dict) and p.get("requisito") and p["requisito"] not in ids_req:
            A.erro(arq, None, f"pendência #{k}: requisito '{p['requisito']}' não existe")

    # IDs soltos em textos livres
    def varrer(o, caminho_json="$"):
        if isinstance(o, dict):
            for kk, vv in o.items():
                if kk != "evidencias":
                    varrer(vv, f"{caminho_json}.{kk}")
        elif isinstance(o, list):
            for i, vv in enumerate(o):
                varrer(vv, f"{caminho_json}[{i}]")
        elif isinstance(o, str):
            for bid in ids_citados_texto(o, larg):
                checar_id(bid, base, prep, arq, caminho_json, A)
    varrer(d)


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="falas.json (ou transcricao-base.md) gerado por preparar_transcricao.py")
    ap.add_argument("--preparada", help="transcrição enviada à IA (saida/transcricao.md)")
    ap.add_argument("--relatorio-preparacao", help="registro das falas removidas (saida/limpeza.md)")
    ap.add_argument("--saida-relatorio", help="grava o resultado em Markdown neste arquivo")
    ap.add_argument("--sem-perda", action="append", default=[], metavar="ORIGEM=>DESTINO",
                    help="confere que todo [T-XXX] citado nos arquivos de ORIGEM (aceita curinga) também é citado "
                         "no DESTINO. Ex.: --sem-perda 'extracao-parte-*.md=>extracao-reconciliada.md'")
    ap.add_argument("saidas", nargs="*", help="saídas a conferir (.json da IA ou .md do documento)")
    a = ap.parse_args()

    A = Achados()
    base, ordem_base = ler_blocos(Path(a.base))
    if not base:
        sys.exit("Base vazia ou em formato não reconhecido.")
    larg = largura(ordem_base)
    prep = None
    verificados = [Path(a.base).name]

    if a.preparada:
        p = Path(a.preparada)
        prep, ordem_prep = ler_blocos(p)
        if not prep:
            A.erro(p.name, None, "nenhuma fala no formato [T-XXX] [HH:MM:SS] Nome: fala")
        rel = Path(a.relatorio_preparacao).read_text(encoding="utf-8") if a.relatorio_preparacao else None
        validar_preparada(base, ordem_base, prep, ordem_prep, rel, p.name, A)
        verificados.append(p.name)
        if a.relatorio_preparacao:
            rp = Path(a.relatorio_preparacao)
            for ln, linha in enumerate(rel.splitlines(), 1):
                for bid in sorted(ids_citados_texto(linha, larg)):
                    if bid not in base:
                        A.erro(rp.name, ln, f"{bid} citado não existe na transcrição base")
            verificados.append(rp.name)

    for s in a.saidas:
        p = Path(s)
        if not p.exists():
            A.erro(p.name, None, "arquivo não encontrado")
            continue
        conteudo = p.read_text(encoding="utf-8")
        if p.suffix.lower() == ".json" or re.search(r"```json", conteudo):
            validar_json(p, base, prep, larg, A)
        else:
            validar_markdown(p, base, prep, larg, A)
        verificados.append(p.name)

    for regra in a.sem_perda:
        if "=>" not in regra:
            A.erro("--sem-perda", None, f"formato inválido: {regra!r} (use ORIGEM=>DESTINO)")
            continue
        origem, destino = [x.strip() for x in regra.split("=>", 1)]
        arqs = sorted(Path().glob(origem)) if any(ch in origem for ch in "*?[") else [Path(origem)]
        pd = Path(destino)
        if not arqs or not pd.exists():
            A.erro("--sem-perda", None, f"arquivos não encontrados: {origem} / {destino}")
            continue
        ids_dest = ids_citados_texto(pd.read_text(encoding="utf-8"), larg)
        for ao in arqs:
            # ignora as linhas de cabeçalho ("Intervalo: [T-001] a [T-159]" não é evidência), onde quer que estejam
            corpo = "\n".join(l for l in ao.read_text(encoding="utf-8").splitlines() if not RE_CABECALHO.match(l))
            perdidos = sorted(ids_citados_texto(corpo, larg) - ids_dest)
            for bid in perdidos:
                A.erro(pd.name, None, f"{bid} é evidência em {ao.name} e não aparece em {pd.name} (evidência perdida na junção)")
        verificados.append(f"sem perda: {origem} → {destino}")

    rel_md = A.markdown(verificados)
    if a.saida_relatorio:
        Path(a.saida_relatorio).write_text(rel_md, encoding="utf-8")
        print(f"Relatório gravado em {a.saida_relatorio}")
    print(rel_md)
    sys.exit(1 if A.n_erros else 0)


if __name__ == "__main__":
    main()
