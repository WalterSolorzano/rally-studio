"""Tarea 1.1 — la extensión `navegador` vive fuera del CORE y declara sus pasos.

El CORE debe seguir liviano y funcionar sin navegador: si Playwright entrara al
CORE, una máquina limpia pagaría la descarga para arrancar sin necesitarla.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAPAS = RAIZ / "packaging" / "capas.json"


def _capas() -> dict:
    return json.loads(CAPAS.read_text(encoding="utf-8-sig"))


def test_navegador_es_extension_no_core():
    datos = _capas()
    rutas_core = [str(e.get("ruta", "")).lower() for e in datos.get("core", [])]
    assert not any("navegador" in r or "playwright" in r for r in rutas_core), (
        "el CORE no debe incluir el navegador: va como extensión"
    )
    assert "navegador" in datos.get("extensiones", {}), "falta la extensión navegador"


def test_core_sigue_funcional_sin_navegador():
    """El CORE arranca sin que la extensión esté instalada (smoke verde).

    La degradación del presupuesto a `[PENDIENTE_VERIFICACION]` cuando falta la
    fuente se prueba en `tests/test_presupuesto_fuentes.py` (Tarea 2.1), donde
    vive ese código; aquí sólo se ancla que el CORE no depende del navegador.
    """
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "smoke.py"], cwd=RAIZ,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr


def test_navegador_declara_pasos_de_instalacion():
    nav = _capas()["extensiones"]["navegador"]
    tipos = {e.get("tipo") for e in nav}
    assert {"pip", "binarios", "mcp", "verificacion"} <= tipos, (
        f"faltan pasos de instalación; hay {sorted(t for t in tipos if t)}"
    )
    # La red sólo se necesita al instalar, nunca en cada navegación.
    assert all("red" in e for e in nav), "cada paso declara si necesita red"
    assert all(isinstance(e.get("tamano_mb"), (int, float)) for e in nav), (
        "cada paso declara tamaño estimado"
    )
