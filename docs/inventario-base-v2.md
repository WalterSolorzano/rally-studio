# Inventario de capacidades existentes — Base v2

> Tarea 0.1 del plan `2026-11-29-base-v2-presupuesto-video-cruces`.
> Regla del plan: **PRIMERO comprobar.** Toda fila de aquí se leyó del código real,
> no de la memoria del plan. Sólo `NO_CUMPLE` y `CUMPLE_PARCIAL` justifican código
> nuevo; `YA_CUMPLE` no se toca.

Fecha del inventario: 2026-11-29. Base: `main`, 1064 tests recogidos.

## Rutas reales vs. rutas del plan

El plan cita varios archivos en la raíz del repo; en el código viven bajo `scripts/`.
Corregido aquí y usado en todo el resto del trabajo:

| El plan dice | Ruta real |
|---|---|
| `validate_budget.py` | `scripts/validate_budget.py` |
| `gen_site.py` | `scripts/gen_site.py` |
| `probar_responsive.py` | `scripts/probar_responsive.py` |
| `skills/dinero/` (skill de presupuesto) | `skills/presupuesto/` |
| "MCP navegador browse en `opencode.json`" | `opencode.json` trae **Playwright MCP** (`enabled: false`) y **blender-mcp** (`enabled: true`); no existe un MCP "browse". |

## Tabla de inventario

