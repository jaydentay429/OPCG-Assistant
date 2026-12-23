from __future__ import annotations

import json
import os
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlparse
from zoneinfo import ZoneInfo

from analytics.db import (
    fetch_ai_crawl_counts,
    fetch_pageviews,
    first_seen_before,
    load_user_emails,
    owner_user_ids,
    visitors_of_users,
)
from analytics.exclude import (
    REASON_ACCOUNT,
    REASON_LABELS,
    exclusion_reasons,
    signals_from_row,
)

HKT = ZoneInfo("Asia/Hong_Kong")  # Same clock as Malaysia (MYT, UTC+8).
BASE_DIR = Path(__file__).resolve().parent.parent
SITE_URL = "https://optcgassistant.com"

TOP_PAGES = 6
TOP_CARDS = 5
# Days before the reported one used for the average.
BASELINE_DAYS = 7
# Fewer days with data than this: no comparison, it would be noise.
BASELINE_MIN_DAYS = 3
# A visitor at/above this many views is listed so the owner can spot himself.
HEAVY_MIN_VIEWS = 8
HEAVY_TOP_N = 3
# Warn, do not exclude: this many people on one identical browser and screen,
# (nearly) all opening a single page, look like a crawler no rule knows yet.
SWARM_MIN_VISITORS = 20
SWARM_ONE_PAGE_SHARE = 0.95

LANG_PREFIXES = (("/zh-hans", "简体"), ("/en", "英文"))
DEFAULT_LANG = "繁体"

PAGE_NAMES = {
    "/": "首页",
    "/search": "搜卡",
    "/cards/*": "单卡页",
    "/tournaments": "比赛卡组",
    "/banlist": "禁卡表",
    "/prices": "卡价",
    "/sets": "系列列表",
    "/sets/*": "系列卡表",
    "/leaders": "领袖统计",
    "/leaders/*": "单个领袖",
    "/builder": "组卡",
    "/collector": "收藏",
    "/binder": "卡册",
    "/binder/s/*": "分享的卡册",
    "/beginner": "新手入门",
    "/photo": "拍照识卡",
    "/releases": "发售日程",
    "/community": "社区",
    "/community/*": "社区帖子",
    "/play": "规则练习",
    "/play/history/*": "练习回放",
}
_COLLAPSE_PREFIXES = ("/cards/", "/sets/", "/leaders/", "/binder/s/", "/play/history/")

# (needles in the referrer host, label). First match wins, so AI and mail hosts
# on google.com / microsoft.com come before the search engines.
_SOURCES = (
    (("chatgpt.com", "openai.com"), "ChatGPT"),
    (("perplexity.ai",), "Perplexity"),
    (("copilot.microsoft.com",), "Copilot"),
    (("gemini.google.com",), "Gemini"),
    (("claude.ai",), "Claude"),
    (("mail.google.com", "android.gm"), "邮件"),
    (("google",), "Google"),
    (("bing.com",), "Bing"),
    (("yahoo.",), "Yahoo"),
    (("duckduckgo.com",), "DuckDuckGo"),
    (("baidu.com",), "百度"),
    (("facebook.com", "fb.com", "messenger.com"), "Facebook"),
    (("instagram.com",), "Instagram"),
    (("threads.net", "threads.com"), "Threads"),
    (("reddit.com",), "Reddit"),
    (("youtube.com", "youtu.be"), "YouTube"),
    (("xiaohongshu.com",), "小红书"),
)
SOURCE_DIRECT = "直接打开"
SOURCE_INTERNAL = "站内"
SOURCE_UNKNOWN = "查不到"


def report_day_bounds_hkt(day: date | None = None) -> tuple[str, str, str]:
    """
    Return (label_yyyy_mm_dd, start_utc_iso, end_utc_iso) for one HKT calendar day.
    Default: yesterday in Hong Kong.
    """
    now_hkt = datetime.now(HKT)
    target = day or (now_hkt.date() - timedelta(days=1))
    start_hkt = datetime(target.year, target.month, target.day, tzinfo=HKT)
    end_hkt = start_hkt + timedelta(days=1)
    start_utc = start_hkt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    end_utc = end_hkt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return target.isoformat(), start_utc, end_utc


