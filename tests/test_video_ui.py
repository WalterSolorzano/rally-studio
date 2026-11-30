"""Montaje final del video UI (plan base v2, Tarea 3.5)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("imageio_ffmpeg")
pytest.importorskip("PIL")

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import video_captura  # noqa: E402
import video_ui  # noqa: E402


def _png(tmp, i):
    from PIL import Image

    p = tmp / f"c{i}.png"
    Image.new("RGB", (390, 844), (30 * i, 100, 180)).save(p)
    return p


def _shots(tmp, duraciones):
    return [{"tipo_vista": "app-movil", "accion": "reveal", "selector": "#x",
             "duracion_ms": d, "transicion": "cut", "png": str(_png(tmp, i))}
            for i, d in enumerate(duraciones)]


def test_montaje_fixture_produce_mp4_valido(tmp_path):
    shots = _shots(tmp_path, [1000, 1000, 1200])
    out = tmp_path / "video_ui.mp4"
    res = video_ui.montar(shots, out, resolucion=(720, 1280))
    assert Path(res["salida"]).exists()
    dur = video_captura.duracion_s(Path(res["salida"]))
    assert 0 < dur <= 120, dur
    assert Path(res["manifest"]).exists()


def test_130s_falla_preventivo_sin_renderizar(tmp_path):
    shots = _shots(tmp_path, [65000, 65000])
    out = tmp_path / "video_ui.mp4"
    with pytest.raises(video_ui.ErrorVideo):
        video_ui.montar(shots, out)
    assert not out.exists(), "no debe escribirse nada si el contrato excede 120 s"


def test_video_usa_paleta_del_proyecto_no_del_motor(tmp_path):
    from verificar_frontera import HEXES

    shots = _shots(tmp_path, [800, 800])
    out = tmp_path / "video_ui.mp4"
    res = video_ui.montar(shots, out)
    texto = Path(res["manifest"]).read_text(encoding="utf-8")
    for hex_motor in HEXES + ["#7c3aed"]:
        assert hex_motor.lower() not in texto.lower()
    rc = subprocess.run([sys.executable, str(RAIZ / "scripts" / "verificar_frontera.py"),
                         "--raiz", str(RAIZ)], capture_output=True).returncode
    assert rc == 0, "verificar_frontera debe seguir pasando con el video generado"


def test_arsenal_expone_comando_video_ui():
    rc = subprocess.run([sys.executable, str(RAIZ / "arsenal.py"), "video-ui", "--help"],
                        capture_output=True, text=True).returncode
    assert rc == 0
