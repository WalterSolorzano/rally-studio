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


def _corre(items, crear_evidencia=True):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        (raiz / "budget").mkdir()
        (raiz / "brief.json").write_text(json.dumps(BRIEF), encoding="utf-8")
        (raiz / "budget" / "budget.json").write_text(json.dumps(items), encoding="utf-8")
        if crear_evidencia:
            for fila in items:
                ev = fila.get("evidencia")
                if ev:
                    ruta = raiz / ev
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    ruta.write_bytes(b"\x89PNG\r\n\x1a\n")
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


def test_validate_rechaza_url_de_portada():
    # La portada del proveedor no muestra el precio: no sirve como fuente.
    fila = dict(BASE, url="https://www.digikey.com", fuente_url="https://www.digikey.com")
    codigo, salida = _corre([fila])
    assert codigo == 1, salida
    assert "portada" in salida.lower()


def test_validate_rechaza_evidencia_inexistente():
    # Una ruta escrita a mano no es una captura: el archivo tiene que existir.
    codigo, salida = _corre([dict(BASE)], crear_evidencia=False)
    assert codigo == 1, salida
    assert "no existe" in salida.lower()


# ── H-8/H-53: una sola regla de moneda y las filas por cotizar no suman ──────


def test_pautado_no_suma_por_cotizar_y_prefiere_cordobas():
    import gen_pautado

    total, moneda = gen_pautado._costo_declarado([
        {"units": 2, "unit_cost_nio": 100, "unit_cost_usd": 3},
        {"units": 1, "unit_cost_usd": 999, "nota": "PENDIENTE_VERIFICACION"},
    ])
    assert moneda == "C$"
    assert total == 200


def test_canvas_total_en_la_moneda_del_rally_y_sin_por_cotizar(tmp_path, monkeypatch):
    import gen_canvas

    (tmp_path / "docs").mkdir()
    (tmp_path / "budget").mkdir()
    (tmp_path / "brief.json").write_text(json.dumps({
        "project_name": "Proyecto", "team_name": "Equipo",
        "rally_type": "nacional", "exchange_rate_bcn": 36.6,
    }), encoding="utf-8")
    (tmp_path / "budget" / "budget.json").write_text(json.dumps([
        {"element": "A", "units": 2, "unit_cost_nio": 100},
        {"element": "C", "units": 1, "unit_cost_usd": 999,
         "nota": "PENDIENTE_VERIFICACION"},
    ]), encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert gen_canvas.main([]) == 0
    texto = (tmp_path / "docs" / "canvas.md").read_text(encoding="utf-8")
    assert "200.00 C$" in texto
    assert "999" not in texto


def test_excel_no_suma_lo_que_el_validador_marca_no_verificado(tmp_path, monkeypatch):
    """§4: el total del Excel tiene que ser el mismo del validador."""
    import openpyxl
    import gen_budget

    (tmp_path / "budget").mkdir()
    (tmp_path / "brand").mkdir()
    (tmp_path / "brief.json").write_text(json.dumps({
        "project_name": "Proyecto", "team_name": "Equipo",
        "rally_type": "nacional", "exchange_rate_bcn": 36.6,
    }), encoding="utf-8")
    (tmp_path / "brand" / "palette.json").write_text(json.dumps({
        "_status": "aprobada", "primary": "#17869B",
        "accent": "#8FD3DE", "text": "#0B2E36",
    }), encoding="utf-8")
    (tmp_path / "budget" / "budget.json").write_text(json.dumps([
        {"element": "A", "units": 2, "unit_cost_nio": 100},
        {"element": "B", "units": 1, "unit_cost_usd": 999,
         "nota": "PENDIENTE_VERIFICACION"},
    ]), encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert gen_budget.main([]) == 0
    hoja = openpyxl.load_workbook(tmp_path / "budget" / "budget.xlsx").active
    # Fila 5 = A, fila 6 = B, fila 7 = total.
    assert hoja.cell(row=6, column=5).value == "Por cotizar"
    assert hoja.cell(row=6, column=6).value == "Por cotizar"
    assert hoja.cell(row=7, column=6).value == 200
