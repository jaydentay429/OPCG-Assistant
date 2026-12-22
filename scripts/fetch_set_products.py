#!/usr/bin/env python3
"""Write index/set_products.json: product name, release date and price per set.

Source: the product listing of the official sites (Japanese, English, Traditional
Chinese). Run by hand when a new product is announced:

    python3 scripts/fetch_set_products.py
"""
from __future__ import annotations

import html
import json
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "index" / "set_products.json"
SITES = {
    "ja": "https://www.onepiece-cardgame.com",
    "en": "https://en.onepiece-cardgame.com",
    "zh": "https://asia-tc.onepiece-cardgame.com",
}
CATEGORIES = ("boosters", "decks")
# Bundles and reprints that share a set code with the real product.
SKIP = re.compile(r"4\s*pack|double pack|\bDP-|box set|case|display", re.I)
ITEM = re.compile(r'<li class="linkListColBox".*?</li>', re.S)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8", "replace")


def text(fragment: str) -> str:
    plain = html.unescape(re.sub(r"<[^>]+>", " ", fragment)).replace("\u200b", "")
    return re.sub(r"\s+", " ", plain).strip()


def pick(pattern: str, block: str) -> str:
    m = re.search(pattern, block, re.S)
    return text(m.group(1)) if m else ""


def set_codes(title: str) -> list[str]:
    """Codes inside the bracket: 【OP-18】, [OP14-EB04], [ST-15]～[ST-20]."""
    inner = " ".join(re.findall(r"[【\[［]([^】\]］]+)[】\]］]", title))
    return [f"{a}{int(n):02d}" for a, n in re.findall(r"\b(OP|EB|ST|PRB|PEB)-?(\d{2})", inner)]


PREFIX = re.compile(
    r"^(?:高級特殊補充包|特殊補充包|高級補充包|補充包|起始牌組EX|起始牌組|究極牌組"
    r"|プレミアムエクストラブースター|エクストラブースター|プレミアムブースター|ブースターパック"
    r"|スタートデッキEX|スタートデッキ|アルティメットデッキ"
    r"|PREMIUM EXTRA BOOSTER|EXTRA BOOSTER|PREMIUM BOOSTER|BOOSTER PACK|STARTER DECK EX|STARTER DECK|ULTRA DECK)\s*"
)
SMALL = {"of", "the", "in", "on", "a", "and"}


def product_name(title: str, lang: str) -> str:
    """Product name alone. English names printed in full capitals become title case."""
    name = PREFIX.sub("", re.sub(r"\s*[【\[［][^】\]］]*[】\]］]\s*", "", title)).strip(" -")
    if lang == "en":
        words = name.split(" ")
        name = " ".join(
            w.lower() if i and w.lower() in SMALL else "/".join(p[:1] + p[1:].lower() for p in w.split("/"))
            if w.isupper() and w not in {"ONE", "PIECE", "FILM"} and not re.search(r"\d", w)
            else w
            for i, w in enumerate(words)
        )
    return name


def parse(page: str, lang: str) -> list[dict]:
    rows = []
    for block in ITEM.findall(page):
        title = pick(r'<h4 class="linkListColTitle">(.*?)</h4>', block)
        url = pick(r'<a href="([^"]+)" class="linkListColItem"', block)
        # "_pre" pages are early-release versions; the regular product has its own page.
        if not title or SKIP.search(title) or "_pre." in url:
            continue
        rows.append(
            {
                "codes": set_codes(title),
                "name": product_name(title, lang),
                "date": pick(r'datetime="(\d{4}-\d{2}-\d{2})"', block),
                "price": pick(r'<p class="linkListColPrice">.*?<span class="data">(.*?)</span>', block),
                "url": url,
            }
        )
    return rows


def crawl(lang: str) -> list[dict]:
    """All set products of one site, one request at a time."""
    rows: list[dict] = []
    for category in CATEGORIES:
        page_no, last = 1, 1
        while page_no <= last:
            page = fetch(f"{SITES[lang]}/products/?page={page_no}&subcategory={category}")
            last = max([1, *map(int, re.findall(r"[?&;]page=(\d+)", page))])
            rows += parse(page, lang)
            page_no += 1
            time.sleep(1)
    return rows


def main() -> None:
    sets: dict[str, dict] = {}
    # The three sites are separate hosts, so they can be read side by side.
    with ThreadPoolExecutor(len(SITES)) as pool:
        listings = dict(zip(SITES, pool.map(crawl, SITES)))
    for lang, rows in listings.items():
        for row in rows:
            codes = row.pop("codes")
            if not codes:
                print(f"[no code] {lang} {row['name']}")
                continue
            for joint in codes[1:]:
                # English OP14-EB04 / OP15-EB04 carry part of EB-04; it has no pack of its own.
                sets.setdefault(joint, {}).setdefault(f"{lang}_in", []).append(
                    {"with": codes[0], "date": row["date"], "url": row["url"]}
                )
            # Listing is newest first; keep the oldest (first) release.
            old = sets.setdefault(codes[0], {}).get(lang)
            if old and old.get("date") and (not row["date"] or old["date"] <= row["date"]):
                continue
            sets[codes[0]][lang] = {k: v for k, v in row.items() if v}
    if len(sets) < 60:
        raise SystemExit(f"only {len(sets)} sets found; the official page layout may have changed")
    out = {
        "source": "Official product listings: " + ", ".join(f"{b}/products/" for b in SITES.values()),
        "checked_on": date.today().isoformat(),
        "sets": dict(sorted(sets.items())),
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(sets)} sets -> {OUT}")


if __name__ == "__main__":
    main()
