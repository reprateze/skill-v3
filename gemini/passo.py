#!/usr/bin/env python3
"""
passo.py — faz a ponte entre a habilidade do Gemini (requisitos-extracao) e os scripts locais.

O fluxo tem UMA conversa no Gemini, em três turnos. A IA lê a reunião uma vez:
  turno 1  contexto, objetivo, requisitos e pendências
  turno 2  critérios de aceite
  turno 3  escopo e cobertura do roteiro
Depois de cada turno, este script:
  1. guarda a resposta bruta em respostas/;
  2. separa os blocos JSON (aceita a resposta dividida em vários blocos ou com CONTINUA) e junta;
  3. roda o resolvedor (troca {"trecho": ...} por ID e horário da fala) e o validador no conjunto até aqui;
  4. se der erro: grava correcao.txt (e copia) com a mensagem para colar NA MESMA conversa;
  5. depois do turno 3: grava requisitos.json, falas-sem-citacao.md, validacao.md e o documento (Markdown e Word).

Comandos (a resposta pode ser arquivo ou "-" para ler da entrada padrão):
  python gemini/passo.py 0 TRANSCRICAO [--nome "Nome da reunião"]   Etapa 0 (script): numera e limpa
  python gemini/passo.py anonimizar                                  depois de preencher participantes.md e sigilosos.txt
  python gemini/passo.py 1 RESPOSTA...                              turno 1 (requisitos e pendências)
  python gemini/passo.py 2 RESPOSTA...                              turno 2 (critérios de aceite)
  python gemini/passo.py 3 RESPOSTA...                              turno 3 (escopo e cobertura) e documento final
  python gemini/passo.py documento                                   remonta o documento a partir dos turnos aprovados
  python gemini/passo.py status                                      o que já foi feito e o que falta

Privacidade: nada vai para o Gemini antes do "anonimizar" (nomes viram papéis, termos sigilosos viram <MARCADOR>).
Os originais ficam em privado/ (nunca anexe). No fim sai também o documento com os termos reais (-nomes-reais).
Opção --pasta (padrão: ./execucao-gemini). Coloque o roteiro como roteiro.md (ou .txt/.docx/.pdf) dentro da pasta.
Sem dependências externas.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import sistema  # noqa: E402  (área de transferência e terminal, Windows ou Linux)

PREPARAR = RAIZ / "preparar_transcricao.py"
RESOLVER = RAIZ / "resolver_evidencias.py"
VALIDAR = RAIZ / "validar_rastreabilidade.py"
ANONIMIZAR = RAIZ / "anonimizar.py"
PONTOS = RAIZ / "buscar_pontos_chave.py"
DOCUMENTO = RAIZ / "gerar_documento.py"
EXPORTAR = RAIZ / "exportar_docx.py"
LIMITE_TESTADO_SEG = 2 * 3600  # acima disso o fluxo funciona, mas não foi medido contra gabarito

HABILIDADE = "requisitos-extracao"
TURNOS = {
    1: ("requisitos e pendências", ["contexto", "requisitos", "pendencias"], "turno-1.json"),
    2: ("critérios de aceite", ["criterios_aceite"], "turno-2.json"),
    3: ("escopo e cobertura do roteiro", ["escopo", "cobertura_roteiro"], "turno-3.json"),
}
SAIDAS_FINAIS = ("requisitos.json", "validacao.md", "falas-sem-citacao.md", "levantamento-requisitos.md",
                 "levantamento-requisitos.docx", "levantamento-requisitos-nomes-reais.md",
                 "levantamento-requisitos-nomes-reais.docx")
RE_FENCE = re.compile(r"^(`{3,})[^\n]*\n(.*?)^\1[ \t]*$", re.M | re.S)

MSG_CORRECAO = (
    "O script local apontou problemas no turno {n}. Corrija SOMENTE os itens abaixo, copiando os trechos "
    "literalmente da transcricao.md anexada, e devolva o JSON COMPLETO do turno {n} no mesmo formato "
    "(linha ARQUIVO: turno-{n}.json + bloco de código). Não resuma nem omita o que já estava certo.\n\n"
)


class Fluxo:
    def __init__(self, pasta: Path):
        self.p = pasta
        self.saida = pasta / "saida"

    def roteiro(self):
        return sorted(self.p.glob("roteiro.*")) + sorted(self.p.glob("glossario.*"))

    def turno_ok(self, n):
        return (self.p / TURNOS[n][2]).exists()

    def enviar(self, arquivos):
        destino = self.p / "enviar"
        if destino.exists():
            shutil.rmtree(destino)
        destino.mkdir(parents=True)
        for a in arquivos:
            shutil.copy(a, destino / a.name)
        print(f"\n>>> PRÓXIMO: conversa NOVA no Gemini, com @{HABILIDADE} no pedido, anexando os arquivos de:\n    {destino}")
        for a in sorted(destino.iterdir()):
            print(f"      - {a.name}")
        if not self.roteiro():
            print("    (sem roteiro.* na pasta: a cobertura do roteiro fica vazia)")


def rodar(cmd, cwd):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8"] + [str(c) for c in cmd], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def para_seg(h):
    n = [int(x) for x in h.split(":")] if h else []
    return n[0] * 3600 + n[1] * 60 + n[2] if len(n) == 3 else None


# ------------------------------------------------------------------ respostas da IA


def ler_respostas(caminhos, f: Fluxo, rotulo):
    textos = [sys.stdin.read() if c == "-" else Path(c).read_text(encoding="utf-8-sig") for c in caminhos]
    pasta = f.p / "respostas"
    pasta.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    (pasta / f"{rotulo}-{marca}.txt").write_text("\n\n=====\n\n".join(textos), encoding="utf-8")
    return textos


def blocos_json(textos):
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
                        "cortada. Devolva o JSON do turno dividido em vários blocos de código, cada um completo e válido.")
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


def correcao(f: Fluxo, n, relatorio: str):
    texto = MSG_CORRECAO.format(n=n) + relatorio.strip() + "\n"
    (f.p / "correcao.txt").write_text(texto, encoding="utf-8")
    copiou = " (já copiada para a área de transferência)" if sistema.copiar(texto) else ""
    print(f"\n!!! Deu erro. Cole na MESMA conversa do Gemini a mensagem de {f.p / 'correcao.txt'}{copiou}.")
    print("    Depois rode este mesmo comando de novo com a nova resposta.")


def so_erros(relatorio_validador: str):
    linhas = [l for l in relatorio_validador.splitlines() if l.startswith("| ERRO")]
    return "# Validação de rastreabilidade (só os erros)\n| Nível | Arquivo | Linha | Problema |\n|---|---|---|---|\n" \
        + "\n".join(linhas)


def validar(f: Fluxo, arquivos, rotulo, extra=()):
    cod, out = rodar([VALIDAR, "--base", "saida/falas.json", "--preparada", "saida/transcricao.md",
                      "--relatorio-preparacao", "saida/limpeza.md"] + list(arquivos) + list(extra), f.p)
    resumo = re.search(r"Resultado: .*", out)
    print(f"Validador ({rotulo}): {resumo.group(0).replace('**', '') if resumo else out[-300:]}")
    return cod, out


def mostrar_avisos(relatorio_validador: str):
    """Avisos que o analista precisa ver (não bloqueiam): requisito em aberto sem pendência ligada."""
    avisos = [l.split("|")[4].strip() for l in relatorio_validador.splitlines()
              if l.startswith("| AVISO") and "nenhuma pendência aponta" in l]
    if avisos:
        print(f"    Aviso: {len(avisos)} requisito(s) em aberto sem pendência ligada (entram no Anexo A):")
        for av in avisos[:6]:
            print(f"      - {av.split(' e nenhuma')[0]}")


def conjunto(f: Fluxo, ate, rascunho=None):
    """Junta os turnos aprovados até 'ate'. rascunho: o turno 'ate' ainda em conferência (em rascunhos/)."""
    def arq(n):
        return rascunho if (rascunho and n == ate) else f.p / TURNOS[n][2]
    dicts = [json.loads(arq(n).read_text(encoding="utf-8")) for n in range(1, ate + 1) if arq(n).exists()]
    d = juntar(dicts)
    d.pop("turno", None)
    d["reuniao"] = json.loads((f.saida / "falas.json").read_text(encoding="utf-8"))["reuniao"]
    return d


# ------------------------------------------------------------------ etapas


def etapa0(f: Fluxo, a):
    cmd = [PREPARAR, Path(a.args[0]).resolve(), "--saida", f.saida]
    if a.nome:
        cmd += ["--nome-reuniao", a.nome]
    f.p.mkdir(parents=True, exist_ok=True)
    cod, out = rodar(cmd, f.p)
    print(out)
    if cod != 0:
        sys.exit(1)
    shutil.copy(f.saida / "participantes.md", f.p / "participantes.md")
    blocos = json.loads((f.saida / "falas.json").read_text(encoding="utf-8"))["falas"]
    seg = [s for s in (para_seg(b["inicio"]) for b in blocos) if s is not None]
    if seg and seg[-1] > LIMITE_TESTADO_SEG:
        print(f"AVISO: reunião com mais de 2h ({blocos[-1]['inicio']}). O fluxo roda igual (a IA lê tudo de uma vez), "
              "mas só foi medido contra gabarito em reuniões de até 1h30: revise com mais cuidado.")
    cod, out = rodar([ANONIMIZAR, f.p, "--sugerir"], f.p)
    print(out)
    print(f"\n>>> PRIVACIDADE (antes de qualquer envio ao Gemini), na pasta {f.p}:")
    print("    1. participantes.md: troque cada 'A confirmar' pelo papel/área da pessoa (ex.: Diretor Comercial (Empresa X))")
    print("    2. sigilosos.txt: tire o '# ' dos termos sigilosos (empresas, clientes, pessoas de fora) ou acrescente outros")
    print("    Depois: python gemini/passo.py anonimizar")


def anonimizar(f: Fluxo, a):
    cod, out = rodar([ANONIMIZAR, f.p], f.p)
    print(out)
    if cod != 0:
        sys.exit(1)
    shutil.copy(f.saida / "transcricao.md", f.p / "transcricao.md")
    f.enviar([f.p / "transcricao.md", f.p / "participantes.md"] + f.roteiro())
    print("    Depois: python gemini/passo.py 1 resposta.txt")


def turno(f: Fluxo, n, a):
    nome, chaves, arquivo = TURNOS[n]
    for anterior in range(1, n):
        if not f.turno_ok(anterior):
            sys.exit(f"O turno {anterior} ainda não passou na conferência. Termine-o antes do turno {n}.")
    dicts, erro = blocos_json(ler_respostas(a.args, f, f"turno-{n}"))
    if erro:
        correcao(f, n, erro)
        return
    d = juntar(dicts)
    faltam = [k for k in chaves if not isinstance(d.get(k), list)]
    if n == 1:
        if not isinstance(d.get("objetivo"), dict):
            faltam.append("objetivo (objeto com levantamento e entrega)")
        if not isinstance(d.get("demanda_de_dados"), bool):
            faltam.append("demanda_de_dados (true ou false)")
    if faltam:
        outro = d.get("turno")
        dica = f" A resposta parece ser do turno {outro}." if outro and outro != n else ""
        correcao(f, n, f"Faltou no JSON do turno {n}: {', '.join(faltam)}.{dica}")
        return
    (f.p / "rascunhos").mkdir(exist_ok=True)
    rasc = f.p / "rascunhos" / arquivo
    rasc.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    resolvido = f.p / "rascunhos" / ("resolvido-" + arquivo)
    resolvido.unlink(missing_ok=True)
    cod, out = rodar([RESOLVER, rasc, "--base", "saida/transcricao.md", "--saida", resolvido.relative_to(f.p),
                      "--saida-relatorio", "correcao-resolvedor.md"], f.p)
    print(f"Resolvedor: {out.splitlines()[0] if out else ''}")
    if cod != 0:
        correcao(f, n, out)
        return
    # confere o conjunto até aqui (critério aponta para requisito do turno 1, etc.)
    parcial = f.p / "rascunhos" / "conjunto.json"
    parcial.write_text(json.dumps(conjunto(f, n, resolvido), ensure_ascii=False, indent=2), encoding="utf-8")
    cod, out = validar(f, [parcial.relative_to(f.p)], f"turnos 1 a {n}" if n > 1 else "turno 1")
    if cod != 0:
        correcao(f, n, so_erros(out))
        com_erro = f.p / "rascunhos" / "com-erro"
        com_erro.mkdir(exist_ok=True)
        shutil.move(str(resolvido), str(com_erro / arquivo))  # reprovado não substitui o que já estava aprovado
        return
    shutil.move(str(resolvido), str(f.p / arquivo))
    print(f"Turno {n} ({nome}) OK.")
    if n == 1:
        mostrar_avisos(out)
    for depois in range(n + 1, 4):  # refez um turno: os seguintes foram feitos sobre a versão antiga
        velho = f.p / TURNOS[depois][2]
        if velho.exists():
            substituidos = f.p / "rascunhos" / "substituidos"
            substituidos.mkdir(exist_ok=True)
            shutil.move(str(velho), str(substituidos / velho.name))
            print(f"    (o turno {depois} anterior foi para rascunhos/substituidos: peça-o de novo ao Gemini)")
    for velho in SAIDAS_FINAIS:
        if n < 3 and (f.p / velho).exists():
            (f.p / velho).unlink()
    if n < 3:
        print(f"\n>>> PRÓXIMO: na MESMA conversa do Gemini, peça o turno {n + 1} ({TURNOS[n + 1][0]}).")
        print(f"    Depois: python gemini/passo.py {n + 1} resposta.txt")
        return
    documento(f, a)


def documento(f: Fluxo, a):
    if not all(f.turno_ok(n) for n in TURNOS):
        sys.exit("Faltam turnos aprovados: rode python gemini/passo.py status.")
    (f.p / "requisitos.json").write_text(json.dumps(conjunto(f, 3), ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8")
    cod, out = validar(f, ["requisitos.json"], "conjunto final", ["--saida-relatorio", "validacao.md"])
    if cod != 0:
        print(so_erros(out))
        sys.exit("O conjunto final tem erro (veja acima). Corrija o turno indicado e rode o turno de novo.")
    cod, out = rodar([PONTOS, "--transcricao", "saida/transcricao.md", "--json", "requisitos.json",
                      "--saida", "falas-sem-citacao.md"], f.p)
    print(f"Revisão: {out}")
    cod, out = rodar([DOCUMENTO, "requisitos.json", "--saida", "levantamento-requisitos.md",
                      "--validacao", "validacao.md", "--revisao", "falas-sem-citacao.md",
                      "--transcricao", "saida/transcricao.md"], f.p)
    print(out)
    if cod != 0:
        sys.exit(1)
    cod, out = validar(f, ["levantamento-requisitos.md"], "documento")
    if cod != 0:
        print("    ATENÇÃO: o documento tem referência que não bate com a transcrição; veja:\n" + so_erros(out))
    print(f"\n>>> PRONTO: {f.p / 'levantamento-requisitos.md'}")
    cod, out = rodar([EXPORTAR, "levantamento-requisitos.md"], f.p)
    print("    " + (out if cod == 0 else "Word (.docx) não gerado: " + out))
    if (f.p / "privado" / "mapa.json").exists():  # versão com os termos sigilosos de volta (fica só no computador)
        cod, out = rodar([ANONIMIZAR, f.p, "--restaurar", "levantamento-requisitos.md"], f.p)
        if cod == 0:
            cod2, _ = rodar([EXPORTAR, "levantamento-requisitos-nomes-reais.md"], f.p)
            print("    Com os termos reais (não compartilhe fora da empresa): levantamento-requisitos-nomes-reais.md"
                  + (" e .docx" if cod2 == 0 else ""))
    print("    Revise começando pelo Anexo A e pelo falas-sem-citacao.md.")


def status(f: Fluxo, a):
    itens = [("Etapa 0 (script)", f.saida / "falas.json"), ("Privacidade", f.p / "privado" / "mapa.json")]
    itens += [(f"Turno {n}: {TURNOS[n][0]}", f.p / TURNOS[n][2]) for n in TURNOS]
    itens += [("Documento", f.p / "levantamento-requisitos.md")]
    for rot, c in itens:
        print(f"[{'x' if c.exists() else ' '}] {rot}")


def main():
    sistema.preparar_terminal()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("etapa", choices=["0", "anonimizar", "1", "2", "3", "documento", "status"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--pasta", default="execucao-gemini", help="pasta de trabalho (padrão: ./execucao-gemini)")
    ap.add_argument("--nome", help="nome da reunião (etapa 0)")
    a = ap.parse_args()
    f = Fluxo(Path(a.pasta).resolve())
    if a.etapa in ("0", "1", "2", "3") and not a.args:
        ap.error(f"a etapa {a.etapa} precisa de um arquivo (ou '-'); veja o uso no topo do arquivo")
    if a.etapa in ("1", "2", "3"):
        return turno(f, int(a.etapa), a)
    {"0": etapa0, "anonimizar": anonimizar, "documento": documento, "status": status}[a.etapa](f, a)


if __name__ == "__main__":
    main()
