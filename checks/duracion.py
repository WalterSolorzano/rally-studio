#!/usr/bin/env python3
"""
duracion.py -- Verifica que el video o la locucion no supere los 120 segundos.

Regla oficial del certamen: un video de mas de 120 s descalifica. No es una
observacion de patrones: es una base. Por eso este check falla con codigo 1.

No requiere ffprobe: si solo hay ffmpeg, lee la linea "Duration:" de su salida
de diagnostico. Tambien detecta si el archivo no tiene pista de audio.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

_RAIZ = pathlib.Path(__file__).resolve().parents[1]
if str(_RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(_RAIZ / "scripts"))

from comun import WPM  # noqa: E402

LIMITE_S = 120.0
MARGEN_S = 119.0  # por debajo de esto se duerme tranquilo
TOLERANCIA_RITMO = 0.10  # cuanto puede desviarse el ppm medido del plan
MANIFEST_VOZ = "voice_manifest.json"

_DURATION_RE = re.compile(r"Duration:\s*(\d+):(\d{2}):(\d{2}(?:\.\d+)?)")
_AUDIO_RE = re.compile(r"Stream #\d+:\d+.*?Audio:", re.IGNORECASE)

_PROHIBIDO_VIDEO = [
    (
        re.compile(r"\bsimulad[oa]s?\b|\bsimulaci[oó]n(?:es)?\b", re.IGNORECASE),
        "la palabra «simulado» o «simulación» no puede aparecer en el video",
        "Di el hecho sin adjetivo: la consola muestra la red, no una demo.",
    ),
    (
        re.compile(r"Managua\s*,?\s*Nicaragua", re.IGNORECASE),
        "«Managua, Nicaragua» sobra: el país no se dice como coletilla",
        "Deja solo «Managua».",
    ),
    (
        re.compile(
            r"\b(?:como (?:una? )?IA|soy (?:una? )?IA|modelo de lenguaje|"
            r"inteligencia artificial|prompt)\b",
            re.IGNORECASE,
        ),
        "comentario de la IA o del proceso dentro del video",
        "El video muestra el producto y el territorio, no cómo se hizo.",
    ),
]


def revisar_texto_video(texto: str, archivo: str | pathlib.Path) -> list[dict]:
    """Prohibiciones de lenguaje del video: nada de simulado, país ni meta-IA."""
    hallazgos: list[dict] = []
    for patron, que, hacer in _PROHIBIDO_VIDEO:
        match = patron.search(texto)
        if not match:
            continue
        hallazgos.append({
            "gravedad": "critico",
            "archivo": str(archivo),
            "que": f"{que}: «{match.group(0)}»",
            "hacer": hacer,
        })
    return hallazgos


def _candidatos(nombre: str) -> list[str]:
    return [
        os.environ.get(f"{nombre.upper()}_BINARY", ""),
        shutil.which(nombre) or "",
        shutil.which(f"{nombre}.exe") or "",
        str(pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links" / f"{nombre}.exe"),
    ]


def find_ffmpeg() -> str | None:
    """Busca ffmpeg en PATH, variable de entorno, winget o imageio-ffmpeg."""
    for candidato in _candidatos("ffmpeg"):
        if candidato and pathlib.Path(candidato).exists():
            return candidato
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and pathlib.Path(exe).exists():
            return exe
    except Exception:
        pass
    return None


def find_ffprobe() -> str | None:
    for candidato in _candidatos("ffprobe"):
        if candidato and pathlib.Path(candidato).exists():
            return candidato
    return None


def _probe_con_ffprobe(exe: str, ruta: pathlib.Path) -> tuple[float | None, bool]:
    cmd = [
        exe, "-v", "error",
        "-show_entries", "format=duration:stream=codec_type",
        "-of", "default=noprint_wrappers=1",
        str(ruta),
    ]
    salida = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if salida.returncode != 0:
        return None, False
    duracion = None
    tiene_audio = False
    for linea in salida.stdout.splitlines():
        if linea.startswith("duration="):
            try:
                duracion = float(linea.split("=", 1)[1])
            except ValueError:
                pass
        if linea.strip() == "codec_type=audio":
            tiene_audio = True
    return duracion, tiene_audio


def _probe_con_ffmpeg(exe: str, ruta: pathlib.Path) -> tuple[float | None, bool]:
    """ffmpeg -i escribe la metadata en stderr y devuelve codigo != 0."""
    salida = subprocess.run(
        [exe, "-hide_banner", "-i", str(ruta)],
        capture_output=True, text=True, errors="replace",
    )
    texto = salida.stderr
    match = _DURATION_RE.search(texto)
    if not match:
        return None, False
    horas, minutos, segundos = match.groups()
    duracion = int(horas) * 3600 + int(minutos) * 60 + float(segundos)
    return duracion, bool(_AUDIO_RE.search(texto))


def medir(ruta: pathlib.Path) -> tuple[float | None, bool, str]:
    """Devuelve (duracion_s, tiene_audio, motor_usado)."""
    if not ruta.exists():
        return None, False, "no existe"
    ffprobe = find_ffprobe()
    if ffprobe:
        duracion, audio = _probe_con_ffprobe(ffprobe, ruta)
        if duracion is not None:
            return duracion, audio, "ffprobe"
    ffmpeg = find_ffmpeg()
    if ffmpeg:
        duracion, audio = _probe_con_ffmpeg(ffmpeg, ruta)
        if duracion is not None:
            return duracion, audio, "ffmpeg"
    return None, False, "sin ffmpeg/ffprobe"


def revisar_ritmo(ruta: pathlib.Path) -> list[dict]:
    """El ppm que de verdad salio frente al que el guion supone.

    Sin manifest no hay dato, y sin dato no hay hallazgo: este check no adivina.
    Una pista simulada (metronomo) no mide voz; su ppm es fabricado y se ignora.
    """
    manifest = ruta.parent / MANIFEST_VOZ
    if not manifest.exists():
        return []
    try:
        datos = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if datos.get("simulado"):
        return []
    palabras = datos.get("palabras")
    segundos = datos.get("segundos")
    if not palabras or not segundos:
        return []
    ppm = datos.get("ppm") or (palabras / segundos * 60)
    plan = float(datos.get("plan_ppm") or WPM)
    desvio = (ppm - plan) / plan
    if abs(desvio) <= TOLERANCIA_RITMO:
        return []
    duracion_plan = palabras / plan * 60
    if ppm > plan:
        # La voz salio mas rapida que la tasa con la que se escribio el guion:
        # las mismas palabras duran menos de lo previsto y el video se queda con
        # huecos. Falta guion, no sobra voz.
        hacer = (f"La voz dice {palabras} palabras en {segundos:.0f} s; a {plan:.0f} ppm "
                 f"tardarian {duracion_plan:.0f} s. La voz va mas rapido que el guion: "
                 f"escribe mas guion. No aceleres la grabacion para llenar el tiempo.")
    else:
        # Habla mas lento que el guion supuesto: la locucion no cabe en el video.
        hacer = (f"La voz dice {palabras} palabras en {segundos:.0f} s; a {plan:.0f} ppm "
                 f"tardarian {duracion_plan:.0f} s. La voz va mas lento que el guion: "
                 f"recorta el guion. No estires el audio para cuadrar el tiempo.")
    return [{
        "gravedad": "importante",
        "archivo": str(manifest),
        "que": (f"la voz entregada va a {ppm:.0f} ppm, {desvio:+.0%} sobre el plan "
                f"de {plan:.0f} ppm"),
        "hacer": hacer,
    }]


def revisar(ruta: pathlib.Path) -> list[dict]:
    hallazgos: list[dict] = []
    duracion, audio, motor = medir(ruta)
    if duracion is None:
        hallazgos.append({
            "gravedad": "critico",
            "archivo": str(ruta),
            "que": f"No se pudo leer la duracion ({motor})",
            "hacer": "Instala ffmpeg (winget install Gyan.FFmpeg) o define FFMPEG_BINARY",
        })
        return hallazgos
    if duracion > LIMITE_S:
        hallazgos.append({
            "gravedad": "critico",
            "archivo": str(ruta),
            "que": f"{duracion:.1f} s supera el limite oficial de {LIMITE_S:.0f} s",
            "hacer": "Corta al menos {:.1f} s antes de subir; el exceso descalifica".format(duracion - LIMITE_S),
        })
    elif duracion > MARGEN_S:
        hallazgos.append({
            "gravedad": "importante",
            "archivo": str(ruta),
            "que": f"{duracion:.1f} s entra en la zona de riesgo (> {MARGEN_S:.0f} s)",
            "hacer": "Deja 1-2 s de holgura por redondeos del reproductor",
        })
    if ruta.suffix.lower() in {".mp4", ".mov", ".mkv"} and not audio:
        hallazgos.append({
            "gravedad": "critico",
            "archivo": str(ruta),
            "que": "El contenedor no tiene pista de audio",
            "hacer": "Reexporta con la locucion incluida antes de subir",
        })
    hallazgos.extend(revisar_ritmo(ruta))
    return hallazgos


def formatear(hallazgos: list[dict]) -> str:
    if not hallazgos:
        return "  OK: duracion dentro de la regla oficial (<= 120 s)."
    lineas = []
    for h in hallazgos:
        icono = "X" if h["gravedad"] == "critico" else "!"
        lineas.append(f"  [{icono}] {h['archivo']}: {h['que']} -> {h['hacer']}")
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    rutas = [pathlib.Path(p) for p in argv] if argv else [
        pathlib.Path("assets/voice/narration.mp4"),
    ]
    texto_video = pathlib.Path("script/narration.txt")
    hallazgos_texto = (
        revisar_texto_video(texto_video.read_text(encoding="utf-8"), texto_video)
        if texto_video.exists()
        else []
    )
    presentes = [p for p in rutas if p.exists()]
    if not presentes:
        print("  PENDIENTE: no hay archivos de video/locucion para medir.")
        print("  Rutas buscadas: " + ", ".join(str(p) for p in rutas))
        if hallazgos_texto:
            print(formatear(hallazgos_texto))
            return 1
        return 1
    hallazgos: list[dict] = list(hallazgos_texto)
    for ruta in presentes:
        duracion, _, motor = medir(ruta)
        etiqueta = f"{duracion:.1f} s" if duracion is not None else "ilegible"
        print(f"  {ruta}: {etiqueta} [{motor}]")
        hallazgos.extend(revisar(ruta))
    print(formatear(hallazgos))
    return 1 if any(h["gravedad"] == "critico" for h in hallazgos) else 0


if __name__ == "__main__":
    raise SystemExit(main())
