---
name: propuesta-identidad
description: Convierte el nombre, logo o una idea del equipo en propuestas de identidad visual (paleta, tipografías, tokens, dirección de logotipo). Úsala cuando el usuario no tiene marca, no le gusta la que tiene o pide que la interfaz se vea mejor.
---

# Propuesta de identidad visual

**Veto de redacción:** el texto pasa por `skills/_comun/patrones-ia.md`. Palabra o frase de esa lista se cambia por el dato o se borra; `scripts/verificar_identidad.py` (G4) lo comprueba en `state.json`.

## Navegador obligatorio (browser MCP)

La foto real y la verificación visual **no se hacen sin el navegador**.

1. La foto de la problemática se busca y se descarga **desde la página real** de
   Unsplash o Pexels, abierta en el navegador MCP; se registra autor y URL.
2. Verifica las **6 variantes `data-style`** (`editorial, mapa, bold, minimal, poster,
   diagonal`) **a 1280×720** abriendo `/design/` en el navegador y capturando cada una:
   contraste, margen ≥6 % y texto legible. El movimiento del hero (`fx-*`) es otro
   juego: solo hay `fx-foco, fx-zoom, fx-barrido, fx-blur`.
3. Sin captura no hay aprobación del thumbnail.
4. Si el navegador MCP no está conectado, detente y pide instalar la extensión y
   abrir la sesión.
5. `handoff` solo para login/2FA; nunca resuelvas captchas.

### Elección entre las 6 variantes `data-style`

De las seis (`editorial, mapa, bold, minimal, poster, diagonal`) se descartan las que
fallen contraste (< 4.5:1) o margen < 6 %. De las restantes se sirve al buzón
(`--tab team --slot main`) una tabla con (a) contraste medido, (b) legibilidad a
distancia de proyector y (c) coherencia con el tono. **El humano elige; la skill no
decide.** Sin tabla servida no hay aprobación del thumbnail.

## Cuándo usarla

- El equipo no tiene logo, paleta ni tipografías.
- El usuario dice "no me gusta cómo se ve" o "propón una identidad".
- Hay un logo y hace falta derivar el resto del sistema.

No la uses para el dossier de soluciones ni para contenido de retos: eso es
`dossier-soluciones`.

## Procedimiento

1. **Primera pregunta, siempre: ¿ya existe una paleta aprobada?** Lee
   `brand/palette.json` y `brand/tokens.css` y pregúntalo explícito. Si ya hay
   paleta aprobada, se usa esa y aquí solo se verifica contraste y tokens; no se
   propone otra.
2. Haz las preguntas de diseño antes de proponer: nombre del proyecto, a qué se dedica,
   público, tono (sobrio / cálido / técnico), si hay logo o color obligatorio y en qué
   dispositivo se verá. Si el usuario ya las respondió en la conversación, no las repitas.
3. La paleta se deriva **del reto**, no del logo. `python scripts/gen_palette.py` lee
   `brief.json` (`challenge_title`, sector, ciudad) y propone tres rutas A/B/C con el
   contraste WCAG de cada una. El logo, si existe, solo ajusta el ancla: nunca la define.
4. Sirve las **tres rutas** al buzón (`--tab team --slot main`) con su contraste impreso.
   El humano compara y elige una. Sin elección no se escriben tokens.
5. Aprobación explícita: `python scripts/gen_palette.py --ruta B --si`. Solo entonces se
   escriben `brand/palette.json` (`_status: "aprobada"`) y `brand/tokens.css`.
6. Verifica: `python scripts/verificar_identidad.py` debe imprimir `OK` (contraste >= 4.5,
   cero hex literal en `site/`, tokens completos).
7. Sin tres rutas servidas y una aceptada, escribir en `site/`, `script/` o `budget/` está
   prohibido (`.agents/rules/proceso-obligatorio.md`).

## Rally Nacional: el país se ve

En `rally_type: nacional` la identidad no puede ser un tema oscuro genérico con acento de
moda. La pieza lleva **al menos tres elementos nacionales reales y justificados**, elegidos
del oficio del proyecto, no decorativos:

- **Motivo**: patrón o figura tomada de artesanía local (barro de San Juan de Oriente,
  textiles, trenzas, petroglifos, madera tallada) dibujado en SVG de línea, trazo parejo.
- **Paleta**: derivada del material o del paisaje del municipio (tierra, arcilla, índigo,
  maíz, volcán), no una paleta SaaS. Se documenta de qué material sale cada familia.
- **Tipografía**: par con carácter de `design/fonts.js` que no sea la pareja por defecto;
  se explica por qué acompaña al oficio.
- **Lugar**: municipio real, moneda local cuando hay precio (C$), vocabulario del oficio.

Cada elemento se anota en la ficha de identidad (cuál, de dónde, por qué). Lo que no se
puede sustentar no se dibuja: ni motivos inventados ni "estilo latino" de stock. La pieza
tiene que verse nicaragüense sin parecer un souvenir; sobria, hecha a mano, propia.

## El módulo de diseño (`design/`) y la pestaña de marca

Cuatro piezas comparten una sola identidad (`localStorage["rally_design_v5"]`):
carrusel, kit de prensa, thumbnail e impacto. Las reglas de `RallyDiseno`,
`_sanearPal`, `kitPaper`, la sección `design_identity` y la pestaña «Paleta y
marca del proyecto» viven en `references/detalle.md`; se leen antes de tocar
`design/`.

## Detalle completo (leer antes de producir)

El procedimiento largo, las tablas y los ejemplos de esta skill están en
`references/detalle.md`. Es obligatorio leerlo antes de generar contenido: ahí viven las
reglas que no caben en esta portada.
