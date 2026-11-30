"""llm_reporte.py — panel de observabilidad de uso de IA (spec §2, §7)."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import llm_reporte  # noqa: E402


def _fila(ts, agente, ti, to, costo, ok=True):
    return json.dumps({"ts": ts, "agente": agente, "prompt_hash": "x" * 16,
                       "tokens_in": ti, "tokens_out": to, "costo_usd": costo,
                       "latencia_ms": 10, "ok": ok})


def test_agregados_cuadran(tmp_path):
    ruta = tmp_path / "llm_calls.jsonl"
    ruta.write_text("\n".join([
        _fila("2026-11-29T10:00:00+00:00", "auditor", 100, 50, 0.01),
        _fila("2026-11-29T11:00:00+00:00", "auditor", 200, 100, 0.02),
        _fila("2026-11-29T12:00:00+00:00", "guion", 300, 150, 0.03, ok=False),
        _fila("2026-11-28T12:00:00+00:00", "viejo", 999, 999, 9.9),
    ]) + "\n", encoding="utf-8")
    r = llm_reporte.hoy(ruta=ruta, fecha="2026-11-29")
    assert r["tokens_in"] == 600
    assert r["tokens_out"] == 300
    assert round(r["costo_usd"], 6) == 0.06
    assert r["por_agente"]["auditor"]["tokens_in"] == 300
    assert r["fallos_rate_limit"] == 1


def test_archivo_inexistente_ceros(tmp_path):
    r = llm_reporte.hoy(ruta=tmp_path / "no_existe.jsonl", fecha="2026-11-29")
    assert r["tokens_in"] == 0
    assert r["costo_usd"] == 0.0
    assert r["por_agente"] == {}
    assert r["en_cola"] == 0


def test_cli_responde_en_ceros():
    import subprocess
    salida = subprocess.run([sys.executable, str(RAIZ / "scripts" / "llm_reporte.py")],
                            capture_output=True, text=True, encoding="utf-8", timeout=120,
                            env={**__import__("os").environ, "RALLY_AUDIT_FECHA": "2000-01-01"})
    assert salida.returncode == 0
