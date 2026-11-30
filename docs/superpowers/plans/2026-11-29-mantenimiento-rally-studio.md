# Plan de implementación — Ingeniero de Mantenimiento de Rally Studio

> **Para agentes ejecutores:** SUB-SKILL REQUERIDA: `superpowers:subagent-driven-development` (recomendado) o `superpowers:executing-plans`. Pasos con checkbox (`- [ ]`).

**Meta:** convertir el mega prompt de mantenimiento en capacidades reales del repo: auditoría proactiva reproducible, cola LLM con prioridades y observabilidad, guardas de máquina, empaquetado por capas, protocolo de comunicación con el dueño y límites éticos de ejecución.

**Arquitectura:** cada capacidad nueva vive en un script de `scripts/` con su test en `tests/test_<nombre>.py`, se invoca desde un único punto de entrada (`python arsenal.py <comando>` o `scripts/<script>.py`), y escribe su estado en un directorio aislado (`audit/`) que **no** entra al grafo ni al flujo de trabajo. Nada se toca del motor (`rally_service.py`, `dashboard/app.js`, `dashboard/index.html`) sin permiso: solo se **agregan** módulos y se **leen** sus APIs públicas.

**Stack:** Python 3.13, pytest, SQLite (`store_base.py`), PowerShell (arranque), ffmpeg/ffprobe, cloudflared, DeepSeek API.

**Spec:** `docs/AGENT_PROMPT.md` (Tarea 0.1) — el mega prompt de mantenimiento, secciones §1–§7. El plan lo cita por sección.

---

## Estado de partida verificado (2026-11-29)

| Comprobación | Resultado real | Lectura |
|---|---|---|
| `python smoke.py` | **6/6 PASA** | base sana |
| `python -m pytest tests --co -q` | **999 tests recogidos** | cumple "999+" |
| `python arsenal.py check-todo` | producto/identidad/frontera/diseño **PASA**; validadores/duración/coherencia/campo **REVISAR** | correcto en repo vacío: no hay brief ni pautado todavía |
| `scripts/gpu_lock.py`, `scripts/heavy_guard.py`, `scripts/render_watch.py` | existen | guardas parciales ya hay |
| `audit/` | **no existe** | falta zona aislada de snapshots, bloqueos y log LLM |
| `docs/incidentes/` | **no existe** | falta bitácora de emergencias |
| `docs/bitacora_fases.md` | existe | destino de hallazgos |
| Log de llamadas LLM / contador global de rate limit | **no existe** (solo `rally_service.py` menciona rate limit) | Fase 2 parte de cero |
| `install_extension.py`, PyInstaller, instaladores | **no existe** | Fase 4 parte de cero |
| `skills/` | 18 carpetas | arriba del "16 oficios" del prompt |

**Consecuencia:** el plan no reescribe lo que ya pasa (smoke, frontera, identidad); construye los huecos: `audit/`, cola LLM, empaquetado, rondas de auditoría guionadas, límites éticos.

---

## Restricciones globales

- Python 3.13, `pytest`, español en mensajes de commit (Conventional Commits: `feat:`, `fix:`, `test:`, `docs:`, `chore:`).
- Un commit = un cambio lógico. Un fix de bug = test que falla sin el fix.
- No tocar sin consulta: `brand/tokens.css`, `scripts/verificar_frontera.py`, `skills/orquestador/SKILL.md`, `AGENTS.md`, `arsenal.lock.yaml`.
- `brief.json` vacío es válido. Prohibido sembrar datos de proyecto; tests usan `[SIMULADO]` o fixtures temporales.
- Video ≤ 120 s medido con ffprobe, nunca estimado.
- Un proceso GPU a la vez (`scripts/gpu_lock.py`).
- `audit/` nunca indexado (`.graphifyignore`), nunca leído por el flujo activo.
- Cada script nuevo: `python -m pytest tests/test_<x>.py -q` verde + entrada en `docs/bitacora_fases.md`.
- Todo lo visible al dueño: lenguaje humano, sin tecnicismos, máximo 3 opciones + "otra cosa".

## Focos de revisión (lo que el prompt implica pero ningún test cubre hoy)

