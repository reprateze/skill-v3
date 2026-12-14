#!/usr/bin/env python3
"""Converte o levantamento-requisitos.md em .docx (Word), sem dependências Python.

Caminho: Markdown -> HTML (conversor próprio, cobre o que o requisitos.documento.gerador gera: títulos,
tabelas, listas, negrito, `código`, linha horizontal) -> .docx pelo LibreOffice.

Uso:  python -m requisitos.documento.word levantamento-requisitos.md [--saida pasta]
Quando houver o modelo de Word da empresa, trocar o CSS abaixo pelo estilo dele
(ou passar o .docx gerado pelo modelo).
"""
import argparse, html, re, shutil, subprocess, sys, tempfile
from pathlib import Path

CSS = """
body { font-family: Calibri, Arial, sans-serif; font-size: 10.5pt; }
h1 { font-size: 18pt; color: #1F3864; }
h2 { font-size: 13.5pt; color: #1F3864; border-bottom: 1px solid #1F3864; margin-top: 18pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0; }
th { background: #D9E2F3; font-weight: bold; }
th, td { border: 1px solid #8EA9DB; padding: 3pt; vertical-align: top; font-size: 9pt; }
code { font-family: Consolas, monospace; font-size: 9pt; }
"""

def inline(txt: str) -> str:
    partes = re.split(r"(`[^`]+`)", txt)              # código primeiro, para não formatar dentro dele
    out = []
    for p in partes:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f"<font face=\"Consolas\" color=\"#2F5496\">{html.escape(p[1:-1])}</font>")
        else:
            p = html.escape(p)
            p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
            out.append(p)
    return "".join(out)

def celulas(linha: str):
    linha = linha.strip().strip("|")
    # divide em | que não esteja dentro de `código`
    cels, atual, em_codigo = [], "", False
    for ch in linha:
        if ch == "`": em_codigo = not em_codigo
        if ch == "|" and not em_codigo:
            cels.append(atual.strip()); atual = ""
        else:
            atual += ch
    cels.append(atual.strip())
    return cels

def md_para_html(md: str) -> str:
    linhas, out, i = md.splitlines(), [], 0
    pilha = []                                         # níveis de lista abertos (indentação)
    def fecha_listas(ate=-1):
        while pilha and pilha[-1] > ate:
            pilha.pop(); out.append("</ul>")
    while i < len(linhas):
        l = linhas[i]
        if l.strip().startswith("|") and i + 1 < len(linhas) and re.match(r"^\s*\|[\s:\-|]+\|\s*$", linhas[i + 1]):
            fecha_listas()
            out.append('<table width="100%" border="1" cellpadding="3"><tr>' + "".join(f"<th>{inline(c)}</th>" for c in celulas(l)) + "</tr>")
            i += 2
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in celulas(linhas[i])) + "</tr>")
                i += 1
            out.append("</table>"); continue
        m = re.match(r"^(#{1,6})\s+(.*)", l)
        if m:
            fecha_listas(); n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif (m := re.match(r"^(\s*)[-*]\s+(.*)", l)):
            ind = len(m.group(1))
            if not pilha or ind > pilha[-1]:
                pilha.append(ind); out.append("<ul>")
            else:
                fecha_listas(ind)
            out.append(f"<li>{inline(m.group(2))}</li>")
        elif re.match(r"^\s*-{3,}\s*$", l):
            fecha_listas(); out.append("<hr>")
        elif l.strip():
            fecha_listas()
            # cabeçalho com vários campos em negrito na mesma linha: separa um por linha
            l = re.sub(r"\s+(\*\*Base utilizada:\*\*)", r"\n\1", l)
            out.append("".join(f"<p>{inline(x)}</p>" for x in l.split("\n")))
        else:
            fecha_listas()
        i += 1
    fecha_listas()
    return out

def achar_libreoffice():
    achado = shutil.which("soffice") or shutil.which("libreoffice")
    if achado:
        return achado
    for base in (r"C:\Program Files\LibreOffice", r"C:\Program Files (x86)\LibreOffice"):
        exe = Path(base) / "program" / "soffice.exe"
        if exe.exists():
            return str(exe)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown"); ap.add_argument("--saida", help="pasta de saída (padrão: a do .md)")
    a = ap.parse_args()
    md = Path(a.markdown)
    saida = Path(a.saida) if a.saida else md.parent
    titulo = md.stem
    corpo = "\n".join(md_para_html(md.read_text(encoding="utf-8")))
    doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{titulo}</title><style>{CSS}</style></head><body>{corpo}</body></html>'
    final = (saida / f"{titulo}.docx").resolve()
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / f"{titulo}.html"; h.write_text(doc, encoding="utf-8")
        soffice = achar_libreoffice()
        if soffice:
            r = subprocess.run([soffice, "--headless", "--convert-to", "docx:MS Word 2007 XML", "--outdir", str(final.parent), str(h)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            detalhe = r.stdout + r.stderr
        elif sys.platform == "win32":
            # sem LibreOffice: o próprio Word abre o HTML e salva como .docx (formato 16)
            ps = ("$w = New-Object -ComObject Word.Application; $w.Visible = $false; "
                  f"$d = $w.Documents.Open('{h}'); $d.SaveAs2('{final}', 16); $d.Close(); $w.Quit()")
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            detalhe = r.stdout + r.stderr
        else:
            sys.exit("Nem LibreOffice nem Word encontrados para gerar o .docx.")
    if not final.exists():
        sys.exit(f"Falha na conversão:\n{detalhe}")
    print(f"Gerado: {final.name}")

if __name__ == "__main__":
    main()
