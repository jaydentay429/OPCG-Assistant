"""Mode for the battle test suite.

Tests written before card scripts exercise the legacy text-guessed effects, so
they run with ``BATTLE_EFFECT_SOURCE=legacy``. Tests under ``scripts/`` run in
the default script mode (see ``battle/card_scripts.py``).
"""

from __future__ import annotations

from pathlib import Path

import pytest

_SCRIPTS_DIR = Path(__file__).resolve().parent / "scripts"


@pytest.fixture(autouse=True)
def _battle_effect_source(request, monkeypatch):
    path = Path(str(request.node.fspath)).resolve()
    if _SCRIPTS_DIR in path.parents:
        monkeypatch.setenv("BATTLE_EFFECT_SOURCE", "scripts")
    else:
        monkeypatch.setenv("BATTLE_EFFECT_SOURCE", "legacy")
    yield
