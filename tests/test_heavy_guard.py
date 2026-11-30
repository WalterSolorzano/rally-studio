"""Guardas de RAM/GPU y limpieza segura de huérfanos (spec §2, regla 8)."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import heavy_guard  # noqa: E402


def test_ram_86_rechaza_con_mensaje():
    ok, msg = heavy_guard.puede_por_ram(86.0)
    assert ok is False
    assert "RAM" in msg and "85" in msg


def test_ram_baja_permite():
    ok, msg = heavy_guard.puede_por_ram(40.0)
    assert ok is True


def test_pid_sistema_no_se_mata():
    assert heavy_guard.puede_matar(4) is False


def test_pid_inexistente_no_se_mata():
    assert heavy_guard.puede_matar(99_999_999) is False


def test_pid_propio_es_vivo():
    import os
    assert heavy_guard.puede_matar(os.getpid()) is True
