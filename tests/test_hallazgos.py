"""hallazgos.py — ciclo de vida de hallazgos por severidad (spec §3)."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import hallazgos  # noqa: E402


def _h(sev, archivo="x.py"):
    return {"ronda": 1, "severidad": sev, "archivo": archivo, "linea": 1,
            "impacto": "i", "patron": "p", "evidencia": "e", "accion": "a",
            "estado": "PENDIENTE_APROBACION"}


def test_p0_crea_incidente(tmp_path):
    hid = hallazgos.abrir(_h("P0"), raiz=tmp_path, fecha="2026-11-29")
    incidente = tmp_path / "docs" / "incidentes" / "2026-11-29.md"
    assert incidente.exists()
    idx = json.loads((tmp_path / "audit" / "hallazgos" / "index.json").read_text(encoding="utf-8"))
    assert idx[hid]["severidad"] == "P0"


def test_p3_no_abre_incidente(tmp_path):
    hallazgos.abrir(_h("P3"), raiz=tmp_path, fecha="2026-11-29")
    incidentes = tmp_path / "docs" / "incidentes"
    assert not incidentes.exists() or not list(incidentes.glob("*.md"))


def test_cambiar_estado(tmp_path):
    hid = hallazgos.abrir(_h("P1"), raiz=tmp_path, fecha="2026-11-29")
    hallazgos.cambiar_estado(hid, "RESUELTO", raiz=tmp_path)
    idx = json.loads((tmp_path / "audit" / "hallazgos" / "index.json").read_text(encoding="utf-8"))
    assert idx[hid]["estado"] == "RESUELTO"
