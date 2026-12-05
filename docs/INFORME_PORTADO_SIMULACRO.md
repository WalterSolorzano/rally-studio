# Informe de portado — SIMULACRO_RALLY.md §1–135 → rallysistem

Estado: **1260 tests pasan** (`python -m pytest -q --tb=line` → `1260 passed in 177.35s`). Evidencia rojo→verde inicial: al copiar
los tests del simulacro, **10 fallaron / 30 pasaron** antes de tocar los arreglos.

Leyenda de estado:

- **TEST** — hay una comprobación automática que falla sin el arreglo y pasa con él.
- **PARCIAL** — una parte tiene test; lo demás queda como límite y se dice cuál.
- **LÍMITE** — no se convirtió en test; motivo indicado. No se tocó.
- **META** — la sección es índice, balance o encargo, no un defecto de código.

## Tabla §1–135

| § | Defecto | Estado | Evidencia / motivo |
|---|---|---|---|
| 1 | Presupuesto acepta URLs genéricas | TEST | `test_validate_rechaza_url_de_portada` |
| 2 | Se omitió la ley del navegador MCP | LÍMITE | Conducta de agente, sin artefacto ejecutable |
| 3 | Capturas de evidencia del navegador MCP | TEST | `test_validate_rechaza_evidencia_inexistente` exige archivo en disco |
| 4 | Excel sumaba partidas no verificadas | TEST | `test_excel_no_suma_lo_que_el_validador_marca_no_verificado` (HEAD sumaba C$36.763,40; arreglado 200) |
| 5 | Llave maestra no abre desde red local | LÍMITE | Riesgo autorizado: auth necesita bug reproducido y decisión del dueño |
| 6 | Primera cuenta sin clave | LÍMITE | Igual que §5; no se toca `rally_service.py` |
| 7 | Sitio generado era un pitch, no el producto | TEST | `test_no_sobrescribe_una_pieza_hecha_a_mano` (no sobrescribe pieza manual) |
| 8 | Pautado sumaba sin verificar y mezclaba monedas | TEST | `test_pautado_no_suma_por_cotizar_y_prefiere_cordobas` |
| 9 | Coherencia confundía años/ids y monedas | TEST | 3 tests en `test_coherencia_presupuesto.py` |
| 10 | No se desplegaron los subagentes | LÍMITE | Proceso de la corrida; no hay código que medir |
| 11 | «13 subagentes»: son 13 etapas | LÍMITE | Confusión de vocabulario en el proceso; no genera fallo ejecutable |
| 12 | Auditoría de fallos propios | META | Auditoría interna del simulacro |
| 13 | Nodo físico no instalable con el BOM | LÍMITE | Contenido/BOM del proyecto simulado |
| 14 | «No se necesita 3D» era equivocado | LÍMITE | Decisión de contenido; la compuerta está en §93 |
| 15 | Marca cerrada con paleta y sin identidad | LÍMITE | Contenido de identidad del simulacro |
| 16 | Balance de 13 etapas | META | Balance de la corrida |
| 17 | `check-todo` medía la rúbrica equivocada | TEST | `test_check_todo_lee_el_rally_type_del_brief` |
| 18 | Auditoría del procedimiento | META | Auditoría |
| 19 | Decisiones del humano y prohibiciones | META | Registro de decisiones |
| 20 | Auditoría entregable por entregable | META | Auditoría |
| 21 | Compuerta de lenguaje del video | TEST | 4 tests en `test_duracion_ritmo.py` |
| 22 | Sitio final: escena de marketing | LÍMITE | Contenido del sitio simulado |
| 23 | El sitio no era un sistema | LÍMITE | Contenido/UX del simulacro |
| 24 | Los tres claims eran inventados | LÍMITE | Contenido; no hay validador de claims en este repo |
| 25 | Nodo 3D: método sí, cámara y luz no | LÍMITE | Sin pipeline de render aquí; parte declarativa en §93 |
| 26 | Identidad: cubo y gota genérica | LÍMITE | Contenido de marca |
| 27 | Identidad visual: contraste y paleta | LÍMITE | Contenido de marca |
| 28 | Identidad de agua y sitio con vida | LÍMITE | Contenido de marca |
| 29 | El símbolo no decía agua | LÍMITE | Contenido de marca |
| 30 | El sitio era consola, no marketing | LÍMITE | Contenido del sitio |
| 31 | La frescura de un dato se ve | LÍMITE | Contenido del sitio |
| 32 | La luz se arregló; el encuadre no | LÍMITE | Composición de render, sin pipeline |
| 33 | Todo gris es ausencia de decisión | LÍMITE | Materiales de render |
| 34 | La página no vende el reto | LÍMITE | Contenido del sitio |
| 35 | Animación repetida = GIF | LÍMITE | Gramática de animación (regla 10, sin test) |
| 36 | Mapa grande no es mapa claro | LÍMITE | Contenido del sitio |
| 37 | Siete h1 compitiendo | LÍMITE | Contenido del sitio |
| 38 | Lista de lecturas = tabla | LÍMITE | Contenido del sitio |
| 39 | Mismo dato tres veces = ruido | LÍMITE | Contenido del sitio |
| 40 | `VF-02` no es agua | LÍMITE | Contenido de marca |
| 41 | «Sector» de relleno y mapa no era Managua | LÍMITE | Contenido del sitio |
| 42 | Eventos leídos como registro | LÍMITE | Contenido del sitio |
| 43 | «Verificado» no es «cotizado» | PARCIAL | Test cubre que lo pendiente no suma; campos separados no implementados |
| 44 | Video con voz y sin plan de tomas | PARCIAL | `checks/shotlist_frases.py` cubre la frase por fila; shotlist vacío no se bloquea |
| 45 | Seis instrumentos iguales = tabla | LÍMITE | Contenido 3D |
| 46 | Presupuesto duplicado; una pieza 15 % | LÍMITE | Regla de concentración no implementada |
| 47 | Hoja del área = tabla | LÍMITE | Contenido del sitio |
| 48 | Cuatro escenas y ninguna se entiende | LÍMITE | Contenido de sitio |
| 49 | Auditar archivo que otro escribe | LÍMITE | Diagnóstico/proceso |
| 50 | Adaptador del 27 % por mala especificación | LÍMITE | Contenido/BOM |
| 51 | Guion sonaba a IA | LÍMITE | Estilo no automatizable sin falsos positivos; la rebanada ejecutable es §21 |
| 52 | Seis patrones más; proyecto nunca presentado | LÍMITE | Igual que §51 |
| 53 | Canvas sumaba dólares con córdobas | TEST | `test_canvas_total_en_la_moneda_del_rally_y_sin_por_cotizar` |
| 54 | Guion no pedía nada y citaba plan sin cláusula | LÍMITE | Contenido del guion |
| 55 | Voz a 179 ppm; dos compuertas no coincidían | TEST | `test_audio_medido_manda_sobre_la_regla_de_palabras`, `test_manifest_simulado_no_salva_el_guion`; `gen_script` ya no declara "120 segundos exactos": sin audio estima a cadencia humana normal (135 ppm) y dice que se confirma con el audio final (`test_sin_audio_el_guion_estima_a_cadencia_humana_normal`) |
| 56 | Árbol de red era dibujo | LÍMITE | Contenido del sitio |
| 57 | Contradicciones del propio repositorio | LÍMITE | Hallazgos de contenido; el tamaño de skill fue otro arreglo, no §57 |
| 58 | Plan de grabación y cero grabaciones | LÍMITE | Producción de video |
| 59 | Piezas sin mecanismo | LÍMITE | Producción de video |
| 60 | Sin hilo, cada transición empieza de cero | LÍMITE | Gramática de montaje |
| 61 | Cámara inmóvil = diapositivas | LÍMITE | Gramática de montaje |
| 62 | Captura de mockup: zoom vacío | LÍMITE | Producción de video |
| 63 | «Mockup» y «página web» no son dos cosas | LÍMITE | Producción de video |
| 64 | Ciudad con calles y sin volumen | LÍMITE | Contenido 3D |
| 65 | Tres barras en 5,5 s | LÍMITE | Gramática de animación (regla 10) |
| 66 | Las cosas nacen de una forma | LÍMITE | Gramática de animación |
| 67 | Shotlist no cortado contra la voz | TEST | `tests/test_shotlist_frases.py` (6) |
| 68 | Índice de correcciones | META | Índice |
| 69 | Cerrar válvula no cambiaba nada | LÍMITE | Render/contenido |
| 70 | Gráfico se revelaba entero | LÍMITE | Gramática de animación |
| 71 | No se ofrecieron opciones de voz | PARCIAL | Las voces que el humano baneó están en `gen_voice.VOCES_PROHIBIDAS` (`ef_dora`, `es-NI-FedericoNeural`) y el motor no arranca con ellas; sin motor ya no entrega pista muda, sale con ALTO. Tests: `test_las_voces_que_el_humano_baneo_estan_en_la_lista`, `test_motor_con_voz_baneada_no_sintetiza`, `test_sin_motor_no_entrega_una_pista_muda`. La pregunta "¿la grabas tú?" sigue siendo del humano. |
| 72 | Síntesis murió sin reanudar | LÍMITE | Flujo de voz |
| 73 | Producto antes que precio | LÍMITE | Contenido del guion |
| 74 | Números aparecían sin llegar | LÍMITE | Gramática de animación |
| 75 | Mapa de las 13 fases | META | Balance |
| 76 | Segundo diagnóstico falso: otro repo | LÍMITE | Proceso de diagnóstico |
| 77 | La voz no era lenta: era otra persona | LÍMITE | Calibración de voz |
| 78 | Tres documentos de un proyecto que ya no existe | LÍMITE | Contenido/documentación |
| 79 | Gráfico que duraba la mitad | LÍMITE | Producción de video |
| 80 | Escena de Eventos: tercio en blanco | LÍMITE | Medición de captura de sitio |
| 81 | El montaje existía en la cabeza de nadie | LÍMITE | `montar_video.py` no existe en este repo |
| 82 | Compuerta que rechazaba todo | LÍMITE | Calibración de voz |
| 83 | Bibliografía escondía nueve archivos | LÍMITE | El arreglo del simulacro codifica activos de un proyecto concreto |
| 84 | Rail comía un cuarto del cuadro | LÍMITE | Contenido del sitio |
| 85 | Clip que se borró solo | LÍMITE | Producción de video |
| 86 | «Que se mire bien» en siete números | LÍMITE | Métricas de contenido |
| 87 | Auditoría de piezas 3D | LÍMITE | Render |
| 88 | El 3D se anima o no es 3D | LÍMITE | Render |
| 89 | El móvil no es la página encogida | LÍMITE | Medición de sitio |
| 90 | Que no parezca diapositiva | LÍMITE | Gramática de animación |
| 91 | El gráfico que era un gráfico | LÍMITE | Contenido |
| 92 | Desenfoque al revés | LÍMITE | Render |
| 93 | El 3D enseñaba la caja, no el producto | TEST | `tests/test_escena3d_comprensible.py` (13) |
| 94 | Tercera calibración de la compuerta | LÍMITE | Calibración de voz |
| 95 | Sitio grabado diez veces más joven | LÍMITE | Captura de sitio |
| 96 | La guardia corría por la puerta de atrás | LÍMITE | Entorno de máquina |
| 97 | La compuerta dejó entrar una mujer | LÍMITE | Calibración de voz |
| 98 | Piezas dentro de piezas; agua invisible | LÍMITE | Render |
| 99 | Los ventiladores no se pueden leer | LÍMITE | Hardware de esta máquina |
| 100 | Baneado el vaivén | LÍMITE | Regla 10 escrita, sin test |
| 101 | Clips del sitio eran capturas | LÍMITE | Producción de video |
| 102 | Cámara torcida, dos precios, modelo flotando | LÍMITE | Render |
| 103 | Placa turquesa era el «panel solar» | LÍMITE | Render/materiales |
| 104 | Zoom de S01 recortaba el texto | LÍMITE | Render |
| 105 | Auditoría de cierre | META | Auditoría |
| 106 | Ley de entrada y salida en segundos | LÍMITE | Regla 10 escrita, sin test |
| 107 | Entradas como puentes | LÍMITE | Regla 10 escrita, sin test |
| 108 | Montar mientras llegan los recursos | LÍMITE | Producción de video |
| 109 | S09 con seis tubos | LÍMITE | Render |
| 110 | Seis cajas iguales para seis partidas | LÍMITE | Render |
| 111 | Material real no era lo buscado | LÍMITE | Producción de video |
| 112 | EDL 119,30 s atado a voz de 112,80 | LÍMITE | `montar_video.py` ausente |
| 113 | Corte de 105,23 s vs plan 108,44 | LÍMITE | Montaje |
| 114 | Dos reglas que se contradecían | LÍMITE | Render/criterios |
| 115 | S01 a 5,00 s: reparto | LÍMITE | Montaje |
| 116 | S09: un tubo y su prueba 1/z | LÍMITE | Render |
| 117 | Criterio de contraste imposible | LÍMITE | Render |
| 118 | Acto III rearmado | LÍMITE | Contenido del guion |
| 119 | El corte perdía siete fotogramas | LÍMITE | `montar_video.py` ausente |
| 120 | Guion decía tiempos que el montaje no tiene | LÍMITE | `montar_video.py` ausente |
| 121 | Mezcla anclada a un corte viejo | LÍMITE | Montaje |
| 122 | «Mi texto fue»: encargo medido | META | Encargo original |
| 123 | S09B se cierra con medida | LÍMITE | Render |
| 124 | La voz sonaba a nada por estrangularla | TEST | Se retiró toda perilla de velocidad: `gen_voice` no tiene `--velocidad`, `PPM_OBJETIVO` ni `TEMPO_MAX`; 3 tests en `test_gen_voice_velocidad.py` (la perilla no existe, la voz sale natural, no se declara ritmo objetivo). Compuertas de tempo no se portan: son el error. |
| 125 | Cierre del acto IV en una tirada | LÍMITE | Contenido del guion |
| 126 | Revisión del subagente de Blender | LÍMITE | Render |
| 127 | La voz sonaba a mitad de velocidad | LÍMITE | Corregido: el `sf.write(..., 24000)` no es bug aquí (Kokoro emite a 24000; Chatterbox usa `model.sr`) |
| 128 | El guion corto fue el fallo de raíz | TEST | `gen_script` estima a cadencia humana normal (135 ppm) sin esperar audio y usa la voz medida cuando existe (`test_el_techo_de_palabras_sale_de_la_voz_medida`, `test_con_audio_medido_el_guion_declara_la_duracion_del_audio`, `test_audio_simulado_no_cuenta_como_medida`) |
| 129 | Guion reescrito: 474 palabras, 119,10 s | LÍMITE | Contenido |
| 130 | Alargar guion no toca lo visual | LÍMITE | Montaje |
| 131 | Destino y subtítulos | LÍMITE | Entrega |
| 132 | S11.1–3 re-encuadrados | LÍMITE | Render |
| 133 | Segundo claim y toma de aparato | PARCIAL | `escena3d_comprensible.py` exige la toma y su frase; el claim es contenido |
| 134 | Voz, mezcla y subtítulos finales | LÍMITE | Entrega |
| 135 | Encargo a otra IA | META | Este trabajo |

