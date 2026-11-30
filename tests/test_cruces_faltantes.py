"""Cruces faltantes (Fase 4.1): tipo de solución ↔ tipo de sitio ↔ recorrido del video."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "checks"))
sys.path.insert(0, str(RAIZ / "scripts"))

import cruces_faltantes as cf  # noqa: E402


def test_tipos_alineados_sin_hallazgos():
    brief = {"producto": {"piece_type": "app-movil", "tipo": "app-movil"}}
    assert cf.tipos_coherentes(brief) == []


def test_sin_plan_no_hay_hallazgos():
    assert cf.tipos_coherentes({}) == []
    assert cf.tipos_coherentes({"producto": {}}) == []


def test_piece_type_distinto_de_tipo_de_sitio_es_importante():
    brief = {"producto": {"piece_type": "web-app", "tipo": "app-movil"}}
    hs = cf.tipos_coherentes(brief)
    assert len(hs) == 1
    assert hs[0]["gravedad"] == "importante"
    assert "web-app" in hs[0]["que"] and "app-movil" in hs[0]["que"]


def test_sitio_sin_tipo_pero_pieza_no_es_app_movil_es_importante():
    # gen_site.py asume 'app-movil' cuando falta producto.tipo.
    brief = {"producto": {"piece_type": "web-app"}}
    hs = cf.tipos_coherentes(brief)
    assert len(hs) == 1
    assert hs[0]["gravedad"] == "importante"


def test_sitio_sin_tipo_ni_pieza_app_movil_esta_bien():
    brief = {"producto": {"piece_type": "app-movil"}}
    assert cf.tipos_coherentes(brief) == []


def test_recorrido_con_vista_distinta_es_importante():
    brief = {"producto": {"piece_type": "app-movil", "tipo": "app-movil"}}
    shots = [
        {"tipo_vista": "app-movil"},
        {"tipo_vista": "web-app"},
    ]
    hs = cf.tipos_coherentes(brief, shots)
    assert len(hs) == 1
    assert hs[0]["gravedad"] == "importante"
    assert "web-app" in hs[0]["que"]


def test_recorrido_coherente_sin_hallazgos():
    brief = {"producto": {"piece_type": "app-movil", "tipo": "app-movil"}}
    shots = [{"tipo_vista": "app-movil"}, {"tipo_vista": "app-movil"}]
    assert cf.tipos_coherentes(brief, shots) == []


def test_pieza_3d_con_recorrido_de_video_es_importante():
    brief = {"producto": {"piece_type": "pieza-3d", "tipo": "pieza-3d"}}
    shots = [{"tipo_vista": "app-movil"}]
    hs = cf.tipos_coherentes(brief, shots)
    assert len(hs) == 1
    assert hs[0]["gravedad"] == "importante"
