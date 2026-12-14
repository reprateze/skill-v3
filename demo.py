#!/usr/bin/env python3
"""Atalho para a demonstração: python demo.py exemplo | nova REUNIAO.txt | gravada | onde ...
O código fica em requisitos/ao_vivo.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from requisitos.ao_vivo import main  # noqa: E402

if __name__ == "__main__":
    main()
