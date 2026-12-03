"""Genera `knowledge/INDICE.md`: el mapa del corpus para el agente (b).

El índice no es decoración: es lo que permite que (b) trabaje sin leer 2 MB de
PDFs. Cada fila dice que es un archivo, cuando conviene leerlo y cuando no.

Idempotente: si el contenido no cambia, no reescribe el archivo.
"""

from __future__ import annotations

import argparse
from pathlib import Path

CARPETAS_PROFUNDAS = ["research", "knowledge", "docs", "brand"]
CARPETAS_PLANAS = ["graphify-out"]

# Ruido de build o de proceso: no es corpus y no debe ocupar presupuesto.
# `thumbs` son las miniaturas de YouTube: 4.196 JPG que no aportan conocimiento.
EXCLUIR_PARTES = {"cache", "__pycache__", "thumbs"}
EXCLUIR_PREFIJOS = ("docs/superpowers/", "knowledge/indice/")

ARCHIVOS_RAIZ = [
    "brief.json",
    "Análisis del Rally de Innovación.txt",
    "Rally_Innovacion_Nicaragua_Analisis.pdf",
    "Proyectos Ganadores de Rally Latam.md",
    "chatgptdeep-research-report.md",
    "Operación Titan_UNI_Documento pautado_2025.docx",
    "Reporte_Pautado_Rally_2026.docx",
    "PRODUCT.md",
    "DESIGN.md",
]

EXTENSIONES = {
    ".md",
    ".pdf",
    ".docx",
    ".txt",
    ".json",
    ".csv",
    ".xlsx",
    ".jpeg",
    ".jpg",
    ".html",
}

SALIDA = "knowledge/INDICE.md"

# Un índice de 5.559 líneas no se lee: se ignora. Los grupos grandes se parten
# en `knowledge/indice/<grupo>.md` y en el índice quedan su conteo y su enlace.
DIR_PARTES = "knowledge/indice"
GRUPO_MAX = 150

SIN_DESCRIBIR = "(sin describir — añadir a DESCRIPCIONES)"

