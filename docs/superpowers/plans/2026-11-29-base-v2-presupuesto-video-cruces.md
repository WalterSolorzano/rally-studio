# Plan de Construcción de Base v2 — Presupuesto Real, Video UI Publicitario y Cruces Verificados

> **Para agentes ejecutores:** SUB-SKILL REQUERIDA: `superpowers:subagent-driven-development` (recomendado) o `superpowers:executing-plans`. Pasos con checkbox (`- [ ]`).

**Meta:** cerrar tres huecos de calidad en el workbench: (1) el presupuesto deja de inventar precios porque `fetch` no entra a páginas dinámicas — se pasa a Browser MCP/Playwright con evidencia verificable; (2) el video de la UI pasa de "scroll plano" a pieza publicitaria con recorrido 3D, zoom, clicks y cursor visible en móvil y escritorio; (3) los cruces de datos se auditan completo y se cierra lo que falte.

**Principio rector — LEER ANTES DE ESCRIBIR:**
1. **PRIMERO comprobar, SEGUNDO revisar calidad, TERCERO implementar solo lo que falta.** Muchas capacidades ya existen en el repo. Está PROHIBIDO reescribir o "mejorar" un módulo existente sin antes leerlo, inventariarlo y anotar en la bitácora qué hace y qué le falta.
2. **NO destruir sin revisar.** Si un script existente hace algo parecido a lo que se pide, se extiende o se envuelve; no se reemplaza.
3. Cada módulo nuevo vive en `scripts/` con su test en `tests/test_<nombre>.py`, se engancha en `arsenal.py` cuando aplique, y escribe estado en `audit/` (zona aislada, fuera del grafo).

**Contexto de despliegue (fijo, no negociar):**
- **Un equipo por sistema.** Rally LatAm: hasta 10 personas. Rally Nacional: hasta 5. No existe multi-equipo.
- La cola LLM debe soportar **10 usuarios concurrentes del mismo equipo**, no 10 equipos.
- Browser MCP y Playwright deben **instalarse en la máquina donde se despliegue**, no asumirse presentes. El dueño los tiene en su PC, pero el instalador debe funcionar en una máquina limpia.

**Stack:** Python 3.13, pytest, SQLite (`store_base.py`), Playwright (vía MCP y directo), ffmpeg/ffprobe, Blender (ya integrado con `gpu_lock`), DeepSeek v4.1 Flash, cloudflared.

**Spec:** `docs/AGENT_PROMPT.md` (§1–§7). Este plan la cita por sección. Todo hallazgo va a `docs/bitacora_fases.md` con el formato de §3.

---

## Estado de partida conocido (verificar, no asumir)

| Capacidad | Estado conocido | Acción |
|---|---|---|
| `scripts/llm_queue.py` (cola P0–P3, aging, backoff) | **existe** (plan de mantenimiento 2026-11-29) | extender para 10 usuarios, NO reescribir |
| `scripts/llm_limite.py` (ventana deslizante por usuario + global) | **existe** | auditar si ya soporta 10 concurrentes |
| `scripts/gpu_lock.py`, `heavy_guard.py`, `render_watch.py` | **existen y auditados** | NO tocar salvo bug P0 |
| `opencode.json` | menciona "navegador browse en lugar de playwright, blender-mcp autorizado" | leer y decidir: ¿el MCP actual entra a páginas dinámicas? |
| `gen_site.py --tipo` (landing, app-movil, web-app, pieza-3d) | **existe** | el video UI consume estos tipos, no inventa pantallas |
| `probar_responsive.py` (capturas 390×844 y 1440×900) | **existe** | base para el recorrido del video |
| `skills/modelo-3d-blender` (ficha técnica, tiers, GLB) | **existe** | el video 3D reutiliza su pipeline de render |
| `validate_budget.py` (≥6 palabras por fila, sin TIR/VAN) | **existe** | extender con validación de fuentes, NO reemplazar |
| `checks/coherencia.py` (cruza cifras guion/narracion/pautado) | **existe** | auditar cobertura de cruces antes de agregar nuevos |
| Presupuesto con precios reales vía navegador | **NO existe** (falla conocida: fetch no entra, inventa) | construir en Fase 2 |
| Video UI publicitario (3D, zoom, clicks) | **NO existe** | construir en Fase 3 |
| Instalación desplegable de Browser MCP + Playwright | **NO existe** | construir en Fase 1 |

