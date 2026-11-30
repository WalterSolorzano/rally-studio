"""audit/ debe quedar fuera del grafo y no ser indexado (spec §2)."""

from pathlib import Path


def test_audit_fuera_del_grafo():
    lineas = [
        l.strip()
        for l in Path(".graphifyignore").read_text(encoding="utf-8").splitlines()
    ]
    lineas = [l.split("#")[0].strip() for l in lineas if l.split("#")[0].strip()]
    assert any(l.rstrip("/") == "audit" for l in lineas), "audit/ no esta en .graphifyignore"
