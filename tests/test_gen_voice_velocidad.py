# -*- coding: utf-8 -*-
"""La voz no se acelera ni se frena para cuadrar un numero (SIMULACRO 124/128).

En el simulacro el script estiro una toma natural un 19 % con `atempo` solo
para llegar a 143 ppm elegidas de antemano. La correccion: sin atempo, sin
objetivo de ritmo, voz natural. Si la locucion no entra en 120 s, se corta el
guion, no la voz. Este test impide que vuelva la perilla.
"""

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import gen_voice as gv  # noqa: E402


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    """Aisla rutas y evita sintetizar/medir de verdad."""
    monkeypatch.setattr(gv, "BRIEF_PATH", tmp_path / "brief.json")
    monkeypatch.setattr(gv, "OUT_DIR", tmp_path / "assets" / "voice")
    monkeypatch.setattr(gv, "OUT_MP4", tmp_path / "assets" / "voice" / "narration.mp4")
    monkeypatch.setattr(gv, "MANIFEST_PATH", tmp_path / "assets" / "voice" / "voice_manifest.json")
    monkeypatch.setattr(gv, "DECLARACION_PATH", tmp_path / "assets" / "voice" / "declaracion_ia.txt")
    monkeypatch.setattr(gv, "TMP_WAV", tmp_path / "tmp.wav")
    monkeypatch.setattr(gv, "TMP_MP3", tmp_path / "tmp.mp3")
    monkeypatch.setattr(gv, "get_clean_narration_text", lambda: "agua " * 20)
    monkeypatch.setattr(gv, "escribir_manifest", lambda texto: None)

    def motor_falso(text, *args, **kwargs):
        gv.OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
        gv.OUT_MP4.write_bytes(b"mp4")
        return True

    monkeypatch.setattr(gv, "try_kokoro", motor_falso)
    monkeypatch.setattr(gv, "try_chatterbox", lambda *a: False)
    monkeypatch.setattr(gv, "try_piper", lambda *a: False)
    monkeypatch.setattr(gv, "try_edge_tts", lambda *a: False)


def test_no_existe_perilla_para_acelerar_la_voz(entorno):
    with pytest.raises(SystemExit) as salida:
        gv.main(["--velocidad", "1.15"])
    assert salida.value.code != 0


def test_sin_perillas_la_voz_sale_natural(entorno, tmp_path):
    assert gv.main([]) == 0
    assert (tmp_path / "assets" / "voice" / "narration.mp4").is_file()


def test_el_generador_no_declara_ritmo_objetivo():
    assert not hasattr(gv, "VELOCIDAD")
    assert not hasattr(gv, "PPM_OBJETIVO")
    assert not hasattr(gv, "TEMPO_MAX")


def test_las_voces_que_el_humano_baneo_estan_en_la_lista():
    """§71: cuatro voces sinteticas rechazadas por sonar a IA. Sin id no se usan."""
    assert "ef_dora" in gv.VOCES_PROHIBIDAS
    assert "es-NI-FedericoNeural" in gv.VOCES_PROHIBIDAS
    assert gv.voz_prohibida("es-NI-FedericoNeural")
    assert gv.voz_prohibida("ef_dora")
    assert gv.voz_prohibida("voz-propia") is None


def test_motor_con_voz_baneada_no_sintetiza(monkeypatch):
    import types

    def no_llamar(*a, **k):
        raise AssertionError("un motor con voz baneada no debe arrancar")

    monkeypatch.setitem(
        sys.modules, "kokoro", types.SimpleNamespace(KPipeline=no_llamar)
    )
    monkeypatch.setitem(
        sys.modules, "edge_tts", types.SimpleNamespace(Communicate=no_llamar)
    )
    assert gv.try_kokoro("agua " * 20) is False
    assert gv.try_edge_tts("agua " * 20) is False
    assert not gv.OUT_MP4.exists()


def test_sin_motor_no_entrega_una_pista_muda(entorno, monkeypatch):
    """Una pista de metronomo no es locucion: no se entrega como narracion."""
    for motor in ("try_kokoro", "try_piper", "try_edge_tts", "try_chatterbox"):
        monkeypatch.setattr(gv, motor, lambda *a, **k: False)
    assert gv.main([]) == 1
    assert not gv.OUT_MP4.exists()


def test_no_queda_pista_de_emergencia_simulada():
    """§71: el metronomo de relleno se elimino, no se dejo como funcion muerta."""
    assert not hasattr(gv, "generate_emergency_mock_wav")


def test_la_voz_del_equipo_es_el_camino_normal(entorno, tmp_path, monkeypatch):
    """El humano graba su voz leyendo el guion: --humano la toma tal cual."""
    audio = tmp_path / "mi_voz.m4a"
    audio.write_bytes(b"audio grabado")

    def convertir(origen):
        assert Path(origen) == audio
        gv.OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
        gv.OUT_MP4.write_bytes(b"mp4")
        return True

    monkeypatch.setattr(gv, "convert_to_mp4", convertir)
    visto = {}
    monkeypatch.setattr(
        gv, "escribir_manifest",
        lambda texto: visto.update(motor=gv.MOTOR_USADO, palabras=len(texto.split())),
    )
    assert gv.main(["--humano", str(audio)]) == 0
    assert visto == {"motor": "humano", "palabras": 20}
    assert gv.OUT_MP4.is_file()


