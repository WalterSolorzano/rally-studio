"""Cruces faltantes del mapa (Fase 4.1).

Cierra el HUECO "tipo de solución ↔ tipo de sitio ↔ recorrido del video":
`verificar_producto` valida `piece_type` dentro del plan, `gen_site` usa
`producto.tipo` (con default silencioso `app-movil`) y el recorrido del video
declara `tipo_vista` por shot. Nada ligaba los tres. Esto lo liga.

Los otros huecos (BOM ↔ presupuesto, materiales ficha 3D ↔ presupuesto,
cifras del presupuesto ↔ entregables) los cubre `checks/coherencia.py`
desde la Fase 2.3; aquí solo se valida el tipo.
"""
from __future__ import annotations

# gen_site.py asume este tipo cuando falta `producto.tipo`.
_TIPO_SITIO_POR_DEFECTO = "app-movil"
# Vistas que un recorrido de video puede mostrar (build_shotlist.VISTAS_VALIDAS).
_VISTAS_VIDEO = {"app-movil", "web-app", "landing"}


def _hallazgo(que: str, hacer: str) -> dict:
    return {"que": que, "hacer": hacer, "gravedad": "importante"}


def tipos_coherentes(brief: dict, recorrido_shots: list[dict] | None = None) -> list[dict]:
    """Cruza piece_type (solución) ↔ tipo (sitio) ↔ tipo_vista (recorrido video).

    Devuelve hallazgos con `gravedad` para que `coherencia.main` los imprima igual
    que el resto. Sin plan de producto no hay nada que cruzar.
    """
    plan = (brief or {}).get("producto") or {}
    pieza = plan.get("piece_type")
    if not pieza:
        return []

    hallazgos: list[dict] = []

    # 1) solución ↔ sitio. gen_site cae a "app-movil" si falta producto.tipo.
    tipo_sitio = (plan.get("tipo") or "").strip() or _TIPO_SITIO_POR_DEFECTO
    if tipo_sitio != pieza:
        hallazgos.append(_hallazgo(
            f"tipo de solución '{pieza}' no coincide con tipo de sitio '{tipo_sitio}'",
            "alinear brief.producto.piece_type con brief.producto.tipo",
        ))

    # 2) solución ↔ recorrido del video.
    if recorrido_shots:
        if pieza not in _VISTAS_VIDEO:
            hallazgos.append(_hallazgo(
                f"la pieza es '{pieza}' (sin vista de video) pero hay un recorrido de video",
                "quitar el recorrido o cambiar la pieza a app-movil/web-app/landing",
            ))
        else:
            vistas = {s.get("tipo_vista") for s in recorrido_shots if s.get("tipo_vista")}
            for vista in sorted(vistas - {pieza}):
                hallazgos.append(_hallazgo(
                    f"el recorrido del video muestra '{vista}' pero la pieza es '{pieza}'",
                    "regenerar el recorrido con el tipo de vista de la solución",
                ))

    return hallazgos
