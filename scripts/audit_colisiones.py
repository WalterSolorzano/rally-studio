#!/usr/bin/env python3
"""Tarea 1.8: colisiones entre piezas de un .blend.

Exporta los bounding boxes de los objetos mesh y reporta los pares que se
intersectan. Si hay colision, el render `final` no se lanza (paso 12 de
`skills/modelo-3d-blender/SKILL.md`).

Uso:
    python scripts/audit_colisiones.py blender/pieza.blend
    python scripts/audit_colisiones.py --boxes cajas.json   # sin Blender

`--boxes` acepta {"cajas": [{"nombre": "a", "min": [x,y,z], "max": [x,y,z]}]}
o una lista directa de cajas. Exit 1 si hay colisiones, 0 si esta limpio.
"""
import json
import sys
from pathlib import Path

MARGEN = 0.001  # mismo criterio que la holgura minima de la ficha


def pares_que_colisionan(cajas, margen=MARGEN):
    """Devuelve [(nombre_a, nombre_b, solape)] de cajas AABB intersectadas."""
    pares = []
    for i, a in enumerate(cajas):
        for b in cajas[i + 1:]:
            solape = _solape(a, b)
            if solape and min(solape) > margen:
                pares.append((a["nombre"], b["nombre"], min(solape)))
    return pares


def _solape(a, b):
    """Solape por eje (x,y,z); None si no se tocan en algun eje."""
    solapes = []
    for eje in range(3):
        lo = max(float(a["min"][eje]), float(b["min"][eje]))
        hi = min(float(a["max"][eje]), float(b["max"][eje]))
        if hi <= lo:
            return None
        solapes.append(hi - lo)
    return solapes


def cajas_desde_json(ruta):
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    return datos.get("cajas", []) if isinstance(datos, dict) else datos


def cajas_desde_blend(ruta):
    """Exporta AABB de cada mesh; requiere correr dentro de Blender (bpy)."""
    try:
        import bpy  # type: ignore
    except ImportError:
        raise SystemExit(
            "audit_colisiones: .blend requiere Blender. Con `blender -b <file> "
            "--python scripts/audit_colisiones.py` o exporta cajas con --boxes.")
    bpy.ops.wm.open_mainfile(filepath=str(ruta))
    cajas = []
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        puntos = [obj.matrix_world @ v.co for v in obj.data.vertices]
        if not puntos:
            continue
        cajas.append({
            "nombre": obj.name,
            "min": [min(p[i] for p in puntos) for i in range(3)],
            "max": [max(p[i] for p in puntos) for i in range(3)],
        })
    return cajas


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Uso: python scripts/audit_colisiones.py <blend|--boxes cajas.json>")
        return 2
    if argv[0] == "--boxes" and len(argv) > 1:
        cajas = cajas_desde_json(argv[1])
    else:
        cajas = cajas_desde_blend(argv[0])
    pares = pares_que_colisionan(cajas)
    if not pares:
        print(f"OK: {len(cajas)} piezas, sin colisiones.")
        return 0
    print(f"COLISIONES: {len(pares)} par(es)")
    for a, b, solape in pares:
        print(f"  - {a} x {b}: solape minimo {solape:.3f}")
    print("Arregla la geometria antes del render final.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
