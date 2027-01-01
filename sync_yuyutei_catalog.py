#!/usr/bin/env python3
"""Refresh every yuyu-tei price from the shop's set pages (about 72 requests).

Why this replaced the per-card search sweep (2027-01-01): the old sweep sent
thousands of searches a day, and on 2026-12-24 yuyu-tei started answering the
server with 403. Each failed request also erased the prices of alternate arts.

Rules here:
  * One pass over the set pages, at most once per --min-hours.
  * The first 403/429 ends the run. Nothing is written and nothing is retried
    until --blocked-hours have passed.
  * All or nothing: an incomplete pass never touches market_prices.json.
  * A price belongs to a card only through index/yuyutei_listing_map.json, which
    was checked against the card art. `null` there means "looked at, could not
    tell": the card stays without a price instead of getting a guess.
  * A card that is not in the map yet gets a price only when there is exactly
    one possible listing for it.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import requests
from bs4 import BeautifulSoup

import sync_yuyutei_prices as sy
from atomic_io import atomic_write_text

BASE_DIR = Path(__file__).resolve().parent
MAP_PATH = BASE_DIR / "index" / "yuyutei_listing_map.json"
STATE_PATH = BASE_DIR / "meta" / "yuyu_catalog_state.json"
SET_URL = "https://yuyu-tei.jp/sell/opc/s/search?search_word=&vers%5B%5D={slug}&rare=&type=&kizu=0"
FIRST_SET = "op01"
# A pass that finds fewer of the mapped listings than this is treated as broken.
MIN_MAPPED_SHARE = 0.9

_LISTING_RE = re.compile(r"/sell/opc/card/([a-z0-9-]+/\d+)", re.IGNORECASE)
_SET_OPTION_RE = re.compile(r'name="vers\[\]"\s+value="([a-z0-9-]+)"', re.IGNORECASE)


class CatalogError(RuntimeError):
    """The pass cannot be trusted. `blocked` is True for 403/429."""

    def __init__(self, message: str, *, blocked: bool = False) -> None:
        super().__init__(message)
        self.blocked = blocked


def discover_sets(html: str) -> list[str]:
    return list(dict.fromkeys(s.lower() for s in _SET_OPTION_RE.findall(html)))


def parse_listings(html: str) -> dict[str, dict[str, Any]]:
    """{"op05/10146": {price, name, base, kind, in_stock}} for one set page, DON!! included."""
    by_slug: dict[str, dict[str, Any]] = {}
    for prod in BeautifulSoup(html, "html.parser").select(".card-product"):
        link = next(
            (m.group(1).lower() for a in prod.select("a[href]") if (m := _LISTING_RE.search(str(a.get("href"))))),
            "",
        )
        price_el = prod.select_one("strong.d-block.text-end")
        price = sy._YEN_RE.search(price_el.get_text(" ", strip=True)) if price_el else None
        if not link or not price:
            continue
        name_el = prod.select_one(".text-primary.fw-bold")
        name = name_el.get_text(" ", strip=True) if name_el else ""
        id_match = sy._CARD_ID_IN_TEXT_RE.search(prod.get_text(" ", strip=True))
        by_slug[link] = {
            "price": int(price.group(1).replace(",", "")),
            "name": name,
            "base": sy.base_card_id(id_match.group(1)) if id_match else "",
            "kind": sy.classify_listing_name(name),
            "in_stock": "sold-out" not in (prod.get("class") or []),
        }
    return by_slug


def fetch_catalog(
    session: Any, *, request_sleep: float, sleep: Callable[[float], None] = time.sleep
) -> dict[str, dict[str, Any]]:
    def page(slug: str) -> str:
        try:
            resp = session.get(SET_URL.format(slug=slug), timeout=40, headers=sy.REQUEST_HEADERS)
        except requests.RequestException as exc:
            raise CatalogError(f"{slug}: {type(exc).__name__}") from exc
        if resp.status_code != 200:
            raise CatalogError(f"{slug}: http_{resp.status_code}", blocked=resp.status_code in (403, 429))
        return resp.text

    first = page(FIRST_SET)
    sets = discover_sets(first)
    if FIRST_SET not in sets:
        raise CatalogError("set list not found on the page; layout changed?")
    listings: dict[str, dict[str, Any]] = {}
    for slug in [FIRST_SET, *(s for s in sets if s != FIRST_SET)]:
        if slug == FIRST_SET:
            html = first
        else:
            sleep(request_sleep)
            html = page(slug)
        found = parse_listings(html)
        if not found:
            raise CatalogError(f"{slug}: page has no listings")
        listings.update(found)
        print(f"{slug}: {len(found)}", flush=True)
    return listings


def check_complete(listings: dict[str, dict[str, Any]], mapping: dict[str, str | None]) -> None:
    wanted = {slug for slug in mapping.values() if slug}
    have = len(wanted & listings.keys())
    if wanted and have < len(wanted) * MIN_MAPPED_SHARE:
        raise CatalogError(f"only {have}/{len(wanted)} known listings found; nothing written")


def _card_set_slugs(row: dict[str, Any]) -> set[str]:
    names = " ".join(str(x) for x in row.get("card_sets") or [])
    return {re.sub(r"[^a-z0-9]", "", s.lower()) for s in re.findall(r"【([^】]+)】", names)}


def match_new_cards(
    index: dict[str, dict[str, Any]],
    listings: dict[str, dict[str, Any]],
    mapping: dict[str, str | None],
) -> dict[str, str]:
    """Cards missing from the map: accept only a one-to-one match inside one set."""
    claimed = {slug for slug in mapping.values() if slug}
    free: dict[tuple[str, str, bool], list[str]] = {}
    for slug, item in listings.items():
        if slug in claimed or not item["base"]:
            continue
        key = (item["base"], slug.split("/")[0], item["kind"] != "base")
        free.setdefault(key, []).append(slug)
    rivals: dict[tuple[str, str, bool], list[str]] = {}
    for cid, row in index.items():
        if mapping.get(cid):
            continue
        for set_slug in _card_set_slugs(row):
            rivals.setdefault((sy.base_card_id(cid), set_slug, sy.is_variant_card_id(cid)), []).append(cid)
    out: dict[str, str] = {}
    for key, cards in rivals.items():
        slugs = free.get(key, [])
        if len(cards) == 1 and len(slugs) == 1 and cards[0] not in mapping:
            out[cards[0]] = slugs[0]
    return out


def apply_prices(
    cards: dict[str, Any],
    index: dict[str, dict[str, Any]],
    listings: dict[str, dict[str, Any]],
    mapping: dict[str, str | None],
    ts: str,
) -> dict[str, int]:
    """Update price rows in place. Every catalog card ends with a true status."""
    resolved = {**mapping, **match_new_cards(index, listings, mapping)}
    stats = {"priced": 0, "changed": 0, "no_match": 0, "not_listed": 0}
    for cid in index:
        slug = resolved.get(cid)
        item = listings.get(slug) if slug else None
        old = cards.get(cid) if isinstance(cards.get(cid), dict) else {}
        if item:
            status = "ok_listing_map" if mapping.get(cid) else "ok_single_listing"
            stats["priced"] += 1
            stats["changed"] += old.get("current_price") != item["price"]
        else:
            status = "price_not_found" if slug else "variant_not_found_unmatched"
            stats["not_listed" if slug else "no_match"] += 1
        row = sy.merge_price_record(
            old,
            item["price"] if item else None,
            ts,
            f"https://yuyu-tei.jp/sell/opc/card/{slug}" if slug else "",
            clear_price=item is None,
        )
        row["status"] = status
        cards[cid] = row
    return stats


def hours_since(raw: Any, now: datetime) -> float:
    then = sy.parse_iso_ts(raw)
    return (now - then).total_seconds() / 3600 if then else float("inf")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="用系列页一次更新全部 yuyu-tei 价格")
    parser.add_argument("--request-sleep", type=float, default=5.0)
    parser.add_argument("--min-hours", type=float, default=20.0, help="上次成功后至少隔几小时")
    parser.add_argument("--blocked-hours", type=float, default=20.0, help="被 403/429 挡后至少隔几小时")
    parser.add_argument("--save-listings", type=Path, help="只抓取并存成 JSON，不写价格")
    parser.add_argument("--from-listings", type=Path, help="不连网，用之前存的 JSON 写价格")
    args = parser.parse_args(argv)

    now = datetime.now(timezone.utc)
    state = sy.load_json(STATE_PATH, {})
    mapping = sy.load_json(MAP_PATH, {})
    if not mapping:
        print(f"缺少对照表 {MAP_PATH}，不更新价格")
        return 1

    if args.from_listings:
        saved = json.loads(args.from_listings.read_text(encoding="utf-8"))
        listings, ts = saved["listings"], saved["fetched_at"]
    else:
        if hours_since(state.get("last_success"), now) < args.min_hours:
            print("距离上次成功更新不到设定时间，跳过")
            return 0
        if hours_since(state.get("blocked_at"), now) < args.blocked_hours:
            print("来源最近挡过这台机器，还没到重试时间，跳过")
            return 0
        session = requests.Session()
        session.trust_env = False
        try:
            listings = fetch_catalog(session, request_sleep=max(1.0, args.request_sleep))
        except CatalogError as exc:
            print(f"抓取中止，价格保持不变：{exc}")
            if exc.blocked:
                atomic_write_text(STATE_PATH, json.dumps({**state, "blocked_at": sy.now_iso()}))
            return 1
        ts = sy.now_iso()

    try:
        check_complete(listings, mapping)
    except CatalogError as exc:
        print(f"资料不完整，价格保持不变：{exc}")
        return 1

    if args.save_listings:
        atomic_write_text(
            args.save_listings, json.dumps({"fetched_at": ts, "listings": listings}, ensure_ascii=False)
        )
        print(f"已存 {len(listings)} 条商品")
        return 0

    payload = sy.load_json(sy.PRICE_PATH, {})
    newest = sy.parse_iso_ts(payload.get("prices_as_of"))
    if newest and newest > (sy.parse_iso_ts(ts) or now):
        print("站上的价格比这份资料新，不覆盖")
        return 1
    cards = payload.get("cards") if isinstance(payload.get("cards"), dict) else {}
    stats = apply_prices(cards, sy.load_json(sy.INDEX_PATH, {}), listings, mapping, ts)
    payload.update(source="yuyu-tei", updated_at=ts, prices_as_of=ts, cards=cards)
    sy.write_market_price_file(payload)
    atomic_write_text(STATE_PATH, json.dumps({"last_success": ts}))
    print(
        f"有价 {stats['priced']}（变动 {stats['changed']}），"
        f"来源没有 {stats['not_listed']}，对不上号 {stats['no_match']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
