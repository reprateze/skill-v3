"""
requisitos.preparacao.falas — junta falas seguidas da mesma pessoa e numera cada fala (T-001, T-002...).
Microfone de sala e falante anonimizado nunca são juntados.
"""

import re

from .leitura import limpar_espacos, para_hhmmss


# ---------------------------------------------------------------- montagem


RE_SALA = re.compile(r"\b(sala|room|reuni[aã]o|audit[oó]rio|meeting)\b", re.I)
FALANTES_COMPARTILHADOS = set()


def eh_compartilhado(nome: str) -> bool:
    return nome in FALANTES_COMPARTILHADOS or bool(RE_SALA.search(nome or ""))


def eh_marcador(nome: str) -> bool:
    return bool(re.fullmatch(r"\s*(<[A-Z][A-Z0-9_]*>|\[REDACTED\])\s*", nome or ""))


def juntar_em_blocos(eventos, max_seg, avisos):
    blocos = []
    ultimo_ini = None
    for ini, fim, falante, fala in eventos:
        if ini is not None and ultimo_ini is not None and ini < ultimo_ini:
            avisos.append(
                f"Horário fora de ordem na origem ({para_hhmmss(ini)} após {para_hhmmss(ultimo_ini)}); "
                f"mantida a ordem original do arquivo."
            )
        if ini is not None:
            ultimo_ini = ini
        b = blocos[-1] if blocos else None
        # Falante anonimizado (<PERSON>, [REDACTED]...) pode ser outra pessoa: nunca juntar.
        # Microfone de sala (várias pessoas no mesmo nome): também nunca juntar.
        mesmo = (b is not None and b["falante"] == falante
                 and not eh_marcador(falante) and not eh_compartilhado(falante))
        dentro_limite = (
            b is not None
            and (b["inicio_seg"] is None or ini is None or ini - b["inicio_seg"] < max_seg)
        )
        if mesmo and dentro_limite:
            b["texto"] = b["texto"] + " " + fala
            if fim is not None:
                b["fim_seg"] = fim
        else:
            blocos.append({"falante": falante, "inicio_seg": ini, "fim_seg": fim, "texto": fala})
    largura = 3 if len(blocos) <= 999 else 4
    for n, b in enumerate(blocos, 1):
        b["id"] = f"T-{n:0{largura}d}"
        b["inicio"] = para_hhmmss(b["inicio_seg"])
        b["fim"] = para_hhmmss(b["fim_seg"])
        b["texto"] = limpar_espacos(b["texto"])
    return blocos


def linha_bloco(b):
    h = f" [{b['inicio']}]" if b["inicio"] else ""
    return f"[{b['id']}]{h} {b['falante']}: {b['texto']}"


def cabecalho(nome_reuniao, blocos, titulo, extra=""):
    participantes = list(dict.fromkeys(b["falante"] for b in blocos))
    com_h = [b for b in blocos if b["inicio"]]
    dur = f"{com_h[0]['inicio']} a {com_h[-1]['inicio']}" if com_h else "sem horários na origem"
    return (
        f"# {titulo}\n"
        f"Reunião: {nome_reuniao}\n"
        f"Participantes: {', '.join(participantes)}\n"
        f"Duração: {dur}\n"
        f"Falas: {len(blocos)} ({blocos[0]['id']} a {blocos[-1]['id']})\n"
        f"{extra}"
        f"<!-- IDs [T-XXX] gerados por script. Não renumerar, não juntar nem dividir falas. -->\n\n"
    )
