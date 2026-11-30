"""Tarea 1.2 — instalación desplegable de la extensión `navegador`.

Prueba (1) el aislamiento ante fallo: un paso que falla deja el CORE intacto y
devuelve un mensaje humano; (2) la verificación real: una página local con JS
se renderiza con contenido dinámico (exactamente lo que fetch no puede ver).
"""
import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import install_extension as ie  # noqa: E402


def _core_fingerprint() -> str:
    datos = json.loads((RAIZ / "packaging" / "capas.json").read_text(encoding="utf-8-sig"))
    return json.dumps(datos["core"], sort_keys=True)


def test_entrada_navegador_ejecuta_4_pasos_en_orden():
    vistos = []

    def ejecutor(entrada):
        vistos.append(entrada["tipo"])
        return True

    r = ie.instalar("navegador", ejecutor=ejecutor)
    assert r["ok"] is True
    assert vistos == ["pip", "binarios", "mcp", "verificacion"]


def test_fallo_en_binarios_core_intacto_y_mensaje_humano():
    antes = _core_fingerprint()

    def ejecutor(entrada):
        if entrada["tipo"] == "binarios":
            raise RuntimeError("no hay red para chromium")
        return True

    r = ie.instalar("navegador", ejecutor=ejecutor)
    assert r["ok"] is False
    assert "chromium" in r["error"] or "binarios" in r["error"]
    assert len(r["pasos"]) == 1  # pip pasó; binarios falló
    assert _core_fingerprint() == antes  # CORE intacto
    assert r["mensaje"] and "intacto" in r["mensaje"]


def test_verificacion_renderiza_js_local():
    pytest.importorskip("playwright.sync_api")
    assert ie.verificar_render_local() is True


def test_main_por_defecto_es_seco(capsys):
    rc = ie.main(["navegador"])
    salida = capsys.readouterr().out
    assert rc == 0
    assert "SIMULADO" in salida
