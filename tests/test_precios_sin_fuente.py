"""Task 2.2: compuerta contra precios inventados.

Un precio con cifra pero sin fuente+evidencia+verificado es rojo. Una fila
[PENDIENTE_VERIFICACION] es valida sin precio. Un fixture [SIMULADO] se ignora.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "checks"))

import precios_sin_fuente as psf  # noqa: E402

SCRIPT = RAIZ / "checks" / "precios_sin_fuente.py"


def _escribe(items):
    tmp = Path(tempfile.mkdtemp())
    (tmp / "budget").mkdir()
    (tmp / "budget" / "budget.json").write_text(json.dumps(items), encoding="utf-8")
    return tmp


def _corre(tmp):
    p = subprocess.run([sys.executable, str(SCRIPT)], cwd=str(tmp),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def test_precio_sin_fuente_es_rojo():
    tmp = _escribe([{"element": "Sensor", "unit_cost_usd": 45.0, "url": "https://x"}])
    assert psf.escanear(tmp / "budget" / "budget.json")
    codigo, salida = _corre(tmp)
    assert codigo == 1, salida


def test_pendiente_es_verde():
    tmp = _escribe([{
        "element": "Sensor", "units": 2, "precio_unitario": None,
        "verificado": False, "nota": "[PENDIENTE_VERIFICACION] cotizar manualmente",
    }])
    assert psf.escanear(tmp / "budget" / "budget.json") == []
    codigo, salida = _corre(tmp)
    assert codigo == 0, salida


def test_con_fuente_y_evidencia_verde():
    tmp = _escribe([{
        "element": "Sensor", "unit_cost_usd": 45.0, "fuente_url": "https://x",
        "evidencia": "e.png", "verificado": True,
    }])
    assert psf.escanear(tmp / "budget" / "budget.json") == []
    codigo, salida = _corre(tmp)
    assert codigo == 0, salida


def test_fixture_simulado_se_ignora():
    tmp = _escribe([{"element": "Sensor [SIMULADO]", "unit_cost_usd": 45.0}])
    assert psf.escanear(tmp / "budget" / "budget.json") == []


def test_sin_budget_no_hay_hallazgos():
    tmp = Path(tempfile.mkdtemp())
    assert psf.escanear(tmp / "budget" / "budget.json") == []
    codigo, _ = _corre(tmp)
    assert codigo == 0