1. **Repo vacío vs. repo lleno.** Todo script nuevo debe comportarse igual con `brief.json` vacío; si asume datos, revienta el primer arranque de un usuario nuevo. → test en cada tarea de Fase 1–3.
2. **Snapshot contaminando el flujo.** Un brief archivado en `audit/pivots/` reaparece si `gen_indice.py` o graphify lo indexan. → test que verifica que `audit/` está en `.graphifyignore` y fuera del índice.
3. **Cola que hambrea P2/P3.** Contador global mal incrementado deja P0 monopolizando la API. → test de "aging": un P3 lleva N llamadas esperando y sube.
4. **Guardas que matan el proceso equivocado.** `heavy_guard`/`gpu_lock` limpiando PID reutilizado por el SO. → test con PID falso antes de matar.
5. **Instalador que se lleva el CORE por delante.** Fallo de extensión debe ser no-op. → test de instalación fallida simulada.
6. **`arsenal.py check-todo` en rojo durante un rally en curso.** Las rondas de auditoría deben distinguir "rojo por repo vacío (normal)" de "rojo por regresión". → test de clasificación.
7. **Lista negra de comandos incompleta.** `limites.py` es contención, no sandbox: una variante (`rm  -fr`, `Remove-Item -Recurse -Force`) no debe escapar. → test de normalización.

---

# Fase 0 — Verdad operativa y arranque

### Tarea 0.1: Guardar el mega prompt como spec versionado

**Archivos:**
- Crear: `docs/AGENT_PROMPT.md`
- Modificar: `docs/bitacora_fases.md` (una entrada)

**Interfaces:**
- Produce: secciones citables `§1`…`§7` que el resto del plan referencia.

- [ ] **Paso 1:** Guardar el texto íntegro del mega prompt en `docs/AGENT_PROMPT.md`, sin editar contenido. (No en la raíz: `AGENTS.md` ya ocupa ese nombre y la capa (b) tiene precedencia.)
- [ ] **Paso 2:** Añadir al inicio una nota de 3 líneas: fecha, origen, y "este documento manda sobre el código; se actualiza solo vía §4".
- [ ] **Paso 3 (check):** `Select-String -Path docs\AGENT_PROMPT.md -Pattern "^## 📋 SECCIÓN" | Measure-Object` → **7**.
- [ ] **Paso 4:** Registrar en `docs/bitacora_fases.md`.
- [ ] **Paso 5:** `git add docs/AGENT_PROMPT.md docs/bitacora_fases.md` y commit `docs: guardar mega prompt de mantenimiento como spec`.

### Tarea 0.2: Zona aislada `audit/`

**Archivos:**
- Crear: `audit/.gitkeep`, `audit/README.md` (3 líneas: qué va aquí y qué nunca), `docs/incidentes/.gitkeep`
- Modificar: `.graphifyignore`

**Interfaces:**
- Produce: rutas canónicas `audit/pivots/`, `audit/llm_calls.jsonl`, `audit/bloqueos.json`, `audit/hallazgos/`, usadas por todas las fases.

- [ ] **Paso 1 (test primero):** `tests/test_audit_aislado.py::test_audit_fuera_del_grafo` — leer `.graphifyignore`, afirmar que contiene una línea que casa `audit/`.
- [ ] **Paso 2:** `python -m pytest tests/test_audit_aislado.py -q` → FAIL.
- [ ] **Paso 3:** Añadir `audit/` a `.graphifyignore`; crear los directorios.
- [ ] **Paso 4:** `python -m pytest tests/test_audit_aislado.py -q` → PASS.
- [ ] **Paso 5:** Commit `chore: aislar audit/ del grafo y crear docs/incidentes/`.

### Tarea 0.3: `scripts/salud.py` — checklist de activación en un comando

**Archivos:**
- Crear: `scripts/salud.py`, `tests/test_salud.py`
- Modificar: `arsenal.py` (subcomando `salud`)

**Interfaces:**
- Produce: `salud.recolectar() -> dict` con claves `smoke`, `tests`, `check_todo`, `git_limpio`, `p0_abiertos`; `salud.estado(dict) -> "OK"|"CON_ADVERTENCIAS"|"CRITICO"`; `salud.mensaje_activacion(estado) -> str`.
- Consume: `smoke.py`, `arsenal.py check-todo` (vía subprocess, timeout 180 s).

- [ ] **Paso 1 (test):** `test_clasifica_revisar_por_repo_vacio` — con `brief.json` vacío y `check_todo` en REVISAR, `estado()` devuelve `"CON_ADVERTENCIAS"`, nunca `"CRITICO"`.
- [ ] **Paso 2 (test):** `test_clasifica_critico_si_smoke_falla` — `smoke` 5/6 → `"CRITICO"`.
- [ ] **Paso 3:** Ejecutar → FAIL (módulo no existe).
- [ ] **Paso 4:** Implementar `salud.py` (solo lectura, sin efectos secundarios) y engancharlo en `arsenal.py` como hermano de `check-todo`.
- [ ] **Paso 5:** `python scripts/salud.py` → imprime estado y checklist con marcas ✅/❌, exit 0 salvo CRITICO.
- [ ] **Paso 6 (test):** `test_mensaje_activacion_formato` — `python scripts/salud.py --inicio` imprime el bloque `👋 Hola. Soy el Ingeniero de Mantenimiento de Rally Studio.`, la línea `✅ Estado del sistema:`, las 4 opciones rápidas numeradas 1️⃣–4️⃣ y la línea `✍️ Otra cosa:`. Sin `--inicio`, imprime el checklist técnico.
- [ ] **Paso 7:** Implementar `--inicio` como rama de `__main__`; el veredicto sale de `estado`, nunca hardcodeado.
- [ ] **Paso 8:** Commit `feat: checklist de activacion en un comando (salud.py)`.

