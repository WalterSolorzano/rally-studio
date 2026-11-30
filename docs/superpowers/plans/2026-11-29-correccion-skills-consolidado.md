# Plan consolidado de corrección de skills

> **Para el agente ejecutor:** SUB-SKILL `superpowers:executing-plans`. Pasos con `- [ ]`.
> Este plan **unifica** las dos rondas anteriores (correcciones por skill + separación Rally System/Proyecto + eficiencia 3D) en un solo documento. No hay planes aparte.

**Meta:** corregir 5 skills/archivos aplicando las decisiones aceptadas, con tres ejes: (1) separar el plano **Rally System** del plano **Proyecto**; (2) hacer **forzada** la eficiencia 3D "producto primero, contexto después"; (3) blindar legibilidad y detección de fallos silenciosos.

**Principio rector:**
1. **Leer antes de tocar.** Son correcciones a skills existentes, no features nuevas. Nada de reescribir sin leer.
2. **Recortar antes que añadir.** Si una línea en el SKILL.md o una regla en un verificador existente basta, no crear script nuevo.
3. **No crear skills nuevas.** Todo va a archivos existentes o a verificadores que ya existen (`verificar_identidad.py`, `probar_diseno.py`, `verificar_producto.py`, `build_shotlist.py`, `coherencia.py`).
4. **El jurado no abre URLs.** Solo ve video + DOCX. Ninguna compuerta puede depender de que alguien visite el sitio.
5. **Una sola fuente por tema** (regla F6): si una regla ya vive en un verificador o en `_comun`, los demás apuntan a ella, no la duplican.

**Restricciones:**
- NO tocar sin consulta: `brand/tokens.css`, `scripts/verificar_frontera.py`, `skills/orquestador/SKILL.md`, `AGENTS.md`, `arsenal.lock.yaml`.
- Cada cambio de regla verificable = test en `tests/` que falla sin el cambio y pasa con él.
- Commits en español, Conventional Commits, un cambio lógico por commit.
- `brief.json` vacío es válido; cero datos inventados.

---

## Decisiones ya resueltas (no se vuelven a preguntar)

1. **"Generación de prompts para otra IA"** es del **agente que despliega todo al inicio** (el que instala skills, arranca el sistema). **Se saca de `publicar-sitio`** y se mueve a un compartido; no se mezcla con la publicación del proyecto.
2. **"Producto primero" va FORZADA**, no como recomendación: se exige en el shotlist vía `depends_on`, con validación que falla la compilación si no se cumple.

---

## Fase 0 — Separación Rally System ↔ Proyecto (transversal, va primero)

**Archivos:** `skills/publicar-sitio/SKILL.md`, nuevo `skills/_comun/exportar-a-otra-ia.md`, revisión ligera del resto.

- [ ] **0.1 — Mover "Generación de prompts para llevar el sitio a otra IA" FUERA de `publicar-sitio`.** Crear `skills/_comun/exportar-a-otra-ia.md` con esa sección íntegra, encabezada como herramienta del **agente de despliegue** (el que instala skills y arranca el sistema), no del proyecto. Borrarla por completo de `publicar-sitio` (no dejar la sección ahí).
- [ ] **0.2 — Desambiguación en `publicar-sitio`.** Línea al inicio: *"Esta skill publica la web demo del PROYECTO del equipo. Rally Studio (el workbench) se despliega aparte; la exportación a otra IA vive en `skills/_comun/exportar-a-otra-ia.md`."*
- [ ] **0.3 — Barrido ligero de planos.** Recorrer las skills y etiquetar/mover cualquier contenido de Rally System (utilidades meta, despliegue del workbench) que esté mezclado con reglas del entregable. Sin reescribir: solo marcar o mover lo que esté en el plano equivocado.
- [ ] **0.4 (check):** `publicar-sitio` ya no contiene la sección de prompts; `skills/_comun/exportar-a-otra-ia.md` existe y es autocontenido.
- [ ] **0.5:** Commit `docs: separar plano Rally System del plano Proyecto`.

---

## Fase 1 — `modelo-3d-blender`: "Producto primero" FORZADA (PRIORIDAD)

**Archivos:** `skills/modelo-3d-blender/SKILL.md`, `references/detalle.md`, `scripts/build_shotlist.py`, `shots/*.yaml` (convención), skill de guion/storyboard, `tests/`.

