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


def _iter_lineas(ruta, fecha):
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8", errors="replace").splitlines():
        linea = linea.strip()
        if not linea:
            continue
        try:
            d = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if str(d.get("ts", "")).startswith(fecha):
            yield d


def por_usuario(ruta=None, fecha: str | None = None) -> dict:
    """Desglose por usuario activo: tokens, costo, denegadas y espera media en cola."""
    ruta = Path(ruta) if ruta else RUTA_DEFECTO
    fecha = fecha or os.environ.get("RALLY_AUDIT_FECHA") or date.today().isoformat()
    res: dict[str, dict] = {}
    for d in _iter_lineas(ruta, fecha):
        u = d.get("usuario", "?")
        r = res.setdefault(u, {"tokens_in": 0, "tokens_out": 0, "costo_usd": 0.0,
                               "denegadas": 0, "espera_media_s": 0.0, "llamadas": 0,
                               "_espera_total": 0.0})
        r["tokens_in"] += int(d.get("tokens_in", 0))
        r["tokens_out"] += int(d.get("tokens_out", 0))
        r["costo_usd"] += float(d.get("costo_usd", 0.0))
        r["_espera_total"] += float(d.get("espera_s", 0.0))
        r["llamadas"] += 1
        if not d.get("ok", True):
            r["denegadas"] += 1
    for r in res.values():
        r["espera_media_s"] = round(r["_espera_total"] / r["llamadas"], 6) if r["llamadas"] else 0.0
        r["costo_usd"] = round(r["costo_usd"], 6)
        del r["_espera_total"]
    return res


def proyeccion(ruta=None, fecha: str | None = None, presupuesto_usd: float = 5.0,
               horas_totales: float = 24.0, ahora_hora: float | None = None) -> dict:
    """¿Al ritmo actual el presupuesto aguanta hasta el cierre del rally?

    `alerta_p1=True` cuando la proyección al cierre supera el presupuesto; el
    llamador (main) avisa al dueño por el buzón de `bloqueos.py`.
    """
    gasto = hoy(ruta, fecha)["costo_usd"]
    if ahora_hora is None:
        from datetime import datetime
        n = datetime.now()
        ahora_hora = n.hour + n.minute / 60.0 + 1e-6
    transcurridas = max(float(ahora_hora), 0.01)
    ritmo = gasto / transcurridas
    cierre = ritmo * horas_totales
    aguanta = cierre <= presupuesto_usd
    mensaje = None
    if not aguanta:
        mensaje = (f"Al ritmo actual (~${ritmo:.2f}/h) el cierre costaría ~${cierre:.2f} USD, "
                   f"por encima del presupuesto de ${presupuesto_usd:.2f}. "
                   "Bajar el uso o subir el tope.")
    return {"gasto_hoy": round(gasto, 6), "ritmo_usd_h": round(ritmo, 6),
            "proyeccion_cierre_usd": round(cierre, 6), "presupuesto_usd": presupuesto_usd,
            "horas_totales": horas_totales, "aguanta": aguanta,
            "alerta_p1": not aguanta, "mensaje": mensaje}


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
    try:
        p = proyeccion()
        destino = SALIDA.with_name("llm_proyeccion.json")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
        if p["alerta_p1"]:
            from datetime import datetime
            import bloqueos
            ahora = datetime.now()
            if bloqueos.puede_notificar(ahora, "P1"):
                bloqueos.preguntar(
                    "El costo de IA proyectado al cierre supera el presupuesto. ¿Qué hacemos?",
                    ["bajar el uso", "subir el tope", "ignorar"],
                    impacto=p["mensaje"] or "", ahora=ahora)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
