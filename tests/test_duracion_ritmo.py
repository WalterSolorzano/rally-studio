# -*- coding: utf-8 -*-
"""La voz entregada se mide contra la tasa que el guion supone.

Nace de la Ola 1B del plan de Fase 2. El dolor: el guion se planifica a 135 ppm
(comun.WPM) pero el motor TTS puede hablar a 100 o 160 ppm; entonces 260
palabras duran 156 s o 98 s, no los 115 s que el tablero prometia, y nadie lo
ve hasta que el video se pasa de 120 s. El manifest ahora guarda segundos y ppm
medidos, y checks/duracion.py compara ambos.
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
for _p in (RAIZ, RAIZ / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from checks import duracion  # noqa: E402

WPM = 135


def _manifest(carpeta: Path, palabras: int, segundos: float | None, **extra) -> Path:
    datos = {
        "motor": "kokoro",
        "simulado": False,
        "palabras": palabras,
        "segundos": segundos,
        "ppm": round(palabras / segundos * 60, 1) if segundos else None,
    }
    datos.update(extra)
    ruta = carpeta / "voice_manifest.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return ruta


def _audio(carpeta: Path) -> Path:
    ruta = carpeta / "narration.mp4"
    ruta.write_bytes(b"\x00")
    return ruta


def test_sin_manifest_no_hay_hallazgo(tmp_path):
    assert duracion.revisar_ritmo(_audio(tmp_path)) == []


def test_ppm_en_rango_no_alerta(tmp_path):
    _manifest(tmp_path, 270, 120.0)  # 135 ppm exacto
    assert duracion.revisar_ritmo(_audio(tmp_path)) == []


def test_voz_lenta_se_marca_como_importante(tmp_path):
    _manifest(tmp_path, 260, 156.0)  # 100 ppm
    hallazgos = duracion.revisar_ritmo(_audio(tmp_path))
    assert len(hallazgos) == 1
    assert hallazgos[0]["gravedad"] == "importante"
    assert "100 ppm" in hallazgos[0]["que"]


def test_voz_rapida_tambien_se_marca(tmp_path):
    _manifest(tmp_path, 260, 97.5)  # 160 ppm
    hallazgos = duracion.revisar_ritmo(_audio(tmp_path))
    assert len(hallazgos) == 1
    assert "+19%" in hallazgos[0]["que"]


def test_la_voz_lenta_pide_recorte_no_estirar(tmp_path):
    """Leer mas lento que el guion supuesto alarga la locucion: sobra guion."""
    _manifest(tmp_path, 260, 156.0)  # 100 ppm frente a 135 de plan
    hacer = duracion.revisar_ritmo(_audio(tmp_path))[0]["hacer"]
    assert "recorta el guion" in hacer
    assert "no estires" in hacer.lower()


def test_la_voz_rapida_pide_mas_guion_no_acelerar(tmp_path):
    """Leer mas rapido deja huecos: el guion se queda corto, hay que escribir mas."""
    _manifest(tmp_path, 260, 97.5)  # 160 ppm frente a 135 de plan
    hacer = duracion.revisar_ritmo(_audio(tmp_path))[0]["hacer"]
    assert "escribe mas guion" in hacer
    assert "no aceleres" in hacer.lower()


def test_el_plan_puede_ser_una_voz_medida_antes(tmp_path):
    """Si la IA habla a 240 ppm y el guion se escribio a 240, no hay desvio."""
    _manifest(tmp_path, 480, 120.0, plan_ppm=240.0)  # 240 ppm exacto
    assert duracion.revisar_ritmo(_audio(tmp_path)) == []


def test_pista_simulada_no_se_mide(tmp_path):
    _manifest(tmp_path, 260, 115.0, simulado=True)
    assert duracion.revisar_ritmo(_audio(tmp_path)) == []


def test_manifest_sin_segundos_no_adivina(tmp_path):
    _manifest(tmp_path, 260, None)
    assert duracion.revisar_ritmo(_audio(tmp_path)) == []


def test_revisar_incluye_el_ritmo_junto_a_la_duracion(tmp_path, monkeypatch):
    monkeypatch.setattr(duracion, "medir", lambda ruta: (110.0, True, "test"))
    _manifest(tmp_path, 200, 110.0)  # 109 ppm
    hallazgos = duracion.revisar(_audio(tmp_path))
    assert [h["gravedad"] for h in hallazgos] == ["importante"]
    assert "ppm" in hallazgos[0]["que"]


def test_prueba_negativa_sin_tolerancia_toda_voz_alerta(tmp_path, monkeypatch):
    """Con tolerancia 0 el mismo manifest sano pasa a alertar: la prueba mide la logica."""
    _manifest(tmp_path, 270, 119.0)  # 136.1 ppm: 0.8% de desvio, dentro de +-10%
    audio = _audio(tmp_path)
    assert duracion.revisar_ritmo(audio) == []
    monkeypatch.setattr(duracion, "TOLERANCIA_RITMO", 0.0)
    assert duracion.revisar_ritmo(audio) != []


def test_gen_voice_escribe_segundos_y_ppm(tmp_path, monkeypatch):
    import gen_voice

    manifest = tmp_path / "voice_manifest.json"
    monkeypatch.setattr(gen_voice, "MANIFEST_PATH", manifest)
    monkeypatch.setattr(gen_voice, "DECLARACION_PATH", tmp_path / "declaracion_ia.txt")
    monkeypatch.setattr(gen_voice, "OUT_DIR", tmp_path)
    monkeypatch.setattr(gen_voice, "_segundos_reales", lambda: 120.0)
    monkeypatch.setattr(gen_voice, "SIMULADO", False, raising=False)
    monkeypatch.setattr(gen_voice, "MOTOR_USADO", "kokoro")

    gen_voice.escribir_manifest("palabra " * 270)

    datos = json.loads(manifest.read_text(encoding="utf-8"))
    assert datos["segundos"] == 120.0
    assert datos["ppm"] == round(270 / 120.0 * 60, 1)


def test_gen_voice_sin_medicion_deja_nulos(tmp_path, monkeypatch):
    import gen_voice

    manifest = tmp_path / "voice_manifest.json"
    monkeypatch.setattr(gen_voice, "MANIFEST_PATH", manifest)
    monkeypatch.setattr(gen_voice, "DECLARACION_PATH", tmp_path / "declaracion_ia.txt")
    monkeypatch.setattr(gen_voice, "OUT_DIR", tmp_path)
    monkeypatch.setattr(gen_voice, "_segundos_reales", lambda: None)
    monkeypatch.setattr(gen_voice, "SIMULADO", True, raising=False)
    monkeypatch.setattr(gen_voice, "MOTOR_USADO", "")

    gen_voice.escribir_manifest("palabra " * 100)

    datos = json.loads(manifest.read_text(encoding="utf-8"))
    assert datos["segundos"] is None
    assert datos["ppm"] is None


def test_gen_voice_hereda_el_plan_de_la_voz_anterior(tmp_path, monkeypatch):
    """El plan es la ppm que ya se midio; sin voz previa es la humana."""
    import gen_voice

    manifest = tmp_path / "voice_manifest.json"
    monkeypatch.setattr(gen_voice, "MANIFEST_PATH", manifest)
    monkeypatch.setattr(gen_voice, "DECLARACION_PATH", tmp_path / "declaracion_ia.txt")
    monkeypatch.setattr(gen_voice, "OUT_DIR", tmp_path)
    monkeypatch.setattr(gen_voice, "SIMULADO", False, raising=False)
    monkeypatch.setattr(gen_voice, "MOTOR_USADO", "humano")
    monkeypatch.setattr(gen_voice, "_segundos_reales", lambda: 120.0)

    gen_voice.escribir_manifest("palabra " * 270)
    assert json.loads(manifest.read_text(encoding="utf-8"))["plan_ppm"] == 135.0

    monkeypatch.setattr(gen_voice, "_segundos_reales", lambda: 67.5)
    gen_voice.escribir_manifest("palabra " * 270)  # 240 ppm
    datos = json.loads(manifest.read_text(encoding="utf-8"))
    assert datos["ppm"] == 240.0
    assert datos["plan_ppm"] == 135.0  # el plan se hereda de la voz previa

    monkeypatch.setattr(gen_voice, "_segundos_reales", lambda: 67.5)
    gen_voice.escribir_manifest("palabra " * 270)
    datos = json.loads(manifest.read_text(encoding="utf-8"))
    assert datos["plan_ppm"] == 240.0, "al repetir, el plan ya es la voz medida"


def test_texto_de_video_limpio_no_tiene_hallazgos():
    assert duracion.revisar_texto_video(
        "La red de Managua avisa antes de que falte el agua.", "narration.txt"
    ) == []


def test_texto_de_video_rechaza_simulado():
    hallazgos = duracion.revisar_texto_video(
        "Este es un panel simulado para la demo.", "narration.txt"
    )
    assert [h["gravedad"] for h in hallazgos] == ["critico"]
    assert "simulado" in hallazgos[0]["que"]


def test_texto_de_video_rechaza_managua_nicaragua():
    hallazgos = duracion.revisar_texto_video(
        "Brisa opera en Managua, Nicaragua.", "narration.txt"
    )
    assert len(hallazgos) == 1
    assert "Managua" in hallazgos[0]["que"]


def test_texto_de_video_rechaza_comentario_de_ia():
    hallazgos = duracion.revisar_texto_video(
        "Como IA, te muestro la consola.", "narration.txt"
    )
    assert [h["gravedad"] for h in hallazgos] == ["critico"]
    assert "IA" in hallazgos[0]["que"]
