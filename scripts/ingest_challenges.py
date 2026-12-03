#!/usr/bin/env python3
"""
ingest_challenges.py -- Ingesta de desafíos desde múltiples formatos:
- Texto sin formato o copiado de páginas web (archivos .txt, .md, .html)
- Una URL pública (--url) con la página del comité; descarga y extrae el texto
- Archivos estructurados (.json)
- PDF del comité (pdfplumber o pypdf)
- Transcripciones .vtt/.srt
- Entrada directa por terminal

Al ingestar, guarda fielmente en research/challenges.json y genera automáticamente
el Word editable 'docs/Matriz_Seleccion_Desafios_2026.docx'.
Con --dossier --certamen nacional|latam genera además el dossier PDF de soluciones.

Regla: el script no inventa retos ni datos. Si el comunicado no trae ODS, categoría
o precedente, esos campos quedan vacíos y el motor los clasifica después.
"""
import sys
import json
import re
import io
import pathlib
import subprocess
import urllib.parse
import urllib.request
from comun import utf8
utf8()

CHALLENGES_JSON = pathlib.Path("research/challenges.json")

# Encabezado legítimo de un reto. Mismo criterio que dashboard/challenge_parser.js.
HEADER_RE = re.compile(r"^(?:reto|desaf[ií]o|challenge)\s*#?\s*(\d{1,2})\s*[:.)\-–—]\s*(.+)$", re.I)
# Respaldo cuando el comunicado no usa prefijo: "01. Título".
BARE_RE = re.compile(r"^#?(\d{1,2})\s*[:.)\-–—]\s*(.+)$")
ODS_RE = re.compile(r"^ODS\s*[:\-–—]\s*(.+)$", re.I)
MAX_TITLE = 90
# Arranques de sección de un informe, no de reto. Mismo criterio que el parser del panel.
SECTION_START = re.compile(
    r"^(el|la|los|las|un|una|unos|unas|qu[eé]|c[oó]mo|anexos?|ap[eé]ndice|matriz|resultados?|"
    r"m[eé]tricas?|clusters?|cat[aá]logo|r[uú]brica|reporte|informe|l[oó]gica|ecosistema|"
    r"redistribuci[oó]n|naming|registro|resumen|conclusi[oó]n|introducci[oó]n|[ií]ndice|tabla|"
    r"figura|cap[ií]tulo|secci[oó]n)\b",
    re.I,
)

def _collapse(texto):
    return re.sub(r"\s+", " ", str(texto or "")).strip()


def _norm_ods(raw):
    """'ODS 4, 8 y 9' -> ['ODS 4','ODS 8','ODS 9']. Sin inventar: lista vacía si no hay."""
    out = []
    for item in re.split(r"[,;/]|\s+y\s+|\s+e\s+", str(raw or ""), flags=re.I):
        digits = re.sub(r"\D", "", item)[:2]
        if digits and 1 <= int(digits) <= 17:
            ods = f"ODS {digits}"
            if ods not in out:
                out.append(ods)
    return out