## Contraste obligatorio con ganadores (`brain/corpus/`)

El corpus **manda** y confirma las tres raíces:

- `erratas.md:34-36`: "lo que descalifica es la **duración** (>120 s), medida sobre el audio con ffprobe. El conteo de palabras es una guía de escritura." → raíz 1.
- `ganadores_db.md:185`: "120 segundos medidos en el audio. 240-270 palabras son referencia de escritura, no regla." → raíz 1.
- `informe_investigacion.md:108`: "Los ganadores no resumen el reporte: demuestran el mecanismo." → raíces 2 y 3.
- `informe_investigacion.md:87` (H42): quedarse en 110 s cuesta −6.0 pp → el guion corto era el error (§128).
- `analisis_nicaragua.md:68`: los 156–183 s de 2017 corresponden a una regla más laxa; 2023–2025 converge a 118–120 s.
- `transcripciones_primeros_lugares_nic.md` + `investigacion_pitch.md`: arco problema→solución→métrica, demo temprana, números concretos.

Lo que el corpus **no** demuestra: composición fina de render (§93/§109/§110/§117) ni compuertas de voz (§124/§127). Quedan como criterio del informe, no como hallazgo de ganadores.

## Resumen numérico

- TEST: 14 secciones — §1, 3, 4, 7, 8, 9, 17, 21, 53, 55, 67, 93, 124, 128.
- PARCIAL: 3 — §43, 44, 133.
- META: 10 — §12, 16, 18, 19, 20, 68, 75, 105, 122, 135.
- LÍMITE: el resto, con motivo por fila.

