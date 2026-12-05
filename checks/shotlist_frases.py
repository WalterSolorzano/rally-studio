#!/usr/bin/env python3
"""
shotlist_frases.py -- Cada toma declara la frase de la voz que dispara su entrada.

El simulacro corto la imagen contra un minuto estimado y las frases quedaron
desfasadas 6-16 s en 5 de 6 tomas. La shotlist debe traer la columna `frase` con
el texto de narration.txt que abre la fila; si la voz no dice esa frase, la
imagen y el audio se separan.

Sin script/shotlist.csv no hay tomas: el check no opina y sale 0.
"""
from __future__ import annotations

import csv
import pathlib
import sys
import unicodedata

_RAIZ = pathlib.Path(__file__).resolve().parents[1]
SHOTLIST = _RAIZ / "script" / "shotlist.csv"
NARRACION = _RAIZ / "script" / "narration.txt"


def _plano(texto) -> str:
    limpio = unicodedata.normalize("NFKD", str(texto or ""))
    limpio = "".join(c for c in limpio if not unicodedata.combining(c))
    return " ".join(limpio.casefold().split())


def _leer(ruta: pathlib.Path) -> str:
    try:
        return ruta.read_text(encoding="utf-8-sig")
    except OSError:
        return ""


def revisar(ruta: pathlib.Path, narracion: str = "") -> list[str]:
    """Filas sin frase o con una frase que la voz no dice."""
    try:
        with open(ruta, newline="", encoding="utf-8-sig") as f:
            filas = list(csv.DictReader(f))
            columnas = [c.strip().lower() for c in (filas[0].keys() if filas else [])]
    except OSError as exc:
        return [f"no se puede leer {ruta}: {exc}"]
    if not filas:
        return []
    if "frase" not in columnas:
        return ["falta la columna 'frase': la shotlist no dice que voz abre cada toma"]
    narracion_plana = _plano(narracion)
    errores: list[str] = []
    for n, fila in enumerate(filas, 2):
        sid = (fila.get("id") or f"fila {n}").strip()
        frase = (fila.get("frase") or "").strip()
        if not frase:
            errores.append(f"{sid}: falta 'frase' (que palabras de la voz abren la toma)")
        elif narracion_plana and _plano(frase) not in narracion_plana:
            errores.append(f"{sid}: la frase no esta en la narracion")
    return errores


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    ruta = pathlib.Path(argv[0]) if argv else SHOTLIST
    if not ruta.exists():
        print(f"  PENDIENTE: no hay {ruta}; el proyecto no tiene shotlist.")
        return 0
    errores = revisar(ruta, _leer(NARRACION))
    for e in errores:
        print(f"ERROR: {e}")
    if not errores:
        print("OK: cada toma declara la frase de la voz que la dispara.")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
