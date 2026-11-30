"""Tarea 1.9: el material de la ficha 3D coincide con la partida del presupuesto.

Ficha `blender/ficha_<shot_id>.md` con tabla de materiales y partida de
`budget/budget.json` para el asset de esa toma: si el material no coincide
(ficha "aluminio" vs partida "plastico"), es P1.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "checks"))

import coherencia as co  # noqa: E402

FICHA = """# Ficha S01

| pieza | material | por que | color |
|---|---|---|---|
| carcasa | aluminio anodizado | rigidez | gris |
| tapa | aluminio | ligereza | gris |
"""

FICHA_SIN_TABLA = "# Ficha S01\n\nSin tabla de materiales.\n"


def _preparar(tmp_path, ficha_texto, partidas, asset="sensor_x"):
    blender = tmp_path / "blender"
    blender.mkdir()
    (blender / "ficha_s01.md").write_text(ficha_texto, encoding="utf-8")
    shots = tmp_path / "shots"
    shots.mkdir()
    (shots / "s01.yaml").write_text(
        "id: s01\nasset_id: %s\nowner: modeler\n" % asset, encoding="utf-8")
    return blender, shots


def test_material_de_ficha_distinto_al_presupuesto_es_p1(tmp_path):
    blender, shots = _preparar(tmp_path, FICHA, [{
        "element": "Carcasa", "asset_id": "sensor_x", "material": "plastico ABS",
        "units": 1, "unit_cost_usd": 10,
    }])
    h = co.materiales_ficha_3d(partidas=[{
        "element": "Carcasa", "asset_id": "sensor_x", "material": "plastico ABS",
        "units": 1, "unit_cost_usd": 10}], dir_blender=blender, dir_shots=shots)
    assert h and h[0]["gravedad"] == "importante", h
    assert "aluminio" in h[0]["que"]


def test_material_coincidente_no_es_hallazgo(tmp_path):
    blender, shots = _preparar(tmp_path, FICHA, [])
    h = co.materiales_ficha_3d(partidas=[{
        "element": "Carcasa", "asset_id": "sensor_x", "material": "Aluminio",
        "units": 1, "unit_cost_usd": 10}], dir_blender=blender, dir_shots=shots)
    assert h == [], h


def test_ficha_sin_tabla_de_materiales_no_opina(tmp_path):
    blender, shots = _preparar(tmp_path, FICHA_SIN_TABLA, [])
    h = co.materiales_ficha_3d(partidas=[{
        "element": "Carcasa", "asset_id": "sensor_x", "material": "plastico",
        "units": 1, "unit_cost_usd": 10}], dir_blender=blender, dir_shots=shots)
    assert h == [], h


def test_partida_de_otro_asset_no_se_cruza(tmp_path):
    blender, shots = _preparar(tmp_path, FICHA, [])
    h = co.materiales_ficha_3d(partidas=[{
        "element": "Carcasa", "asset_id": "otro", "material": "plastico",
        "units": 1, "unit_cost_usd": 10}], dir_blender=blender, dir_shots=shots)
    assert not [x for x in h if x["gravedad"] == "importante"], h
    assert h and "sensor_x" in h[0]["que"], h


def test_ficha_sin_asset_id_avisa_y_no_aprueba_en_falso(tmp_path):
    blender = tmp_path / "blender"
    blender.mkdir()
    (blender / "ficha_s01.md").write_text(FICHA, encoding="utf-8")
    h = co.materiales_ficha_3d(partidas=[{
        "element": "Carcasa", "material": "plastico"}],
        dir_blender=blender, dir_shots=tmp_path / "shots")
    assert h and h[0]["gravedad"] == "menor", h
    assert "asset_id" in h[0]["que"]


def test_bom_csv_es_fuente_de_material(tmp_path):
    blender, shots = _preparar(tmp_path, FICHA, [])
    bom = {"sensor_x": {"asset_id": "sensor_x", "nombre": "Sensor", "material": "plastico"}}
    h = co.materiales_ficha_3d(partidas=[], dir_blender=blender, dir_shots=shots, bom=bom)
    assert h and h[0]["gravedad"] == "importante", h
    assert "aluminio" in h[0]["que"]


def test_bom_csv_coincidente_no_es_hallazgo(tmp_path):
    blender, shots = _preparar(tmp_path, FICHA, [])
    bom = {"sensor_x": {"asset_id": "sensor_x", "nombre": "Sensor", "material": "aluminio"}}
    h = co.materiales_ficha_3d(partidas=[], dir_blender=blender, dir_shots=shots, bom=bom)
    assert h == [], h
