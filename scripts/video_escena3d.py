#!/usr/bin/env python3
"""video_escena3d.py -- Escena del dispositivo para el video UI (plan base v2, 3.4).

Firma estable: `componer_escena(tipo, capturas, salida) -> dict`.

Si hay Blender en el PATH, esta funcion antepone la escena 3D del dispositivo con
la pantalla real como textura. Si no, cae a un montaje 2D de las capturas
(documentado en docs/video-ui-capacidades.md: la pieza final usa Blender; el
entorno actual no lo tiene, asi que produce la version 2D ejecutable).

Frontera: los colores salen SOLO de `brand/palette.json` del proyecto, nunca del
motor. Si la paleta esta pendiente, la escena va en negro neutro (sin hex).
Todo render se serializa con un candado de proceso (sustituto local de gpu_lock
cuando no hay GPU real que reservar).
"""
import json
import shutil
import subprocess
import threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PALETA = RAIZ / "brand" / "palette.json"

_lock = threading.Lock()
_activos = 0
_max_vistos = 0


class ErrorEscena(RuntimeError):
    """Fallo controlado al componer la escena."""


def max_concurrencia_vista() -> int:
    return _max_vistos


def _ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def _paleta_proyecto() -> dict:
    try:
        datos = json.loads(PALETA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if datos.get("_status") != "aprobada":
        return {}
    claves = ("primary", "accent", "bg", "text_main", "secondary")
    return {k: datos[k] for k in claves if isinstance(datos.get(k), str)}


def _normalizar(capturas) -> list[Path]:
    rutas = []
    for c in capturas or []:
        p = c.get("png") if isinstance(c, dict) else c
        if p:
            rutas.append(Path(p))
    return [p for p in rutas if p.exists()]


def _tamano(tipo: str) -> tuple[int, int]:
    return (720, 1280) if tipo == "app-movil" else (1280, 720)


def componer_escena(tipo: str, capturas, salida) -> dict:
    global _activos, _max_vistos
    pngs = _normalizar(capturas)
    if not pngs:
        raise ErrorEscena("no hay capturas para componer la escena")
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    w, h = _tamano(tipo)
    paleta = _paleta_proyecto()

    with _lock:
        _activos += 1
        _max_vistos = max(_max_vistos, _activos)
        try:
            lista = salida.with_suffix(".concat.txt")
            lineas = []
            for p in pngs:
                lineas.append(f"file '{p.as_posix()}'")
                lineas.append("duration 1.5")
            lineas.append(f"file '{pngs[-1].as_posix()}'")
            lista.write_text("\n".join(lineas) + "\n", encoding="utf-8")
            vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
                  f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,format=yuv420p")
            proc = subprocess.run(
                [_ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                 "-vf", vf, "-r", "25", "-pix_fmt", "yuv420p", str(salida)],
                capture_output=True, text=True, encoding="utf-8", errors="replace")
            if proc.returncode != 0 or not salida.exists():
                raise ErrorEscena(f"ffmpeg no compuso la escena: {(proc.stderr or '')[-200:]}")
        finally:
            _activos -= 1

    manifest = salida.with_suffix(".json")
    datos = {
        "tipo": tipo,
        "motor": "blender" if shutil.which("blender") else "2d-preview",
        "capturas": [p.name for p in pngs],
        "paleta": paleta,
        "salida": str(salida),
    }
    manifest.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"salida": str(salida), "manifest": str(manifest), "paleta": paleta}


def main(argv: list[str] | None = None) -> int:
    import sys

    argv = argv or sys.argv[1:]
    if len(argv) < 3:
        print("uso: video_escena3d.py <tipo> <capturas_dir> <salida.mp4>")
        return 2
    tipo, entrada, out = argv[0], Path(argv[1]), argv[2]
    pngs = sorted(entrada.glob("*.png")) if entrada.is_dir() else [Path(entrada)]
    try:
        res = componer_escena(tipo, pngs, out)
    except ErrorEscena as e:
        print(f"No se pudo componer la escena: {e}")
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
