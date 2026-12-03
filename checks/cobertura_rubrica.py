#!/usr/bin/env python3
"""
cobertura_rubrica.py -- Cobertura de la rubrica en pautado y en video.

Por cada item de la rubrica del certamen activo responde dos preguntas:
1. Que seccion del pautado lo cubre.
2. Que shot de script/shotlist.csv lo cubre.

La cobertura es DECLARADA, no adivinada. El pautado lleva la marca
`[[rubrica: a1 a2]]` dentro de la seccion que cubre esos items, y cada fila del
shotlist declara su columna `rubric_item`. Sin marca no hay casa, y un item sin
casa es un hallazgo: nunca se rellena con una suposicion (el "3 de 5" silencioso
es el anti-patron que este check existe para impedir).

Sin rubrica legible el check FALLA. Aprobar sin criterios seria peor que no
pasarlo: knowledge/rubric_matrices.md es la fuente unica y manda.

Gravedad:
- critico: item sin casa en el pautado (el jurado lee el pautado), o rubrica
  ilegible.
- aviso: item con casa en el pautado y sin casa en el video. La rubrica no pide
  que el video cubra los 19 items; el conjunto pautado + video si
  (knowledge/rubric_matrices.md, seccion 3).

Las marcas NO cuentan para el tope de caracteres del campo: campo_chars.py las
quita antes de medir. Son anotacion de proceso, no texto del jurado.
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import re
import sys

RUTA_RUBRICA = pathlib.Path("knowledge/rubric_matrices.md")
RUTA_PAUTADO = pathlib.Path("docs/pautado_draft.docx")
RUTA_SHOTS = pathlib.Path("script/shotlist.csv")

_CRITERIO_RE = re.compile(
    r"^###\s+([a-e])\)\s*(.+?)\s*(?:[\u2014\u2013-])\s*(\d+)\s*puntos",
    re.IGNORECASE,
)
_ITEM_RE = re.compile(r"^\s*(\d+)\.\s+(.+?)\s*$")
_FILA_RE = re.compile(r"^\|(.+)\|\s*$")
_MARCA_RE = re.compile(r"\[\[\s*r[uú]brica\s*:\s*([^\]]+)\]\]", re.IGNORECASE)


def _clave(evento: str | None) -> str:
    return (evento or "latam").strip().lower()


def _items_latam(texto: str) -> list[dict]:
    items: list[dict] = []
    criterio: dict | None = None
    for linea in texto.splitlines():
        cabecera = _CRITERIO_RE.match(linea.strip())
        if cabecera:
            letra, nombre, peso = cabecera.groups()
            criterio = {"criterio": letra.lower(), "nombre": nombre.strip(), "peso": int(peso)}
            continue
        if linea.startswith("## "):
            criterio = None
            continue
        if criterio is None:
            continue
        item = _ITEM_RE.match(linea)
        if item:
            numero, enunciado = item.groups()
            items.append({
                "id": f"{criterio['criterio']}{numero}",
                "criterio": criterio["criterio"],
                "nombre": criterio["nombre"],
                "peso": criterio["peso"],
                "texto": enunciado.strip(),
            })
    return items


def _items_nacional(texto: str) -> list[dict]:
    """La matriz Nacional es una tabla de criterios hipotesis, no items oficiales.

    Se usa solo como lista de cobertura, nunca como nota.
    """
    items: list[dict] = []
    en_bloque = False
    for linea in texto.splitlines():
        if linea.startswith("## 2."):
            en_bloque = True
            continue
        if en_bloque and linea.startswith("## "):
            break
        if not en_bloque:
            continue
        fila = _FILA_RE.match(linea.strip())
        if not fila:
            continue
        celdas = [c.strip() for c in fila.group(1).split("|")]
        if len(celdas) < 3 or not celdas[0].isdigit():
            continue
        peso = re.match(r"(\d+)", celdas[2])
        items.append({
            "id": f"n{celdas[0]}",
            "criterio": f"n{celdas[0]}",
            "nombre": celdas[1],
            "peso": int(peso.group(1)) if peso else 0,
            "texto": celdas[3] if len(celdas) > 3 else celdas[1],
        })
    return items


def leer_rubrica(ruta: pathlib.Path = RUTA_RUBRICA,
                 evento: str | None = "latam") -> list[dict]:
    """Items de la rubrica del evento pedido. Lista vacia = no se pudo leer."""
    if not ruta.exists():
        return []
    texto = ruta.read_text(encoding="utf-8")
    return _items_latam(texto) if _clave(evento) == "latam" else _items_nacional(texto)


def texto_pautado(ruta: pathlib.Path) -> str:
    if ruta.suffix.lower() == ".docx":
        from checks import campo_chars

        return campo_chars.texto_docx(ruta)
    return ruta.read_text(encoding="utf-8")


def secciones_pautado(ruta: pathlib.Path) -> dict[str, str]:
    from checks import campo_chars

    texto = texto_pautado(ruta)
    return campo_chars.secciones_por_marcador(texto) or campo_chars.secciones_por_encabezado(texto)


def casas_pautado(secciones: dict[str, str]) -> dict[str, str]:
    """item -> seccion, leido de las marcas [[rubrica: ...]] del pautado."""
    casas: dict[str, str] = {}
    for seccion, contenido in secciones.items():
        for marca in _MARCA_RE.finditer(f" {contenido or ''} "):
            for item in re.split(r"[,\s;]+", marca.group(1).strip()):
                if item:
                    casas.setdefault(item.lower(), seccion)
    return casas


def casas_video(ruta: pathlib.Path = RUTA_SHOTS) -> tuple[dict[str, str], str]:
    """item -> shot, leido de la columna rubric_item. Segundo valor: motivo del vacio."""
    if not ruta.exists():
        return {}, f"{ruta} no existe"
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    if not filas:
        return {}, f"{ruta} sin filas"
    if "rubric_item" not in (filas[0].keys() or {}):
        return {}, f"{ruta} sin columna rubric_item"
    casas: dict[str, str] = {}
    for fila in filas:
        shot = (fila.get("id") or "").strip()
        for item in re.split(r"[,\s;]+", (fila.get("rubric_item") or "").strip()):
            if item:
                casas.setdefault(item.lower(), shot)
    return casas, ""


def evaluar(items: list[dict], casas_p: dict[str, str],
            casas_v: dict[str, str]) -> list[dict]:
    filas = []
    for item in items:
        casa_p = casas_p.get(item["id"].lower())
        casa_v = casas_v.get(item["id"].lower())
        filas.append({
            **item,
            "casa_pautado": casa_p,
            "casa_video": casa_v,
            "falta": "ambas" if not casa_p and not casa_v else ("" if casa_p else "pautado"),
        })
    return filas


def resumen(filas: list[dict]) -> dict:
    total = len(filas) or 1
    con_p = [f for f in filas if f["casa_pautado"]]
    con_v = [f for f in filas if f["casa_video"]]
    graves = [f for f in filas if not f["casa_pautado"]]
    return {
        "total": len(filas),
        "pautado": len(con_p),
        "video": len(con_v),
        "pct_pautado": 100.0 * len(con_p) / total,
        "pct_video": 100.0 * len(con_v) / total,
        "graves": [f["id"] for f in graves],
        "sin_video": [f["id"] for f in filas if f["casa_pautado"] and not f["casa_video"]],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cobertura de la rubrica en pautado y video.")
    parser.add_argument("--rubrica", default=str(RUTA_RUBRICA))
    parser.add_argument("--pautado", default=str(RUTA_PAUTADO))
    parser.add_argument("--shotlist", default=str(RUTA_SHOTS))
    parser.add_argument("--evento", default=None, help="latam (por defecto) o nacional")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))

    evento = args.evento
    if evento is None:
        brief = pathlib.Path("brief.json")
        if brief.exists():
            try:
                import json

                evento = json.loads(brief.read_text(encoding="utf-8")).get("rally_type")
            except Exception:
                evento = None
    evento = _clave(evento)

    rubrica = pathlib.Path(args.rubrica)
    items = leer_rubrica(rubrica, evento)
    if not items:
        print(f"  [X] SIN RUBRICA: no se leyo ningun item de {rubrica} (evento '{evento}').")
        print("      Sin rubrica no hay cobertura posible: el check falla a proposito.")
        return 1
    if evento != "latam":
        print("  Nota: matriz Nacional sin rubrica oficial; sus criterios cuentan como cobertura, no como nota.")

    pautado = pathlib.Path(args.pautado)
    if not pautado.exists():
        print(f"  [X] PENDIENTE: {pautado} no existe. Genera el pautado antes de medir cobertura.")
        return 1
    casas_p = casas_pautado(secciones_pautado(pautado))

    casas_v, motivo_v = casas_video(pathlib.Path(args.shotlist))
    filas = evaluar(items, casas_p, casas_v)
    res = resumen(filas)

    print("  ITEM  PAUTADO     VIDEO       CRITERIO")
    for fila in filas:
        marca = "X" if not fila["casa_pautado"] else "v"
        print("  [%s] %-5s %-11s %-11s %s" % (
            marca, fila["id"], fila["casa_pautado"] or "--", fila["casa_video"] or "--",
            fila["texto"][:60]))
    print("  Cobertura: pautado %d/%d (%.1f%%) | video %d/%d (%.1f%%)" % (
        res["pautado"], res["total"], res["pct_pautado"],
        res["video"], res["total"], res["pct_video"]))
    if motivo_v:
        print(f"  [!] Video sin evidencia: {motivo_v}")
    if res["sin_video"]:
        print("  [!] Con casa en pautado y sin shot: " + ", ".join(res["sin_video"]))
    if res["graves"]:
        print("  [X] Sin casa en el pautado: " + ", ".join(res["graves"]))
        print("      Declara la seccion con la marca [[rubrica: <item>]] o cubre el criterio.")
        return 1
    print("  OK: todos los criterios tienen casa en el pautado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
