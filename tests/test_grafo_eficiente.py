"""Eficiencia y aislamiento del grafo (Fase 4.2).

Verifica tres cosas con evidencia medida, no supuesta:
  (a) `audit/` sigue fuera del índice del grafo.
  (b) una consulta típica de skill responde en <2 s.
  (c) qué fracción de nodos es alcanzable desde las skills activas y qué
      comunidades quedan huérfanas (se reportan, nunca se borran).
"""
import sys
import time
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import grafo_consulta as gq  # noqa: E402

GRAFO_REAL = RAIZ / "brain" / "corpus" / "graphify-out" / "graph.json"


def _grafo_sintetico():
    return {"nodes": [
        {"id": "a", "label": "agua segura", "norm_label": "agua segura",
         "source_file": "knowledge/agua.md", "community": 1, "community_name": "agua"},
        {"id": "b", "label": "precedente ganador", "norm_label": "precedente ganador",
         "source_file": "brain/corpus/ganadores.md", "community": 2, "community_name": "ganadores"},
        {"id": "c", "label": "x", "norm_label": "x",
         "source_file": "audit/llm_calls.jsonl", "community": 9, "community_name": "audit"},
    ], "links": []}


def test_buscar_encuentra_por_token_con_plural():
    g = _grafo_sintetico()
    ids = [n["id"] for n in gq.buscar(g, "precedentes agua")]
    assert "a" in ids and "b" in ids


def test_buscar_sin_match_devuelve_vacio():
    assert gq.buscar(_grafo_sintetico(), "nave espacial marciana") == []


def test_nodos_en_audit_detecta_la_zona_aislada():
    assert [n["id"] for n in gq.nodos_en_audit(_grafo_sintetico())] == ["c"]


def test_comunidades_muertas_sin_referencias():
    g = _grafo_sintetico()
    muertas = gq.comunidades_muertas(g, referenciados={"knowledge/agua.md"})
    assert "ganadores" in muertas and "agua" not in muertas


def test_alcance_nodos_calculado():
    g = _grafo_sintetico()
    alc = gq.alcance(g, referenciados={"knowledge/agua.md", "brain/corpus/ganadores.md"})
    # 2 de 3 nodos alcanzables (el de audit no lo referencia ninguna skill).
    assert alc["alcanzables"] == 2 and alc["total"] == 3


@pytest.mark.skipif(not GRAFO_REAL.exists(), reason="grafo no construido")
def test_grafo_real_no_indexa_audit():
    g = gq.cargar_grafo(GRAFO_REAL)
    assert gq.nodos_en_audit(g) == []


@pytest.mark.skipif(not GRAFO_REAL.exists(), reason="grafo no construido")
def test_consulta_tipica_responde_en_menos_de_dos_segundos():
    g = gq.cargar_grafo(GRAFO_REAL)
    t0 = time.perf_counter()
    res = gq.buscar(g, "precedentes de retos de agua")
    dt = time.perf_counter() - t0
    assert res, "la consulta típica debería devolver al menos un nodo"
    assert dt < 2.0, f"consulta tardó {dt:.2f}s (>2s)"