# Ruta relativa (posix) → (qué es, cuándo sí, cuándo no)
DESCRIPCIONES: dict[str, tuple[str, str, str]] = {
    # --- raíz -----------------------------------------------------------
    "brief.json": (
        "Fuente única de verdad del proyecto en curso (certamen, equipo, reto, ciudad, ODS).",
        "Siempre, antes de generar cualquier contenido.",
        "Nunca se omite: si falta un campo, se pregunta al humano.",
    ),
    "Análisis del Rally de Innovación.txt": (
        "Análisis largo del Rally Nacional y del Rally Latam: reglas, criterios, errores típicos.",
        "Dudas de reglamento, formato de entrega o criterios de jurado.",
        "Para redactar texto final: se usan las rúbricas destiladas.",
    ),
    "Rally_Innovacion_Nicaragua_Analisis.pdf": (
        "Investigación en PDF sobre el Rally Nacional de Nicaragua.",
        "Cuando se necesita contexto del certamen nacional y su ecosistema.",
        "Si ya está cubierto por el manual maestro nacional.",
    ),
    "Proyectos Ganadores de Rally Latam.md": (
        "Deep research de Gemini (251 KB): gobernanza SIRLI, registro de ganadores y arquitectura de guion. Fuente T2, no verdad paralela.",
        "Rastrear de dónde salió una cifra o un patrón narrativo concreto.",
        "Como evidencia: lo consolida `docs/INFORME_INVESTIGACION.md` v3. Su escala «1.425 sedes / 65.000 jóvenes» no está en el banco verificado.",
    ),
    "chatgptdeep-research-report.md": (
        "Deep research de GPT: casos de ganadores 2019–2025 y anatomía del video de 120 s. Fuente T2, no verdad paralela.",
        "Rastrear el origen de un caso o de una afirmación sobre el guion.",
        "Como evidencia: lo consolida `docs/INFORME_INVESTIGACION.md` v3. Contiene la errata «Ollnari 2023» (es 2025) y análisis especulativos marcados como tales.",
    ),
    "Operación Titan_UNI_Documento pautado_2025.docx": (
        "Documento pautado real de un equipo de la UNI (referencia de formato y tono).",
        "Calibrar longitud, estructura y registro del pautado.",
        "Para copiar contenido: es de otro proyecto.",
    ),
    "Reporte_Pautado_Rally_2026.docx": (
        "Reporte pautado de referencia del ciclo 2026.",
        "Comparar estructura y nivel de detalle esperado.",
        "Como fuente de datos: no es evidencia.",
    ),
    "PRODUCT.md": (
        "Definición de producto: usuarios, propósito, posicionamiento, marca, accesibilidad.",
        "Cambiar la interfaz, el tono o la identidad visual.",
        "Para contenido del certamen.",
    ),
    "DESIGN.md": (
        "Decisiones de diseño visual y sistema de componentes.",
        "Tocar presentación, layout o estilos.",
        "Para lógica o datos.",
    ),
    # --- research -------------------------------------------------------
    "research/challenges.json": (
        "Banco de retos del certamen con demandas, ODS y categoría.",
        "Elegir reto o proponer alternativas al comité.",
        "Si el reto ya está elegido en brief.json.",
    ),
    "research/challenges_ranked.json": (
        "Retos ordenados por afinidad con el perfil del equipo.",
        "Recomendar qué reto tomar primero.",
        "Cuando el usuario ya decidió.",
    ),
    "research/challenges_report.md": (
        "Lectura analítica del banco de retos.",
        "Entender el panorama de retos de un certamen.",
        "Para datos crudos: usar challenges.json.",
    ),
    "research/claims.json": (
        "Estadísticas verificables con fuente, URL y año.",
        "Toda cifra que vaya al pautado o al guion.",
        "Para opiniones o propuestas: no aplica.",
    ),
    # --- knowledge ------------------------------------------------------
    "knowledge/rubric_latam.md": (
        "Puntero corto a rubric_matrices.md §1: no duplica ítems ni ventanas.",
        "Llegar rápido a la matriz Latam desde una mención suelta.",
        "Como fuente de criterios: la fuente única es rubric_matrices.md.",
    ),
    "knowledge/rubric_matrices.md": (
        "Fuente única de rúbricas: Latam oficial verificada (19 ítems) y Nacional no verificada.",
        "Auditar cualquier entregable y justificar el puntaje esperado.",
        "Para buscar patrones de video: usar rubric_matrices.md §3.",
    ),
    "knowledge/ERRATAS.md": (
        "Correcciones y datos dudosos del corpus, con la fuente que los resuelve.",
        "Antes de citar año, rally, puesto o equipo de un caso.",
        "Para reescribir la historia: solo registra erratas.",
    ),
    "knowledge/insignias.json": (
        "Marcos e insignias con URL oficial y estado de verificación.",
        "Elegir 2–3 insignias defendibles para una solución.",
        "Si el marco no está en la lista: se omite, no se inventa.",
    ),
    "knowledge/winners_analysis.md": (
        "Patrones destilados de proyectos ganadores.",
        "Decidir enfoque, diferenciación y narrativa.",
        "Para listar proyectos concretos.",
    ),
    "knowledge/winners_latam.md": (
        "Fichas de ganadores latinoamericanos.",
        "Buscar referentes por sector o país.",
        "Para el certamen nacional.",
    ),
    "knowledge/winners_database.json": (
        "Base estructurada de ganadores (país, año, categoría, solución).",
        "Cruzar patrones o citar un caso con precisión.",
        "Para prosa: usar winners_analysis.md.",
    ),
    "knowledge/voice_notes.md": (
        "Notas de locución y criterios de voz para la narración.",
        "Preparar TTS o revisar el tono del guion.",
        "Para el documento pautado.",
    ),
    "knowledge/rally_analysis.txt": (
        "Análisis base del certamen.",
        "Contexto general rápido.",
        "Si ya se leyó el manual maestro.",
    ),
    "knowledge/pautado_latam_ref.docx": (
        "Pautado de referencia del Rally Latam.",
        "Calibrar estructura y longitud del pautado latam.",
        "Para copiar texto.",
    ),
    "plantillas/pautado_template.docx": (
        "Pautado de referencia y plantilla DOCX del Rally Nacional (único Word de plantilla).",
        "Calibrar el pautado nacional y compilar el entregable con el formato oficial.",
        "Para redactar: el contenido va en brief y pautado.",
    ),
    # --- docs -----------------------------------------------------------
    "docs/INSTALACION_Y_DESPLIEGUE.md": (
        "Guía de instalación, ejecución y despliegue del sistema.",
        "Instalar, arrancar o publicar el sistema.",
        "Para contenido del certamen.",
    ),
    "docs/MANUAL_IA.md": (
        "Manual extenso de las IAs: qué instalar, cómo configurar OpenCode y Antigravity, MCPs, dependencias y problemas frecuentes.",
        "Cuando el humano pregunta cómo montar o configurar la IA, o algo del entorno no funciona.",
        "Para producir contenido del rally: no aporta datos del certamen.",
    ),
    "docs/INSTALACION_AGENTE.md": (
        "Detalle técnico de la capa de agente: skills, reglas, MCP y límites de Antigravity.",
        "Depurar la instalación del agente o añadir skills y MCPs.",
        "Para el flujo de trabajo diario: basta MANUAL_IA.md.",
    ),
    "docs/DESCARGA.md": (
        "Qué trae el paquete de descarga y cómo empezar en cinco pasos.",
        "Primera sesión tras clonar o descargar el ZIP.",
        "Para trabajo avanzado: usar el manual de IA o el de despliegue.",
    ),
    "docs/canvas.md": (
        "Modelo Canvas del proyecto en curso.",
        "Completar o revisar el modelo de negocio.",
        "Para el pautado técnico.",
    ),
    "docs/pautado_draft.docx": (
        "Borrador del documento pautado.",
        "Revisar avance o compilar el entregable.",
        "Como fuente de verdad: usar brief.json.",
    ),
    "docs/Matriz_Seleccion_Desafios_2026.docx": (
        "Matriz de selección generada al desplegar desde los retos del comité.",
        "Elegir reto con criterios del comité tras ingerir los retos.",
        "No es contenido fijo: se genera con scripts/gen_challenges_doc.py.",
    ),
    "docs/bibliography.md": (
        "Bibliografía del proyecto en curso.",
        "Citar fuentes o revisar respaldos del pautado.",
        "Para cifras nuevas: usar research/claims.json.",
    ),
    "docs/KNOWLEDGE_GRAPH.md": (
        "Explicación del cerebro Graphify y sus comunidades de conocimiento.",
        "Entender cómo se relacionan certamen, rúbricas y ganadores.",
        "Para redactar contenido del proyecto.",
    ),
    "docs/INFORME_INVESTIGACION.md": (
        "Investigación canónica única (v3): consolida los informes de GPT y Gemini, declara la jerarquía de fuentes contra el banco verificado `research/sirli/` y registra qué se descartó por falta de respaldo.",
        "Antes de citar cualquier cifra del certamen o de un ganador, y al auditar un entregable contra la evidencia.",
        "Para el detalle estadístico completo: usar `research/sirli/analisis/investigacion_profunda.md`.",
    ),
    "docs/MANUAL_MAESTRO_RALLY_LATAM_Y_NICARAGUA_INNOVA_2026.md": (
        "Manual maestro combinado: Rally Latam y Nicaragua Innova (texto).",
        "Reglas y entregables de ambos certámenes en un solo lugar.",
        "Si solo se necesita el certamen activo: usar su sección.",
    ),
    "docs/MANUAL_MAESTRO_RALLY_LATAM_Y_NICARAGUA_INNOVA_2026.pdf": (
        "Manual maestro combinado (PDF).",
        "Compartir o imprimir.",
        "Para consulta del agente: usar el .md.",
    ),
    # --- graphify -------------------------------------------------------
    "graphify-out/GRAPH_REPORT.md": (
        "Informe del cerebro Graphify: nodos, aristas, comunidades y hallazgos.",
        "Entender el mapa de conocimiento sin abrir el grafo.",
        "Para editar el grafo.",
    ),
    "graphify-out/graph.json": (
        "Grafo de conocimiento en crudo.",
        "Procesar relaciones con código.",
        "Para lectura humana: usar GRAPH_REPORT.md.",
    ),
    "graphify-out/graph.html": (
        "Visualización interactiva del grafo.",
        "Mostrar el cerebro a una persona.",
        "Para que el agente lea: no aplica.",
    ),
    "graphify-out/.graphify_labels.json": (
        "Etiquetas de las comunidades del grafo.",
        "Nombrar comunidades al procesar el grafo.",
        "Para trabajo normal del agente.",
    ),
    "graphify-out/cost.json": (
        "Costo de generación del grafo (telemetría de la herramienta).",
        "Auditar cuánto costó construir el cerebro.",
        "Para cualquier tarea de contenido.",
    ),
    "graphify-out/manifest.json": (
        "Manifiesto de archivos procesados por Graphify.",
        "Saber qué fuentes entraron al grafo.",
        "Para redactar contenido.",
    ),
    # --- brand ----------------------------------------------------------
    "brand/palette.json": (
        "Paleta del proyecto (primario, secundario, acento, fondo, texto).",
        "Generar tokens, gráficos o piezas visuales.",
        "Para tipografías: ver tokens.css.",
    ),
    "brand/tokens.css": (
        "Variables CSS derivadas de la paleta y las fuentes.",
        "Tocar estilos o generar piezas coherentes con la marca.",
        "Para lógica.",
    ),
}


