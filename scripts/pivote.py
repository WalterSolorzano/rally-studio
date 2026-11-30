#!/usr/bin/env python3
"""pivote.py -- pivote limpio: guarda el brief en audit/pivots y reinicia compuertas.

Prohibido el "modo dual": si existe un `brief_alt.json` hermano, aborta.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRIEF = RAIZ / "brief.json"
DEST = RAIZ / "audit" / "pivots"


def validar_modo_dual(ruta_brief) -> None:
    ruta_brief = Path(ruta_brief)
    alt = ruta_brief.with_name("brief_alt.json")
    if alt.exists():
        raise ValueError(
            f"modo dual prohibido: existe {alt.name}. Deja un solo brief antes de pivotar."
        )


def snapshot(ruta_brief, dest_dir, sello: str | None = None) -> Path:
    ruta_brief = Path(ruta_brief)
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    base = sello or datetime.now().strftime("%Y%m%d-%H%M%S")
    destino = dest_dir / f"{base}_brief.json"
    n = 2
    while destino.exists():
        destino = dest_dir / f"{base}-{n}_brief.json"
        n += 1
    shutil.copy2(ruta_brief, destino)
    return destino


def reiniciar_compuertas(ruta_brief=BRIEF) -> list[str]:
    ruta_brief = Path(ruta_brief)
    validar_modo_dual(ruta_brief)
    datos = json.loads(ruta_brief.read_text(encoding="utf-8"))
    compuertas = sorted(k for k in datos if k.startswith("has_"))
    for k in compuertas:
        datos[k] = False
    ruta_brief.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    return compuertas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pivote.py", description="Pivote limpio del brief.")
    ap.add_argument("--brief", default=str(BRIEF))
    ap.add_argument("--dest", default=str(DEST))
    ap.add_argument("--dry-run", action="store_true", help="Muestra el plan sin escribir")
    args = ap.parse_args(argv)
    ruta = Path(args.brief)
    validar_modo_dual(ruta)
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    compuertas = sorted(k for k in datos if k.startswith("has_"))
    if args.dry_run:
        print(f"Snapshot de {ruta} -> {args.dest}/<sello>_brief.json")
        print("Compuertas a reiniciar:", ", ".join(compuertas) or "(ninguna)")
        return 0
    destino = snapshot(ruta, args.dest)
    reiniciadas = reiniciar_compuertas(ruta)
    print(f"Snapshot: {destino}")
    print("Compuertas reiniciadas:", ", ".join(reiniciadas) or "(ninguna)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
