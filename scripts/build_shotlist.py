#!/usr/bin/env python3
"""
build_shotlist.py -- Compila los contratos de tomas en la shotlist del video.

Entra:  shots/<id>.yaml   (un archivo por toma; lo escribe el DIRECTOR)
Sale:   script/shotlist.csv (contrato compartido; zona del guionista)

Nadie produce contenido si este compilador no termina limpio: si hay errores,
se listan y no se escribe el CSV (evita contratos rotos en circulacion).

Columnas de coordinacion exigidas (ademas de las base):
    rubric_item   criterio de la rubrica que la toma sostiene (D1)
    claim_ids     entradas de research/claims.json que la toma cita
    owner         especialista responsable de la pieza
    depends_on    otras tomas de las que depende (orden/entregables)
    plano         producto | contexto: una toma de contexto (escena/camara/luz)
                  debe depender de la toma del producto (producto primero); las
                  tomas de escena/camara/luz no pueden omitirlo y 'producto'
                  exige owner: modeler
    quality_tier  draft | revisar | final   (presupuesto en env.json, D7)

Uso:
    python scripts/build_shotlist.py            # compilar y validar
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import lista_de, utf8  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
DIR_SHOTS = RAIZ / "shots"
SALIDA = RAIZ / "script" / "shotlist.csv"
ARCHIVO_CLAIMS = RAIZ / "research" / "claims.json"
BOM_PATH = RAIZ / "budget" / "bom.csv"

_DIM_MM = re.compile(r"^dim_.+_mm$")

COLUM_BASE = ["id", "act", "description", "asset_id", "asset_type",
              "duration_s", "status", "notes"]
COLUM_COORD = ["rubric_item", "claim_ids", "owner", "plano", "depends_on", "quality_tier"]
COLUMNAS = COLUM_BASE + COLUM_COORD

OWNERS_VALIDOS = {"guionista", "modeler", "pautador", "presupuestador",
                  "investigador", "grafista2d", "director"}
STATUS_VALIDOS = {"pendiente", "asignado", "borrador", "revisado",
                  "integrado", "bloqueado"}
TIERS_VALIDOS = {"draft", "revisar", "final"}
PLANOS_VALIDOS = {"producto", "contexto"}
TIPOS_CONTEXTO = {"escena", "camara", "cámara", "luz"}


def _cargar_yaml(ruta: Path):
    try:
        import yaml  # type: ignore
    except ImportError:
        print("Falta PyYAML: instala con 'pip install pyyaml'.")
        sys.exit(2)
    return yaml.safe_load(ruta.read_text(encoding="utf-8"))


def _cargar_ids_utc_claim() -> set:
    if not ARCHIVO_CLAIMS.exists():
        return set()
    try:
        datos = json.loads(ARCHIVO_CLAIMS.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return set()
    if isinstance(datos, list):
        return {str(c.get("id", "")) for c in datos if isinstance(c, dict)}
    if isinstance(datos, dict):
        return set(datos.keys())
    return set()


def _cargar_bom(bom_path: Path) -> dict[str, dict]:
    """Lee budget/bom.csv y devuelve {asset_id: fila}."""
    tabla: dict[str, dict] = {}
    if not bom_path.exists():
        return tabla
    try:
        with bom_path.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                aid = str(row.get("asset_id", "")).strip()
                if aid:
                    tabla[aid] = row
    except OSError:
        return tabla
    return tabla


def _tiene_dim_mm(row: dict) -> bool:
    return any(_DIM_MM.match(str(k)) for k in row.keys())


def cargar_shots(dir_shots: Path | None = None, bom_path: Path | None = None) -> tuple[list[dict], list[str]]:
    """Lee shots/*.yaml y valida. Devuelve (filas, errores)."""
    if dir_shots is None:
        dir_shots = DIR_SHOTS
    if bom_path is None:
        bom_path = BOM_PATH
    errores: list[str] = []
    filas: list[dict] = []
    archivos = sorted(dir_shots.glob("*.yaml")) if dir_shots.exists() else []
    ids_utc = _cargar_ids_utc_claim()
    bom = _cargar_bom(bom_path)
    vistos: set = set()
    for ruta in archivos:
        try:
            d = _cargar_yaml(ruta) or {}
        except Exception as e:
            errores.append(f"{ruta.name}: YAML ilegible ({e})")
            continue
        fid = str(d.get("id", ruta.stem))
        if fid in vistos:
            errores.append(f"{ruta.name}: id duplicado '{fid}'")
        vistos.add(fid)

        for campo in ("rubric_item", "owner", "asset_id", "asset_type", "act"):
            if not str(d.get(campo, "")).strip():
                errores.append(f"{ruta.name}: falta campo obligatorio '{campo}'")
        owner = str(d.get("owner", "")).strip()
        if owner and owner not in OWNERS_VALIDOS:
            errores.append(f"{ruta.name}: owner '{owner}' no es especialista conocido "
                           f"({sorted(OWNERS_VALIDOS)})")
        if owner == "modeler":
            asset_id = str(d.get("asset_id", "")).strip()
            if not asset_id:
                errores.append(f"{ruta.name}: falta asset_id (obligatorio para modeler)")
            elif asset_id not in bom:
                errores.append(f"{ruta.name}: asset_id '{asset_id}' no existe en budget/bom.csv")
            elif not _tiene_dim_mm(bom[asset_id]):
                errores.append(f"{ruta.name}: budget/bom.csv: '{asset_id}' carece de dim_*_mm")
        plano = str(d.get("plano", "")).strip()
        if plano and plano not in PLANOS_VALIDOS:
            errores.append(f"{ruta.name}: plano '{plano}' invalido (producto|contexto)")
        tipo = str(d.get("asset_type", "")).strip().lower()
        if tipo in TIPOS_CONTEXTO and not plano:
            errores.append(f"{ruta.name}: toma de {tipo} exige 'plano: producto|contexto' "
                           f"(sin plano no se puede exigir producto primero)")
        tier = str(d.get("quality_tier", "")).strip()
        if tier and tier not in TIERS_VALIDOS:
            errores.append(f"{ruta.name}: quality_tier '{tier}' invalido (draft|revisar|final)")
        status = str(d.get("status", "pendiente")).strip()
        if status not in STATUS_VALIDOS:
            errores.append(f"{ruta.name}: status '{status}' invalido ({sorted(STATUS_VALIDOS)})")
        try:
            dur = float(d.get("duration_s", 0) or 0)
            if dur < 0:
                errores.append(f"{ruta.name}: duration_s negativo")
        except (TypeError, ValueError):
            errores.append(f"{ruta.name}: duration_s no es numero")
        claims = lista_de(d.get("claim_ids"))
        if ids_utc:
            for c in claims:
                if c not in ids_utc:
                    errores.append(f"{ruta.name}: claim_id '{c}' no existe en research/claims.json")

        fila = {k: d.get(k, "") for k in COLUMNAS}
        fila["id"] = fid
        fila["status"] = status or "pendiente"
        fila["depends_on"] = ", ".join(lista_de(d.get("depends_on")))
        fila["claim_ids"] = ", ".join(claims)
        filas.append(fila)

    # depende de tomas que existan
    ids = {f["id"] for f in filas}
    for f in filas:
        for dep in lista_de(f["depends_on"]):
            if dep not in ids:
                errores.append(f"S{f['id']}: depends_on '{dep}' no apunta a toma existente")

    # producto primero: una toma de contexto depende de una toma de producto
    for f in filas:
        if str(f.get("plano", "")).strip() == "producto" and f.get("owner") != "modeler":
            errores.append(
                f"S{f['id']}: plano 'producto' exige owner 'modeler' (la pieza del "
                f"producto la modela el especialista 3D)")
    productos = {f["id"] for f in filas
                 if str(f.get("plano", "")).strip() == "producto"
                 and f.get("owner") == "modeler"}
    for f in filas:
        if str(f.get("plano", "")).strip() != "contexto":
            continue
        if not any(dep in productos for dep in lista_de(f["depends_on"])):
            errores.append(
                f"S{f['id']}: toma de contexto sin depends_on a la toma del producto "
                f"(producto primero: declara en depends_on el id de una toma "
                f"con plano: producto)")
    return filas, errores


VISTAS_VALIDAS = {"app-movil", "web-app", "landing"}
ACCIONES_VALIDAS = {"zoom_in", "click", "type", "swipe", "orbit_3d", "reveal"}
TRANSICIONES_VALIDAS = {"cut", "fade", "push", "zoom_through"}
RECORRIDO_UI = DIR_SHOTS / "recorrido_ui.yaml"
TOTAL_MAX_MS = 120_000


def cargar_recorrido_ui(ruta: Path | None = None) -> tuple[list[dict], list[str]]:
    """Lee el contrato de recorrido UI y valida. Devuelve (shots, errores).

    Cada shot declara: tipo_vista (pantalla que gen_site puede producir),
    accion (zoom_in|click|type|swipe|orbit_3d|reveal), selector u objetivo_3d,
    duracion_ms y transicion. La suma de duracion_ms no puede pasar 120 s.
    """
    if ruta is None:
        ruta = RECORRIDO_UI
    errores: list[str] = []
    if not ruta.exists():
        return [], [f"{ruta.name}: no existe el contrato de recorrido"]
    try:
        datos = _cargar_yaml(ruta) or {}
    except Exception as e:  # noqa: BLE001
        return [], [f"{ruta.name}: YAML ilegible ({e})"]
    shots = datos.get("shots", []) if isinstance(datos, dict) else datos
    if not isinstance(shots, list):
        return [], [f"{ruta.name}: 'shots' debe ser una lista"]
    total = 0
    for i, s in enumerate(shots, 1):
        if not isinstance(s, dict):
            errores.append(f"shot {i}: no es un mapa")
            continue
        vista = str(s.get("tipo_vista", "")).strip()
        if vista not in VISTAS_VALIDAS:
            errores.append(f"shot {i}: tipo_vista '{vista}' invalido ({sorted(VISTAS_VALIDAS)})")
        accion = str(s.get("accion", "")).strip()
        if accion not in ACCIONES_VALIDAS:
            errores.append(f"shot {i}: accion '{accion}' invalida ({sorted(ACCIONES_VALIDAS)})")
        trans = str(s.get("transicion", "")).strip()
        if trans not in TRANSICIONES_VALIDAS:
            errores.append(f"shot {i}: transicion '{trans}' invalida ({sorted(TRANSICIONES_VALIDAS)})")
        if not str(s.get("selector", "")).strip() and not str(s.get("objetivo_3d", "")).strip():
            errores.append(f"shot {i}: falta selector u objetivo_3d")
        try:
            dur = int(s.get("duracion_ms", 0) or 0)
        except (TypeError, ValueError):
            dur = 0
            errores.append(f"shot {i}: duracion_ms no es entero")
        if dur <= 0:
            errores.append(f"shot {i}: duracion_ms debe ser > 0")
        total += dur
    if total > TOTAL_MAX_MS:
        errores.append(f"recorrido suma {total} ms > {TOTAL_MAX_MS} ms (120 s)")
    return shots, errores


def compilar() -> int:
    filas, errores = cargar_shots()
    if errores:
        print("ERRORES al compilar tomas (no se escribe el CSV):")
        for e in errores:
            print(f"  - {e}")
        return 1
    if not filas:
        print("Sin tomas en shots/: sin despachar (precondicion del orquestador).")
        return 0
    SALIDA.parent.mkdir(exist_ok=True)
    with SALIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        for fila in sorted(filas, key=lambda x: str(x["id"])):
            w.writerow(fila)
    print(f"OK: {len(filas)} tomas compiladas en {SALIDA} ({SALIDA.relative_to(RAIZ)}).")
    return 0


if __name__ == "__main__":
    utf8()
    sys.exit(compilar())
