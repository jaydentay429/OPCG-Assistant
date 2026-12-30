import json
import sqlite3

import card_alerts


def _conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    return conn


def test_opt_in_watchlist_and_unsubscribe():
    conn = _conn()
    assert card_alerts.get_settings(conn, 7)["new_cards"] is False
    s = card_alerts.set_settings(conn, 7, new_cards=True, price_watch=True, lang="en")
    assert s["new_cards"] and s["price_watch"] and s["lang"] == "en"
    assert card_alerts.set_watchlist(conn, 7, ["op01-001", "OP01-001", "ST01-001"]) == 2
    conn.execute("UPDATE card_alert_watch SET last_notified_price = 500 WHERE card_id = 'OP01-001'")
    assert card_alerts.set_watchlist(conn, 7, ["OP01-001"]) == 1
    row = conn.execute("SELECT last_notified_price FROM card_alert_watch WHERE card_id='OP01-001'").fetchone()
    assert row[0] == 500  # kept ids keep their baseline
    token = conn.execute("SELECT unsubscribe_token FROM card_alert_prefs").fetchone()[0]
    assert card_alerts.unsubscribe(conn, "nope") is None
    assert card_alerts.unsubscribe(conn, token, "price_watch") == {"new_cards": True, "price_watch": False}
    assert card_alerts.unsubscribe(conn, token) == {"new_cards": False, "price_watch": False}


def test_price_moves_baseline_and_threshold():
    rows = [
        {"card_id": "A", "last_notified_price": None},
        {"card_id": "B", "last_notified_price": 1000},
        {"card_id": "C", "last_notified_price": 1000},
        {"card_id": "D", "last_notified_price": 1000},
    ]
    prices = {"A": {"current_price": 300}, "B": {"current_price": 1050}, "C": {"current_price": 850}}
    changes, baselines = card_alerts.price_moves(rows, prices, 10)
    assert baselines == [("A", 300)]
    assert changes == [{"card_id": "C", "old": 1000, "new": 850, "pct": -15.0}]


def test_new_cards_first_run_records_only(tmp_path):
    state = tmp_path / "s.json"
    assert card_alerts.detect_new_cards(["A", "B"], state) == ([], True)
    card_alerts.save_known_cards(["A", "B"], state)
    assert card_alerts.detect_new_cards(["A", "B", "C"], state) == (["C"], False)
    assert json.loads(state.read_text())["known_ids"] == ["A", "B"]


def test_email_has_unsubscribe_and_language_links():
    subject, text, html = card_alerts.build_email(
        lang="en", username="sam", site_url="https://x.test/", token="tok",
        new_cards=[("OP15-001", "Luffy")], new_total=3,
        changes=[{"card_id": "OP01-001", "old": 1000, "new": 1200, "pct": 20.0}],
    )
    assert subject == "OPCG Card Assistant: 3 new cards, 1 price changes"
    assert "https://x.test/en/cards/OP15-001" in text
    assert "https://x.test/alerts/unsubscribe?token=tok" in text and "tok" in html
    assert "+20.0%" in text


def test_feature_flag(monkeypatch):
    monkeypatch.delenv(card_alerts.FEATURE_ENV, raising=False)
    assert card_alerts.feature_enabled() is False
    monkeypatch.setenv(card_alerts.FEATURE_ENV, "1")
    assert card_alerts.feature_enabled() is True


def test_api_endpoints_respect_flag(monkeypatch, tmp_path):
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import pytest
    from fastapi import HTTPException

    import app

    db = tmp_path / "auth.db"
    monkeypatch.setattr(app, "AUTH_DB_FILE", db)
    user = {"id": 3, "username": "u", "email": "u@x", "email_verified": 1, "is_admin": 0}
    monkeypatch.setattr(app, "_require_auth_user", lambda request: user)
    monkeypatch.delenv(card_alerts.FEATURE_ENV, raising=False)

    got = app.card_alert_settings(None)
    assert got["feature_enabled"] is False and got["email_verified"] is True
    with pytest.raises(HTTPException) as err:
        app.update_card_alert_settings(None, app.CardAlertSettingsRequest(new_cards=True))
    assert err.value.status_code == 503

    monkeypatch.setenv(card_alerts.FEATURE_ENV, "1")
    got = app.update_card_alert_settings(None, app.CardAlertSettingsRequest(new_cards=True, lang="zh-Hans"))
    assert got["new_cards"] is True and got["lang"] == "zh-Hans"
    assert app.update_card_alert_watchlist(None, app.CardAlertWatchlistRequest(card_ids=["op01-001"]))["watch_count"] == 1
    with pytest.raises(HTTPException):
        app.card_alert_unsubscribe(app.CardAlertUnsubscribeRequest(token="bad"))
    conn = sqlite3.connect(db)
    token = conn.execute("SELECT unsubscribe_token FROM card_alert_prefs").fetchone()[0]
    conn.close()
    assert app.card_alert_unsubscribe(app.CardAlertUnsubscribeRequest(token=token))["new_cards"] is False