| Módulo | Qué hace hoy | Entradas | Salidas | Le falta para el plan | Estado |
|---|---|---|---|---|---|
| `opencode.json` | Config de MCP del despliegue | — | Servidores MCP | Playwright MCP está deshabilitado; no hay registro de un MCP "navegador" instalable | NO_CUMPLE |
| `scripts/llm_queue.py` | Cola LLM en memoria: prioridad P0–P3, aging (`esperas//10` sube rango), backoff exponencial techo 30 s | `agente`, `prioridad` | `Ticket`, `stats()` | Sin `threading.Lock`; el ticket no lleva identidad de **usuario** (sólo `agente`); sin persistencia | CUMPLE_PARCIAL |
| `scripts/llm_limite.py` | Ventana deslizante en memoria por usuario y global; P0 nunca se bloquea; `corpus_responde()` lee `brain/` | `usuario`, `prioridad` | `(permitir, espera_s)` | Sin `threading.Lock` (10 hilos concurrentes pueden pisar la lista); persistencia a SQLite sólo enunciada | CUMPLE_PARCIAL |
| `scripts/llm_reporte.py` | Reporte diario desde `audit/llm_calls.jsonl`: tokens, costo 6 decimales, por agente, fallos | `ruta`, `fecha` | `hoy() -> dict` | Falta `por_usuario()` y `proyeccion()` (Fase 5.3) | CUMPLE_PARCIAL |
| `checks/coherencia.py` | Extrae cifras de guion/narración/pautado/sitio y compara entre fuentes; **excluye** cifras de claims y de presupuesto del cruce | textos, `.docx`, `claims.json`, `budget.json` | hallazgos `{gravedad, que, hacer, numero}` | Las cifras de presupuesto hoy se **ignoran** (no se cruzan): no valida que el guion cite el costo correcto ni que la partida exista en el BOM | CUMPLE_PARCIAL |
| `checks/campo_chars.py` | Límite de caracteres por campo del pautado | docx, plantilla, evento | conteo por campo | — (ya cumple su fin) | YA_CUMPLE |
| `checks/duracion.py` | Regla oficial de duración (≤120 s) sobre artefactos | archivos | veredicto | — | YA_CUMPLE |
| `scripts/validate_budget.py` | Valida `budget/budget.json`: URL real obligatoria, fecha, descripción ≥6 palabras, banda de precio sólo avisa, detecta flete/arancel | `budget.json`, `brief.json` | SALIDA texto; exit 1 si error | No conoce `fuente_url`/`evidencia`/`verificado`; no distingue fila `[PENDIENTE_VERIFICACION]` de precio inventado | CUMPLE_PARCIAL |
| `scripts/gen_budget.py` | Escribe `budget/budget.xlsx` desde `budget.json` + `dashboard/data/state.json`; exige paleta aprobada | `budget.json`, `state.json`, `brand/palette.json` | xlsx | No adquiere precios (ni debe: el precio lo pone la página). Hay que añadir los 3 campos de fuente al esquema | CUMPLE_PARCIAL |
| `scripts/gen_site.py` | Construye el sitio por `--tipo` (`construir_maqueta(tipo, brief)`): landing, app-movil, web-app, pieza-3d | `brief.json`, claims, presupuesto | HTML/CSS | — (el video UI lo consume; no se toca) | YA_CUMPLE |
| `scripts/probar_responsive.py` | **Usa Playwright directo** (`sync_playwright`); captura 390/768/1440, mide desborde y mide el bisel/pantalla del móvil | URL/`site/index.html` | capturas en `audit/`, veredicto | Es la base del capturador de video (3.3) y prueba de que Playwright ya corre en Python | YA_CUMPLE |
| `scripts/build_shotlist.py` | Lee `shots/*.yaml` y escribe `script/shotlist.csv` con columnas base + coordinación, cruza BOM | `shots/`, `bom_path` | `shotlist.csv`, errores | Falta el contrato de **recorrido UI** (`tipo_vista`, `accion`, `selector`, `transicion`) | CUMPLE_PARCIAL |
| `scripts/install_extension.py` | Instala una extensión de `packaging/capas.json`; `--dry-run` por defecto, no-op si falla un paso | nombre, ejecutor | dict `{ok, pasos, error}` | Un solo paso por entrada; no soporta secuencia pip→binarios→MCP→verificación | CUMPLE_PARCIAL |
| `packaging/capas.json` | Manifiesto core/extensiones/experimental con tamaños y `red` | — | manifiesto | Falta la extensión `navegador` | CUMPLE_PARCIAL |
| `scripts/gpu_lock.py` | Lock de un proceso GPU a la vez | — | lock | — (NO tocar salvo bug P0) | YA_CUMPLE |
| `scripts/render_watch.py` | Vigila el render y su techo de 20 min | — | estado | — | YA_CUMPLE |
| `skills/presupuesto/SKILL.md` | **Ya exige** navegador real (browser MCP) y PNG de evidencia en `budget/shots/<id_fila>.png`; "sin navegador, detente" | — | instrucciones | Es sólo prosa: ningún script verifica que la evidencia exista. Hay que darle la compuerta (2.2) | CUMPLE_PARCIAL |
| `skills/modelo-3d-blender/SKILL.md` | Pipeline 3D: ficha técnica, tiers, GLB, `gpu_lock`, `pre_render_check` | — | instrucciones + scripts | — (el video 3D lo reutiliza; no se toca) | YA_CUMPLE |
| `scripts/moneda.py` | Contexto de moneda (NIO/USD), `costo_unitario`, `costo_unitario_usd`, `formato` | item, brief | números/formato | — | YA_CUMPLE |
| `scripts/navegador.py` | **No existe** | — | — | API única de navegación + `buscar_precio` (Fase 1.3) | NO_CUMPLE |
| `shots/recorrido_ui.yaml` | **No existe** (sólo `shots/.gitkeep`) | — | — | Contrato de recorrido UI (Fase 3.2) | NO_CUMPLE |
| `scripts/video_captura.py` | **No existe** | — | — | Capturador Playwright del recorrido (Fase 3.3) | NO_CUMPLE |
| `scripts/video_escena3d.py` | **No existe** | — | — | Escena 3D del dispositivo (Fase 3.4) | NO_CUMPLE |
| `scripts/video_ui.py` | **No existe** | — | — | Montaje final ffmpeg ≤120 s (Fase 3.5) | NO_CUMPLE |

## Conclusión de la Fase 0.1

- **Ya existe y no se toca:** `gen_site.py`, `probar_responsive.py`, `gpu_lock.py`,
  `render_watch.py`, `moneda.py`, `skills/modelo-3d-blender`, `checks/campo_chars.py`,
  `checks/duracion.py`.
- **Se extiende (no se reescribe):** `llm_queue.py`, `llm_limite.py`, `llm_reporte.py`,
  `coherencia.py`, `validate_budget.py`, `gen_budget.py`, `build_shotlist.py`,
  `install_extension.py`, `packaging/capas.json`, `skills/presupuesto` (sólo se le da compuerta).
- **Se construye nuevo:** `scripts/navegador.py`, extensión `navegador` y su instalador,
  `shots/recorrido_ui.yaml`, `scripts/video_captura.py`, `scripts/video_escena3d.py`,
  `scripts/video_ui.py`, `checks/precios_sin_fuente.py`.

Hallazgo relevante para la Fase 2: **ningún script adquiere precios hoy.** `gen_budget.py`
sólo formatea lo que ya está en `budget.json`; el precio lo inventa el agente al escribir
esa semilla. Por eso el fallo no está en un `fetch` de código sino en la falta de una
compuerta que exija evidencia. La Fase 2 construye esa compuerta.
