---
name: publicar-sitio
description: Construye y publica la web demo del proyecto en GitHub Pages o Netlify. Úsala cuando el usuario quiere que su prototipo tenga una URL pública para el video o la entrega.
---

# Publicar la web demo del proyecto

Esta skill publica la web demo del **proyecto** del equipo. Rally Studio (el workbench)
se despliega aparte; la exportación a otra IA vive en `skills/_comun/exportar-a-otra-ia.md`.

**El jurado no abre URLs.** El sitio existe para ser capturado en el video y como prueba
de que el prototipo funciona: la compuerta de calidad es que se vea bien en la captura,
no que cargue rápido para un visitante.

## Navegador obligatorio (browser MCP)

Publicar y **verificar** el sitio no se hace sin el navegador.

1. Usa la sesión ya abierta del Chrome del usuario para activar GitHub Pages o
   Netlify y disparar el deploy. **Nunca pidas tokens ni credenciales.**
2. Verificación obligatoria tras publicar: abre la URL definitiva en el navegador
   MCP, comprueba que carga, que la consola no tiene errores y guarda una captura
   (`audit/site/<sha>.png`). **Esa captura es la compuerta de calidad**: protagonista
   claro, tipografía legible, consola limpia. El blindaje de legibilidad tiene dueña en
   `skills/modelo-3d-blender/anexos-3d.md` ("Lo que no se lee no existe"); aquí no se
   repite.
3. La URL solo cuenta si se vio funcionando; sin captura no se declara publicada.
4. Si el navegador MCP no está conectado, detente y pide instalar la extensión y
   abrir la sesión.
5. `handoff` solo para login/2FA; nunca resuelvas captchas.

## Cuándo usarla

- El usuario termina el prototipo y necesita una URL pública.
- Pide "súbelo", "publícalo" o "que tenga link".

## Compuerta de diseño (antes de construir)

Esta skill **no define** el diseño: lo publica. Las reglas viven en sus dueñas
(`AGENTS.md` → «Mapa de dueños») y aquí solo se exigen en verde.

1. **Plan de producto aprobado.** Dueña: `skills/propuesta-producto/SKILL.md`
   (G0→G5). Compuerta: `python scripts/verificar_producto.py`.
2. **Identidad aprobada.** Dueña: `skills/propuesta-identidad/SKILL.md`.
   Compuerta: `python scripts/verificar_identidad.py --tipo <pieza>`.
3. **Pieza sin genérico de IA.** Dueña: `skills/_comun/elementos-graficos.md`.
   Compuerta: `python scripts/probar_diseno.py --tipo <pieza>`.
4. **Capas limpias.** Compuerta: `python scripts/verificar_frontera.py`.
5. **Responsive medido.** Compuerta: `python scripts/probar_responsive.py --tipo <pieza>`
   (landing 390/768/1440; app-móvil escena 1440 y pantalla 390).
6. **Recursos faltantes.** Primero `skills/_comun/recetas-visuales.md`;
   `skills/modelo-3d-blender/SKILL.md` solo para pieza física, con
   `asset_<shotlist_id>_<descripcion>.<ext>`.
7. **La pieza es el producto.** Abre en la interfaz en uso (datos, gráficos, controles),
   no en un pitch ni en copy de rally. Dueña: `skills/propuesta-producto/SKILL.md`, ley 8.
   Una página que abre en un discurso no se publica: se corrige la maqueta.
8. **Todo sustentado y, si es nacional, con el país adentro.** Cada cifra o frase de la
   página tiene fuente (`claims.json`, `budget.json`) o marca `[SIMULADO]`. En Rally
   Nacional, los elementos nacionales de `propuesta-identidad` (motivo, paleta del
   material, municipio, C$) están presentes y anotados; sin ellos no se captura.

Si una compuerta falla, no se publica: se corrige en la skill dueña, no aquí.

## Procedimiento

1. Verifica que `site/index.html` existe y abre bien en local. Si es el stub de
   "Prototipo pendiente de generar", primero genéralo con el paso a paso de
   `.agents/rules/proceso-obligatorio.md` §1.5:
   `python scripts/gen_site.py --tipo <pieza>` (exige identidad aprobada; landing
   exige además 3 cifras con URL) y luego `python scripts/probar_responsive.py`.
2. Revisa lo mínimo antes de publicar:
   - no hay rutas absolutas rotas (`/assets/...` que solo existan en tu máquina),
   - no hay datos personales ni rutas de usuario,
   - el nombre del proyecto sale de `brief.json`, no está escrito a mano,
   - la página carga sin consola con errores.
3. Construye el sitio:

```bash
python scripts/publish_site.py
```

   Falla si `site/` no es autocontenido (tokens y fuentes dentro, cero CDN, cero
   `../brand`).

4. Despliegue:
   - **GitHub Pages:** activa en Settings → Pages → Source: GitHub Actions (workflow `.github/workflows/pages.yml` incluido en el repo). Luego `git add site/` y `git push`.
   - **Netlify:** instala Netlify CLI, autentícate, y corre `netlify deploy --prod --dir=site`.
   - Si no hay credenciales listas, no pidas tokens: explica los dos caminos en 4 líneas y deja el `site/` listo para que el usuario publique desde su cuenta.
   - Escribe la URL resultante en `brief.json` (`site_url`) y sirve el enlace al checklist (`--tab timeline --slot main`).

## Capturas de la página para el video y el README

Las reglas de captura tienen una sola dueña: `skills/_comun/capturas.md`. Léela antes
de disparar el primer screenshot. Resumen de lo que ahí se exige: limpiar el runtime
antes de capturar, marco de navegador o bisel de teléfono, texto fuera de la imagen,
nada de fundidos, una carpeta de salida por pieza y revisar el PNG con el ojo.

**Puente con el video:** las capturas salen del sitio publicado y verificado, y
corresponden al mismo estado que se publicó. Nunca se captura una versión y se publica
otra.

## Reglas

- Nunca publiques credenciales, `.env`, `scripts/freellmapi.key` ni el buzón de propuestas.
- No inventes una URL: si no se publicó, no hay link.
- No publiques sin que el usuario lo haya pedido explícitamente.
- No cambies el diseño del sitio en esta skill; eso es `propuesta-identidad` y
  `propuesta-producto`.

## Compartido (leer antes de aplicar)

- Nombres: `skills/_comun/nombres.md`.
- Enseñanza visual: `skills/_comun/ensenanza-visual.md`.
- Guiones: `skills/_comun/guiones.md`.
- Volumen sin 3D: `skills/_comun/recetas-visuales.md`.
- Modelos 3D: `skills/_comun/modelos-3d.md`.
- Elementos gráficos: `skills/_comun/elementos-graficos.md`.

## Punteros

- Script: `scripts/publish_site.py`.
- Workflow de Pages: `.github/workflows/pages.yml`.
- Guía manual: `docs/INSTALACION_Y_DESPLIEGUE.md`, sección 8.
- Capturas para video y README: `skills/_comun/capturas.md`.