## Teleprompter (voz de persona, no IA)

En rally se graba con voz humana. `skills/guion-storyboard/gen_teleprompter.py`
ahora emite una guía de entrega por frase en `script/teleprompter.html`:
`fuerza` (alta/media/baja), `pausa` en segundos y `respira` para frases de más
de 24 palabras. Abre fuerte, la cifra se dice sola y se deja caer, el cierre
baja para no sonar a anuncio. Tests: `tests/test_teleprompter_entrega.py` (7).

## Archivos

Modificados: `checks/duracion.py`, `checks/coherencia.py`, `scripts/verificar_guion.py`, `scripts/validate_budget.py`, `scripts/gen_pautado.py`, `scripts/gen_canvas.py`, `scripts/gen_budget.py`, `scripts/gen_site.py`, `scripts/gen_voice.py`, `arsenal.py`, `.agents/rules/proceso-obligatorio.md`, `skills/propuesta-identidad/SKILL.md` + `references/detalle.md`, y tests.
Creados: `checks/escena3d_comprensible.py`, `checks/shotlist_frases.py`, `tests/test_escena3d_comprensible.py`, `tests/test_shotlist_frases.py`, `tests/test_gen_voice_velocidad.py`, `.agents/rules/limites-portados.md`.

No se tocó `brief.json`, ni `dashboard/app.js`, ni `dashboard/index.html`, ni `scripts/rally_service.py`.

