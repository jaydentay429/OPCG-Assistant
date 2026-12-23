"""Daily email: counting rules and what goes into the text and HTML."""

from __future__ import annotations

import sqlite3
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import analytics.db as analytics_db  # noqa: E402
from analytics.db import init_analytics_db, insert_ai_crawl, insert_pageview  # noqa: E402
from analytics.exclude import ua_is_machine  # noqa: E402
from analytics.report import (  # noqa: E402
    SOURCE_DIRECT,
    SOURCE_INTERNAL,
    build_daily_digest,
    classify_referrer,
    normalize_path,
    split_language,
)

DAY = date(2026, 12, 21)
NOON = datetime(2026, 12, 21, 4, 0, tzinfo=timezone.utc)  # 12:00 in Malaysia
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Version/18.0 Mobile/15E148 Safari/604.1"


@pytest.fixture(autouse=True)
def _db(monkeypatch, tmp_path: Path):
    for key in ("VISITOR_IDS", "USERNAMES", "USER_IDS", "EMAILS", "IP_HASHES", "ME_TOKEN"):
        monkeypatch.delenv(f"ANALYTICS_EXCLUDE_{key}", raising=False)
    monkeypatch.setenv("ANALYTICS_DB_FILE", str(tmp_path / "analytics.db"))
    monkeypatch.setattr(analytics_db, "BASE_DIR", tmp_path)  # No auth.db unless a test makes one.
    monkeypatch.delenv("ANALYTICS_REPORT_EMAIL", raising=False)
    init_analytics_db()


def _view(visitor: str, path: str, *, minute: int = 0, days_ago: int = 0, referrer: str | None = None, ua: str = IPHONE, screen: str | None = None):
    insert_pageview(
        path=path,
        visitor_id=visitor,
        session_id=f"s-{visitor}",
        referrer=referrer,
        user_agent=ua,
        screen=screen,
        ip="198.51.100.10",
        ts=NOON + timedelta(minutes=minute) - timedelta(days=days_ago),
    )


def test_paths_merge_languages():
    assert split_language("/zh-hans/search?q=x") == ("/search", "简体")
    assert split_language("/en") == ("/", "英文")
    assert split_language("/environment") == ("/environment", "繁体")
    assert normalize_path("/zh-hans/cards/OP01-001") == normalize_path("/cards/OP05-119") == "/cards/*"
    assert normalize_path("/en/sets/OP09") == "/sets/*"


@pytest.mark.parametrize(
    ("referrer", "label"),
    [
        (None, SOURCE_DIRECT),
        ("https://www.google.com.hk/", "Google"),
        ("android-app://com.google.android.googlequicksearchbox/", "Google"),
        ("https://gemini.google.com/", "Gemini"),
        ("https://mail.google.com/", "邮件"),
        ("https://hk.search.yahoo.com/", "Yahoo"),
        ("https://optcgassistant.com/search", SOURCE_INTERNAL),
        ("https://notoptcgassistant.com/", "notoptcgassistant.com"),
        ("https://www.example.org/x", "example.org"),
    ],
)
def test_sources(referrer, label):
    assert classify_referrer(referrer) == label


def test_typing_in_search_counts_once_and_source_counts_per_person():
    google = "https://www.google.com/"
    for i in range(6):
        _view("typist", "/zh-hans/search", minute=i, referrer=google)
    _view("typist", "/zh-hans/cards/OP05-119", minute=7, referrer=google)
    _view("typist", "/zh-hans/search", minute=8, referrer=google)
    _view("other", "/search", minute=9)
    text = build_daily_digest(DAY)["text"]
    assert "2 人来过" in text
    assert "看了 4 页，其中 1 人只看 1 页就走" in text
    assert "搜卡：2 人 · 3 次" in text
    assert "Google：1 人" in text
    assert "直接打开：1 人" in text
    assert "OP05-119" in text


def test_average_needs_enough_days():
    _view("a", "/")
    _view("b", "/", days_ago=1)
    assert "先不比较" in build_daily_digest(DAY)["text"]
    for d in (2, 3):
        for n in range(10):
            _view(f"old{n}", "/", days_ago=d)
    digest = build_daily_digest(DAY)
    assert "和前 3 天平均（7 人）比：少 6 人" in digest["text"]
    assert digest["subject"] == "[OPCG] 12 月 21 日（周一） 1 人来过，平均 7 人"


