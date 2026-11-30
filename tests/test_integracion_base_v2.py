"""Integracion de base v2: compuerta de precios y ronda 7 de evidencia."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
for sub in ("", "checks", "scripts"):
    ruta = str(RAIZ / sub) if sub else str(RAIZ)
    if ruta not in sys.path:
        sys.path.insert(0, ruta)

import precios_sin_fuente as psf  # noqa: E402
import ronda  # noqa: E402

INVENTADO = [{"element": "Sensor X", "unit_cost_usd": 25, "url": "https://x.com"}]
PENDIENTE = [{"element": "Sensor X", "nota": "[PENDIENTE_VERIFICACION] cotizar"}]
FUENTE = [{"element": "Sensor X", "unit_cost_usd": 25, "fuente_url": "https://x.com",
           "evidencia": "audit/e.png", "verificado": True}]


def _escribir(tmp_path, items):
    p = tmp_path / "budget.json"
    p.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    return p


def test_check_todo_inventado_rojo(tmp_path):
    assert psf.main([str(_escribir(tmp_path, INVENTADO))]) == 1


def test_check_todo_pendiente_verde(tmp_path):
    assert psf.main([str(_escribir(tmp_path, PENDIENTE))]) == 0


def test_check_todo_fuentes_verde(tmp_path):
    assert psf.main([str(_escribir(tmp_path, FUENTE))]) == 0


def test_ronda7_detecta_precio_inventado(tmp_path):
    p = _escribir(tmp_path, INVENTADO)
    hs = ronda.Rondas().correr([7], contexto={"budget_path": p})
    assert len(hs) == 1
    assert hs[0]["severidad"] == "P1"
    assert hs[0]["ronda"] == 7


def test_ronda7_sin_budget_no_es_ruidosa(tmp_path):
    hs = ronda.Rondas().correr([7], contexto={"budget_path": tmp_path / "nada.json"})
    assert hs == []


def test_ronda_todas_repo_vacio_solo_p3(tmp_path):
    ctx = {"salud": {"smoke": "6/6", "check_todo": "REVISAR"},
           "site_dir": tmp_path, "skills_dir": tmp_path,
           "scripts_dir": tmp_path, "budget_path": tmp_path / "nada.json"}
    hs = ronda.Rondas().correr(list(range(1, 8)), contexto=ctx)
    assert all(h["severidad"] != "P0" for h in hs)
    assert all(h["ronda"] != 7 for h in hs)
    assert len(hs) == 1 and hs[0]["severidad"] == "P3"
