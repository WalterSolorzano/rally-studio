"""verificar_instalacion.py — preflight de disco/RAM/OS (spec §4)."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import verificar_instalacion as vi  # noqa: E402


def test_disco_insuficiente_core_bloquea_con_numero():
    bloqueos = vi.chequear("core", disco_gb=1.5, ram_gb=16)
    assert len(bloqueos) == 1
    assert "2" in bloqueos[0]


def test_ram_baja_es_aviso_no_bloqueo():
    bloqueos = vi.chequear("core", disco_gb=100, ram_gb=6)
    assert not any("RAM" in b for b in bloqueos)
    avisos = vi.advertencias("core", ram_gb=6)
    assert any("RAM" in a for a in avisos)


def test_blender_exige_8gb():
    bloqueos = vi.chequear("blender", disco_gb=3, ram_gb=16)
    assert any("8" in b for b in bloqueos)
