"""Contrato del recorrido UI (plan base v2, Tarea 3.2)."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import build_shotlist  # noqa: E402


def _yaml(tmp_path, texto):
    p = tmp_path / "recorrido_ui.yaml"
    p.write_text(texto, encoding="utf-8")
    return p


def test_recorrido_ui_ejemplo_suma_menos_de_120s():
    shots, errores = build_shotlist.cargar_recorrido_ui()
    assert errores == [], errores
    assert shots, "el recorrido de ejemplo no puede estar vacio"
    total = sum(int(s["duracion_ms"]) for s in shots)
    assert total <= 120_000, f"el recorrido suma {total} ms (> 120 s)"


def test_recorrido_ui_excede_120_falla(tmp_path):
    ruta = _yaml(tmp_path, """
shots:
  - tipo_vista: app-movil
    accion: orbit_3d
    objetivo_3d: telefono
    duracion_ms: 130000
    transicion: cut
""")
    _, errores = build_shotlist.cargar_recorrido_ui(ruta)
    assert any("120" in e for e in errores), errores


def test_recorrido_ui_pantalla_fantasma(tmp_path):
    ruta = _yaml(tmp_path, """
shots:
  - tipo_vista: holograma
    accion: reveal
    selector: "#x"
    duracion_ms: 2000
    transicion: fade
""")
    _, errores = build_shotlist.cargar_recorrido_ui(ruta)
    assert any("tipo_vista" in e for e in errores), errores


def test_recorrido_ui_acciones_preservadas(tmp_path):
    ruta = _yaml(tmp_path, """
shots:
  - tipo_vista: app-movil
    accion: zoom_in
    selector: "#pantalla"
    duracion_ms: 3000
    transicion: zoom_through
  - tipo_vista: app-movil
    accion: click
    selector: "#boton"
    duracion_ms: 1500
    transicion: cut
  - tipo_vista: app-movil
    accion: orbit_3d
    objetivo_3d: telefono
    duracion_ms: 4000
    transicion: fade
""")
    shots, errores = build_shotlist.cargar_recorrido_ui(ruta)
    assert errores == [], errores
    assert [s["accion"] for s in shots] == ["zoom_in", "click", "orbit_3d"]
