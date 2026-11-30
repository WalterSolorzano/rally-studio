"""Consulta local del grafo del corpus (Fase 4.2).

El agente (b) consulta el grafo con `graphify query`. Este módulo hace lo
mismo en memoria sobre `brain/corpus/graphify-out/graph.json`, sin CLI ni red,
para que el test pueda **medir** el tiempo de una consulta típica en vez de
suponerlo. También expone las comprobaciones de aislamiento (`audit/` fuera del
índice) y de alcance (cuántos nodos ven las skills activas).
"""
from __future__ import annotations

import json
import pathlib
import unicodedata

GRAFO_POR_DEFECTO = pathlib.Path("brain/corpus/graphify-out/graph.json")


def _sin_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c))


def _tokens(texto: str) -> list[str]:
    limpio = _sin_acentos(str(texto).lower())
    return [t for t in "".join(c if c.isalnum() else " " for c in limpio).split() if len(t) >= 3]


def cargar_grafo(ruta=GRAFO_POR_DEFECTO) -> dict:
    return json.loads(pathlib.Path(ruta).read_text(encoding="utf-8-sig"))


def buscar(grafo: dict, consulta: str) -> list[dict]:
    """Nodos cuyo label/norm_label se cruza con algún token de la consulta.

    Ordenados por número de tokens coincidentes (desc). Sin coincidencia → [].
    """
    tokens = _tokens(consulta)
    if not tokens:
        return []
    puntuados = []
    for nodo in grafo.get("nodes", []):
        campos = [str(nodo.get(k, "")) for k in ("label", "norm_label")]
        palabras = [w for c in campos if c for w in _sin_acentos(c.lower()).split() if len(w) >= 3]
        score = 0
        for tok in tokens:
            raiz = tok[:5]
            if any(palabra.startswith(raiz) or tok.startswith(palabra[:5]) for palabra in palabras):
                score += 1
        if score:
            puntuados.append((score, nodo))
    puntuados.sort(key=lambda x: x[0], reverse=True)
    return [n for _, n in puntuados]


def nodos_en_audit(grafo: dict) -> list[dict]:
    """Nodos cuyo origen está en `audit/` (debe ser siempre vacío)."""
    fuera = []
    for nodo in grafo.get("nodes", []):
        origen = str(nodo.get("source_file", "")).replace("\\", "/")
        if origen.startswith("audit/"):
            fuera.append(nodo)
    return fuera


def comunidades_muertas(grafo: dict, referenciados: set[str]) -> set[str]:
    """Comunidades sin ningún nodo cuyo origen referencien las skills activas."""
    vivas: set[str] = set()
    todas: set[str] = set()
    norm = {r.replace("\\", "/") for r in referenciados}
    for nodo in grafo.get("nodes", []):
        nombre = nodo.get("community_name") or f"comunidad-{nodo.get('community')}"
        todas.add(nombre)
        if str(nodo.get("source_file", "")).replace("\\", "/") in norm:
            vivas.add(nombre)
    return todas - vivas


def alcance(grafo: dict, referenciados: set[str]) -> dict:
    norm = {r.replace("\\", "/") for r in referenciados}
    nodos = grafo.get("nodes", [])
    alcanzables = sum(1 for n in nodos
                      if str(n.get("source_file", "")).replace("\\", "/") in norm)
    total = len(nodos)
    return {"alcanzables": alcanzables, "total": total,
            "porcentaje": round(100.0 * alcanzables / total, 1) if total else 0.0}