**Regla de oro de este plan:** si al inventariar (Fase 0) aparece algo que ya hace lo que se pide, se marca en bitácora como "ya existe, calidad revisada" y se salta la implementación.

---

## Restricciones globales

- Python 3.13, pytest, commits en español con Conventional Commits.
- Un commit = un cambio lógico. Un fix = test que falla sin el fix y pasa con él.
- NO tocar sin consulta del dueño (§4 del spec): `brand/tokens.css`, `scripts/verificar_frontera.py`, `skills/orquestador/SKILL.md`, `AGENTS.md`, `arsenal.lock.yaml`, `scripts/gpu_lock.py`, `opencode.json`.
- `brief.json` vacío es válido. Cero contaminación: nada de nombres, precios ni ciudades inventadas en archivos base. Los datos de ejemplo van marcados `[SIMULADO]`.
- **Regla nueva de este plan — CERO INVENCIÓN EN CIFRAS:** cualquier precio, cantidad o proveedor que no tenga fuente verificable (URL + evidencia capturada) se marca `[PENDIENTE_VERIFICACION]`. Nunca se estima, nunca se promedia, nunca se "aproxima". Un presupuesto con campos pendientes es VÁLIDO; un presupuesto con precios inventados es un bug P0.
- Video ≤120 s medido con `ffprobe`, nunca estimado.
- Un proceso GPU a la vez (`gpu_lock.py`). Los renders del video 3D pasan por la cola obligatoriamente.
- `audit/` nunca indexado, nunca leído por el flujo activo.
- Todo lo visible al dueño: lenguaje humano, máximo 3 opciones + "otra cosa" (§4).

---

# Fase 0 — Inventario y verificación de calidad (SIN escribir código nuevo)

### Tarea 0.1: Inventario de lo existente

**Archivos:**
- Leer (solo lectura): `opencode.json`, `scripts/llm_queue.py`, `scripts/llm_limite.py`, `checks/coherencia.py`, `validate_budget.py`, `gen_site.py`, `probar_responsive.py`, `skills/modelo-3d-blender/SKILL.md`, `skills/dinero/SKILL.md` (o la skill de presupuesto que exista)
- Crear: `docs/inventario-base-v2.md`, entrada en `docs/bitacora_fases.md`

- [x] **Paso 1:** Para cada módulo listado: qué hace hoy, qué entradas consume, qué salidas produce, qué le falta para los objetivos de este plan. Formato tabla, una fila por módulo.
- [x] **Paso 2:** Marcar explícitamente: `YA_CUMPLE` / `CUMPLE_PARCIAL` / `NO_CUMPLE`. Solo los `NO_CUMPLE` y `CUMPLE_PARCIAL` justifican código nuevo.
- [x] **Paso 3:** Correr `python scripts/salud.py` y `python -m pytest tests -q` para confirmar base sana (1064+ tests). Si algo falla, DETENER y reportar antes de continuar.
- [x] **Paso 4:** Commit `docs: inventario de capacidades existentes para base v2`.

### Tarea 0.2: Auditoría de cruces actuales (¿qué cruces ya existen y cuáles faltan?)

**Archivos:**
- Leer: `checks/coherencia.py`, `checks/campo_chars.py`, `checks/duracion.py`, `arsenal.py`
- Crear: `docs/cruces-mapa.md` (mapa de cruces existentes vs. deseados)

**Interfaces:**
- Produce: tabla `dato | origen | destinos | cruce_actual | estado` cubriendo al menos: cifras del presupuesto ↔ guion ↔ pautado ↔ sitio; cantidades del BOM ↔ partidas del presupuesto; materiales de la ficha 3D ↔ materiales del presupuesto; claims con URL ↔ afirmaciones del dossier; tipo de solución en brief ↔ tipo de sitio generado ↔ recorrido del video.

- [x] **Paso 1 (test primero):** `tests/test_cruces_mapa.py::test_mapa_cubre_minimos` — el mapa debe contener las 5 filas mínimas listadas arriba. FAIL si falta alguna.
- [x] **Paso 2:** Construir el mapa leyendo el código real, no suponiendo.
- [x] **Paso 3:** Marcar cada cruce: `CUBIERTO` (hay test que lo valida), `PARCIAL` (se valida a medias), `HUECO` (nada lo valida).
- [x] **Paso 4:** Los `HUECO` y `PARCIAL` alimentan la Fase 4. NO arreglar nada en esta tarea.
- [x] **Paso 5:** Commit `docs: mapa de cruces de datos existentes y huecos`.