## Revisión independiente y arreglos posteriores (voz y ritmo)

El portado se auditó archivo por archivo y se volvió a correr la suite: **1270 passed**, exit 0.

**Fallos reales encontrados y corregidos:**

1. `scripts/gen_script.py` fijaba `topes` por acto con una constante de 144 ppm (`seconds * 2.4`) y `PALABRAS_OBJETIVO = 258`. Con una voz real de 240 ppm eso capaba cada acto al ~60 % y el guion salía corto por diseño. Se sustituyó por `cadencia_de_lectura()` (ritmo medido, o 135 por defecto) y `cadencia_tope_acto()` (ritmo medido, o 140 de margen). Verificado: sin audio el objetivo son 265 palabras; a 240 ppm, 470.
2. `checks/duracion.py::revisar_ritmo` daba siempre el mismo consejo («recorta el guion o regenera»). Se cambió a comparar contra `plan_ppm` (el ritmo medido de la voz previa). **Ese primer cambio quedó invertido**: decía que una voz rápida «sobra» cuando en realidad deja huecos. Corregido en la segunda pasada, más abajo.
3. `scripts/gen_voice.py` no tenía camino para la voz humana, que es el uso normal. Se añadió `--humano AUDIO` + `aceptar_voz_humana()` (transcodifica a `narration.mp4`, borra la declaración de IA, mide ppm) y se eliminó la pista de metrónomo de emergencia. Motivo documentado: una pista de relleno no es locución.
4. `scripts/verificar_guion.py` medía con la regla de tres aunque existiera el audio; ahora, si hay `voice_manifest.json` no simulado, manda la duración real del audio.
5. `.gitignore` no cubría `dashboard/data/*.bak-demo`: un respaldo de la base demo aparecía como archivo sin rastrear y podía entrar al paquete. Añadido.

