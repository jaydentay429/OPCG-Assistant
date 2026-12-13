"""--max-minutes: stop cleanly, save prices and checkpoint, next run resumes."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import sync_yuyutei_prices as sy  # noqa: E402


def test_max_minutes_stops_and_checkpoints(tmp_path, monkeypatch):
    price_path = tmp_path / "market_prices.json"
    cursor_path = tmp_path / "yuyu_sync_cursor.json"
    monkeypatch.setattr(sy, "PRICE_PATH", price_path)
    monkeypatch.setattr(sy, "CURSOR_PATH", cursor_path)
    ids = ["OP01-001", "OP01-002", "OP01-003", "OP01-004"]
    monkeypatch.setattr(sy, "load_card_ids", lambda limit: list(ids))
    monkeypatch.setattr(sy, "_known_family_ids", lambda base: {base})
    monkeypatch.setattr(sy, "notify_progress", lambda msg: None)
    monkeypatch.setattr(sy.time, "sleep", lambda s: None)

    fetched: list[str] = []

    def fake_fetch(session, members, deep_variant_check=True):
        fetched.extend(members)
        return {cid: (100, "ok_exact") for cid in members}

    monkeypatch.setattr(sy, "fetch_family_prices_from_yuyutei", fake_fetch)

    # Each monotonic() call advances 1 minute: the deadline (2 min) is hit
    # after a couple of families, never on the first one.
    clock = {"t": 0.0}

    def fake_monotonic():
        clock["t"] += 60.0
        return clock["t"]

    monkeypatch.setattr(sy.time, "monotonic", fake_monotonic)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "sync_yuyutei_prices.py",
            "--rotate-families",
            "--by-family",
            "--stop-on-429",
            "--batch-size",
            "40",
            "--max-minutes",
            "2",
        ],
    )
    sy.main()

    assert 0 < len(fetched) < len(ids)
    saved = json.loads(price_path.read_text(encoding="utf-8"))["cards"]
    for cid in fetched:
        assert saved[cid]["current_price"] == 100
    cursor = json.loads(cursor_path.read_text(encoding="utf-8"))
    assert set(cursor["done"]) == set(fetched)
    assert cursor["stopped_on_429"] is False
