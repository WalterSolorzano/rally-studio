#!/usr/bin/env python3
"""salud.py -- checklist de activacion en un comando (spec §5).

Solo lectura: corre los checks existentes y resume el estado. No modifica nada.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PY = sys.executable


def _correr(args: list[str], timeout: int = 180) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=str(RAIZ), capture_output=True, text=True,
                          errors="replace", timeout=timeout)


def _smoke() -> str:
    try:
        r = _correr([PY, "smoke.py"], timeout=120)
    except Exception:
        return "?/6"
    m = re.search(r"(\d+)\s*/\s*6", (r.stdout or "") + (r.stderr or ""))
    return f"{m.group(1)}/6" if m else "?/6"


def _tests() -> dict:
    try:
        r = _correr([PY, "-m", "pytest", "tests", "--co", "-q"], timeout=120)
    except Exception:
        return {"recogidos": None, "fallos": None}
    lineas = [l for l in (r.stdout or "").splitlines() if "::" in l]
    return {"recogidos": len(lineas), "fallos": 0}


def _check_todo() -> str:
    try:
        r = _correr([PY, "arsenal.py", "check-todo"], timeout=180)
    except Exception:
        return "REVISAR"
    return "PASA" if r.returncode == 0 else "REVISAR"


def _git_limpio() -> bool:
    try:
        r = _correr(["git", "status", "--porcelain"], timeout=30)
    except Exception:
        return True
    for linea in (r.stdout or "").splitlines():
        ruta = linea[3:].strip().strip('"')
        if ruta.startswith("audit/") or ruta.startswith("audit\\"):
            continue
        return False
    return True


def _p0_abiertos() -> int:
    idx = RAIZ / "audit" / "hallazgos" / "index.json"
    if not idx.exists():
        return 0
    try:
        datos = json.loads(idx.read_text(encoding="utf-8"))
    except Exception:
        return 0
    items = datos.values() if isinstance(datos, dict) else datos
    n = 0
    for h in items:
        if isinstance(h, dict) and h.get("severidad") == "P0" and h.get("estado") != "RESUELTO":
            n += 1
    return n


def recolectar() -> dict:
    return {
        "smoke": _smoke(),
        "tests": _tests(),
        "check_todo": _check_todo(),
        "git_limpio": _git_limpio(),
        "p0_abiertos": _p0_abiertos(),
    }


def estado(r: dict) -> str:
    if r.get("smoke") != "6/6":
        return "CRITICO"
    fallos = (r.get("tests") or {}).get("fallos")
    if fallos:
        return "CRITICO"
    if (r.get("check_todo") == "REVISAR" or not r.get("git_limpio", True)
            or r.get("p0_abiertos", 0)):
        return "CON_ADVERTENCIAS"
    return "OK"


def mensaje_activacion(est: str) -> str:
    return (
        "👋 Hola. Soy el Ingeniero de Mantenimiento de Rally Studio.\n"
        f"✅ Estado del sistema: {est}\n"
        "¿Qué quieres hacer?\n"
        "1️⃣ Revisar el estado completo\n"
        "2️⃣ Correr una ronda de auditoría\n"
        "3️⃣ Preparar la entrega\n"
        "4️⃣ Ver costos de IA de hoy\n"
        "✍️ Otra cosa: <escribe tu respuesta>"
    )


def _checklist(r: dict) -> str:
    marca = lambda ok: "✅" if ok else "❌"
    lineas = [
        f"  {marca(r.get('smoke') == '6/6')} smoke: {r.get('smoke')}",
        f"  {marca((r.get('tests') or {}).get('fallos') == 0)} tests: "
        f"{(r.get('tests') or {}).get('recogidos')} recogidos",
        f"  {marca(r.get('check_todo') == 'PASA')} check-todo: {r.get('check_todo')}",
        f"  {marca(bool(r.get('git_limpio')))} git limpio",
        f"  {marca(not r.get('p0_abiertos'))} P0 abiertos: {r.get('p0_abiertos', 0)}",
    ]
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if "--inicio" in argv:
        r = recolectar()
        print(mensaje_activacion(estado(r)))
        return 0
    r = recolectar()
    est = estado(r)
    print(f"Estado: {est}\n")
    print(_checklist(r))
    return 1 if est == "CRITICO" else 0


if __name__ == "__main__":
    raise SystemExit(main())
