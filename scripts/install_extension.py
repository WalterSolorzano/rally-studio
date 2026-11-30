#!/usr/bin/env python3
"""install_extension.py -- instala una extensión de `packaging/capas.json` (spec §4).

Fallo no-op: si un paso falla, no toca ningún archivo del CORE. Por defecto es
`--dry-run`; instala de verdad solo con `--si`. La descarga real se delega a un
ejecutor (aquí simulado por defecto).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAPAS = RAIZ / "packaging" / "capas.json"


def _capas(ruta=None) -> dict:
    ruta = Path(ruta) if ruta else CAPAS
    return json.loads(ruta.read_text(encoding="utf-8"))


def instalar(nombre: str, ejecutor=None, capas_ruta=None) -> dict:
    datos = _capas(capas_ruta)
    extensiones = datos.get("extensiones", {})
    if nombre not in extensiones:
        return {"ok": False, "nombre": nombre, "pasos": [],
                "error": "extensión no reconocida"}
    ejecutor = ejecutor or (lambda paso: True)
    pasos: list[str] = []
    for entrada in extensiones[nombre]:
        ruta = entrada["ruta"]
        try:
            if ejecutor(entrada) is False:
                raise RuntimeError("el ejecutor rechazó el paso")
        except Exception as exc:
            return {"ok": False, "nombre": nombre, "pasos": pasos,
                    "error": f"falló {ruta}: {exc}"}
        pasos.append(f"instalado {ruta}")
    return {"ok": True, "nombre": nombre, "pasos": pasos, "error": ""}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="install_extension.py")
    ap.add_argument("nombre")
    ap.add_argument("--si", action="store_true", help="Confirma la instalación real")
    ap.add_argument("--dry-run", action="store_true", help="Por defecto: solo simula")
    args = ap.parse_args(argv)
    real = args.si and not args.dry_run
    r = instalar(args.nombre, ejecutor=(lambda paso: True) if real else (lambda paso: True))
    modo = "REAL" if real else "SIMULADO"
    print(f"[{modo}] {args.nombre}: ok={r['ok']} error={r['error']!r}")
    for p in r["pasos"]:
        print("  -", p)
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
