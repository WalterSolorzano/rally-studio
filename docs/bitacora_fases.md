# Bitácora de fases

Registro vivo de las 13 etapas. Lo lee `scripts/verificar_fases.py`: una etapa con
artefacto y sin línea aquí **no cuenta como cerrada**.

## Qué se anota y qué se transmite

Una línea por etapa cerrada. Seis campos separados por `|`, sin encabezado repetido:

```
fase | artefacto | compuerta | decisión | construyó | auditó
```

- **fase** — dos dígitos de la etapa (`00` … `12`).
- **artefacto** — qué quedó escrito y dónde (`brief.rally_type`, `budget/budget.json`).
- **compuerta** — qué comando lo probó (`validate_budget.py`, `verificar_identidad.py`).
  Solo scripts registrados y existentes: la compuerta se demuestra, no se declara.
  Además debe ser **la compuerta de esa etapa** y el `verificar_fases.py` la corre de
  nuevo: si no es de la fase o no sale en verde, la etapa no cierra.
- **decisión** — `aceptada` o `descartada` por el humano. Sin esto la fase no avanza.
- **construyó** — quién lo produjo (skill o agente).
- **auditó** — quién lo revisó: exactamente lo que el mapa declara en la columna
  «audita». **Debe ser distinto** de quien construyó, y ese auditor debe dejar su
  informe en `audit/NN-auditor.md` (con contenido real, no plantilla). Sin informe la
  fase no cierra, igual que sin compuerta en verde.

La línea es el mensaje entre fases: la etapa siguiente la lee para saber qué hereda.
Si un dato falta, no se escribe la línea: se pregunta y se anota la pregunta abajo.

## Mapa de dependencias

```
fase | etapa      | depende de | construye              | audita
00   | certamen   | -          | profe                  | humano
01   | team       | 00         | propuesta-identidad    | impeccable
02   | challenges | 00         | proponer-retos         | sharktank
03   | solution   | 02         | profe                  | sharktank
04   | impact     | 03         | profe                  | auditar-entregable
05   | multi_ai   | 03         | orquestador            | auditar-entregable
06   | pautado    | 03,04      | profe                  | auditar-entregable
07   | budget     | 03         | presupuesto            | auditar-entregable
08   | resources  | 01         | profe                  | auditar-entregable
09   | canvas     | 07         | profe                  | auditar-entregable
10   | script     | 06,09      | guion-storyboard       | auditar-entregable
11   | webdemo    | 01,09      | publicar-sitio         | impeccable + responsive
12   | timeline   | 10,11      | control-tiempo-entrega | auditar-entregable
```

Regla: ninguna etapa se escribe si una de sus dependencias no tiene artefacto.
`python scripts/verificar_fases.py` lo comprueba y nombra la etapa saltada.

## Preguntas abiertas

Nada definido todavía: `brief.json` está vacío por diseño. La compuerta imprime
qué preguntar en la fase que sigue.

## Registro

| fase | artefacto | compuerta | decisión | construyó | auditó |
|---|---|---|---|---|---|

*(vacío a propósito: ninguna etapa se cierra sin artefacto, compuerta en verde y decisión
humana. Con `brief.json` en blanco no hay etapa que cerrar.)*

## Revisiones del sistema

No son fases del certamen: son auditorías del propio motor. Se registran aquí porque
prueban el mecanismo antes de que exista un proyecto, y porque cada una dejó informe.

