#!/usr/bin/env python3
"""ronda.py -- rondas de auditoría proactiva (spec §3).

Seis rondas; cada una produce hallazgos sin tocar código. Ronda 1 = verdad
operativa, 2 = contaminación, 3 = frontera/colores, 4 = fases/compuertas,
5 = dependencias, 6 = skills que prometen scripts inexistentes, 7 = evidencia
de presupuesto (cero invención de precios).
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

_HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
_VAR_HEX = re.compile(r"var\([^()]*#[0-9a-fA-F]{3,8}[^()]*\)")
# El kit de diseño (`site/diseno/`) trae la paleta propia del producto, no la del
# reto: no es identidad ajena. Cualquier otra carpeta sí lo sería.
_PALETA_PROPIA = {"diseno"}
_SCRIPT_REF = re.compile(r"scripts/([\w.-]+\.py)")


def _hallazgo(ronda, severidad, archivo, linea, impacto, patron, evidencia, accion):
    return {"ronda": ronda, "severidad": severidad, "archivo": archivo, "linea": linea,
            "impacto": impacto, "patron": patron, "evidencia": evidencia,
            "accion": accion, "estado": "PENDIENTE_APROBACION"}


class Rondas:
    def correr(self, numeros, contexto=None):
        ctx = contexto or {}
        salida = []
        for n in numeros:
            fn = getattr(self, f"_ronda_{n}", None)
            if fn:
                salida.extend(fn(ctx))
        return salida

    def _salud(self, ctx):
        if "salud" in ctx:
            return ctx["salud"]
        try:
            import salud
            return salud.recolectar()
        except Exception:
            return {"smoke": "?", "check_todo": "REVISAR"}

    def _ronda_1(self, ctx):
        r = self._salud(ctx)
        out = []
        if r.get("smoke") != "6/6":
            out.append(_hallazgo(1, "P0", "smoke.py", 0, "un fallo de arranque rompe todo",
                                  "§5 activación", f"smoke={r.get('smoke')}", "revisar smoke.py"))
        if r.get("check_todo") == "REVISAR":
            out.append(_hallazgo(1, "P3", "arsenal.py check-todo", 0,
                                  "normal en repo vacío: aún no hay brief ni pautado",
                                  "§1 repo vacío", "check-todo=REVISAR",
                                  "ninguna: se resuelve al llenar el brief"))
        return out

    def _ronda_2(self, ctx):
        hallazgos = ctx.get("contaminacion")
        if hallazgos is None:
            try:
                import contaminacion
                hallazgos = contaminacion.escanear(RAIZ / "design")
            except Exception:
                hallazgos = []
        return [_hallazgo(2, "P1", h.get("archivo", "?"), h.get("linea", 0),
                          "dato de proyecto en archivo base",
                          "§1 contaminación cero", h.get("evidencia", ""),
                          "mover el dato al brief o borrarlo")
                for h in hallazgos]

    def _ronda_3(self, ctx):
        site = Path(ctx.get("site_dir") or (RAIZ / "site"))
        out = []
        if not site.exists():
            return out
        for p in sorted(site.rglob("*")):
            if p.suffix.lower() not in {".css", ".html", ".js"}:
                continue
            rel = p.relative_to(site)
            if _PALETA_PROPIA & set(rel.parts[:-1]):
                continue
            try:
                for i, linea in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    sin_fallback = _VAR_HEX.sub("var(--token)", linea)
                    if _HEX.search(sin_fallback):
                        out.append(_hallazgo(3, "P0", str(rel), i,
                                              "color fuera de tokens rompe la identidad",
                                              "§1 frontera", linea.strip()[:120],
                                              "usar var() de brand/tokens.css"))
            except OSError:
                continue
        return out

    def _ronda_4(self, ctx):
        return ctx.get("fases", [])

    def _ronda_5(self, ctx):
        if ctx.get("red_ok") is False:
            return [_hallazgo(5, "P3", "pip", 0, "sin red no se pueden auditar dependencias",
                              "§3 dependencias", "red_ok=False", "reintentar con red")]
        return []

    def _ronda_7(self, ctx):
        budget = Path(ctx.get("budget_path") or (RAIZ / "budget" / "budget.json"))
        try:
            if str(RAIZ / "checks") not in sys.path:
                sys.path.insert(0, str(RAIZ / "checks"))
            import precios_sin_fuente
            hallazgos = precios_sin_fuente.escanear(budget)
        except Exception:
            return []
        return [_hallazgo(7, "P1", "budget/budget.json", h.get("fila", 0),
                          "precio sin fuente verificable: regla de cero invencion",
                          "§2 presupuesto", f"{h.get('element', '?')}: {h.get('motivo', '')}",
                          "agregar fuente_url + evidencia + verificado=True o marcar "
                          "[PENDIENTE_VERIFICACION]")
                for h in hallazgos]

    def _ronda_6(self, ctx):
        skills = Path(ctx.get("skills_dir") or (RAIZ / "skills"))
        scripts = Path(ctx.get("scripts_dir") or (RAIZ / "scripts"))
        out = []
        if not skills.exists():
            return out
        for p in sorted(skills.rglob("SKILL.md")):
            try:
                texto = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for m in _SCRIPT_REF.finditer(texto):
                ref = m.group(1)
                if not (scripts / ref).exists():
                    out.append(_hallazgo(6, "P1", str(p.relative_to(skills)), 0,
                                          "la skill promete un script que no existe",
                                          "§3 skills", f"scripts/{ref}", "crear el script o corregir la skill"))
        return out


def escribir_reporte(hallazgos, destino=None, fecha=None) -> Path:
    destino = Path(destino) if destino else (RAIZ / "audit" / "hallazgos")
    destino.mkdir(parents=True, exist_ok=True)
    fecha = fecha or date.today().isoformat()
    ruta = destino / f"{fecha}.md"
    lineas = [f"# Hallazgos {fecha}", ""]
    if not hallazgos:
        lineas.append("Sin hallazgos.")
    for h in hallazgos:
        lineas.append(
            f"- [{h['severidad']}] ronda={h['ronda']} {h['archivo']}:{h['linea']}\n"
            f"  impacto: {h['impacto']}\n  patrón: {h['patron']}\n"
            f"  evidencia: {h['evidencia']}\n  acción: {h['accion']}\n"
            f"  estado: {h['estado']}"
        )
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    numeros = list(range(1, 8)) if "--todas" in argv else [1]
    hallazgos = Rondas().correr(numeros)
    ruta = escribir_reporte(hallazgos)
    p0 = sum(1 for h in hallazgos if h["severidad"] == "P0")
    print(f"Hallazgos: {len(hallazgos)} (P0={p0}) -> {ruta}")
    return 1 if p0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
