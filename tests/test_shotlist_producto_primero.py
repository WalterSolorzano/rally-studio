#!/usr/bin/env python3
"""Tarea 1.4: producto primero, forzado en el shotlist.

Una toma de contexto (`plano: contexto`) debe declarar en `depends_on` la toma
del producto. Si no lo hace, `cargar_shots` devuelve error y la compilacion falla.
"""

import textwrap
from pathlib import Path

from scripts.build_shotlist import cargar_shots

PRODUCTO = textwrap.dedent("""\
    id: p1
    act: "1"
    description: toma del producto
    asset_id: tornillo_m3
    asset_type: objeto
    plano: producto
    duration_s: 5
    status: pendiente
    owner: modeler
    rubric_item: D1
    claim_ids: []
    quality_tier: draft
    depends_on: []
""")

CONTEXTO = textwrap.dedent("""\
    id: c1
    act: "1"
    description: toma de contexto
    asset_id: taller
    asset_type: escena
    plano: contexto
    duration_s: 4
    status: pendiente
    owner: grafista2d
    rubric_item: D1
    claim_ids: []
    quality_tier: draft
    depends_on: {deps}
""")

BOM = "asset_id,nombre,tipo,dim_ancho_mm,dim_alto_mm,dim_fondo_mm\n" \
      "tornillo_m3,Tornillo M3,herraje,5,5,12\n"


def _preparar(tmp_path: Path, deps: str) -> tuple[Path, Path]:
    shots = tmp_path / "shots"
    shots.mkdir()
    (shots / "p1.yaml").write_text(PRODUCTO, encoding="utf-8")
    (shots / "c1.yaml").write_text(CONTEXTO.format(deps=deps), encoding="utf-8")
    bom = tmp_path / "budget" / "bom.csv"
    bom.parent.mkdir(parents=True, exist_ok=True)
    bom.write_text(BOM, encoding="utf-8")
    return shots, bom


def _errores_producto(errores):
    return [e for e in errores if "producto" in e]


def test_contexto_sin_depends_on_falla(tmp_path):
    shots, bom = _preparar(tmp_path, "[]")
    _, errores = cargar_shots(dir_shots=shots, bom_path=bom)
    assert _errores_producto(errores), errores


def test_contexto_con_depends_on_compila(tmp_path):
    shots, bom = _preparar(tmp_path, "[p1]")
    filas, errores = cargar_shots(dir_shots=shots, bom_path=bom)
    assert _errores_producto(errores) == [], errores
    assert len(filas) == 2


def test_contexto_que_depende_de_otro_contexto_falla(tmp_path):
    shots, bom = _preparar(tmp_path, "[c1]")
    _, errores = cargar_shots(dir_shots=shots, bom_path=bom)
    assert _errores_producto(errores), errores


def test_producto_sin_owner_modeler_falla(tmp_path):
    shots, bom = _preparar(tmp_path, "[]")
    (shots / "p1.yaml").write_text(PRODUCTO.replace("owner: modeler", "owner: director"),
                                   encoding="utf-8")
    _, errores = cargar_shots(dir_shots=shots, bom_path=bom)
    assert any("owner 'modeler'" in e for e in errores), errores


def test_contexto_que_depende_de_producto_sin_modeler_falla(tmp_path):
    shots, bom = _preparar(tmp_path, "[p1]")
    (shots / "p1.yaml").write_text(PRODUCTO.replace("owner: modeler", "owner: director"),
                                   encoding="utf-8")
    _, errores = cargar_shots(dir_shots=shots, bom_path=bom)
    assert _errores_producto(errores), errores


def test_toma_de_escena_sin_plano_falla(tmp_path):
    shots, bom = _preparar(tmp_path, "[p1]")
    (shots / "c1.yaml").write_text(CONTEXTO.format(deps="[p1]").replace("plano: contexto\n", ""),
                                   encoding="utf-8")
    _, errores = cargar_shots(dir_shots=shots, bom_path=bom)
    assert any("plano" in e for e in errores), errores


def test_plano_invalido_falla(tmp_path):
    shots, bom = _preparar(tmp_path, "[p1]")
    (shots / "p1.yaml").write_text(PRODUCTO.replace("plano: producto", "plano: fondo"),
                                   encoding="utf-8")
    _, errores = cargar_shots(dir_shots=shots, bom_path=bom)
    assert any("plano" in e for e in errores), errores
