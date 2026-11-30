"""bloqueos.puede_notificar — ventana horaria de avisos (spec §4)."""

import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import bloqueos  # noqa: E402


def test_0700_no_notifica_salvo_p0():
    t = datetime(2026, 11, 29, 7, 0)
    assert bloqueos.puede_notificar(t, "P1") is False
    assert bloqueos.puede_notificar(t, "P0") is True


def test_2259_notifica_y_2300_no():
    assert bloqueos.puede_notificar(datetime(2026, 11, 29, 22, 59), "P1") is True
    assert bloqueos.puede_notificar(datetime(2026, 11, 29, 23, 0), "P1") is False