def test_voz_humana_borra_la_declaracion_de_ia(entorno, tmp_path, monkeypatch):
    """Si antes se declaro IA y ahora la voz es del equipo, la declaracion sobra."""
    gv.DECLARACION_PATH.parent.mkdir(parents=True, exist_ok=True)
    gv.DECLARACION_PATH.write_text("declaracion vieja", encoding="utf-8")
    audio = tmp_path / "mi_voz.wav"
    audio.write_bytes(b"audio")
    monkeypatch.setattr(gv, "convert_to_mp4", lambda origen: (
        gv.OUT_MP4.parent.mkdir(parents=True, exist_ok=True),
        gv.OUT_MP4.write_bytes(b"mp4"),
    ) and True)
    monkeypatch.setattr(gv, "escribir_manifest", lambda texto: None)
    assert gv.main(["--humano", str(audio)]) == 0
    assert not gv.DECLARACION_PATH.exists()


def test_el_guion_no_cuenta_cabeceras_ni_pausas(tmp_path, monkeypatch):
    """Un narration.txt en plantilla no es guion: sus marcas no son palabras."""
    guion = tmp_path / "narration.txt"
    guion.write_text(
        "## I - Problema\n\n"
        "[A1 - 0:00 - 0:20]\n"
        "El agua se pierde antes del medidor. [pausa 0.6 s]\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(gv, "NARRATION_PATH", guion)
    texto = gv.get_clean_narration_text()
    assert "#" not in texto
    assert "pausa" not in texto
    assert "A1" not in texto
    assert texto.split() == "El agua se pierde antes del medidor.".split()


def test_la_plantilla_sin_guion_no_entrega_voz(tmp_path, monkeypatch):
    """Plantilla con solo comentarios: se para, no mide un ppm inventado."""
    guion = tmp_path / "narration.txt"
    guion.write_text("# Pendiente de generar con scripts/gen_script.py\n", encoding="utf-8")
    monkeypatch.setattr(gv, "NARRATION_PATH", guion)
    audio = tmp_path / "mi_voz.wav"
    audio.write_bytes(b"audio")
    monkeypatch.setattr(gv, "convert_to_mp4", lambda origen: True)
    monkeypatch.setattr(gv, "escribir_manifest", lambda texto: None)
    assert gv.main(["--humano", str(audio)]) == 1


def test_un_ppm_imposible_no_se_hereda(tmp_path, monkeypatch):
    """Un plan de 6 ppm hacia recortar un guion bien escrito."""
    monkeypatch.setattr(gv, "OUT_DIR", tmp_path / "assets" / "voice")
    monkeypatch.setattr(gv, "OUT_MP4", tmp_path / "assets" / "voice" / "narration.mp4")
    monkeypatch.setattr(
        gv, "MANIFEST_PATH", tmp_path / "assets" / "voice" / "voice_manifest.json"
    )
    monkeypatch.setattr(gv, "DECLARACION_PATH", tmp_path / "assets" / "voice" / "declaracion_ia.txt")
    monkeypatch.setattr(gv, "_segundos_reales", lambda: 19.0)
    gv.MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    gv.MANIFEST_PATH.write_text(
        '{"motor": "humano", "simulado": false, "palabras": 77, "segundos": 733.0, "ppm": 6.3}',
        encoding="utf-8",
    )
    gv.escribir_manifest(" ".join(["agua"] * 77))
    datos = gv.json.loads(gv.MANIFEST_PATH.read_text(encoding="utf-8"))
    assert datos["plan_ppm"] == float(gv.WPM)


# --- La duracion manda el audio de quien lee, no una cifra de palabras ---

sys.path.insert(0, str(RAIZ / "scripts"))
import gen_script as gs  # noqa: E402


def test_sin_audio_la_cadencia_es_la_de_un_humano():
    """Escribir a 240 ppm obliga a leer el doble de rapido que una persona."""
    assert gs.cadencia_de_lectura() == 135
    assert gs.cadencia_tope_acto() == 140
    assert gs.techo_palabras(gs.cadencia_de_lectura()) == 270


def test_la_cadencia_medida_manda_sobre_la_humana():
    assert gs.cadencia_de_lectura(240) == 240
    assert gs.cadencia_tope_acto(240) == 240
    assert gs.objetivo_palabras() == 265
    assert gs.objetivo_palabras(240) == 470


def test_el_tope_por_acto_sigue_al_audio_medido():
    """Un acto de 40 s admite 40 s de voz, no la mitad."""
    tope = int(40 * gs.cadencia_tope_acto(240) / 60)
    assert tope == 160
    assert tope > int(40 * 2.4)  # el 2,4 fijo de antes

