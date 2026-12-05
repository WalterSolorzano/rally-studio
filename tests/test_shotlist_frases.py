"""H-67: cada toma declara la frase de la voz que dispara su entrada.

El simulacro corto la imagen contra un minuto estimado y las frases quedaron
desfasadas 6-16 s en 5 de 6 tomas. La shotlist tiene que decir que frase de
narration.txt abre cada fila, y esa frase tiene que existir en el guion.
"""
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from checks import shotlist_frases  # noqa: E402

CABECERA = "id,act,description,asset_id,asset_type,duration_s,status,notes,frase\n"
NARRACION = "El agua llega turbia. La valvula cierra cuando la presion cae. Fin."


def _escribir(tmp_path, filas, cabecera=CABECERA):
    ruta = tmp_path / "shotlist.csv"
    ruta.write_text(cabecera + "".join(filas), encoding="utf-8")
    return ruta


def test_filas_con_frase_dicha_pasan(tmp_path):
    ruta = _escribir(tmp_path, [
        "S01,I,Agua turbia,asset_s01,still,4,ok,nota,El agua llega turbia\n",
        "S04,II,Valvula,asset_s04,video,6,ok,nota,La valvula cierra cuando la presion cae\n",
    ])
    assert shotlist_frases.revisar(ruta, NARRACION) == []


def test_fila_sin_frase_falla(tmp_path):
    ruta = _escribir(tmp_path, [
        "S01,I,Agua turbia,asset_s01,still,4,ok,nota,\n",
    ])
    errores = shotlist_frases.revisar(ruta, NARRACION)
    assert any("frase" in e for e in errores)


def test_frase_que_la_voz_no_dice_falla(tmp_path):
    ruta = _escribir(tmp_path, [
        "S04,II,Valvula,asset_s04,video,6,ok,nota,Esto no lo dice nadie\n",
    ])
    errores = shotlist_frases.revisar(ruta, NARRACION)
    assert any("narracion" in e for e in errores)


def test_sin_columna_frase_falla(tmp_path):
    ruta = _escribir(
        tmp_path,
        ["S01,I,Agua,asset_s01,still,4,ok,nota\n"],
        cabecera="id,act,description,asset_id,asset_type,duration_s,status,notes\n",
    )
    errores = shotlist_frases.revisar(ruta, NARRACION)
    assert any("columna" in e.lower() for e in errores)


def test_sin_shotlist_no_opina(tmp_path):
    assert shotlist_frases.main([str(tmp_path / "no-existe.csv")]) == 0


def test_shotlist_vacia_no_opina(tmp_path):
    ruta = _escribir(tmp_path, [])
    assert shotlist_frases.revisar(ruta, NARRACION) == []
