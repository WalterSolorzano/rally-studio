# Auditoría: captura universal de producto (móvil, PC, tienda, 3D)

Fecha: 2026-12-03. Alcance: qué le falta al sistema para planear y capturar
cualquier tipo de producto de rally, no solo la landing por defecto. Todo lo que
sigue está contrastado contra el repo (`file:line`) y contra repositorios
externos con estrella, licencia y fecha de último push reales.

## 1. Resumen ejecutivo

El sistema ya tiene las piezas base: Playwright para navegar y grabar, tres
viewport fijos, una receta de bisel, un compósito de escena y guiones de captura.
Lo que falta es **lo universal**: una matriz de captura por tipo de producto, DPR
real (2x/3x), estados deterministas, tipos que hoy no existen (tienda), y el
despiece/visor 3D más allá del dispositivo.

Hallazgo central: la captura actual se ve suave porque casi todo dispara a
`device_scale_factor=1`; las animaciones y contadores no se congelan antes del
frame; y el tipo `tienda` no existe en la compuerta de producto. Los repos
externos más útiles son `Moh4696/open-3d-skills` (despiece y captura a 60 fps con
reloj virtual) y `google/model-viewer` (visor GLB con póster), ambos MIT/Apache y
activos.

## 2. Qué significa "producto universal"

El mismo motor debe poder planear y demostrar:

| Tipo | Qué se ve | Qué se captura | Estados mínimos |
|---|---|---|---|
| `app-movil` | 3+ pantallas en bisel 390×844 | resumen, detalle, acción/confirmación | vacío, cargando, error, éxito |
| `web-app` | software en uso, 1440×900 | dashboard, tabla, panel de detalle | filtro, selección, sin datos |
| `landing` | propuesta en una toma | hero, 3 puntos, impacto, equipo | hover, foco, menú móvil |
| `tienda` (nuevo) | catálogo y compra | grilla, ficha de producto, carrito, checkout | sin stock, carrito vacío, pago rechazado |
| `pieza-3d` | objeto físico | póster, visor, despiece, escenario | giro, explode, corte, etiqueta |
| `widget` | pieza embebida | contenedor real + responsive | compacto, expandido |

Hoy `scripts/verificar_producto.py:27` declara
`TIPOS = {"app-movil", "web-app", "landing", "pieza-3d", "widget"}`. **No existe
`tienda`**, aunque el objetivo del certamen incluye soluciones de comercio. Un
equipo que declare tienda queda sin estados, sin matriz y sin captura guiada.

## 3. Matriz universal de captura (propuesta)

Una sola tabla de datos (JSON/YAML) que cada script de captura lea, en vez de
viewports hardcodeados:

| Eje | Valores | Regla |
|---|---|---|
| Dispositivo | móvil 390×844, tablet 768×1024, escritorio 1440×900 | DPR 3x móvil, 2x escritorio (`skills/_comun/capturas.md:9`) |
| Navegador | Chromium + WebKit | Chromium ya; WebKit solo para verificar Safari |
| Estado | reposo, hover, foco, vacío, error, éxito | se captura el estado, no el toast de error |
| Movimiento | contador congelado, animación off | frame determinista |
| Marco | bisel de teléfono / chrome de navegador | `design/recetas/bisel-dispositivo.css` ya existe |
| Salida | PNG 2x/3x, GIF de pasos, MP4 ≤120 s | nombre `asset_<shotlist_id>_<descripcion>.<ext>` |
| Validación | sin solape, sin truncado, sin scroll horizontal, sin consola con error | se revisa el PNG, no solo el DOM |

Para tienda, la matriz añade el recorrido de compra completo (4 pantallas) y los
tres estados de fallo que un jurado mira: sin stock, carrito vacío, pago
rechazado. Para 3D, añade la secuencia de despiece: sólido, giro, explode por
etapas, corte, etiquetas con línea guía.

## 4. Diagnóstico del repo (dolor propio, con línea)

