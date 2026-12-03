# Índice de contexto del corpus

Generado por `python scripts/gen_indice.py`. No editar a mano:
si falta un archivo o su descripción, se corrige en `DESCRIPCIONES`.

Regla de uso: leer primero este índice y abrir solo lo que la tarea pida.
Si un archivo no está aquí, no es corpus: es código o artefacto.

Archivos indexados: 1358

## Carpetas grandes (índice propio)

Cada una tiene su propio archivo: se abre solo la que la tarea pida.

| Carpeta | Archivos | Índice |
|---|---|---|
| `research/sirli/transcripts/` | 1106 | [`knowledge/indice/research_sirli_transcripts.md`](knowledge/indice/research_sirli_transcripts.md) |

## brand

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `brand/palette.json` | Paleta del proyecto (primario, secundario, acento, fondo, texto). | Generar tokens, gráficos o piezas visuales. | Para tipografías: ver tokens.css. |

## docs

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `docs/_build/Dossier_prueba.html` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/ADMIN_UI_PLAN.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/APP_MOVIL.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/ARSENAL.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods11.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods12.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods13.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods15.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods16.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods2.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods3.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods6.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods7.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/fuentes/ods/ods9.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/assets/informe_template.html` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/audio_video.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/auditoria.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/BASE_DURA.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/bibliography.md` | Bibliografía del proyecto en curso. | Citar fuentes o revisar respaldos del pautado. | Para cifras nuevas: usar research/claims.json. |
| `docs/bitacora_fases.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/CAJA_HERRAMIENTAS.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/canvas.md` | Modelo Canvas del proyecto en curso. | Completar o revisar el modelo de negocio. | Para el pautado técnico. |
| `docs/DESCARGA.md` | Qué trae el paquete de descarga y cómo empezar en cinco pasos. | Primera sesión tras clonar o descargar el ZIP. | Para trabajo avanzado: usar el manual de IA o el de despliegue. |
| `docs/DESPLEGAR_GRATIS.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/Dossier_Soluciones_Actuales.pdf` | Dossier generado al desplegar, desde los retos y soluciones reales del certamen. | Después de ingerir los retos y aprobar las propuestas. | No es contenido fijo: se regenera con `scripts/gen_dossier.py`. |
| `docs/EQUIPO_AGENTES.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/EQUIPO_ESTUDIANTIL.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/herramientas.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/INFORME_INVESTIGACION.md` | Investigación canónica única (v3): consolida los informes de GPT y Gemini, declara la jerarquía de fuentes contra el banco verificado `research/sirli/` y registra qué se descartó por falta de respaldo. | Antes de citar cualquier cifra del certamen o de un ganador, y al auditar un entregable contra la evidencia. | Para el detalle estadístico completo: usar `research/sirli/analisis/investigacion_profunda.md`. |
| `docs/INFORME_INVESTIGACION.pdf` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/INSTALACION_AGENTE.md` | Detalle técnico de la capa de agente: skills, reglas, MCP y límites de Antigravity. | Depurar la instalación del agente o añadir skills y MCPs. | Para el flujo de trabajo diario: basta MANUAL_IA.md. |
| `docs/INSTALACION_Y_DESPLIEGUE.md` | Guía de instalación, ejecución y despliegue del sistema. | Instalar, arrancar o publicar el sistema. | Para contenido del certamen. |
| `docs/KNOWLEDGE_GRAPH.md` | Explicación del cerebro Graphify y sus comunidades de conocimiento. | Entender cómo se relacionan certamen, rúbricas y ganadores. | Para redactar contenido del proyecto. |
| `docs/MANUAL_IA.md` | Manual extenso de las IAs: qué instalar, cómo configurar OpenCode y Antigravity, MCPs, dependencias y problemas frecuentes. | Cuando el humano pregunta cómo montar o configurar la IA, o algo del entorno no funciona. | Para producir contenido del rally: no aporta datos del certamen. |
| `docs/MANUAL_MAESTRO_RALLY_LATAM_Y_NICARAGUA_INNOVA_2026.md` | Manual maestro combinado: Rally Latam y Nicaragua Innova (texto). | Reglas y entregables de ambos certámenes en un solo lugar. | Si solo se necesita el certamen activo: usar su sección. |
| `docs/MANUAL_MAESTRO_RALLY_LATAM_Y_NICARAGUA_INNOVA_2026.pdf` | Manual maestro combinado (PDF). | Compartir o imprimir. | Para consulta del agente: usar el .md. |
| `docs/MAPA_MOVIL.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/mapa_sistema.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/MAPA_SISTEMA.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/MAPA_UIS.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/Matriz_Seleccion_Desafios_2026.docx` | Matriz de selección generada al desplegar, desde los retos que entrega el comité. | Elegir reto con criterios del comité después de ingerir los retos. | No es contenido fijo: se genera con `scripts/gen_challenges_doc.py`. |
| `docs/MEJORAS_IA.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/MOTOR_SOLUCIONES.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/paso-03-mesa-contrato.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/pautado_draft.docx` | Borrador del documento pautado. | Revisar avance o compilar el entregable. | Como fuente de verdad: usar brief.json. |
| `docs/PLAN_BACKEND_COOPERATIVO.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/PLAN_BACKEND_ISLA.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/PLAN_CORRECCIONES_VIDEO_VOZ.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/PLAN_MAESTRO_CORRECCIONES.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/planes/plan-chat-opencode.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/planes/plan-ia-gratis.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/planes/plan-readme-pulido.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/PUENTE_IA_DISENO.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/REVISION_ANOTACIONES.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/RODAJE.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/SINCRONIZACION_SECCIONES.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `docs/storyboard_visual.html` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## graphify-out

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `graphify-out/.graphify_detect.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `graphify-out/.graphify_labels.json` | Etiquetas de las comunidades del grafo. | Nombrar comunidades al procesar el grafo. | Para trabajo normal del agente. |
| `graphify-out/.graphify_labels.pending.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `graphify-out/cost.json` | Costo de generación del grafo (telemetría de la herramienta). | Auditar cuánto costó construir el cerebro. | Para cualquier tarea de contenido. |
| `graphify-out/graph.html` | Visualización interactiva del grafo. | Mostrar el cerebro a una persona. | Para que el agente lea: no aplica. |
| `graphify-out/graph.json` | Grafo de conocimiento en crudo. | Procesar relaciones con código. | Para lectura humana: usar GRAPH_REPORT.md. |
| `graphify-out/GRAPH_REPORT.md` | Informe del cerebro Graphify: nodos, aristas, comunidades y hallazgos. | Entender el mapa de conocimiento sin abrir el grafo. | Para editar el grafo. |
| `graphify-out/manifest.json` | Manifiesto de archivos procesados por Graphify. | Saber qué fuentes entraron al grafo. | Para redactar contenido. |

