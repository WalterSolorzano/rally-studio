#!/usr/bin/env python3
"""navegador.py -- puerta única de navegación y detección de precios (spec §1).

Todo módulo que necesite navegar (presupuesto, video UI, auditoría de enlaces)
pasa por aquí. Prohibido usar `urllib`/`requests` para precios en otro lugar:
fetch no ejecuta el JavaScript que arma el precio, y por eso el precio antes se
inventaba. Este navegador sí ve el DOM renderizado.

Decisión (Tarea 1.3, inventario 0.1): `opencode.json` no expone un MCP de
navegador utilizable desde Python (sólo un Playwright MCP desactivado y
blender-mcp activo), así que esta API usa Playwright directo en vez de envolver
un MCP. Para el agente, el MCP queda opcional; para los scripts, esto.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


class ErrorNavegacion(RuntimeError):
    """Fallo controlado: no se pudo verificar (red, timeout o selector)."""


# Prefijo de moneda seguido de número: C$ 1,250.00 · $10.90 · US$ 5 · USD 20
_MONEDA_PREFIJO = re.compile(
    r"(?P<mon>C\$|US\$|USD|NIO|\$)\s?(?P<num>\d[\d.,]*)", re.IGNORECASE
)
# Número seguido de moneda hablada: 120 córdobas · 20 USD
_MONEDA_SUFIJO = re.compile(
    r"(?P<num>\d[\d.,]*)\s?(?P<mon>c[oó]rdobas?|USD|NIO)", re.IGNORECASE
)

_FAMILIA = {
    "c$": "NIO", "nio": "NIO", "córdoba": "NIO", "cordoba": "NIO",
    "córdobas": "NIO", "cordobas": "NIO",
    "$": "USD", "us$": "USD", "usd": "USD",
}


def _a_float(texto: str) -> float | None:
    s = texto.strip()
    if not s:
        return None
    try:
        if "," in s and "." in s:
            if s.rfind(",") > s.rfind("."):      # 1.234,50
                s = s.replace(".", "").replace(",", ".")
            else:                                 # 1,234.50
                s = s.replace(",", "")
        elif "," in s:
            entero, _, dec = s.partition(",")
            s = f"{entero}.{dec}" if len(dec) in (1, 2) else s.replace(",", "")
        return float(s)
    except ValueError:
        return None


def buscar_precio(html: str, moneda: str = "C$|USD") -> list[dict]:
    """Extrae precios reales de un HTML. Sin moneda, sin cifra: nunca inventa."""
    permitidas = {m.strip() for m in moneda.split("|")} if moneda else None
    hallados: list[dict] = []
    for patron in (_MONEDA_PREFIJO, _MONEDA_SUFIJO):
        for m in patron.finditer(html):
            bruto = m.group("mon")
            familia = _FAMILIA.get(bruto.lower(), bruto.upper())
            if permitidas is not None:
                if bruto not in permitidas and familia not in permitidas:
                    continue
            valor = _a_float(m.group("num"))
            if valor is None:
                continue
            ini = max(0, m.start() - 30)
            fin = min(len(html), m.end() + 30)
            hallados.append({
                "moneda": familia,
                "valor": valor,
                "texto": m.group(0).strip(),
                "contexto": html[ini:fin].strip(),
            })
    return hallados


@dataclass
class Pagina:
    url: str
    html: str
    texto: str
    extras: list[dict] = field(default_factory=list)

    def screenshot(self, ruta) -> str:
        """Captura el DOM ya renderizado. Escribe el PNG en `ruta`."""
        from playwright.sync_api import sync_playwright

        destino = Path(ruta)
        destino.parent.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            nav = p.chromium.launch()
            try:
                pag = nav.new_page()
                pag.set_content(self.html)
                pag.screenshot(path=str(destino))
            finally:
                nav.close()
        return str(destino)


class Navegador:
    """Una sola puerta de entrada para navegar y leer precios."""

    def __init__(self, moneda: str = "C$|USD") -> None:
        self.moneda = moneda

    def visitar(self, url: str, esperar_selector: str | None = None,
                timeout_ms: int = 15000) -> Pagina:
        try:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as p:
                nav = p.chromium.launch()
                try:
                    pag = nav.new_page()
                    pag.set_default_timeout(timeout_ms)
                    pag.goto(url, timeout=timeout_ms)
                    if esperar_selector:
                        pag.wait_for_selector(esperar_selector, timeout=timeout_ms)
                    html = pag.content()
                    texto = pag.inner_text("body")
                finally:
                    nav.close()
        except Exception as exc:  # red, timeout, DNS, navegador ausente
            raise ErrorNavegacion(f"no se pudo verificar {url}: {exc}") from exc
        return Pagina(url=url, html=html, texto=texto,
                      extras=buscar_precio(html, self.moneda))


def main(argv: list[str] | None = None) -> int:
    import argparse
    import json
    import sys

    ap = argparse.ArgumentParser(prog="navegador.py")
    ap.add_argument("url")
    ap.add_argument("--esperar", default=None, help="selector CSS a esperar")
    args = ap.parse_args(argv)
    try:
        pag = Navegador().visitar(args.url, esperar_selector=args.esperar)
    except ErrorNavegacion as exc:
        print(str(exc))
        return 1
    print(json.dumps({"url": pag.url, "precios": pag.extras},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
