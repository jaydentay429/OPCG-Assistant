"""Screenshot cards are one row per id, and official sync replaces that row."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from manual_cards import apply_manual_cards, load_manual_cards, row_is_official  # noqa: E402
from sync_limited_variants import is_manual_catalog_row  # noqa: E402
from sync_official_cards import ParsedCard, merge_index  # noqa: E402


def test_seed_matches_index_and_ids_are_unique():
    cards = json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))
    seed = load_manual_cards()
    assert set(seed) == {
        "EB05-046",
        "EB05-016",
        "EB05-016-P1",
        "OP18-112",
        "OP18-016",
        "OP18-025",
        "OP18-044",
        "OP18-069",
        "OP18-010",
        "OP18-032",
        "OP18-052",
        "OP18-063",
        "OP18-091",
        "OP18-111",
        "EB05-059",
        "EB05-008",
        "EB05-040",
        "P-160",
        "P-162",
        "EB06-046",
        "EB06-015",
        "EB06-004",
        "EB06-026",
        "EB06-031",
        "EB06-043",
        "EB06-057",
        "EB06-005",
        "EB06-014",
        "EB06-002",
        "EB06-012",
        "EB06-027",
        "EB06-036",
        "EB06-047",
        "EB06-053",
        "EB06-038",
        "EB06-011",
        "P-163",
        "P-122",
        "P-123",
        "P-124",
        "P-125",
        "P-126",
        "P-127",
        "P-128",
        "P-129",
        "P-130",
        "P-131",
        "P-132",
        "P-133",
        "P-134",
        "OP18-089",
        "OP18-076",
        "OP18-106",
        "EB05-049",
        "OP18-017",
        "OP18-024",
        "OP18-055",
        "OP18-011",
        "OP18-034",
        "OP18-046",
        "OP18-048",
        "OP18-084",
        "OP18-085",
        "OP18-061",
        "OP18-100",
        "OP18-113",
        "EB05-030",
        "EB05-019",
        "EB05-004",
        "EB05-018",
        "EB05-043",
        "EB05-061",
        "EB05-031",
        "EB05-004-P1",
        "EB05-018-P1",
        "EB05-028-P1",
        "EB05-037-P1",
        "EB05-043-P1",
        "EB05-057-P1",
        "EB05-001-P1",
        "EB05-014-P2",
        "EB05-006-P1",
        "EB05-021-P1",
        "EB05-034-P1",
        "EB05-052-P1",
        "EB05-046-P1",
        "EB05-055-P1",
        "EB05-016-P2",
        "EB05-061-P1",
        "EB05-010-P2",
        "EB05-006-P2",
        "EB05-031-P1",
        "OP14-033-P3",
        "ST17-004-P3",
        "OP17-081-P1",
        "OP17-109-P1",
        "OP18-004",
        "OP18-013",
        "OP18-015",
        "OP18-029",
        "OP18-036",
        "OP18-047",
        "OP18-051",
        "OP18-064",
        "OP18-077",
        "OP18-088",
        "OP18-092",
        "OP18-101",
        "OP18-103",
        "OP18-108",
    } | {f"ST{s}-{n:03d}" for s in (37, 38) for n in range(1, 18)} | {
        # EB06 previews read from the official X card images (2026-11-29 to 12-22).
        f"EB06-{n}"
        for n in (
            "001", "003", "007", "008", "009", "013", "016", "017", "018", "022", "024",
            "025", "028", "033", "034", "035", "037", "042", "044", "045", "052", "055", "056", "058",
        )
    }
    assert cards["EB05-046"]["name"] == "大和"
    assert cards["EB05-046"]["name_en"] == "Yamato"
    assert "manual_source" not in cards["EB05-046"]
    assert "suppress_pack_image" not in cards["EB05-046"]
    assert cards["EB05-046"]["img_url"].endswith("/EB05-046.png?261016")
    assert cards["EB05-046"]["img_full_url"] == cards["EB05-046"]["img_url"]
    assert "preview" not in cards["EB05-046"]
    assert cards["EB05-048"]["name"] == "刺蝟炸彈"
    assert cards["EB05-048"]["name_en"] == "Hedgehog Stinger"
    assert cards["EB05-048"]["card_id"] == "EB05-048"
    assert cards["EB05-048"]["card_type"] == "Event"
    assert cards["EB05-048"]["rarity"] == "R"
    assert cards["EB05-048"]["img_url"].endswith("/EB05-048.png?261016")
    assert cards["EB05-048"]["img_full_url"].endswith("/EB05-048.png?261016")
    assert "EB05-046" not in cards["EB05-048"]["img_url"]
    assert cards["EB05-007"]["colors"] == ["紅"]
    assert cards["EB05-007"]["colors_en"] == ["Red"]
    assert cards["EB05-047"]["colors"] == ["黑"]
    assert cards["EB05-047"]["colors_en"] == ["Black"]
    assert cards["EB05-009"]["rarity"] == "R"
    assert cards["EB05-029"]["rarity"] == "C"
    assert cards["OP18-112"]["name"] == "火燒山"
    assert "manual_source" not in cards["OP18-112"]
    assert cards["OP18-016"]["name"] == "蒙其・D・魯夫"
    assert cards["OP18-016"]["name_en"] == "Monkey.D.Luffy"
    assert "manual_source" not in cards["OP18-016"]
    assert "suppress_pack_image" not in cards["OP18-016"]
    assert cards["OP18-016"]["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-016.png"
    assert cards["OP18-016"]["img_full_url"] == cards["OP18-016"]["img_url"]
    assert "preview" not in cards["OP18-016"]
    assert cards["OP18-016"]["colors"] == ["紅"]
    assert cards["OP18-016"]["colors_en"] == ["Red"]
    assert cards["OP18-016"]["cost"] == 6
    assert cards["OP18-016"]["power"] == 7000
    assert cards["OP18-016"]["counter"] == 1000
    assert cards["OP18-016"]["rarity"] == "C"
    assert cards["OP18-016"]["attributes"] == ["打"]
    assert cards["OP18-016"]["attributes_en"] == ["Strike"]
    assert cards["OP18-016"]["traits"] == ["阿拉巴斯坦王國", "草帽一行人"]
    assert cards["OP18-016"]["traits_en"] == ["Alabasta", "Straw Hat Crew"]
    assert cards["OP18-016"]["card_sets"] == ["補充包 神之支配【OP-18】"]
    assert cards["OP18-016"]["pack_id"] == "OP-18"
    assert cards["OP18-025"]["name"] == "貢貝"
    assert cards["OP18-025"]["name_en"] == "Gonbe"
    assert "manual_source" not in cards["OP18-025"]
    assert "suppress_pack_image" not in cards["OP18-025"]
    assert cards["OP18-025"]["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-025.png"
    assert cards["OP18-025"]["img_full_url"] == cards["OP18-025"]["img_url"]
    assert "preview" not in cards["OP18-025"]
    assert cards["OP18-025"]["colors"] == ["綠"]
    assert cards["OP18-025"]["colors_en"] == ["Green"]
    assert cards["OP18-025"]["cost"] == 1
    assert cards["OP18-025"]["power"] is None
    assert cards["OP18-025"]["counter"] == 1000
    assert cards["OP18-025"]["rarity"] == "C"
    assert cards["OP18-025"]["attributes"] == ["知"]
    assert cards["OP18-025"]["attributes_en"] == ["Wisdom"]
    assert cards["OP18-025"]["traits"] == ["動物", "W7"]
    assert cards["OP18-025"]["traits_en"] == ["Animal", "Water Seven"]
    assert cards["OP18-025"]["card_type"] == "Character"
    assert cards["OP18-025"]["effect"].startswith("【我方回合結束時】")
    assert "rested" in cards["OP18-025"]["effect_en"]
    assert cards["OP18-025"]["card_sets"] == ["補充包 神之支配【OP-18】"]
    assert cards["OP18-025"]["pack_id"] == "OP-18"
    assert cards["OP18-044"]["name"] == "Mr.賓茲&Miss凱瑟蓮娜"
    assert cards["OP18-044"]["name_en"] == "Mr.Beans & Miss.Katherina"
    assert "manual_source" not in cards["OP18-044"]
    assert "suppress_pack_image" not in cards["OP18-044"]
    assert cards["OP18-044"]["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-044.png"
    assert cards["OP18-044"]["img_full_url"] == cards["OP18-044"]["img_url"]
    assert "preview" not in cards["OP18-044"]
    assert cards["OP18-044"]["colors"] == ["藍"]
    assert cards["OP18-044"]["colors_en"] == ["Blue"]
    assert cards["OP18-044"]["cost"] == 3
    assert cards["OP18-044"]["power"] == 4000
    assert cards["OP18-044"]["counter"] == 1000
    assert cards["OP18-044"]["rarity"] == "C"
    assert cards["OP18-044"]["attributes"] == ["知"]
    assert cards["OP18-044"]["attributes_en"] == ["Wisdom"]
    assert cards["OP18-044"]["traits"] == ["B・W"]
    assert cards["OP18-044"]["traits_en"] == ["Baroque Works"]
    assert cards["OP18-044"]["card_type"] == "Character"
    assert cards["OP18-044"]["effect"].startswith("【咚‼×1】")
    assert "trash 1 card from your hand" in cards["OP18-044"]["effect_en"]
    assert cards["OP18-044"]["card_sets"] == ["補充包 神之支配【OP-18】"]
    assert cards["OP18-044"]["pack_id"] == "OP-18"
    assert cards["OP18-069"]["name"] == "索德姆&哥摩拉"
    assert cards["OP18-069"]["name_en"] == "Sodomu & Gomora"
    assert "manual_source" not in cards["OP18-069"]
    assert "suppress_pack_image" not in cards["OP18-069"]
    assert cards["OP18-069"]["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-069.png"
    assert cards["OP18-069"]["img_full_url"] == cards["OP18-069"]["img_url"]
    assert "preview" not in cards["OP18-069"]
    assert cards["OP18-069"]["colors"] == ["紫"]
    assert cards["OP18-069"]["colors_en"] == ["Purple"]
    assert cards["OP18-069"]["cost"] == 1
    assert cards["OP18-069"]["power"] == 2000
    assert cards["OP18-069"]["life"] is None
    assert cards["OP18-069"]["counter"] == 2000
    assert cards["OP18-069"]["rarity"] == "C"
    assert cards["OP18-069"]["attributes"] == ["打"]
    assert cards["OP18-069"]["attributes_en"] == ["Strike"]
    assert cards["OP18-069"]["traits"] == ["動物", "W7", "佛朗基家族"]
    assert cards["OP18-069"]["traits_en"] == ["Animal", "Water Seven", "The Franky Family"]
    assert cards["OP18-069"]["card_type"] == "Character"
    assert cards["OP18-069"]["effect"] == (
        "若自己擁有《佛朗基家族》特徵的角色卡即將遭到KO時，可以替換成咚‼−1，並將這張角色卡置為休息狀態。"
    )
    assert cards["OP18-069"]["effect_en"] == (
        "If your {The Franky Family} type Character would be K.O.'d, you may DON!! −1 and rest this Character instead."
    )
    assert cards["OP18-069"]["card_sets"] == ["補充包 神之支配【OP-18】"]
    assert cards["OP18-069"]["pack_id"] == "OP-18"
    assert cards["OP18-091"]["name"] == "布洛基"
    assert cards["OP18-091"]["name_en"] == "Brogy"
    assert cards["OP18-091"]["colors"] == ["黑"]
    assert cards["OP18-091"]["cost"] == 4
    assert cards["OP18-091"]["power"] == 5000
    assert cards["OP18-091"]["counter"] == 2000
    assert cards["OP18-091"]["life"] is None
    assert cards["OP18-091"]["attributes"] == ["斬"]
    assert cards["OP18-091"]["traits"] == ["巨人族", "艾爾帕布", "巨兵海賊團"]
    assert cards["OP18-091"]["effect"].startswith("這張角色卡的費用+12。")
    assert "cost of 2 or less from your trash" in cards["OP18-091"]["effect_en"]
    assert cards["OP18-111"]["name"] == "飛鼠"
    assert cards["OP18-111"]["name_en"] == "Momonga"
    assert cards["OP18-111"]["colors"] == ["黃"]
    assert cards["OP18-111"]["cost"] == 7
    assert cards["OP18-111"]["power"] == 7000
    assert cards["OP18-111"]["counter"] == 2000
    assert cards["OP18-111"]["traits"] == ["中將", "海軍"]
    assert cards["OP18-111"]["effect"].startswith("【速攻】")
    assert cards["OP18-111"]["effect_en"].startswith("[Rush]")
    assert cards["EB05-059"] != seed["EB05-059"]
    assert cards["EB05-059"]["name"] == "夏洛特・普琳大人!!"
    assert cards["EB05-059"]["name_en"] == "Charlotte Pudding!!"
    assert cards["EB05-059"]["card_type"] == "Event"
    assert cards["EB05-059"]["colors"] == ["黃"]
    assert cards["EB05-059"]["cost"] == 1
    assert cards["EB05-059"]["power"] is None
    assert cards["EB05-059"]["counter"] is None
    assert cards["EB05-059"]["rarity"] == "R"
    assert cards["EB05-059"]["traits"] == ["BIG MOM海賊團"]
    assert cards["EB05-059"]["effect"].startswith("【主要】抽1張卡片")
    assert cards["EB05-059"]["effect"].endswith(cards["EB05-059"]["trigger"])
    assert cards["EB05-059"]["trigger"].startswith("【觸發器】")
    assert "持有【觸發器】" in cards["EB05-059"]["trigger"]
    assert "{Big Mom Pirates}" in cards["EB05-059"]["effect_en"]
    assert cards["EB05-059"]["effect_en"].endswith(cards["EB05-059"]["trigger_en"])
    assert cards["EB05-059"]["trigger_en"].startswith("[Trigger]")
    assert "preview" not in cards["EB05-059"]
    assert "manual_source" not in cards["EB05-059"]
    assert cards["EB05-008"] != seed["EB05-008"]
    assert cards["EB05-008"]["name"] == "魯夫…趁現在吧"
    assert cards["EB05-008"]["name_en"] == "Luffy, Now's Your Chance"
    assert cards["EB05-008"]["card_type"] == "Event"
    assert cards["EB05-008"]["colors"] == ["紅"]
    assert cards["EB05-008"]["cost"] == 1
    assert cards["EB05-008"]["rarity"] == "C"
    assert cards["EB05-008"]["traits"] == ["王下七武海", "九蛇海賊團"]
    assert "力量值-7000" in cards["EB05-008"]["effect"]
    assert "−7000 power" in cards["EB05-008"]["effect_en"]
    assert cards["EB05-040"] != seed["EB05-040"]
    assert cards["EB05-040"]["name"] == "你需要我對吧!!?♡"
    assert cards["EB05-040"]["name_en"] == "You Need Me, Don't You?!!♡"
    assert cards["EB05-040"]["card_type"] == "Event"
    assert cards["EB05-040"]["colors"] == ["紫"]
    assert cards["EB05-040"]["cost"] == 0
    assert cards["EB05-040"]["rarity"] == "R"
    assert cards["EB05-040"]["traits"] == ["唐吉訶德海賊團"]
    assert cards["EB05-040"]["effect"].startswith("【主要】咚‼-1")
    assert "《賓什莫克家》" in cards["EB05-040"]["effect"]
    # asia-en still publishes the earlier English effect for this id.
    assert "draw 3 cards" in cards["EB05-040"]["effect_en"]
    assert "preview" not in cards["EB05-040"]
    assert "manual_source" not in cards["EB05-040"]
    assert cards["OP18-010"]["name"] == "多尼多尼・喬巴"
    assert cards["OP18-010"]["name_en"] == "Tony Tony.Chopper"
    assert cards["OP18-010"]["colors"] == ["紅"]
    assert cards["OP18-010"]["cost"] == 4
    assert cards["OP18-010"]["power"] == 5000
    assert cards["OP18-010"]["counter"] == 2000
    assert cards["OP18-010"]["rarity"] == "UC"
    assert cards["OP18-010"]["attributes"] == ["打"]
    assert cards["OP18-010"]["traits"] == ["動物", "阿拉巴斯坦王國", "草帽一行人"]
    assert cards["OP18-010"]["effect"].startswith("【KO時】")
    assert "4000 power or less from your trash" in cards["OP18-010"]["effect_en"]
    assert cards["OP18-032"]["name"] == "巴其"
    assert cards["OP18-032"]["name_en"] == "Buggy"
    assert cards["OP18-032"]["colors"] == ["綠"]
    assert cards["OP18-032"]["cost"] == 5
    assert cards["OP18-032"]["power"] == 6000
    assert cards["OP18-032"]["counter"] == 1000
    assert cards["OP18-032"]["attributes"] == ["斬"]
    assert cards["OP18-032"]["traits"] == ["東方藍", "巴其海賊團"]
    assert cards["OP18-032"]["effect"].startswith("【登場時】/【KO時】")
    assert "Refresh Phase" in cards["OP18-032"]["effect_en"]
    assert cards["OP18-052"]["name"] == "Mr.5&Miss情人節"
    assert cards["OP18-052"]["name_en"] == "Mr.5 & Miss.Valentine"
    assert cards["OP18-052"]["colors"] == ["藍"]
    assert cards["OP18-052"]["cost"] == 5
    assert cards["OP18-052"]["power"] == 4000
    assert cards["OP18-052"]["counter"] == 2000
    assert cards["OP18-052"]["attributes"] == ["打", "特"]
    assert cards["OP18-052"]["attributes_en"] == ["Strike", "Special"]
    assert cards["OP18-052"]["traits"] == ["B・W"]
    assert "【咚‼×1】" in cards["OP18-052"]["effect"]
    assert 'type including "Baroque Works"' in cards["OP18-052"]["effect_en"]
    assert cards["OP18-063"]["name"] == "基威&摩茲"
    assert cards["OP18-063"]["name_en"] == "Kiwi & Mozu"
    assert cards["OP18-063"]["colors"] == ["紫"]
    assert cards["OP18-063"]["cost"] == 3
    assert cards["OP18-063"]["power"] == 1000
    assert cards["OP18-063"]["counter"] == 2000
    assert cards["OP18-063"]["attributes"] == ["斬"]
    assert cards["OP18-063"]["traits"] == ["W7", "佛朗基家族"]
    assert "舞台卡KO" in cards["OP18-063"]["effect"]
    assert "as rested from your DON!! deck" in cards["OP18-063"]["effect_en"]
    for cid in (
        "OP18-010",
        "OP18-032",
        "OP18-052",
        "OP18-063",
        "OP18-091",
        "OP18-111",
    ):
        assert "manual_source" not in cards[cid]
        assert "preview" not in cards[cid]
        assert cards[cid]["img_url"] == f"https://www.onepiece-cardgame.com/images/cardlist/card/{cid}.png"
        assert cards[cid]["img_full_url"] == cards[cid]["img_url"]
        assert "suppress_pack_image" not in cards[cid]
        assert cards[cid]["life"] is None
    for cid in ("EB05-059", "EB05-008", "EB05-040"):
        assert "manual_source" not in cards[cid]
        assert "preview" not in cards[cid]
        assert cards[cid]["img_url"].startswith("https://www.onepiece-cardgame.com/images/cardlist/card/")
        assert cards[cid]["img_full_url"] == cards[cid]["img_url"]
        assert "suppress_pack_image" not in cards[cid]
        assert cards[cid]["life"] is None
    assert cards["P-160"]["name"] == "納菲魯塔利・薇薇"
    assert cards["P-160"]["name_en"] == "Nefeltari Vivi"
    assert cards["P-160"]["manual_source"] == "screenshot"
    assert "suppress_pack_image" not in cards["P-160"]
    assert cards["P-160"]["img_url"] == ""
    assert cards["P-160"]["img_full_url"] == ""
    assert cards["P-160"]["preview"] is True
    assert cards["P-160"]["colors"] == ["黃"]
    assert cards["P-160"]["colors_en"] == ["Yellow"]
    assert cards["P-160"]["cost"] == 3
    assert cards["P-160"]["power"] == 4000
    assert cards["P-160"]["counter"] == 1000
    assert cards["P-160"]["rarity"] == "P"
    assert cards["P-160"]["attributes"] == ["知"]
    assert cards["P-160"]["attributes_en"] == ["Wisdom"]
    assert cards["P-160"]["traits"] == ["阿拉巴斯坦王國"]
    assert cards["P-160"]["traits_en"] == ["Alabasta"]
    assert cards["P-160"]["card_type"] == "Character"
    assert "持有屬性（知）" in cards["P-160"]["effect"]
    assert cards["P-160"]["trigger"].startswith("【觸發器】")
    assert "2 or less Life cards" in cards["P-160"]["effect_en"]
    assert cards["P-160"]["card_sets"] == ["推廣卡【P】"]
    assert cards["P-160"]["pack_id"] == "P"
    assert cards["OP18-089"]["name"] == "多利"
    assert cards["OP18-089"]["name_en"] == "Dorry"
    assert "manual_source" not in cards["OP18-089"]
    assert "suppress_pack_image" not in cards["OP18-089"]
    assert "preview" not in cards["OP18-089"]
    assert cards["OP18-089"]["colors"] == ["黑"]
    assert cards["OP18-089"]["colors_en"] == ["Black"]
    assert cards["OP18-089"]["cost"] == 4
    assert cards["OP18-089"]["power"] == 5000
    assert cards["OP18-089"]["counter"] == 2000
    assert cards["OP18-089"]["rarity"] == "C"
    assert cards["OP18-089"]["attributes"] == ["斬"]
    assert cards["OP18-089"]["attributes_en"] == ["Slash"]
    assert cards["OP18-089"]["traits"] == ["巨人族", "艾爾帕布", "巨兵海賊團"]
    assert cards["OP18-089"]["traits_en"] == ["Giant", "Elbaph", "Giant Pirates"]
    assert cards["OP18-089"]["effect"].startswith("這張角色卡的費用+12。")
    assert "trashes 1 card from their hand" in cards["OP18-089"]["effect_en"]
    assert cards["OP18-089"]["card_sets"] == ["補充包 神之支配【OP-18】"]
    assert cards["OP18-089"]["pack_id"] == "OP-18"
    assert cards["OP18-076"]["name"] == "鯊魚潛水3號"
    assert cards["OP18-076"]["name_en"] == "Shark Submerge 3"
    assert "manual_source" not in cards["OP18-076"]
    assert "suppress_pack_image" not in cards["OP18-076"]
    assert "preview" not in cards["OP18-076"]
    assert cards["OP18-076"]["card_type"] == "Stage"
    assert cards["OP18-076"]["colors"] == ["紫"]
    assert cards["OP18-076"]["colors_en"] == ["Purple"]
    assert cards["OP18-076"]["cost"] == 5
    assert cards["OP18-076"]["power"] is None
    assert cards["OP18-076"]["counter"] is None
    assert cards["OP18-076"]["rarity"] == "UC"
    assert "attributes" not in cards["OP18-076"]
    assert cards["OP18-076"]["traits"] == ["草帽一行人"]
    assert cards["OP18-076"]["traits_en"] == ["Straw Hat Crew"]
    assert "咚‼" in cards["OP18-076"]["effect"]
    assert "during this turn" in cards["OP18-076"]["effect_en"]
    assert cards["OP18-076"]["card_sets"] == ["補充包 神之支配【OP-18】"]
    assert cards["OP18-076"]["pack_id"] == "OP-18"
    assert cards["OP18-106"]["name"] == "鬥犬"
    assert cards["OP18-106"]["name_en"] == "Doberman"
    assert "manual_source" not in cards["OP18-106"]
    assert "suppress_pack_image" not in cards["OP18-106"]
    assert "preview" not in cards["OP18-106"]
    assert cards["OP18-106"]["colors"] == ["黃"]
    assert cards["OP18-106"]["colors_en"] == ["Yellow"]
    assert cards["OP18-106"]["cost"] == 7
    assert cards["OP18-106"]["power"] == 7000
    assert cards["OP18-106"]["counter"] == 2000
    assert cards["OP18-106"]["rarity"] == "C"
    assert cards["OP18-106"]["attributes"] == ["斬"]
    assert cards["OP18-106"]["attributes_en"] == ["Slash"]
    assert cards["OP18-106"]["traits"] == ["中將", "海軍"]
    assert cards["OP18-106"]["traits_en"] == ["Vice Admiral", "Navy"]
    assert cards["OP18-106"]["effect"].startswith("【雙重攻擊】")
    assert "This card deals 2 damage." in cards["OP18-106"]["effect_en"]
    assert cards["OP18-106"]["card_sets"] == ["補充包 神之支配【OP-18】"]
    assert cards["OP18-106"]["pack_id"] == "OP-18"
    assert cards["EB05-049"]["name"] == "特大鬼魂"
    assert cards["EB05-049"]["name_en"] == "Special Hollow"
    assert "manual_source" not in cards["EB05-049"]
    assert "suppress_pack_image" not in cards["EB05-049"]
    assert "preview" not in cards["EB05-049"]
    assert cards["EB05-049"]["card_type"] == "Event"
    assert cards["EB05-049"]["colors"] == ["黑"]
    assert cards["EB05-049"]["colors_en"] == ["Black"]
    assert cards["EB05-049"]["cost"] == 1
    assert cards["EB05-049"]["power"] is None
    assert cards["EB05-049"]["counter"] is None
    assert cards["EB05-049"]["rarity"] == "C"
    assert cards["EB05-049"]["traits"] == ["恐怖三桅帆船海賊團"]
    assert cards["EB05-049"]["traits_en"] == ["Thriller Bark Pirates"]
    assert "費用-3" in cards["EB05-049"]["effect"]
    assert "{Thriller Bark Pirates}" in cards["EB05-049"]["effect_en"]
    assert cards["EB05-049"]["card_sets"] == ["特殊補充包 ONE PIECE Heroines Edition【EB-05】"]
    assert cards["EB05-049"]["pack_id"] == "EB-05"
    assert cards["OP18-046"]["name"] == "Mr.0&Miss All星期天"
    assert cards["OP18-046"]["name_en"] == "Mr.0 & Ms. All Sunday"
    assert cards["OP18-046"]["counter"] is None
    assert cards["OP18-046"]["attributes"] == ["特", "知"]
    assert cards["OP18-046"]["life"] is None
    assert cards["OP18-046"]["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-046.png"
    assert cards["EB05-061"]["name"] == "娜美"
    assert cards["EB05-061"]["rarity"] == "SEC"
    assert cards["EB05-061"]["img_url"].endswith("/EB05-061.png?261016")
    assert cards["EB05-061"]["life"] is None
    assert cards["EB05-031"]["traits"] == ["賓什莫克家", "杰爾馬66"]
    assert cards["EB05-031"]["traits_en"] == ["The Vinsmoke Family", "GERMA 66"]
    assert cards["EB05-004"]["img_url"].endswith("/EB05-004.png?261016")
    assert "EB05-004-P1" not in cards["EB05-004"]["img_url"]
    p_nami = cards["EB05-061-P1"]
    assert p_nami["rarity"] == "SEC"
    assert p_nami["name"] == cards["EB05-061"]["name"]
    assert p_nami["effect"] == cards["EB05-061"]["effect"]
    assert p_nami["card_sets"] == cards["EB05-061"]["card_sets"]
    assert p_nami["img_url"].endswith("/EB05-061_p1.png?261016")
    pudding = cards["OP17-109-P1"]
    assert pudding["name"] == "夏洛特・普琳"
    assert pudding["name_en"] == "Charlotte Pudding"
    assert pudding["rarity"] == "SP"
    assert pudding["effect"] == cards["OP17-109"]["effect"]
    assert pudding["card_sets"] == cards["OP17-109"]["card_sets"]
    assert pudding["manual_source"] == "screenshot"
    assert cards["EB05-006-P2"]["rarity"] == "SP"
    assert cards["EB05-006-P2"]["effect"] == cards["EB05-006"]["effect"]
    assert cards["EB05-016-P2"]["rarity"] == "SP"
    assert cards["EB05-016-P2"]["effect"] == cards["EB05-016"]["effect"]
    assert cards["EB05-010-P2"]["rarity"] == "L"
    assert cards["EB05-014-P1"]["rarity"] == "SR"
    assert cards["OP14-033-P1"]["rarity"] == "SR"
    assert cards["OP14-033-P2"]["img_url"] == "images/cardlist/card/OP14-033_p2.png"
    assert "manual_source" not in cards["OP14-033-P1"]
    assert cards["OP18-065"]["counter"] is None
    assert cards["OP18-065"]["attributes"] == ["?"]
    assert cards["OP18-065"]["attributes_en"] == ["?"]
    assert cards["OP18-065"]["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-065.png"
    assert cards["OP18-031"]["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-031.png"
    # Base id stays EB05-016. Official marks the normal print and -P1 as SR.
    # The SP parallel is EB05-016-P2.
    assert cards["EB05-016"]["card_id"] == "EB05-016"
    assert cards["EB05-016"]["name"] == "妮可・羅賓"
    assert cards["EB05-016"]["name_en"] == "Nico Robin"
    assert cards["EB05-016"]["rarity"] == "SR"
    assert cards["EB05-016"]["attributes"] == ["知"]
    assert "manual_source" not in cards["EB05-016"]
    assert "suppress_pack_image" not in cards["EB05-016"]
    assert cards["EB05-016"]["img_url"].endswith("/EB05-016.png?261016")
    assert cards["EB05-016"]["card_sets"] == ["特殊補充包 ONE PIECE Heroines Edition【EB-05】"]
    p1 = cards["EB05-016-P1"]
    assert p1["card_id"] == "EB05-016-P1"
    assert p1["name"] == cards["EB05-016"]["name"]
    assert p1["name_en"] == cards["EB05-016"]["name_en"]
    assert p1["effect"] == cards["EB05-016"]["effect"]
    assert p1["effect_en"] == cards["EB05-016"]["effect_en"]
    assert p1["cost"] == 6 and p1["power"] == 6000 and p1["counter"] == 1000
    assert p1["rarity"] == "SR"
    assert "manual_source" not in p1
    assert "suppress_pack_image" not in p1
    assert "(異圖卡)" not in p1["name"]
    assert list(cards).count("EB05-016") == 1
    assert list(cards).count("EB05-016-P1") == 1
    assert list(cards).count("EB05-046") == 1
    assert list(cards).count("EB05-048") == 1
    assert list(cards).count("OP18-112") == 1
    assert list(cards).count("OP18-016") == 1
    assert list(cards).count("OP18-025") == 1
    assert list(cards).count("OP18-044") == 1
    assert list(cards).count("OP18-069") == 1
    assert list(cards).count("OP18-010") == 1
    assert list(cards).count("OP18-032") == 1
    assert list(cards).count("OP18-052") == 1
    assert list(cards).count("OP18-063") == 1
    assert list(cards).count("OP18-091") == 1
    assert list(cards).count("OP18-111") == 1
    assert list(cards).count("EB05-059") == 1
    assert list(cards).count("EB05-008") == 1
    assert list(cards).count("EB05-040") == 1
    assert list(cards).count("P-160") == 1
    assert list(cards).count("OP18-089") == 1
    assert list(cards).count("OP18-076") == 1
    assert list(cards).count("OP18-106") == 1
    assert list(cards).count("EB05-049") == 1
    overrides = json.loads((ROOT / "index" / "card_effect_overrides.json").read_text(encoding="utf-8"))
    # Screenshot rows that now have a compiled effect keep that card id.
    # Rows still waiting on an effect stay out of the override file.
    for cid in (
        "EB05-046",
        "OP18-016",
        "OP18-025",
        "OP18-044",
        "OP18-069",
        "OP18-010",
        "OP18-032",
        "OP18-052",
        "OP18-063",
        "OP18-091",
        "EB05-059",
        "EB05-008",
        "EB05-040",
        "P-160",
        "OP18-089",
        "OP18-076",
        "EB05-049",
        "EB05-016",
        "EB05-048",
    ):
        assert overrides["cards"][cid]["card_id"] == cid
    for cid in ("OP18-112", "OP18-111", "OP18-106", "EB05-016-P1", "P-162"):
        assert cid not in overrides["cards"]
    assert overrides["cards"]["EB05-016"]["card_id"] == "EB05-016"
    assert overrides["cards"]["EB05-048"]["card_id"] == "EB05-048"
    hog_timings = {a["timing"] for a in overrides["cards"]["EB05-048"]["abilities"]}
    assert hog_timings == {"on_play", "counter_event"}
    cerb = cards["OP18-085"]
    assert cerb["name"] == "塞伯拉斯"
    assert cerb["name_en"] == "Cerberus"
    assert cerb["colors"] == ["黑"]
    assert cerb["colors_en"] == ["Black"]
    assert cerb["cost"] == 1
    assert cerb["power"] is None
    assert cerb["counter"] == 2000
    assert cerb["rarity"] == "UC"
    assert cerb["attributes"] == ["斬"]
    assert cerb["attributes_en"] == ["Slash"]
    assert cerb["traits"] == ["神之騎士團"]
    assert cerb["traits_en"] == ["Holy Knights of God"]
    assert cerb["effect"].startswith("【啟動主要】可以將這張角色卡放回持有者的手牌")
    assert "Saint Shamrock" in cerb["effect_en"]
    assert "[Rush], [Banish] or [Unblockable]" in cerb["effect_en"]
    assert "manual_source" not in cerb
    assert "preview" not in cerb
    assert cerb["life"] is None
    assert cerb["img_url"] == "https://www.onepiece-cardgame.com/images/cardlist/card/OP18-085.png"
    assert "OP18-085" in overrides["cards"]


def test_official_sync_overwrites_screenshot_row_without_duplicates():
    index: dict = {}
    assert apply_manual_cards(index) == 168
    assert apply_manual_cards(index) == 168
    assert list(index).count("EB05-046") == 1
    assert index["EB05-046"]["name"] == "大和"

    official = ParsedCard(
        card_id="EB05-046",
        name="官方大和",
        rarity="SR",
        card_type="Character",
        fields={
            "effect": "官方效果",
            "power": "5000",
            "color": "黑",
            "attribute": "打",
            "type": "和之國",
        },
        card_sets=["Heroines Edition vol.2【EB-05】"],
    )
    merged = merge_index(index, {"EB05-046": official}, "https://example.invalid/cardlist/")
    row = merged["EB05-046"]
    assert row["name"] == "官方大和"
    assert row["effect"] == "官方效果"
    assert "preview" not in row
    assert "manual_source" not in row
    assert not row.get("suppress_pack_image")
    assert list(merged).count("EB05-046") == 1
    assert row_is_official(row) is True

    apply_manual_cards(merged)
    assert merged["EB05-046"]["name"] == "官方大和"
    assert merged["EB05-046"].get("manual_source") is None
    assert list(merged).count("EB05-046") == 1
    # The other screenshot card was not on the official list, so it remains.
    assert merged["OP18-112"]["name"] == "火燒山"
    assert merged["OP18-112"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-112") == 1
    assert merged["OP18-016"]["name"] == "蒙其・D・魯夫"
    assert merged["OP18-016"]["manual_source"] == "screenshot"
    assert "suppress_pack_image" not in merged["OP18-016"]
    assert list(merged).count("OP18-016") == 1
    assert merged["OP18-025"]["name"] == "貢貝"
    assert merged["OP18-025"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-025") == 1
    assert merged["OP18-044"]["name"] == "Mr.賓茲&Miss凱瑟蓮娜"
    assert merged["OP18-044"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-044") == 1
    assert merged["OP18-069"]["name"] == "索德姆&哥摩拉"
    assert merged["OP18-069"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-069") == 1
    assert merged["OP18-010"]["name"] == "多尼多尼・喬巴"
    assert merged["OP18-032"]["name"] == "巴其"
    assert merged["OP18-052"]["name"] == "Mr.5&Miss情人節"
    assert merged["OP18-063"]["name"] == "基威&摩茲"
    assert merged["OP18-085"]["name"] == "塞伯拉斯"
    assert merged["OP18-085"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-085") == 1
    assert merged["OP18-091"]["name"] == "布洛基"
    assert merged["OP18-111"]["name"] == "飛鼠"
    assert merged["EB05-059"]["name"] == "夏洛特・普琳!!"
    assert merged["EB05-008"]["name"] == "魯夫，就是現在"
    assert merged["EB05-040"]["name"] == "你需要我吧？！！♡"
    for cid in (
        "OP18-010",
        "OP18-032",
        "OP18-052",
        "OP18-063",
        "OP18-091",
        "OP18-111",
        "EB05-059",
        "EB05-008",
        "EB05-040",
    ):
        assert merged[cid]["manual_source"] == "screenshot"
        assert list(merged).count(cid) == 1
    assert merged["P-160"]["name"] == "納菲魯塔利・薇薇"
    assert merged["P-160"]["manual_source"] == "screenshot"
    assert list(merged).count("P-160") == 1
    assert merged["OP18-089"]["name"] == "多利"
    assert merged["OP18-089"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-089") == 1
    assert merged["OP18-076"]["name"] == "鯊魚潛水3號"
    assert merged["OP18-076"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-076") == 1
    assert merged["OP18-106"]["name"] == "鬥犬"
    assert merged["OP18-106"]["manual_source"] == "screenshot"
    assert list(merged).count("OP18-106") == 1
    assert merged["EB05-049"]["name"] == "特別鬼魂"
    assert merged["EB05-049"]["manual_source"] == "screenshot"
    assert list(merged).count("EB05-049") == 1
    assert merged["EB05-016"]["rarity"] == "SR"
    assert merged["EB05-016-P1"]["rarity"] == "SP"

    official_robin = {
        "EB05-016": ParsedCard(
            card_id="EB05-016",
            name="官方羅賓",
            rarity="SR",
            card_type="Character",
            fields={"effect": "官方效果", "power": "6000", "color": "綠", "attribute": "知", "type": "草帽一行人"},
            card_sets=["Heroines Edition vol.2【EB-05】"],
        ),
        "EB05-016-P1": ParsedCard(
            card_id="EB05-016-P1",
            name="官方羅賓異畫",
            rarity="SP",
            card_type="Character",
            fields={"effect": "官方異畫效果", "power": "6000", "color": "綠", "attribute": "知", "type": "草帽一行人"},
            card_sets=["Heroines Edition vol.2【EB-05】"],
        ),
    }
    merged = merge_index(merged, official_robin, "https://example.invalid/cardlist/")
    assert merged["EB05-016"]["name"] == "官方羅賓"
    assert merged["EB05-016"]["card_id"] == "EB05-016"
    assert "preview" not in merged["EB05-016"]
    assert "manual_source" not in merged["EB05-016"]
    assert merged["EB05-016-P1"]["name"] == "官方羅賓異畫"
    assert "manual_source" not in merged["EB05-016-P1"]
    apply_manual_cards(merged)
    assert merged["EB05-016"]["name"] == "官方羅賓"
    assert merged["EB05-016-P1"]["name"] == "官方羅賓異畫"
    assert merged["OP18-016"]["manual_source"] == "screenshot"
    assert list(merged).count("EB05-016") == 1
    assert list(merged).count("EB05-016-P1") == 1


def test_limited_sync_keeps_manual_rows():
    assert is_manual_catalog_row({"manual_source": "screenshot", "name": "娜美"}) is True
    assert is_manual_catalog_row({"name": "官方", "effect": "效果"}) is False
    assert is_manual_catalog_row(None) is False


def test_apply_does_not_replace_an_existing_official_card():
    index = {
        "OP18-112": {
            "card_id": "OP18-112",
            "name": "官方火燒山",
            "effect": "官方",
            "card_type": "Character",
        }
    }
    assert apply_manual_cards(index, {"OP18-112": {"name": "火燒山", "manual_source": "screenshot"}}) == 0
    assert index["OP18-112"]["name"] == "官方火燒山"
    assert "manual_source" not in index["OP18-112"]


def test_official_sync_replaces_self_translated_preview_text():
    index = {
        "OP18-004": {
            "card_id": "OP18-004",
            "name": "飛毛腿",
            "name_en": "Karoo",
            "name_ja": "カルー",
            "name_hans": "飞毛腿",
            "effect": "自譯效果",
            "effect_en": "self-translated",
            "effect_ja": "日本語",
            "effect_hans": "简体",
            "text_origin": "self_translated_temporary",
            "preview": True,
            "manual_source": "screenshot",
        }
    }
    official = ParsedCard(
        card_id="OP18-004",
        name="官方飛毛腿",
        card_type="Character",
        fields={"effect": "官方效果", "color": "紅", "type": "動物"},
    )
    merged = merge_index(index, {"OP18-004": official}, "https://example.invalid/cardlist/")
    row = merged["OP18-004"]
    assert row["name"] == "官方飛毛腿"
    assert row["effect"] == "官方效果"
    assert "preview" not in row
    assert "manual_source" not in row
    for key in ("text_origin", "name_ja", "name_hans", "effect_ja", "effect_hans"):
        assert key not in row
    assert (
        apply_manual_cards(
            merged,
            {"OP18-004": {"name": "飛毛腿", "effect": "自譯效果", "manual_source": "screenshot"}},
        )
        == 0
    )
    assert merged["OP18-004"]["name"] == "官方飛毛腿"
    assert "manual_source" not in merged["OP18-004"]
