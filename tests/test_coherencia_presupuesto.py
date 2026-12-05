"""Task 2.3: cruces presupuesto <-> BOM <-> ficha 3D <-> claims.

Cada cruce es una funcion pura sobre datos ya cargados, para poder probarlo sin
depender de archivos reales del repo.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "checks"))

import coherencia as co  # noqa: E402


def test_guion_declara_costo_distinto_al_presupuesto_verificado():
    partidas = [{
        "element": "Kit completo", "units": 1, "unit_cost_usd": 6000.0,
        "verificado": True, "fuente_url": "https://x", "evidencia": "e.png",
    }]
    h = co.costos_declarados("El piloto cuesta $5,760 en total.", partidas)
    assert h and h[0]["gravedad"] == "importante"


def test_costo_que_coincide_no_es_hallazgo():
    partidas = [{
        "element": "Kit completo", "units": 1, "unit_cost_usd": 6000.0,
        "verificado": True, "fuente_url": "https://x", "evidencia": "e.png",
    }]
    assert co.costos_declarados("El piloto cuesta $6,000.", partidas) == []


def test_anio_de_fuente_y_numero_de_reto_no_son_cifras_del_pitch():
    texto = "Desafío #03. La fuga creció 20 % en 72 horas (Banco Mundial, 2020). ENACAL, 2023."
    cifras = co.extraer(texto)
    assert "2020" not in cifras
    assert "2023" not in cifras
    assert "03" not in cifras


def test_costo_en_cordobas_se_compara_contra_cordobas():
    partidas = [{
        "element": "Kit completo", "units": 1, "unit_cost_usd": 757.82,
        "unit_cost_nio": 27751.38,
        "verificado": True, "fuente_url": "https://x", "evidencia": "e.png",
    }]
    assert co.costos_declarados("El piloto cuesta C$27,751.", partidas) == []


def test_costo_en_cordobas_no_cuadra_contra_cordobas():
    partidas = [{
        "element": "Kit completo", "units": 1, "unit_cost_usd": 757.82,
        "unit_cost_nio": 27751.38,
        "verificado": True, "fuente_url": "https://x", "evidencia": "e.png",
    }]
    h = co.costos_declarados("El piloto cuesta C$30,000.", partidas)
    assert h and "C$" in h[0]["que"]


def test_partida_sin_bom_es_rojo():
    bom = {"tornillo_m3": {"nombre": "Tornillo M3"}}
    partidas = [{"element": "Sensor X", "tipo": "electronica", "units": 1,
                 "unit_cost_usd": 50}]
    h = co.materiales_en_bom(partidas, bom)
    assert h and h[0]["gravedad"] == "importante"


def test_partida_de_servicio_no_exige_bom():
    partidas = [{"element": "Capacitacion al equipo", "tipo": "servicio"}]
    assert co.materiales_en_bom(partidas, {}) == []


def test_material_distinto_ficha3d_es_rojo():
    ficha = {"carcasa_principal": {"material": "aluminio"}}
    partidas = [{"element": "Carcasa principal", "asset_id": "carcasa_principal",
                 "material": "ABS"}]
    h = co.material_coincide_ficha(partidas, ficha)
    assert h and h[0]["gravedad"] == "importante"


def test_claims_sin_url_avisa():
    claims = [{"stat": "60% de los hogares no tiene agua", "source": "INIDE"}]
    h = co.claims_sin_url(claims)
    assert h and h[0]["gravedad"] in ("importante", "menor")
