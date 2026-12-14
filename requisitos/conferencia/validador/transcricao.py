"""
requisitos.conferencia.validador.transcricao — confere a transcrição enviada à IA contra a base:
nenhuma fala alterada, só ruído removido.
"""


from .leitura import Achados, id_num, ids_citados_texto, largura
from .texto import NEGACOES, NUMEROS_POR_EXTENSO, contar_palavras, marcadores, numeros, palavras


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
