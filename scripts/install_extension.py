#!/usr/bin/env python3
"""install_extension.py -- instala una extensión de `packaging/capas.json` (spec §4).

Fallo no-op: si un paso falla, no toca ningún archivo del CORE. Por defecto es
`--dry-run`; instala de verdad solo con `--si`. La descarga real se delega a un
ejecutor (aquí simulado por defecto).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAPAS = RAIZ / "packaging" / "capas.json"


def _capas(ruta=None) -> dict:
    ruta = Path(ruta) if ruta else CAPAS
    return json.loads(ruta.read_text(encoding="utf-8"))


def verificar_render_local() -> bool:
    """Abre una página local con JS y confirma que el contenido dinámico se renderiza.

    Es la prueba de que el navegador ve lo que `urllib`/fetch no ve: el DOM que
    arma el JavaScript. No usa red: el HTML va embebido con `set_content`.
    """
    from playwright.sync_api import sync_playwright

    html = (
        "<div id='out'></div>"
        "<script>document.getElementById('out').textContent='RENDER-'+(2+3)</script>"
    )
    with sync_playwright() as p:
        nav = p.chromium.launch()
        try:
            pag = nav.new_page()
            pag.set_content(html)
            pag.wait_for_selector("#out")
            texto = pag.inner_text("#out")
        finally:
            nav.close()
    return "RENDER-5" in texto


def _registrar_mcp() -> None:
    """Registra el MCP del navegador sin tocar `opencode.json` (protegido).

    Escribe un fragmento propio en `audit/` que el dueño decide fusionar; el
    instalador nunca reescribe configuración ajena.
    """
    destino = RAIZ / "audit" / "navegador_mcp.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps({
        "mcpServers": {
            "browser": {"command": "npx", "args": ["-y", "@playwright/mcp@latest"]}
        }
    }, indent=2, ensure_ascii=False), encoding="utf-8")


def _ejecutor_real(entrada: dict) -> bool:
    tipo = entrada.get("tipo")
    if tipo == "pip":
        subprocess.run([sys.executable, "-m", "pip", "install", "playwright"], check=True)
    elif tipo == "binarios":
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
    elif tipo == "mcp":
        _registrar_mcp()
    elif tipo == "verificacion":
        return verificar_render_local()
    else:
        raise RuntimeError(f"tipo de paso desconocido: {tipo}")
    return True


def _mensaje(ok: bool, error: str) -> str:
    if ok:
        return "Navegador listo: Playwright, Chromium y el MCP registrados."
    return (f"No se completó la instalación: {error}. "
            "El CORE quedó intacto; puedes seguir trabajando sin navegador.")


def instalar(nombre: str, ejecutor=None, capas_ruta=None, real: bool = False) -> dict:
    datos = _capas(capas_ruta)
    extensiones = datos.get("extensiones", {})
    if nombre not in extensiones:
        return {"ok": False, "nombre": nombre, "pasos": [],
                "error": "extensión no reconocida",
                "mensaje": _mensaje(False, "extensión no reconocida")}
    if ejecutor is None:
        ejecutor = _ejecutor_real if real else (lambda paso: True)
    pasos: list[str] = []
    for entrada in extensiones[nombre]:
        ruta = entrada["ruta"]
        try:
            if ejecutor(entrada) is False:
                raise RuntimeError("el ejecutor rechazó el paso")
        except Exception as exc:
            error = f"falló {ruta}: {exc}"
            return {"ok": False, "nombre": nombre, "pasos": pasos,
                    "error": error, "mensaje": _mensaje(False, error)}
        pasos.append(f"instalado {ruta}")
    return {"ok": True, "nombre": nombre, "pasos": pasos, "error": "",
            "mensaje": _mensaje(True, "")}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="install_extension.py")
    ap.add_argument("nombre")
    ap.add_argument("--si", action="store_true", help="Confirma la instalación real")
    ap.add_argument("--dry-run", action="store_true", help="Por defecto: solo simula")
    args = ap.parse_args(argv)
    real = args.si and not args.dry_run
    r = instalar(args.nombre, real=real)
    modo = "REAL" if real else "SIMULADO"
    print(f"[{modo}] {args.nombre}: ok={r['ok']} error={r['error']!r}")
    print(f"  {r.get('mensaje', '')}")
    for p in r["pasos"]:
        print("  -", p)
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
