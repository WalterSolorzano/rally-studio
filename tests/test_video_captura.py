"""Capturador de recorrido UI real (plan base v2, Tarea 3.3)."""
import sys
from pathlib import Path

import pytest

pytest.importorskip("playwright")
pytest.importorskip("imageio_ffmpeg")

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import video_captura  # noqa: E402

FIXTURE = """<!doctype html><html><body>
<div id="pantalla" style="width:300px;height:400px;background:#eee">inicio</div>
<button id="boton" style="padding:20px">Empezar</button>
<script>
document.getElementById('boton').addEventListener('click', () => {
  document.body.style.background = '#0866F5';
  document.getElementById('pantalla').textContent = 'ACCION HECHA';
});
</script>
</body></html>"""


def _fixture(tmp_path):
    f = tmp_path / "site.html"
    f.write_text(FIXTURE, encoding="utf-8")
    return f.as_uri()


def _shots():
    return [
        {"tipo_vista": "app-movil", "accion": "reveal", "selector": "#pantalla",
         "duracion_ms": 900, "transicion": "fade"},
        {"tipo_vista": "app-movil", "accion": "click", "selector": "#boton",
         "duracion_ms": 800, "transicion": "cut"},
        {"tipo_vista": "app-movil", "accion": "zoom_in", "selector": "#pantalla",
         "duracion_ms": 900, "transicion": "zoom_through"},
    ]


def test_tres_shots_producen_tres_videos_y_tres_capturas(tmp_path):
    url = _fixture(tmp_path)
    salida = tmp_path / "out"
    res = video_captura.capturar_recorrido(_shots(), url, salida)
    assert len(res) == 3
    for r, shot in zip(res, _shots()):
        assert Path(r["video"]).exists() and Path(r["video"]).stat().st_size > 0
        assert Path(r["png"]).exists() and Path(r["png"]).stat().st_size > 0
        esperado = shot["duracion_ms"] / 1000.0
        real = video_captura.duracion_s(Path(r["video"]))
        assert abs(real - esperado) <= esperado * 0.2, (real, esperado)


def test_click_cambia_la_captura_clave(tmp_path):
    url = _fixture(tmp_path)
    salida = tmp_path / "out"
    res = video_captura.capturar_recorrido(_shots(), url, salida)
    click = res[1]
    pre = Path(click["pre_png"]).read_bytes()
    post = Path(click["png"]).read_bytes()
    assert pre != post, "la captura tras el click no puede ser identica al frame previo"


def test_fallo_de_servidor_no_deja_archivos_a_medias(tmp_path):
    salida = tmp_path / "out"
    with pytest.raises(video_captura.ErrorCaptura):
        video_captura.capturar_recorrido(_shots(), "http://127.0.0.1:1/", salida)
    restos = list(salida.glob("*")) if salida.exists() else []
    assert restos == [], f"quedaron archivos a medias: {restos}"
