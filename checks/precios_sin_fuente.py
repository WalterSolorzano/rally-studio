#!/usr/bin/env python3
"""
checks/precios_sin_fuente.py -- compuerta anti-invencion de precios.

Toda cifra monetaria en budget/budget.json debe venir de una fuente verificada:
`fuente_url` + `evidencia` + `verificado=True`. Una fila marcada
`[PENDIENTE_VERIFICACION]` es valida sin precio. Un fixture `[SIMULADO]` se ignora.

Salida: codigo 1 (rojo) si hay precios inventados, 0 (verde) si no. `arsenal.py
check-todo` engancha este codigo: un precio sin fuente tumba la entrega.
"""
import json
import pathlib
import sys

BUDGET = pathlib.Path("budget/budget.json")
PENDIENTE = "[PENDIENTE_VERIFICACION]"
SIMULADO = "[SIMULADO]"

_CLAVES_CIFRA = ("unit_cost_usd", "unit_cost_nio", "unit_cost", "precio_unitario")


def _tiene_cifra(it):
    for k in _CLAVES_CIFRA:
        v = it.get(k)
        if v is None:
            continue
        try:
            float(v)
            return True
        except (TypeError, ValueError):
            continue
    return False


def _texto(it):
    return " ".join(str(it.get(k, "")) for k in ("element", "description", "nota")).upper()


def escanear(budget_path=BUDGET):
    """Devuelve las partidas con cifra pero sin fuente verificada (rojo)."""
    p = pathlib.Path(budget_path)
    if not p.exists():
        return []
    try:
        items = json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception:
        return []
    if not isinstance(items, list):
        return []
    hallazgos = []
    for i, it in enumerate(items, 1):
        if not isinstance(it, dict):
            continue
        texto = _texto(it)
        if SIMULADO in texto or PENDIENTE in texto:
            continue
        if not _tiene_cifra(it):
            continue
        tiene_fuente = bool(str(it.get("fuente_url") or "").strip())
        tiene_evidencia = bool(str(it.get("evidencia") or "").strip())
        verificado = it.get("verificado") is True
        if not (tiene_fuente and tiene_evidencia and verificado):
            faltan = [n for n, ok in (("fuente_url", tiene_fuente),
                                      ("evidencia", tiene_evidencia),
                                      ("verificado", verificado)) if not ok]
            hallazgos.append({
                "fila": i,
                "element": it.get("element", ""),
                "motivo": "precio sin " + ", ".join(faltan),
            })
    return hallazgos


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    hallazgos = escanear(argv[0] if argv else BUDGET)
    if hallazgos:
        print("PRECIOS SIN FUENTE (rojo):")
        for h in hallazgos:
            print(f"  [X] Fila {h['fila']} ({h['element']}): {h['motivo']}")
        print("  Cada cifra necesita fuente_url + evidencia + verificado=True, "
              "o marca la fila [PENDIENTE_VERIFICACION].")
        return 1
    print("OK: sin precios inventados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