| fecha | alcance | construyó | auditó | informe |
|---|---|---|---|---|
| 2026-11-18 | Candado de escritura, orden 409/423, W04, W05 | profe | subagente general (rol auditor) | `audit/sistema-auditor.md` |
| 2026-11-18 | Prueba de novato: contexto cero, primer arranque | subagente general (rol usuario) | profe | `audit/prueba-novato.md` |
| 2026-11-18 | Arranque en copia limpia: dependencias, llave, descargas | subagente general (rol usuario) | profe | `audit/fase-a-arranque.md` |
| 2026-11-18 | Generadores en copia limpia: 23 generadores y validadores | subagente general (rol usuario) | profe | `audit/fase-b-generadores.md` |
| 2026-11-18 | Web demo en copia limpia: identidad, paleta, sitio | subagente general (rol usuario) | profe | `audit/fase-c-webdemo.md` |
| 2026-11-18 | Cadena completa con proyecto de prueba y auditoría de cierre | profe | profe | `audit/informe-auditoria-exhaustiva.md` |
| 2026-11-18 | Medición en navegador real: piso de lectura móvil, caché de la hoja y verificador de fases | profe | navegador (Chrome, instancia limpia) | `audit/g3-390.png`, `audit/g3-1440.png` |
| 2026-11-18 | Recorrido de pestañas a 1440 y 390, y arsenal sobre artefactos reales | profe | navegador + `arsenal.py` en copia con proyecto de prueba | `audit/tab-*.png`, `audit/informe-auditoria-exhaustiva.md` |
| 2026-11-18 | Las trece pestañas medidas con proyecto de prueba; botón de retos sin `onclick` corregido | profe | navegador (Chrome, instancia limpia) | `audit/tab-*-{1440,390}.png` |
| 2026-11-18 | Flujo con reto real en copia aislada: coherencia de cifras y pautado sin marcadores | profe | profe (fixture `rallysistem_lab/auditoria/`) | `rallysistem_lab/auditoria/fixture/final/` |
| 2026-11-18 | Barrido genérico de nombres demo y acentos reales en el pautado | profe | profe (`rallysistem_lab/auditoria/detector_hardcodes.py`) | `rallysistem_lab/auditoria/` |
| 2026-11-18 | Segunda pasada: marcas de ejemplo fuera del kit y teleprompter de muestra vacío | profe | profe (`rallysistem_lab/auditoria/detector_hardcodes.py`) | `rallysistem_lab/auditoria/` |
| 2026-11-18 | Efectos latentes cerrados: coherencia sin ruido, guardas en la suite, orden paleta→presupuesto | profe | `pytest` (366) y `arsenal.py` sobre el fixture | `checks/coherencia.py`, `tests/` |
| 2026-11-24 | Ley de identidad por capa: frontera motor→proyecto con `verificar_frontera.py`, alcance de `DESIGN.md` y `ui-minima.md`, pareja tipográfica por ruta y puente identidad | profe | `pytest` (939) + negativos inyectados en copia temporal | `scripts/verificar_frontera.py`, `scripts/puente_identidad.py`, `tests/test_verificar_frontera.py` |
| 2026-11-24 | Decisión del dueño: `dashboard/entregables/teleprompter.html` es extensión del motor y usa su identidad a propósito; la compuerta lo exime por lista explícita, no por patrón, y otra entrega que importe tokens del proyecto sigue fallando | dueño | `pytest tests/test_verificar_frontera.py` (10) + caso negativo del storyboard | `scripts/verificar_frontera.py` (`EXTENSIONES_MOTOR`) |
| 2026-11-24 | Decisión del dueño: el kit del sistema (`design/`, `site/diseno/`) no es entregable del proyecto y no adopta tokens nuevos; la compuerta informa sus huellas en lugar de fallarlas, y solo la capa proyecto falla | dueño | `pytest tests/test_verificar_frontera.py` (12) + `verificar_frontera.py` exit 0 con 76 INFO | `scripts/verificar_frontera.py` (`capa`, `SISTEMA`), `.agents/rules/frontera-contenido-motor.md` |
| 2026-11-24 | F6: una sola fuente por tema. `AGENTS.md` deja de prometer bloques transversales en las 16 skills (solo las que producen pieza los llevan; el resto apunta a la dueña), se añade «Mapa de dueños» con su compuerta, y las recetas 3D-lite viven en `design/recetas/` + `skills/_comun/recetas-visuales.md` | profe | `pytest` (999) + `probar_diseno.py`, `verificar_frontera.py`, `coherencia.py` en negativo | `AGENTS.md`, `skills/_comun/recetas-visuales.md`, `checks/coherencia.py`, `tests/test_f6_fuentes_unicas.py` |

Lo que encontró la prueba de novato y cómo se cerró:

- **Cerrado después, con autorización** (toca el motor): la descarga no era un cuelgue sino un
  302 al login —`/docs/pautado_draft.docx` exigía sesión y el navegador guardaba la pantalla de
  entrada con extensión `.docx`—. Ahora un documento sin sesión responde 401 en JSON, el botón baja
  el archivo por `fetch` y lo entrega como blob con su nombre, y «Descargar Excel» avisa que hay
  que generar el Excel en vez de dejar un enlace muerto. El otro: lo escrito en la interfaz vivía
  solo en `localStorage`; el espejo de estado ahora copia los campos de identidad, reto, impacto y
  enlaces a `brief.json`, sin borrar lo ya escrito con un campo vacío.
- **Corregido**: `gen_pautado.py` ya no revienta cuando `ods_ids` son números; `validate_budget.py`
  exige una descripción de ≥6 palabras por fila («sensor» solo no pasa); `requirements.txt`
  separa el núcleo de cinco paquetes de lo opcional —`playwright`, `soundfile`, `pdfplumber`—
  que antes se instalaban siempre y bajaban cientos de MB.
- **Corregido en copia aislada** (`rallysistem_lab/auditoria/`): `check-coherencia` ya no cuenta
  códigos de ODS, ids de reto, segundos de acto, cifras con fuente en `research/claims.json` ni
  partidas con URL de `budget/budget.json` como contradicciones del pitch; y `gen_pautado.py`
  acepta `impact_detail` y `prefactibilidad_detail`, para que el usuario redacte esas dos
  secciones en lugar de quedarse con el ODS suelto y el total del presupuesto.
- **Barrido genérico** (`rallysistem_lab/auditoria/detector_hardcodes.py`): busca marcas con guion,
  nombres de persona, municipios concretos y siglas de producto dentro de cadenas, en `scripts/`,
  `checks/`, `dashboard/`, `plantillas/` y `site/`. De 73 hallazgos, la mayoría son precedentes de
  ganadores y vocabulario del certamen; se limpiaron `gen_readme.py` (ciudad y país inventados en
  la portada del README), `app.js` (ciudad piloto `Managua` por defecto y el campo de nombre con
  tres marcas de ejemplo) y la copia suelta del teleprompter, que llevaba un guion de café con
  «Doña Marta» y Jinotega. El pautado ya escribe acentos reales: «Límite», «Categoría», «Desafío»,
  «implementación», «de qué año», «cómo funciona», «por qué aquí sí funciona».
- **Segunda pasada del barrido**: el kit de diseño proponía marcas concretas como ejemplo
  (siete nombres de fantasía) y la copia suelta del teleprompter conservaba un guion de café
  entero; ambas quedaron sin nombres propios. Los 70 hallazgos restantes son precedentes de
  ganadores, ejes del Plan Nacional, etiquetas de candado, `XXXX-XXXX-XXXX` del login y un
  `ROC-AUC` que el detector confunde con marca: ningún dato de proyecto impuesto al usuario.

- **Efectos latentes cerrados**: la coherencia ya no confunde con cifras del pitch la indicación de
  tempo del shotlist, el numeral de lista, el paso entre paréntesis, la etiqueta del acto (`A2`) ni
  el nombre del asset; el teleprompter de muestra y los generadores tienen guarda propia en
  `tests/`, para que una corrección sin efecto rompa la suite en vez de pasar inadvertida. El
  presupuesto avisa en pantalla que sin paleta aprobada el generador se niega a cotizar, y el
  validador explica en español qué significa cada valor de `deliverable_type`.

- **El sitio dibuja cuatro tipos de pieza**: `gen_site.py --tipo` elige landing (los seis bloques
  de siempre), app-móvil (bisel 390×844 y tablero de identidad), web-app (marco de navegador) o
  pieza 3D (visor vacío hasta que exista el GLB). Las plantillas viven en `scripts/templates/`;
  `site/mock_data.json` marca `[SIMULADO]` lo que el plan no declara y queda fuera del área de
  captura. `publish_site.py` rechaza enlaces a `../brand` y a CDN de fuentes: los tokens y los
  woff2 se copian dentro de `site/`, con la licencia OFL registrada en `arsenal.lock.yaml`.