## knowledge

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `knowledge/analisis_buenas_soluciones.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `knowledge/ERRATAS.md` | Correcciones y datos dudosos del corpus, con la fuente que los resuelve. | Antes de citar año, rally, puesto o equipo de un caso. | Para reescribir la historia: solo registra erratas. |
| `knowledge/insignias.json` | Marcos e insignias con URL oficial y estado de verificación. | Elegir 2–3 insignias defendibles para una solución. | Si el marco no está en la lista: se omite, no se inventa. |
| `knowledge/pautado_latam_ref.docx` | Pautado de referencia del Rally Latam. | Calibrar estructura y longitud del pautado latam. | Para copiar texto. |
| `knowledge/rally_analysis.txt` | Análisis base del certamen. | Contexto general rápido. | Si ya se leyó el manual maestro. |
| `knowledge/retos_razonamiento.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `knowledge/rubric_latam.md` | Puntero corto a rubric_matrices.md §1: no duplica ítems ni ventanas. | Llegar rápido a la matriz Latam desde una mención suelta. | Como fuente de criterios: la fuente única es rubric_matrices.md. |
| `knowledge/rubric_matrices.md` | Fuente única de rúbricas: Latam oficial verificada (19 ítems) y Nacional no verificada. | Auditar cualquier entregable y justificar el puntaje esperado. | Para buscar patrones de video: usar rubric_matrices.md §3. |
| `knowledge/voice_notes.md` | Notas de locución y criterios de voz para la narración. | Preparar TTS o revisar el tono del guion. | Para el documento pautado. |
| `knowledge/winners_analysis.md` | Patrones destilados de proyectos ganadores. | Decidir enfoque, diferenciación y narrativa. | Para listar proyectos concretos. |
| `knowledge/winners_database.json` | Base estructurada de ganadores (país, año, categoría, solución). | Cruzar patrones o citar un caso con precisión. | Para prosa: usar winners_analysis.md. |
| `knowledge/winners_latam.md` | Fichas de ganadores latinoamericanos. | Buscar referentes por sector o país. | Para el certamen nacional. |

