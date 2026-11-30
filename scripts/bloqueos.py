#!/usr/bin/env python3
"""bloqueos.py -- buzón de preguntas al dueño con plazos (spec §4).

Máximo 3 opciones + "otra cosa". Recordatorio a las 2 h; a las 24 h sin respuesta
se aplica la opción conservadora por defecto. Nunca adivina.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RECORDATORIO_H = 2
DEFAULT_H = 24


def _ruta(raiz: Path) -> Path:
    return raiz / "audit" / "bloqueos.json"


def _cargar(raiz: Path) -> dict:
    p = _ruta(raiz)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def _guardar(raiz: Path, datos: dict) -> None:
    p = _ruta(raiz)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def preguntar(pregunta: str, opciones: list[str], impacto: str,
              raiz=None, ahora: datetime | None = None) -> str:
    if len(opciones) > 3:
        raise ValueError("máximo 3 opciones predefinidas (+ 'otra cosa')")
    raiz = Path(raiz) if raiz else RAIZ
    ahora = ahora or datetime.now()
    datos = _cargar(raiz)
    bid = f"B{len(datos) + 1:03d}"
    datos[bid] = {
        "id": bid, "pregunta": pregunta, "opciones": list(opciones),
        "impacto": impacto, "ts": ahora.isoformat(), "recordatorios": 0,
        "decision_default": opciones[0] if opciones else "",
        "decision": None, "decision_ts": None,
    }
    _guardar(raiz, datos)
    return bid


def decidir_por_defecto(raiz=None, ahora: datetime | None = None) -> list[str]:
    raiz = Path(raiz) if raiz else RAIZ
    ahora = ahora or datetime.now()
    datos = _cargar(raiz)
    aplicados = []
    for bid, b in datos.items():
        if b.get("decision"):
            continue
        try:
            ts = datetime.fromisoformat(b["ts"])
        except (KeyError, ValueError):
            continue
        if ahora - ts >= timedelta(hours=DEFAULT_H):
            b["decision"] = b.get("decision_default", "")
            b["decision_ts"] = ahora.isoformat()
            aplicados.append(bid)
    if aplicados:
        _guardar(raiz, datos)
    return aplicados


VENTANA_INICIO = 8
VENTANA_FIN = 23


def puede_notificar(ahora: datetime, prioridad: str = "P1") -> bool:
    """Avisos solo de 08:00 a 22:59; un P0 notifica a cualquier hora."""
    if prioridad == "P0":
        return True
    return VENTANA_INICIO <= ahora.hour < VENTANA_FIN
