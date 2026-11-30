"""Tarea 1.3 — `scripts/navegador.py`: puerta única de navegación y precios.

Ningún script que necesite un precio real usa `urllib`/`requests`: fetch no ve
el DOM que arma el JavaScript, y por eso hoy el precio se inventaba. Aquí se
prueba (1) extracción de precios, (2) lista vacía cuando no hay precio (nunca
se inventa), (3) fallo de red controlado, (4) el navegador ve el JS.
"""
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import navegador  # noqa: E402


def test_buscar_precio_encuentra_precios_renderizados():
    html = (
        '<div class="price">$10.90</div>'
        '<div class="price">C$ 1,250.00</div>'
        '<span>US$ 5</span>'
    )
    precios = navegador.buscar_precio(html)
    valores = {p["valor"] for p in precios}
    assert valores == {10.9, 1250.0, 5.0}
    # cada precio trae su moneda y contexto
    assert all({"moneda", "valor", "texto", "contexto"} <= set(p) for p in precios)


def test_buscar_precio_sin_precios_lista_vacia():
    assert navegador.buscar_precio("<div>Precio a consultar</div>") == []
    assert navegador.buscar_precio("sin ninguna cifra monetaria") == []


def test_timeout_red_no_crash():
    pytest.importorskip("playwright.sync_api")
    n = navegador.Navegador()
    with pytest.raises(navegador.ErrorNavegacion) as ei:
        n.visitar("http://127.0.0.1:1/", timeout_ms=1500)
    assert "no se pudo verificar" in str(ei.value).lower()


def test_visitar_ve_lo_que_fetch_no(tmp_path):
    pytest.importorskip("playwright.sync_api")
    f = tmp_path / "p.html"
    f.write_text(
        "<div id='o'></div>"
        "<script>document.getElementById('o').textContent='$12.50'</script>",
        encoding="utf-8",
    )
    pag = navegador.Navegador().visitar(f.as_uri())
    assert "12.50" in pag.texto
    assert any(p["valor"] == 12.5 for p in pag.extras)


def test_screenshot_escribe_png(tmp_path):
    pytest.importorskip("playwright.sync_api")
    f = tmp_path / "p.html"
    f.write_text("<h1>Hola</h1>", encoding="utf-8")
    pag = navegador.Navegador().visitar(f.as_uri())
    out = tmp_path / "cap.png"
    pag.screenshot(out)
    assert out.exists() and out.stat().st_size > 0