### Tarea 0.4: Límites éticos y protocolo de error

**Archivos:**
- Crear: `scripts/limites.py`, `tests/test_limites.py`

**Interfaces:**
- Produce: `limites.puede_ejecutar(comando: str) -> tuple[bool, str]` (permitido, motivo). Deniega: `rm -rf`/`rm -fr`, `Remove-Item -Recurse`, `DROP TABLE`, `DROP DATABASE`, `git reset --hard`, `git push --force`, `format `, `del /f`, `mkfs`. Denegar exige confirmación explícita; no hay bypass silencioso.
- Produce: `limites.protocolo_no_se() -> str` y `limites.protocolo_error(accion: str) -> str` — devuelven el texto exacto de §6.
- Produce: `limites.RUTAS_SAGRADAS` = `brand/tokens.css`, `scripts/verificar_frontera.py`, `skills/orquestador/SKILL.md`, `AGENTS.md`, `arsenal.lock.yaml`; `limites.es_sagrada(ruta: str) -> bool`.

- [ ] **Paso 1 (test):** `test_rechaza_comando_destructivo` — `rm -rf /` → `(False, ...)`, y el motivo nombra la regla.
- [ ] **Paso 2 (test):** `test_rechaza_variantes_obvias` — `rm   -fr ./x`, `Remove-Item -Recurse -Force x`, `git reset  --hard HEAD~3` → denegados (normalización de espacios y guiones).
- [ ] **Paso 3 (test):** `test_permite_comando_seguro` — `pytest tests/`, `python smoke.py`, `git status`, `git commit -m "x"` → permitidos.
- [ ] **Paso 4 (test):** `test_rutas_sagradas` — `es_sagrada("brand/tokens.css")` → `True`; `es_sagrada("brand/palette.json")` → `False`.
- [ ] **Paso 5 (test):** `test_protocolo_no_se_tiene_opciones` — el texto contiene 1️⃣, 2️⃣, 3️⃣ y `✍️ Otra cosa:`.
- [ ] **Paso 6:** Implementar con comparación sobre el comando normalizado (minúsculas, espacios colapsados, `-fr` → `-rf`). Es lista negra de contención, **no** sandbox: decirlo en el docstring.
- [ ] **Paso 7:** Commit `feat: limites eticos de ejecucion y protocolos no-se/me-equivoque`.

---

# Fase 1 — Contaminación cero y pivote limpio

### Tarea 1.1: Test de contaminación

**Archivos:**
- Crear: `scripts/contaminacion.py`, `tests/test_contaminacion.py`
- Leer: `brief.json`, `plantillas/`, `design/`, `research/`

**Interfaces:**
- Produce: `contaminacion.escanear(root) -> list[dict]` con `{archivo, linea, patron, evidencia}`.

- [ ] **Paso 1 (test):** patrones obligatorios — montos `\$\s?\d{1,3}(,\d{3})+(\.\d{2})?`, `sk-[A-Za-z0-9]{16,}`, `AKIA[0-9A-Z]{16}`, `ghp_[A-Za-z0-9]{20,}`, y nombre propio fuera de lista blanca en archivos base.
- [ ] **Paso 2:** Correr → FAIL (el módulo no existe).
- [ ] **Paso 3:** Implementar escáner + lista blanca `tests/fixtures/lista_blanca.txt` (`[SIMULADO]`, marcas del equipo, rutas de ejemplo).
- [ ] **Paso 4 (test):** `test_archivo_base_limpio_no_reporta` — fixture sana → lista vacía. `test_monto_hardcodeado_reporta` — fixture con `$4,500.00` → un hallazgo.
- [ ] **Paso 5:** Correr → PASS; todo hallazgo real restante se reporta en `docs/bitacora_fases.md`, **no** se "arregla" en el mismo commit.
- [ ] **Paso 6:** Commit `test: escaner de contaminacion en archivos base`.

### Tarea 1.2: Pivote limpio (`scripts/pivote.py`)

