#!/usr/bin/env python3
"""
gen_voice.py -- Locucion del video pitch (<= 120s).
Camino normal: la voz de una persona del equipo lee el guion y entrega el audio
(python scripts/gen_voice.py --humano audio.m4a). Es el camino recomendado: el
o unico que el pautado no tiene que declarar como IA.
Si no hay grabacion, sintetiza con el motor disponible segun hardware:
1. Chatterbox TTS (si hay GPU VRAM >= 4GB con CUDA, control de emocion).
2. Kokoro TTS (ligero, Apache 2.0, CPU o GPU modesta).
3. Piper TTS (CPU offline, requiere PIPER_MODEL; licencia de cada voz aparte).
4. edge-tts (necesita red).
Las voces que el humano rechazo por sonar a IA estan baneadas por id.
Sin motor utilizable el script se detiene: una pista de metronomo no es locucion.

La entrega oficial es assets/voice/narration.mp4 (MP4 con audio AAC, sin video).
Los motores generan WAV/MP3 temporales y se transcodifican con ffmpeg.
Toda voz sintetica deja constancia en assets/voice/voice_manifest.json y en
assets/voice/declaracion_ia.txt. El pautado debe declarar el uso de IA.
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import os
import re
from comun import WPM, utf8
utf8()

BRIEF_PATH = pathlib.Path("brief.json")
NARRATION_PATH = pathlib.Path("script/narration.txt")
OUT_DIR = pathlib.Path("assets/voice")
OUT_MP4 = OUT_DIR / "narration.mp4"
TMP_MP3 = OUT_DIR / "narration.tmp.mp3"
TMP_WAV = OUT_DIR / "narration.tmp.wav"
MANIFEST_PATH = OUT_DIR / "voice_manifest.json"
DECLARACION_PATH = OUT_DIR / "declaracion_ia.txt"

MOTOR_USADO = ""
SIMULADO = False

# §71: el humano rechazo estas voces por sonar a IA. Se banean por id, no por
# motor: un motor puede seguir util con otra voz, pero esta voz no vuelve.
VOZ_KOKORO = "ef_dora"
VOZ_EDGE = "es-NI-FedericoNeural"
VOCES_PROHIBIDAS = {
    VOZ_KOKORO: "Kokoro, registro femenino generico: baneada por sonar a IA (§71)",
    VOZ_EDGE: "edge-tts, 179 ppm: baneada por sonar a IA (§71/§124)",
}


def voz_prohibida(voz: str):
    """Devuelve el motivo si la voz esta baneada; None si puede usarse."""
    return VOCES_PROHIBIDAS.get((voz or "").strip())

DECLARACION_PLANTILLA = (
    "Declaracion de voz: la locucion de este video fue generada con sintesis de voz "
    "por IA ({motor}). El guion, la investigacion y la edicion son del equipo. "
    "La voz se declara por transparencia ante el jurado."
)


def find_ffmpeg():
    """Localiza ffmpeg sin depender de que este en el PATH."""
    candidates = [
        os.environ.get("FFMPEG_BINARY"),
        shutil.which("ffmpeg"),
        r"C:\Program Files\Agent\dlls\x64\ffmpeg.exe",
        r"C:\ffmpeg\bin\ffmpeg.exe",
        str(pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe"),
    ]
    for candidate in candidates:
        if candidate and pathlib.Path(candidate).exists():
            return candidate
    return None


def convert_to_mp4(source):
    """Convierte WAV/MP3 a MP4 con audio AAC. Devuelve True si la entrega existe."""
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("  ERROR: ffmpeg no esta instalado. Instala ffmpeg o define FFMPEG_BINARY.")
        return False
    if not pathlib.Path(source).exists():
        print(f"  ERROR: no existe el audio temporal {source}.")
        return False
    cmd = [
        ffmpeg, "-y", "-i", str(source), "-vn",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "1",
        "-movflags", "+faststart", "-f", "mp4", str(OUT_MP4),
    ]
    result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if result.returncode != 0 or not OUT_MP4.exists():
        print("  ERROR: ffmpeg no pudo crear narration.mp4.")
        print(result.stderr.decode("utf-8", errors="replace")[-600:])
        return False
    return True

def get_clean_narration_text():
    if not NARRATION_PATH.exists():
        print(f"ERROR: {NARRATION_PATH} no existe. Ejecuta python scripts/gen_script.py primero.")
        sys.exit(1)
    raw = NARRATION_PATH.read_text(encoding="utf-8")
    clean_lines = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        # Comentarios y cabeceras del guion no se leen: contarlas inflaba las
        # palabras de un narration.txt que aun decia "# Pendiente de generar".
        if line.startswith("#"):
            continue
        # Encabezados de tiempo [A1 - 0:00 - 0:20] y marcas de pausa
        # [pausa 0.6 s]: son instrucciones, no frases.
        if line.startswith("[") and line.endswith("]"):
            continue
        line = " ".join(re.sub(r"\[pausa[^\]]*\]", " ", line).split())
        if line:
            clean_lines.append(line)
    return " ".join(clean_lines)

def _finalizar(motor, fuente):
    """Transcodifica y, si la entrega existe, registra el motor real usado."""
    global MOTOR_USADO
    if convert_to_mp4(fuente):
        MOTOR_USADO = motor
        return True
    return False


def try_piper(text):
    """Piper: TTS neuronal offline en CPU. Requiere PIPER_BINARY y PIPER_MODEL."""
    print("  Intentando sintesis con Piper TTS (offline, CPU)...")
    exe = os.environ.get("PIPER_BINARY") or shutil.which("piper") or shutil.which("piper.exe")
    modelo = os.environ.get("PIPER_MODEL")
    if not exe:
        print("  INFO: Piper no esta instalado en este entorno.")
        return False
    if not modelo or not pathlib.Path(modelo).exists():
        print("  INFO: Piper existe pero falta PIPER_MODEL (ruta al .onnx de la voz).")
        return False
    try:
        result = subprocess.run(
            [exe, "--model", modelo, "--output_file", str(TMP_WAV)],
            input=text.encode("utf-8"),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        if result.returncode != 0 or not TMP_WAV.exists():
            print("  WARN: Piper no genero audio.")
            return False
        return _finalizar("piper", TMP_WAV)
    except Exception as e:
        print(f"  WARN: Piper fallo: {e}")
        return False


def try_chatterbox(text, vram):
    print("  Intentando sintesis con Chatterbox TTS (emocion y presencia)...")
    try:
        from chatterbox.tts import ChatterboxTTS
        import torch
        import torchaudio
        device = "cuda" if (vram >= 4 and torch.cuda.is_available()) else "cpu"
        model = ChatterboxTTS.from_pretrained(device=device)
        wav = model.generate(text, exps=0.8, cfg_weight=0.45)
        torchaudio.save(str(TMP_WAV), wav, model.sr)
        return _finalizar("chatterbox", TMP_WAV)
    except ImportError:
        print("  INFO: Chatterbox no esta instalado en este entorno.")
        return False
    except Exception as e:
        print(f"  WARN: Chatterbox fallo durante la ejecucion: {e}")
        return False

def try_kokoro(text):
    motivo = voz_prohibida(VOZ_KOKORO)
    if motivo:
        print(f"  BANEADA: voz '{VOZ_KOKORO}' no se usa. {motivo}")
        return False
    print("  Intentando sintesis con Kokoro TTS (modelo rapido y natural)...")
    try:
        from kokoro import KPipeline
        import soundfile as sf
        import numpy as np
        pipeline = KPipeline(lang_code="e")
        # 0.92 es la cadencia natural de esta voz. No se toca: estirar la voz
        # para cuadrar un numero fue el error del simulacro. Si no entra, se
        # corta el guion.
        generator = pipeline(text, voice=VOZ_KOKORO, speed=0.92, split_pattern=r"\n+")
        chunks = [audio for _, _, audio in generator]
        if chunks:
            full_audio = np.concatenate(chunks)
            sf.write(str(TMP_WAV), full_audio, 24000)
            return _finalizar("kokoro", TMP_WAV)
        return False
    except ImportError:
        print("  INFO: Kokoro no esta instalado en este entorno.")
        return False
    except Exception as e:
        print(f"  WARN: Kokoro fallo: {e}")
        return False

def try_edge_tts(text):
    motivo = voz_prohibida(VOZ_EDGE)
    if motivo:
        print(f"  BANEADA: voz '{VOZ_EDGE}' no se usa. {motivo}")
        return False
    print("  Intentando sintesis con Edge TTS (motor neural)...")
    try:
        import edge_tts
        import asyncio
        async def _run():
            communicate = edge_tts.Communicate(text, VOZ_EDGE)
            await communicate.save(str(TMP_MP3))
        asyncio.run(_run())
        if TMP_MP3.exists() and TMP_MP3.stat().st_size > 1000:
            return _finalizar("edge-tts", TMP_MP3)
        return False
    except ImportError:
        print("  INFO: edge-tts no esta instalado.")
        return False
    except Exception as e:
        print(f"  WARN: edge-tts fallo: {e}")
        return False

def aceptar_voz_humana(ruta):
    """Toma la grabacion del equipo como locucion oficial (§71).

    El camino normal no es un motor TTS: una persona lee el guion y entrega el
    audio. Se transcodifica a la misma entrega (MP4/AAC) y el manifiesto queda
    con motor "humano" para que el pautado no declare IA que no existe.
    """
    global MOTOR_USADO
    origen = pathlib.Path(ruta)
    if not origen.is_file():
        print(f"  ERROR: no existe el audio grabado {origen}.")
        return False
    print(f"\n  Voz humana: {origen.name} ({origen.stat().st_size / 1024 / 1024:.2f} MB)")
    MOTOR_USADO = "humano"
    if not convert_to_mp4(origen):
        MOTOR_USADO = ""
        return False
    # Una declaracion de IA anterior ya no aplica a una voz humana.
    if DECLARACION_PATH.exists():
        DECLARACION_PATH.unlink()
    return True


def _segundos_reales():
    """Duracion medida del MP4 entregado. None si no hay forma de leerla."""
    raiz = pathlib.Path(__file__).resolve().parents[1]
    if str(raiz) not in sys.path:
        sys.path.insert(0, str(raiz))
    try:
        from checks import duracion

        segundos, _, _ = duracion.medir(OUT_MP4)
        return round(segundos, 1) if segundos else None
    except Exception:
        return None


def escribir_manifest(texto):
    """Deja constancia del motor real. Sin esto no se puede declarar IA con honestidad.

    Tambien guarda los segundos medidos y el ppm real: la tasa que el guion supone
    (comun.WPM) no siempre es la que el motor entrega, y checks/duracion.py compara
    ambas. Sin el dato medido esa comparacion se hace a ciegas.
    """
    import datetime

    motor = MOTOR_USADO or "desconocido"
    sintetica = motor not in {"humano"}
    palabras = len(texto.split())
    segundos = _segundos_reales()
    # Contra que ppm se escribio el guion: la voz anterior medida si existe,
    # si no la humana (comun.WPM). Sin esto el check comparaba la voz de un
    # humano lento contra 135 y aconsejaba recortar cuando habia que escribir mas.
    ritmo_previo = None
    try:
        previo = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        if not previo.get("simulado"):
            medido = float(previo.get("ppm") or 0) or None
            # Un ppm fuera del rango de habla (60-400) es una medida rota: si se
            # hereda, el plan se vuelve absurdo (se llego a heredar 6 ppm) y el
            # check de ritmo pide recortar un guion que esta bien.
            if medido and 60 <= medido <= 400:
                ritmo_previo = medido
    except (OSError, ValueError, TypeError):
        ritmo_previo = None
    plan_ppm = round(ritmo_previo or WPM, 1)
    datos = {
        "generado": datetime.datetime.now().isoformat(timespec="seconds"),
        "motor": motor,
        "declarar_ia": sintetica,
        "simulado": SIMULADO,
        "watermark": "PerTh" if motor == "chatterbox" else None,
        "palabras": palabras,
        "segundos": segundos,
        "plan_ppm": plan_ppm,
        "ppm": round(palabras / segundos * 60, 1) if segundos and palabras else None,
        "archivo": str(OUT_MP4),
        "nota": (
            "Pista guia, NO es locucion final." if SIMULADO
            else "Voz sintetica: declarar en el pautado." if sintetica
            else "Voz humana grabada."
        ),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if sintetica:
        DECLARACION_PATH.write_text(
            DECLARACION_PLANTILLA.format(motor=motor) + "\n", encoding="utf-8"
        )
    print(f"  Registro de voz: {MANIFEST_PATH} (motor: {motor})")
    if sintetica and not SIMULADO:
        print("  DECLARAR IA: copia la linea de assets/voice/declaracion_ia.txt al pautado.")
    if SIMULADO:
        print("  AVISO: la pista es guia. No la presentes como locucion final.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Locucion del pitch: usa la grabacion del equipo (--humano) o sintetiza si no hay voz (un proceso GPU a la vez)."
    )
    parser.add_argument(
        "--si",
        action="store_true",
        help="sintetiza aunque narration.txt salga vacio",
    )
    parser.add_argument(
        "--humano",
        metavar="AUDIO",
        default=None,
        help="usa la grabacion del equipo (wav/mp3/m4a) como locucion, sin TTS",
    )
    args = parser.parse_args(argv)

    text = get_clean_narration_text()
    if args.humano:
        if not text.strip() and not args.si:
            print("ALTO: script/narration.txt sin texto; el ppm de la voz no se puede medir.")
            return 1
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        if not aceptar_voz_humana(args.humano):
            return 1
        escribir_manifest(text)
        print(f"\n  OK: locucion humana en {OUT_MP4} "
              f"(el pautado no declara IA: la voz es del equipo)")
        return 0
    if not text.strip() and not args.si:
        # Sin guion la sintesis deja audio y manifiesto de relleno que parecen entregables.
        print("ALTO: script/narration.txt sin texto. assets/voice se queda como esta.")
        return 1

    if "[PENDIENTE]" in text.upper():
        # Los marcadores son instrucciones para el equipo, no frases para leer:
        # sintetizarlas deja una locucion que dice "PENDIENTE" en el video.
        print(
            "ALTO: script/narration.txt conserva marcadores [PENDIENTE]. "
            "Completa esas frases en el guion antes de sintetizar la voz."
        )
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    brief = json.loads(BRIEF_PATH.read_text(encoding="utf-8")) if BRIEF_PATH.exists() else {}
    vram = float(brief.get("pc_gpu_vram_gb", 0))

    word_count = len(text.split())
    print("\n" + "═" * 60)
    print("  MOTOR DE SINTESIS DE VOZ Y LOCUCION (RALLY STUDIO)")
    print("═" * 60)
    print(f"  Texto a sintetizar: {word_count} palabras.")
    print(f"  Recursos detectados: GPU VRAM = {vram} GB.")

    success = False
    if vram >= 4:
        success = (
            try_chatterbox(text, vram) or try_kokoro(text)
            or try_piper(text) or try_edge_tts(text)
        )
    else:
        success = (
            try_kokoro(text) or try_piper(text)
            or try_edge_tts(text) or try_chatterbox(text, vram)
        )

    if not success:
        # §71: una pista de metronomo no es locucion. Se dice que falta y se para.
        print("\n  ALTO: ningun motor entrego voz.")
        print("  Camino normal: graba tu voz leyendo el guion y entrega el audio con")
        print("    python scripts/gen_voice.py --humano ruta/al/audio.wav")
        print("  Voces sinteticas baneadas por sonar a IA:")
        for voz, motivo in VOCES_PROHIBIDAS.items():
            print(f"    - {voz}: {motivo}")
        return 1

    if OUT_MP4.exists():
        escribir_manifest(text)
        for temp in (TMP_WAV, TMP_MP3):
            if temp.exists():
                temp.unlink()
        size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
        print(f"\n  OK: Locucion MP4 (AAC) lista en {OUT_MP4} ({size_mb:.2f} MB)")
        return 0
    print("\n  ERROR: No se pudo generar la locucion en MP4.")
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