def _entradas(root: Path) -> list[str]:
    rutas: list[str] = []

    for nombre in ARCHIVOS_RAIZ:
        if (root / nombre).is_file():
            rutas.append(nombre)

    candidatos: list[Path] = []
    for carpeta in CARPETAS_PROFUNDAS:
        base = root / carpeta
        if base.is_dir():
            candidatos.extend(sorted(base.rglob("*")))
    for carpeta in CARPETAS_PLANAS:
        base = root / carpeta
        if base.is_dir():
            candidatos.extend(sorted(base.iterdir()))

    for path in candidatos:
        if not path.is_file():
            continue
        if path.suffix.lower() not in EXTENSIONES:
            continue
        rel = path.relative_to(root).as_posix()
        if rel == SALIDA:
            continue
        if rel.startswith(EXCLUIR_PREFIJOS):
            continue
        if EXCLUIR_PARTES.intersection(path.relative_to(root).parts):
            continue
        rutas.append(rel)

    vistos = set()
    unicas = []
    for r in rutas:
        if r not in vistos:
            vistos.add(r)
            unicas.append(r)
    return unicas


def _fila(rel: str) -> str:
    que, cuando_si, cuando_no = DESCRIPCIONES.get(
        rel, (SIN_DESCRIBIR, "—", "—")
    )
    return f"| `{rel}` | {que} | {cuando_si} | {cuando_no} |"