**Prueba rojo→verde:** el `checks/duracion.py` de HEAD devuelve consejo equivocado en los tres casos probados (voz lenta, voz rápida, plan 240 con voz 240); el nuevo da silencio en el tercero y la dirección correcta en los otros dos.

**Estado con la plantilla vacía:** `duracion.py` y `coherencia.py` devuelven PENDIENTE (no fallan sin contenido); `shotlist_frases.py`, `escena3d_comprensible.py` y `precios_sin_fuente.py` devuelven OK.

## Segunda pasada: prueba real de `--humano` y dos fallos nuevos

Suite: **1273 passed in 192.56s**, exit 0.

### Prueba funcional real, no simulada
Se montó un árbol aislado (`%TEMP%\opencode\prueba_humano`) con `scripts/gen_voice.py`, `scripts/comun.py`, `checks/duracion.py`, `checks/__init__.py`, `brief.json`, un `script/narration.txt` real y un audio real (`n00.wav`, 19 s, voz del pipeline). Ejecutado:

```
python scripts/gen_voice.py --humano voz_equipo.wav
  Voz humana: voz_equipo.wav (1.74 MB)
  Registro de voz: assets\voice\voice_manifest.json (motor: humano)
  OK: locucion humana en assets\voice\narration.mp4 (el pautado no declara IA: la voz es del equipo)
EXIT=0
```