## raíz

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `brief.json` | Fuente única de verdad del proyecto en curso (certamen, equipo, reto, ciudad, ODS). | Siempre, antes de generar cualquier contenido. | Nunca se omite: si falta un campo, se pregunta al humano. |
| `Análisis del Rally de Innovación.txt` | Análisis largo del Rally Nacional y del Rally Latam: reglas, criterios, errores típicos. | Dudas de reglamento, formato de entrega o criterios de jurado. | Para redactar texto final: se usan las rúbricas destiladas. |
| `Rally_Innovacion_Nicaragua_Analisis.pdf` | Investigación en PDF sobre el Rally Nacional de Nicaragua. | Cuando se necesita contexto del certamen nacional y su ecosistema. | Si ya está cubierto por el manual maestro nacional. |
| `Proyectos Ganadores de Rally Latam.md` | Deep research de Gemini (251 KB): gobernanza SIRLI, registro de ganadores y arquitectura de guion. Fuente T2, no verdad paralela. | Rastrear de dónde salió una cifra o un patrón narrativo concreto. | Como evidencia: lo consolida `docs/INFORME_INVESTIGACION.md` v3. Su escala «1.425 sedes / 65.000 jóvenes» no está en el banco verificado. |
| `chatgptdeep-research-report.md` | Deep research de GPT: casos de ganadores 2019–2025 y anatomía del video de 120 s. Fuente T2, no verdad paralela. | Rastrear el origen de un caso o de una afirmación sobre el guion. | Como evidencia: lo consolida `docs/INFORME_INVESTIGACION.md` v3. Contiene la errata «Ollnari 2023» (es 2025) y análisis especulativos marcados como tales. |
| `PRODUCT.md` | Definición de producto: usuarios, propósito, posicionamiento, marca, accesibilidad. | Cambiar la interfaz, el tono o la identidad visual. | Para contenido del certamen. |
| `DESIGN.md` | Decisiones de diseño visual y sistema de componentes. | Tocar presentación, layout o estilos. | Para lógica o datos. |