1. **Capturas suaves por DPR 1.**
   `scripts/video_captura.py:97-103` crea el contexto sin `device_scale_factor`;
   `scripts/probar_responsive.py:89` igual; `scripts/gen_readme_cerebro.py:330`
   fija `device_scale_factor=1`. La regla del repo exige 2x/3x
   (`skills/_comun/capturas.md:9`). Resultado: el texto se ve sucio al escalar.
2. **Frame no determinista.**
   `scripts/video_captura.py:110` hace `page.screenshot(...)` sin
   `animations="disabled"` ni `caret="hide"`; los contadores pueden salir a medio
   camino. La regla está escrita en `plan.txt:194`, pero no se ejecuta.
3. **Viewports fijos, no configurables.**
   `scripts/video_captura.py:19-20` define solo `_VIEWPORT_MOVIL` y
   `_VIEWPORT_DESK`; `scripts/probar_responsive.py:22` fija tres vistas. No hay
   tablet real ni presets por dispositivo.
4. **Acciones 3D simuladas.**
   `scripts/video_captura.py:71-72` para `zoom_in`, `orbit_3d` y `reveal` solo
   espera 100 ms: el movimiento "lo compone el montaje final". No hay órbita,
   despiece ni cámara real.
5. **Escena 3D limitada al dispositivo.**
   `scripts/video_escena3d.py:1-9` compone el aparato con la pantalla como
   textura y cae a 2D si no hay Blender. No hay visor de GLB ni despiece.
6. **Sin tipo tienda ni estados de compra.**
   `scripts/verificar_producto.py:27` no incluye `tienda`; no hay fixtures de
   catálogo, carrito ni checkout.
7. **Sin regresión visual ni comparación de capturas.**
   No existe BackstopJS ni baseline; `probar_responsive.py:95` solo mide
   desborde y tamaño de fuente. Un cambio de layout que rompe la toma no se
   detecta hasta que un humano mira el PNG.
8. **Sin verificación multi-navegador.**
   Todo corre en Chromium. Safari/WebKit no se prueba; un canvas WebGL puede
   quedar en blanco y nadie lo ve (`Moh4696/open-3d-skills` lo resuelve con
   `site-check`).
9. **La compuerta responsive no cubre todos los tipos y no está enganchada.**
   `scripts/probar_responsive.py:108` acepta solo
   `("landing", "app-movil", "web-app", "pieza-3d")`: faltan `tienda` y `widget`.
   Además `check-todo` no lo ejecuta: una corrida real sobre el sitio del repo daba
   `FAIL movil/tablet/escritorio: consola con 1 error(es)` mientras la compuerta
   `diseno` seguía en PASA. La consola con error está prohibida por `plan.txt:180`.
   **Corregido en P0:** el error era `site/tokens.css` faltante (el stub importaba
   `tokens.css` sin copia local); se copió y la consola quedó limpia. Falta enganchar
   la compuerta a `check-todo` (P1).

## 5. Repos externos evaluados

Todos verificados por API de GitHub el 2026-12-03 (estrella, licencia, último
push). El SHA queda para `arsenal.lock.yaml` cuando se adopte.

| Repo | Estrellas | Licencia | Último push | Qué aporta | Veredicto |
|---|---:|---|---|---|---|
| `Moh4696/open-3d-skills` | 622 | MIT | 2026-11-30 | `skills/exploded-view` (despiece por etapas, x-ray, corte, etiquetas), `skills/frame-capture` (reloj virtual, 60 fps exactos), `skills/site-check` (Chromium+WebKit, varios anchos, canvas en blanco, overflow) | **Adoptar ideas/código** |
| `google/model-viewer` | 8 372 | Apache-2.0 | 2026-12-01 | Web component para GLB con cámara, AR y póster | **Adoptar** para `pieza-3d` |
| `simonw/shot-scraper` | 2 620 | Apache-2.0 | 2026-10-14 | `shot-scraper video` graba desde un storyboard YAML con acciones y pausas | **Adoptar la idea** de storyboard declarativo |
| `garris/BackstopJS` | 7 207 | MIT | 2026-10-10 | Regresión visual con referencia/test/diff y Playwright | **Considerar**, pero pesa Node; preferible un comparador propio de 40 líneas |
| `albertnahas/appshots` | 31 | MIT | 2026-11-22 | Frame + capture + **validate** contra 26 presets de tienda | **Adoptar la validación** de specs de tienda |
| `viticci/frames-cli` | 497 | MIT | 2026-12-02 | Biseles oficiales de Apple, CLI, Python+Pillow | **Descartar**: solo Apple, no aporta a web/Android |
| `sindresorhus/capture-website` | 2 008 | MIT | 2025-10-31 | Capturas con Puppeteer | **Descartar**: ya usamos Playwright directo |
| `microsoft/playwright` | 101 687 | Apache-2.0 | 2026-12-03 | Motor base | **Mantener** (ya es dependencia) |
| `mrdoob/three.js` | 120 176 | MIT | 2026-12-03 | Render 3D | **Mantener** (vía Blender/escena) |
| `kustcl/threejs-procedural-teardown` | 3 | MIT | 2026-11-06 | Skill de teardown procedural | **Descartar por madurez**, la idea ya está en open-3d-skills |

