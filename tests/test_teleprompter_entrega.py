# -*- coding: utf-8 -*-
"""El teleprompter dice como decirlo, no solo que decir (SIMULACRO §124/§128).

La voz es humana: la fuerza y la pausa de cada frase son parte del guion.
Una cifra se dice sola y se deja caer; una frase larga obliga a respirar;
el cierre baja. Sin esta guia el locutor lee plano y la cifra se pierde.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "skills" / "guion-storyboard"))
sys.path.insert(0, str(RAIZ / "scripts"))

import gen_teleprompter as gt  # noqa: E402

TEXTO = (
    "Cada semana se pierde una tonelada de fruta en el mercado. "
    "El modulo seca en seis horas lo que el sol tarda tres dias. "
    "El sensor corta cuando la humedad baja del doce por ciento porque la pieza "
    "no debe quedar demasiado seca ni demasiado humeda en el puesto del mercado. "
    "Volvemos al mismo puesto."
)


def test_una_pista_por_frase():
    guia = gt.guia_de_entrega(TEXTO)
    assert len(guia) == 4
    assert [p["frase"] for p in guia][0].startswith("Cada semana")


def test_el_acto_abre_fuerte():
    assert gt.guia_de_entrega(TEXTO)[0]["fuerza"] == "alta"


def test_la_cifra_se_dice_fuerte_y_se_deja_caer():
    guia = gt.guia_de_entrega(TEXTO)
    assert guia[1]["fuerza"] == "alta"
    assert guia[1]["pausa"] >= 0.7


def test_frase_larga_obliga_a_respirar():
    guia = gt.guia_de_entrega(TEXTO)
    assert guia[2]["respira"] is True
    assert guia[2]["pausa"] >= 0.9


def test_el_cierre_baja():
    assert gt.guia_de_entrega(TEXTO)[-1]["fuerza"] == "baja"


def test_sin_texto_no_hay_guia():
    assert gt.guia_de_entrega("") == []


def test_los_datos_llevan_la_guia_y_la_plantilla_la_pinta():
    html, datos, _ = gt.construir({"I": "Hola.", "II": "", "III": "", "IV": ""},
                                  [], {}, 135, {"demo": False})
    assert datos["entrega"]["I"][0]["fuerza"] == "alta"
    assert '"entrega"' in html
    plantilla = (RAIZ / "skills" / "guion-storyboard" /
                 "plantilla_teleprompter.html").read_text(encoding="utf-8")
    assert "DATA.entrega" in plantilla
