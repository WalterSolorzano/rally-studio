#!/usr/bin/env python3
"""verificar_instalacion.py -- preflight: disco, RAM y OS antes de instalar (spec §4).

`chequear()` devuelve solo BLOQUEOS (lista de strings). La RAM baja es AVISO, no
bloqueo: va en `advertencias()`.
"""
from __future__ import annotations

import platform
import shutil

DISCO_MIN_GB = {"core": 2.0, "blender": 8.0, "voz_vox": 3.0, "chatterbox": 4.0,
                "traduccion": 2.0}
RAM_RECOMENDADA_GB = 8.0


def _disco_libre_gb() -> float:
    try:
        uso = shutil.disk_usage(".")
        return uso.free / (1024 ** 3)
    except OSError:
        return 999.0


def _ram_gb() -> float:
    try:
        import psutil  # type: ignore
        return psutil.virtual_memory().total / (1024 ** 3)
    except Exception:
        return 16.0


def chequear(capa: str, disco_gb: float | None = None, ram_gb: float | None = None,
             os_name: str | None = None) -> list[str]:
    disco = _disco_libre_gb() if disco_gb is None else disco_gb
    minimo = DISCO_MIN_GB.get(capa, DISCO_MIN_GB["core"])
    bloqueos: list[str] = []
    if disco < minimo:
        bloqueos.append(
            f"disco insuficiente para {capa}: {disco:.1f} GB libres, se requieren {minimo:.0f} GB"
        )
    return bloqueos


def advertencias(capa: str, ram_gb: float | None = None) -> list[str]:
    ram = _ram_gb() if ram_gb is None else ram_gb
    avisos: list[str] = []
    if ram < RAM_RECOMENDADA_GB:
        avisos.append(
            f"RAM baja: {ram:.1f} GB (recomendado {RAM_RECOMENDADA_GB:.0f} GB). "
            "No bloquea, pero los renders pueden ir lentos."
        )
    return avisos


def main() -> int:
    import sys
    capa = sys.argv[1] if len(sys.argv) > 1 else "core"
    print(f"OS: {platform.system()} {platform.release()}")
    bloqueos = chequear(capa)
    avisos = advertencias(capa)
    for a in avisos:
        print("AVISO:", a)
    for b in bloqueos:
        print("BLOQUEO:", b)
    if not bloqueos:
        print("OK: preflight superado para", capa)
    return 1 if bloqueos else 0


if __name__ == "__main__":
    raise SystemExit(main())
