"""Manifiesto de capas de instalación (spec §4)."""

import json
from pathlib import Path

CAPAS = Path(__file__).resolve().parents[1] / "packaging" / "capas.json"


def _datos():
    return json.loads(CAPAS.read_text(encoding="utf-8"))


def test_core_sin_blender():
    datos = _datos()
    rutas = " ".join(c["ruta"].lower() for c in datos["core"])
    for pesado in ("blender", "vox", "chatterbox"):
        assert pesado not in rutas, f"{pesado} no debe estar en core"


def test_corpus_fuera_del_instalador():
    datos = _datos()
    diferidas = [r.lower() for r in datos["descarga_diferida"]]
    assert any("brain/corpus" in r for r in diferidas)


def test_estructura_minima():
    datos = _datos()
    for clave in ("core", "extensiones", "experimental", "descarga_diferida"):
        assert clave in datos
    for nombre in ("blender", "voz_vox", "chatterbox", "traduccion"):
        assert nombre in datos["extensiones"]
