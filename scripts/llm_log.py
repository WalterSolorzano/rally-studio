#!/usr/bin/env python3
"""llm_log.py -- registro de llamadas LLM (spec §2, §7).

Escribe una línea JSON por llamada en `audit/llm_calls.jsonl`. Nunca guarda el
prompt en claro: solo un sha256 truncado a 16 caracteres.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_DEFECTO = RAIZ / "audit" / "llm_calls.jsonl"

# (entrada, salida) USD por millón de tokens. Inyectable para tests/simulaciones.
TARIFA_USD_POR_MILLON = (0.14, 0.28)


def _hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]


def registrar(agente: str, prompt: str, tokens_in: int, tokens_out: int,
              latencia_ms: int, ok: bool, ruta=None) -> None:
    ruta = Path(ruta) if ruta else RUTA_DEFECTO
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tarifa_in, tarifa_out = TARIFA_USD_POR_MILLON
    costo = tokens_in / 1_000_000 * tarifa_in + tokens_out / 1_000_000 * tarifa_out
    fila = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "agente": agente,
        "prompt_hash": _hash(prompt),
        "tokens_in": int(tokens_in),
        "tokens_out": int(tokens_out),
        "costo_usd": round(costo, 6),
        "latencia_ms": int(latencia_ms),
        "ok": bool(ok),
    }
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
