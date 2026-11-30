"""Cola LLM bajo concurrencia real de 10 usuarios (Fase 5.1).

No reescribe la cola: la audita. Si pasa con la implementación existente, se
anota YA_CUMPLE; si falla, la Fase 5.2 añade la corrección mínima.
"""
import sys
import threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import llm_queue  # noqa: E402
import llm_limite  # noqa: E402


def test_no_se_pierden_tickets_al_encolar_concurrente():
    cola = llm_queue.ColaLlm()

    def trabajador():
        for _ in range(100):
            cola.encolar("equipo", "P2")

    hilos = [threading.Thread(target=trabajador) for _ in range(10)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()

    assert len(cola.tickets) == 1000
    ids = {t.id for t in cola.tickets}
    assert len(ids) == 1000, "ids repetidos: el contador _seq no es atómico"


def test_drenar_concurrente_no_rompe_ni_duplica():
    cola = llm_queue.ColaLlm()
    for _ in range(300):
        cola.encolar("equipo", "P1")

    resultados, errores = [], []
    candado = threading.Lock()

    def drenador():
        while True:
            try:
                t = cola.siguiente()
            except Exception as exc:  # noqa: BLE001
                errores.append(exc)
                return
            if t is None:
                return
            with candado:
                resultados.append(t.id)

    hilos = [threading.Thread(target=drenador) for _ in range(6)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()

    assert not errores, f"la cola explotó al drenar en paralelo: {errores[:1]}"
    assert len(resultados) == 300
    assert len(set(resultados)) == 300, "un ticket salió dos veces"


def test_p0_sale_antes_que_p3_de_otro_usuario():
    cola = llm_queue.ColaLlm()
    cola.encolar("usuarioA", "P3")
    cola.encolar("usuarioB", "P0")
    assert cola.siguiente().prioridad == "P0"


def test_aging_baja_el_rango_del_que_espera():
    cola = llm_queue.ColaLlm()
    t3 = cola.encolar("A", "P3")
    for _ in range(20):
        cola.encolar("B", "P1")
    for _ in range(20):
        cola.siguiente()
    # Tras 20 turnos de espera, 20//10=2 escalones ×2 = 4 → rango tope 0.
    assert t3.esperas >= 20
    assert cola._rango_efectivo(t3) == 0


def test_limite_por_usuario_independiente():
    lim = llm_limite.LimiteLlm(user_max=2, global_max=1000, reloj=lambda: 0.0)
    assert lim.permitir("A")[0] is True
    assert lim.permitir("A")[0] is True
    assert lim.permitir("A")[0] is False, "A agotó su cuota"
    assert lim.permitir("B")[0] is True, "B no debe quedar bloqueado por A"


def test_limite_global_p3_backoff_p0_pasa():
    lim = llm_limite.LimiteLlm(user_max=1000, global_max=2, reloj=lambda: 0.0)
    assert lim.permitir("A", "P1")[0] is True
    assert lim.permitir("B", "P1")[0] is True
    ok, espera = lim.permitir("C", "P3")
    assert ok is False and espera > 0, "P3 debe hacer backoff con el global lleno"
    assert lim.permitir("A", "P0")[0] is True, "P0 es la vía de emergencia"