**Archivos:**
- Crear: `scripts/pivote.py`, `tests/test_pivote.py`
- Lee `brief.json`; no modifica nada del motor

**Interfaces:**
- Produce: `pivote.snapshot(ruta_brief, dest_dir) -> Path` (nombre `YYYYMMDD-HHMMSS_brief.json`), `pivote.reiniciar_compuertas() -> list[str]`.

- [ ] **Paso 1 (test):** `test_snapshot_no_sobrescribe` — dos snapshots en el mismo segundo producen dos archivos.
- [ ] **Paso 2 (test):** `test_snapshot_fuera_del_flujo` — el destino es `audit/pivots/` y el archivo **no** aparece al listar `research/`, `knowledge/`, `dashboard/data/`.
- [ ] **Paso 3 (test):** `test_compuertas_reiniciadas` — tras pivote, las etapas asociadas quedan en `pendiente` sin borrar el histórico.
- [ ] **Paso 4 (test):** `test_rechaza_modo_dual` — si existe `brief_alt.json`, el script aborta con error explícito.
- [ ] **Paso 5:** Implementar; prohibido "modo dual".
- [ ] **Paso 6:** `python scripts/pivote.py --dry-run` → plan de acción sin escribir.
- [ ] **Paso 7:** Commit `feat: pivote limpio con snapshot aislado en audit/pivots`.

---

# Fase 2 — Cola LLM (prioridades, límites, observabilidad)

### Tarea 2.1: Registro de llamadas `audit/llm_calls.jsonl`

**Archivos:**
- Crear: `scripts/llm_log.py`, `tests/test_llm_log.py`

**Interfaces:**
- Produce: `llm_log.registrar(agente: str, prompt: str, tokens_in: int, tokens_out: int, latencia_ms: int, ok: bool) -> None`; escribe una línea JSON con `{ts, agente, prompt_hash, tokens_in, tokens_out, costo_usd, latencia_ms, ok}`. `prompt_hash` = sha256 truncado a 16; **nunca** el prompt en claro.
- Produce: `llm_log.TARIFA_USD_POR_MILLON` = `(0.14, 0.28)` (entrada, salida) inyectable.

- [ ] **Paso 1 (test):** una llamada → una línea JSON válida; no existe campo con el prompt en claro.
- [ ] **Paso 2 (test):** `costo_usd` se calcula con tarifa inyectable y coincide a 6 decimales.
- [ ] **Paso 3:** Implementar con append atómico (`open("a")` + `flush` + `fsync`).
- [ ] **Paso 4:** Commit `feat: registro de llamadas LLM en audit/llm_calls.jsonl`.

### Tarea 2.2: Cola con prioridades y aging

**Archivos:**
- Crear: `scripts/llm_queue.py`, `tests/test_llm_queue.py`

**Interfaces:**
- Produce: `Prioridad` = `P0|P1|P2|P3`; `ColaLlm.encolar(agente, prioridad) -> Ticket`; `ColaLlm.siguiente() -> Ticket | None`; `ColaLlm.registrar_backoff(ticket, espera_s)`; `ColaLlm.stats() -> dict` con `{en_cola, por_prioridad, backoff_activos}`.
- Reglas: P0 nunca espera; P1 ≤ 30 s; P2/P3 pueden esperar minutos; aging: un ticket con ≥ 10 turnos de espera sube un nivel.

- [ ] **Paso 1 (test):** P0 sale primero aunque haya 50 P3 delante.
- [ ] **Paso 2 (test):** aging — tras 10 turnos, el P3 más antiguo sale antes que un P1 recién encolado.
- [ ] **Paso 3 (test):** backoff exponencial 2/4/8/.../30 s, techo 30.
- [ ] **Paso 4 (test):** `stats()` con cola vacía → ceros, sin excepción.
- [ ] **Paso 5:** Implementar cola en memoria + persistencia opcional en SQLite (`store_base.py`) para sobrevivir reinicio.
- [ ] **Paso 6:** Commit `feat: cola LLM con prioridades, aging y backoff`.

### Tarea 2.3: Rate limit global + cache local del corpus

**Archivos:**
- Crear: `scripts/llm_limite.py`, `tests/test_llm_limite.py`
- Leer: `scripts/rally_service.py` (solo para conocer el límite por usuario existente; **no editar** sin permiso)

**Interfaces:**
- Produce: `llm_limite.permitir(usuario: str, prioridad: Prioridad) -> tuple[bool, float]`; variables `RALLY_AI_GLOBAL_RATE_LIMIT`, `RALLY_AI_USER_RATE_LIMIT` (default 20/usuario/hora).
- Produce: `llm_limite.corpus_responde(pregunta) -> str | None` — responde desde `brain/` sin llamar a la API.

