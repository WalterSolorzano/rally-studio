#!/usr/bin/env python3
"""
escena3d_comprensible.py -- Una toma 3D debe responder tres preguntas.

El simulacro mostro el peor fallo del 3D: ensenaba muchas piezas a la vez y el
jurado no podia responder que es, como funciona y donde va. Una toma que no
declara esas tres respuestas no se renderiza. Ademas el producto ocupa 55-75 %
del cuadro, no lleva texto rotulado dentro del render, y declara la frase de la
voz que dispara su entrada (si no, la voz dice una cosa y la imagen muestra otra).

Lee script/escenas3d.json (o la ruta que se le pase), una lista de tomas:
  { "id": "S04", "que_es": "...", "como_funciona": "...", "donde_va": "...",
    "producto_pct": 62, "texto_en_render": false, "frase": "..." }

Sin archivo no hay tomas 3D: el check no opina y sale 0.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unicodedata

_RAIZ = pathlib.Path(__file__).resolve().parents[1]
ESPEC = _RAIZ / "script" / "escenas3d.json"
NARRACION = _RAIZ / "script" / "narration.txt"

_REQUERIDOS = ("que_es", "como_funciona", "donde_va", "frase")
_PCT_MIN, _PCT_MAX = 55, 75


def _plano(texto) -> str:
    """Minusculas, sin acentos y sin espacios de mas: la frase se compara por lo que se oye."""
    limpio = unicodedata.normalize("NFKD", str(texto or ""))
    limpio = "".join(c for c in limpio if not unicodedata.combining(c))
    return " ".join(limpio.casefold().split())


def revisar(tomas, narracion: str = "") -> list[str]:
    """Errores de comprension de las tomas 3D; lista vacia = todas se entienden."""
    errores: list[str] = []
    if not isinstance(tomas, list):
        return ["escenas3d.json debe ser una lista de tomas"]
    narracion_plana = _plano(narracion)
    for i, t in enumerate(tomas, 1):
        if not isinstance(t, dict):
            errores.append(f"toma {i}: no es un objeto")
            continue
        sid = t.get("id") or f"#{i}"
        for campo in _REQUERIDOS:
            if not str(t.get(campo) or "").strip():
                errores.append(
                    f"toma {sid}: falta '{campo}' (que es, como funciona, donde va, "
                    "o la frase que la dispara)"
                )
        try:
            pct = float(t.get("producto_pct"))
        except (TypeError, ValueError):
            errores.append(f"toma {sid}: producto_pct no es un numero")
        else:
            if not (_PCT_MIN <= pct <= _PCT_MAX):
                errores.append(
                    f"toma {sid}: producto_pct={pct:g} fuera de {_PCT_MIN}-{_PCT_MAX} %"
                )
        if t.get("texto_en_render") is not False:
            errores.append(f"toma {sid}: el render no puede llevar texto rotulado")
        frase = str(t.get("frase") or "").strip()
        if frase and narracion_plana and _plano(frase) not in narracion_plana:
            errores.append(
                f"toma {sid}: la frase no esta en la narracion "
                "(la voz dice una cosa y la imagen muestra otra)"
            )
    return errores


def _leer(ruta: pathlib.Path) -> str:
    try:
        return ruta.read_text(encoding="utf-8-sig")
    except OSError:
        return ""


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    ruta = pathlib.Path(argv[0]) if argv else ESPEC
    if not ruta.exists():
        print(f"  PENDIENTE: no hay {ruta}; el proyecto no usa tomas 3D.")
        return 0
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ERROR: no se puede leer {ruta}: {exc}")
        return 1
    errores = revisar(datos, _leer(NARRACION))
    for e in errores:
        print(f"ERROR: {e}")
    if not errores:
        print(f"OK: {len(datos)} tomas 3D explican que es, como funciona y donde va.")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