### Tarea 0.3: Prueba real del fallo de presupuesto (reproducir antes de arreglar)

**Archivos:**
- Crear: `audit/reproduccion-fetch-inventa.md` (evidencia del fallo)

- [x] **Paso 1:** Reproducir el fallo conocido: tomar un item real del flujo de presupuesto, ejecutar el camino actual (fetch) contra una tienda dinámica, y capturar la evidencia de que devuelve HTML sin precios.
- [x] **Paso 2:** Documentar: qué URL, qué devuelve fetch, qué inventa el agente, dónde queda el dato inventado.
- [x] **Paso 3:** Verificar el camino alternativo: ¿el MCP navegador actual de `opencode.json` entra a esa misma página y sí ve los precios? Anotar resultado.
- [x] **Paso 4:** Este informe es la línea base: sin reproducción documentada no se acepta el fix en Fase 2.
- [x] **Paso 5:** Commit `docs: reproduccion del fallo de presupuesto con fetch`.

---

# Fase 1 — Navegación real desplegable (Browser MCP + Playwright)

### Tarea 1.1: Extensión `navegador` en el manifiesto de capas

**Archivos:**
- Modificar: `packaging/capas.json` (agregar extensión `navegador`)
- Crear: `tests/test_capa_navegador.py`

**Interfaces:**
- La extensión `navegador` declara: Playwright (pip), binarios de navegador (`playwright install chromium`), Browser MCP server, y marca `requiere_red: true` solo para la instalación (luego navega con la red del usuario).

- [x] **Paso 1 (test):** `test_navegador_es_extension_no_core` — `navegador` NO está en `core` (mantiene el CORE liviano), está en `extensiones`.
- [x] **Paso 2 (test):** `test_core_sigue_funcional_sin_navegador` — con la extensión ausente, `smoke.py` y `salud.py` siguen verdes; el presupuesto degrada a `[PENDIENTE_VERIFICACION]` con mensaje claro, nunca inventa. *(degradación probada en Tarea 2.1)*
- [x] **Paso 3:** Implementar entradas en `capas.json` con tamaño estimado y pasos de instalación.
- [x] **Paso 4:** Commit `feat: extension navegador en manifiesto de capas`.

### Tarea 1.2: Instalador de la extensión navegador (funciona en máquina limpia)

**Archivos:**
- Modificar: `scripts/install_extension.py` (soportar `navegador` con pasos múltiples)
- Crear: `tests/test_install_navegador.py`

**Interfaces:**
- `instalar("navegador")` ejecuta en orden: (1) `pip install playwright`, (2) `playwright install chromium` (binarios), (3) registro del Browser MCP en la configuración local del despliegue, (4) verificación con una página de prueba local (no externa: `file://` o `localhost` para no depender de red en el test).
- Fallo en cualquier paso → `ok=False`, CORE intacto, mensaje en lenguaje humano para el dueño.

- [x] **Paso 1 (test):** instalación simulada con fallo en binarios → CORE intacto, `ok=False`, mensaje claro.
- [x] **Paso 2 (test):** verificación post-instalación abre una página local con JS y confirma que el contenido dinámico SÍ se renderiza (esto es exactamente lo que fetch no puede).
- [x] **Paso 3:** Implementar con `--dry-run` por defecto y `--si` para ejecutar (consistente con `install_extension.py` existente).
- [x] **Paso 4:** Probar en máquina limpia si es posible (o documentar qué se probó y qué no). *(documentado en el commit: seco + render real; no en máquina limpia)*
- [x] **Paso 5:** Commit `feat: instalacion desplegable de navegador (playwright + browser mcp)`.

### Tarea 1.3: API única de navegación (`scripts/navegador.py`)

**Archivos:**
- Crear: `scripts/navegador.py`, `tests/test_navegador.py`

**Interfaces:**
- `Navegador.visitar(url, esperar_selector=None, timeout_ms=15000) -> Pagina` con `Pagina.html`, `Pagina.texto`, `Pagina.extras` (precios detectados por patrones), `Pagina.screenshot(ruta)`.
- `Navegador.buscar_precio(html, moneda="C$|USD") -> list[dict]` — extrae precios con regex de monedas locales (córdobas, USD) y su contexto.
- Una sola puerta de entrada: todo módulo que necesite navegar (presupuesto hoy, video UI mañana, auditoría de enlaces después) pasa por aquí. Prohibido usar `requests.get` para precios en cualquier otro lugar.