- [ ] **Paso 1 (test):** llamada 21 del mismo usuario → denegada.
- [ ] **Paso 2 (test):** límite global alcanzado → P3 recibe `permitido=False`; P0 sigue `True`.
- [ ] **Paso 3 (test):** consulta que existe en `brain/` no incrementa el contador global.
- [ ] **Paso 4:** Implementar contadores con ventana deslizante en SQLite.
- [ ] **Paso 5:** Commit `feat: limite global de IA y cache local del corpus`.

### Tarea 2.4: Panel de observabilidad (solo lectura)

**Archivos:**
- Crear: `scripts/llm_reporte.py`, `tests/test_llm_reporte.py`

**Interfaces:**
- Produce: `llm_reporte.hoy() -> dict` con `{tokens_in, tokens_out, costo_usd, por_agente, fallos_rate_limit, en_cola}`.

- [ ] **Paso 1 (test):** con `llm_calls.jsonl` de fixture los agregados cuadran.
- [ ] **Paso 2 (test):** archivo inexistente → dict en ceros, sin excepción.
- [ ] **Paso 3:** Implementar; consola + `audit/llm_resumen_hoy.json`.
- [ ] **Paso 4:** Commit `feat: reporte diario de uso de IA`.

---

# Fase 3 — Protección de la máquina

### Tarea 3.1: Auditoría de `heavy_guard.py` (¿cumple 85 % RAM / VRAM?)

**Archivos:**
- Leer: `scripts/heavy_guard.py`, `scripts/gpu_lock.py`, `scripts/render_watch.py`
- Crear: `tests/test_heavy_guard.py` (si no existe cobertura)

- [ ] **Paso 1:** Leer los tres scripts y anotar en `docs/bitacora_fases.md` qué umbral aplican hoy (RAM %, VRAM, TTL de huérfanos).
- [ ] **Paso 2 (test):** RAM simulada al 86 % → `heavy_guard` rechaza la tarea con mensaje claro.
- [ ] **Paso 3 (test):** PID inexistente o reutilizado (PID < 100 del sistema) **no** se mata.
- [ ] **Paso 4:** Añadir lo que falte; si hay que tocar `gpu_lock.py` (>50 líneas), abrir PR y esperar revisión (regla P0).
- [ ] **Paso 5:** Commit `test: guardas de RAM/GPU y limpieza segura de huerfanos`.

### Tarea 3.2: Pool de workers acotado

**Archivos:**
- Crear: `scripts/pool_acotado.py`, `tests/test_pool_acotado.py`

**Interfaces:**
- Produce: `pool_acotado.crear(max_workers: int = 4) -> Executor`; rechaza `max_workers > 8` con `ValueError`.

- [ ] **Paso 1 (test):** `crear(9)` lanza `ValueError`.
- [ ] **Paso 2 (test):** `crear(2)` ejecuta 5 tareas sin exceder 2 concurrentes (contador con lock).
- [ ] **Paso 3:** Implementar como envoltorio fino de `concurrent.futures` (no reescribir el servidor).
- [ ] **Paso 4:** Commit `feat: pool de workers acotado`.

---

# Fase 4 — Empaquetado por capas

### Tarea 4.1: Manifiesto de capas

**Archivos:**
- Crear: `packaging/capas.json`, `packaging/README.md`, `tests/test_capas.py`

**Interfaces:**
- Produce: `capas.json` = `{"core": [...], "extensiones": {"blender": [...], "voz_vox": [...], "chatterbox": [...], "traduccion": [...]}, "experimental": [...]}`; cada entrada con ruta, tamaño estimado y si requiere red.

- [ ] **Paso 1:** Inventariar (solo lectura) el CORE: runtime, `scripts/`, skills core (diseño-impeccable, superpowers, propuesta-identidad, propuesta-producto, publicar-sitio, auditar-entregable, orquestador), `arsenal.py`, `verificar_*`, arranques, ffmpeg/ffprobe, cloudflared.
- [ ] **Paso 2 (test):** `test_core_sin_blender` — Blender, Vox, Chatterbox **no** están en `core`.
- [ ] **Paso 3 (test):** `test_corpus_fuera_del_instalador` — `brain/corpus` listado como descarga diferida.
- [ ] **Paso 4:** Commit `feat: manifiesto de capas de instalacion`.

### Tarea 4.2: `scripts/install_extension.py` (hot install, fallo no-op)

**Archivos:**
- Crear: `scripts/install_extension.py`, `tests/test_install_extension.py`