### 1A — La ley y el orden (documentación)
- [ ] **1.1 — "Ley del producto primero" + antipatrón.** Agregar al inicio de la skill (tras "Cuándo usarla"):
  > *El producto es el protagonista; escenario, cámara y luz son contexto que lo sirve. NUNCA se construye contexto antes de tener el producto modelado y validado.* **Antipatrón prohibido:** abrir Blender por el escenario, la cámara o la luz cuando el producto aún no existe — estás puliendo un escenario vacío y luego re-encuadrarás, re-iluminarás y re-escalarás (trabajo doble). Si la toma no tiene el producto especificado y validado, DETENTE y pregunta; no montes escena.
- [ ] **1.2 — Orden obligatorio.** Agregar la secuencia explícita antes de tocar escenario/cámara/luz:
  1. PREGUNTAR todo del producto (qué es, medidas, materiales, qué comunica, a qué `rubric_item` responde).
  2. COMPROBAR contra `brief.json`, `budget/bom.csv`, `research/claims.json`. Nada a ojo, nada inventado.
  3. VALIDAR la ficha técnica (`blender/ficha_<shot_id>.md`); sin ficha aprobada Blender no abre.
  4. PLANEAR el video: el shot debe tener escenario, corte y cámara definidos en `shots/*.yaml`, derivados del guion.
  5. Modelar SOLO el producto.
  6. Validar el producto (auditoría geométrica + proporciones vs `bom.csv`).
  7. SOLO ENTONCES: escenario + cámara + luz, al servicio del shot ya planeado.

### 1B — Forzarlo en el shotlist (código + test)
- [ ] **1.3 — Regla forzada en `build_shotlist.py`.** Toda toma de **escena/cámara/luz** (contexto) debe declarar `depends_on` hacia la toma del **producto**. Si una toma de contexto no depende de un producto, `build_shotlist.py` **falla la compilación** con mensaje claro. Si el esquema de `shots/*.yaml` no distingue producto de contexto, agregar la convención mínima necesaria (campo o sufijo) y documentarla.
- [ ] **1.4 (test):** `tests/test_shotlist_producto_primero.py` — fixture con toma de escena SIN `depends_on` al producto → `build_shotlist.py` falla (rojo); con `depends_on` correcto → compila (verde).
- [ ] **1.5 — Refuerzo en `pre_render_check.py`** (ya valida `depends_on` en `integrado`): documentar que, gracias a 1.3, una toma de contexto no puede renderizarse si el producto no está `integrado`. Solo documentación si ya se cumple; tocar código solo si hace falta.
- [ ] **1.6 — Línea en la skill de guion/storyboard:** cada shot declara escenario, corte y cámara; las tomas de contexto declaran `depends_on` a la toma del producto.

### 1C — Las demás mejoras 3D aceptadas
- [ ] **1.7 — Plegar criterios de cámara DENTRO del tier `revisar`** (no crear paso nuevo). Ampliar el paso 9 con la verificación de encuadre: (a) producto ocupa 60–80 % del frame, (b) nada esencial cortado en bordes, (c) la luz no quema el material protagonista, (d) el fondo no compite. El bucle de crítica (paso 10) usa estos criterios.
- [ ] **1.8 — Script de colisiones.** Crear `scripts/audit_colisiones.py <blend_file>`: exporta bounding boxes y reporta pares que se intersectan. Enganchar al paso 12 (auditoría geométrica): si hay colisión, el render `final` no se lanza. Test: dos cajas que se atraviesan → detecta; separadas → limpio.
- [ ] **1.9 — Cruce materiales ficha ↔ presupuesto.** En `checks/coherencia.py`: si existe `blender/ficha_<shot_id>.md` y `budget/budget.json`/`bom.csv`, los materiales de la ficha deben coincidir con las partidas. Ficha "aluminio" vs presupuesto "plástico" → P1. Test rojo→verde.
- [ ] **1.10 — Protocolo transición 3D→2D.** En el paso 10: si tras 2 vueltas no convence, (a) documentar en la ficha qué no se logró, (b) proponer al director alternativa 2D, (c) si acepta, la toma cambia `owner: modeler` → `owner: designer`, (d) anotar tiempo en `blender/horas_3d.csv`.
- [ ] **1.11 — GLB solo informativo.** Nota en `detalle.md`: "si va a la web, apunta a <5 MB; si lo supera, decimar texturas a 1K. Informativo, no bloqueante (la calidad manda y el sitio solo se ve en el video)." NO agregarlo a `pre_render_check.py` como fallo.
- [ ] **1.12 (check):** `pytest tests/ -q` verde; `build_shotlist.py` compila el shotlist real; `pre_render_check.py` sobre un shot de fixture sale 0.
- [ ] **1.13:** Commits separados: `feat(3d): producto primero forzado en shotlist` y `docs(3d): ley producto primero, criterios camera, colisiones, cruce materiales, salida 2D`.

