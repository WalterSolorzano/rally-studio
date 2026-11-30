"""llm_limite.py — límite global de IA y cache local del corpus (spec §2)."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "scripts") not in sys.path:
    sys.path.insert(0, str(RAIZ / "scripts"))

import llm_limite  # noqa: E402


def test_llamada_21_del_mismo_usuario_denegada():
    lim = llm_limite.LimiteLlm(user_max=20, global_max=10_000)
    for _ in range(20):
        assert lim.permitir("ana", "P1")[0] is True
    assert lim.permitir("ana", "P1")[0] is False


def test_limite_global_deniega_p3_pero_no_p0():
    lim = llm_limite.LimiteLlm(user_max=10_000, global_max=5)
    for i in range(5):
        assert lim.permitir(f"u{i}", "P2")[0] is True
    assert lim.permitir("nuevo", "P3")[0] is False
    assert lim.permitir("nuevo", "P0")[0] is True


def test_corpus_no_incrementa_contador(tmp_path):
    brain = tmp_path / "brain"
    brain.mkdir()
    (brain / "x.md").write_text("El certamen dura veinticuatro horas.", encoding="utf-8")
    lim = llm_limite.LimiteLlm(user_max=20, global_max=100)
    resp = llm_limite.corpus_responde("cuanto dura el certamen", raiz=brain)
    assert resp is not None
    assert len(lim.llamadas) == 0