`voice_manifest.json` resultante, con medida real del MP4 transcodificado:

```json
{"motor": "humano", "declarar_ia": false, "simulado": false,
 "palabras": 77, "segundos": 19.0, "plan_ppm": 135, "ppm": 243.2,
 "nota": "Voz humana grabada."}
```

`declaracion_ia.txt` no existe: no se declara IA de una voz humana. Segunda pasada: `plan_ppm` pasa a 243.2, heredado de la voz medida.

### Fallo 6: `get_clean_narration_text` contaba la plantilla como guion
Un `narration.txt` en plantilla (`# Pendiente de generar con scripts/gen_script.py`) producía texto no vacío, así que `--humano` medía un ppm contra un comentario. Igual con las cabeceras `## I - Problema` y las marcas `[pausa 0.6 s]`, que sumaban palabras que nadie dice. Ahora se saltan las líneas que empiezan por `#` y las marcas `[pausa …]` se eliminan antes de contar. Verificado: el acto I mide **77 palabras** exactas, las mismas del recuento del guion, con cabecera y pausa presentes.

### Fallo 7: el consejo de ritmo seguía invertido
La primera corrección comparaba ppm medido contra `plan_ppm` pero con la dirección al revés. Una voz **más rápida** que el plan deja huecos en el video (las mismas palabras duran menos), así que pide **más guion**; una voz **más lenta** desborda el tiempo y pide **recorte**. Estaba al contrario. Corregido en `checks/duracion.py` con los textos:

- ppm > plan → «La voz va mas rapido que el guion: escribe mas guion. No aceleres la grabacion para llenar el tiempo.»
- ppm < plan → «La voz va mas lento que el guion: recorta el guion. No estires el audio para cuadrar el tiempo.»

Prueba rojo→verde con el archivo de HEAD cargado por `importlib` y el mismo caso (77 palabras en 19 s, plan 135):

```
HEAD -> 77 palabras a 135 ppm duran 34 s; esta voz las dice en 19 s. Recorta el guion o regenera.
HOY  -> La voz va mas rapido que el guion: escribe mas guion. No aceleres la grabacion...
```

Los dos tests de dirección se reescribieron con los nombres correctos (`test_la_voz_lenta_pide_recorte_no_estirar`, `test_la_voz_rapida_pide_mas_guion_no_acelerar`).

### Fallo 8: un ppm medido roto se heredaba como plan
Un manifiesto con `"segundos": 733.0` dejaba `plan_ppm = 6.3`, y el check entonces pedía recortar un guion correcto contra un plan de 6 ppm. Ahora solo se hereda un `ppm` dentro del rango de habla humana (60–400); fuera de ahí se usa `WPM`.

### Fallo 9: la compuerta de orden no corría en `check-todo`
`scripts/verificar_fases.py` impedía saltarse etapas y exigía bitácora con firma válida (constructor y auditor declarados por el mapa, distintos entre sí), compuerta real citada y ejecutada, e informe del auditor — pero `arsenal.py check-todo` no la llamaba: se podía entregar a SIRLI con una etapa saltada sin que el checklist lo viera. Ahora `cmd_todo` corre `== 6. Orden de las 13 etapas y bitacora ==`, imprime las líneas `FAIL` y suma `fases` al RESUMEN. Verificado: `check-todo` muestra `fases PASA`; `python scripts/verificar_fases.py` sale con rc 0; `tests/test_arsenal*.py` → **48 passed**.

### Pruebas añadidas
`tests/test_gen_voice_velocidad.py`: `test_el_guion_no_cuenta_cabeceras_ni_pausas`, `test_la_plantilla_sin_guion_no_entrega_voz`, `test_un_ppm_imposible_no_se_hereda`. Subconjunto `test_duracion_ritmo.py test_gen_voice_velocidad.py` → **33 passed**.

### Pendiente, y es decisión del humano
- Rótulo de S01 cortado por la izquierda en el MP4 entregado: re-render con 40 px de margen, bajar el zoom a 1,00, o dejarlo.
- Albedo `#00ACC6` inventado en `set_v3` (placa de marca): corregirlo exige re-renderizar S05 y S10.