---

## Fase 2 — `anexos-3d.md` (3 mejoras + blindaje de legibilidad)

**Archivos:** `skills/modelo-3d-blender/anexos-3d.md`.

- [ ] **2.1 — Árbol rápido de decisión** al inicio de "Caja de herramientas 3D": producto con medidas del BOM → `cad-sketcher`+`node-wrangler`; edificio/infraestructura → `bonsai` o `building-tools`; contexto geográfico real → `blendergis`/`blosm`; personas → `mpfb2`; va a la web → `gltf-export`; luz exterior → `sun-position`; si no cae en ninguno → `node-wrangler`+`polyhaven`.
- [ ] **2.2 — Techo de VRAM.** En "Rendimiento": si `env.json` declara VRAM < 6 GB, nunca fluidos, partículas > 1000, subdivision > 3 niveles, ni texturas > 2K; el `draft` debe completar sin OOM.
- [ ] **2.3 — Columna "Trampa común"** en la tabla de plugins: `cad-sketcher` (no restricciones en cadena), `bonsai` (IFC no es malla normal, sin booleanos directos), `blendergis` (solo zonas < 1 km²), `decimate` (verificar silueta antes de aplicar), `blosm` (ciudad entera congela).
- [ ] **2.4 — Blindaje de legibilidad y fallos silenciosos** (refuerzo principal). Nueva subsección "Lo que no se lee no existe", checklist que el render/captura pasa ANTES de declararse entregable:
  - Texto/rótulo legible: tamaño mínimo relativo al frame, contraste ≥ 4.5:1 contra su fondo, sin clipping.
  - Nada "invisible": ningún elemento con color igual al fondo, ni opacidad que lo borre, ni texto detrás de otro.
  - Nada "roto sin aviso": texturas que no cargaron (rosa/magenta en Blender = textura ausente), íconos vacíos, etiquetas sin contenido.
  - Todo elemento protagonista identificable en 3 segundos.
  - Regla: si un elemento no comunica qué es, o se arregla o se quita; no se deja "porque está ahí".
- [ ] **2.5 (check):** el archivo sigue coherente con `SKILL.md` (sin contradicciones de tiers ni plugins).
- [ ] **2.6:** Commit `docs(anexos-3d): arbol de decision, techo vram, trampas y blindaje de legibilidad`.

---

## Fase 3 — `propuesta-identidad` (2 entradas + 1 aviso suave)

**Archivos:** `skills/propuesta-identidad/SKILL.md`, `references/detalle.md`, `scripts/verificar_identidad.py` (si aplica), `tests/`.

- [ ] **3.1 — Criterio "cuál gana" entre las 6 variantes `fx-*`.** En la verificación del thumbnail: de las 6 se descartan las que fallen contraste o margen <6 %; de las restantes se sirve al buzón una tabla con (a) contraste medido, (b) legibilidad a distancia de proyector, (c) coherencia con el tono. **El humano elige; la skill no decide.** Sin tabla servida no hay aprobación.
- [ ] **3.2 — `PROJ_STYLES` valida contra el público.** Antes de recomendar estilo, cruzar con `brief.json` → `audience`: público rural/comunitario veta `premium` y `experimental` salvo petición explícita; público institucional/gobierno veta `juvenil` y `experimental`. Regla en `detalle.md`; si `PROJ_STYLES` vive en `design/kit.js`, dejarla como criterio de recomendación (no reescribir el catálogo).
- [ ] **3.3 — Logo inaccesible como aviso, no bloqueo.** En `detalle.md`: si el color del logo es obligatorio y no pasa contraste, se ajusta el FONDO (no el logo); si ningún fondo funciona, el color pasa a `ac2` decorativo sin texto encima. Nunca alterar el logo sin permiso. Aviso/guía, no compuerta que falle `check-todo`.
- [ ] **3.4 (check):** `verificar_identidad.py` sigue dando `OK`; `pytest tests/test_verificar_identidad*.py -q` verde. Si se agregó lógica al script, test nuevo rojo→verde.
- [ ] **3.5:** Commit `docs(propuesta-identidad): eleccion fx-*, veto por publico y aviso de logo`.