- [x] **Paso 1 (test):** página local con precios cargados por JS → `buscar_precio` los encuentra (fixture HTML local, sin red en tests).
- [x] **Paso 2 (test):** página sin precios → lista vacía, NUNCA precios inventados.
- [x] **Paso 3 (test):** timeout de red → excepción controlada con mensaje "no se pudo verificar", no crash.
- [x] **Paso 4:** Implementar. Si `opencode.json` ya expone un MCP navegador utilizable desde Python, envolverlo en vez de duplicar (decidir en base al inventario 0.1 y anotar la decisión). *(no hay MCP usable → Playwright directo; anotado en docstring)*
- [x] **Paso 5:** Commit `feat: api unica de navegacion con deteccion de precios`.

---

# Fase 2 — Presupuesto con cero invención

### Tarea 2.1: Extender el generador de presupuesto (no reemplazar)

**Archivos:**
- Modificar: el generador de presupuesto existente (identificado en Fase 0; probablemente `gen_budget.py` o dentro de `skills/dinero/`)
- Crear: `tests/test_presupuesto_fuentes.py`

**Interfaces:**
- Cada partida gana tres campos: `fuente_url` (URL real o `null`), `evidencia` (ruta a screenshot en `audit/evidencia_presupuesto/` o `null`), `verificado` (bool).
- Flujo: item + cantidad + modelo/material (desde `brief.json` y la ficha del proyecto) → `Navegador.visitar` a la URL del proveedor → `buscar_precio` → si encuentra: guarda evidencia y marca `verificado=True`; si NO encuentra: `precio_unitario=null`, `verificado=False`, `nota="[PENDIENTE_VERIFICACION] cotizar manualmente"`.
- Las cantidades salen del BOM/ficha del proyecto, nunca las inventa el LLM. El LLM propone la búsqueda; el precio lo pone la página.

- [x] **Paso 1 (test):** partida sin fuente verificable → `verificado=False` y precio `null`. Nunca un número.
- [x] **Paso 2 (test):** partida con fuente (fixture local) → precio extraído de la página, evidencia guardada, `verificado=True`.
- [x] **Paso 3 (test):** las cantidades del presupuesto coinciden con el BOM del proyecto; si el BOM dice 3 sensores, el presupuesto no cotiza 5.
- [x] **Paso 4:** Implementar extendiendo el generador existente. `validate_budget.py` se extiende (no se reemplaza): exige que toda fila con precio tenga `fuente_url` + `evidencia`, y permite filas `[PENDIENTE_VERIFICACION]` sin precio.
- [x] **Paso 5:** Commit `feat: presupuesto con fuentes verificables, cero invencion`.

### Tarea 2.2: Escáner anti-invento (compuerta nueva)

**Archivos:**
- Crear: `checks/precios_sin_fuente.py`, `tests/test_precios_sin_fuente.py`
- Modificar: `arsenal.py` (integrar en `check-todo`)

**Interfaces:**
- `precios_sin_fuente.escanear(budget_path) -> list[dict]` — toda cifra monetaria en `budget/budget.json` que no tenga `fuente_url` + `evidencia` + `verificado=True` es un hallazgo. Excepciones: filas explícitamente `[PENDIENTE_VERIFICACION]` (válidas, con aviso) y `[SIMULADO]` en fixtures.
- Integración: `arsenal.py check-todo` falla (rojo, no REVISAR) si hay precios inventados.

- [x] **Paso 1 (test):** presupuesto con precio sin fuente → escáner lo marca, `check-todo` rojo.
- [x] **Paso 2 (test):** presupuesto con `[PENDIENTE_VERIFICACION]` → aviso informativo, `check-todo` verde.
- [x] **Paso 3 (test):** presupuesto con fuente + evidencia → verde.
- [x] **Paso 4:** Implementar y enganchar en `check-todo`.
- [x] **Paso 5:** Commit `feat: compuerta contra precios inventados`.

### Tarea 2.3: Cruce presupuesto ↔ brief ↔ BOM ↔ claims

**Archivos:**
- Modificar: `checks/coherencia.py` (extender, no reescribir)
- Crear: `tests/test_coherencia_presupuesto.py`