**Interfaces:**
- Produce: `install_extension.instalar(nombre: str) -> dict` con `{ok, nombre, pasos, error}`; nombres válidos leídos de `packaging/capas.json`.

- [ ] **Paso 1 (test):** extensión desconocida → `ok=False`, mensaje "extensión no reconocida", CORE intacto.
- [ ] **Paso 2 (test):** paso de descarga que falla (mock) → `ok=False`, ningún archivo del CORE modificado.
- [ ] **Paso 3:** Implementar con `--si` para confirmar y `--dry-run` por defecto.
- [ ] **Paso 4:** Commit `feat: instalacion de extensiones bajo demanda, fallo aislado`.

### Tarea 4.3: Validación previa de instalador (espacio/RAM/OS)

**Archivos:**
- Crear: `scripts/verificar_instalacion.py`, `tests/test_verificar_instalacion.py`

**Interfaces:**
- Produce: `verificar_instalacion.chequear(capa: str) -> list[str]` (lista de bloqueos). Mínimos: 2 GB CORE, 8 GB con Blender, RAM ≥ 8 GB recomendada (aviso, no bloqueo).

- [ ] **Paso 1 (test):** disco 1.5 GB + CORE → un bloqueo con el número exacto.
- [ ] **Paso 2 (test):** RAM 6 GB → aviso, nunca bloqueo.
- [ ] **Paso 3:** Implementar.
- [ ] **Paso 4:** Commit `feat: preflight de instalacion (disco, RAM, OS)`.

> **Nota de alcance (decisión tomada):** PyInstaller y los instaladores `.exe`/`.pkg`/`.AppImage` quedan **fuera** de este plan. Van a un plan propio que consuma `packaging/capas.json` y `verificar_instalacion.py`.

---

# Fase 5 — Rondas de auditoría proactiva

### Tarea 5.1: `scripts/ronda.py` con las 6 rondas

**Archivos:**
- Crear: `scripts/ronda.py`, `tests/test_ronda.py`, `docs/PLANTILLA_HALLAZGO.md`

**Interfaces:**
- Produce: `Rondas.correr(numeros: list[int]) -> list[Hallazgo]`; `Hallazgo` = `{ronda, severidad, archivo, linea, impacto, patron, evidencia, accion, estado}`; escribe `audit/hallazgos/YYYY-MM-DD.md` con el formato de reporte de §3.
- Consume: `salud.recolectar()` (0.3), `contaminacion.escanear()` (1.1), `verificar_frontera.py`, `verificar_identidad.py`, `verificar_fases.py`.

- [ ] **Paso 1 (test):** ronda 1 con todo verde → 0 hallazgos.
- [ ] **Paso 2 (test):** ronda 1 con `check-todo` REVISAR por repo vacío → hallazgo **informativo**, severidad `P3`, nunca `P0`.
- [ ] **Paso 3 (test):** ronda 3 (frontera) con un hex inyectado en un fixture de `site/` → `P0` y el reporte nombra archivo:línea.
- [ ] **Paso 4 (test):** ronda 6 (skills) detecta una `SKILL.md` que promete un script inexistente → `P1`.
- [ ] **Paso 5:** Implementar las 6 rondas; ronda 5 (dependencias) usa `pip list --outdated` con timeout y degrada a `P3` si no hay red.
- [ ] **Paso 6:** `python scripts/ronda.py --todas` → escribe el reporte sin tocar código.
- [ ] **Paso 7:** Commit `feat: rondas de auditoria proactiva`.

### Tarea 5.2: Protocolo de severidad aplicado

**Archivos:**
- Crear: `scripts/hallazgos.py`, `tests/test_hallazgos.py`

**Interfaces:**
- Produce: `hallazgos.abrir(h) -> str` (id), `hallazgos.cambiar_estado(id, estado)`; estados `PENDIENTE_APROBACION|EN_PROGRESO|RESUELTO`.

- [ ] **Paso 1 (test):** un `P0` no puede quedar en `PENDIENTE_APROBACION` sin `docs/incidentes/<fecha>.md` creado.
- [ ] **Paso 2 (test):** un `P3` no abre incidente.
- [ ] **Paso 3:** Implementar sobre `audit/hallazgos/index.json`.
- [ ] **Paso 4:** Commit `feat: ciclo de vida de hallazgos por severidad`.

---

# Fase 6 — Comunicación con el dueño

### Tarea 6.1: Buzón de bloqueos

**Archivos:**
- Crear: `scripts/bloqueos.py`, `tests/test_bloqueos.py`

