"""Deck ranking and card usage for one tournament environment (pure functions, no app state).

An environment is a set of meta page slugs (its Japan/Asia page and its English page).
Decks are the published top-placing lists, so every number here is a share of those decks,
not a win rate and not a share of everyone who entered.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

# An environment page keeps collecting decks across a set release, so ranking all of it puts
# decks from before the new set beside today's. The ranking therefore covers its last 30 days.
WINDOW_DAYS = 30
RECENT_DAYS = 14
KEY_CARD_LIMIT = 6
USAGE_LEADER_LIMIT = 4


def _deck_cards(row: dict[str, Any], base_id: Callable[[str], str], leader: str) -> dict[str, int]:
    """Copies per base card id, without the leader; parallel arts are merged."""
    out: dict[str, int] = {}
    cards = row.get("cards") if isinstance(row.get("cards"), dict) else {}
    for raw_id, raw_qty in cards.items():
        cid = base_id(str(raw_id))
        if not cid or cid == leader:
            continue
        try:
            qty = int(raw_qty or 0)
        except (TypeError, ValueError):
            continue
        if qty > 0:
            out[cid] = out.get(cid, 0) + qty
    return out


def environment_stats(
    decks: list[dict[str, Any]],
    slugs: set[str],
    *,
    base_id: Callable[[str], str],
    deck_date: Callable[[Any], str],
    placement_key: Callable[[Any], str],
    top_keys: set[str],
) -> dict[str, Any]:
    """Counts per leader and per card for the last WINDOW_DAYS of `slugs` (decks newest first)."""
    rows = [
        r
        for r in decks
        if isinstance(r, dict) and r.get("id") and str(r.get("meta_slug") or "") in slugs and r.get("leader")
    ]
    last = max((deck_date(r.get("date")) for r in rows), default="")

    def days_back(days: int) -> str:
        return (date.fromisoformat(last) - timedelta(days=days - 1)).isoformat() if last else ""

    window_from, recent_from = days_back(WINDOW_DAYS), days_back(RECENT_DAYS)
    whole: dict[str, int] = {}
    for row in rows:
        leader = base_id(str(row.get("leader")))
        whole[leader] = whole.get(leader, 0) + 1
    rows = [r for r in rows if deck_date(r.get("date")) >= window_from]
    first = min((d for d in (deck_date(r.get("date")) for r in rows) if d), default="")
    leaders: dict[str, dict[str, Any]] = {}
    totals = {"decks": 0, "recent": 0, "with_cards": 0, "formats": {}}
    for row in rows:
        leader = base_id(str(row.get("leader")))
        if not leader:
            continue
        st = leaders.setdefault(
            leader,
            {
                "leader": leader,
                "decks": 0,
                "environment_decks": whole[leader],
                "wins": 0,
                "top_finishes": 0,
                "recent": 0,
                "formats": {},
                "with_cards": 0,
                "champion_id": "",
                "cards": {},
            },
        )
        fmt = str(row.get("format") or "other")
        for bucket in (st, totals):
            bucket["decks"] += 1
            bucket["formats"][fmt] = bucket["formats"].get(fmt, 0) + 1
        iso = deck_date(row.get("date"))
        if iso and iso >= recent_from:
            st["recent"] += 1
            totals["recent"] += 1
        placement = placement_key(row.get("placement"))
        if placement == "1st":
            st["wins"] += 1
            st["champion_id"] = st["champion_id"] or str(row["id"])
        if placement in top_keys:
            st["top_finishes"] += 1
        cards = _deck_cards(row, base_id, leader)
        if not cards:
            continue
        st["with_cards"] += 1
        totals["with_cards"] += 1
        for cid, qty in cards.items():
            seen = st["cards"].setdefault(cid, [0, 0])
            seen[0] += 1
            seen[1] += qty
    return {
        "leaders": leaders,
        "totals": totals,
        "environment_decks": sum(whole.values()),
        "first_date": first,
        "last_date": last,
        "recent_from": recent_from,
    }


def key_cards(st: dict[str, Any], limit: int = KEY_CARD_LIMIT) -> list[dict[str, Any]]:
    """Cards most of this leader's decks play: highest play rate first, then most copies."""
    n = st["with_cards"]
    rows = [
        {"id": cid, "decks": d, "rate": round(d / n, 4), "avg_qty": round(q / d, 2)}
        for cid, (d, q) in st["cards"].items()
    ]
    rows.sort(key=lambda c: (-c["decks"], -c["avg_qty"], c["id"]))
    return rows[:limit]


def card_usage(stats: dict[str, Any], limit: int = USAGE_LEADER_LIMIT) -> dict[str, dict[str, Any]]:
    """Per card: decks playing it, average copies, and the leaders that play it most."""
    out: dict[str, dict[str, Any]] = {}
    for leader, st in stats["leaders"].items():
        for cid, (decks, qty) in st["cards"].items():
            row = out.setdefault(cid, {"decks": 0, "qty": 0, "leaders": []})
            row["decks"] += decks
            row["qty"] += qty
            row["leaders"].append(
                {"leader": leader, "decks": decks, "of": st["with_cards"], "avg_qty": round(qty / decks, 2)}
            )
    for row in out.values():
        row["avg_qty"] = round(row.pop("qty") / row["decks"], 2)
        row["leaders"].sort(key=lambda x: (-x["decks"], x["leader"]))
        row["leader_count"] = len(row["leaders"])
        row["leaders"] = row["leaders"][:limit]
    return out
