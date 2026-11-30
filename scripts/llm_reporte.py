#!/usr/bin/env python3
"""llm_reporte.py -- reporte diario de uso de IA (spec §2, §7). Solo lectura."""
from __future__ import annotations

import json
import os
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_DEFECTO = RAIZ / "audit" / "llm_calls.jsonl"
SALIDA = RAIZ / "audit" / "llm_resumen_hoy.json"


def hoy(ruta=None, fecha: str | None = None) -> dict:
    ruta = Path(ruta) if ruta else RUTA_DEFECTO
    fecha = fecha or os.environ.get("RALLY_AUDIT_FECHA") or date.today().isoformat()
    res = {"tokens_in": 0, "tokens_out": 0, "costo_usd": 0.0,
           "por_agente": {}, "fallos_rate_limit": 0, "en_cola": 0}
    if not ruta.exists():
        return res
    for linea in ruta.read_text(encoding="utf-8", errors="replace").splitlines():
        linea = linea.strip()
        if not linea:
            continue
        try:
            d = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if not str(d.get("ts", "")).startswith(fecha):
            continue
        ti, to = int(d.get("tokens_in", 0)), int(d.get("tokens_out", 0))
        costo = float(d.get("costo_usd", 0.0))
        res["tokens_in"] += ti
        res["tokens_out"] += to
        res["costo_usd"] += costo
        ag = d.get("agente", "?")
        a = res["por_agente"].setdefault(ag, {"tokens_in": 0, "tokens_out": 0, "costo_usd": 0.0})
        a["tokens_in"] += ti
        a["tokens_out"] += to
        a["costo_usd"] += costo
        if not d.get("ok", True):
            res["fallos_rate_limit"] += 1
    res["costo_usd"] = round(res["costo_usd"], 6)
    return res


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    r = hoy()
    salida = json.dumps(r, ensure_ascii=False, indent=2)
    print(salida)
    try:
        SALIDA.parent.mkdir(parents=True, exist_ok=True)
        SALIDA.write_text(salida, encoding="utf-8")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
