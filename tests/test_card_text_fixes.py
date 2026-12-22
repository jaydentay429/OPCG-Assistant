import json
import re
from pathlib import Path

from card_text_fixes import apply_card_text_fixes, has_kana

ROOT = Path(__file__).resolve().parents[1]


def _rows():
    return {
        "OP14-046": {"name": "可亞拉", "traits": ["福爾夏特島"], "effect": "【起動メイン】可將這張角色卡放置在廢棄區。"},
        "OP03-108-P1": {"name": "夏洛特・慨烈卡(異圖卡)", "traits": [], "effect": "獲得【ダブルアタック】，力量值+1000。"},
        "OP02-008-R1": {"name": "裘斯", "traits": [], "effect": "這張角色卡獲得【速攻】を得る (這張卡片在登場的回合即可攻擊)"},
        "ST02-007-P3": {"name": "珠寶・波妮(異圖卡)", "traits": ["超新星", "ボニー海賊団"], "effect": ""},
        "OP10-002": {"name": "凱薩克勞恩", "traits": ["科学者", "龐克哈薩特"], "effect": ""},
        "OP11-099": {
            "name": "我可是…要成為海軍將軍的男人!!!!",
            "traits": ["海軍"],
            "effect": "公開最多1張除了「ぼくは!!!海軍将校になる男です!!!!」以外擁有《海軍》特徵的卡片。",
        },
        "OP01-003": {"name": "蒙其・D・魯夫", "traits": [], "effect": ""},
        "OP01-003-P1": {"name": "蒙其・D・魯夫(異圖卡)", "traits": [], "effect": ""},
        "P-110": {"name": "モンキー・D・ルフィ", "traits": [], "effect": ""},
        "P-078": {"name": "アディオ", "traits": [], "effect": ""},
        "EB05-039": {"name": "桃色毒箭", "traits": ["賓什莫克家", "杰爾馬66"], "effect": "【主要】咚‼-1"},
    }


NAMES_JA = {
    "OP11-099": "ぼくは!!!海軍将校になる男です!!!!",
    "OP01-003": "モンキー・Ｄ・ルフィ",
    "OP01-003-P1": "モンキー・Ｄ・ルフィ",
    "P-110": "モンキー・D・ルフィ",
    "P-078": "アディオ",
}


def test_fixes_official_slips_and_keeps_official_text():
    rows = _rows()
    changed = apply_card_text_fixes(rows, NAMES_JA)
    assert rows["OP14-046"]["effect"].startswith("【啟動主要】")
    assert "【雙重攻擊】" in rows["OP03-108-P1"]["effect"]
    assert "を得る" not in rows["OP02-008-R1"]["effect"]
    assert rows["ST02-007-P3"]["traits"] == ["超新星", "波妮海賊團"]
    assert rows["OP10-002"]["traits"] == ["科學家", "龐克哈薩特"]
    assert "「我可是…要成為海軍將軍的男人!!!!」" in rows["OP11-099"]["effect"]
    # Japanese-only promo name takes the official TC name, without the alt-art label.
    assert rows["P-110"]["name"] == "蒙其・D・魯夫"
    # No official TC counterpart: leave it, never invent one.
    assert rows["P-078"]["name"] == "アディオ"
    # Official wording stays untouched.
    assert rows["EB05-039"]["name"] == "桃色毒箭"
    assert rows["EB05-039"]["traits"] == ["賓什莫克家", "杰爾馬66"]
    assert changed == 7
    assert apply_card_text_fixes(rows, NAMES_JA) == 0


def test_committed_index_has_no_fixable_leftovers():
    data = json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))
    names_ja = json.loads((ROOT / "index" / "card_names_ja.json").read_text(encoding="utf-8"))
    assert apply_card_text_fixes(data, names_ja) == 0
    kana_bracket = re.compile(r"【[^】]*[゠-ヿ][^】]*】")
    for cid, row in data.items():
        for field in ("effect", "trigger"):
            assert not kana_bracket.search(str(row.get(field) or "")), cid
        for trait in row.get("traits") or []:
            assert not has_kana(trait), (cid, trait)


def test_pack_rows_with_types_are_fixed():
    # Card pages read pack files (types / effect) before the index row.
    import app

    pack = {
        "OP14-046": {"id": "OP14-046", "types": ["福爾夏特島"], "effect": "【起動メイン】可將這張角色卡放置在廢棄區。"},
        "EB01-036": {"id": "EB01-036", "types": ["推進城", "獄卒獣"], "effect": ""},
        "OP10-002": {"id": "OP10-002", "types": ["科学者", "龐克哈薩特"], "effect": ""},
    }
    app._fix_card_text_payload(pack)
    assert pack["OP14-046"]["effect"].startswith("【啟動主要】")
    assert pack["EB01-036"]["types"] == ["推進城", "獄卒獸"]
    assert pack["OP10-002"]["types"] == ["科學家", "龐克哈薩特"]

    single = {"id": "OP10-002", "types": ["科学者"], "effect": ""}
    app._fix_card_text_payload(single)
    assert single["types"] == ["科學家"]


def test_official_english_errata_survives_a_sync_with_the_old_text():
    # The asia-en list still shows the pre-errata wording, so the daily sync writes it back.
    old = "[Your Turn] This Character gains +1000 power for every [Kung Fu Jugon]."
    new = "[Your Turn] This Character gains +1000 power for each of your [Kung Fu Jugon]."
    rows = {"OP18-005": {"name": "功夫海牛", "effect_en": old}, "OP18-005-P1": {"name": "功夫海牛(異圖卡)", "effect_en": old}}
    assert apply_card_text_fixes(rows, {}) == 2
    assert rows["OP18-005"]["effect_en"] == new
    assert rows["OP18-005-P1"]["effect_en"] == new
    assert apply_card_text_fixes(rows, {}) == 0
    index = json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))
    assert index["OP18-005"]["effect_en"] == new