**Interfaces:**
- Nuevos cruces: (a) cada partida referencia un item del BOM/ficha del proyecto actual; (b) materiales de la partida coinciden con la ficha 3D si existe; (c) toda afirmación de costo en el guion/pautado tiene su partida verificada o marcada pendiente; (d) los claims con URL de `research/claims.json` que respaldan cifras del dossier siguen vigentes.

- [x] **Paso 1 (test):** guion dice "$5,760" y presupuesto verificado suma distinto → rojo.
- [x] **Paso 2 (test):** partida de "sensor X" sin sensor X en el BOM → rojo.
- [x] **Paso 3 (test):** material de partida distinto al de la ficha 3D → rojo.
- [x] **Paso 4:** Implementar sobre `coherencia.py` existente, respetando sus exclusiones actuales (tempo de shotlist, numerales, etc. — no romper lo que ya funciona).
- [x] **Paso 5:** Commit `feat: cruces presupuesto-brief-bom-claims`.

---

# Fase 3 — Video UI publicitario (recorrido 3D, zoom, clicks; no scroll plano)

### Tarea 3.1: Verificar calidad del render 3D existente antes de construir nada

**Archivos:**
- Leer: `skills/modelo-3d-blender/`, `scripts/render_watch.py`, `design/recetas/` (bisel, esfera, capas, planos, anillo, halo), `probar_responsive.py`
- Crear: `docs/video-ui-capacidades.md`

- [x] **Paso 1:** Inventariar qué ya produce render hermoso hoy: tiers de calidad del skill 3D, recetas CSS 3D-lite existentes, capturas responsive 390×844 y 1440×900.
- [x] **Paso 2:** Decidir y anotar: ¿el video se compone con (a) renders Blender del dispositivo + pantallas reales capturadas con Playwright, o (b) solo Playwright con efectos? La opción (a) da la calidad publicitaria pedida (device 3D hermoso con la UI real dentro); la (b) es más barata. **Recomendación: (a) para pieza final, (b) para preview rápido.** Confirmar con el dueño vía §4 si hay duda de costo de GPU.
- [x] **Paso 3:** Commit `docs: capacidades de render existentes para video ui`.

### Tarea 3.2: Guion de recorrido (`shots/recorrido_ui.yaml` → shotlist)

**Archivos:**
- Crear: `shots/recorrido_ui.yaml`, extender `build_shotlist.py` si aplica
- Crear: `tests/test_recorrido_ui.py`

**Interfaces:**
- El recorrido es un contrato por shots, igual que el shotlist existente: cada shot declara `tipo_vista` (app-movil | web-app | landing), `accion` (zoom_in | click | type | swipe | orbit_3d | reveal), `selector` o `objetivo_3d`, `duracion_ms`, `transicion` (cut | fade | push | zoom_through).
- Plantillas base por tipo de solución: `app-movil` (teléfono 3D que rota, zoom a la pantalla, taps con ripple), `web-app` (marco de navegador, cursor visible, clicks en elementos reales), `landing` (scroll cinemático con parallax — el único caso donde scroll es aceptable, y con movimiento de cámara, no plano).
- Duración total ≤ 120 s validada contra el shotlist ANTES de renderizar.

- [x] **Paso 1 (test):** recorrido de ejemplo suma ≤120 s; si excede, falla en el contrato, no después del render.
- [x] **Paso 2 (test):** cada shot referencia una pantalla que existe (`gen_site.py --tipo` la puede producir) — nada de pantallas fantasma.
- [x] **Paso 3 (test):** recorrido con `zoom_in` + `click` + `orbit_3d` produce shotlist con esas acciones preservadas (no se aplanan a scroll).
- [x] **Paso 4:** Commit `feat: contrato de recorrido ui con shots y transiciones`.

### Tarea 3.3: Capturador de pantalla real (`scripts/video_captura.py`)

**Archivos:**
- Crear: `scripts/video_captura.py`, `tests/test_video_captura.py`

**Interfaces:**
- `capturar_recorrido(shotlist, base_url, salida_dir)` — ejecuta el recorrido con Playwright (vía `scripts/navegador.py` de Fase 1): viewport 390×844 para móvil con `has_touch`, 1440×900 para escritorio; graba video nativo de Playwright por shot + screenshots de momentos clave.
- Cursor visible y clicks resaltados en escritorio (Playwright trae cursor en grabación; si no alcanza, overlay CSS de un punto de click inyectado — decidir en implementación, anotar en bitácora).
- Cada shot produce `audit/video_ui/shots/NN.<accion>.{mp4,png}` — en `audit/`, aislado, no contamina el entregable hasta la composición final.