Evidencia leída (no solo metadatos):

- `Moh4696/open-3d-skills/skills/exploded-view/SKILL.md`: "parts slide apart
  along sensible lines, outer shells go ghostly or get cut open, and labels
  follow their parts without ever sitting on top of the model"; expone
  `explode.js` con `Exploder`, `Labels`, `Xray`, `Section`, `Picker`.
- `.../skills/frame-capture/SKILL.md`: reemplaza `performance.now`, `Date.now` y
  `requestAnimationFrame` por un reloj virtual y avanza 1/60 s por frame.
- `.../skills/site-check/SKILL.md`: dispara cada vista y ancho en Chromium y
  WebKit, mide frame time/draw calls/triángulos y detecta canvas en blanco.
- `google/model-viewer/README.md`: "rendering interactive 3D models - optionally
  in AR - easy to do, on as many browsers and devices as possible".
- `simonw/shot-scraper/docs/video.md`: el video se describe como escenas con
  `click`, `wait_for`, `screenshot`, `pause` dentro de un YAML.
- `albertnahas/appshots/README.md`: "Frame, capture, and validate ... 26 built-in
  device presets" y "check dimensions, format, and file size against store
  requirements".
- `garris/BackstopJS/README.md`: "automates visual regression testing ... comparing
  screenshots over time".

## 6. Plan de mejora por prioridad

### P0 — higiene de captura (barato, alto impacto)

1. Añadir `device_scale_factor` por vista (móvil 3, escritorio 2) en
   `video_captura.py`, `probar_responsive.py` y `gen_readme_cerebro.py`.
   **Hecho:** `video_captura.py:101`, `probar_responsive.py:92`,
   `gen_readme_cerebro.py:330`. Verificado en el PNG: 390×844 → 1170×2532 (3x),
   1440×900 → 2880×1800 (2x).
2. Congelar el frame: `page.screenshot(..., animations="disabled", caret="hide")`
   y esperar `document.fonts.ready` antes de disparar.
   **Hecho:** `video_captura.py:107,112`, `probar_responsive.py:63,98`,
   `gen_readme_cerebro.py:332,334`.
3. Extraer la matriz de captura a un solo dato (`design/capturas.json`) y que los
   tres scripts la lean; prohibido volver a hardcodear 390/1440. **Pendiente.**
4. Pruebas negativas: sin `device_scale_factor` el PNG mide 1440×900; con 2x mide
   2880×1800 (una aserción por script). **Hecho para `video_captura`:**
   `tests/test_video_captura.py::test_la_captura_movil_sale_a_3x_y_escritorio_a_2x`
   lee el IHDR del PNG; sin la línea de DPR falla con `assert 390 == (390 * 3)`.

### P1 — cobertura universal

5. Agregar `tienda` a `TIPOS` (`scripts/verificar_producto.py:27`) con sus cuatro
   pantallas y tres estados de fallo; fixture en `rallysistem_sin_bloqueos`.
6. Generador de captura por tipo que recorra la matriz: grilla, ficha, carrito,
   checkout; móvil y escritorio.
