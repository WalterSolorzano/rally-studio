# Plantilla de hallazgo

Cada hallazgo de las rondas (`scripts/ronda.py`) se escribe con este formato en
`audit/hallazgos/YYYY-MM-DD.md` y en `audit/hallazgos/index.json`:

```
- [SEVERIDAD] ronda=N archivo:línea
  impacto: <qué se rompe si no se corrige>
  patrón: <regla de §1 que se viola>
  evidencia: <texto o comando que prueba el hallazgo>
  acción: <qué hacer>
  estado: PENDIENTE_APROBACION | EN_PROGRESO | RESUELTO
```

Severidad: **P0** rompe la entrega o filtra datos (abre incidente en `docs/incidentes/`);
**P1** regresión con impacto; **P2** deuda con riesgo futuro; **P3** informativo / repo vacío.
