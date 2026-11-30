#!/usr/bin/env python3
"""El generador de guion no pisa la shotlist que compila build_shotlist.

`script/shotlist.csv` tiene una sola duena: `build_shotlist.py`, que escribe
`plano`, `depends_on` y `owner`. Si `gen_script.py` la reescribiera con su
encabezado corto, `pre_render_check.py` dejaria de ver dependencias y una toma
de contexto podria renderizarse antes del producto, en silencio.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

from gen_script import escribir_shotlist  # noqa: E402

ACTS = [{
    "id": "1", "title": "Acto 1", "seconds": 30, "asset_id": "asset_01.webp",
    "onscreen": "Problema", "visual": "escena",
}]

COMPILADA = "id,plano,depends_on,owner\np1,producto,,modeler\n"


def test_no_pisa_la_shotlist_compilada(tmp_path):
    script_dir = tmp_path / "script"
    script_dir.mkdir()
    ruta = script_dir / "shotlist.csv"
    ruta.write_text(COMPILADA, encoding="utf-8")
    assert escribir_shotlist(script_dir, ACTS) is False
    assert ruta.read_text(encoding="utf-8") == COMPILADA


def test_sin_shotlist_previa_la_crea(tmp_path):
    script_dir = tmp_path / "script"
    script_dir.mkdir()
    assert escribir_shotlist(script_dir, ACTS) is True
    texto = (script_dir / "shotlist.csv").read_text(encoding="utf-8")
    assert "depends_on" not in texto.splitlines()[0]
    assert "asset_01.webp" in texto