7. Comparador de capturas propio (baseline + diff de píxeles) en vez de BackstopJS.
8. Marco de dispositivo y navegador desde `design/recetas/bisel-dispositivo.css`,
   aplicado al PNG, no al DOM.

### P2 — 3D a nivel publicidad

9. Visor `model-viewer` para GLB con `poster` (si no hay GLB, póster técnico SVG,
   como ya prohíbe `plan.txt:173-175`).
10. Secuencia de despiece por etapas (sólido, giro, explode, corte, etiquetas) a
    partir de `exploded-view`; las tomas entran en `script/shotlist.csv` con
    `plano=producto`.
11. Captura a 60 fps con reloj virtual (`frame-capture`) para que el video no
    dependa del GPU del día.
12. Verificación en Chromium y WebKit con detección de canvas en blanco
    (`site-check`).

## 7. Qué se reutiliza y qué se escribe

| Pieza | Reutilizar | Escribir nosotros |
|---|---|---|
| DPR + frame determinista | Playwright (ya) | 3 líneas por script + matriz JSON |
| Matriz por tipo | idea de `appshots` (presets) | `design/capturas.json` + lector |
| Tienda | nada externo directo | tipo, estados y fixture |
| Visor 3D | `model-viewer` vía CDN local | póster y fallback sin GLB |
| Despiece | `exploded-view` (MIT) | adaptación a los tokens del proyecto |
| 60 fps | `frame-capture` (MIT) | integración con `video_ui.py` |
| Multi-navegador | `site-check` (MIT) | enganche a `check-todo` |
| Regresión visual | idea de BackstopJS | comparador mínimo, sin Node |

Regla de frontera: los colores y medidas salen de `brand/palette.json` y
`brand/tokens.css`; ningún repo externo trae su paleta ni su tipografía.

## 8. Testeo inmediato disponible (sin instalar nada)

- `python scripts/probar_responsive.py` mide desborde y fuente en 390/768/1440
  y deja PNG en `audit/<tipo>-<ancho>.png`. Corrida real el 2026-12-03 sobre el
  sitio del repo, después de P0: `movil 390 px scroll 390/390 cuerpo 16 px
  desbordes 0`, igual en tablet y escritorio, y `OK: consola limpia`. PNG medidos:
  `landing-390.png 1170x2532`, `landing-768.png 1536x2048`,
  `landing-1440.png 2880x1800`.
- `python scripts/video_captura.py` requiere shotlist y `base_url`; los tres
  scripts ya corren con Playwright instalado en este repo.
- Fixtures: `rallysistem_sin_bloqueos/site/` (stub actual) sirve para probar la
  matriz; inventar un catálogo de tienda ahí, no en el repo principal.
- Negativas obligatorias antes de dar por buena una adopción: quitar el DPR y
  ver que el PNG baja de tamaño; quitar el congelado y ver que el contador sale
  distinto entre dos capturas.

## 9. Evidencia y fuentes

- Local: `plan.txt:164-176` (§6.3), `plan.txt:187-195` (§6.5),
  `skills/_comun/capturas.md:9,91`, `scripts/video_captura.py:19-20,71-72,97-110`,
  `scripts/probar_responsive.py:22,89,95`, `scripts/gen_readme_cerebro.py:330`,
  `scripts/verificar_producto.py:27`, `scripts/video_escena3d.py:1-9`,
  `design/recetas/bisel-dispositivo.css`.
- GitHub API (2026-12-03): estrellas, licencia y `pushed_at` de cada fila.
- README/SKILL leídos: `open-3d-skills` (exploded-view, frame-capture,
  site-check), `model-viewer`, `shot-scraper/docs/video.md`, `appshots`,
  `BackstopJS`.

## 10. Estado de ejecución

P0 se ejecutó el 2026-12-03: DPR por vista, `document.fonts.ready`, frame congelado
(`animations="disabled", caret="hide"`) y consola limpia (faltaba `site/tokens.css`).
Quedan de P0 solo la matriz única (`design/capturas.json`) y las pruebas negativas
de tamaño. P1 (tipo `tienda`, comparador, marco, enganche a `check-todo`) y P2
(3D: `model-viewer`, despiece, 60 fps, multi-navegador) siguen abiertos.
