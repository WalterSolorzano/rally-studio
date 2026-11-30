"""ronda.py — rondas de auditoría proactiva (spec §3)."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import ronda  # noqa: E402


def test_ronda1_todo_verde_sin_hallazgos():
    ctx = {"salud": {"smoke": "6/6", "tests": {"fallos": 0}, "check_todo": "PASA",
                     "git_limpio": True, "p0_abiertos": 0}}
    assert ronda.Rondas().correr([1], contexto=ctx) == []


def test_ronda1_repo_vacio_es_p3_nunca_p0():
    ctx = {"salud": {"smoke": "6/6", "tests": {"fallos": 0}, "check_todo": "REVISAR",
                     "git_limpio": True, "p0_abiertos": 0}}
    hs = ronda.Rondas().correr([1], contexto=ctx)
    assert len(hs) == 1
    assert hs[0]["severidad"] == "P3"


def test_ronda3_hex_inyectado_es_p0(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    (site / "estilo.css").write_text(".x { color: #ff00aa; }\n", encoding="utf-8")
    hs = ronda.Rondas().correr([3], contexto={"site_dir": site})
    assert len(hs) == 1
    assert hs[0]["severidad"] == "P0"
    assert hs[0]["archivo"] == "estilo.css"
    assert hs[0]["linea"] == 1


def test_ronda3_var_fallback_no_es_hallazgo(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    (site / "estilo.css").write_text(
        ".x { color: var(--rs-primary, #0866F5); }\n", encoding="utf-8")
    assert ronda.Rondas().correr([3], contexto={"site_dir": site}) == []


def test_ronda3_kit_con_paleta_propia_no_es_hallazgo(tmp_path):
    site = tmp_path / "site"
    kit = site / "diseno"
    kit.mkdir(parents=True)
    (kit / "ia.js").write_text("const c = '#7c3aed';\n", encoding="utf-8")
    (site / "estilo.css").write_text(".x { color: #ff00aa; }\n", encoding="utf-8")
    hs = ronda.Rondas().correr([3], contexto={"site_dir": site})
    assert len(hs) == 1
    assert hs[0]["archivo"] == "estilo.css"


def test_ronda6_skill_promete_script_inexistente_es_p1(tmp_path):
    skills = tmp_path / "skills"
    skills.mkdir()
    (skills / "SKILL.md").write_text("Corre `python scripts/no_existe.py`\n", encoding="utf-8")
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    hs = ronda.Rondas().correr([6], contexto={"skills_dir": skills, "scripts_dir": scripts})
    assert len(hs) == 1
    assert hs[0]["severidad"] == "P1"


def test_escribe_reporte_sin_tocar_codigo(tmp_path):
    hallazgos = [{"ronda": 1, "severidad": "P3", "archivo": "x", "linea": 1,
                  "impacto": "info", "patron": "vacio", "evidencia": "e",
                  "accion": "nada", "estado": "PENDIENTE_APROBACION"}]
    destino = tmp_path / "hallazgos"
    ruta = ronda.escribir_reporte(hallazgos, destino=destino, fecha="2026-11-29")
    assert ruta.exists()
    assert "P3" in ruta.read_text(encoding="utf-8")
