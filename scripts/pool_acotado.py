#!/usr/bin/env python3
"""pool_acotado.py -- envoltorio fino de concurrent.futures con techo de workers (spec §3)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

MAX_WORKERS = 8


def crear(max_workers: int = 4) -> ThreadPoolExecutor:
    if max_workers < 1:
        raise ValueError("max_workers debe ser >= 1")
    if max_workers > MAX_WORKERS:
        raise ValueError(f"max_workers no puede superar {MAX_WORKERS}")
    return ThreadPoolExecutor(max_workers=max_workers)
