#!/usr/bin/env python3
"""contaminacion.py -- escáner de datos de proyecto en archivos base (spec §1).

Detecta montos hardcodeados, secretos y nombres de proyecto demo en archivos que
deberían estar limpios. Toda línea con un token de `lista_blanca.txt` se perdona.
"""
from __future__ import annotations

import re
from pathlib import Path

SUFIJOS = {".md", ".txt", ".json", ".py", ".js", ".css", ".html", ".yaml", ".yml"}

_PATRONES = (
    ("monto", re.compile(r"\$\s?\d{1,3}(?:,\d{3})+(?:\.\d{2})?")),
    ("secreto", re.compile(r"sk-[A-Za-z0-9]{16,}")),
    ("secreto", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("secreto", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("nombre", re.compile(r"\b(hidro-vigia|mentes-pinoleras)\b", re.IGNORECASE)),
)

_LISTA_BLANCA = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "lista_blanca.txt"


def _tokens_blancos() -> list[str]:
    if not _LISTA_BLANCA.exists():
        return []
    return [l.strip().lower() for l in _LISTA_BLANCA.read_text(encoding="utf-8").splitlines()
            if l.strip()]


def escanear(root, tokens_blancos: list[str] | None = None) -> list[dict]:
    root = Path(root)
    blancos = tokens_blancos if tokens_blancos is not None else _tokens_blancos()
    hallazgos: list[dict] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in SUFIJOS:
            continue
        try:
            texto = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for i, linea in enumerate(texto.splitlines(), start=1):
            bajo = linea.lower()
            if any(t and t in bajo for t in blancos):
                continue
            for patron, rx in _PATRONES:
                m = rx.search(linea)
                if m:
                    hallazgos.append({
                        "archivo": str(p.relative_to(root)),
                        "linea": i,
                        "patron": patron,
                        "evidencia": linea.strip()[:200],
                    })
                    break
    return hallazgos


if __name__ == "__main__":
    import sys
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    for h in escanear(raiz):
        print(f"{h['archivo']}:{h['linea']} [{h['patron']}] {h['evidencia']}")
