# Exportar el sitio a otra IA (herramienta del agente de despliegue)

Dueño: **Rally System**. Esta sección pertenece al agente que despliega el sistema al
inicio (el que instala skills y arranca el workbench), no al equipo del proyecto. El
equipo del proyecto publica su web demo con `skills/publicar-sitio/SKILL.md`; esto de
aquí es para llevar el sitio o su contenido a otra IA (OpenAI, Claude, Gemini, OpenCode,
Antigravity…) como tarea de puesta en marcha.

Genera el prompt con esta estructura:

```
Rol: publicador de web demo para rally de innovación.
Contexto: Proyecto <project_name>, certamen <rally_type>, sitio <site_url>.
Entrada: `site/index.html`, `site/tokens.css`, `brief.json`.
Tarea: Verificar que el sitio existe, abre bien en local, no tiene rutas
  absolutas rotas, no tiene datos personales, y preparar el despliegue a
  GitHub Pages o Netlify.
Restricciones:
  - El nombre del proyecto sale de `brief.json`, no está escrito a mano.
  - No publiques credenciales, `.env`, `scripts/freellmapi.key` ni el buzón
    de propuestas.
  - No inventes una URL: si no se publicó, no hay link.
  - No publiques sin que el usuario lo haya pedido explícitamente.
  - Sin emojis, sin degradados estilo IA, sin glassmorphism.
  - Idioma: español.
Formato de salida: JSON con claves proyecto, sitio_existe, abre_local,
  rutas_rotas, datos_personales, nombre_desde_brief, url_publicada, despliegue.
Idioma: español.
```