def test_heavy_visitor_ids_only_in_log():
    for i in range(10):
        _view("heavy-visitor-id", f"/cards/OP01-{i:03d}", minute=i)
    insert_ai_crawl(bot="GPTBot", path="/", ts=NOON)
    digest = build_daily_digest(DAY)
    assert "iPhone · 繁体 · 12:00–12:09 · 看了 10 页" in digest["text"]
    assert "GPTBot：1 次" in digest["text"]
    assert "heavy-visitor-id" not in digest["text"] + digest["html"]
    assert any("heavy-visitor-id" in line for line in digest["diagnostics"])
    assert "登入你的账号一次" in digest["text"] and "登入你的账号一次" in digest["html"]


def test_exclude_button_is_in_html_only(monkeypatch):
    assert "exclude-me" not in build_daily_digest(DAY)["html"]
    monkeypatch.setenv("ANALYTICS_EXCLUDE_ME_TOKEN", "test token")
    digest = build_daily_digest(DAY)
    assert "exclude-me?token=test%20token" in digest["html"]
    assert "exclude-me" not in digest["text"] + digest["subject"] + "".join(digest["diagnostics"])


def test_html_escapes_visitor_supplied_values():
    _view("x", "/<img src=x>")
    html = build_daily_digest(DAY)["html"]
    assert "<img" not in html
    assert "&lt;img src=x&gt;" in html


def test_empty_day():
    digest = build_daily_digest(DAY)
    assert "0 人来过" in digest["text"]
    assert "【" not in digest["text"]


WIN_CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"


def test_known_crawler_is_dropped_from_the_day_and_from_the_average():
    for d in range(4):
        _view(f"fan{d}", "/", days_ago=d)
        for i in range(30):
            _view(f"bot{d}-{i}", f"/en/cards/OP01-{i:03d}", days_ago=d, ua=WIN_CHROME, screen="1280x1200")
    text = build_daily_digest(DAY)["text"]
    assert "\n1 人来过" in text
    assert "平均（1 人）" in text
    assert "伪装成浏览器的机器 30" in text
    assert "很像机器" not in text


def test_same_browser_on_a_normal_screen_still_counts():
    _view("fan", "/", ua=WIN_CHROME, screen="1920x1080")
    _view("other", "/", ua=IPHONE, screen="1280x1200")
    assert "\n2 人来过" in build_daily_digest(DAY)["text"]


def test_unknown_swarm_is_counted_but_flagged():
    for i in range(20):
        _view(f"new{i}", f"/cards/OP01-{i:03d}", ua=WIN_CHROME, screen="1111x999")
    digest = build_daily_digest(DAY)
    assert "\n20 人来过" in digest["text"]
    assert "其中 20 人很像机器" in digest["text"]
    assert any("1111x999" in line for line in digest["diagnostics"])


def test_varied_one_page_visitors_are_not_flagged():
    for i in range(40):
        _view(f"p{i}", "/", ua=WIN_CHROME, screen=f"{1000 + i}x900")
    assert "很像机器" not in build_daily_digest(DAY)["text"]


@pytest.mark.parametrize(
    ("ua", "machine"),
    [
        ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Claude/19.56994.1 Chrome/156.0.8078.159 Safari/537.36", True),
        ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Mobile Safari/537.36", True),
        ("Mozilla/5.0 (Linux; Android 14; Pixel 8 Build/UQ1A; wv) AppleWebKit/537.36 Chrome/140.0.0.0 Mobile Safari/537.36", False),
        ("Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36", False),
    ],
)
def test_claude_browser_pane_is_not_a_visitor(ua, machine):
    assert ua_is_machine(ua) is machine


@pytest.mark.parametrize("by", ["admin", "report email"])
def test_owner_device_is_dropped_for_good_after_one_sign_in(monkeypatch, tmp_path: Path, by: str):
    (tmp_path / "meta").mkdir()
    conn = sqlite3.connect(tmp_path / "meta" / "auth.db")
    conn.execute("CREATE TABLE users (id INTEGER, email TEXT, is_admin INTEGER)")
    conn.execute("INSERT INTO users VALUES (1, 'Owner@example.com', ?)", (1 if by == "admin" else 0,))
    conn.execute("INSERT INTO users VALUES (2, 'fan@example.com', 0)")
    conn.commit()
    conn.close()
    if by == "report email":
        monkeypatch.setenv("ANALYTICS_REPORT_EMAIL", "owner@example.com")
    for visitor, user in (("owner-phone", 1), ("fan-phone", 2)):
        insert_pageview(path="/", visitor_id=visitor, session_id="s", user_id=user, ts=NOON - timedelta(days=30))
        _view(visitor, "/")  # Signed out now.
        for d in (1, 2, 3):
            _view(visitor, "/", days_ago=d)
    text = build_daily_digest(DAY)["text"]
    assert "\n1 人来过" in text
    assert "平均（1 人）" in text
    assert "账号 1" in text
