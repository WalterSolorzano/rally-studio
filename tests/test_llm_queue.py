"""llm_queue.py — cola LLM con prioridades, aging y backoff (spec §2)."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import llm_queue  # noqa: E402


def test_p0_sale_primero_aunque_haya_50_p3():
    cola = llm_queue.ColaLlm()
    for i in range(50):
        cola.encolar(f"p3_{i}", "P3")
    cola.encolar("critico", "P0")
    assert cola.siguiente().agente == "critico"


def test_aging_p3_viejo_gana_a_p1_nuevo():
    cola = llm_queue.ColaLlm()
    cola.encolar("viejo", "P3")
    for i in range(10):
        cola.encolar(f"p1_{i}", "P1")
        assert cola.siguiente().prioridad == "P1"
    cola.encolar("nuevo", "P1")
    assert cola.siguiente().agente == "viejo"


def test_backoff_exponencial_techo_30():
    secuencia = [llm_queue.backoff_s(i) for i in range(1, 7)]
    assert secuencia == [2, 4, 8, 16, 30, 30]


def test_stats_vacia_son_ceros():
    cola = llm_queue.ColaLlm()
    s = cola.stats()
    assert s["en_cola"] == 0
    assert s["por_prioridad"] == {}
    assert s["backoff_activos"] == 0
