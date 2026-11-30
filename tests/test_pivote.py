"""pivote.py — pivote limpio con snapshot aislado en audit/pivots (spec §1-§2)."""

import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import pivote  # noqa: E402


def _brief(tmp_path: Path, **extra) -> Path:
    datos = {"project_name": "X", "has_logo": True, "has_palette": True,
             "has_components": True, "has_script_draft": True}
    datos.update(extra)
    p = tmp_path / "brief.json"
    p.write_text(json.dumps(datos), encoding="utf-8")
    return p


def test_snapshot_no_sobrescribe(tmp_path):
    brief = _brief(tmp_path)
    dest = tmp_path / "audit" / "pivots"
    a = pivote.snapshot(brief, dest, sello="20261129-120000")
    b = pivote.snapshot(brief, dest, sello="20261129-120000")
    assert a != b
    assert a.exists() and b.exists()
    assert a.name.endswith("_brief.json")


def test_snapshot_fuera_del_flujo(tmp_path):
    brief = _brief(tmp_path)
    dest = tmp_path / "audit" / "pivots"
    ruta = pivote.snapshot(brief, dest, sello="20261129-120000")
    assert ruta.parent == dest
    for flujo in ("research", "knowledge", "dashboard"):
        assert flujo not in ruta.parts


def test_compuertas_reiniciadas(tmp_path):
    brief = _brief(tmp_path)
    antes = json.loads(brief.read_text(encoding="utf-8"))
    reiniciadas = pivote.reiniciar_compuertas(brief)
    despues = json.loads(brief.read_text(encoding="utf-8"))
    assert set(reiniciadas) == {"has_logo", "has_palette", "has_components", "has_script_draft"}
    assert all(despues[k] is False for k in reiniciadas)
    assert antes["has_logo"] is True


def test_rechaza_modo_dual(tmp_path):
    brief = _brief(tmp_path)
    (tmp_path / "brief_alt.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        pivote.validar_modo_dual(brief)