- [x] **Paso 1 (test):** recorrido de 3 shots contra el sitio local de fixture produce 3 archivos + 3 capturas; duración de cada uno coincide ±20 % con el contrato.
- [x] **Paso 2 (test):** shot con `click` produce frames donde la interacción ocurrió (la captura clave no es idéntica al frame anterior al click).
- [x] **Paso 3 (test):** fallo del servidor local → error controlado, sin archivos corruptos a medias.
- [x] **Paso 4:** Implementar. NO tocar `rally_service.py`: el capturador levanta su propio servidor de fixtures o consume el existente solo-lectura.
- [x] **Paso 5:** Commit `feat: capturador de recorrido ui real con playwright`.

### Tarea 3.4: Escena 3D del dispositivo (`scripts/video_escena3d.py`)

**Archivos:**
- Crear: `scripts/video_escena3d.py`, `tests/test_video_escena3d.py`
- Consumir: skill `modelo-3d-blender` existente (tier de render, `gpu_lock`, `pre_render_check`)

**Interfaces:**
- `componer_escena(tipo, capturas, salida)` — monta el dispositivo 3D (teléfono o monitor, malla simple con materiales de la ficha del proyecto) y mapea las capturas reales de 3.3 como textura de pantalla; cámara con orbit suave + zoom in al momento del click; iluminación de estudio (3 puntos), fondo con la paleta aprobada del proyecto (`brand/palette.json` del proyecto, NO del motor — regla de frontera).
- Todo render pasa por `gpu_lock` (un proceso a la vez) y respeta el techo de 20 min de `render_watch.py`.

- [x] **Paso 1 (test):** con capturas de fixture produce un mp4 válido (ffprobe lo lee, duración > 0).
- [x] **Paso 2 (test):** la escena NO contiene hex del motor — pasa `verificar_frontera.py` sobre los assets generados del proyecto.
- [x] **Paso 3 (test):** dos llamadas concurrentes a `componer_escena` no colisionan: la segunda espera el lock (verificar con el lock existente, sin modificarlo).
- [x] **Paso 4:** Implementar con headless Blender (ya autorizado en el MCP). Si el skill 3D existente tiene helpers de escena, REUTILIZARLOS (inventariado en 3.1).
- [x] **Paso 5:** Commit `feat: escena 3d del dispositivo con pantalla real`.

### Tarea 3.5: Composición final (`scripts/video_ui.py`)

**Archivos:**
- Crear: `scripts/video_ui.py`, `tests/test_video_ui.py`
- Modificar: `arsenal.py` (nuevo comando `video-ui`)

**Interfaces:**
- `montar(shotlist, salida="deliverables/video_ui.mp4")` — concatena escenas 3D + capturas con ffmpeg según las transiciones del contrato; opcionales: narración con la voz ya integrada (Piper offline) y música libre de derechos si existe en assets.
- Validación final obligatoria: `ffprobe` ≤ 120 s; si excede, el montaje falla ANTES de escribir el entregable.
- El entregable final va a la carpeta de entregables del proyecto; los intermedios quedan en `audit/video_ui/`.

- [x] **Paso 1 (test):** montaje de fixture produce mp4 ≤120 s con resolución declarada; ffprobe lo valida.
- [x] **Paso 2 (test):** shotlist que suma 130 s → fallo preventivo, no se renderiza nada.
- [x] **Paso 3 (test):** `check-todo` sigue verde con el video generado (no rompe frontera: el video usa la paleta del proyecto).
- [x] **Paso 4:** Implementar + enganchar `python arsenal.py video-ui`.
- [x] **Paso 5:** Commit `feat: montaje final del video ui con validacion de duracion`.

---

# Fase 4 — Cruces de datos: cerrar huecos del mapa

### Tarea 4.1: Implementar cruces `HUECO` y `PARCIAL` del mapa (0.2)

**Archivos:**
- Modificar: `checks/coherencia.py` y/o nuevo `checks/cruces_faltantes.py` (decidir según el mapa de 0.2)
- Crear: `tests/test_cruces_faltantes.py`