def split_language(path: str | None) -> tuple[str, str]:
    """("/zh-hans/search") -> ("/search", "简体"). No query, hash or trailing slash."""
    raw = str(path or "/").strip().split("?", 1)[0].split("#", 1)[0].strip() or "/"
    if not raw.startswith("/"):
        raw = "/" + raw
    if len(raw) > 1:
        raw = raw.rstrip("/") or "/"
    for prefix, lang in LANG_PREFIXES:
        if raw == prefix or raw.startswith(prefix + "/"):
            return raw[len(prefix) :] or "/", lang
    return raw, DEFAULT_LANG


def normalize_path(path: str | None) -> str:
    """Drop the language prefix and collapse deep dynamic routes."""
    bare, _lang = split_language(path)
    for prefix in _COLLAPSE_PREFIXES:
        if bare.startswith(prefix) and len(bare) > len(prefix):
            return prefix + "*"
    if bare.startswith("/community/") and bare[len("/community/") :].isdigit():
        return "/community/*"
    return bare


def page_name(path: str) -> str:
    return PAGE_NAMES.get(path, path)


def card_id_from_path(path: str | None) -> str | None:
    bare, _lang = split_language(path)
    if not bare.startswith("/cards/"):
        return None
    return bare[len("/cards/") :].split("/", 1)[0].upper() or None


def classify_referrer(referrer: str | None) -> str:
    """Readable source name; unknown sites keep their host name."""
    ref = str(referrer or "").strip()
    if not ref:
        return SOURCE_DIRECT
    try:
        host = (urlparse(ref).hostname or "").lower()
    except ValueError:
        host = ""
    if not host:
        return SOURCE_DIRECT
    if host == "optcgassistant.com" or host.endswith(".optcgassistant.com"):
        return SOURCE_INTERNAL
    for needles, label in _SOURCES:
        if any(n in host for n in needles):
            return label
    return host.removeprefix("www.")


def row_matches_exclude_config(row: Any, email_by_user_id: dict[int, str] | None = None) -> bool:
    """Current exclusion rules, not the insert-time is_excluded flag alone."""
    return bool(exclusion_reasons(signals_from_row(row, email_by_user_id)))


def exclusion_reason_counts(rows: list[Any], email_by_user_id: dict[int, str] | None = None) -> Counter[str]:
    """Pageview counts by primary reason. A hit is counted once."""
    counts: Counter[str] = Counter()
    for row in rows:
        reasons = exclusion_reasons(signals_from_row(row, email_by_user_id))
        if reasons:
            counts[reasons[0]] += 1
    return counts


def merge_repeat_views(rows: list[Any]) -> list[Any]:
    """
    Keep one row when a session stays on the same page.

    The search page writes ?q= into the address while the visitor types, and
    the beacon fires on every change. The stored path has no query, so those
    hits look like the same page being opened again and again.
    """
    last: dict[tuple[str, str], str] = {}
    kept: list[Any] = []
    for r in rows:
        key = (str(r["visitor_id"]), str(r["session_id"]))
        path, _lang = split_language(r["path"])
        if last.get(key) == path:
            continue
        last[key] = path
        kept.append(r)
    return kept


