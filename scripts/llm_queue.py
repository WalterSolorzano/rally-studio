#!/usr/bin/env python3
"""llm_queue.py -- cola LLM en memoria con prioridades, aging y backoff (spec §2).

Reglas: P0 nunca espera; P1 <= 30 s; P2/P3 pueden esperar minutos. Aging: cada 10
turnos de espera un ticket sube de nivel (reduce su rango efectivo).
"""
from __future__ import annotations

import threading
from dataclasses import dataclass, field

_RANGO = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
_PESO = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}


def backoff_s(intento: int) -> int:
    """Espera en segundos: 2, 4, 8, 16, 30, 30... (techo 30)."""
    if intento < 1:
        intento = 1
    return min(2 ** intento, 30)


@dataclass
class Ticket:
    id: int
    agente: str
    prioridad: str
    entrada: int
    esperas: int = 0
    backoff: int = 0


@dataclass
class ColaLlm:
    tickets: list[Ticket] = field(default_factory=list)
    _seq: int = 0
    _turno: int = 0
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)

    def encolar(self, agente: str, prioridad: str) -> Ticket:
        if prioridad not in _PESO:
            raise ValueError(f"prioridad invalida: {prioridad}")
        with self._lock:
            t = Ticket(id=self._seq, agente=agente, prioridad=prioridad, entrada=self._seq)
            self._seq += 1
            self.tickets.append(t)
        return t

    def _rango_efectivo(self, t: Ticket) -> int:
        escalones = t.esperas // 10
        return max(0, _RANGO[t.prioridad] - escalones * 2)

    def siguiente(self) -> Ticket | None:
        with self._lock:
            if not self.tickets:
                return None
            elegido = min(self.tickets, key=lambda t: (self._rango_efectivo(t), t.entrada))
            self.tickets.remove(elegido)
            for t in self.tickets:
                t.esperas += 1
            self._turno += 1
            return elegido

    def registrar_backoff(self, ticket: Ticket, espera_s: int) -> None:
        with self._lock:
            ticket.backoff = espera_s

    def stats(self) -> dict:
        with self._lock:
            por: dict[str, int] = {}
            for t in self.tickets:
                por[t.prioridad] = por.get(t.prioridad, 0) + 1
            return {
                "en_cola": len(self.tickets),
                "por_prioridad": por,
                "backoff_activos": sum(1 for t in self.tickets if t.backoff > 0),
            }
