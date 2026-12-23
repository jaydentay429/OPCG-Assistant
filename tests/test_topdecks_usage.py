"""Environment ranking and card usage (/topdecks/ranking, /topdecks/card-usage)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pytest  # noqa: E402
from fastapi import HTTPException, Response  # noqa: E402

import app  # noqa: E402


def _deck(did, leader, date, placement, cards, fmt="jp", meta="japan-op18"):
    return {
        "id": did,
        "leader": leader,
        "date": date,
        "placement": placement,
        "format": fmt,
        "meta_slug": meta,
        "cards": cards,
    }


DECKS = [
    _deck("d1", "OP01-001", "12/20/2026", "1st Place", {"OP01-001": 1, "OP01-016": 4, "OP01-013": 2}),
    _deck("d2", "OP01-001-P1", "12/07/2026", "1st", {"OP01-016": 2, "OP01-016-P1": 2}),
    _deck("d3", "ST01-001", "12/06/2026", "Top 8", {"OP01-016": 1}, fmt="en", meta="english-op18"),
    _deck("d4", "ST01-001", "12/20/2026", "1st", {"OP01-016": 4}, meta="japan-op17"),
    _deck("d5", "OP01-001", "12/01/2026", "Top 16", {}),
    # 11/20 is 31 days counting both ends: in the environment, outside the 30-day window.
    _deck("d6", "OP01-001", "11/20/2026", "1st", {"OP01-013": 4}),
]
METAS = "japan-op18,english-op18"


@pytest.fixture(autouse=True)
def decks(monkeypatch):
    monkeypatch.setattr(app, "ensure_topdecks_data_fresh", lambda: None)
    monkeypatch.setattr(app, "topdecks_decks_sorted", DECKS)
    monkeypatch.setattr(app, "topdecks_by_id", {d["id"]: d for d in DECKS})
    monkeypatch.setattr(app, "_environment_stats_cache", {"mtime": None, "stats": {}})


def test_ranking_counts_only_the_environment():
    out = app.topdecks_ranking(Response(), metas=METAS)
    assert out["total_decks"] == 4
    assert [r["leader"] for r in out["items"]] == ["OP01-001", "ST01-001"]
    luffy = out["items"][0]
    assert (luffy["decks"], luffy["wins"], luffy["top_finishes"]) == (3, 2, 2)
    assert (luffy["environment_decks"], out["environment_decks"]) == (4, 5)
    assert out["first_date"] == "2026-12-01"
    assert luffy["champion"]["id"] == "d1"
    # 14 days ending on the newest deck: 12/07 is the first day inside, 12/06 is out.
    assert out["recent_from"] == "2026-12-07"
    assert (luffy["recent"], out["items"][1]["recent"], out["recent_decks"]) == (2, 0, 2)
    # Parallel arts merge, the leader is not a key card, and the deck without a list is not a sample.
    assert [(c["id"], c["rate"], c["avg_qty"]) for c in luffy["key_cards"]] == [
        ("OP01-016", 1.0, 4.0),
        ("OP01-013", 0.5, 2.0),
    ]


def test_card_usage_lists_leaders():
    out = app.topdecks_card_usage(Response(), metas=METAS)
    assert out["total_decks"] == 3
    row = out["cards"]["OP01-016"]
    assert (row["decks"], row["avg_qty"], row["leader_count"]) == (3, 3.0, 2)
    assert row["leaders"][0] == {"leader": "OP01-001", "decks": 2, "of": 2, "avg_qty": 4.0}
    assert "OP01-001" not in out["cards"]
    assert set(out["leaders"]) == {"OP01-001", "ST01-001"}


def test_unknown_environment_is_404():
    with pytest.raises(HTTPException) as err:
        app.topdecks_ranking(Response(), metas="nope")
    assert err.value.status_code == 404