def _grupo(rel: str) -> str:
    """Carpeta que manda en el índice: `research/sirli/meta` se parte aparte."""
    partes = rel.split("/")
    if len(partes) == 1:
        return "raíz"
    if len(partes) >= 3 and partes[:2] == ["research", "sirli"]:
        return "/".join(partes[:3])
    return partes[0]


def _tabla(rels: list[str]) -> list[str]:
    filas = ["| Ruta | Qué es | Cuándo sí | Cuándo no |", "|---|---|---|---|"]
    filas.extend(_fila(rel) for rel in rels)
    return filas


def _escribir(destino: Path, lineas: list[str]) -> None:
    contenido = "\n".join(lineas)
    if not destino.is_file() or destino.read_text(encoding="utf-8") != contenido:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding="utf-8")


def generar_indice(root: Path) -> Path:
    root = Path(root)
    entradas = _entradas(root)

    grupos: dict[str, list[str]] = {}
    for rel in entradas:
        grupos.setdefault(_grupo(rel), []).append(rel)

    partes_dir = root / DIR_PARTES
    escritas: set[str] = set()
    enlaces: list[str] = []

    for grupo, rels in grupos.items():
        if len(rels) <= GRUPO_MAX:
            continue
        slug = grupo.replace("/", "_").replace(" ", "_")
        rel_parte = f"{DIR_PARTES}/{slug}.md"
        escritas.add(f"{slug}.md")
        _escribir(
            root / rel_parte,
            [f"# Índice · {grupo}", "",
             f"{len(rels)} archivos de `{grupo}/`. Parte del mapa del corpus",
             "(`knowledge/INDICE.md`). Generado por `python scripts/gen_indice.py`.",
             "", *_tabla(rels), ""],
        )
        enlaces.append(f"| `{grupo}/` | {len(rels)} | [`{rel_parte}`]({rel_parte}) |")

    if partes_dir.is_dir():
        for viejo in partes_dir.glob("*.md"):
            if viejo.name not in escritas:
                viejo.unlink()

    lineas = [
        "# Índice de contexto del corpus",
        "",
        "Generado por `python scripts/gen_indice.py`. No editar a mano:",
        "si falta un archivo o su descripción, se corrige en `DESCRIPCIONES`.",
        "",
        "Regla de uso: leer primero este índice y abrir solo lo que la tarea pida.",
        "Si un archivo no está aquí, no es corpus: es código o artefacto.",
        "",
        f"Archivos indexados: {len(entradas)}",
    ]

    if enlaces:
        lineas.extend([
            "",
            "## Carpetas grandes (índice propio)",
            "",
            "Cada una tiene su propio archivo: se abre solo la que la tarea pida.",
            "",
            "| Carpeta | Archivos | Índice |",
            "|---|---|---|",
            *enlaces,
        ])

    for grupo in sorted(grupos):
        rels = grupos[grupo]
        if len(rels) > GRUPO_MAX:
            continue
        lineas.extend(["", f"## {grupo}", "", *_tabla(rels)])

    lineas.append("")
    destino = root / SALIDA
    destino.parent.mkdir(parents=True, exist_ok=True)
    _escribir(destino, lineas)
    return destino


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Regenera knowledge/INDICE.md con lo que existe en disco."
    )
    parser.parse_args(argv)
    print(generar_indice(Path(__file__).resolve().parent.parent))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
