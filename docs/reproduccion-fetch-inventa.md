# Reproducción del fallo: `fetch` no ve precios y el agente los inventa

> Tarea 0.3 del plan `2026-11-29-base-v2-presupuesto-video-cruces`.
> Esta es la **línea base**: sin una reproducción documentada no se acepta el fix de la Fase 2.

Fecha: 2026-11-29. Entorno: Windows, Python 3.13, navegador real (browse MCP) conectado.

## Contexto honesto

`brief.json` está en blanco (estado base del repo: el cerebro espera), así que **no hay un ítem
real del proyecto** que cotizar. Se reproduce el mecanismo con una tienda dinámica pública y
estable —un demo de carrito en React— porque lo que se prueba es el **camino de lectura**
(`urllib`/`fetch` vs. navegador), no el producto concreto. El ítem de muestra va marcado
`[SIMULADO]` cuando aparezca como dato del proyecto.

## Paso 1 — Camino actual (`fetch`) contra una página dinámica

Petición con `urllib.request` (mismo patrón que `scripts/bajar_fuentes.py::pedir`:

```python
urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "…Chrome/120"}), timeout=20)
```

| URL | Bytes devueltos | `$` en el HTML | ¿Precio visible? |
|---|---|---|---|
| `https://react-shopping-cart-67954.firebaseapp.com/` | 2058 | 0 | **NO** |
| `https://webscraper.io/test-sites/e-commerce/scroll` | 31257 | sí (p. ej. `$1244.99`) | sí (servidor lo renderiza) |
| `https://books.toscrape.com/` | 51274 | 0 (usa `£`) | n/a |

El demo React devuelve **2058 bytes**: el armazón del SPA. Los productos y sus precios se montan
en el cliente después de cargar el JS, así que no están en el HTML que ve `fetch`. La tienda de
`webscraper.io` **sí** trae precios porque el servidor los renderiza; sirve de contraste: "unas
páginas funcionan, las dinámicas no", y el agente no distingue una de otra.

## Paso 2 — Qué inventa el agente y dónde queda

El camino de presupuesto **no tiene código que adquiera precios** (ver `docs/inventario-base-v2.md`:
`gen_budget.py` sólo formatea `budget.json`; `validate_budget.py` sólo valida forma). El precio
entra cuando el agente redacta la semilla `budget/budget.json`. Si el `fetch` de la página
dinámica no devuelve precio, el agente no tiene de dónde copiarlo y **estima**.

El dato inventado queda en estos campos de cada fila de `budget/budget.json`:

- `unit_cost_usd` / `unit_cost_nio` — el número (lo que se inventa)
- `date` — la fecha de "cotización" (presente aunque nunca se cotizó)
- `url` — la URL de la página (real, pero sin evidencia de que el precio salió de ahí)

Nada en `validate_budget.py` detecta este caso: una fila con URL válida, fecha y descripción de
≥6 palabras **pasa** aunque el precio sea inventado. Ese es el hueco que cierra la Fase 2.

## Paso 3 — Camino alternativo: navegador real (MCP)

Se abrió la **misma** URL con el navegador real (browse MCP) y se leyó el árbol de accesibilidad:

```json
{ "navigatedUrl": "https://react-shopping-cart-67954.firebaseapp.com/",
  "hasPrice": true,
  "sample": ["$10.90", "$1.21", "$13.25", "$4.42", "$25.90"] }
```

**Resultado: el navegador sí ve los precios** que `fetch` no ve. La página es la misma; lo que
cambia es que el navegador ejecuta el JS y espera el render. Esto confirma que la vía correcta
es navegar de verdad (Playwright/Browser MCP) y capturar evidencia, no `fetch` + estimación.

## Conclusión

- `fetch` sobre página dinámica → HTML sin precios → el agente estima → precio inventado en
  `budget/budget.json` → `validate_budget.py` no lo detecta. **Fallo reproducido.**
- Navegador real → mismo HTML + JS ejecutado → precios visibles. **Vía correcta confirmada.**
- La Fase 2 debe: exigir `fuente_url` + evidencia capturada + `verificado`, y degradar a
  `[PENDIENTE_VERIFICACION]` cuando falte, nunca estimar.