def test_known_cards_are_never_forgotten(tmp_path):
    state = tmp_path / "s.json"
    card_alerts.save_known_cards(["A", "B"], state)
    card_alerts.save_known_cards(["A"], state)  # a deploy dropped B until the next sync
    assert card_alerts.detect_new_cards(["A", "B"], state) == ([], False)


def _alert_run(tmp_path, monkeypatch, users):
    from scripts import send_card_alerts as job

    import email_util

    cards = tmp_path / "cards.json"
    cards.write_text(json.dumps({"A": {"name": "a"}, "B": {"name": "b"}}))
    state = tmp_path / "state.json"
    card_alerts.save_known_cards(["A"], state)
    db = tmp_path / "auth.db"
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, username TEXT, email_verified INTEGER)")
    for uid, new_cards, verified in users:
        conn.execute("INSERT INTO users VALUES (?, ?, ?, ?)", (uid, f"u{uid}@x.test", f"u{uid}", verified))
        card_alerts.set_settings(conn, uid, new_cards=new_cards, price_watch=False)
    conn.commit()
    conn.close()
    monkeypatch.setattr(job, "CARDS_PATH", cards)
    monkeypatch.setattr(job, "PRICES_PATH", tmp_path / "none.json")
    sent = []
    monkeypatch.setattr(email_util, "send_email", lambda to, *a, **k: sent.append((to, k["headers"])))
    return job.run(dry_run=False, auth_db=db, state_path=state), sent


def test_run_mails_only_opted_in_verified_users(tmp_path, monkeypatch):
    stats, sent = _alert_run(tmp_path, monkeypatch, [(1, True, 1), (2, False, 1), (3, True, 0)])
    assert [to for to, _ in sent] == ["u1@x.test"] and stats["sent"] == 1
    assert "/alerts/unsubscribe/one-click?token=" in sent[0][1]["List-Unsubscribe"]
    assert sent[0][1]["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click"


def test_run_stops_at_the_email_limit(tmp_path, monkeypatch):
    monkeypatch.setenv(card_alerts.MAX_EMAILS_ENV, "2")
    stats, sent = _alert_run(tmp_path, monkeypatch, [(i, True, 1) for i in range(1, 5)])
    assert len(sent) == 2 and stats["over_limit"] == 2


def test_one_click_unsubscribe_accepts_the_mail_providers_form_post(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    import app

    db = tmp_path / "auth.db"
    monkeypatch.setattr(app, "AUTH_DB_FILE", db)
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    card_alerts.set_settings(conn, 3, new_cards=True, price_watch=True)
    token = conn.execute("SELECT unsubscribe_token FROM card_alert_prefs").fetchone()[0]
    client = TestClient(app.app)
    res = client.post(f"/alerts/unsubscribe/one-click?token={token}", data={"List-Unsubscribe": "One-Click"})
    assert res.status_code == 200
    assert card_alerts.get_settings(conn, 3)["new_cards"] is False
    assert client.post("/alerts/unsubscribe/one-click?token=bad").status_code == 404


def test_enable_script_keeps_other_jobs_and_a_manual_off(tmp_path):
    import os
    import subprocess
    from pathlib import Path

    script = Path(__file__).resolve().parents[1] / "deploy/optcgassistant/enable_card_alerts.sh"
    tab = tmp_path / "tab"
    env_file = tmp_path / ".env"
    fake = tmp_path / "crontab"
    fake.write_text(f'#!/bin/bash\nif [ "$1" = -l ]; then cat "{tab}"; else cat > "{tab}.new" && mv "{tab}.new" "{tab}"; fi\n')
    fake.chmod(0o755)
    env = {"PATH": f"{tmp_path}:{os.environ['PATH']}", "OPCG_ENV_FILE": str(env_file)}

    def run():
        subprocess.run(["bash", str(script)], env=env, check=True, capture_output=True)

    env_file.write_text("A=1")
    run()  # unreadable crontab: must not be written
    assert not tab.exists()
    tab.write_text("0 2 * * * other\n")
    run()
    run()
    assert env_file.read_text() == "A=1\nCARD_ALERTS_ENABLED=1\n"
    lines = tab.read_text().splitlines()
    assert lines[0] == "0 2 * * * other" and len(lines) == 2 and "run_daily_card_alerts.sh" in lines[1]
    env_file.write_text("CARD_ALERTS_ENABLED=0\n")
    run()
    assert env_file.read_text() == "CARD_ALERTS_ENABLED=0\n"
