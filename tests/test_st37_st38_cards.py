"""ST37 / ST38: full card lists from the official Japanese card list (2026-12-11).

Text is transcribed from the Japanese list; Traditional Chinese, Simplified
Chinese and English are this site's own translation until the official
asia / English lists publish the sets. The daily official sync then replaces
the rows.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import sync_card_images  # noqa: E402
from manual_cards import apply_manual_cards, load_manual_cards  # noqa: E402
from sync_official_cards import ParsedCard, merge_index  # noqa: E402

ALL_IDS = tuple(f"ST{s}-{n:03d}" for s in (37, 38) for n in range(1, 18))
JP_LIST = {
    "ST37": "https://www.onepiece-cardgame.com/cardlist/?series=550037",
    "ST38": "https://www.onepiece-cardgame.com/cardlist/?series=550038",
}
PROVISIONAL = ("unconfirmed", "temp_image", "image_source", "reveal_source", "reveal_announcement")


def _index() -> dict:
    return json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))


def test_both_decks_have_all_17_cards_and_no_unconfirmed_label():
    index = _index()
    st37_38 = sorted(k for k in index if k.startswith(("ST37", "ST38")))
    assert st37_38 == sorted(ALL_IDS)
    for cid in ALL_IDS:
        row = index[cid]
        assert row["preview"] is True
        assert row["manual_source"] == "official_jp"
        assert row["text_origin"] == "self_translated_temporary"
        assert row["text_source"] == JP_LIST[cid[:4]]
        for key in PROVISIONAL:
            assert key not in row, (cid, key)
        for key in ("name", "name_hans", "name_en", "name_ja", "effect", "effect_hans", "effect_en", "effect_ja"):
            assert row[key], (cid, key)
        assert row["block_number"] == 5
        assert row["card_sets"] == [
            "起始牌組 沙漠的王女與海賊們【ST-37】" if cid.startswith("ST37") else "起始牌組 巴洛克工作社【ST-38】"
        ]


def test_manual_seed_matches_index():
    seed = load_manual_cards()
    index = _index()
    for cid in ALL_IDS:
        assert seed[cid] == index[cid]


def test_card_stats_match_the_japanese_card_list():
    index = _index()
    luffy = index["ST37-001"]
    assert (luffy["card_type"], luffy["life"], luffy["power"]) == ("Leader", 3, 5000)
    assert luffy["colors_en"] == ["Red", "Blue"]
    ace = index["ST37-006"]
    assert (ace["cost"], ace["power"], ace["rarity"]) == (8, 8000, "C")
    assert "−3000" in ace["effect_en"] and "-3000" in ace["effect"]
    croc = index["ST38-001"]
    assert (croc["card_type"], croc["life"], croc["power"]) == ("Leader", 4, 5000)
    assert croc["colors_en"] == ["Blue", "Black"]
    gw = index["ST38-004"]
    assert (gw["cost"], gw["power"], gw["counter"]) == (4, 5000, 1000)
    assert index["ST38-015"]["traits_en"] == ["The Seven Warlords of the Sea", "Baroque Works"]
    assert index["ST37-015"]["name_ja"] == "お前の方が 小物だろ!!!"
    sr = {cid for cid in ALL_IDS if index[cid]["rarity"] == "SR"}
    assert sr == {"ST37-007", "ST37-013", "ST38-003", "ST38-008"}
    vivi = index["ST37-013"]
    # The Japanese list prints "-" for the 0 power shown on the card.
    assert (vivi["cost"], vivi["power"], vivi["counter"]) == (3, 0, 1000)
    assert vivi["attributes_en"] == ["Slash", "Strike"]
    assert vivi["traits_en"] == ["Animal", "Alabasta"]
    smoker = index["ST37-011"]
    assert (smoker["cost"], smoker["power"], smoker["counter"], smoker["effect"]) == (6, 8000, 1000, "-")
    assert smoker["traits_en"] == ["Alabasta", "Navy"]
    assert (index["ST38-009"]["cost"], index["ST38-009"]["power"], index["ST38-009"]["counter"]) == (5, 6000, None)
    assert index["ST37-012"]["name_en"] == "Chaka & Pell"
    assert index["ST38-007"]["name"] == "Miss聖誕節(多蘿菲)"
    events = {cid for cid in ALL_IDS if index[cid]["card_type"] == "Event"}
    assert events == {"ST37-015", "ST37-016", "ST37-017", "ST38-015", "ST38-016", "ST38-017"}
    for cid in ("ST37-017", "ST38-017"):
        row = index[cid]
        assert row["trigger"].startswith("【觸發器】") and row["trigger_en"].startswith("[Trigger]")
        assert row["effect"].endswith(row["trigger"]) and row["effect_en"].endswith(row["trigger_en"])
    colors = {cid: index[cid]["colors_en"] for cid in ALL_IDS}
    assert [c for c in ALL_IDS if colors[c] == ["Black"]] == [
        "ST38-008", "ST38-009", "ST38-010", "ST38-011", "ST38-012", "ST38-013", "ST38-014", "ST38-016", "ST38-017",
    ]


def test_card_art_is_the_official_japanese_file():
    manifest = json.loads(
        (ROOT / "frontend" / "src" / "generated" / "card-image-manifest.json").read_text(encoding="utf-8")
    )
    for cid in ALL_IDS:
        assert len(manifest[cid]) == 8, cid


def test_daily_apply_keeps_rows_until_official():
    index: dict = {}
    apply_manual_cards(index)
    for cid in ALL_IDS:
        assert index[cid]["preview"] is True
        assert "unconfirmed" not in index[cid]


def _temp_art_row(cid: str) -> dict:
    """A seed row as it looked while it still had shop-scan art (sync mechanism tests)."""
    row = dict(load_manual_cards()[cid])
    row.update(temp_image=True, image_source="https://akihabara-cardshop.com/ST-38/", unconfirmed=True)
    return row


def test_official_text_clears_provisional_labels_but_keeps_temp_image():
    seed = load_manual_cards()
    existing = {"ST38-001": _temp_art_row("ST38-001")}
    parsed = {
        "ST38-001": ParsedCard(
            card_id="ST38-001",
            name="Mr.0(克洛克達爾)",
            fields={"effect": "【攻擊時】官方文字", "power": "5000", "life": "4"},
        )
    }
    merged = merge_index(existing, parsed, "https://asia-tc.onepiece-cardgame.com/cardlist/")
    row = merged["ST38-001"]
    for key in ("preview", "manual_source", "text_origin", "text_source", "unconfirmed", "effect_ja", "name_hans"):
        assert key not in row, key
    # Art is replaced by sync_card_images, not by the text merge.
    assert row["temp_image"] is True
    # An official row is not overwritten by the screenshot seed again.
    assert apply_manual_cards(merged, {"ST38-001": seed["ST38-001"]}) == 0


def test_temp_image_candidates_are_official_and_japanese_first():
    urls = sync_card_images.temp_image_candidates("ST37-001")
    assert urls[0] == "https://www.onepiece-cardgame.com/images/cardlist/card/ST37-001.png"
    assert all(sync_card_images.is_official_cdn_url(u) for u in urls)
    assert not any("limitless" in u or "akihabara" in u for u in urls)


def test_temp_image_replaced_by_official_download(tmp_path, monkeypatch):
    index_path = tmp_path / "cards_by_id.json"
    manual_path = tmp_path / "manual_cards.json"
    queue_path = tmp_path / "temp_images_replaced.json"
    packs = tmp_path / "packs"
    packs.mkdir()
    (packs / "ST37-001.png").write_bytes(b"shop scan")
    row = _temp_art_row("ST37-001")
    index_path.write_text(json.dumps({"ST37-001": row}, ensure_ascii=False), encoding="utf-8")
    manual_path.write_text(json.dumps({"cards": {"ST37-001": dict(row)}}, ensure_ascii=False), encoding="utf-8")

    monkeypatch.setattr(sync_card_images, "INDEX_PATH", index_path)
    monkeypatch.setattr(sync_card_images, "MANUAL_CARDS_PATH", manual_path)
    monkeypatch.setattr(sync_card_images, "TEMP_IMAGE_REPLACED_PATH", queue_path)
    monkeypatch.setattr(sync_card_images, "PACKS_DIR", packs)
    monkeypatch.setattr(sync_card_images, "CARDS_DIR", tmp_path / "no-cards")
    monkeypatch.setattr(sync_card_images, "crawl_jp_cardlist_images", lambda session: {})
    monkeypatch.setattr(sync_card_images, "load_preview_ids", lambda: set())
    seen: list[list[str]] = []

    def fake_download(card_id, candidates, session):
        seen.append(list(candidates))
        (packs / f"{card_id}.png").write_bytes(b"official art")
        return True, candidates[0]

    monkeypatch.setattr(sync_card_images, "download_image", fake_download)
    monkeypatch.setattr(sys, "argv", ["sync_card_images.py", "--card-id", "ST37-001"])
    sync_card_images.main()

    assert seen and all(sync_card_images.is_official_cdn_url(u) for u in seen[0])
    assert (packs / "ST37-001.png").read_bytes() == b"official art"
    data = json.loads(index_path.read_text(encoding="utf-8"))["ST37-001"]
    assert "temp_image" not in data and "image_source" not in data
    manual = json.loads(manual_path.read_text(encoding="utf-8"))["cards"]["ST37-001"]
    assert "temp_image" not in manual
    assert json.loads(queue_path.read_text(encoding="utf-8")) == ["ST37-001"]


def test_temp_image_kept_when_official_art_missing(tmp_path, monkeypatch):
    index_path = tmp_path / "cards_by_id.json"
    packs = tmp_path / "packs"
    packs.mkdir()
    (packs / "ST38-001.png").write_bytes(b"shop scan")
    row = _temp_art_row("ST38-001")
    index_path.write_text(json.dumps({"ST38-001": row}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(sync_card_images, "INDEX_PATH", index_path)
    monkeypatch.setattr(sync_card_images, "TEMP_IMAGE_REPLACED_PATH", tmp_path / "q.json")
    monkeypatch.setattr(sync_card_images, "PACKS_DIR", packs)
    monkeypatch.setattr(sync_card_images, "CARDS_DIR", tmp_path / "no-cards")
    monkeypatch.setattr(sync_card_images, "crawl_jp_cardlist_images", lambda session: {})
    monkeypatch.setattr(sync_card_images, "load_preview_ids", lambda: set())
    monkeypatch.setattr(sync_card_images, "download_image", lambda cid, c, s: (False, ""))
    monkeypatch.setattr(sys, "argv", ["sync_card_images.py", "--card-id", "ST38-001"])
    sync_card_images.main()
    assert (packs / "ST38-001.png").read_bytes() == b"shop scan"
    assert json.loads(index_path.read_text(encoding="utf-8"))["ST38-001"]["temp_image"] is True
    assert not (tmp_path / "q.json").exists()


@pytest.mark.parametrize("cid", ALL_IDS)
def test_card_response_has_no_unconfirmed_label(cid):
    import app

    fields = app._provisional_fields(_index()[cid])
    assert fields == {"unconfirmed": False, "temp_image": False, "reveal_source": None, "image_source": None}
