"""Whole-shop price pass: never guess, never wipe on a refusal, stop at the first 403."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import app as appmod  # noqa: E402
import sync_yuyutei_catalog as sc  # noqa: E402
import sync_yuyutei_prices as sy  # noqa: E402


def _card(slug: str, cid: str, name: str, price: str, sold_out: bool = False) -> str:
    return f"""<div class="card-product {'sold-out' if sold_out else ''}">
      <a href="https://yuyu-tei.jp/sell/opc/card/{slug}"><img src="x.jpg"/></a><span>{cid}</span>
      <h4 class="text-primary fw-bold">{name}</h4><strong class="d-block text-end">{price} 円</strong></div>"""


OPTIONS = '<input name="vers[]" value="op05"><input name="vers[]" value="op01">'


class FakeSession:
    def __init__(self, pages: dict[str, tuple[int, str]]):
        self.pages, self.calls = pages, []

    def get(self, url, **_):
        slug = url.split("vers%5B%5D=")[1].split("&")[0]
        self.calls.append(slug)
        code, text = self.pages[slug]
        return type("R", (), {"status_code": code, "text": text})()


def _item(base, kind="base", price=100):
    return {"price": price, "name": "", "base": base, "kind": kind, "in_stock": True}


def test_parse_reads_sold_out_and_don_listings():
    html = _card("op05/10146", "OP05-119", "ルフィ(パラレル)(スーパーパラレル)", "598,000", True) + _card(
        "op05/10170", "-", "ドン!!カード", "80"
    )
    got = sc.parse_listings(html)
    assert got["op05/10146"]["price"] == 598000
    assert got["op05/10146"]["base"] == "OP05-119"
    assert got["op05/10146"]["in_stock"] is False
    assert got["op05/10170"]["price"] == 80


def test_fetch_stops_at_first_403():
    session = FakeSession({"op01": (200, OPTIONS + _card("op01/1", "OP01-001", "a", "1")), "op05": (403, "")})
    with pytest.raises(sc.CatalogError) as err:
        sc.fetch_catalog(session, request_sleep=0, sleep=lambda s: None)
    assert err.value.blocked
    assert session.calls == ["op01", "op05"]


def test_blocked_run_keeps_prices_and_backs_off(tmp_path, monkeypatch):
    prices = tmp_path / "market_prices.json"
    prices.write_text('{"cards": {"OP05-119-P2": {"current_price": 598000}}}')
    monkeypatch.setattr(sy, "PRICE_PATH", prices)
    monkeypatch.setattr(sc, "STATE_PATH", tmp_path / "state.json")
    session = FakeSession({"op01": (403, "")})
    session.trust_env = True
    monkeypatch.setattr(sc.requests, "Session", lambda: session)
    before = prices.read_text()
    assert sc.main([]) == 1
    assert sc.main([]) == 0  # second cron shift does not ask again
    assert session.calls == ["op01"]
    assert prices.read_text() == before


def test_incomplete_pass_is_rejected():
    with pytest.raises(sc.CatalogError):
        sc.check_complete({"a/1": {}}, {"A": "a/1", "B": "a/2"})


def test_apply_uses_map_and_never_guesses():
    index = {
        "OP13-118": {"card_sets": ["【OP-13】"]},
        "OP13-118-P1": {"card_sets": ["【OP-13】"]},
        "OP13-118-P2": {"card_sets": ["【OP-13】"]},
        "OP13-118-P3": {"card_sets": ["【OP-13】"]},
        "EB06-001": {"card_sets": ["【EB-06】"]},
    }
    listings = {
        "op13/1": _item("OP13-118", price=500),
        "op13/2": _item("OP13-118", "parallel", 7980),
        "op13/3": _item("OP13-118", "parallel", 24800),
        "eb06/1": _item("EB06-001", price=50),
    }
    mapping = {"OP13-118": "op13/1", "OP13-118-P1": "op13/2", "OP13-118-P2": None, "OP13-118-P3": "op13/9"}
    cards = {
        "OP13-118": {"current_price": 24800, "history": [{"ts": "x", "price": 24800}]},
        "OP13-118-P2": {"current_price": 7980},
        "OP13-118-P3": {"current_price": 1},
    }
    sc.apply_prices(cards, index, listings, mapping, "2027-01-01T05:00:00+00:00")
    assert cards["OP13-118"]["current_price"] == 500
    assert cards["OP13-118-P1"]["current_price"] == 7980
    assert cards["OP13-118-P2"]["current_price"] is None
    assert cards["OP13-118-P3"]["current_price"] is None
    assert cards["EB06-001"]["current_price"] == 50


def test_new_card_with_two_possible_listings_stays_unpriced():
    index = {"EB06-002-P1": {"card_sets": ["【EB-06】"]}}
    listings = {"eb06/2": _item("EB06-002", "parallel"), "eb06/3": _item("EB06-002", "special")}
    assert sc.match_new_cards(index, listings, {}) == {}
    listings.pop("eb06/3")
    assert sc.match_new_cards(index, listings, {}) == {"EB06-002-P1": "eb06/2"}


def test_map_file_known_cards():
    mapping = json.loads(sc.MAP_PATH.read_text(encoding="utf-8"))
    assert mapping["OP05-119-P2"] == "op05/10146"  # manga
    assert mapping["OP05-119-P7"] == "op11/10155"  # gold
    assert mapping["OP13-118"] != mapping["OP13-118-P4"]


def test_old_sweep_403_keeps_variant_price_and_stops(tmp_path, monkeypatch):
    prices = tmp_path / "market_prices.json"
    row = {"current_price": 598000, "last_checked": "2026-12-23T00:00:00+00:00", "status": "ok_variant_manga_name"}
    prices.write_text(json.dumps({"cards": {"OP05-119-P2": row}}))
    monkeypatch.setattr(sy, "PRICE_PATH", prices)
    monkeypatch.setattr(sy, "CURSOR_PATH", tmp_path / "cursor.json")
    monkeypatch.setattr(sy, "load_card_ids", lambda limit: ["OP05-119-P2", "OP01-001"])
    monkeypatch.setattr(sy, "_known_family_ids", lambda base: set())
    monkeypatch.setattr(sy, "notify_progress", lambda msg: None)
    monkeypatch.setattr(sy.time, "sleep", lambda s: None)
    calls = []

    def refuse(session, members, deep_variant_check=True):
        calls.append(members)
        return {cid: (None, "http_403") for cid in members}

    monkeypatch.setattr(sy, "fetch_family_prices_from_yuyutei", refuse)
    monkeypatch.setattr(sys, "argv", ["x", "--rotate-families", "--stop-on-429"])
    sy.main()
    saved = json.loads(prices.read_text())["cards"].get("OP05-119-P2")
    assert saved["current_price"] == 598000
    assert saved["last_checked"] == "2026-12-23T00:00:00+00:00"
    assert len(calls) == 1


def test_api_variant_never_shows_base_price_and_dates_are_honest(monkeypatch):
    monkeypatch.setattr(appmod, "ensure_market_price_data_fresh", lambda: None)
    appmod.market_price_map = {
        "OP05-119": {
            "current_price": 320,
            "status": "http_403",
            "last_seen": "2026-12-23T00:00:00+00:00",
            "last_checked": "2027-01-01T00:00:00+00:00",
        }
    }
    assert appmod.get_market_price_info("OP05-119-P2") is None
    assert appmod.get_market_price_info("OP05-119")["last_checked"].startswith("2026-12-23")