- **Las compuertas de diseño juzgan la pieza, no el motor**: `verificar_identidad.py --tipo`
  lee los valores del sistema propio (radios hasta la escala declarada, sombras por token,
  motion por rol) y exige 4.5:1 a los cinco pares de texto —`text-faint` incluido— sobre las dos
  superficies; el radio de 38 px del bisel pasa en app-móvil y falla en landing. `probar_diseno.py`
  caza morado de IA, glassmorphism, emojis, rejillas de tarjetas clonadas, espaciado fuera de la
  escala, protagonista ausente y estados declarados sin dibujar. `probar_responsive.py` mide la
  pantalla dentro del bisel a 390×844 con táctil y la escena a 1440×900; las capturas van a
  `audit/` por tipo. `gen_palette.py` empuja `text-muted`, `text-faint` y `border-strong` hasta
  pasar el mínimo contra todas las superficies en las tres rutas y las tres direcciones.

Regla de la revisión: la hace alguien distinto de quien construyó, y su veredicto puede ser
FALLA. La del 18 de noviembre encontró un candado huérfano en `publicar_seccion.py` que
dejaba la sección bloqueada quince minutos; se corrigió en el commit siguiente.

## Notas de mantenimiento

- **2026-11-29 — spec de mantenimiento versionada.** El mega prompt del Ingeniero de
  Mantenimiento vive en `docs/AGENT_PROMPT.md` (§1–§7). Manda sobre el código y se
  actualiza solo vía §4. Base de las fases del plan `docs/superpowers/plans/2026-11-29-mantenimiento-rally-studio.md`.
- **2026-11-29 — `scripts/salud.py`.** Checklist de activación en un comando: corre smoke,
  tests y `arsenal.py check-todo` y resume `OK|CON_ADVERTENCIAS|CRITICO`. `--inicio` imprime
  el saludo de §5; el veredicto sale de `estado()`, nunca hardcodeado. También `python arsenal.py salud`.
- **2026-11-29 — `scripts/limites.py`.** Lista negra de contención (no sandbox):
  `puede_ejecutar()` normaliza y rechaza `rm -rf`, `Remove-Item -Recurse`, `DROP`,
  `git reset --hard`, `git push --force`, `format`, `del /f`, `mkfs`. `es_sagrada()` protege
  las cinco rutas intocables. `protocolo_no_se()`/`protocolo_error()` devuelven el texto de §6.
- **2026-11-29 — `scripts/contaminacion.py`.** Escáner de montos, secretos y nombres demo.
  `design/` y `plantillas/` salen limpios (0). `research/` marca 39 montos que son **claims con
  fuente** (permitidos, no contaminación): el escáner es de archivos base, no del corpus.
- **2026-11-29 — `scripts/pivote.py`.** Pivote limpio: `snapshot()` copia el brief a
  `audit/pivots/<sello>_brief.json` sin sobrescribir; `reiniciar_compuertas()` pone los `has_*`
  en `False` conservando el histórico. Modo dual (`brief_alt.json`) aborta con `ValueError`.
- **2026-11-29 — `scripts/llm_log.py`.** Una línea JSON por llamada en `audit/llm_calls.jsonl`
  (append + fsync). Guarda `prompt_hash` (sha256 a 16), nunca el prompt. Costo con
  `TARIFA_USD_POR_MILLON` inyectable.
- **2026-11-29 — `scripts/llm_queue.py`.** Cola en memoria con prioridades P0–P3, aging
  (cada 10 turnos sube nivel) y `backoff_s()` 2/4/8/16/30 (techo 30). `stats()` en ceros sin error.
- **2026-11-29 — `scripts/llm_limite.py`.** Ventana deslizante por usuario y global
  (`RALLY_AI_USER/GLOBAL_RATE_LIMIT`). P0 no se bloquea por el global. `corpus_responde()`
  contesta desde `brain/` sin consumir cuota.
- **2026-11-29 — `scripts/llm_reporte.py`.** Reporte diario (tokens, costo, desglose por agente,
  fallos por rate limit) desde `audit/llm_calls.jsonl`; escribe `audit/llm_resumen_hoy.json`.
  Archivo ausente o fecha sin datos → ceros, exit 0.