**Interfaces:**
- Produce: `bloqueos.preguntar(pregunta: str, opciones: list[str], impacto: str) -> str` (id); escribe `audit/bloqueos.json` con `{id, pregunta, opciones, impacto, ts, recordatorios, decision_default}`.
- Reglas: recordatorio a las 2 h, decisión por defecto conservadora a las 24 h; **nunca** adivinar.

- [ ] **Paso 1 (test):** máximo 3 opciones predefinidas; con 4 → `ValueError`.
- [ ] **Paso 2 (test):** a las 24 h sin respuesta, `decidir_por_defecto()` marca la opción 1 como aplicada y lo registra.
- [ ] **Paso 3:** Implementar; la consola renderiza el formato 🔔 de §4.
- [ ] **Paso 4:** Commit `feat: buzon de preguntas al dueno con plazos`.

### Tarea 6.2: Ventana horaria de avisos

**Archivos:**
- Modificar: `scripts/bloqueos.py`
- Crear: `tests/test_ventana_horaria.py`

- [ ] **Paso 1 (test):** 07:00 local → no notifica (ventana 8–23) salvo `prioridad == "P0"`.
- [ ] **Paso 2 (test):** 22:59 → notifica; 23:00 → no.
- [ ] **Paso 3:** Implementar `puede_notificar(ahora, prioridad) -> bool`.
- [ ] **Paso 4:** Commit `feat: ventana horaria para avisos al dueno`.

---

# Fase 7 — KPIs y cierre

### Tarea 7.1: Reporte semanal

**Archivos:**
- Crear: `scripts/reporte_semanal.py`, `tests/test_reporte_semanal.py`

**Interfaces:**
- Produce: `reporte_semanal.generar(desde, hasta) -> str` (markdown a `docs/reportes/YYYY-WW.md`): commits, hallazgos por severidad, deuda técnica, costo LLM, tiempo de respuesta al dueño (de `audit/bloqueos.json`).

- [ ] **Paso 1 (test):** repo sin `audit/` → reporte con ceros, sin excepción.
- [ ] **Paso 2 (test):** costo LLM del reporte = suma de `llm_calls.jsonl` a 6 decimales.
- [ ] **Paso 3 (test):** tiempo de respuesta medio = `decision_ts - ts` de los bloqueos cerrados.
- [ ] **Paso 4:** Implementar.
- [ ] **Paso 5:** Commit `feat: reporte semanal de mantenimiento`.

> **Métricas a futuro (fuera de alcance hoy, registradas para no perderlas):**
> - **Uptime del workbench:** contador en `audit/uptime.json` que `salud.py` actualiza en cada corrida.
> - **Cero crashes del servidor:** heartbeat desde `rally_service.py` a `audit/heartbeat.json` — requiere tocar el motor, así que pide permiso antes.
> - **Presupuesto LLM por rally:** hoy solo hay costo diario (`llm_reporte.hoy()`); el acumulado por evento necesita un `rally_id` en `brief.json`.

### Tarea 7.2: Verificación final de aceptación

- [x] `python smoke.py` → **6/6**
- [x] `python -m pytest tests -q` → **0 fallos**: `1064 passed in 164.60s` (0 failed, 0 error). La deuda de línea base ya no reproduce; ver nota abajo.
- [x] `python arsenal.py check-todo` → las 4 REVISAR esperadas por repo vacío, y **PASA** en producto/identidad/frontera/diseño
- [x] `python scripts/salud.py` → `CON_ADVERTENCIAS`, nunca `CRITICO`
- [x] `python scripts/ronda.py --todas` → 0 hallazgos `P0` abiertos (`Hallazgos: 1 (P0=0)`; el único es el P3 de repo vacío)
- [x] `python scripts/llm_reporte.py` → responde en ceros sin error (exit 0)
- [x] `git status` limpio o solo `audit/` (ignorado)
- [x] Entrada de cierre en `docs/bitacora_fases.md`

**Resultado del cierre (2026-11-29):** 20 tareas, 7 fases, 24 commits. La única corrección de
fondo que salió de esta verificación fue la ronda 3: marcaba 275 `P0` falsos sobre `site/`
(fallbacks `var(--token, #hex)` y el kit `site/diseno/`, que tiene paleta propia). Corregido con
tests; un hex literal fuera de esos dos casos sigue siendo `P0`.

---

## Deuda de línea base (hallazgos del 2026-11-29, antes de ejecutar)

> **Estado al cierre:** no reproduce. La corrida final dio `1064 passed`, 0 failed, 0 error.
> `brief.json` está en blanco en HEAD (los nombres `X`/`x` eran de una copia de trabajo) y
> `tests/test_paquete_limpio.py` pasa. Se deja el registro original como historial.

