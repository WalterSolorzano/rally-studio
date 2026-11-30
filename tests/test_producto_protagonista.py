"""Tarea 5.1: la primera pantalla debe referenciar al protagonista.

`protagonista` ya era obligatorio; ahora la pantalla marcada `primero: true`
tiene que nombrarlo (o declarar `protagonista` propio). No se mide dominancia
visual: solo que el plan no hable de dos cosas distintas.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "verificar_producto.py"

PLAN = {
    "piece_type": "app-movil",
    "plataforma": "Android 12+, uso a una mano",
    "protagonista": "telefono con la pantalla del registro abierto",
    "metafora": "una libreta que se llena sola",
    "pantallas": [
        {"id": "principal", "muestra": "registro del dia",
         "accion_simulada": "marcar y guardar", "primero": True},
        {"id": "historial", "muestra": "serie de la semana",
         "accion_simulada": "abrir una fila"},
    ],
    "estados": ["hover", "focus", "disabled", "vacío", "error"],
    "motion": {"que": "entrada de la fila nueva", "duracion": "160ms",
               "tipo": "ease-out", "reduced": "solo cambio de opacidad"},
    "iconografia": "trazo uniforme 1.5px sin relleno",
    "data_source": "research/claims.json + mock [SIMULADO]",
    "marco": "bisel de telefono 390x844",
    "modulos": {
        "core": ["registro"],
        "opcional": [],
        "descartable": [{"nombre": "ajustes", "motivo": "no se juzga en 120 s"}],
    },
}


def correr(tmp_path, plan) -> subprocess.CompletedProcess:
    archivo = tmp_path / "brief.json"
    archivo.write_text(json.dumps({"producto": plan}, ensure_ascii=False), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--brief", str(archivo)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def test_primera_pantalla_que_referencia_al_protagonista_pasa(tmp_path):
    r = correr(tmp_path, PLAN)
    assert r.returncode == 0, r.stdout + r.stderr


def test_primera_pantalla_que_no_lo_referencia_falla(tmp_path):
    plan = json.loads(json.dumps(PLAN))
    plan["pantallas"][0]["muestra"] = "mapa de la ciudad"
    plan["pantallas"][0]["accion_simulada"] = "arrastrar el pin"
    r = correr(tmp_path, plan)
    assert r.returncode == 1, r.stdout
    assert "no referencia al protagonista" in r.stdout


def test_pantalla_puede_declarar_su_protagonista(tmp_path):
    plan = json.loads(json.dumps(PLAN))
    plan["pantallas"][0]["muestra"] = "mapa de la ciudad"
    plan["pantallas"][0]["accion_simulada"] = "arrastrar el pin"
    plan["pantallas"][0]["protagonista"] = "telefono"
    r = correr(tmp_path, plan)
    assert r.returncode == 0, r.stdout + r.stderr


def test_protagonista_propio_ajeno_falla(tmp_path):
    plan = json.loads(json.dumps(PLAN))
    plan["pantallas"][0]["muestra"] = "mapa de la ciudad"
    plan["pantallas"][0]["accion_simulada"] = "arrastrar el pin"
    plan["pantallas"][0]["protagonista"] = "satelite"
    r = correr(tmp_path, plan)
    assert r.returncode == 1, r.stdout
    assert "no referencia al protagonista" in r.stdout


def test_protagonista_booleano_no_basta(tmp_path):
    plan = json.loads(json.dumps(PLAN))
    plan["pantallas"][0]["muestra"] = "mapa de la ciudad"
    plan["pantallas"][0]["accion_simulada"] = "arrastrar el pin"
    plan["pantallas"][0]["protagonista"] = True
    r = correr(tmp_path, plan)
    assert r.returncode == 1, r.stdout
    assert "no referencia al protagonista" in r.stdout
