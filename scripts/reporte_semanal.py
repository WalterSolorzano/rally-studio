#!/usr/bin/env python3
"""reporte_semanal.py -- reporte semanal de mantenimiento (spec §7). Solo lectura."""
from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _commits(raiz: Path, desde: str, hasta: str) -> int:
    try:
        r = subprocess.run(
            ["git", "log", f"--since={desde}", f"--until={hasta} 23:59:59",
             "--oneline"], cwd=str(raiz), capture_output=True, text=True, timeout=30)
        return len([l for l in (r.stdout or "").splitlines() if l.strip()])
    except Exception:
        return 0


def _costo_llm(raiz: Path, desde: str, hasta: str) -> float:
    p = raiz / "audit" / "llm_calls.jsonl"
    if not p.exists():
        return 0.0
    total = 0.0
    for linea in p.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(linea)
        except json.JSONDecodeError:
            continue
        fecha = str(d.get("ts", ""))[:10]
        if desde <= fecha <= hasta:
            total += float(d.get("costo_usd", 0.0))
    return round(total, 6)


def _hallazgos(raiz: Path) -> dict:
    conteo = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    p = raiz / "audit" / "hallazgos" / "index.json"
    if not p.exists():
        return conteo
    try:
        datos = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return conteo
    for h in (datos.values() if isinstance(datos, dict) else datos):
        sev = h.get("severidad")
        if sev in conteo:
            conteo[sev] += 1
    return conteo


def _tiempo_respuesta_h(raiz: Path) -> float:
    p = raiz / "audit" / "bloqueos.json"
    if not p.exists():
        return 0.0
    try:
        datos = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return 0.0
    deltas = []
    for b in datos.values():
        if not b.get("decision") or not b.get("decision_ts"):
            continue
        try:
            t0 = datetime.fromisoformat(b["ts"])
            t1 = datetime.fromisoformat(b["decision_ts"])
            deltas.append((t1 - t0).total_seconds() / 3600)
        except (KeyError, ValueError):
            continue
    return round(sum(deltas) / len(deltas), 1) if deltas else 0.0


def generar(desde: str, hasta: str, raiz=None, escribir: bool = True) -> str:
    raiz = Path(raiz) if raiz else RAIZ
    conteo = _hallazgos(raiz)
    deuda = conteo["P2"] + conteo["P3"]
    texto = "\n".join([
        f"# Reporte semanal {desde} a {hasta}",
        "",
        f"- Commits: {_commits(raiz, desde, hasta)}",
        f"- Hallazgos: P0={conteo['P0']} P1={conteo['P1']} P2={conteo['P2']} P3={conteo['P3']}",
        f"- Deuda técnica (P2+P3): {deuda}",
        f"- Costo LLM: {_costo_llm(raiz, desde, hasta):.6f} USD",
        f"- Tiempo medio de respuesta al dueño: {_tiempo_respuesta_h(raiz):.1f} h",
        "",
    ])
    if escribir:
        try:
            semana = datetime.fromisoformat(hasta).strftime("%Y-%W")
        except ValueError:
            semana = "actual"
        destino = raiz / "docs" / "reportes"
        destino.mkdir(parents=True, exist_ok=True)
        (destino / f"{semana}.md").write_text(texto, encoding="utf-8")
    return texto


def main() -> int:
    import sys
    desde = sys.argv[1] if len(sys.argv) > 1 else "2000-01-01"
    hasta = sys.argv[2] if len(sys.argv) > 2 else datetime.now().date().isoformat()
    print(generar(desde, hasta))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
