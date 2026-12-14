"""
requisitos.conferencia.validador.estrutura — confere o JSON das etapas: listas fechadas, IDs
de requisito, coerência (status x pendência, requisito sem critério, apontamentos da revisão).
"""

import json
import re

from .citacoes import checar_citacao, checar_id, texto_bloco
from .leitura import ids_citados_texto
from .texto import ENUMS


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
        reqs = []  # turno de critérios conferido sozinho (o fluxo confere o conjunto depois)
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
