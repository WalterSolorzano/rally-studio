#!/usr/bin/env python3
"""llm_limite.py -- límite de IA por usuario y global, y cache local del corpus (spec §2).

Contadores de ventana deslizante en memoria (persistibles a SQLite). P0 nunca se
bloquea por el límite global: es la vía de emergencia. `corpus_responde()` contesta
desde `brain/` sin llamar a la API ni tocar los contadores.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

VENTANA_S = 3600
USER_MAX = int(os.environ.get("RALLY_AI_USER_RATE_LIMIT", "20") or 20)
GLOBAL_MAX = int(os.environ.get("RALLY_AI_GLOBAL_RATE_LIMIT", "200") or 200)


class LimiteLlm:
    def __init__(self, user_max: int = USER_MAX, global_max: int = GLOBAL_MAX,
                 ventana_s: int = VENTANA_S, reloj=None):
        self.user_max = user_max
        self.global_max = global_max
        self.ventana_s = ventana_s
        self.reloj = reloj or time.time
        self.llamadas: list[tuple[float, str]] = []

    def _purgar(self, ahora: float) -> None:
        corte = ahora - self.ventana_s
        self.llamadas = [(ts, u) for ts, u in self.llamadas if ts > corte]

    def permitir(self, usuario: str, prioridad: str = "P1") -> tuple[bool, float]:
        ahora = self.reloj()
        self._purgar(ahora)
        if prioridad == "P0":
            self.llamadas.append((ahora, usuario))
            return True, 0.0
        if self.global_max and len(self.llamadas) >= self.global_max:
            return False, float(self.ventana_s)
        del_usuario = sum(1 for _, u in self.llamadas if u == usuario)
        if self.user_max and del_usuario >= self.user_max:
            return False, float(self.ventana_s)
        self.llamadas.append((ahora, usuario))
        return True, 0.0


_DEFECTO = LimiteLlm()


def permitir(usuario: str, prioridad: str = "P1") -> tuple[bool, float]:
    return _DEFECTO.permitir(usuario, prioridad)


def corpus_responde(pregunta: str, raiz=None) -> str | None:
    raiz = Path(raiz) if raiz else RAIZ / "brain" / "corpus"
    if not raiz.exists():
        return None
    palabras = [w for w in pregunta.lower().split() if len(w) > 3]
    if not palabras:
        return None
    for p in sorted(raiz.rglob("*.md")):
        try:
            for linea in p.read_text(encoding="utf-8", errors="replace").splitlines():
                bajo = linea.lower()
                if sum(w in bajo for w in palabras) >= 2 and linea.strip():
                    return linea.strip()
        except OSError:
            continue
    return None
