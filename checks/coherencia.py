#!/usr/bin/env python3
"""
coherencia.py -- Cruza las cifras del guion, la narracion y el pautado.

Patron perdedor documentado: el jurado detecta que el video dice una cifra y
el PDF dice otra. Este check normaliza los numeros (miles, decimales, moneda,
porcentaje) y reporta los que aparecen en un entregable y no en el otro.

Solo falla (codigo 1) con cifras significativas: decimales, porcentajes,
montos o valores >= 100. Los numeros pequenos de enumeracion se informan como
menores para no llenar la salida de ruido.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

# Un token numerico con separadores internos, sin capturar el signo.
_TOKEN_RE = re.compile(r"\d[\d.,]*\d|\d")
# Contexto que delata una cifra significativa.
_MONEDA = ("$", "usd", "c$", "eur", "€", "dólares", "dolares", "córdobas", "cordobas")
_RUIDO = re.compile(
    r"car[aá]cter|palabra|segundo|minuto|\bm[aá]x\b|m[aá]ximo|l[ií]mite|duraci[oó]n",
    re.IGNORECASE,
)
_ESTRUCTURAL = re.compile(
    r"\bacto\b|\bpas-v\b|f[oó]rmula|plantilla|guion|storyboard|shotlist|video de"
    r"|timing|\bpts\b|puntaje|rango [oó]ptimo",
    re.IGNORECASE,
)
_HORA = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\b")
_MARCADOR = re.compile(r"\{/?SEC_[A-Z_]+\}", re.IGNORECASE)
# Lo que no es una cifra del pitch: codigos de ODS, ids de reto y el conteo de
# segundos que el guion anota entre parentesis para cada acto.
_CODIGO_ODS = re.compile(r"\bods\s*\d+(?:\s*(?:,|y|/)\s*\bods\s*\d+)*", re.IGNORECASE)
_ID_RETO = re.compile(r"\b[A-ZÁÉÍÓÚÑ]+_\d+\b")
# El reto del comite se cita como "Desafio #03" o "Reto 3": ese digito es un
# identificador, no una cifra del pitch que el jurado vaya a cruzar.
_ID_RETO_CORTO = re.compile(
    r"\b(?:reto|desaf[ií]o|challenge)\s*#?\s*\d{1,3}\b", re.IGNORECASE
)
# Un ano de una fuente (2020, 2023) fecha la evidencia; no es una cifra que el
# video tenga que repetir.
_ANIO = re.compile(r"(?:19|20)\d{2}")
_SEGUNDOS_ACTO = re.compile(r"\(\s*\d{1,3}\s*s\s*\)")
# Una indicacion de tempo ("(80-90 bpm)") vive en la columna de sonido del
# shotlist: es una instruccion de montaje, no una cifra del pitch.
_TEMPO = re.compile(r"\b\d{2,3}\s*(?:-|–|a)\s*\d{2,3}\s*(?:bpm|lpm|ppm)\b", re.IGNORECASE)
# Numeral de lista al inicio de linea y numero de paso entre parentesis: el
# orden de un procedimiento, no una cifra que el jurado vaya a cruzar.
_ENUMERACION = re.compile(r"(?m)^\s*\d{1,2}[.)]\s+")
_PASO = re.compile(r"\(\s*\d{1,2}\s*\)")
# La etiqueta del acto ("A2", "[A3 - 1:00 - 1:35]") lleva un digito que no es
# una cifra del pitch: es el numero de acto.
_ETIQUETA_ACTO = re.compile(r"\bA\d{1,2}\b")
# El nombre del asset (asset_A1_hook_dolor.png) viaja en el shotlist: el digito
# del acto dentro del nombre no es una cifra del pitch.
_NOMBRE_ASSET = re.compile(r"\basset_[A-Za-z0-9_]+(?:\.\w{2,5})?", re.IGNORECASE)

# Un guion se escribe para ser escuchado, asi que sus cifras van con letra
# ("treinta por ciento", "cuarenta motores"). Si solo se miran digitos, una
# narracion correcta reporta cero cifras y la coherencia nunca puede pasar.
_HABLADO = {
    "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
    "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13,
    "catorce": 14, "quince": 15, "dieciseis": 16, "dieciséis": 16,
    "diecisiete": 17, "dieciocho": 18, "diecinueve": 19, "veinte": 20,
    "veintena": 20, "treinta": 30, "cuarenta": 40, "cincuenta": 50,
    "sesenta": 60, "setenta": 70, "ochenta": 80, "noventa": 90,
    "cien": 100, "ciento": 100, "docena": 12, "mil": 1000,
}
_NUMERO_HABLADO = re.compile(
    r"\b(" + "|".join(sorted(_HABLADO, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)
_POR_CIENTO = re.compile(r"\b(\d+)\s+por\s+ciento\b", re.IGNORECASE)
_POR_CIENTO_HABLADO = re.compile(
    r"\b(" + "|".join(sorted(_HABLADO, key=len, reverse=True)) + r")\s+por\s+ciento\b",
    re.IGNORECASE,
)


def _cifras_habladas(texto: str) -> str:
    """Pasa a digitos las cifras dichas con letra, sin tocar el resto del texto."""
    # Primero los porcentajes en digitos ("43 por ciento"): si se convierte
    # "ciento" a 100 antes, la cifra se parte en 43 y 100 y pierde el %.
    texto = _POR_CIENTO.sub(r"\1 %", texto)
    texto = _POR_CIENTO_HABLADO.sub(
        lambda m: " %d %%" % _HABLADO[m.group(1).lower()], texto
    )
    texto = _NUMERO_HABLADO.sub(lambda m: " %d " % _HABLADO[m.group(1).lower()], texto)
    return texto


def _normalizar_token(token: str) -> str:
    """Convierte 1,250 / 1.250 / 1 250 / 1250.00 a una forma canonica."""
    t = token.strip(".,")

    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", t):
        return t.replace(",", "").replace(".", "")

    if "," in t and "." in t:
        # El ultimo separador es el decimal.
        if t.rfind(",") > t.rfind("."):
            return t.replace(".", "").replace(",", ".")
        return t.replace(",", "")

    if "," in t:
        entero, _, decimal = t.partition(",")
        if len(decimal) == 3 and 1 <= len(entero) <= 3:
            return entero + decimal
        return f"{entero}.{decimal}"

    if "." in t:
        entero, _, decimal = t.partition(".")
        if len(decimal) == 3 and 1 <= len(entero) <= 3:
            return entero + decimal
        return f"{entero}.{decimal}"

    return t


def _canonico(valor: str) -> str:
    """Quita ceros decimales sobrantes: 1250.0 -> 1250, 12.50 -> 12.5."""
    if "." in valor:
        entero, _, decimal = valor.partition(".")
        decimal = decimal.rstrip("0")
        return f"{entero}.{decimal}" if decimal else entero
    return valor


def extraer(texto: str) -> dict[str, dict]:
    """Devuelve {numero_canonico: {significativo, moneda, porcentaje, muestras}}."""
    texto = _HORA.sub(" ", texto)
    texto = _MARCADOR.sub(" ", texto)
    texto = _CODIGO_ODS.sub(" ", texto)
    texto = _ID_RETO.sub(" ", texto)
    texto = _ID_RETO_CORTO.sub(" ", texto)
    texto = _SEGUNDOS_ACTO.sub(" ", texto)
    texto = _TEMPO.sub(" ", texto)
    texto = _ENUMERACION.sub("", texto)
    texto = _PASO.sub(" ", texto)
    texto = _ETIQUETA_ACTO.sub(" ", texto)
    texto = _NOMBRE_ASSET.sub(" ", texto)
    texto = _cifras_habladas(texto)
    encontrados: dict[str, dict] = {}
    for match in _TOKEN_RE.finditer(texto):
        token = match.group(0)
        if not re.search(r"\d", token):
            continue
        valor = _canonico(_normalizar_token(token))
        antes = texto[max(0, match.start() - 12):match.start()].lower()
        despues = texto[match.end():match.end() + 12].lower()
        moneda = any(simbolo in antes for simbolo in _MONEDA)
        porcentaje = despues.lstrip().startswith("%")
        if _ANIO.fullmatch(valor) and not moneda and not porcentaje:
            continue
        try:
            numero = float(valor)
        except ValueError:
            continue
        significativo = moneda or porcentaje or "." in valor or numero >= 100
        entrada = encontrados.setdefault(valor, {
            "significativo": False,
            "moneda": False,
            "porcentaje": False,
            "muestras": 0,
        })
        entrada["significativo"] = entrada["significativo"] or significativo
        entrada["moneda"] = entrada["moneda"] or moneda
        entrada["porcentaje"] = entrada["porcentaje"] or porcentaje
        entrada["muestras"] += 1
    return encontrados


def _limpiar_lineas(texto: str) -> str:
    lineas = []
    for linea in texto.splitlines():
        # Una linea tecnica (limites, actos, duracion) no es una cifra del pitch.
        if (_RUIDO.search(linea) or _ESTRUCTURAL.search(linea)) and not re.search(r"\d\.\d", linea):
            continue
        lineas.append(linea)
    return "\n".join(lineas)


def desde_texto(texto: str) -> dict[str, dict]:
    return extraer(_limpiar_lineas(texto))


def desde_docx(ruta: pathlib.Path) -> dict[str, dict]:
    import docx  # import local: el check no debe romper si falta la dependencia

    doc = docx.Document(str(ruta))
    partes = [p.text for p in doc.paragraphs]
    for tabla in doc.tables:
        for fila in tabla.rows:
            partes.extend(celda.text for celda in fila.cells)
    return desde_texto("\n".join(partes))


def desde_archivo(ruta: pathlib.Path) -> dict[str, dict]:
    if ruta.suffix.lower() == ".docx":
        return desde_docx(ruta)
    return desde_texto(ruta.read_text(encoding="utf-8", errors="replace"))


def _cifras_de_claims(ruta: pathlib.Path | None = None) -> set[str]:
    """Cifras citadas en research/claims.json: tienen fuente, no son invención.

    El video puede sostener una cifra y el PDF sostener tres; eso no es la
    contradicción que el jurado castiga. Solo se persigue el número que ningún
    claim respalda.
    """
    ruta = ruta or pathlib.Path("research/claims.json")
    if not ruta.exists():
        return set()
    try:
        claims = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    cifras: set[str] = set()
    for claim in claims if isinstance(claims, list) else []:
        if isinstance(claim, dict):
            cifras |= set(desde_texto(str(claim.get("stat") or "")))
    return cifras


def _cifras_de_presupuesto(ruta: pathlib.Path | None = None) -> set[str]:
    """Cifras de budget/budget.json: las partidas y su total, con precio y URL.

    El pautado declara el costo de implementación y el guion de 120 s no lo dice:
    eso es reparto de espacio, no una cifra inventada.
    """
    ruta = ruta or pathlib.Path("budget/budget.json")
    if not ruta.exists():
        return set()
    try:
        partidas = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    cifras: set[str] = set()
    total = 0.0
    for partida in partidas if isinstance(partidas, list) else []:
        if not isinstance(partida, dict):
            continue
        costo = partida.get("unit_cost_usd", partida.get("unit_cost_nio", partida.get("unit_cost")))
        try:
            unidades = float(partida.get("units") or 1)
            costo = float(costo)
        except (TypeError, ValueError):
            continue
        total += unidades * costo
        cifras |= set(desde_texto(str(costo)))
        cifras |= set(desde_texto(f"{unidades:g}"))
    if total:
        cifras |= set(desde_texto(str(round(total))))
    return cifras


def comparar(fuentes: dict[str, dict[str, dict]], ignorar: set[str] | None = None) -> list[dict]:
    ignorar = (ignorar or set()) | _cifras_de_claims() | _cifras_de_presupuesto()
    nombres = list(fuentes)
    if len(nombres) < 2:
        return []
    union: dict[str, set[str]] = {}
    for nombre, numeros in fuentes.items():
        for valor in numeros:
            union.setdefault(valor, set()).add(nombre)

    hallazgos: list[dict] = []
    for valor, presentes in sorted(union.items(), key=lambda kv: float(kv[0])):
        if valor in ignorar or len(presentes) == len(nombres):
            continue
        datos = next(fuentes[n][valor] for n in presentes)
        faltan = [n for n in nombres if n not in presentes]
        gravedad = "importante" if datos["significativo"] else "menor"
        detalle = []
        if datos["moneda"]:
            detalle.append("moneda")
        if datos["porcentaje"]:
            detalle.append("porcentaje")
        sufijo = f" ({', '.join(detalle)})" if detalle else ""
        hallazgos.append({
            "gravedad": gravedad,
            "que": f"Cifra {valor}{sufijo} presente en {', '.join(sorted(presentes))} y ausente en {', '.join(faltan)}",
            "hacer": "Unifica la cifra en los tres entregables o retirala del que la invento",
            "numero": valor,
        })
    return hallazgos


SIMULADO = "[SIMULADO]"


def _json(ruta: pathlib.Path) -> dict:
    try:
        return json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}


def _cadenas(dato, salida: list[str]) -> list[str]:
    if isinstance(dato, dict):
        for valor in dato.values():
            _cadenas(valor, salida)
    elif isinstance(dato, list):
        for valor in dato:
            _cadenas(valor, salida)
    elif isinstance(dato, str) and SIMULADO not in dato:
        salida.append(dato)
    return salida


def revisar_mock(mock: dict, brief: dict) -> tuple[dict[str, dict], list[dict]]:
    """Cruza site/mock_data.json con brief.json: nombre y cifras.

    Lo marcado [SIMULADO] no se juzga: es marcador, no dato. Lo que no lleva la
    marca tiene que existir en el brief o en los demas entregables.
    """
    hallazgos: list[dict] = []
    if not mock:
        return {}, hallazgos
    nombre = (mock.get("proyecto") or {}).get("nombre") or ""
    esperado = brief.get("project_name") or ""
    if nombre and esperado and nombre != esperado:
        hallazgos.append({
            "gravedad": "importante",
            "que": f"la maqueta usa el nombre '{nombre}' y brief.json declara '{esperado}'",
            "hacer": "regenera con gen_site.py: el nombre se lee de brief.json, no se escribe a mano",
        })
    datos = " ".join(_cadenas(mock, []))
    return (desde_texto(datos) if datos else {}), hallazgos


_LOREM = re.compile(r"\blorem\b|\bipsum\b|dolor sit amet", re.IGNORECASE)
_NIVEL_UTILERIA = "utileria"
# "1 250 kits" es un solo numero con separador de miles por espacio.
_MILES_ESPACIO = re.compile(r"(?<=\d)\s(?=\d{3}(?!\d))")


def _con_nivel(dato, salida: list[dict]) -> list[dict]:
    """Recolecta los dicts de la maqueta que declaran `nivel` (claim|utileria|hueco)."""
    if isinstance(dato, dict):
        if isinstance(dato.get("nivel"), str):
            salida.append(dato)
        for valor in dato.values():
            _con_nivel(valor, salida)
    elif isinstance(dato, list):
        for valor in dato:
            _con_nivel(valor, salida)
    return salida


def cifras_de_utileria(mock: dict) -> set[str]:
    """Cifras marcadas `nivel: utileria`: ilustran el mecanismo, no prueban impacto.

    Linea roja de 6.2.1: una cifra de utileria jamas se locuta ni se escribe en el
    pautado. Se devuelven canonizadas para cruzarlas con los entregables.
    """
    cifras: set[str] = set()
    for item in _con_nivel(mock, []):
        if str(item.get("nivel")).strip().lower() != _NIVEL_UTILERIA:
            continue
        for clave in ("valor", "value", "cifra", "dato"):
            if clave in item:
                texto = _MILES_ESPACIO.sub("", str(item[clave]))
                cifras |= set(extraer(texto))
    return cifras


def utileria_en_entregables(mock: dict, fuentes: dict[str, dict]) -> list[dict]:
    """Una cifra de utileria que aparece en guion, narracion o pautado es un hallazgo."""
    cifras = cifras_de_utileria(mock)
    if not cifras:
        return []
    entregables = {n: fuentes[n] for n in ("guion", "narracion", "pautado") if n in fuentes}
    hallazgos: list[dict] = []
    for valor in sorted(cifras):
        presentes = [n for n, numeros in entregables.items() if valor in numeros]
        if not presentes:
            continue
        hallazgos.append({
            "gravedad": "importante",
            "que": f"la cifra de utileria {valor} (site/mock_data.json) aparece en "
                   f"{', '.join(sorted(presentes))}",
            "hacer": "una cifra de utileria solo ilustra el mecanismo: no se locuta ni se "
                     "escribe. Usa un claim con fuente (6.2.1)",
            "numero": valor,
        })
    return hallazgos


def mock_creible(mock: dict) -> list[dict]:
    """Datos creibles (6.2): sin lorem, sin KPI en cero y con la suma que cuadra."""
    hallazgos: list[dict] = []
    if _LOREM.search(" ".join(_cadenas(mock, []))):
        hallazgos.append({
            "gravedad": "importante",
            "que": "la maqueta trae texto de relleno (lorem ipsum): el jurado ve una plantilla",
            "hacer": "puebla site/mock_data.json con datos sembrados verosimiles (6.2)",
        })
    for item in _con_nivel(mock, []):
        valor = item.get("valor", item.get("value"))
        if valor in (None, "", "-", "0", 0):
            hallazgos.append({
                "gravedad": "importante",
                "que": f"KPI sin dato: la maqueta muestra {valor!r} en vez de una cifra (6.2)",
                "hacer": "siembra un valor verosimil o marca el hueco como [FALTA: <dato>]",
            })
            continue
        suma = item.get("suma_de")
        if isinstance(suma, list) and suma:
            try:
                total = sum(float(x) for x in suma)
                if abs(float(valor) - total) > 0.5:
                    hallazgos.append({
                        "gravedad": "importante",
                        "que": f"el KPI {valor} no cuadra con la suma de su tabla ({total:g}) (6.2)",
                        "hacer": "un KPI que es la suma de la tabla debe cuadrar; "
                                 "un utileria que no cuadra es peor que un cero",
                    })
            except (TypeError, ValueError):
                pass
    return hallazgos


# --- Cruces presupuesto <-> BOM <-> ficha 3D <-> claims (Task 2.3) ---

# Solo las partidas de material deben existir en el BOM; servicios y salarios no.
_CATEGORIAS_MATERIAL = {"material", "hardware", "componente", "electronica",
                        "electricidad", "carcasa", "herraje", "insumo", "sensor"}


def _costo_partida(p):
    for k in ("unit_cost_usd", "unit_cost_nio", "unit_cost", "precio_unitario"):
        v = p.get(k)
        if v is None:
            continue
        try:
            return float(v)
        except (TypeError, ValueError):
            continue
    return None


def _tasa_bcn():
    """Tasa cordoba/dolar declarada en brief.json; 0 si no se puede leer."""
    try:
        brief = json.loads(pathlib.Path("brief.json").read_text(encoding="utf-8"))
        return float(brief.get("exchange_rate_bcn") or 0)
    except (OSError, ValueError, TypeError):
        return 0.0


def costos_declarados(texto, partidas):
    """Cifra monetaria grande en el texto que no cuadra con el presupuesto verificado.

    Una cifra dicha en el guion/pautado tiene que salir de partidas verificadas
    (fuente+evidencia). Si no hay ninguna que la respalde, es un hallazgo, no un adorno.
    """
    partidas = [p for p in partidas if isinstance(p, dict)] if isinstance(partidas, list) else []
    tasa = _tasa_bcn()
    subtotales_usd, subtotales_nio = [], []
    total_usd = total_nio = 0.0
    for p in partidas:
        if p.get("verificado") is not True:
            continue
        usd = _costo_partida(p)
        nio = p.get("unit_cost_nio")
        if nio in (None, ""):
            nio = round(usd * tasa, 2) if usd is not None and tasa else None
        try:
            unidades = float(p.get("units") or 1)
        except (TypeError, ValueError):
            unidades = 1.0
        if usd is not None:
            sub = round(unidades * usd, 2)
            subtotales_usd.append(sub)
            total_usd += sub
        if nio is not None:
            sub = round(unidades * float(nio), 2)
            subtotales_nio.append(sub)
            total_nio += sub
    total_usd = round(total_usd, 2)
    total_nio = round(total_nio, 2)
    en_nio = bool(re.search(r"C\s*\$|c[oó]rdobas?", texto, re.IGNORECASE))
    if en_nio and total_nio == 0 and total_usd > 0:
        en_nio = False
    total = total_nio if en_nio else total_usd
    subtotales = subtotales_nio if en_nio else subtotales_usd
    simbolo = "C$" if en_nio else "$"
    hallazgos = []
    for valor, datos in extraer(texto).items():
        if not datos.get("moneda"):
            continue
        try:
            v = float(valor)
        except ValueError:
            continue
        if v < 1000 or "PENDIENTE_VERIFICACION" in texto:
            continue
        if total == 0:
            hallazgos.append({
                "gravedad": "importante",
                "que": f"el texto declara {simbolo}{v:,.0f} y no hay partidas verificadas que lo respalden",
                "hacer": "verifica el presupuesto (fuente+evidencia) o retira la cifra del texto",
                "numero": valor,
            })
            continue
        if abs(v - total) <= 0.5 or any(abs(v - s) <= 0.5 for s in subtotales):
            continue
        hallazgos.append({
            "gravedad": "importante",
            "que": f"el texto declara {simbolo}{v:,.0f} y el presupuesto verificado suma {simbolo}{total:,.0f}",
            "hacer": "unifica la cifra con el presupuesto verificado",
            "numero": valor,
        })
    return hallazgos


def materiales_en_bom(partidas, bom):
    """Partida de material que no existe en el BOM del proyecto (budget/bom.csv)."""
    if not bom:
        return []
    nombres = set()
    for clave, valor in bom.items():
        nombres.add(str(clave).strip().lower())
        if isinstance(valor, dict) and valor.get("nombre"):
            nombres.add(str(valor["nombre"]).strip().lower())
    hallazgos = []
    for p in partidas if isinstance(partidas, list) else []:
        if not isinstance(p, dict):
            continue
        tipo = str(p.get("tipo") or p.get("category") or "").strip().lower()
        if tipo not in _CATEGORIAS_MATERIAL:
            continue
        ident = str(p.get("asset_id") or p.get("bom_ref") or p.get("element") or "").strip().lower()
        if ident and ident not in nombres:
            hallazgos.append({
                "gravedad": "importante",
                "que": f"la partida '{p.get('element')}' ({tipo}) no existe en budget/bom.csv",
                "hacer": "agrega el material al BOM o corrige el nombre de la partida",
            })
    return hallazgos


def material_coincide_ficha(partidas, ficha):
    """El material de una partida debe coincidir con la ficha 3D del mismo asset."""
    if not ficha:
        return []
    norm = {str(k).strip().lower(): v for k, v in ficha.items() if isinstance(v, dict)}
    por_nombre = {}
    for v in norm.values():
        if v.get("nombre"):
            por_nombre[str(v["nombre"]).strip().lower()] = v
    hallazgos = []
    for p in partidas if isinstance(partidas, list) else []:
        if not isinstance(p, dict):
            continue
        material_p = str(p.get("material") or "").strip().lower()
        if not material_p:
            continue
        fichado = None
        for k in (str(p.get("asset_id") or "").strip().lower(),
                  str(p.get("element") or "").strip().lower()):
            if k and k in norm:
                fichado = norm[k]
                break
            if k and k in por_nombre:
                fichado = por_nombre[k]
                break
        if not fichado:
            continue
        material_f = str(fichado.get("material") or "").strip().lower()
        if material_f and material_f != material_p:
            hallazgos.append({
                "gravedad": "importante",
                "que": f"la partida '{p.get('element')}' usa '{p.get('material')}' y la ficha 3D '{material_f}'",
                "hacer": "alinea el material de la partida con la ficha 3D",
            })
    return hallazgos


def _tabla_materiales(texto):
    """Materiales declarados en la tabla markdown de una ficha 3D."""
    materiales = []
    columna = None
    for linea in texto.splitlines():
        celda = linea.strip()
        if not celda.startswith("|"):
            columna = None if celda else columna
            continue
        celdas = [c.strip() for c in celda.strip("|").split("|")]
        if columna is None:
            for i, c in enumerate(celdas):
                if "material" in c.lower():
                    columna = i
                    break
            continue
        if columna < len(celdas) and celdas[columna] and not set(celdas[columna]) <= set("-: "):
            materiales.append(celdas[columna])
    return materiales


def materiales_ficha_3d(partidas, dir_blender=None, dir_shots=None, bom=None):
    """El material de una partida debe coincidir con la ficha 3D de su toma.

    El cruce es por `asset_id`, con las partidas del presupuesto y las filas de
    `budget/bom.csv`. Sin llave no se compara nada: se avisa, para no aprobar en
    falso ni cruzar todas las fichas contra todas las partidas.
    """
    dir_blender = pathlib.Path(dir_blender or "blender")
    dir_shots = pathlib.Path(dir_shots or "shots")
    if not dir_blender.exists():
        return []
    filas = []
    for p in partidas if isinstance(partidas, list) else []:
        if not isinstance(p, dict):
            continue
        material = str(p.get("material") or "").strip()
        if not material:
            continue
        filas.append({
            "etiqueta": str(p.get("element") or p.get("nombre") or "partida"),
            "asset_id": str(p.get("asset_id") or "").strip().lower(),
            "material": material,
        })
    for clave, fila in (bom or {}).items():
        if not isinstance(fila, dict):
            continue
        material = str(fila.get("material") or "").strip()
        if not material:
            continue
        filas.append({
            "etiqueta": str(fila.get("nombre") or clave),
            "asset_id": str(fila.get("asset_id") or clave).strip().lower(),
            "material": material,
        })
    hallazgos = []
    for ficha in sorted(dir_blender.glob("ficha_*.md")):
        try:
            texto = ficha.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        materiales = _tabla_materiales(texto)
        if not materiales:
            continue
        shot_id = ficha.stem[len("ficha_"):]
        asset_id = ""
        ruta_shot = dir_shots / f"{shot_id}.yaml"
        if ruta_shot.exists():
            try:
                import yaml
                datos = yaml.safe_load(ruta_shot.read_text(encoding="utf-8")) or {}
                if isinstance(datos, dict):
                    asset_id = str(datos.get("asset_id") or "").strip().lower()
            except Exception:
                asset_id = ""
        if not asset_id:
            m = re.search(r"asset_id\s*[:=]\s*(\S+)", texto)
            if m:
                asset_id = m.group(1).strip().lower()
        limpios = [m.strip().lower() for m in materiales if m.strip()]
        if not asset_id:
            hallazgos.append({
                "gravedad": "menor",
                "que": f"la ficha 3D de {shot_id} declara materiales pero no hay "
                       f"asset_id en la ficha ni en shots/{shot_id}.yaml: no se puede "
                       f"cruzar con el presupuesto",
                "hacer": f"declara asset_id en blender/{ficha.name} o en shots/{shot_id}.yaml",
            })
            continue
        candidatas = [f for f in filas if f["asset_id"] == asset_id]
        if not candidatas:
            hallazgos.append({
                "gravedad": "menor",
                "que": f"no hay partida ni fila de budget/bom.csv con material para "
                       f"'{asset_id}' (ficha 3D de {shot_id})",
                "hacer": "agrega la pieza con su material a budget/bom.csv",
            })
            continue
        for f in candidatas:
            material_p = f["material"].lower()
            if any(material_p in m or m in material_p for m in limpios):
                continue
            hallazgos.append({
                "gravedad": "importante",
                "que": f"la partida '{f['etiqueta']}' usa '{f['material']}' y la "
                       f"ficha 3D de {shot_id} declara {', '.join(limpios)}",
                "hacer": "alinea el material de la partida con la ficha 3D",
            })
    return hallazgos


def claims_sin_url(claims):
    """Cada claim con stat debe traer su URL de respaldo vigente."""
    hallazgos = []
    for c in claims if isinstance(claims, list) else []:
        if not isinstance(c, dict):
            continue
        stat = str(c.get("stat") or "").strip()
        if not stat:
            continue
        url = str(c.get("url") or "").strip()
        if not (url.startswith("http://") or url.startswith("https://")):
            hallazgos.append({
                "gravedad": "menor",
                "que": f"el claim '{stat[:60]}' no tiene URL de respaldo vigente",
                "hacer": "agrega la URL de la fuente en research/claims.json",
            })
    return hallazgos


def _json_list(ruta: pathlib.Path):
    try:
        dato = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    return dato if isinstance(dato, list) else []


def _bom_csv(ruta: pathlib.Path):
    import csv
    if not ruta.exists():
        return {}
    try:
        with ruta.open(newline="", encoding="utf-8") as f:
            return {(row.get("asset_id") or f"fila{i}"): row
                    for i, row in enumerate(csv.DictReader(f))}
    except OSError:
        return {}


def _recorrido_shots() -> list[dict] | None:
    """Shots de shots/recorrido_ui.yaml, o None si no hay recorrido."""
    ruta = pathlib.Path("shots/recorrido_ui.yaml")
    if not ruta.exists():
        return None
    try:
        import yaml  # dependencia ya usada por build_shotlist
        data = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    except Exception:
        return None
    shots = data.get("shots") if isinstance(data, dict) else data
    return [s for s in (shots or []) if isinstance(s, dict)]


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    rutas = {
        "guion": pathlib.Path("script/script.md"),
        "narracion": pathlib.Path("script/narration.txt"),
        "pautado": pathlib.Path("docs/pautado_draft.docx"),
    }
    ignorar: set[str] = set()
    for arg in argv:
        if arg.startswith("--ignorar="):
            ignorar = {_canonico(_normalizar_token(x)) for x in arg.split("=", 1)[1].split(",") if x.strip()}

    fuentes: dict[str, dict] = {}
    for nombre, ruta in rutas.items():
        if not ruta.exists():
            print(f"  PENDIENTE: {nombre} no existe ({ruta}).")
            continue
        fuentes[nombre] = desde_archivo(ruta)
        print(f"  {nombre}: {len(fuentes[nombre])} cifras distintas en {ruta}")

    if len(fuentes) < 2:
        print("  PENDIENTE: hacen falta al menos dos entregables para cruzar cifras.")
        return 1
    if "pautado" not in fuentes:
        print("  PENDIENTE: sin pautado no se puede cerrar la coherencia antes de SIRLI.")
        return 1

    datos_mock = _json(pathlib.Path("site/mock_data.json"))
    cifras_mock, hallazgos_mock = revisar_mock(datos_mock, _json(pathlib.Path("brief.json")))
    if cifras_mock:
        fuentes["mock"] = cifras_mock
        print(f"  mock: {len(cifras_mock)} cifras distintas en site/mock_data.json")

    hallazgos_mock += utileria_en_entregables(datos_mock, fuentes)
    hallazgos_mock += mock_creible(datos_mock)
    hallazgos = hallazgos_mock + comparar(fuentes, ignorar)

    partidas = _json_list(pathlib.Path("budget/budget.json"))
    if partidas:
        bom = _bom_csv(pathlib.Path("budget/bom.csv"))
        ficha = _json(pathlib.Path("design/ficha_3d.json"))
        hallazgos += materiales_en_bom(partidas, bom)
        hallazgos += material_coincide_ficha(partidas, ficha)
        hallazgos += materiales_ficha_3d(partidas, bom=bom)
        for nombre in ("guion", "narracion"):
            ruta = rutas.get(nombre)
            if ruta and ruta.exists() and ruta.suffix.lower() != ".docx":
                hallazgos += costos_declarados(
                    ruta.read_text(encoding="utf-8", errors="replace"), partidas)
    hallazgos += claims_sin_url(_json_list(pathlib.Path("research/claims.json")))

    from cruces_faltantes import tipos_coherentes
    hallazgos += tipos_coherentes(_json(pathlib.Path("brief.json")), _recorrido_shots())

    if not hallazgos:
        print("  OK: las cifras coinciden entre los entregables comparados.")
        return 0

    criticos = [h for h in hallazgos if h["gravedad"] == "importante"]
    for h in hallazgos:
        icono = "!" if h["gravedad"] == "importante" else "."
        print(f"  [{icono}] {h['que']}")
        print(f"      -> {h['hacer']}")
    print(f"\n  {len(criticos)} discrepancias significativas de {len(hallazgos)} totales.")
    return 1 if criticos else 0


if __name__ == "__main__":
    raise SystemExit(main())