- **2026-11-29 — guardas auditadas.** `render_watch.py`: RAM aviso 85 %, pánico 92 %,
  render máx 20 min; `gpu_lock.py`: TTL 25 min, robo por prioridad tras 5 min, slots gpu/cpu/ram=1.
  `heavy_guard.py` gana `puede_por_ram()` (rechaza ≥85 %) y `puede_matar()` (PID < 100 o inexistente
  nunca se mata). `gpu_lock.py` no se modificó (< 50 líneas en otros archivos).
- **2026-11-29 — `scripts/pool_acotado.py`.** Envoltorio de `ThreadPoolExecutor` con techo 8;
  `crear(9)` lanza `ValueError`, `crear(2)` no excede 2 concurrentes.
- **2026-11-29 — `packaging/capas.json`.** Manifiesto core/extensiones/experimental. Blender,
  Vox y Chatterbox quedan en `extensiones`, nunca en `core`; `brain/corpus` va en `descarga_diferida`.
- **2026-11-29 — `scripts/install_extension.py`.** Instala una extensión del manifiesto; extensión
  desconocida o descarga fallida → `ok=False` sin tocar el CORE. `--dry-run` por defecto, `--si` real.
- **2026-11-29 — `scripts/verificar_instalacion.py`.** Preflight: CORE exige 2 GB, Blender 8 GB;
  RAM < 8 GB es aviso (`advertencias()`), nunca bloqueo.
- **2026-11-29 — `scripts/ronda.py`.** Seis rondas de auditoría (verdad, contaminación, frontera,
  fases, dependencias, skills). Repo vacío → P3; hex inyectado en `site/` → P0 con archivo:línea;
  skill con script inexistente → P1. `--todas` escribe `audit/hallazgos/YYYY-MM-DD.md` sin tocar código.
- **2026-11-29 — `scripts/hallazgos.py`.** Ciclo de vida sobre `audit/hallazgos/index.json`.
  P0 abre `docs/incidentes/<fecha>.md`; P3 nunca. `cambiar_estado()` valida el estado.
- **2026-11-29 — `scripts/bloqueos.py`.** Buzón de preguntas al dueño: máximo 3 opciones,
  recordatorio a 2 h y opción conservadora por defecto a 24 h. `puede_notificar()`: avisos
  08:00–22:59; fuera solo pasa un P0.
- **2026-11-29 — `scripts/reporte_semanal.py`.** Reporte semanal (commits, hallazgos por
  severidad, deuda, costo LLM a 6 decimales, tiempo medio de respuesta al dueño) a
  `docs/reportes/YYYY-WW.md`. Sin `audit/` sale en ceros, sin excepción.
- **2026-11-29 — ronda 3 afinada.** En la primera corrida real sobre `site/` marcó 275 P0 falsos:
  `var(--rs-primary, #0866F5)` es patrón de token válido y `site/diseno/` es el kit con paleta
  propia del producto, no identidad ajena. Ahora ignora los fallbacks de `var()` y las carpetas
  con paleta propia (`_PALETA_PROPIA`); un hex literal en el resto del sitio sigue siendo P0.
- **2026-11-29 — cierre del plan de mantenimiento.** 20 tareas / 7 fases completadas. Aceptación:
  smoke 6/6, `pytest tests -q` = 1064 passed, `check-todo` con las 4 REVISAR esperadas de repo
  vacío y PASA en producto/identidad/frontera/diseño, `salud.py` = CON_ADVERTENCIAS,
  `ronda.py --todas` = 0 P0, `llm_reporte.py` en ceros, `git status` sin cambios ajenos al plan.
- **2026-11-29 — Base v2, tarea 0.1 (inventario).** Leído el código real: Playwright ya corre
  en `probar_responsive.py` (no es nuevo), y ningún script adquiere precios hoy — el precio lo
  inventa el agente al llenar `budget.json`, no un `fetch`. `skills/presupuesto` ya exige
  navegador y evidencia pero ningún script lo verifica. Rutas del plan corregidas: viven bajo
  `scripts/` y la skill es `skills/presupuesto`. Detalle en `docs/inventario-base-v2.md`.
