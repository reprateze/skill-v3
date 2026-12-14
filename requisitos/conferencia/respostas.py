"""
requisitos.conferencia.respostas — lê a resposta do Gemini como ela vem (copiada ou baixada) e devolve os dados.

  blocos_json  separa os blocos de código JSON: aceita resposta dividida em vários blocos, bloco cortado
               no meio (CONTINUA) e resposta copiada sem as cercas ```
  juntar       junta os pedaços: listas se somam, o resto vale o primeiro que apareceu
  so_erros     do relatório do validador, só as linhas de ERRO (vão para a mensagem de correção)
"""

import json
import re

RE_FENCE = re.compile(r"^(`{3,})[^\n]*\n(.*?)^\1[ \t]*$", re.M | re.S)


def blocos_json(textos, unidade="etapa"):
    """Devolve (lista de dicts, erro). Cada bloco de código deve ser um JSON completo; se um bloco foi cortado no
    meio (CONTINUA), tenta juntá-lo com o seguinte."""
    crus = []
    for t in textos:
        fechados = list(RE_FENCE.finditer(t))
        achados = [m.group(2) for m in fechados]
        resto = t[fechados[-1].end():] if fechados else t
        aberto = re.search(r"^`{3,}[^\n]*\n(.*)\Z", resto, re.M | re.S)
        if aberto:  # último bloco sem a cerca de fechamento: resposta cortada (ou continua no próximo pedaço)
            achados.append(aberto.group(1))
        elif not fechados:  # copiou sem as cercas ```
            ini, fim = t.find("{"), t.rfind("}")
            achados = [t[ini:fim + 1]] if ini >= 0 and fim > ini else []
        crus += [a for a in achados if a.strip()]
    if not crus:
        return [], "Não achei nenhum JSON na resposta. Confira se copiou ou baixou a resposta inteira."
    dicts, pendente = [], ""
    for c in crus:
        pendente += c
        try:
            d = json.loads(pendente)
        except json.JSONDecodeError:
            continue
        if not isinstance(d, dict):
            return [], "O JSON da resposta não é um objeto { ... }."
        dicts.append(d)
        pendente = ""
    if pendente:
        try:
            json.loads(pendente)
        except json.JSONDecodeError as e:
            return [], (f"O JSON está incompleto ou inválido ({e.msg}, linha {e.lineno}). Provavelmente a resposta foi "
                        "cortada. Devolva o JSON " + ("do " if unidade == "turno" else "da ") + unidade + " dividido em vários blocos de código, cada um completo e válido.")
    return dicts, None


def juntar(dicts):
    """Listas se somam (requisitos de um bloco + do outro); o resto vale o primeiro que apareceu."""
    out = {}
    for d in dicts:
        for k, v in d.items():
            if isinstance(v, list):
                out.setdefault(k, [])
                out[k] += v
            elif k not in out or out[k] in (None, "", {}):
                out[k] = v
    return out


def so_erros(relatorio_validador: str):
    linhas = [l for l in relatorio_validador.splitlines() if l.startswith("| ERRO")]
    return "# Validação de rastreabilidade (só os erros)\n| Nível | Arquivo | Linha | Problema |\n|---|---|---|---|\n" \
        + "\n".join(linhas)