def parse_raw_text(text):
    """
    Lee el comunicado del comité sin inventar nada.

    Formato esperado (uno por reto):
        RETO 01: Título del reto
        Demanda del comité: qué pide exactamente
        ODS: 4, 8 y 9

    También acepta "DESAFÍO 01:", "CHALLENGE 01:" y, si el documento no usa
    prefijo, líneas "01: Título". El texto restante de cada bloque se guarda
    como descripción íntegra.
    """
    lineas = [_collapse(l) for l in str(text or "").splitlines()]
    lineas = [l for l in lineas if l]
    tiene_prefijo = any(HEADER_RE.match(l) for l in lineas)

    retos = []
    actual = None
    usados = set()

    def titulo_creible(t):
        t = _collapse(t)
        if len(t) < 3 or not t[:1].isalpha():
            return False
        if len(t.split()) > 18 or re.search(r"[|]{1}|\.{3,}", t):
            return False
        return not (SECTION_START.match(t) and len(t.split()) <= 8)

    def cerrar():
        nonlocal actual
        if not actual:
            return
        actual["description"] = _collapse(actual["description"])
        actual["title"] = actual["title"].strip()[:MAX_TITLE]
        if actual["title"] and actual["id"] not in usados:
            usados.add(actual["id"])
            retos.append(actual)
        actual = None

    for linea in lineas:
        m = HEADER_RE.match(linea)
        if not m:
            b = BARE_RE.match(linea)
            # Sin prefijo abre reto un título creíble y su número sigue la secuencia.
            if b and titulo_creible(b.group(2)):
                num = int(b.group(1)) if b.group(1).isdigit() else 0
                previo = int(actual["id"]) if actual else (max((int(i) for i in usados), default=0) if usados else 0)
                if not usados and not actual:
                    m = b
                elif num == previo + 1:
                    m = b

        if m:
            cerrar()
            num = int(m.group(1)) if m.group(1).isdigit() else len(retos) + 1
            cuerpo = m.group(2).strip()
            corte = cuerpo.find(". ")
            titulo, resto = (cuerpo[:corte], cuerpo[corte + 2:]) if 12 <= corte <= MAX_TITLE else ("", cuerpo)
            if not titulo:
                if len(cuerpo) > MAX_TITLE:
                    corte = cuerpo.rfind(" ", 0, MAX_TITLE)
                    corte = corte if corte >= 20 else MAX_TITLE
                    titulo, resto = cuerpo[:corte], cuerpo[corte:]
                else:
                    titulo, resto = cuerpo, ""
            actual = {
                "id": f"{num:02d}",
                "title": _collapse(titulo),
                "description": _collapse(resto),
                "ods_ids": [],
                "category_fit": "",
                "uses_local_resources": False,
                "hardware_feasible_24h": False,
                "prior_winner_precedent": "",
                "notes": "Ingestado del comunicado del comité sin alteraciones.",
            }
            continue

        if not actual:
            continue
        ods = ODS_RE.match(linea)
        if ods:
            actual["ods_ids"] = _norm_ods(ods.group(1))
            continue
        demanda = re.sub(r"^Demanda del comit[eé]\s*:\s*", "", linea, flags=re.I)
        actual["description"] = _collapse(f"{actual['description']} {demanda}")

    cerrar()
    return retos


def _html_to_text(raw):
    """Quita scripts, estilos y etiquetas; deja el texto con saltos de línea."""
    raw = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(?:p|div|li|h[1-6]|tr|section|article)>", "\n", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = (raw.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<")
              .replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'"))
    return re.sub(r"[ \t]+", " ", raw)


def _pdf_text(path_o_bytes):
    try:
        import pdfplumber
        source = str(path_o_bytes) if isinstance(path_o_bytes, pathlib.Path) else io.BytesIO(path_o_bytes)
        with pdfplumber.open(source) as pdf:
            return "\n".join((p.extract_text() or "") for p in pdf.pages)
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
        source = str(path_o_bytes) if isinstance(path_o_bytes, pathlib.Path) else io.BytesIO(path_o_bytes)
        return "\n".join((p.extract_text() or "") for p in PdfReader(source).pages)
    except ImportError:
        print("ERROR: falta un lector de PDF. Instala pdfplumber o pypdf.")
        sys.exit(1)


def fetch_url(url):
    """Descarga una URL pública y devuelve texto plano. Si es PDF, extrae el texto."""
    pedido = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (RallyStudio ingest; +https://rallystudio.local)"},
    )
    with urllib.request.urlopen(pedido, timeout=45) as resp:
        tipo = (resp.headers.get("Content-Type") or "").lower()
        datos = resp.read()
    if "pdf" in tipo or url.lower().endswith(".pdf"):
        return _pdf_text(datos)
    charset = "utf-8"
    m = re.search(r"charset=([\w-]+)", tipo)
    if m:
        charset = m.group(1)
    return _html_to_text(datos.decode(charset, errors="replace"))

def _extraer_opcion(args, nombre):
    if nombre in args:
        i = args.index(nombre)
        valor = args[i + 1] if i + 1 < len(args) else None
        del args[i:i + 2]
        return valor
    return None


def _limpiar_subtitulos(raw):
    """Convierte un .vtt/.srt en texto corrido (sin tiempos, indices ni duplicados)."""
    lineas, previas = [], []
    for linea in (raw or "").splitlines():
        t = linea.strip()
        if not t or t == "WEBVTT" or t.isdigit():
            continue
        if "-->" in t:
            continue
        t = re.sub(r"<[^>]+>", "", t).strip()
        if t and t not in previas[-3:]:
            lineas.append(t)
            previas.append(t)
    return "\n".join(lineas)


