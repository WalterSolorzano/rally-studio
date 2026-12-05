"""H-93/H-135: una toma 3D debe responder que es, como funciona y donde va.

El simulacro mostro muchas piezas a la vez y el jurado sin poder contestar esas
tres preguntas. La toma tampoco puede llevar texto dentro del render ni dejar el
producto fuera del 55-75 % del cuadro, y declara la frase de la voz que la
dispara para que imagen y audio no se separen.
"""
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from checks import escena3d_comprensible  # noqa: E402


def _toma(**cambios):
    base = {
        "id": "S04",
        "que_es": "Caja estanca sobre tuberia de 2 pulgadas",
        "como_funciona": "El agua entra, pasa por la camara y el sensor mide presion",
        "donde_va": "Tramo V-14, sector Villa Fontana",
        "producto_pct": 62,
        "texto_en_render": False,
        "frase": "La valvula cierra cuando la presion cae.",
    }
    base.update(cambios)
    return base


def test_toma_completa_pasa():
    assert escena3d_comprensible.revisar([_toma()]) == []


def test_toma_sin_que_es_falla():
    errores = escena3d_comprensible.revisar([_toma(que_es="")])
    assert any("que_es" in e for e in errores)


def test_toma_sin_como_funciona_falla():
    errores = escena3d_comprensible.revisar([_toma(como_funciona="")])
    assert any("como_funciona" in e for e in errores)


def test_toma_sin_donde_va_falla():
    errores = escena3d_comprensible.revisar([_toma(donde_va="")])
    assert any("donde_va" in e for e in errores)


def test_producto_fuera_del_cuadro_falla():
    errores = escena3d_comprensible.revisar([_toma(producto_pct=20)])
    assert any("producto_pct" in e for e in errores)


def test_texto_dentro_del_render_falla():
    errores = escena3d_comprensible.revisar([_toma(texto_en_render=True)])
    assert any("texto" in e for e in errores)


def test_sin_frase_de_voz_falla():
    errores = escena3d_comprensible.revisar([_toma(frase="")])
    assert any("frase" in e for e in errores)


def test_sin_archivo_no_opina(tmp_path):
    assert escena3d_comprensible.main([str(tmp_path / "no-existe.json")]) == 0


def test_archivo_con_una_toma_mala_devuelve_uno(tmp_path):
    ruta = tmp_path / "escenas3d.json"
    ruta.write_text('[{"id": "S04"}]', encoding="utf-8")
    assert escena3d_comprensible.main([str(ruta)]) == 1


def test_frase_ausente_de_la_narracion_falla():
    """H-67/H-133: si la voz no dice la frase, la imagen muestra otra cosa."""
    errores = escena3d_comprensible.revisar(
        [_toma()], narracion="El agua llega a la casa y todo cambia."
    )
    assert any("narracion" in e for e in errores)


def test_frase_dicha_por_la_narracion_pasa():
    narracion = "Antes de abrir, la valvula cierra cuando la presion cae. Luego mide."
    assert escena3d_comprensible.revisar([_toma()], narracion=narracion) == []


def test_frase_compara_sin_acentos_ni_mayusculas():
    narracion = "LA VÁLVULA CIERRA CUANDO LA PRESIÓN CAE."
    assert escena3d_comprensible.revisar([_toma()], narracion=narracion) == []


def test_sin_narracion_no_opina_sobre_la_frase():
    """Sin guion leido no hay contra que comparar; no se inventa el fallo."""
    assert escena3d_comprensible.revisar([_toma()], narracion="") == []

