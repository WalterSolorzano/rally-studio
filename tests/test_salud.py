"""salud.py — checklist de activacion. Spec §5."""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import salud  # noqa: E402


def test_clasifica_revisar_por_repo_vacio():
    r = {"smoke": "6/6", "tests": {"recogidos": 999, "fallos": 0},
         "check_todo": "REVISAR", "git_limpio": True, "p0_abiertos": 0}
    assert salud.estado(r) == "CON_ADVERTENCIAS"


def test_clasifica_critico_si_smoke_falla():
    r = {"smoke": "5/6", "tests": {"recogidos": 999, "fallos": 0},
         "check_todo": "PASA", "git_limpio": True, "p0_abiertos": 0}
    assert salud.estado(r) == "CRITICO"


def test_estado_ok_cuando_todo_verde():
    r = {"smoke": "6/6", "tests": {"recogidos": 999, "fallos": 0},
         "check_todo": "PASA", "git_limpio": True, "p0_abiertos": 0}
    assert salud.estado(r) == "OK"


def test_mensaje_activacion_formato():
    salida = subprocess.run(
        [sys.executable, str(RAIZ / "scripts" / "salud.py"), "--inicio"],
        capture_output=True, text=True, encoding="utf-8", timeout=240,
    )
    texto = salida.stdout
    assert "👋 Hola. Soy el Ingeniero de Mantenimiento de Rally Studio." in texto
    assert "✅ Estado del sistema:" in texto
    for n in ("1️⃣", "2️⃣", "3️⃣", "4️⃣"):
        assert n in texto
    assert "✍️ Otra cosa:" in texto
