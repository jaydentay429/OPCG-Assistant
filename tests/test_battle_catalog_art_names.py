"""Alternate arts play under the base card's name, so [Name] checks also work for them."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import app as appmod  # noqa: E402


def test_alternate_arts_use_the_base_card_name():
    if not appmod.cards_by_id:
        appmod.load_cards_index()
    for art in ("EB01-006-P1", "OP08-001-P1", "P-159-P1", "OP05-062-P1"):
        base = art.rsplit("-", 1)[0]
        got, want = appmod._battle_catalog(art), appmod._battle_catalog(base)
        for key in ("name", "name_en", "cost", "power", "colors_en"):
            assert got.get(key) == want.get(key), (art, key)
        assert got["card_id"] == art
