"""llm_log.py — registro de llamadas LLM en audit/llm_calls.jsonl (spec §2, §7)."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import llm_log  # noqa: E402


def test_una_llamada_una_linea_sin_prompt(tmp_path):
    ruta = tmp_path / "llm_calls.jsonl"
    llm_log.registrar("auditor", "texto secreto del prompt", 100, 50, 123, True, ruta=ruta)
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 1
    d = json.loads(lineas[0])
    for campo in ("ts", "agente", "prompt_hash", "tokens_in", "tokens_out",
                  "costo_usd", "latencia_ms", "ok"):
        assert campo in d
    assert "texto secreto del prompt" not in lineas[0]
    assert len(d["prompt_hash"]) == 16


def test_costo_con_tarifa_inyectable(tmp_path, monkeypatch):
    ruta = tmp_path / "llm_calls.jsonl"
    monkeypatch.setattr(llm_log, "TARIFA_USD_POR_MILLON", (1.0, 2.0))
    llm_log.registrar("x", "p", 1_000_000, 1_000_000, 10, True, ruta=ruta)
    d = json.loads(ruta.read_text(encoding="utf-8").splitlines()[0])
    assert round(d["costo_usd"], 6) == 3.0
