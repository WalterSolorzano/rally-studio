# -*- coding: utf-8 -*-
"""Cobertura de la rubrica: cada item con casa en el pautado, y en el video cuando la haya.

Nace del plan de Fase 2 (Ola 1A). El anti-patron que evita es aprobar sin
evidencia: sin rubrica legible el check falla, y un item sin casa se nombra en
vez de rellenarse con una suposicion.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from checks import cobertura_rubrica as cr  # noqa: E402

RUBRICA = """# Rubricas

## 1. Rally Latinoamericano — rubrica oficial

### a) Grado de innovacion de la solucion propuesta — 30 puntos

1. La solucion es innovadora
2. El equipo mostro capacidad creativa

### b) Impacto positivo — 20 puntos

1. La propuesta resuelve una problematica especifica

## 2. Nicaragua Innova
"""

PAUTADO = """PROBLEMA
En Somoto el pozo queda a novecientos metros de las casas.
[[rubrica: a1]]
SOLUCION
El sistema se instala en dos puntos del barrio y se mide cada hora.
[[rubrica: a2 b1]]
"""

SHOTS = (
    "id,act,duration_s,asset_id,asset_type,status,description,visual_notes,rubric_item\n"
    "s1,I,6,a1,ref,grabado,portada,,a1\n"
    "s2,II,10,a2,grabacion,grabado,demo,,a2 b1\n"
)


def _preparar(tmp_path: Path, rubrica: str = RUBRICA, pautado: str = PAUTADO,
              shots: str = SHOTS) -> dict:
    (tmp_path / "rubrica.md").write_text(rubrica, encoding="utf-8")
    (tmp_path / "pautado.txt").write_text(pautado, encoding="utf-8")
    (tmp_path / "shotlist.csv").write_text(shots, encoding="utf-8")
    return {
        "--rubrica": str(tmp_path / "rubrica.md"),
        "--pautado": str(tmp_path / "pautado.txt"),
        "--shotlist": str(tmp_path / "shotlist.csv"),
        "--evento": "latam",
    }


def _run(args: dict) -> int:
    argv: list[str] = []
    for clave, valor in args.items():
        argv += [clave, valor]
    return cr.main(argv)


def test_cobertura_completa_pasa(tmp_path, capsys):
    codigo = _run(_preparar(tmp_path))
    salida = capsys.readouterr().out
    assert codigo == 0
    assert "pautado 3/3 (100.0%)" in salida
    assert "video 3/3 (100.0%)" in salida


def test_prueba_negativa_borrar_seccion_nombra_el_criterio(tmp_path, capsys):
    pautado = PAUTADO.split("SOLUCION")[0]
    codigo = _run(_preparar(tmp_path, pautado=pautado))
    salida = capsys.readouterr().out
    assert codigo == 1
    assert "Sin casa en el pautado: a2, b1" in salida


def test_sin_rubrica_falla_no_aprueba(tmp_path, capsys):
    codigo = _run(_preparar(tmp_path, rubrica="# Rubricas\n\nSin items.\n"))
    salida = capsys.readouterr().out
    assert codigo == 1
    assert "SIN RUBRICA" in salida


def test_pautado_inexistente_no_finge_cobertura(tmp_path, capsys):
    args = _preparar(tmp_path)
    (tmp_path / "pautado.txt").unlink()
    codigo = _run(args)
    assert codigo == 1
    assert "PENDIENTE" in capsys.readouterr().out


def test_shotlist_sin_columna_avisa_pero_no_rompe(tmp_path, capsys):
    shots = SHOTS.replace(",rubric_item", "")
    codigo = _run(_preparar(tmp_path, shots=shots))
    salida = capsys.readouterr().out
    assert codigo == 0
    assert "sin columna rubric_item" in salida
    assert "video 0/3" in salida
