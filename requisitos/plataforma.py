"""
requisitos.plataforma — o que muda entre Windows e Linux, num lugar só: área de transferência, abrir arquivo,
pasta de downloads, tecla Enter sem travar e acentos no terminal.

Sem dependências externas. No Windows usa o PowerShell (já vem instalado) para copiar e colar.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WINDOWS = sys.platform == "win32"


def preparar_terminal():
    """Acentos sem erro no console do Windows; cores ANSI ligadas no Windows 10+."""
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if WINDOWS:
        os.system("")  # truque conhecido: liga o modo de cores (VT) do console


def _powershell(script, **kw):
    return subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                          capture_output=True, timeout=15, **kw)


def copiar(texto):
    """Põe o texto na área de transferência. Devolve True se conseguiu."""
    if WINDOWS:
        # por arquivo temporário: passar acentos pela entrada padrão do PowerShell troca a codificação
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as t:
            t.write(texto)
        try:
            r = _powershell(f"Get-Content -Raw -Encoding UTF8 -LiteralPath '{t.name}' | Set-Clipboard")
            return r.returncode == 0
        except Exception:
            return False
        finally:
            os.unlink(t.name)
    for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"]):
        if shutil.which(cmd[0]):
            try:  # wl-copy fica em segundo plano: não pode herdar a saída
                subprocess.run(cmd, input=texto, text=True, check=True, timeout=5,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            except Exception:
                pass
    return False


def colar():
    """Texto da área de transferência, ou None se não deu para ler."""
    if WINDOWS:
        try:
            r = _powershell("[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw")
            return r.stdout.decode("utf-8", errors="replace") if r.returncode == 0 else None
        except Exception:
            return None
    for cmd in (["wl-paste", "--no-newline"], ["xclip", "-selection", "clipboard", "-o"]):
        if shutil.which(cmd[0]):
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0:
                return r.stdout
    return None


def abrir(alvo):
    """Abre o arquivo no programa padrão do sistema (Bloco de Notas, Word, editor...)."""
    try:
        if WINDOWS:
            os.startfile(str(alvo))
        elif shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", str(alvo)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        pass


def pasta_downloads():
    if os.environ.get("DEMO_DOWNLOADS"):
        return Path(os.environ["DEMO_DOWNLOADS"])
    if WINDOWS:
        try:  # a pasta Downloads pode ter sido movida (ex.: para o OneDrive da empresa)
            import winreg
            chave = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, chave) as k:
                valor, _ = winreg.QueryValueEx(k, "{374DE290-123F-4565-9164-39C4925E467B}")
            return Path(os.path.expandvars(valor))
        except Exception:
            pass
    elif shutil.which("xdg-user-dir"):
        r = subprocess.run(["xdg-user-dir", "DOWNLOAD"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip() and Path(r.stdout.strip()) != Path.home():
            return Path(r.stdout.strip())
    return Path.home() / "Downloads"


def esperar_enter(segundos):
    """Espera até `segundos` por um Enter sem travar o resto.
    Devolve True (apertou Enter), False (não apertou) ou None (entrada fechada)."""
    if WINDOWS:
        import msvcrt
        import time
        fim = time.monotonic() + segundos
        while time.monotonic() < fim:
            while msvcrt.kbhit():
                if msvcrt.getwch() in ("\r", "\n"):
                    print()
                    return True
            time.sleep(0.05)
        return False
    import select
    pronto, _, _ = select.select([sys.stdin], [], [], segundos)
    if not pronto:
        return False
    return True if sys.stdin.readline() else None
