"""install_extension.py — instalación bajo demanda con fallo no-op (spec §4)."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import install_extension  # noqa: E402


def test_extension_desconocida_no_toca_core():
    r = install_extension.instalar("inventada")
    assert r["ok"] is False
    assert "no reconocida" in r["error"].lower()
    assert r["pasos"] == []


def test_descarga_fallida_no_op():
    def ejecutor(_paso):
        raise RuntimeError("sin red")

    r = install_extension.instalar("blender", ejecutor=ejecutor)
    assert r["ok"] is False
    assert r["error"]
    assert not any("core" in p.lower() for p in r["pasos"])


def test_instalacion_exitosa():
    r = install_extension.instalar("blender", ejecutor=lambda paso: True)
    assert r["ok"] is True
    assert r["pasos"]