- **2026-11-29 — Base v2, tarea 0.2 (cruces).** Mapa de cruces en `docs/cruces-mapa.md`, cubierto
  por `tests/test_cruces_mapa.py`. Huecos para Fase 4: BOM↔presupuesto, materiales 3D↔presupuesto,
  tipo de solución↔sitio↔recorrido. Parciales: cifras de presupuesto↔entregables (hoy se ignoran)
  y claims con URL↔dossier.
- **2026-11-29 — Base v2, tarea 0.3 (reproducción).** `fetch` sobre página dinámica devuelve el
  armazón del SPA sin precios (2058 bytes), el navegador real sí ve `$10.90…`; el agente estima y
  el precio inventado queda en `budget.json`, que `validate_budget.py` no detecta. Baseline en
  `docs/reproduccion-fetch-inventa.md`.


- **2026-11-29 — Fase 3 (video UI).** Capacidades de render (docs/video-ui-capacidades.md);
  contrato de recorrido (shots/recorrido_ui.yaml); captura Playwright real (video_captura.py);
  escena 3D con fallback 2D (video_escena3d.py); montaje final <=120 s con validacion previa
  (video_ui.py, arsenal.py video-ui). Composicion (b) preview por ser ejecutable hoy.
- **2026-11-29 — Fase 4 (cruces y grafo).** cruces_faltantes.tipos_coherentes liga tipo de
  solucion, tipo de sitio y recorrido del video; mapa de cruces pasa a CUBIERTO. Grafo medido:
  0 nodos de audit/, consulta tipica ~7 ms, 19.8% de nodos alcanzables; comunidades huerfanas
  registradas como P3 en docs/grafo-uso.md (no se borra nada).

- **2026-11-29 — Fase 5 (cola 10 concurrentes).** 5.1 YA_CUMPLE: la cola y los limites ya
  resisten 10 usuarios (tests/test_llm_queue_concurrente.py, 15 corridas sin fallo); 5.2 no
  hace falta. 5.3 observabilidad por usuario y proyeccion de costo con aviso P1 por el buzon
  cuando el ritmo supera el presupuesto.

- **2026-11-29 — cierre del plan base v2 (presupuesto, video UI, cruces).** 7 fases / 17 tareas.
  Aceptación: smoke 6/6; pytest tests -q = 1140 passed (0 fallos); check-todo con las 4 REVISAR
  esperadas de repo vacío y PASA en producto/identidad/frontera/diseno/precios; salud.py =
  CON_ADVERTENCIAS; ronda --todas = 0 P0 (ronda 7 de evidencia de presupuesto no añade ruido en
  repo vacío). Reproducción 0.3 re-ejecutada: página con precio cargado por JS → precio real
  C\,250.00 + evidencia PNG en audit/; partida sin fuente → null + [PENDIENTE_VERIFICACION].
  Video UI de fixture (zoom_in + click + orbit_3d) = 6.52 s ≤120 s, paleta vacía porque el
  proyecto aún no aprueba identidad (sin color ajeno).

- **2026-11-29 — plan consolidado de corrección de skills (6 fases / 30 tareas).**
  Fase 0: se separó el plano Rally System del plano Proyecto; la generación de prompts para
  otra IA salió de `publicar-sitio` a `skills/_comun/exportar-a-otra-ia.md`.
  Fase 1: `modelo-3d-blender` gana la Ley del producto primero y el orden obligatorio; se
  fuerza en el shotlist con `plano: producto|contexto` + `depends_on` (`build_shotlist.py`
  falla si una toma de contexto no depende del producto); nuevo `scripts/audit_colisiones.py`
  (AABB, enganchado al paso 12); `coherencia.materiales_ficha_3d` cruza la ficha 3D con el
  presupuesto; protocolo 3D→2D y GLB < 5 MB solo informativo.
  Fase 2: `anexos-3d.md` con árbol de decisión, techo de VRAM < 6 GB, columna trampa común y
  la sección «Lo que no se lee no existe» (contraste ≥ 4.5:1, texturas rosa, protagonista en 3 s).
  Fase 3: `propuesta-identidad` sirve tabla comparativa de las 6 variantes `fx-*` y el humano
  elige; veto de estilos por público; logo con color obligatorio = aviso (se ajusta el fondo).
  Fase 4: `publicar-sitio` reenfocado a la captura (el jurado no abre URLs) y recortado.
  Fase 5: `verificar_producto.py` exige que la pantalla `primero: true` referencie al
  protagonista; G5 liga la captura a la maqueta aprobada.
  Descartado: meta tags/og:image, thumbnail 640×360 como check aparte, GLB como bloqueo.
  Aceptación: smoke 6/6; `pytest tests -q` 1156 passed; check-todo PASA en
  producto/identidad/frontera/diseno/precios (REVISAR solo en repo vacío); ronda --todas 0 P0.
  Hallazgo colateral corregido: `llm_queue` tenía una carrera real (`min`+`remove` sin
  lock) que rompía el drenaje concurrente ~20 % de las corridas; ahora serializado.

