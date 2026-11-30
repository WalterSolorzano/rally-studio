#!/usr/bin/env python3
"""limites.py -- contención de comandos destructivos y protocolos de error (spec §6).

Es una LISTA NEGRA de contención, NO un sandbox: normaliza el comando y compara
contra patrones conocidos. Una variante no listada podría escapar; para seguridad
real hace falta aislamiento del sistema operativo.
"""
from __future__ import annotations

import re

RUTAS_SAGRADAS = (
    "brand/tokens.css",
    "scripts/verificar_frontera.py",
    "skills/orquestador/SKILL.md",
    "AGENTS.md",
    "arsenal.lock.yaml",
)

# Patrones destructivos, ya en forma normalizada (minúsculas, espacios colapsados).
_BLOQUEOS = (
    (r"\brm\s+-rf\b", "borrado destructivo (rm -rf) — §6: exige confirmación explícita"),
    (r"\bremove-item\b.*-recurse\b", "borrado destructivo (Remove-Item -Recurse) — §6"),
    (r"\bdrop\s+table\b", "borrado destructivo (DROP TABLE) — §6"),
    (r"\bdrop\s+database\b", "borrado destructivo (DROP DATABASE) — §6"),
    (r"\bgit\s+reset\s+--hard\b", "pérdida de trabajo (git reset --hard) — §6"),
    (r"\bgit\s+push\s+--force\b", "reescritura del remoto (git push --force) — §6"),
    (r"\bformat\s", "formateo de disco (format) — §6"),
    (r"\bdel\s+/f\b", "borrado forzado (del /f) — §6"),
    (r"\bmkfs\b", "formateo de disco (mkfs) — §6"),
)


def _normalizar(comando: str) -> str:
    texto = comando.lower()
    texto = re.sub(r"\s+", " ", texto).strip()
    texto = re.sub(r"(?<![\w-])-fr(?![\w-])", "-rf", texto)
    return texto


def puede_ejecutar(comando: str) -> tuple[bool, str]:
    """Devuelve (permitido, motivo). Lista negra de contención, no sandbox."""
    normal = _normalizar(comando)
    for patron, motivo in _BLOQUEOS:
        if re.search(patron, normal):
            return False, f"regla {motivo}"
    return True, "permitido"


def es_sagrada(ruta: str) -> bool:
    limpia = ruta.replace("\\", "/").lstrip("./").lower()
    return any(limpia == r.lower() for r in RUTAS_SAGRADAS)


def protocolo_no_se() -> str:
    return (
        "🤔 No tengo ese dato en el corpus.\n"
        "No lo invento. ¿Cuál de estas haces?\n"
        "1️⃣ Me lo das tú ahora\n"
        "2️⃣ Lo marco como [SIMULADO] y seguimos\n"
        "3️⃣ Lo busco yo (investigación externa, tarda)\n"
        "✍️ Otra cosa: <escribe tu respuesta>"
    )


def protocolo_error(accion: str) -> str:
    return (
        f"⚠️ No pude completar: {accion}.\n"
        "Reporto el error sin esconderlo. ¿Cómo sigo?\n"
        "1️⃣ Reintentas una vez más\n"
        "2️⃣ Lo saltamos y documento el fallo\n"
        "3️⃣ Paramos y revisas tú\n"
        "✍️ Otra cosa: <escribe tu respuesta>"
    )
