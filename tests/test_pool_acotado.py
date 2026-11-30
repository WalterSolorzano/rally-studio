"""pool_acotado.py — pool de workers acotado (spec §3)."""

import sys
import threading
import time
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import pool_acotado  # noqa: E402


def test_rechaza_mas_de_8():
    with pytest.raises(ValueError):
        pool_acotado.crear(9)


def test_no_excede_concurrencia():
    ejecutor = pool_acotado.crear(2)
    candado = threading.Lock()
    estado = {"actual": 0, "pico": 0}

    def tarea(_):
        with candado:
            estado["actual"] += 1
            estado["pico"] = max(estado["pico"], estado["actual"])
        time.sleep(0.05)
        with candado:
            estado["actual"] -= 1

    with ejecutor as ex:
        list(ex.map(tarea, range(5)))
    assert estado["pico"] <= 2
