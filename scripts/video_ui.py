#!/usr/bin/env python3
"""video_ui.py -- Montaje final del video UI (plan base v2, Tarea 3.5).

Entra:  shotlist del contrato de recorrido (con `png` o `clip` por shot) y una
        resolucion. Sale: un mp4 <= 120 s y su manifiesto.

Regla dura: si la suma de duracion_ms supera 120 s, el montaje falla ANTES de
escribir el entregable. La validacion final vuelve a medir con ffmpeg.

La paleta del manifiesto sale SOLO de `brand/palette.json` del proyecto (frontera);
nunca del motor. Narracion/musica son opcionales (un archivo de audio existente).
"""
import json
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PALETA = RAIZ / "brand" / "palette.json"
TOTAL_MAX_MS = 120_000


class ErrorVideo(RuntimeError):
    """Fallo controlado del montaje (contrato excedido, ffmpeg, sin piezas)."""


def _ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def duracion_s(ruta: Path) -> float:
    import re

    proc = subprocess.run([_ffmpeg(), "-i", str(ruta)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr or "")
    if not m:
        raise ErrorVideo(f"no se pudo leer la duracion de {ruta}")
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def _paleta_proyecto() -> dict:
    try:
        datos = json.loads(PALETA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if datos.get("_status") != "aprobada":
        return {}
    claves = ("primary", "accent", "bg", "text_main", "secondary")
    return {k: datos[k] for k in claves if isinstance(datos.get(k), str)}


def _segmento(shot: dict, indice: int, tmp: Path, w: int, h: int) -> Path:
    dur = max(100, int(shot.get("duracion_ms", 0) or 0)) / 1000.0
    seg = tmp / f"seg{indice:02d}.mp4"
    src = shot.get("clip") or shot.get("png")
    if src and Path(src).exists():
        if str(src).lower().endswith((".png", ".jpg", ".jpeg")):
            cmd = [_ffmpeg(), "-y", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(src)]
        else:
            cmd = [_ffmpeg(), "-y", "-i", str(src), "-t", f"{dur:.3f}"]
    else:
        cmd = [_ffmpeg(), "-y", "-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:d={dur:.3f}"]
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
          f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,format=yuv420p")
    cmd += ["-vf", vf, "-r", "25", "-pix_fmt", "yuv420p", str(seg)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0 or not seg.exists():
        raise ErrorVideo(f"ffmpeg no genero el segmento {indice}: {(proc.stderr or '')[-200:]}")
    return seg


def montar(shots: list[dict], salida="deliverables/video_ui.mp4",
           resolucion=(1280, 720), audio=None) -> dict:
    total = sum(int(s.get("duracion_ms", 0) or 0) for s in shots)
    if total > TOTAL_MAX_MS:
        raise ErrorVideo(f"el contrato suma {total} ms > 120000 ms (120 s): no se renderiza")
    if not shots:
        raise ErrorVideo("no hay shots para montar")
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    w, h = resolucion
    with tempfile.TemporaryDirectory(dir=salida.parent) as tmp:
        tmp = Path(tmp)
        segs = [_segmento(s, i, tmp, w, h) for i, s in enumerate(shots, 1)]
        lista = tmp / "concat.txt"
        lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf-8")
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
              f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,format=yuv420p")
        proc = subprocess.run(
            [_ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
             "-vf", vf, "-r", "25", "-pix_fmt", "yuv420p", str(salida)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0 or not salida.exists():
            raise ErrorVideo(f"ffmpeg no monto el video: {(proc.stderr or '')[-200:]}")

    if audio and Path(audio).exists():
        con_audio = salida.with_name(salida.stem + "_audio.mp4")
        proc = subprocess.run(
            [_ffmpeg(), "-y", "-i", str(salida), "-i", str(audio),
             "-c:v", "copy", "-c:a", "aac", "-shortest", str(con_audio)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode == 0 and con_audio.exists():
            con_audio.replace(salida)

    dur = duracion_s(salida)
    if dur > 120.5:  # margen de 0.5 s por el redondeo de ffmpeg
        salida.unlink(missing_ok=True)
        raise ErrorVideo(f"el video final mide {dur:.1f} s (> 120 s): descartado")

    manifest = salida.with_suffix(".json")
    datos = {
        "salida": str(salida),
        "duracion_s": round(dur, 3),
        "resolucion": [w, h],
        "paleta": _paleta_proyecto(),
        "piezas": [s.get("accion", "shot") for s in shots],
    }
    manifest.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"salida": str(salida), "duracion_s": round(dur, 3), "manifest": str(manifest)}


def main(argv: list[str] | None = None) -> int:
    import sys

    argv = argv or sys.argv[1:]
    salida = argv[0] if argv else "deliverables/video_ui.mp4"
    from build_shotlist import cargar_recorrido_ui

    shots, errores = cargar_recorrido_ui()
    if errores:
        print("Contrato de recorrido invalido:")
        for e in errores:
            print(f"  - {e}")
        return 1
    try:
        res = montar(shots, salida)
    except ErrorVideo as e:
        print(f"No se pudo montar: {e}")
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
