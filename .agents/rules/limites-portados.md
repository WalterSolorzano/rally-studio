---
trigger: model_decision
description: Aplica al revisar qué fallos de docs/SIMULACRO_RALLY.md se portaron al repo y cuáles se dejaron como límite, para no declarar arreglado lo que no tiene test.
---

# Límites de la portabilidad del simulacro

`docs/SIMULACRO_RALLY.md` describe 135 fallos de un simulacro completo. Este repo
recibió solo lo que se pudo convertir en comprobación automática. Lo de abajo es
lo que **no** se portó, con el motivo. Ninguna entrada se declara arreglada.

## Riesgo autorizado (decisión del humano, no del agente)

- **§5-6 llave maestra y contraseña** (`scripts/rally_service.py`). El simulacro
  aceptó la llave maestra desde la red privada mientras el proyecto no tuviera
  miembros y añadió contraseña al `bootstrap`. Las dos cosas amplían o cambian
  la autenticación: no se tocan sin un bug reproducido y una decisión explícita
  del dueño del repo. Hoy la llave solo se acepta desde loopback.
- **§7 sitio** (`scripts/gen_site.py`). Se portó la mitad segura: no sobrescribir
  un `site/index.html` que no generó la plantilla (`test_no_sobrescribe_una_pieza_hecha_a_mano`).
  No se portó “generar consola cuando `deliverable_type` es web”: es una pieza de
  producto nueva, no una corrección, y sin brief real no tiene test válido.

## Sin script portable (contenido o pipeline del simulacro)

- **§25, 32-33, 58-67, 70-72, 74-79, 84-92, 94-99, 100-105, 107-123, 126, 129-134**:
  composición 3D, gramática de cámara, montaje EDL, captura de sitio y locución.
  Dependen del pipeline de `rallysistem_sim` (`montar_video.py` no existe aquí).
  El único gate automatizable se portó: `checks/escena3d_comprensible.py` +
  `checks/shotlist_frases.py` (frase de cada toma contra `narration.txt`).
- **§83 bibliografía** (`scripts/gen_bibliography.py`): la versión del simulacro
  hardcodea activos de un proyecto concreto; portarlo inventaría un proyecto.
- **§57, 96, 99** (paleta vieja, guard de GPU, RPM del ventilador): cosmético o
  del entorno físico de esa máquina.

## Corrección de una afirmación anterior

- **§127 tasa de muestreo.** En este repo el bug de tasa no está en
  `scripts/gen_voice.py`: Chatterbox guarda con `model.sr` y Kokoro declara
  `24000`, que es la tasa real del modelo `ef_dora`. No se cambió esa línea.
  Lo que sí se portó de §124/§128 no es una perilla de velocidad, sino lo
  contrario: `scripts/gen_voice.py` **no** tiene `--velocidad`, ni
  `PPM_OBJETIVO`, ni `TEMPO_MAX`. La toma sale a cadencia natural y no se
  estrangula para cuadrar un número. Guardado en
  `tests/test_gen_voice_velocidad.py` (tres tests: la perilla no existe, la
  voz sale natural, no se declara ritmo objetivo).
  El tamaño del guion usa una cadencia humana normal (135 ppm) mientras no
  haya audio; cuando existe `assets/voice/voice_manifest.json` real, manda el
  audio medido y el guion se recorta o alarga contra esa medida, nunca contra
  la voz.
