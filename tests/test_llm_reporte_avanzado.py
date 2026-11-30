"""Observabilidad por usuario y proyección de costo (Fase 5.3)."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import llm_reporte  # noqa: E402

FECHA = "2026-11-29"


def _escribir(tmp_path, lineas):
    ruta = tmp_path / "calls.jsonl"
    ruta.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in lineas) + "\n",
                    encoding="utf-8")
    return ruta


def _llamada(usuario, costo, ti=100, to=50, espera=0, ok=True, fecha=FECHA):
    return {"ts": f"{fecha}T10:00:00", "tokens_in": ti, "tokens_out": to,
            "costo_usd": costo, "agente": "a", "usuario": usuario,
            "espera_s": espera, "ok": ok}


def test_por_usuario_desglosa_y_suma_a_6_decimales(tmp_path):
    ruta = _escribir(tmp_path, [
        _llamada("u1", 0.1, espera=4),
        _llamada("u2", 0.2, espera=6),
        _llamada("u1", 0.0, ti=0, to=0, espera=0, ok=False),  # denegada de u1
        _llamada("u9", 9.9, fecha="2026-11-28"),               # otro día, no cuenta
    ])
    detalle = llm_reporte.por_usuario(ruta, fecha=FECHA)
    assert set(detalle) == {"u1", "u2"}
    assert detalle["u1"]["tokens_in"] == 100
    assert detalle["u1"]["tokens_out"] == 50
    assert detalle["u1"]["denegadas"] == 1
    assert detalle["u1"]["espera_media_s"] == 2.0  # (4+0)/2
    assert detalle["u2"]["espera_media_s"] == 6.0
    total = sum(v["costo_usd"] for v in detalle.values())
    assert round(total, 6) == 0.3


def test_proyeccion_consumo_alto_genera_aviso(tmp_path):
    # 8 USD gastados a la hora 4 → ritmo 2/h → cierre 48 > 5
    ruta = _escribir(tmp_path, [_llamada("u1", 8.0)])
    p = llm_reporte.proyeccion(ruta, fecha=FECHA, presupuesto_usd=5.0, ahora_hora=4.0)
    assert p["aguanta"] is False
    assert p["alerta_p1"] is True
    assert p["mensaje"]


def test_proyeccion_consumo_bajo_silencio(tmp_path):
    # 0.5 USD a la hora 12 → ritmo ~0.0417/h → cierre ~1.0 <= 5
    ruta = _escribir(tmp_path, [_llamada("u1", 0.5)])
    p = llm_reporte.proyeccion(ruta, fecha=FECHA, presupuesto_usd=5.0, ahora_hora=12.0)
    assert p["aguanta"] is True
    assert p["alerta_p1"] is False
    assert p["mensaje"] is None


def test_sin_archivo_todo_en_cero(tmp_path):
    ruta = tmp_path / "nada.jsonl"
    detalle = llm_reporte.por_usuario(ruta, fecha=FECHA)
    assert detalle == {}
