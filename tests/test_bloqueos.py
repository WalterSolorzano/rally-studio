"""bloqueos.py — buzón de preguntas al dueño (spec §4)."""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import bloqueos  # noqa: E402


def test_maximo_3_opciones(tmp_path):
    with pytest.raises(ValueError):
        bloqueos.preguntar("¿qué?", ["a", "b", "c", "d"], "impacto", raiz=tmp_path)


def test_24h_aplica_default(tmp_path):
    base = datetime(2026, 11, 29, 12, 0, 0)
    bid = bloqueos.preguntar("¿qué?", ["seguir", "parar", "consultar"], "impacto",
                             raiz=tmp_path, ahora=base - timedelta(hours=25))
    aplicados = bloqueos.decidir_por_defecto(raiz=tmp_path, ahora=base)
    assert bid in aplicados
    datos = json.loads((tmp_path / "audit" / "bloqueos.json").read_text(encoding="utf-8"))
    assert datos[bid]["decision"] == "seguir"


def test_registra_campos(tmp_path):
    bid = bloqueos.preguntar("¿qué?", ["a", "b"], "impacto", raiz=tmp_path)
    datos = json.loads((tmp_path / "audit" / "bloqueos.json").read_text(encoding="utf-8"))
    for campo in ("id", "pregunta", "opciones", "impacto", "ts", "recordatorios",
                  "decision_default"):
        assert campo in datos[bid]
