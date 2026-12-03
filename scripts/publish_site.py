#!/usr/bin/env python3
"""
publish_site.py -- Script de publicacion y despliegue para la web demo en Netlify CLI o GitHub Pages.
"""
import subprocess
import shutil
import pathlib
import sys
import json
import time
import urllib.error
import urllib.request
from comun import utf8
utf8()

SITE_DIR = pathlib.Path("site")
BRIEF = pathlib.Path("brief.json")

# El sitio publicado no puede depender de brand/: tokens y fuentes viven dentro de site/.
PROHIBIDO_EN_SITE = ("../brand", "brand/tokens.css", "fonts.googleapis.com", "fonts.gstatic.com")


def autocontenido() -> list[str]:
    """Devuelve los enlaces externos o hacia brand/ que rompen el sitio publicado."""
    fallos: list[str] = []
    for archivo in SITE_DIR.rglob("*"):
        if archivo.suffix not in {".html", ".css"}:
            continue
        if "diseno" in archivo.parts:
            continue  # kit del sistema: no se publica como pieza del proyecto
        texto = archivo.read_text(encoding="utf-8", errors="replace")
        for marca in PROHIBIDO_EN_SITE:
            if marca in texto:
                fallos.append(f"{archivo.as_posix()}: {marca}")
    return fallos


def _url_declarada() -> str:
    """La URL publicada segun brief.json; vacio si no hay o no se puede leer."""
    try:
        return str(json.loads(BRIEF.read_text(encoding="utf-8")).get("site_url") or "").strip()
    except Exception:
        return ""


def _normalizar(texto: str, tope: int = 400) -> str:
    """Primer bloque de texto comparable: sin espacios repetidos ni saltos."""
    return " ".join(texto.split())[:tope]


def verificar_url_publica(url: str, local_html: pathlib.Path,
                          attempts: int = 5, timeout: float = 12.0,
                          espera: float = 2.0) -> tuple[bool, str]:
    """Comprueba que la URL publica sirve NUESTRO html, no solo un 200.

    Adaptado de nikhilcherry/hoist `hoist/tunnel.py:254` (MIT): un 200 de otro
    servidor no es exito; importa que el cuerpo coincida con el local.
    """
    if not local_html.exists():
        return False, "no existe %s para comparar" % local_html
    esperado = _normalizar(local_html.read_text(encoding="utf-8", errors="replace"))
    ultimo = "sin intentos"
    for intento in range(max(1, attempts)):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "rally-studio-verificador/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                remoto = _normalizar(resp.read().decode("utf-8", "replace"))
            if remoto == esperado:
                return True, "el sitio publico sirve el mismo HTML"
            return False, "otro servidor respondio: el cuerpo no coincide"
        except urllib.error.HTTPError as e:
            ultimo = "HTTP %s" % e.code
        except Exception as e:  # DNS, TLS o timeout
            ultimo = type(e).__name__
        if intento + 1 < attempts and espera:
            time.sleep(espera)
    return False, "URL no alcanzable (%s)" % ultimo


def main():
    if not (SITE_DIR / "index.html").exists():
        print("ERROR: site/index.html no existe.")
        sys.exit(1)

    rotos = autocontenido()
    if rotos:
        print("ERROR: el sitio no es autocontenido; arregla antes de publicar:")
        for roto in rotos:
            print("  - " + roto)
        sys.exit(1)
    print("OK: site/ autocontenido (tokens y fuentes dentro, cero CDN)")

    print("\n" + "═" * 60)
    print("  RALLY STUDIO -- PUBLICACION DE LA WEB DEMO")
    print("═" * 60)

    # 1. Chequeo de Netlify CLI
    netlify_bin = shutil.which("netlify")
    if netlify_bin:
        print("  Detectado Netlify CLI. Iniciando despliegue de produccion...")
        try:
            res = subprocess.run([netlify_bin, "deploy", "--prod", f"--dir={SITE_DIR}"], check=True)
            print("  OK: Despliegue en Netlify completado exitosamente.")
            url = _url_declarada()
            if url:
                viva, detalle = verificar_url_publica(url, SITE_DIR / "index.html")
                if viva:
                    print("  OK: %s sirve el HTML local (%s)." % (url, detalle))
                else:
                    print("  ERROR: %s no verifica: %s" % (url, detalle))
                    sys.exit(1)
            return
        except Exception as e:
            print(f"  WARN: Error al desplegar con Netlify: {e}")

    # 2. Alternativa GitHub Pages
    print("  INFO: Netlify CLI no disponible localmente o no autenticado.")
    print("  Para desplegar gratis en GitHub Pages:")
    print("  1. Haz commit de la carpeta 'site/'.")
    print("  2. Empuja los cambios al repositorio de GitHub: git push origin main")
    print("  3. El workflow .github/workflows/publish.yml publicara automaticamente tu sitio.")
    print(f"\n  Vista previa local disponible abriendo directamente: {SITE_DIR.resolve() / 'index.html'}")

if __name__ == "__main__":
    main()