Salida real de `python -m pytest tests -q --tb=line` (213 s):

```
FAILED tests/test_paquete_limpio.py::test_brief_is_blank_template
FAILED tests/test_soluciones_motor.py::test_el_dossier_generado_no_lleva_estadisticas_internas
ERROR  tests/test_state_legado.py::test_un_cuerpo_roto_no_se_confunde_con_el_estado_del_equipo
2 failed, 996 passed, 1 error
```

| Hallazgo | Severidad | Patrón | Evidencia |
|---|---|---|---|
| `brief.json` contaminado: `project_name: "X"`, `team_name: "x"`, `university: "UNI"`, `city: "Managua"`, `challenge_id: "DESAFIO_01"`, `_generated_at: 2026-11-25T21:15:35` | **P0** | Contaminación (§1 regla 1) | `assert 'X' == ''` |
| Dossier PDF sale de 0 KB y `pypdf` lanza `EmptyFileError` en `test_el_dossier_generado_no_lleva_estadisticas_internas` | **P1** | "Cifra Zombie" variante (entregable vacío) | `PDF: ...\d.pdf (0 KB)` |
| `test_state_legado.py::test_un_cuerpo_roto_no_se_confunde_con_el_estado_del_equipo` (ERROR de fixture) | **P1** | Setup roto | `ERROR` en vez de `FAILED` |

### Tarea 0.5: Limpiar la línea base (ejecutar ANTES de las demás fases)

- [ ] **Paso 1:** Confirmar con el dueño que `brief.json` no es un proyecto real en curso (`hours_remaining: 0`, nombres `X`/`x`). **No sobrescribir sin confirmación.** Si lo es, el plan espera.
- [ ] **Paso 2:** Restaurar la plantilla vacía con `python scripts/init_brief.py` (o el mecanismo que el script documente).
- [ ] **Paso 3:** `python -m pytest tests/test_paquete_limpio.py -q` → PASS.
- [ ] **Paso 4:** Diagnosticar el PDF de 0 KB: correr `python -m pytest tests/test_soluciones_motor.py -q --tb=long`; si falta dependencia de PDF, instalarla documentando versión; si es bug de generación, hallazgo `P1` en `docs/bitacora_fases.md` **antes** de tocar código.
- [ ] **Paso 5:** Diagnosticar el ERROR de fixture en `tests/test_state_legado.py` y arreglarlo (tocando **solo** el test).
- [ ] **Paso 6:** `python -m pytest tests -q` → 0 failed, 0 error.
- [ ] **Paso 7:** Commit `fix: restaurar brief vacio y poner la linea base de tests en verde`.

---

## Orden de ejecución y dependencias

```
Fase 0 (0.5 linea base -> 0.1 -> 0.2 -> 0.3 -> 0.4)
   └── Fase 1 (1.1, 1.2)      independientes entre sí
   └── Fase 2 (2.1 -> 2.2 -> 2.3 -> 2.4)   requiere audit/ de 0.2
   └── Fase 3 (3.1, 3.2)      independientes
   └── Fase 6 (6.1 -> 6.2)    requiere audit/ de 0.2
Fase 5 (5.1 -> 5.2)            requiere 0.3, 1.1
Fase 4 (4.1 -> 4.2 -> 4.3)     independiente; antes de cualquier empaquetado real
Fase 7                        al final
```

**Tamaño:** 20 tareas, 7 fases. Se parte en dos planes por riesgo (decisión tomada):

- **Plan A — riesgo bajo:** Fases 0 (incluye 0.5 línea base), 1, 5 y el núcleo de 7. No toca el camino de la API ni mata procesos.
- **Plan B — riesgo alto:** Fases 2, 3, 4, 6. Toca la API, mata procesos, instala cosas y envía avisos.

Motivo de partir: si `audit/` tiene problemas de permisos o el grafo indexa lo que no debe, se descubre en A antes de meter la cola LLM o el pool de workers.

## Decisiones tomadas (§4)

1. **Ubicación del mega prompt:** `docs/AGENT_PROMPT.md`. La raíz ya tiene `AGENTS.md` (capa b) y un segundo archivo ahí crea ambigüedad de precedencia.
2. **Empaquetado real:** aplazado a plan propio. Este plan deja manifiestos y preflight.
3. **Partir el plan:** sí, en A (riesgo bajo) y B (riesgo alto).
4. **KPIs faltantes:** uptime, crashes y presupuesto por rally quedan como "métricas a futuro" en 7.1; los tres requieren tocar motor o ampliar `brief.json`, así que piden permiso aparte.
5. **Límites éticos:** añadidos como Tarea 0.4 (`scripts/limites.py`).
