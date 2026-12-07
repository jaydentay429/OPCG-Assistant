"""The API picks up a rewritten cards_by_id.json without a restart."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import app as appmod  # noqa: E402


def _row(card_id: str, name: str) -> dict:
    return {"card_id": card_id, "name": name, "name_en": name, "category": "Character", "colors": ["紅"]}


def _write(path: Path, rows: dict, mtime: float) -> None:
    path.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    os.utime(path, (mtime, mtime))


@pytest.fixture()
def tmp_index(tmp_path, monkeypatch):
    path = tmp_path / "cards_by_id.json"
    _write(path, {"OP01-001": _row("OP01-001", "A")}, 1_000_000)
    monkeypatch.setattr(appmod, "INDEX_PATH", path)
    saved_mtime = appmod.cards_index_mtime
    appmod.load_cards_index()
    appmod.cards_index_mtime = 1_000_000
    yield path
    monkeypatch.undo()
    appmod.cards_index_mtime = saved_mtime
    appmod.load_cards_index()
    appmod.rebuild_local_image_url_map()
    appmod.rebuild_filter_index()


def test_unchanged_file_is_not_reloaded(tmp_index):
    assert appmod.reload_cards_index_if_changed() is False
    assert set(appmod.cards_by_id) == {"OP01-001"}


def test_newer_file_adds_cards(tmp_index):
    _write(tmp_index, {"OP01-001": _row("OP01-001", "A"), "P-162": _row("P-162", "Mr.王子")}, 1_000_100)
    assert appmod.reload_cards_index_if_changed() is True
    assert "P-162" in appmod.cards_by_id
    assert appmod.cards_index_mtime == 1_000_100
    assert appmod.reload_cards_index_if_changed() is False


def test_broken_file_keeps_previous_snapshot(tmp_index):
    tmp_index.write_text('{"OP01-001": {', encoding="utf-8")
    os.utime(tmp_index, (1_000_200, 1_000_200))
    assert appmod.reload_cards_index_if_changed() is False
    assert set(appmod.cards_by_id) == {"OP01-001"}
    # Not marked as loaded: a later, complete write is still picked up.
    assert appmod.cards_index_mtime == 1_000_000
    _write(tmp_index, {"OP01-001": _row("OP01-001", "A"), "P-162": _row("P-162", "Mr.王子")}, 1_000_300)
    assert appmod.reload_cards_index_if_changed() is True
    assert "P-162" in appmod.cards_by_id


def test_check_is_throttled(tmp_index, monkeypatch):
    started: list[object] = []

    class _FakeThread:
        def __init__(self, target, daemon):
            started.append(target)

        def start(self):
            pass

    monkeypatch.setattr(appmod.threading, "Thread", _FakeThread)
    monkeypatch.setattr(appmod, "_cards_index_last_check", 0.0)
    _write(tmp_index, {"OP01-001": _row("OP01-001", "B")}, 1_000_400)
    appmod.ensure_cards_index_fresh(now=1_000.0)
    appmod.ensure_cards_index_fresh(now=1_010.0)  # inside the 60 s window
    assert started == [appmod.reload_cards_index_if_changed]
    appmod.ensure_cards_index_fresh(now=1_100.0)
    assert len(started) == 2
