# Mapa de cruces de datos — Base v2

> Tarea 0.2 del plan `2026-11-29-base-v2-presupuesto-video-cruces`.
> Construido leyendo el código real (`checks/coherencia.py`, `scripts/gen_site.py`,
> `scripts/gen_budget.py`, `scripts/build_shotlist.py`, `scripts/verificar_producto.py`),
> no suponiendo. Esta tarea **no arregla nada**: los `HUECO` y `PARCIAL` alimentan la Fase 4.

Estados: **CUBIERTO** = hay test/código que lo valida de punta a punta · **PARCIAL** = se valida
a medias o se ignora a propósito · **HUECO** = nada lo valida.

| dato | origen | destinos | cruce_actual | estado |
|---|---|---|---|---|
| cifras del presupuesto ↔ guion ↔ pautado ↔ sitio | `budget/budget.json` | guion, narración, pautado, sitio | `checks/coherencia.py::comparar` extrae cifras de los entregables y las cruza, PERO `_cifras_de_presupuesto` mete los números del presupuesto en el set `ignorar`: una cifra de costo que aparezca en pautado y no en guion **no se persigue**. Desde 2.3, `coherencia.costos_declarados` cruza los costos declarados en guion/narración con la suma verificada del presupuesto (el `.docx` del pautado todavía se salta). | CUBIERTO |
| cantidades del BOM ↔ partidas del presupuesto | `budget/bom.csv` | `budget/budget.json` | Nadie cruza el BOM con el presupuesto. `build_shotlist._cargar_bom` lee el BOM sólo para enriquecer dimensiones del shotlist; `gen_budget.py` no lo abre. Una partida puede no existir en el BOM y nada avisa. Desde 2.3, `coherencia.materiales_en_bom` lo cruza. | CUBIERTO |
| materiales de la ficha 3D ↔ materiales del presupuesto | ficha técnica 3D (`skills/modelo-3d-blender`) | `budget/budget.json` | La skill 3D toma dimensiones del BOM, pero ningún test cruza los materiales de la ficha 3D con las partidas del presupuesto. Desde 2.3, `coherencia.material_coincide_ficha` lo cruza. | CUBIERTO |
| claims con URL ↔ afirmaciones del dossier | `research/claims.json` | dossier, sitio | `gen_site.claims_con_fuente` exige ≥3 claims con `url` para publicar el sitio, y `coherencia._cifras_de_claims` da por respaldadas sus cifras. El **dossier** no tiene test que exija URL por afirmación. | PARCIAL |
| tipo de solución ↔ tipo de sitio ↔ recorrido del video | `brief.json` / plan de producto (`piece_type`) | `gen_site.py --tipo`, `shots/recorrido_ui.yaml` | `verificar_producto` valida `piece_type ∈ TIPOS` dentro del plan, pero nada liga ese tipo con el `--tipo` con que se generó el sitio ni con el recorrido del video (que todavía no existe). Desde 4.1, `cruces_faltantes.tipos_coherentes` liga los tres. | CUBIERTO |
| afirmaciones del pautado ↔ claims con URL | `docs/pautado_draft.docx` | `research/claims.json` | Cubierto: toda cifra significativa del pautado debe existir en claims o en presupuesto, si no `coherencia.comparar` la marca. | CUBIERTO |
| moneda del brief ↔ partidas del presupuesto | `brief.json` (`exchange_rate_bcn`) | `budget/budget.json` (`unit_cost_nio`/`unit_cost_usd`) | `scripts/moneda.py::contexto` decide NIO/USD según el certamen; `validate_budget` convierte y avisa si falta `unit_cost_usd` o la tasa. | CUBIERTO |

## Lectura para la Fase 4

- **Cerrado (HUECO → CUBIERTO):** BOM ↔ presupuesto (`materiales_en_bom`); materiales de ficha 3D ↔
  presupuesto (`material_coincide_ficha`); tipo de solución ↔ sitio ↔ recorrido del video
  (`cruces_faltantes.tipos_coherentes`).
- **Completado (PARCIAL → CUBIERTO):** cifras de presupuesto ↔ entregables (`costos_declarados`,
  salvo el `.docx` del pautado).
- **Sigue PARCIAL (no pedido por el plan):** claims con URL ↔ afirmaciones del dossier; se marca
  el claim sin URL (`claims_sin_url`) pero el dossier no exige URL por afirmación.
- **No tocar (CUBIERTO):** pautado ↔ claims; moneda ↔ presupuesto.