## research

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/challenges.json` | Banco de retos del certamen con demandas, ODS y categoría. | Elegir reto o proponer alternativas al comité. | Si el reto ya está elegido en brief.json. |
| `research/challenges_ranked.json` | Retos ordenados por afinidad con el perfil del equipo. | Recomendar qué reto tomar primero. | Cuando el usuario ya decidió. |
| `research/challenges_report.md` | Lectura analítica del banco de retos. | Entender el panorama de retos de un certamen. | Para datos crudos: usar challenges.json. |
| `research/claims.json` | Estadísticas verificables con fuente, URL y año. | Toda cifra que vaya al pautado o al guion. | Para opiniones o propuestas: no aplica. |
| `research/soluciones_actuales.json` | Propuestas curadas, producidas en tiempo de despliegue a partir de los retos ingeridos. | Cuando ya existen retos y el motor propone soluciones. | Se rellena con `scripts/soluciones_motor.py`; nace vacío a propósito. |

## research/sirli/MAPA.md

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/MAPA.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/README.md

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/README.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/analisis

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/analisis/audio.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/audio_s0.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/audio_s1.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/audio_s2.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/dataset_videos.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig01_duracion_puesto.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig02_tope_120s.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig03_calor_anio_coleccion.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig04_paises.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig05_desafios.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig06_descripcion.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig07_marcadores.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/figuras/fig08_duracion_anio.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/hipotesis.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/hipotesis.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/investigacion_profunda.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/libro.docx` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/libro.html` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/libro.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/libro.pdf` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/modelo_baseline.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/modelo_solucion.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/modelo_solucion_detalle.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/modelo_solucion_reporte.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/patrones.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/plan_investigacion.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/probabilidad.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/resumen.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/resumen_ejecutivo.md` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/resumen_visual.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/sistemico.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/analisis/visual.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/asr_dead.txt

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/asr_dead.txt` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/colas

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/colas/video_queue_nic_pendientes_ids.txt` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/colas/video_queue_nic_primeros_ids.txt` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/datos

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/datos/captions_pendientes.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/datos/cierre.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/datos/cierre2.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/datos/videos_sin_audio.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/excel

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/excel/ganadores_sirli.xlsx` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/frames

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/frames/-e85zX0nYLM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/-hrJxDIlMEQ.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/07QmdP7PWS4.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/1NBgrCZ4sDI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/3NXMbZgT_5g.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/3Y8wBvfQTGQ.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/5dVqVY9Ugeg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/5pfKxoKF5_w.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/6bld-MXsxok.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/6HbChNL_wGQ.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/7dZbl8Mg0T0.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/8UWB7GhqGRU.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/96dAxRob8cM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/9USHlZle8oI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/9wBYWBTfWQY.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/_JSUKR1bPnE.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/a56qAEVwaU8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/AbzWp9sj9Mo.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/Ac6xyM_Vgzs.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/AJZLk_tl5bw.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/AkomuVWN7ZY.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/bdwU6SM7siU.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/bK-alLy_EMw.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/BrDbKDDrowA.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/BZkoQL_i-Pw.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/CLKTvfiAlQM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/D2q2oPtau34.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/dAS0Z1qb1EY.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/DWITWLOL3kI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/DzKD254kOaY.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ebGEnjhhuU0.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/eVgS8Q44WZc.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/evimJRA9fC4.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/eXbe-0lyyew.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/F4u0IDdDKII.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/F5yyerxxCu4.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/fQbtOdMj6DQ.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/FqH3KpRPX8k.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/fRxIl-WVSO8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/fVIgVxfSWyg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/g0pXDNbKRIM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/g2SyHsq1xds.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/g3kVbETPwo0.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ghavsXyIX6k.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/GqtJb16rPlM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/HEqQ9EjJkcg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/HvRnwzXIP08.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/I5JCd1sBcoY.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/i81Z5TNaaho.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ICTXuljpGNU.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/iF8X-JuO974.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/IfkQlHO_ijo.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ijDdr1Dvtjg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/j4bbZfPPyL0.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/JfPdIfC87as.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/JhqjBm20DXo.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/jKXec49RSzI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/JoEA12ZVSRU.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/jtJyZtdj9qk.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/jUnGdpzoW3c.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/kair5uESfJM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/kbRzjntd_KQ.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/L99xkOmY0SE.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/LdRoYK2tIxU.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/M9k6s7tTGTE.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/mgAvnq8aTJs.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/mhegZMrnaBI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/MJ-qe6XtL6U.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/MpkkKwx9NAU.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/mUkjbgWTAAA.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/n1V_M2K1ydY.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/NBlNbABexVg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/nrHEX9Ob4z8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/Oe7CbG7uXY8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ooDlNB_18Qs.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ow1JgNiJ4SI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/P9OUbn3LCvg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/pyu5EwVjnZ8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/qQDD6l6QfXA.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/qso7jAS8ZI0.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/qWT8xdhHiN4.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/qxhR647Aev8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ruc5QznzkM8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/rVbacAgPn9s.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/RYNDO0ooJpg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/s2ysRxn8Zzg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/SiS-i-bTG5g.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/SqjFoVngmZ8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/srSl9IxRrhM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/t4vFgWTh0Sk.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/txFcuIuoq4A.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/V9KTNTmgV-M.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/VjYyv3PP1YI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/VLdBQzkyjDA.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/vQDwz2Q7OEs.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/VqJQQJuc-aI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/vZlIqdu6uLg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/W5h2wipkVrc.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/WV0SVfcq2qI.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/x_8sEg7mgoY.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/xMHtwIwfDMc.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/xpmTGEZEf2M.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/XW00_Xljzg8.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/xyKg-W6eExM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/yczmHjgGrCk.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/yhVE1ZRDQZk.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/YInXXmzd3kM.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/yOBgzcshObw.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/Zahf4x5Y7lg.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ZC9OTaaImfk.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/ZECqk711kwc.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/frames/zo2KR-YF3Ok.jpg` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/logs

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/logs/asr_dead.txt` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/manifest.json

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/manifest.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/tmp

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/tmp/asr/pendientes_425_ids.txt` | (sin describir — añadir a DESCRIPCIONES) | — | — |
| `research/sirli/tmp/asr/top3_pendientes_ids.txt` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/video_index.json

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/video_index.json` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/video_queue_pares.txt

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/video_queue_pares.txt` | (sin describir — añadir a DESCRIPCIONES) | — | — |

## research/sirli/winners.csv

| Ruta | Qué es | Cuándo sí | Cuándo no |
|---|---|---|---|
| `research/sirli/winners.csv` | (sin describir — añadir a DESCRIPCIONES) | — | — |
