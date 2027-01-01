"""The daily sync rewrites a ~20 MB file while the API runs; only one request may reload it."""
import json
import threading
import time

import pytest

import app
import sync_topdecks

STATE = (
    "topdecks_payload", "topdecks_mtime", "topdecks_by_id", "topdecks_by_card_base",
    "topdecks_appearances_by_card", "topdecks_decks_sorted", "topdecks_facets_cache",
    "topdecks_meta_blob_by_id",
)


@pytest.fixture
def decks_file(tmp_path, monkeypatch):
    for name in STATE:
        monkeypatch.setattr(app, name, getattr(app, name))
    path = tmp_path / "topdecks_decks.json"
    path.write_text(json.dumps({"decks": [{"id": "new"}]}), encoding="utf-8")
    monkeypatch.setattr(app, "TOPDECKS_FILE", path)
    app.topdecks_by_id = {"old": {"id": "old"}}
    app.topdecks_payload = {"decks": [{"id": "old"}]}
    app.topdecks_mtime = 1.0
    return path


def test_concurrent_requests_reload_once(decks_file, monkeypatch):
    real, calls = app.load_topdecks_data, []

    def slow():
        calls.append(1)
        time.sleep(0.2)
        real()

    monkeypatch.setattr(app, "load_topdecks_data", slow)
    threads = [threading.Thread(target=app.ensure_topdecks_data_fresh) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(calls) == 1
    assert list(app.topdecks_by_id) == ["new"]


def test_broken_file_keeps_previous_decks(decks_file):
    decks_file.write_text('{"decks": [', encoding="utf-8")
    app.ensure_topdecks_data_fresh()
    assert list(app.topdecks_by_id) == ["old"]
    decks_file.write_text(json.dumps({"decks": [{"id": "new"}]}), encoding="utf-8")
    app.ensure_topdecks_data_fresh()
    assert list(app.topdecks_by_id) == ["new"]


def test_sync_replaces_file_in_one_step(tmp_path, monkeypatch):
    path = tmp_path / "out.json"
    monkeypatch.setattr(sync_topdecks, "OUT_PATH", path)
    swapped = []
    real = sync_topdecks.os.replace
    monkeypatch.setattr(sync_topdecks.os, "replace", lambda a, b: (swapped.append(b), real(a, b)))
    sync_topdecks.write_payload(
        formats={"jp": {"metas": []}, "en": {"metas": []}}, decks_out=[], skipped=0, unknown_ids=set(), fetched=0, reused=0
    )
    assert swapped == [path]
    assert json.loads(path.read_text(encoding="utf-8"))["decks"] == []
    assert [p.name for p in tmp_path.iterdir()] == ["out.json"]
