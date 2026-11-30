#!/usr/bin/env python3
"""hallazgos.py -- ciclo de vida de hallazgos por severidad (spec §3).

Un P0 abre siempre `docs/incidentes/<fecha>.md`; un P3 nunca lo hace. El índice vive
en `audit/hallazgos/index.json`.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESTADOS = ("PENDIENTE_APROBACION", "EN_PROGRESO", "RESUELTO")


def _index(raiz: Path) -> Path:
    return raiz / "audit" / "hallazgos" / "index.json"


def _cargar(raiz: Path) -> dict:
    p = _index(raiz)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def _guardar(raiz: Path, datos: dict) -> None:
    p = _index(raiz)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def abrir(h: dict, raiz=None, fecha: str | None = None) -> str:
    raiz = Path(raiz) if raiz else RAIZ
    fecha = fecha or date.today().isoformat()
    datos = _cargar(raiz)
    hid = f"H{len(datos) + 1:03d}"
    registro = dict(h)
    registro.setdefault("estado", "PENDIENTE_APROBACION")
    datos[hid] = registro
    _guardar(raiz, datos)
    if registro.get("severidad") == "P0":
        incidente = raiz / "docs" / "incidentes" / f"{fecha}.md"
        incidente.parent.mkdir(parents=True, exist_ok=True)
        if not incidente.exists():
            incidente.write_text(
                f"# Incidente {fecha}\n\n- {hid}: {registro.get('impacto', '')}\n",
                encoding="utf-8")
    return hid


def cambiar_estado(hid: str, estado: str, raiz=None) -> None:
    if estado not in ESTADOS:
        raise ValueError(f"estado invalido: {estado}")
    raiz = Path(raiz) if raiz else RAIZ
    datos = _cargar(raiz)
    if hid not in datos:
        raise KeyError(hid)
    datos[hid]["estado"] = estado
    _guardar(raiz, datos)