---

## Fase 4 — `publicar-sitio` (recortar + reenfocar a la captura)

**Archivos:** `skills/publicar-sitio/SKILL.md`. (La sección de prompts ya salió en Fase 0.)

- [ ] **4.1 — Reencuadre explícito.** Línea de contexto: *"El jurado no abre URLs: el sitio existe para ser capturado en el video y como prueba de que el prototipo funciona. La compuerta de calidad es que se vea bien en la captura, no que cargue rápido para un visitante."*
- [ ] **4.2 — Recortar lo innecesario.** Quitar/condensar lo que no sirva a ese propósito (consejos asumidos de "visitantes reales", performance para tráfico, SEO). **NO agregar meta tags / og:image** (descartado). La sección de prompts ya no está (Fase 0).
- [ ] **4.3 — Compuerta de calidad = la captura.** Reforzar que la captura post-publicación (`audit/site/<sha>.png`) es la que vale: debe verse bien (protagonista claro, tipografía legible, consola sin errores). Apunta al blindaje de legibilidad de la Fase 2 (no lo duplica).
- [ ] **4.4 — Puente con el video.** Línea: las capturas para el video salen del sitio publicado/verificado y corresponden al mismo estado (nada de capturar una versión y publicar otra).
- [ ] **4.5 (check):** el SKILL.md queda más corto o igual; las 5 compuertas de diseño siguen listadas y apuntando a sus dueñas.
- [ ] **4.6:** Commit `docs(publicar-sitio): reenfocar a captura para video y recortar`.

---

## Fase 5 — `propuesta-producto` (se activa)

**Archivos:** `skills/propuesta-producto/SKILL.md`, `scripts/verificar_producto.py`, `tests/`.

- [ ] **5.1 — Protagonista no-faltante.** `verificar_producto.py` exige que `protagonista` esté declarado y que la primera pantalla (`primero: true`) lo referencie. **No** medir dominancia visual. Test rojo→verde.
- [ ] **5.2 — Captura = maqueta aprobada.** Línea en G5: las capturas de `audit/` corresponden a la maqueta aprobada en G2 (mismo estado), no a una versión posterior.
- [ ] **5.3:** Commit `feat(propuesta-producto): protagonista obligatorio y captura ligada a maqueta`.

---

## Fase 6 — Verificación cruzada y cierre

- [ ] **6.1 — Legibilidad como regla compartida.** Confirmar que el blindaje de legibilidad (Fase 2) tiene un solo dueño: si `probar_diseno.py` ya caza parte (espaciado, protagonista ausente), los SKILL afectados dicen "ver también `probar_diseno.py`" en vez de repetir la regla (regla F6).
- [ ] **6.2 — Suite completa:** `python smoke.py` → 6/6; `python -m pytest tests -q` → 0 fallos; `python arsenal.py check-todo` → verde salvo REVISAR esperados de repo vacío.
- [ ] **6.3 — `ronda.py --todas`** → 0 P0 (los cambios de docs no deben generar hallazgos).
- [ ] **6.4 — `git status`** limpio o solo cambios ajenos documentados.
- [ ] **6.5:** Entrada de cierre en `docs/bitacora_fases.md` con qué se cambió por skill y qué se descartó.

---

## Orden y dependencias

```
Fase 0 (separación)      → primero (mueve contenido antes de editar publicar-sitio)
Fase 1 (3D primero)      → PRIORIDAD; independiente tras Fase 0
Fase 2 (anexos 3D)       → independiente
Fase 3 (identidad)       → independiente
Fase 4 (publicar-sitio)  → requiere Fase 0 (ya sin la sección de prompts) y se apoya en Fase 2
Fase 5 (producto)        → independiente; refuerza Fase 1
Fase 6 (verificación)    → al final, requiere todo lo anterior
```

**Riesgo:** bajo en general (casi todo es edición de SKILL.md y reglas en verificadores existentes). Lo único con código nuevo real:
- `build_shotlist.py` (regla forzada, Fase 1.3) — **el cambio más delicado**, con test.
- `scripts/audit_colisiones.py` (Fase 1.8).
- Cruce de materiales en `coherencia.py` (Fase 1.9).
- `verificar_producto.py` (Fase 5.1).
Todos con test rojo→verde.
