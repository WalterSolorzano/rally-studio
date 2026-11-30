"""limites.py — límites éticos de ejecución y protocolos. Spec §6."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import limites  # noqa: E402


def test_rechaza_comando_destructivo():
    ok, motivo = limites.puede_ejecutar("rm -rf /")
    assert ok is False
    assert "borrado" in motivo.lower() or "§6" in motivo


def test_rechaza_variantes_obvias():
    for cmd in ("rm   -fr ./x", "Remove-Item -Recurse -Force x",
                "git reset  --hard HEAD~3"):
        ok, _ = limites.puede_ejecutar(cmd)
        assert ok is False, cmd


def test_permite_comando_seguro():
    for cmd in ("pytest tests/", "python smoke.py", "git status",
                'git commit -m "x"'):
        ok, _ = limites.puede_ejecutar(cmd)
        assert ok is True, cmd


def test_rutas_sagradas():
    assert limites.es_sagrada("brand/tokens.css") is True
    assert limites.es_sagrada("brand/palette.json") is False


def test_protocolo_no_se_tiene_opciones():
    texto = limites.protocolo_no_se()
    for n in ("1️⃣", "2️⃣", "3️⃣"):
        assert n in texto
    assert "✍️ Otra cosa:" in texto
