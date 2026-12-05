#!/usr/bin/env python3
"""video_captura.py -- Captura un recorrido UI real con Playwright (plan base v2, 3.3).

Entra:  shotlist (lista de shots del contrato de recorrido) + base_url.
Sale:   por cada shot, un video `NN.<accion>.mp4` y una captura `NN.<accion>.png`
        en salida_dir (los intermedios viven en `audit/video_ui/shots/`).

Decisión de cursor/clicks: Playwright ya graba el cursor en la grabación nativa;
el click se resalta tomando una captura antes y otra después del click. Si hiciera
falta overlay CSS, se inyecta en el fixture; aquí basta con el frame contrastado.

No toca `rally_service.py`: solo navega hacia la URL dada.
"""
import re
import shutil
import tempfile
from pathlib import Path

_VIEWPORT_MOVIL = {"width": 390, "height": 844}
_VIEWPORT_DESK = {"width": 1440, "height": 900}
_DURACION_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")


class ErrorCaptura(RuntimeError):
    """Fallo controlado del capturador (red, navegador, ffmpeg)."""


def _ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def duracion_s(ruta: Path) -> float:
    """Duración del video en segundos, leída del `ffmpeg -i`."""
    import subprocess

    proc = subprocess.run([_ffmpeg(), "-i", str(ruta)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = _DURACION_RE.search(proc.stderr or "")
    if not m:
        raise ErrorCaptura(f"no se pudo leer la duracion de {ruta}")
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def _recortar(entrada: Path, salida: Path, segundos: float) -> None:
    import subprocess

    proc = subprocess.run(
        [_ffmpeg(), "-y", "-i", str(entrada), "-t", f"{segundos:.3f}", "-an", str(salida)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0 or not salida.exists():
        raise ErrorCaptura(f"ffmpeg no pudo recortar {entrada.name}: {(proc.stderr or '')[-200:]}")


def _ejecutar_accion(page, shot: dict, pre_png: Path) -> None:
    accion = shot.get("accion")
    selector = str(shot.get("selector", "")).strip()
    if accion == "click" and selector:
        page.screenshot(path=str(pre_png))
        page.click(selector, timeout=5000)
        page.wait_for_timeout(200)
    elif accion == "type" and selector:
        page.fill(selector, "texto")
    elif accion == "swipe":
        page.mouse.move(200, 700)
        page.mouse.down()
        page.mouse.move(200, 200, steps=10)
        page.mouse.up()
    elif accion in {"zoom_in", "orbit_3d", "reveal"}:
        page.wait_for_timeout(100)  # la camara/zoom lo compone el montaje final


def capturar_recorrido(shots: list[dict], base_url: str, salida_dir: Path) -> list[dict]:
    """Ejecuta el recorrido y devuelve [{shot, video, png, pre_png?}]."""
    from playwright.sync_api import sync_playwright

    salida_dir = Path(salida_dir)
    padre = salida_dir.parent
    padre.mkdir(parents=True, exist_ok=True)
    registros: list[dict] = []
    try:
        with tempfile.TemporaryDirectory(dir=padre) as tmp:
            tmp = Path(tmp)
            videos = tmp / "videos"
            videos.mkdir()
            fuera = tmp / "final"
            fuera.mkdir()
            with sync_playwright() as p:
                navegador = p.chromium.launch()
                try:
                    for i, shot in enumerate(shots, 1):
                        movil = shot.get("tipo_vista") == "app-movil"
                        vp = _VIEWPORT_MOVIL if movil else _VIEWPORT_DESK
                        antes = {f for f in videos.glob("*")}
                        ctx = navegador.new_context(
                            viewport=vp,
                            has_touch=movil,
                            is_mobile=movil,
                            device_scale_factor=3 if movil else 2,
                            record_video_dir=str(videos),
                            record_video_size=vp,
                        )
                        page = ctx.new_page()
                        page.goto(base_url, timeout=15000, wait_until="load")
                        page.evaluate("document.fonts.ready")
                        pre_png = fuera / f"{i:02d}.{shot.get('accion')}.pre.png"
                        _ejecutar_accion(page, shot, pre_png)
                        page.wait_for_timeout(int(shot.get("duracion_ms", 0) or 0))
                        png = fuera / f"{i:02d}.{shot.get('accion')}.png"
                        page.screenshot(path=str(png), animations="disabled", caret="hide")
                        ctx.close()
                        nuevos = [f for f in videos.glob("*") if f not in antes]
                        if not nuevos:
                            raise ErrorCaptura(f"shot {i}: Playwright no grabo video")
                        crudo = max(nuevos, key=lambda f: f.stat().st_mtime)
                        mp4 = fuera / f"{i:02d}.{shot.get('accion')}.mp4"
                        _recortar(crudo, mp4, int(shot.get("duracion_ms", 0) or 0) / 1000.0)
                        reg = {"shot": shot, "video": mp4, "png": png}
                        if pre_png.exists():
                            reg["pre_png"] = pre_png
                        registros.append(reg)
                finally:
                    navegador.close()
            # éxito: mover todo a salida_dir (nunca antes)
            salida_dir.mkdir(parents=True, exist_ok=True)
            finales = []
            for reg in registros:
                nuevo = {}
                for k, v in reg.items():
                    if isinstance(v, Path):
                        destino = salida_dir / v.name
                        shutil.move(str(v), str(destino))
                        nuevo[k] = destino
                    else:
                        nuevo[k] = v
                finales.append(nuevo)
            return finales
    except ErrorCaptura:
        raise
    except Exception as e:  # noqa: BLE001
        raise ErrorCaptura(f"no se pudo capturar el recorrido: {e}") from e


def main(argv: list[str] | None = None) -> int:
    import json
    import sys

    argv = argv or sys.argv[1:]
    if len(argv) < 2:
        print("uso: video_captura.py <base_url> <salida_dir>")
        return 2
    from build_shotlist import cargar_recorrido_ui

    shots, errores = cargar_recorrido_ui()
    if errores:
        print("Contrato de recorrido invalido:")
        for e in errores:
            print(f"  - {e}")
        return 1
    try:
        res = capturar_recorrido(shots, argv[0], Path(argv[1]))
    except ErrorCaptura as e:
        print(f"No se pudo verificar: {e}")
        return 1
    print(json.dumps([{k: str(v) for k, v in r.items() if k != "shot"} for r in res],
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