- **2026-11-29 — revisión final del plan consolidado.** El subagente revisor encontró 5
  importantes y 5 menores sobre el branch. Se cerraron con test RED→GREEN: `build_shotlist`
  ya no acepta una toma de escena sin `plano` ni un `plano: producto` sin `owner:
  modeler`; `verificar_producto` no se conforma con `protagonista: true` ni con un
  protagonista ajeno; `materiales_ficha_3d` cruza solo por `asset_id`, suma el BOM y
  avisa cuando no hay llave en vez de aprobar en silencio; `audit_colisiones` funciona bajo
  Blender (args tras `--`) y no aprueba con cero piezas; `gen_script` no pisa la
  `shotlist.csv` que compila `build_shotlist`. Menores: lock en `stats`/`backoff`,
  siglas cortas en el protagonista, `fx-*` son cuatro animaciones y las seis variantes son
  `data-style`, y la legibilidad 3D ya no se atribuye a `probar_diseno`.
  Queda pendiente una lista blanca de piezas anidadas por diseño para las colisiones.
  `pytest tests -q`: 1168 passed.

- **2026-12-03 — Fase 2, Ola 0 (desbloqueo).** Tres cosas, sin funciones nuevas.
  1. `TypeError` reproducido en `scripts/validate_brief.py:151` con `ods_ids=[1,2,3]`:
     `", ".join(...)` revienta con "expected str instance, int found". El mismo join
     crudo vivía en `gen_readme.py:57`, `gen_script.py:210`, `gen_canvas.py:90`,
     `gen_challenges_doc.py:170` y `soluciones_motor.py:249` (este último con `" ".join`,
     que falla igual). Arreglo: un solo helper `comun.ods_texto()` sobre `comun.lista_de()`,
     y los seis sitios apuntan ahí. Ningún módulo nuevo: `scripts/comun.py` ya era la
     base compartida.
  2. Regresión: `tests/test_validate_brief.py` cubre `[1,2,3]` y `["1","2","3"]` con la
     misma salida, más la prueba NEGATIVA (monkeypatch que devuelve el join crudo →
     `TypeError`). Comprobado que sin el helper el test falla.
  3. Tasa de locución con una sola fuente. Divergencia real encontrada:
     `verificar_guion.py:33` caía a **130** ppm mientras el tablero y la rúbrica usan
     **135** (`knowledge/rubric_matrices.md:99` da el rango 130-140). El mismo guion
     medía 120,0 s o 115,6 s según la puerta. Ahora `comun.WPM=135`, `WPM_MIN_LOCUCION=130`,
     `WPM_MAX_LOCUCION=140`; `verificar_guion` importa de ahí y `gen_script.PALABRAS_MAX`
     se deriva (260 = 130 ppm × 120 s) en vez de estar copiado. Guardián en
     `tests/test_f6_fuentes_unicas.py::test_la_tasa_de_locucion_tiene_una_sola_fuente`,
     con prueba negativa demostrada (poner 130 en `comun` → el test falla).
  Aceptación: `pytest` completo 1172 passed; `smoke.py` 6/6; `check-todo` REVISAR solo en
  repo vacío (sin brief, sin pautado, sin video), PASA en producto/identidad/frontera/diseno/precios.
  Pendiente que arrastra la Ola 1: `brief.json` no declara `product_type` ni `tipo_pieza`.
