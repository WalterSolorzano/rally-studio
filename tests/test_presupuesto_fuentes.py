"""Task 2.1: el presupuesto no inventa cifras.

Sin fuente o sin precio en la pagina -> precio None y marca [PENDIENTE_VERIFICACION].
Con fuente que publica el precio -> el precio sale de la pagina y se guarda evidencia.
Las cantidades salen del BOM: si el BOM dice 3, no se cotizan 5.
"""
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import gen_budget  # noqa: E402

SCRIPT = RAIZ / "scripts" / "validate_budget.py"
BRIEF = {"rally_type": "latam", "hours_total": 28}


class _PaginaFalsa:
    def __init__(self, html):
        self.html = html
        self.extras = []

    def screenshot(self, ruta):
        ruta = Path(ruta)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(b"\x89PNG\r\n\x1a\n")


class _NavegadorFalso:
    def __init__(self, html):
        self.html = html

    def visitar(self, url, **kw):
        return _PaginaFalsa(self.html)


def test_partida_sin_fuente_no_inventa_precio():
    fila = gen_budget.verificar_partida({"element": "Sensor de humedad", "units": 3})
    assert fila["verificado"] is False
    assert fila["precio_unitario"] is None
    assert "PENDIENTE_VERIFICACION" in fila["nota"]


def test_partida_con_fuente_extrae_precio_y_guarda_evidencia(tmp_path):
    html = "<div><span>Cable USB-C 1 m</span> <b>$12.50</b></div>"
    fila = gen_budget.verificar_partida(
        {"element": "Cable USB-C 1 m", "fuente_url": "https://tienda.example/cable"},
        navegador=_NavegadorFalso(html),
        evidencia_dir=tmp_path / "evidencia",
    )
    assert fila["verificado"] is True
    assert fila["precio_unitario"] == 12.5
    assert fila["evidencia"] and Path(fila["evidencia"]).exists()


def test_fuente_sin_precio_queda_pendiente_no_inventa():
    fila = gen_budget.verificar_partida(
        {"element": "Sensor", "fuente_url": "https://tienda.example/sensor"},
        navegador=_NavegadorFalso("<p>Sin existencias</p>"),
    )
    assert fila["verificado"] is False
    assert fila["precio_unitario"] is None


def test_cantidades_salen_del_bom():
    # El BOM dice 3 sensores; cotizar 5 es un descuadre.
    bom = {"sensor de humedad": {"unidades": 3}}
    malo = gen_budget.cantidades_coinciden_bom(
        [{"element": "Sensor de humedad", "units": 5}], bom)
    assert len(malo) == 1
    bueno = gen_budget.cantidades_coinciden_bom(
        [{"element": "Sensor de humedad", "units": 3}], bom)
    assert bueno == []


def _corre(items):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "budget").mkdir()
        (raiz / "brief.json").write_text(json.dumps(BRIEF), encoding="utf-8")
        (raiz / "budget" / "budget.json").write_text(json.dumps(items), encoding="utf-8")
        p = subprocess.run(
            [sys.executable, str(SCRIPT)], cwd=str(raiz),
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    return p.returncode, (p.stdout or "") + (p.stderr or "")


BASE = {
    "element": "Sensor de humedad",
    "description": "Sonda capacitiva de suelo que mide humedad y temperatura para riego",
    "units": 2,
    "unit_cost_usd": 45.0,
    "fuente_url": "https://example.com/sensor",
    "evidencia": "audit/evidencia_presupuesto/sensor.png",
    "verificado": True,
    "date": "2026-06-01",
}


def test_validate_acepta_precio_con_fuente_y_evidencia():
    codigo, salida = _corre([dict(BASE)])
    assert codigo == 0, salida


def test_validate_rechaza_precio_sin_evidencia():
    sin = dict(BASE)
    del sin["evidencia"]
    codigo, salida = _corre([sin])
    assert codigo == 1, salida
    assert "evidencia" in salida.lower()


def test_validate_acepta_pendiente_sin_precio():
    pendiente = {
        "element": "Sensor de humedad",
        "description": "Sonda capacitiva de suelo que mide humedad y temperatura para riego",
        "units": 2,
        "precio_unitario": None,
        "verificado": False,
        "nota": "[PENDIENTE_VERIFICACION] cotizar manualmente",
    }
    codigo, salida = _corre([pendiente])
    assert codigo == 0, salida
