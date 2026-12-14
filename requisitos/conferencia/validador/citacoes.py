"""
requisitos.conferencia.validador.citacoes — confere cada ID [T-XXX], horário e citação literal
(Markdown e itens do JSON).
"""

import re

from .leitura import ids_citados_texto, normalizar_id
from .texto import RE_ASPAS, RE_CABECALHO, RE_ID, RE_ID_HORA, norm, palavras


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
