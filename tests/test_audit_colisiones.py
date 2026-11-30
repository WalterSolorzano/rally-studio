#!/usr/bin/env python3
"""Tarea 1.8: deteccion de colisiones (AABB) previa al render final."""

import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

from audit_colisiones import pares_que_colisionan  # noqa: E402

SCRIPT = RAIZ / "scripts" / "audit_colisiones.py"


def _caja(nombre, x0, y0, z0, x1, y1, z1):
    return {"nombre": nombre, "min": [x0, y0, z0], "max": [x1, y1, z1]}


def test_dos_cajas_que_se_atraviesan():
    cajas = [_caja("a", 0, 0, 0, 10, 10, 10), _caja("b", 5, 5, 5, 15, 15, 15)]
    pares = pares_que_colisionan(cajas)
    assert [(a, b) for a, b, _ in pares] == [("a", "b")]


def test_cajas_separadas_limpias():
    cajas = [_caja("a", 0, 0, 0, 10, 10, 10), _caja("b", 20, 0, 0, 30, 10, 10)]
    assert pares_que_colisionan(cajas) == []


def test_cajas_que_solo_se_tocan_estan_limpias():
    cajas = [_caja("a", 0, 0, 0, 10, 10, 10), _caja("b", 10, 0, 0, 20, 10, 10)]
    assert pares_que_colisionan(cajas) == []


def test_cli_reporta_rojo_con_evidencia(tmp_path):
    ruta = tmp_path / "cajas.json"
    ruta.write_text(json.dumps({"cajas": [
        _caja("a", 0, 0, 0, 10, 10, 10), _caja("b", 5, 5, 5, 15, 15, 15)]}),
        encoding="utf-8")
    p = subprocess.run([sys.executable, str(SCRIPT), "--boxes", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert p.returncode == 1, p.stdout + p.stderr
    assert "a x b" in p.stdout


def test_cli_verde_sin_colisiones(tmp_path):
    ruta = tmp_path / "cajas.json"
    ruta.write_text(json.dumps([_caja("a", 0, 0, 0, 1, 1, 1),
                                _caja("b", 9, 9, 9, 10, 10, 10)]), encoding="utf-8")
    p = subprocess.run([sys.executable, str(SCRIPT), "--boxes", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert p.returncode == 0, p.stdout + p.stderr


def test_lista_vacia_no_aprueba(tmp_path):
    ruta = tmp_path / "cajas.json"
    ruta.write_text(json.dumps({"cajas": []}), encoding="utf-8")
    p = subprocess.run([sys.executable, str(SCRIPT), "--boxes", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    assert p.returncode == 2, p.stdout + p.stderr


def test_args_bajo_blender_van_tras_el_separador(monkeypatch):
    import audit_colisiones as ac

    monkeypatch.setattr(ac.sys, "argv",
                        ["blender", "-b", "pieza.blend", "--python", "audit.py",
                         "--", "--boxes", "cajas.json"])
    assert ac.argv_efectivo() == ["--boxes", "cajas.json"]
