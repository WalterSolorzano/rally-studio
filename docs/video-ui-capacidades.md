# Capacidades de render existentes para el video UI

Inventario previo a construir el video UI (Fase 3, Tarea 3.1). Nada se codea
hasta saber qué ya produce calidad.

## Lo que ya existe y funciona

### Render 3D real — `skills/modelo-3d-blender/`

| Tier | Motor | Resolución | Techo |
|---|---|---|---|
| `draft` | EEVEE | 50 % | ≤ 5 min |
| `revisar` | EEVEE | 100 % | ≤ 20 min |
| `final` | Cycles | — | solo pasado `render_final_%` (~75 %) del tiempo del rally |

- Guardia de GPU: `scripts/gpu_lock.py` (`acquire/release/status/run`) — un
  proceso a la vez, lock vivo en `%TEMP%/rally_render.lock`.
- Monitor: `scripts/render_watch.py` — corta renders > 20 min, avisa RAM a
  85 % y pánico a 92 %. No se modifica (protegido).
- Ficha técnica obligatoria antes de abrir Blender (`blender/ficha_<shot>.md`),
  dimensiones desde `budget/bom.csv`, auditoría geométrica antes del `final`.

### Recetas CSS 3D-lite — `design/recetas/`

| Archivo | Da | Uso |
|---|---|---|
| `bisel-dispositivo.css` | marco de teléfono/ventana | envolver la pantalla del producto |
| `capas-atmosfera.css` | planos de color en profundidad | fondo de escena / cabecera |
| `esfera-volumetrica.css` | cuerpo redondo con luz | dato u objeto protagonista |
| `halo-suave.css` | separa la pieza del fondo sin caja | figura principal |
| `planos-horizonte.css` | suelo en perspectiva | pie de escena |
| `anillo-progreso.css` | avance circular | métrica animada |

Ninguna usa morado ni glassmorphism; todas son CSS puro (`var()`), sin GPU.

### Captura de pantalla real — `scripts/probar_responsive.py`

- Playwright + Chromium (vía `scripts/navegador.py` de Fase 1).
- Viewports: `(390, 844, 'movil')`, `(768, 1024, 'tablet')`, `(1440, 900, 'escritorio')`.
- Escribe PNG en `audit/`. Base directa para grabar el recorrido (Tarea 3.3).

## Decisión de composición (Paso 2)

El plan ofrece (a) Blender del dispositivo + pantallas reales dentro, o
(b) solo Playwright con efectos. **Ruling:** (a) es la pieza final de calidad
publicitaria; (b) es la ruta ejecutable hoy.

Motivo medible: en esta máquina **Blender no está en el PATH** y **ffprobe no
está en el PATH**; sí hay `imageio_ffmpeg` (trae un `ffmpeg` usable) y
Playwright/Chromium instalados. Por tanto:

- La tubería **ejecutable y testeable ahora** es `video_captura.py`
  (Playwright, graba video nativo) → `video_ui.py` (montaje con el `ffmpeg` de
  `imageio_ffmpeg`, validación de duración parseando el `Duration:` de
  `ffmpeg -i`). Es la ruta (b).
- `video_escena3d.py` (ruta (a), Blender) se implementa contra el CLI de
  Blender y **se salta con aviso** cuando Blender no está instalado; sus tests
  se marcan para no bloquear la suite rápida. Cuando el dueño instale Blender,
  la misma función produce la escena 3D con la pantalla real como textura.
- El entregable nunca depende de Blender para existir: sin Blender sale la
  versión (b); con Blender se antepone la escena (a) al montaje.

Costo si me equivoco: la pieza final queda en calidad (b) hasta que se instale
Blender; no hay render 3D real en este entorno. Se anota en la bitácora.
