"""Daily email: counting rules and what goes into the text and HTML."""

from __future__ import annotations

import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analytics.db import init_analytics_db, insert_ai_crawl, insert_pageview  # noqa: E402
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
    init_analytics_db()


def _view(visitor: str, path: str, *, minute: int = 0, days_ago: int = 0, referrer: str | None = None, ua: str = IPHONE):
    insert_pageview(
        path=path,
        visitor_id=visitor,
        session_id=f"s-{visitor}",
        referrer=referrer,
        user_agent=ua,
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


def test_heavy_visitor_ids_only_in_log_and_link_only_in_html(monkeypatch):
    monkeypatch.setenv("ANALYTICS_EXCLUDE_ME_TOKEN", "test token")
    for i in range(10):
        _view("heavy-visitor-id", f"/cards/OP01-{i:03d}", minute=i)
    insert_ai_crawl(bot="GPTBot", path="/", ts=NOON)
    digest = build_daily_digest(DAY)
    assert "iPhone · 繁体 · 12:00–12:09 · 看了 10 页" in digest["text"]
    assert "GPTBot：1 次" in digest["text"]
    assert "heavy-visitor-id" not in digest["text"] + digest["html"]
    assert any("heavy-visitor-id" in line for line in digest["diagnostics"])
    assert "exclude-me?token=test%20token" in digest["html"]
    assert "token" not in digest["text"]


def test_html_escapes_visitor_supplied_values():
    _view("x", "/<img src=x>")
    html = build_daily_digest(DAY)["html"]
    assert "<img" not in html
    assert "&lt;img src=x&gt;" in html


def test_empty_day():
    digest = build_daily_digest(DAY)
    assert "0 人来过" in digest["text"]
    assert "【" not in digest["text"]