- [x] **Paso 1:** Tomar la lista de huecos de `docs/cruces-mapa.md`. Priorizar: tipo de solución ↔ tipo de sitio ↔ recorrido del video (nuevo de este plan) y materiales ficha 3D ↔ presupuesto (si 2.3 no lo cubrió completo).
- [x] **Paso 2 (tests primero):** un test por cruce, rojo antes de implementar.
- [x] **Paso 3:** Implementar; actualizar el mapa marcando `CUBIERTO`.
- [x] **Paso 4:** Commit `feat: cruces faltantes segun mapa`.

### Tarea 4.2: Verificación de uso eficiente del grafo

**Archivos:**
- Leer: `brain/corpus/graphify-out/`, `scripts/gen_indice.py` (o equivalente), `.graphifyignore`
- Crear: `tests/test_grafo_eficiente.py`, `docs/grafo-uso.md`

**Interfaces:**
- Preguntas a responder con evidencia: (a) ¿las consultas al corpus pasan por el grafo o por texto plano? (b) ¿`audit/` sigue fuera del índice después de todos los cambios? (c) ¿cuántos nodos/relaciones del grafo son realmente alcanzables desde las skills que lo consultan? (d) ¿hay comunidades huérfanas que nadie consulta?

- [x] **Paso 1 (test):** `audit/` y `audit/video_ui/` NO aparecen en el índice del grafo (regresión de la regla de aislamiento).
- [x] **Paso 2 (test):** una consulta típica de skill ("precedentes de retos de agua") devuelve resultados del grafo en <2 s en máquina local (umbral ajustable; medir, no adivinar).
- [x] **Paso 3:** Medir alcance real: porcentaje de nodos referenciados por skills activas. Si hay comunidades muertas, reportarlo como hallazgo P3 (no borrar nada sin permiso del dueño).
- [x] **Paso 4:** Commit `test: eficiencia y aislamiento del grafo verificados`.

---

# Fase 5 — Cola para el equipo completo (10 concurrentes, un solo equipo)

### Tarea 5.1: Auditar la cola existente bajo concurrencia real

**Archivos:**
- Leer: `scripts/llm_queue.py`, `scripts/llm_limite.py` (NO reescribir todavía)
- Crear: `tests/test_llm_queue_concurrente.py`

- [x] **Paso 1 (test):** 10 hilos simulando 10 usuarios encolan a la vez → ningún ticket perdido, aging funciona, P0 de cualquier usuario sale antes que P3 de otro.
- [x] **Paso 2 (test):** límite por usuario (20/hora) independiente entre usuarios: usuario A agotado no bloquea a usuario B.
- [x] **Paso 3 (test):** límite global respetado: al alcanzarlo, P3 hace backoff pero P0 sigue pasando.
- [x] **Paso 4:** Si los tests pasan con la implementación existente → anotar en bitácora "YA_CUMPLE, sin cambios" y saltar 5.2. Si fallan → 5.2 extiende (no reescribe).
- [x] **Paso 5:** Commit `test: cola llm bajo concurrencia de 10 usuarios`.

### Tarea 5.2: Correcciones mínimas a la cola (solo si 5.1 falló)

- [ ] **Paso 1:** Fix mínimo con test de regresión por fallo encontrado.
- [ ] **Paso 2:** Commit `fix: <descripción concreta>`.

### Tarea 5.3: Observabilidad avanzada del consumo

**Archivos:**
- Modificar: `scripts/llm_reporte.py` (extender)
- Crear: `tests/test_llm_reporte_avanzado.py`

**Interfaces:**
- `llm_reporte.por_usuario() -> dict` — desglose por los hasta-10 usuarios: tokens, costo, llamadas denegadas, tiempo medio en cola.
- `llm_reporte.proyeccion() -> dict` — al ritmo actual, ¿el presupuesto de $2–5 USD aguanta hasta el cierre del rally? Si no, aviso P1 al dueño por el buzón de `bloqueos.py` (respetando ventana horaria).

- [x] **Paso 1 (test):** fixture con 3 usuarios → desglose correcto por usuario, suma cuadra a 6 decimales.
- [x] **Paso 2 (test):** proyección con consumo alto → genera aviso; con consumo bajo → silencio.
- [x] **Paso 3:** Implementar extendiendo `llm_reporte.py`.
- [x] **Paso 4:** Commit `feat: observabilidad por usuario y proyeccion de costo`.

---

# Fase 6 — Cierre y aceptación

### Tarea 6.1: Integración en `check-todo` y rondas

**Archivos:**
- Modificar: `arsenal.py` (nuevos checks), `scripts/ronda.py` (ronda 2 gana el escáner anti-invento; nueva ronda 7 de evidencia de presupuesto si aplica)
- Crear: `tests/test_integracion_base_v2.py`

