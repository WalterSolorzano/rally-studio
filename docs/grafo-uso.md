# Uso eficiente del grafo del corpus (Fase 4.2)

> Tarea 4.2 del plan `2026-11-29-base-v2-presupuesto-video-cruces`.
> Todas las cifras de abajo están **medidas** con `scripts/grafo_consulta.py`
> sobre `brain/corpus/graphify-out/graph.json`, no estimadas.

## Estado medido (2026-11-29)

| Pregunta | Respuesta medida |
|---|---|
| Nodos / relaciones | 642 nodos, 650 enlaces |
| ¿`audit/` está en el índice? | **No.** 0 nodos con origen `audit/` (ni `audit/video_ui/`) |
| Tiempo de consulta típica ("precedentes de retos de agua") | **~7 ms**, 11 nodos devueltos (umbral de aceptación: <2000 ms) |
| Nodos alcanzables desde skills activas | **127 / 642 = 19.8 %** |
| Comunidades totales | 129 |

El test `tests/test_grafo_eficiente.py` fija estas garantías: `audit/` fuera del
índice y una consulta típica por debajo de 2 s (se mide con `time.perf_counter`,
no se adivina).

## Cómo se consulta

`graphify query "<tema>" --graph brain/corpus/graphify-out/graph.json` (CLI) o,
desde Python y sin red, `scripts/grafo_consulta.py`:

```python
import grafo_consulta as gq
g = gq.cargar_grafo()
gq.buscar(g, "precedentes de retos de agua")  # -> lista de nodos
```

## Hallazgo P3 — comunidades huérfanas

129 comunidades existen; **buena parte no la referencia ninguna skill activa**.
Las familias dominantes son:

- **`Registro N`** (decenas de entradas) provenientes de `brain/corpus/ganadores_db.md`.
  Son datos de ganadores reales, útiles para precedentes, pero sus nodos cuelgan de
  comunidades individuales que ninguna skill nombra, así que no se alcanzan por
  comunidad (sí por búsqueda de texto).
- **Secciones estructurales** del análisis (`Resumen Ejecutivo`, `Retos priorizados`,
  `2.2 Edición I`, `5.x Eje ...`, `7. Recomendaciones`, `8.2 Fuentes consultadas`):
  son encabezados del documento fuente, no conocimiento consultable por sí mismos.

Esto **no se borra**: el plan prohíbe tocar el grafo sin permiso del dueño. Se
registra como P3. Si en una fase futura se quiere subir el alcance, el camino es
que las skills citen explícitamente esos archivos fuente (así sus nodos pasan a
`referenciados`), no podar comunidades.

## Nota

El grafo no se analiza a sí mismo: `.graphifyignore` excluye `graphify-out/`,
`audit/`, restos de ejecuciones fallidas y tablas de datos sin estructura. Los
nodos de documento que ya estaban dentro solo salen con una reconstrucción
completa con pase semántico, no con `graphify update`.
