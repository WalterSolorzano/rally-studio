"""Escena 3D/2D del dispositivo (plan base v2, Tarea 3.4).

Nota: Blender no está en esta máquina. La escena cae a un montaje 2D de las
capturas reales (documentado en video-ui-capacidades.md). Cuando haya Blender,
la misma firma antepone la escena 3D.
"""
import json
import sys
import threading
from pathlib import Path

import pytest

pytest.importorskip("imageio_ffmpeg")
pytest.importorskip("PIL")

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import video_captura  # noqa: E402
import video_escena3d  # noqa: E402


def _capturas(tmp_path, n=3):
    from PIL import Image

    salida = []
    for i in range(n):
        p = tmp_path / f"cap{i}.png"
        Image.new("RGB", (390, 844), (i * 60, 120, 200)).save(p)
        salida.append(p)
    return salida


def test_produce_mp4_valido_con_capturas_fixture(tmp_path):
    caps = _capturas(tmp_path)
    out = tmp_path / "escena.mp4"
    res = video_escena3d.componer_escena("app-movil", caps, out)
    assert Path(res["salida"]).exists()
    assert video_captura.duracion_s(Path(res["salida"])) > 0


def test_escena_no_contiene_hex_del_motor(tmp_path):
    from verificar_frontera import HEXES

    caps = _capturas(tmp_path)
    out = tmp_path / "escena.mp4"
    res = video_escena3d.componer_escena("app-movil", caps, out)
    texto = Path(res["manifest"]).read_text(encoding="utf-8")
    texto += json.dumps(res.get("paleta", {}), ensure_ascii=False)
    for hex_motor in HEXES + ["#7c3aed"]:
        assert hex_motor.lower() not in texto.lower(), f"hex del motor en escena: {hex_motor}"


def test_llamadas_concurrentes_no_se_pisan(tmp_path):
    caps = _capturas(tmp_path, 2)
    salidas = [tmp_path / "a.mp4", tmp_path / "b.mp4"]
    errores = []

    def corre(destino):
        try:
            video_escena3d.componer_escena("app-movil", caps, destino)
        except Exception as e:  # noqa: BLE001
            errores.append(e)

    hilos = [threading.Thread(target=corre, args=(d,)) for d in salidas]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    assert errores == [], errores
    assert all(d.exists() for d in salidas)
    assert video_escena3d.max_concurrencia_vista() == 1