def _hkt_time(ts: Any) -> datetime | None:
    try:
        dt = datetime.strptime(str(ts or ""), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    return dt.replace(tzinfo=timezone.utc).astimezone(HKT)


def _device(row: Any) -> str:
    ua = str(row["user_agent"] or "").lower() if "user_agent" in row.keys() else ""
    if not ua:
        return "设备不明"
    if "iphone" in ua:
        return "iPhone"
    if "ipad" in ua:
        return "iPad"
    if "android" in ua:
        return "安卓"
    if "macintosh" in ua:
        return "Mac"  # iPadOS also reports itself as a Mac.
    if "windows" in ua:
        return "Windows"
    return "其他设备"


def _visitor_source(rows: list[Any]) -> str:
    """
    Where one visitor came from today.

    document.referrer keeps its first value while the visitor moves around the
    site, so counting it per pageview counts one arrival many times. Count the
    visitor once, by the first outside source.
    """
    labels = [classify_referrer(r["referrer"]) for r in rows]
    for label in labels:
        if label not in {SOURCE_INTERNAL, SOURCE_DIRECT}:
            return label
    return SOURCE_DIRECT if SOURCE_DIRECT in labels else SOURCE_UNKNOWN


def _summarize_business(rows: list[Any], *, start_utc: str) -> dict[str, Any]:
    by_visitor: dict[str, list[Any]] = defaultdict(list)
    page_views: Counter[str] = Counter()
    page_people: dict[str, set[str]] = defaultdict(set)
    card_people: dict[str, set[str]] = defaultdict(set)
    lang_people: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        vid = str(r["visitor_id"] or "")
        by_visitor[vid].append(r)
        page = normalize_path(r["path"])
        page_views[page] += 1
        page_people[page].add(vid)
        lang_people[split_language(r["path"])[1]].add(vid)
        card = card_id_from_path(r["path"])
        if card:
            card_people[card].add(vid)

    returning = first_seen_before(set(by_visitor), start_utc)
    pages = sorted(page_views, key=lambda p: (-len(page_people[p]), -page_views[p], p))
    cards = sorted(card_people, key=lambda c: (-len(card_people[c]), c))

    heavy: list[dict[str, Any]] = []
    for vid, vrows in sorted(by_visitor.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(vrows) < HEAVY_MIN_VIEWS:
            break
        times = [t for t in (_hkt_time(r["ts"]) for r in vrows) if t]
        favourite = Counter(normalize_path(r["path"]) for r in vrows).most_common(1)[0][0]
        heavy.append(
            {
                "visitor_id": vid,
                "ip_hash": str(vrows[0]["ip_hash"] or "?"),
                "views": len(vrows),
                "device": _device(vrows[0]),
                "language": split_language(vrows[-1]["path"])[1],
                "source": _visitor_source(vrows),
                "start": times[0].strftime("%H:%M") if times else "?",
                "end": times[-1].strftime("%H:%M") if times else "?",
                "page": page_name(favourite),
            }
        )

    return {
        "pageviews": len(rows),
        "unique_visitors": len(by_visitor),
        "returning_visitors": len(returning),
        "one_page_visitors": sum(1 for v in by_visitor.values() if len(v) == 1),
        "logged_in_users": len({r["user_id"] for r in rows if r["user_id"] is not None}),
        "pages": [(p, len(page_people[p]), page_views[p]) for p in pages],
        "cards": [(c, len(card_people[c])) for c in cards],
        "languages": sorted(((k, len(v)) for k, v in lang_people.items()), key=lambda x: (-x[1], x[0])),
        "sources": sorted(
            Counter(_visitor_source(v) for v in by_visitor.values()).items(), key=lambda x: (-x[1], x[0])
        ),
        "heavy": heavy,
    }


def _swarms(rows: list[Any]) -> list[tuple[int, str]]:
    """[(visitors, "user agent | screen")] for groups that behave like one crawler."""
    pages: dict[str, Counter[str]] = defaultdict(Counter)
    for r in rows:
        pages[f"{r['user_agent']} | {r['screen']}"][str(r["visitor_id"])] += 1
    out = []
    for key, visitors in pages.items():
        one_page = sum(1 for n in visitors.values() if n == 1)
        if len(visitors) >= SWARM_MIN_VISITORS and one_page >= SWARM_ONE_PAGE_SHARE * len(visitors):
            out.append((len(visitors), key))
    return sorted(out, reverse=True)


def _baseline(day: date, email_by_user_id: dict[int, str], owner_devices: set[str]) -> tuple[float, int] | None:
    """(average visitors, days with data) for the days before `day`, same rules."""
    _l, start, _e = report_day_bounds_hkt(day - timedelta(days=BASELINE_DAYS))
    _l, _s, end = report_day_bounds_hkt(day - timedelta(days=1))
    seen: dict[date, set[str]] = {}
    for r in fetch_pageviews(start, end, include_excluded=True):
        when = _hkt_time(r["ts"])
        if when is None:
            continue
        people = seen.setdefault(when.date(), set())
        vid = str(r["visitor_id"])
        if vid not in owner_devices and not row_matches_exclude_config(r, email_by_user_id):
            people.add(vid)
    if len(seen) < BASELINE_MIN_DAYS:
        return None
    return sum(len(v) for v in seen.values()) / len(seen), len(seen)


def _card_names(card_ids: list[str]) -> dict[str, str]:
    """Simplified names where known. Missing files only cost the name."""
    if not card_ids:
        return {}
    try:
        cards = json.loads((BASE_DIR / "index" / "cards_by_id.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    try:
        hans = json.loads((BASE_DIR / "meta" / "name_hans_by_en.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        hans = {}
    out: dict[str, str] = {}
    for cid in card_ids:
        card = cards.get(cid)
        if isinstance(card, dict):
            out[cid] = str(hans.get(card.get("name_en")) or card.get("name") or "")
    return out


def _versus(visitors: int, baseline: tuple[float, int] | None) -> str:
    if baseline is None:
        return "之前的数据不够，先不比较"
    avg, days = baseline
    shown = round(avg)
    diff = visitors - shown
    # Tiny traffic swings by a few people every day; do not call that a change.
    if abs(diff) <= max(3, round(avg * 0.2)):
        word = "差不多"
    else:
        word = f"多 {diff} 人" if diff > 0 else f"少 {-diff} 人"
    return f"和前 {days} 天平均（{shown} 人）比：{word}"


def _exclude_me_url() -> str | None:
    token = str(os.getenv("ANALYTICS_EXCLUDE_ME_TOKEN") or "").strip()
    return f"{SITE_URL}/internal/exclude-me?token={quote(token, safe='')}" if token else None


def _sections(biz: dict[str, Any], ai_crawls: list[tuple[str, int]]) -> list[tuple[str, list[tuple[str, str]]]]:
    """(heading, [(label, value)]) shared by the text and HTML bodies."""
    pages = [(page_name(p), f"{people} 人 · {views} 次") for p, people, views in biz["pages"][:TOP_PAGES]]
    top_cards = biz["cards"][:TOP_CARDS]
    names = _card_names([c for c, _n in top_cards])
    out = [
        ("从哪里来", [(k, f"{n} 人") for k, n in biz["sources"]]),
        ("看了什么", pages),
        ("最多人看的卡", [(f"{c} {names.get(c, '')}".strip(), f"{n} 人") for c, n in top_cards]),
        ("看哪种语言", [(k, f"{n} 人") for k, n in biz["languages"]]),
        ("AI 来读网站", [(bot, f"{n} 次") for bot, n in ai_crawls]),
    ]
    return [(title, items) for title, items in out if items]


def build_daily_digest(day: date | None = None) -> dict[str, Any]:
    """
    Build the daily email: subject, text, html, and diagnostics for the server log.

    Exclusion uses the current rules, not the insert-time is_excluded flag,
    because the lists can change later. Full visitor ids and ip hashes go only
    into `diagnostics`; the owner cannot act on them from a phone.
    """
    label, start_utc, end_utc = report_day_bounds_hkt(day)
    target = date.fromisoformat(label)
    all_rows = fetch_pageviews(start_utc, end_utc, include_excluded=True)
    emails = load_user_emails()
    # One sign-in marks the device for good, including its signed-out visits.
    owner_devices = visitors_of_users(owner_user_ids())
    allowed = [r for r in all_rows if not row_matches_exclude_config(r, emails)]
    clean = [r for r in allowed if str(r["visitor_id"]) not in owner_devices]
    reasons = exclusion_reason_counts(all_rows, emails)
    reasons[REASON_ACCOUNT] += len(allowed) - len(clean)
    excluded_n = len(all_rows) - len(clean)
    rows = merge_repeat_views(clean)
    biz = _summarize_business(rows, start_utc=start_utc)
    baseline = _baseline(target, emails, owner_devices)

    people, views = biz["unique_visitors"], biz["pageviews"]
    when = f"{target.month} 月 {target.day} 日（周{'一二三四五六日'[target.weekday()]}）"
    versus = _versus(people, baseline)
    subject = f"[OPCG] {when} {people} 人来过"
    if baseline is not None:
        subject += f"，平均 {round(baseline[0])} 人"

    headline = [versus]
    if people:
        headline += [
            f"新来 {people - biz['returning_visitors']} 人，以前来过 {biz['returning_visitors']} 人",
            f"看了 {views} 页，其中 {biz['one_page_visitors']} 人只看 1 页就走",
        ]
    swarms = _swarms(rows)
    if swarms:
        headline.append(f"注意：其中 {sum(n for n, _k in swarms)} 人很像机器（设备一模一样，几乎都只看 1 页）")
    if biz["logged_in_users"]:
        headline.append(f"登录用户 {biz['logged_in_users']} 人")

    heavy = biz["heavy"]
    shown = heavy[:HEAVY_TOP_N]
    heavy_intro = ""
    if heavy:
        share = round(100 * sum(h["views"] for h in heavy) / views)
        heavy_intro = f"{len(heavy)} 个人看了全部页数的 {share}%。下面有没有你自己？"
    heavy_lines = [
        f"{h['device']} · {h['language']} · {h['start']}–{h['end']} · 看了 {h['views']} 页，最多是{h['page']}"
        for h in shown
    ]
    heavy_hint = "是你的话，在那台设备登入你的账号一次，以后那台就不再算。" if heavy else ""
    notes = [f"已扣掉机器人和你自己的设备 {excluded_n} 次。时间都是马来西亚时间。"]
    if excluded_n:
        parts = [f"{REASON_LABELS[c]} {reasons[c]}" for c in REASON_LABELS if reasons.get(c)]
        notes.append("明细：" + "、".join(parts))

    sections = _sections(biz, fetch_ai_crawl_counts(start_utc, end_utc))

    lines = [f"OPCG 日报 · {when}", "", f"{people} 人来过", *headline]
    for title, items in sections:
        lines += ["", f"【{title}】", *(f"{k}：{v}" for k, v in items)]
    if heavy:
        lines += ["", "【看得最多的人】", heavy_intro, *(f"- {x}" for x in heavy_lines)]
        lines.append(heavy_hint)
    lines += ["", *notes]

    diagnostics = [
        f"raw={len(all_rows)} excluded={excluded_n} counted={len(clean)} merged={views}",
        *(
            f"heavy visitor_id={h['visitor_id']} ip_hash={h['ip_hash']} views={h['views']} source={h['source']}"
            for h in heavy
        ),
        *(f"possible crawler visitors={n} {key}" for n, key in swarms),
    ]
    return {
        "subject": subject,
        "text": "\n".join(lines),
        "html": _render_html(when, people, headline, sections, heavy_intro, heavy_lines, heavy_hint, _exclude_me_url(), notes),
        "diagnostics": diagnostics,
    }


def _render_html(
    when: str,
    people: int,
    headline: list[str],
    sections: list[tuple[str, list[tuple[str, str]]]],
    heavy_intro: str,
    heavy_lines: list[str],
    heavy_hint: str,
    exclude_url: str | None,
    notes: list[str],
) -> str:
    """One narrow column, inline styles only: mail apps drop <style> blocks."""
    muted = "color:#6b7280;font-size:13px;line-height:1.6"
    h2 = "margin:28px 0 6px;font-size:15px;font-weight:600"
    out = [
        '<div style="max-width:480px;margin:0 auto;padding:20px 16px;'
        "font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;"
        'font-size:15px;line-height:1.6;color:#111827;background:#ffffff">',
        f'<div style="{muted}">OPCG 日报 · {escape(when)}</div>',
        f'<div style="font-size:32px;font-weight:700;line-height:1.3;margin:4px 0 6px">{people} 人来过</div>',
        *(f"<div>{escape(x)}</div>" for x in headline),
    ]
    for title, items in sections:
        out.append(f'<div style="{h2}">{escape(title)}</div>')
        out.append('<table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;font-size:15px">')
        for key, value in items:
            cell = "padding:7px 0;border-bottom:1px solid #e5e7eb"
            out.append(
                f'<tr><td style="{cell}">{escape(key)}</td>'
                f'<td align="right" style="{cell};white-space:nowrap;padding-left:12px">{escape(value)}</td></tr>'
            )
        out.append("</table>")
    if heavy_lines:
        out.append(f'<div style="{h2}">看得最多的人</div><div>{escape(heavy_intro)}</div>')
        out += [f'<div style="padding:7px 0;border-bottom:1px solid #e5e7eb">{escape(x)}</div>' for x in heavy_lines]
        out.append(f'<div style="{muted};margin-top:6px">{escape(heavy_hint)}</div>')
    if exclude_url:
        # HTML only: the text version gets pasted into chats, and the link carries the token.
        out.append(
            f'<div style="margin-top:28px"><a href="{escape(exclude_url, quote=True)}" '
            'style="display:inline-block;padding:10px 16px;border-radius:8px;background:#111827;'
            'color:#ffffff;text-decoration:none">这台设备以后不算我</a></div>'
            f'<div style="{muted};margin-top:6px">每台设备点一次就一直有效。要用你平常看网站的浏览器打开。</div>'
        )
    out.append(f'<div style="{muted};margin-top:28px">' + "<br>".join(escape(x) for x in notes) + "</div></div>")
    return "".join(out)


def build_daily_report(day: date | None = None) -> tuple[str, str]:
    """(subject, plain text body) for the preview endpoint."""
    digest = build_daily_digest(day)
    return digest["subject"], digest["text"]
