"""contaminacion.py — escáner de datos de proyecto en archivos base (spec §1)."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import contaminacion  # noqa: E402


def _escribir(root: Path, nombre: str, texto: str) -> Path:
    p = root / nombre
    p.write_text(texto, encoding="utf-8")
    return p


def test_archivo_base_limpio_no_reporta(tmp_path):
    _escribir(tmp_path, "sano.md", "Proyecto [SIMULADO] sin cifras ni marcas.\n")
    assert contaminacion.escanear(tmp_path) == []


def test_monto_hardcodeado_reporta(tmp_path):
    _escribir(tmp_path, "base.md", "Costo estimado: $4,500.00\n")
    hallazgos = contaminacion.escanear(tmp_path)
    assert len(hallazgos) == 1
    assert hallazgos[0]["patron"] == "monto"
    assert hallazgos[0]["linea"] == 1


def test_secreto_reporta(tmp_path):
    _escribir(tmp_path, "cfg.py", 'TOKEN = "sk-abcdefghijklmnopqrstuvwx"\n')
    hallazgos = contaminacion.escanear(tmp_path)
    assert any(h["patron"] == "secreto" for h in hallazgos)


def test_nombre_demo_reporta(tmp_path):
    _escribir(tmp_path, "readme.md", "Bienvenido a Hidro-Vigia\n")
    hallazgos = contaminacion.escanear(tmp_path)
    assert any(h["patron"] == "nombre" for h in hallazgos)


def test_lista_blanca_suprime_hallazgo(tmp_path):
    _escribir(tmp_path, "base.md", "[SIMULADO] costo: $4,500.00\n")
    assert contaminacion.escanear(tmp_path) == []
