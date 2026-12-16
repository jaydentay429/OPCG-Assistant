#!/usr/bin/env python3
"""Tell Bing (and the other IndexNow engines) which URLs exist or changed.

ChatGPT search, Copilot and several AI answer engines read Bing's index, so a
page Bing has not crawled cannot be cited there. IndexNow lets us push URLs
instead of waiting for a crawl.

The key is public by design: the engines check it by fetching
https://optcgassistant.com/<KEY>.txt (frontend/public/<KEY>.txt).

Usage (from the repo root, after the key file is live):
    python3 scripts/indexnow_submit.py                 # every URL in the live sitemaps
    python3 scripts/indexnow_submit.py --only pages    # only sitemap/pages.xml
    python3 scripts/indexnow_submit.py URL [URL ...]   # just these URLs
    python3 scripts/indexnow_submit.py --dry-run       # count, send nothing
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request

HOST = "optcgassistant.com"
SITE = f"https://{HOST}"
KEY = "b403d2b83d8b48da8d77b60b85a15493"
KEY_LOCATION = f"{SITE}/{KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
BATCH = 10_000  # IndexNow limit per request
UA = "Mozilla/5.0 (compatible; opcg-indexnow/1.0)"


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def locs(xml: str) -> list[str]:
    return [m.strip() for m in re.findall(r"<loc>(.*?)</loc>", xml, re.S)]


def sitemap_urls(only: str | None) -> list[str]:
    children = locs(fetch(f"{SITE}/sitemap.xml"))
    if only:
        children = [c for c in children if only in c]
    urls: list[str] = []
    for child in children:
        urls.extend(locs(fetch(child)))
    seen: set[str] = set()
    out = []
    for u in urls:
        if u.startswith(SITE) and u not in seen:
            seen.add(u)
            out.append(u)
    return out


def submit(urls: list[str]) -> None:
    for i in range(0, len(urls), BATCH):
        chunk = urls[i : i + BATCH]
        body = json.dumps(
            {"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION, "urlList": chunk}
        ).encode()
        req = urllib.request.Request(
            ENDPOINT,
            data=body,
            headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                print(f"batch {i // BATCH + 1}: {len(chunk)} URLs -> HTTP {resp.status}")
        except urllib.error.HTTPError as err:
            # 200/202 = accepted. 403 = key file not reachable. 422 = URL not on this host. 429 = slow down.
            print(f"batch {i // BATCH + 1}: HTTP {err.code} {err.read()[:200]!r}", file=sys.stderr)
            if err.code in (403, 422):
                raise SystemExit(1)
        time.sleep(1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*", help="explicit URLs; default is every sitemap URL")
    ap.add_argument("--only", help="only child sitemaps whose URL contains this text, e.g. pages or cards-en")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if fetch(KEY_LOCATION).strip() != KEY:
        raise SystemExit(f"key file {KEY_LOCATION} is not live yet; deploy first")
    urls = args.urls or sitemap_urls(args.only)
    print(f"{len(urls)} URLs")
    if not args.dry_run:
        submit(urls)


if __name__ == "__main__":
    main()