- [ ] **Paso 1 (test):** `check-todo` con presupuesto inventado → rojo. Con pendientes → verde con avisos. Con fuentes → verde.
- [ ] **Paso 2 (test):** `ronda.py --todas` sobre repo vacío sigue dando solo el P3 informativo (no se vuelve ruidoso con las nuevas rondas).
- [ ] **Paso 3:** Implementar integración.
- [ ] **Paso 4:** Commit `feat: integracion de base v2 en check-todo y rondas`.

### Tarea 6.2: Verificación final de aceptación

- [ ] `python smoke.py` → **6/6**
- [ ] `python -m pytest tests -q` → **0 fallos** (≥1064 + todos los nuevos)
- [ ] `python arsenal.py check-todo` → verde salvo los REVISAR esperados de repo vacío
- [ ] `python scripts/salud.py` → `CON_ADVERTENCIAS` como máximo (repo vacío), nunca `CRITICO`
- [ ] `python scripts/ronda.py --todas` → **0 P0**
- [ ] Reproducción del fallo original (0.3) re-ejecutada: con extensión navegador instalada, el precio real se obtiene y queda evidencia en `audit/`; sin instalar, el campo queda `[PENDIENTE_VERIFICACION]` — **nunca inventado en ambos casos**
- [ ] Video UI de fixture generado: ≤120 s (ffprobe), con zoom/clicks/orbit visibles en los frames, paleta del proyecto (frontera intacta)
- [ ] `git status` limpio o solo cambios ajenos documentados
- [ ] Entrada de cierre en `docs/bitacora_fases.md` con fecha, alcance y resultados

---

## Orden de ejecución y dependencias

```
Fase 0 (0.1 → 0.2 → 0.3)          obligatoria primero: inventario y reproducción
   ├── Fase 1 (1.1 → 1.2 → 1.3)    navegador desplegable
   │      └── Fase 2 (2.1 → 2.2 → 2.3)   requiere 1.3
   │      └── Fase 3 (3.1 → 3.2 → 3.3 → 3.4 → 3.5)  requiere 1.3 (capturas) y reutiliza gpu_lock
   ├── Fase 4 (4.1 requiere 0.2 y 2.3; 4.2 independiente)
   └── Fase 5 (5.1 → 5.2 solo si falla → 5.3)   independiente del resto
Fase 6 al final, requiere todo lo anterior
```

**Riesgos por fase:**
- **Fase 1:** instalación en máquina limpia no verificable si solo se prueba en la PC del dueño → documentar qué se probó y qué no.
- **Fase 3:** renders 3D consumen GPU real → cada test de escena 3D usa fixtures mínimas y respeta `gpu_lock`; el montaje completo de prueba se hace UNA vez, no en cada corrida de tests (marcar `@pytest.mark.lento` y excluir de la suite rápida si existe el marcador, o crearlo).
- **Fase 5:** concurrencia es difícil de testear → los tests usan hilos reales con locks, nunca mocks de threading.

**Tamaño estimado:** 17 tareas, 7 fases. A diferencia del plan anterior, este SÍ toca caminos de ejecución real (navegador, GPU, ffmpeg) — se recomienda ejecutar por fases con validación intermedia, no de una pasada.

## Decisiones pendientes del dueño (preguntar vía §4 antes de la tarea indicada)

1. **(Antes de 3.1)** Composición del video: ¿escena 3D completa con Blender (calidad publicitaria, costo de GPU) o solo Playwright con efectos (más barato)? Recomendación del plan: 3D completo para la pieza final.
2. **(Antes de 3.5)** ¿El video UI lleva narración con la voz existente (Piper) o solo música/ambiente?
3. **(Durante 1.2)** ¿Browser MCP como servidor MCP registrado en la configuración del despliegue, o Playwright directo desde Python como camino principal y MCP solo para el agente conversacional? Recomendación: Playwright directo para los scripts (determinista), MCP para el agente.
4. **(Si 5.1 revela problemas)** ¿El techo de 10 concurrentes es duro (rechaza el 11º) o blando (encola con aviso)?

---

*Fin del plan. Al terminar cada fase: entrada en `docs/bitacora_fases.md` con qué se construyó, qué se auditó y qué se encontró. Si algo ya existía y cumple, se anota "YA_CUMPLE" y no se toca.*