def main():
    # Opciones propias (no afectan el parseo posicional existente)
    argv = sys.argv[1:]
    certamen = _extraer_opcion(argv, "--certamen")
    origen_url = _extraer_opcion(argv, "--url")
    con_dossier = "--dossier" in argv
    if con_dossier:
        argv.remove("--dossier")
    sys.argv = [sys.argv[0]] + argv

    print("\n" + "═" * 65)
    print("  RALLY STUDIO -- INGESTA UNIVERSAL DE DESAFÍOS (Fiel & Literal)")
    print("═" * 65)

    if origen_url:
        print(f"Descargando el comunicado desde: {origen_url}...")
        try:
            texto = fetch_url(origen_url)
        except Exception as exc:
            print(f"ERROR: no se pudo descargar la URL ({exc}).")
            sys.exit(1)
        challenges = parse_raw_text(texto)
    elif len(sys.argv) > 1:
        if sys.argv[1] in ("--help", "-h"):
            print("Uso:")
            print("  python scripts/ingest_challenges.py [archivo.txt|.json|.md|.html|.pdf|.vtt|.srt]")
            print("  python scripts/ingest_challenges.py --url https://sitio-del-comite/retos")
            print("  python scripts/ingest_challenges.py --text \"RETO 01: ...\"")
            print("  python scripts/ingest_challenges.py (modo interactivo stdin)")
            sys.exit(0)
        elif sys.argv[1] in ("--text", "-t") and len(sys.argv) > 2:
            print("Procesando texto de desafíos recibido por argumento...")
            challenges = parse_raw_text(sys.argv[2])
        else:
            target_path = pathlib.Path(sys.argv[1])
            if not target_path.exists():
                print(f"ERROR: Archivo {target_path} no encontrado.")
                sys.exit(1)

            print(f"Leyendo desafíos desde: {target_path}...")
            sufijo = target_path.suffix.lower()
            if sufijo == ".json":
                challenges = json.loads(target_path.read_text(encoding="utf-8"))
            elif sufijo == ".pdf":
                challenges = parse_raw_text(_pdf_text(target_path))
            elif sufijo in (".html", ".htm"):
                challenges = parse_raw_text(
                    _html_to_text(target_path.read_text(encoding="utf-8", errors="replace"))
                )
            elif sufijo in (".vtt", ".srt"):
                challenges = parse_raw_text(
                    _limpiar_subtitulos(target_path.read_text(encoding="utf-8", errors="replace"))
                )
            else:
                text = target_path.read_text(encoding="utf-8", errors="replace")
                challenges = parse_raw_text(text)
    else:
        print("Modo interactivo: Pega el texto de los desafíos (de PDF, WhatsApp, Web, etc.).")
        print("Cuando termines, presiona Ctrl+Z (en Windows) o Ctrl+D y Enter:\n")
        lines = []
        try:
            for line in sys.stdin:
                lines.append(line)
        except KeyboardInterrupt:
            pass
        raw_input_text = "".join(lines).strip()
        if not raw_input_text:
            print("No se ingresó texto. Manteniendo desafíos existentes en research/challenges.json.")
            sys.exit(0)
        challenges = parse_raw_text(raw_input_text)

    if challenges:
        CHALLENGES_JSON.parent.mkdir(exist_ok=True)
        CHALLENGES_JSON.write_text(json.dumps(challenges, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n✓ Ingestados {len(challenges)} desafíos con fidelidad literal en {CHALLENGES_JSON}.")

        # Auto-generar el documento Word editable
        print("Generando Matriz Word de deliberación...")
        doc_gen = subprocess.run([sys.executable, "scripts/gen_challenges_doc.py"], check=False)
        if doc_gen.returncode == 0:
            print("✓ Matriz generada: docs/Matriz_Seleccion_Desafios_2026.docx")
        else:
            print(
                "La matriz Word queda pendiente: se genera cuando brief.json tenga "
                "project_name/team_name. Vuelve a correr "
                "`python scripts/gen_challenges_doc.py` entonces."
            )

        if con_dossier:
            if not certamen:
                print("WARN: --dossier requiere --certamen nacional|latam. Se omite el PDF.")
            else:
                print("Generando soluciones y dossier PDF...")
                subprocess.run([
                    sys.executable, "scripts/soluciones_motor.py", "--todos",
                    "--certamen", certamen, "--json", "docs/_build/soluciones.json",
                ], check=True)
                subprocess.run([
                    sys.executable, "scripts/dossier_desde_motor.py", "--extra",
                    "research/dossier_extra.json",
                ], check=True)
                subprocess.run([
                    sys.executable, "scripts/gen_dossier.py",
                    "--json", "research/dossier_fichas.json",
                    "--pdf", f"docs/Dossier_Soluciones_{certamen}.pdf",
                ], check=True)
    else:
        print("WARN: No se detectaron desafíos estructurados.")

if __name__ == "__main__":
    main()
