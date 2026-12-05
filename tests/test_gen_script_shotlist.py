#!/usr/bin/env python3
"""El generador de guion no pisa la shotlist que compila build_shotlist.

`script/shotlist.csv` tiene una sola duena: `build_shotlist.py`, que escribe
`plano`, `depends_on` y `owner`. Si `gen_script.py` la reescribiera con su
encabezado corto, `pre_render_check.py` dejaria de ver dependencias y una toma
de contexto podria renderizarse antes del producto, en silencio.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import gen_script as gs  # noqa: E402
from gen_script import escribir_shotlist  # noqa: E402

BRIEF = {
    "project_name": "Proyecto",
    "team_name": "Equipo",
    "city": "Ciudad",
    "challenge_title": "Reto",
    "rally_type": "latam",
}


def _escenario(tmp_path, monkeypatch, manifest=None):
    (tmp_path / "brief.json").write_text(json.dumps(BRIEF), encoding="utf-8")
    (tmp_path / "script").mkdir()
    if manifest is not None:
        voz = tmp_path / "assets" / "voice"
        voz.mkdir(parents=True)
        (voz / "voice_manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )
    monkeypatch.chdir(tmp_path)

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


def test_sin_audio_el_guion_estima_a_cadencia_humana_normal(tmp_path, monkeypatch):
    """§55/§128: la duracion se estima a ritmo humano (135 ppm) y se confirma en audio."""
    _escenario(tmp_path, monkeypatch)
    assert gs.main(["--si"]) == 0
    texto = (tmp_path / "script" / "script.md").read_text(encoding="utf-8")
    assert "120 segundos exactos" not in texto
    cabecera = texto.splitlines()[1]
    assert "estimada" in cabecera and "135 ppm" in cabecera
    assert "audio final" in cabecera


def test_el_techo_de_palabras_sale_de_la_voz_medida(tmp_path, monkeypatch):
    """La voz ya grabada dicta cuantas palabras caben; no se estira la voz."""
    assert gs.ritmo_medido({"segundos": 120, "palabras": 240}) == 120.0
    assert gs.techo_palabras(120.0) == 240
    assert gs.ritmo_medido({"segundos": 120, "palabras": 240, "simulado": True}) is None
    assert gs.techo_palabras() == 270  # sin audio: lectura humana normal (135 ppm)

    _escenario(
        tmp_path, monkeypatch,
        manifest={"segundos": 100, "palabras": 240, "simulado": False},
    )
    assert gs.main(["--si"]) == 0
    cabecera = (tmp_path / "script" / "script.md").read_text(
        encoding="utf-8"
    ).splitlines()[1]
    assert "240-288" in cabecera


def test_con_audio_medido_el_guion_declara_la_duracion_del_audio(tmp_path, monkeypatch):
    _escenario(
        tmp_path, monkeypatch,
        manifest={"segundos": 119.1, "palabras": 474, "simulado": False},
    )
    assert gs.main(["--si"]) == 0
    cabecera = (tmp_path / "script" / "script.md").read_text(
        encoding="utf-8"
    ).splitlines()[1]
    assert "119.10 s medida en el audio" in cabecera
    assert "474 palabras" in cabecera


def test_audio_simulado_no_cuenta_como_medida(tmp_path, monkeypatch):
    _escenario(
        tmp_path, monkeypatch,
        manifest={"segundos": 119.1, "palabras": 474, "simulado": True},
    )
    assert gs.main(["--si"]) == 0
    cabecera = (tmp_path / "script" / "script.md").read_text(
        encoding="utf-8"
    ).splitlines()[1]
    assert "sin medir" not in cabecera and "estimada" in cabecera
