"""
requisitos.conferencia.validador — validador determinístico entre as etapas do fluxo.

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
  python -m requisitos.conferencia.validador --base saida/falas.json \
      --preparada saida/transcricao.md --relatorio-preparacao saida/limpeza.md \
      requisitos.json levantamento-requisitos.md \
      --saida-relatorio validacao.md

Código de saída: 0 sem erros, 1 com erros (avisos não falham).
Sem dependências externas.
"""

import argparse
import re
import sys
from pathlib import Path

from .citacoes import validar_markdown
from .estrutura import validar_json
from .leitura import Achados, ids_citados_texto, largura, ler_blocos
from .texto import RE_CABECALHO
from .transcricao import validar_preparada


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="falas.json (ou transcricao-base.md) gerado por requisitos.preparacao.transcricao")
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
