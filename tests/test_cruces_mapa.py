"""Tarea 0.2 — el mapa de cruces debe cubrir los cinco cruces mínimos del plan.

Si falta una fila, la Fase 4 (cerrar huecos) trabajaría a ciegas: este test es la
garantía de que el mapa nombra, al menos, los cinco cruces que el plan exige.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MAPA = RAIZ / "docs" / "cruces-mapa.md"

# Las cinco filas mínimas: (etiqueta legible, palabras que deben aparecer en la fila).
MINIMOS = [
    ("cifras del presupuesto ↔ guion ↔ pautado ↔ sitio", ("guion", "pautado", "sitio")),
    ("cantidades del BOM ↔ partidas del presupuesto", ("bom", "presupuesto")),
    ("materiales de la ficha 3D ↔ materiales del presupuesto", ("3d", "materiales")),
    ("claims con URL ↔ afirmaciones del dossier", ("claims", "dossier")),
    ("tipo de solución ↔ tipo de sitio ↔ recorrido del video", ("tipo de", "video")),
]

ESTADOS = {"CUBIERTO", "PARCIAL", "HUECO"}


def _filas(texto: str) -> list[str]:
    """Filas de la tabla markdown: empiezan con `|`, se saltan encabezado y separador."""
    filas = []
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea.startswith("|"):
            continue
        if set(linea) <= set("|-: "):  # separador de la tabla
            continue
        filas.append(linea)
    return filas[1:] if filas else filas  # la primera es el encabezado


def test_mapa_cubre_minimos():
    assert MAPA.exists(), "falta docs/cruces-mapa.md"
    texto = MAPA.read_text(encoding="utf-8")
    filas = _filas(texto)
    assert len(filas) >= 5, f"sólo {len(filas)} fila(s) de cruce, se piden 5"

    for etiqueta, claves in MINIMOS:
        bajo = etiqueta.lower()
        fila = next((f for f in filas if all(k in f.lower() for k in claves)), None)
        assert fila is not None, f"falta la fila mínima: {etiqueta}"
        assert any(e in fila for e in ESTADOS), (
            f"la fila de «{bajo}» no declara estado {sorted(ESTADOS)}"
        )
