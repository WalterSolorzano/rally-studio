"""reporte_semanal.py — reporte semanal de mantenimiento (spec §7)."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import reporte_semanal  # noqa: E402


def test_sin_audit_ceros_sin_excepcion(tmp_path):
    texto = reporte_semanal.generar("2026-11-23", "2026-11-29", raiz=tmp_path, escribir=False)
    assert "0.000000" in texto
    assert "Commits: 0" in texto


def test_costo_llm_es_suma_a_6_decimales(tmp_path):
    (tmp_path / "audit").mkdir()
    filas = [
        {"ts": "2026-11-24T10:00:00+00:00", "agente": "a", "costo_usd": 0.01,
         "tokens_in": 1, "tokens_out": 1, "ok": True},
        {"ts": "2026-11-25T10:00:00+00:00", "agente": "b", "costo_usd": 0.02,
         "tokens_in": 1, "tokens_out": 1, "ok": True},
    ]
    (tmp_path / "audit" / "llm_calls.jsonl").write_text(
        "\n".join(json.dumps(f) for f in filas) + "\n", encoding="utf-8")
    texto = reporte_semanal.generar("2026-11-23", "2026-11-29", raiz=tmp_path, escribir=False)
    assert "0.030000" in texto


def test_tiempo_medio_respuesta(tmp_path):
    (tmp_path / "audit").mkdir()
    b = {
        "B001": {"id": "B001", "ts": "2026-11-24T10:00:00", "decision": "a",
                 "decision_ts": "2026-11-24T12:00:00"},
        "B002": {"id": "B002", "ts": "2026-11-24T10:00:00", "decision": "a",
                 "decision_ts": "2026-11-24T14:00:00"},
    }
    (tmp_path / "audit" / "bloqueos.json").write_text(json.dumps(b), encoding="utf-8")
    texto = reporte_semanal.generar("2026-11-23", "2026-11-29", raiz=tmp_path, escribir=False)
    assert "3.0" in texto  # promedio de 2 h y 4 h
