"""ST-21 to ST-29 cards run in script mode."""

from __future__ import annotations

from harness import (
    act,
    ch,
    keywords,
    match,
    play,
    player,
    power,
    ready,
    take_trigger,
)
from test_script_eb03_a import (
    _activate,
    _counter,
    _drain,
    _inst,
    _ko_by_battle,
    _options,
    _pick,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
SHC = "Straw Hat Crew"
WB = "Whitebeard Pirates"


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _opp_attacks(st, target="leader", attacker="leader"):
    st.turn_seat = 1
    st.player(1).leader_don = max(1, st.player(1).leader_don)
    act(st, 1, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def _opp_effect_ko(st, target, *then):
    """The opponent K.O.s ``target`` with OP15-100; ``then`` answers the replacement prompt."""
    st.turn_seat = 1
    st.player(1).don_active = 5
    play(st, 1, "OP15-100")
    _pick(st, [target, *then])


def test_all_st21_29_ready():
    for set_n, top in ((21, 17), (22, 17), (23, 5), (24, 5), (25, 5), (26, 5), (27, 5), (29, 17)):
        for n in range(1, top + 1):
            assert ready(f"ST{set_n}-{n:03d}"), (set_n, n)
    for cid in ("ST28-001", "ST28-002", "ST28-003", "ST28-004", "ST28-005"):
        assert ready(cid)


# ================================================================ ST-21
def test_st21_001_luffy_leader():
    st = match(player(0, "ST21-001", leader_don=1, don_rested=2, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["a"])
    assert _inst(st, 0, "a").don_attached == 2
    st = match(player(0, "ST21-001", don_rested=2, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    assert not _activate(st, "leader")


def test_st21_002_usopp():
    st = match(player(0, LEADER, characters=[ch("u", "ST21-002", don_attached=2)]), player(1, OPP))
    assert power(st, 0, "u") == 5000
    st.turn_seat = 1
    assert power(st, 0, "u") == 5000


def test_st21_003_sanji():
    st = match(player(0, LEADER, don_active=2, characters=[ch("z", f"V:5:6000:{SHC}")]),
               player(1, OPP, characters=[ch("b", "ST21-007")]))
    play(st, 0, "ST21-003")
    _pick(st, ["z"])
    _attack(st, "z")
    from harness import catalog, legal_actions

    assert not [a for a in legal_actions(st, 1, catalog) if a["type"] == "block" and a.get("blocker_iid") == "b"]


def test_st21_004_bonney():
    st = match(player(0, LEADER, characters=[ch("b", "ST21-004", don_attached=2, rested=True)]), player(1, OPP))
    hand0 = len(st.player(0).hand)
    _ko_by_battle(st, "b")
    _drain(st)
    assert len(st.player(0).hand) == hand0 + 1


def test_st21_005_vanilla():
    for cid in ("ST21-005", "ST21-006", "ST21-008", "ST21-013"):
        assert ready(cid)


def test_st21_006_vanilla():
    assert ready("ST21-006")


def test_st21_007_sentomaru():
    st = match(player(0, LEADER, characters=[ch("s", "ST21-007")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s")


def test_st21_008_vanilla():
    assert ready("ST21-008")


def test_st21_009_nami():
    st = match(player(0, LEADER, don_rested=2, characters=[ch("n", "ST21-009"), ch("a", f"V:1:1000:{SHC}"), ch("b", "V:1:1000")]),
               player(1, OPP))
    assert _activate(st, "n")
    _to_choice(st)
    assert "b" not in _options(st)
    _pick(st, ["a"])
    assert _inst(st, 0, "a").don_attached == 2


def test_st21_010_robin():
    st = match(player(0, LEADER, characters=[ch("r", "ST21-010", don_attached=2)]),
               player(1, OPP, characters=[ch("x", "V:1:4000"), ch("y", "V:1:5000")]))
    _attack(st, "r")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_st21_011_franky():
    st = match(player(0, LEADER, characters=[ch("f", "ST21-011", don_attached=2), ch("a", f"V:1:4000:{SHC}"), ch("b", f"V:1:5000:{SHC}")]),
               player(1, OPP), turn_seat=1)
    assert power(st, 0, "a") == 5000 and power(st, 0, "b") == 5000


def test_st21_012_brook():
    st = match(player(0, LEADER, don_rested=2, characters=[ch("b", "ST21-012")]), player(1, OPP))
    _attack(st, "b")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 2


def test_st21_013_vanilla():
    assert ready("ST21-013")


def test_st21_014_luffy():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("l", "ST21-014")]), player(1, OPP))
    assert "rush" in keywords(st, 0, "l")
    _attack(st, "l")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_st21_015_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "ST21-015", don_attached=2, summoning_sick=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "z")
    st = match(player(0, LEADER, hand=["V:3:6000", "V:3:7000", "ST21-015"], characters=[ch("z", "ST21-015", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "z")
    _to_choice(st)
    assert "hand:1:V:3:7000" not in _options(st) and "hand:2:ST21-015" not in _options(st)
    _pick(st, ["hand:0:V:3:6000"])
    assert "V:3:6000" in [c.card_id for c in st.player(0).characters]


def test_st21_016_dawn_whip():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("b", "ST21-007")]))
    play(st, 0, "ST21-016")
    _pick(st, ["leader", "b"])
    assert power(st, 0, "leader") == 6000
    st.player(0).characters.append(ch("a", "V:1:5000"))
    _attack(st, "a")
    from harness import catalog, legal_actions

    assert not [a for a in legal_actions(st, 1, catalog) if a["type"] == "block" and a.get("blocker_iid") == "b"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:1:4000")]))
    take_trigger(st, 0, "ST21-016")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st21_017_mole_pistol():
    st = match(player(0, LEADER, don_active=4, characters=[ch("a", "V:1:6000")]),
               player(1, OPP, characters=[ch("x", "V:1:9000"), ch("y", "V:1:2000")]))
    play(st, 0, "ST21-017")
    _pick(st, ["x", "y"])
    assert power(st, 1, "x") == 4000 and [c.iid for c in st.player(1).characters] == ["x"]
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("y", "V:1:2000")]))
    play(st, 0, "ST21-017")
    _pick(st, ["y"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


# ================================================================ ST-22
def test_st22_001_ace_newgate_leader():
    st = match(player(0, "ST22-001", hand=[f"V:1:1000:{WB}", "V:2:2000"], deck=["V:3:3000"] * 10), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    assert _options(st) == [f"hand:0:V:1:1000:{WB}"]
    _pick(st, [f"hand:0:V:1:1000:{WB}"])
    assert st.player(0).deck[0] == f"V:1:1000:{WB}" and st.player(0).hand == ["V:2:2000", "V:3:3000"]


def test_st22_002_izo():
    deck = [f"V:2:2000:{WB}:Izo", f"V:3:3000:{WB}", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST22-002")
    _drain(st)
    _search_pick(st, [f"V:3:3000:{WB}"])
    assert f"V:3:3000:{WB}" in st.player(0).hand and f"V:2:2000:{WB}:Izo" not in st.player(0).hand
    st = match(player(0, LEADER, hand=["V:5:5000"], deck=["V:1:1000"] * 5, characters=[ch("i", "ST22-002")]), player(1, OPP))
    _opp_attacks(st)
    _pick(st, ["i", "hand:0:V:5:5000"])
    assert not st.player(0).characters and st.player(0).deck[-1] == "V:5:5000" and st.player(0).hand == ["V:1:1000"]


def test_st22_003_newgate():
    st = match(player(0, LEADER, don_active=9, deck=[f"V:1:1000:{WB}"] + ["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "ST22-003")
    _drain(st)
    assert len(st.player(0).hand) == 2
    assert "double_attack" in keywords(st, 0, st.player(0).characters[0].iid)
    st = match(player(0, LEADER, don_active=9, deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "ST22-003")
    _drain(st)
    assert not st.player(0).hand


def test_st22_004_vanilla():
    for cid in ("ST22-004", "ST22-008", "ST22-010", "ST22-013", "ST22-014"):
        assert ready(cid)


def test_st22_005_oden():
    # OP15-100 K.O.s cost 6 or less: lower Oden to 6 for the test.
    st = match(player(0, LEADER, hand=["V:1:1000", "V:2:2000"], characters=[ch("o", "ST22-005", cost_mod=-1)]), player(1, OPP))
    _opp_effect_ko(st, "o", "o")
    _drain(st)
    assert any(c.iid == "o" for c in st.player(0).characters) and len(st.player(0).trash) >= 2
    st = match(player(0, LEADER, don_active=3, characters=[ch("o", "ST22-005", rested=True), ch("a", "V:1:1000")]), player(1, OPP))
    assert _activate(st, "o")
    _pick(st, ["a"])
    assert not _inst(st, 0, "o").rested and "V:1:1000" in st.player(0).hand and st.player(0).don_active == 0


def test_st22_006_jozu():
    st = match(player(0, LEADER, don_active=7, hand=[], deck=[f"V:1:1000:{WB}", "V:2:2000", "V:3:3000"]), player(1, OPP))
    play(st, 0, "ST22-006")
    _pick(st, ["hand:0:V:2:2000"])
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1


def test_st22_007_squard():
    st = match(player(0, LEADER, don_rested=1, deck=[f"V:1:1000:{WB}"] * 3, characters=[ch("s", "ST22-007")]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_st22_008_vanilla():
    assert ready("ST22-008")


def test_st22_009_vista():
    st = match(player(0, LEADER, characters=[ch("v", "ST22-009")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "v")


def test_st22_010_vanilla():
    assert ready("ST22-010")


def test_st22_011_whitey_bay():
    hand = [f"V:1:1000:{WB}", f"V:2:2000:{WB}"]
    st = match(player(0, f"VL:5000:{WB}", don_active=1, hand=hand), player(1, OPP))
    play(st, 0, "ST22-011")
    _pick(st, [f"hand:0:V:1:1000:{WB}", f"hand:1:V:2:2000:{WB}"])
    assert power(st, 0, "leader") == 7000


def test_st22_012_marco():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("m", "ST22-012")]), player(1, OPP))
    _opp_effect_ko(st, "m", "m", "hand:0:V:1:1000")
    _drain(st)
    assert any(c.iid == "m" for c in st.player(0).characters)
    st = match(player(0, LEADER, deck=[f"V:1:1000:{WB}"] * 3, characters=[ch("m", "ST22-012")]), player(1, OPP))
    _attack(st, "m")
    _drain(st)
    st.turn_seat = 1
    assert power(st, 0, "m") == 6000


def test_st22_013_vanilla():
    assert ready("ST22-013")


def test_st22_014_vanilla():
    assert ready("ST22-014")


def test_st22_015_i_am_whitebeard():
    st = match(player(0, f"VL:5000:{WB}", don_active=8, hand=[f"V:9:10000:{WB}:Edward.Newgate"]), player(1, OPP))
    play(st, 0, "ST22-015")
    _pick(st, [f"hand:0:V:9:10000:{WB}:Edward.Newgate", "life:top"])
    _drain(st)
    assert st.player(0).characters and len(st.player(0).life) == 3 and power(st, 0, "leader") == 7000


def test_st22_016_take_that_back():
    st = match(player(0, LEADER, don_active=1, hand=["ST22-016"], deck=[f"V:1:1000:{WB}"] * 3), player(1, OPP), turn_seat=1)
    _counter(st, "ST22-016")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER), player(1, OPP))
    hand0 = len(st.player(0).hand)
    take_trigger(st, 0, "ST22-016")
    _drain(st)
    assert len(st.player(0).hand) == hand0 + 1


def test_st22_017_fire_fist():
    st = match(player(0, LEADER, don_active=5, hand=[f"V:1:1000:{WB}", f"V:2:2000:{WB}"]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST22-017")
    _pick(st, [f"hand:0:V:1:1000:{WB}", f"hand:1:V:2:2000:{WB}", "x"])
    assert not st.player(1).characters and st.player(1).deck[-1] == "V:5:5000"
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "ST22-017")
    _pick(st, ["x"])
    assert "V:3:3000" in st.player(1).hand


# ================================================================ ST-23
def test_st23_001_uta():
    from battle.engine import effective_play_cost

    st = match(player(0, LEADER, hand=["ST23-001"], characters=[ch("a", "V:5:10000")]), player(1, OPP))
    assert effective_play_cost(st, 0, "ST23-001", catalog_fn()) == 2


def catalog_fn():
    from harness import catalog

    return catalog


def test_st23_002_shanks():
    from battle.engine import effective_play_cost

    st = match(player(0, "VL:5000::Uta", hand=["ST23-002"], don_active=9), player(1, OPP, characters=[ch("x", "V:5:8000")]))
    assert effective_play_cost(st, 0, "ST23-002", catalog_fn()) == 6
    play(st, 0, "ST23-002")
    _drain(st)
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000


def test_st23_003_beckman():
    st = match(player(0, "VL:5000:Red-Haired Pirates", don_active=4, hand=["V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:1:4000"), ch("y", "V:1:5000")]))
    play(st, 0, "ST23-003")
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_st23_004_luffy():
    st = match(player(0, LEADER, don_active=1, characters=[ch("l", "ST23-004")]), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    assert _activate(st, "l")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 4000 and _inst(st, 0, "l").rested and st.player(0).don_active == 0


def test_st23_005_yasopp():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("y", "ST23-005")]), player(1, OPP))
    assert _activate(st, "y")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


# ================================================================ ST-24
def test_st24_001_bege():
    st = match(player(0, LEADER, don_active=2, don_rested=5, hand=["V:1:1000"], deck=["V:2:2000"] * 4), player(1, OPP))
    play(st, 0, "ST24-001")
    _pick(st, ["hand:0:V:1:1000"])
    assert st.player(0).hand == ["V:2:2000"]


def test_st24_002_kid_killer():
    deck = ["V:2:2000:Supernovas", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=2, deck=deck), player(1, OPP))
    play(st, 0, "ST24-002")
    _search_pick(st, ["V:2:2000:Supernovas"])
    assert "V:2:2000:Supernovas" in st.player(0).hand
    st = match(player(0, LEADER, don_rested=1, characters=[ch("k", "ST24-002")]), player(1, OPP))
    _opp_attacks(st)
    _pick(st, ["k"])
    assert not st.player(0).characters and st.player(0).don_active == 1


def test_st24_003_hawkins():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("h", "ST24-003")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active >= 1


def test_st24_004_law_bepo():
    st = match(player(0, LEADER, don_active=10), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:5:5000", rested=True)]))
    play(st, 0, "ST24-004")
    _pick(st, ["x", "x"])
    _drain(st)
    assert _inst(st, 1, "x").rested
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000


def test_st24_005_drake():
    st = match(player(0, "VL:5000:Supernovas", don_active=5, don_rested=0), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST24-005")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active >= 1


# ================================================================ ST-25
def test_st25_001_alvida():
    st = match(player(0, "VL:5000::Buggy", don_active=4, hand=["V:1:1000"] * 2, deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "ST25-001")
    _drain(st)
    assert len(st.player(0).hand) == 3 and len(st.player(0).trash) == 2
    st = match(player(0, LEADER, characters=[ch("a", "ST25-001"), ch("b", "V:5:5000"), ch("c", "V:6:6000")]), player(1, OPP))
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog_fn()) == 5


def test_st25_002_cabaji():
    st = match(player(0, LEADER, characters=[ch("c", "ST25-002"), ch("a", "V:5:5000"), ch("b", "V:6:6000")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")
    st.turn_seat = 1
    assert power(st, 0, "c") == 6000
    st = match(player(0, LEADER, characters=[ch("c", "ST25-002"), ch("a", "V:5:5000")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "c")


def test_st25_003_crocodile_mihawk():
    st = match(player(0, LEADER, don_active=8, hand=["V:4:4000:Cross Guild"], deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "ST25-003")
    _pick(st, ["hand:1:V:1:1000", "hand:0:V:4:4000:Cross Guild"])
    assert "V:4:4000:Cross Guild" in [c.card_id for c in st.player(0).characters]
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("c", "ST25-003"), ch("g", "V:2:2000:Cross Guild")]), player(1, OPP))
    _opp_effect_ko(st, "g", "g", "hand:0:V:1:1000")
    _drain(st)
    assert any(c.iid == "g" for c in st.player(0).characters) and "V:1:1000" in st.player(0).trash


def test_st25_004_buggy():
    st = match(player(0, "VL:5000::Buggy", hand=["V:1:1000", "V:6:6000:Cross Guild"], characters=[ch("b", "ST25-004")]), player(1, OPP))
    assert _activate(st, "b")
    _pick(st, ["hand:0:V:1:1000", "b", "hand:0:V:6:6000:Cross Guild"])
    assert [c.card_id for c in st.player(0).characters] == ["V:6:6000:Cross Guild"]


def test_st25_005_mohji():
    st = match(player(0, "VL:5000::Buggy", hand=["V:1:1000"], characters=[ch("m", "ST25-005", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "m")
    _drain(st)
    assert len(st.player(0).hand) == 2


# ================================================================ ST-26
def test_st26_001_soba_mask():
    from battle.engine import effective_play_cost

    st = match(player(0, LEADER, don_active=2, hand=["ST26-001"], characters=[ch("s", "V:4:7000::Sanji"), ch("g", "V:4:5000::San-Gorou")]),
               player(1, OPP))
    assert effective_play_cost(st, 0, "ST26-001", catalog_fn()) == 2
    play(st, 0, "ST26-001")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST26-001"]
    assert "V:4:7000::Sanji" in st.player(0).hand and "V:4:5000::San-Gorou" in st.player(0).hand
    st = match(player(0, LEADER, hand=["ST26-001"], characters=[ch("s", "V:4:6000::Sanji")]), player(1, OPP))
    assert effective_play_cost(st, 0, "ST26-001", catalog_fn()) == 7


def test_st26_002_chopper():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, don_active=2, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "ST26-002")
    _to_choice(st)
    _pick(st, ["don", "don", "x"])
    _drain(st)
    assert _inst(st, 1, "x").rested or st.player(1).don_rested >= 1


def test_st26_003_robin():
    st = match(player(0, LEADER, don_active=5), player(1, OPP))
    play(st, 0, "ST26-003")
    _pick(st, ["don", "don"])
    _drain(st)
    assert st.player(0).don_active == 5 - 3 - 2 + 1


def test_st26_004_franky():
    st = match(player(0, LEADER, don_active=10), player(1, OPP, characters=[ch("x", "V:1:5000"), ch("y", "V:1:5000")]))
    play(st, 0, "ST26-004")
    _pick(st, ["don", "don", "x", "y"])
    _drain(st)
    assert power(st, 1, "x") == 3000 and power(st, 1, "y") == 3000


def test_st26_005_luffy():
    st = match(player(0, f"VL:5000:{SHC}", don_active=8), player(1, OPP, don_active=5))
    play(st, 0, "ST26-005")
    _pick(st, ["don", "don"])
    _drain(st)
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000
    st = match(player(0, f"VL:5000:{SHC}", don_active=8), player(1, OPP, don_active=4))
    play(st, 0, "ST26-005")
    _pick(st, ["don", "don"])
    _drain(st)
    assert power(st, 0, "leader") == 5000


# ================================================================ ST-27
def test_st27_001_pizarro():
    st = match(player(0, "VL:5000:Blackbeard Pirates", characters=[ch("p", "ST27-001")]), player(1, OPP))
    st.player(0).stages.append(ch("f", "OP09-099"))
    assert _activate(st, "p")
    _pick(st, ["f"])
    assert power(st, 0, "p") == 5000 and st.player(0).stages[0].rested
    st = match(player(0, LEADER, characters=[ch("p", "ST27-001", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "p")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_st27_002_devon():
    st = match(player(0, "VL:5000:Blackbeard Pirates", characters=[ch("d", "ST27-002")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "d")
    _pick(st, ["d", "x"])
    from battle.engine import effective_character_cost

    assert not st.player(0).characters and effective_character_cost(st, 1, _inst(st, 1, "x"), catalog_fn()) == 2


def test_st27_003_kuzan():
    st = match(player(0, LEADER, trash=["V:5:5000:Blackbeard Pirates"], characters=[ch("k", "ST27-003", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "k")
    _ko_by_battle(st, "k")
    _pick(st, ["trash:0:V:5:5000:Blackbeard Pirates"])
    _drain(st)
    played = [c for c in st.player(0).characters if c.card_id == "V:5:5000:Blackbeard Pirates"]
    assert played and played[0].rested


def test_st27_004_wolf():
    st = match(player(0, "VL:5000:Blackbeard Pirates", trash=["V:1:1000"] * 8, characters=[ch("w", "ST27-004")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "w")
    st = match(player(0, LEADER, don_active=4, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "ST27-004")
    _drain(st)
    assert "V:1:1000" in st.player(0).trash


def test_st27_005_teach():
    st = match(player(0, LEADER, characters=[ch("t", "ST27-005"), ch("a", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "t")
    _pick(st, ["a"])
    assert [c.iid for c in st.player(0).characters] == ["t"] and _inst(st, 0, "t").rested


# ================================================================ ST-28
def test_st28_001_ashura():
    st = match(player(0, "VL:5000:Land of Wano", don_active=3), player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST28-001")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, "VL:5000:Land of Wano", don_active=3), player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST28-001")
    _drain(st)
    assert st.player(1).characters


def test_st28_002_izo():
    st = match(player(0, "VL:5000:Land of Wano", don_active=2, characters=[ch("i", "ST28-002", don_attached=2)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "i")
    play(st, 0, "ST28-002")
    _drain(st)
    assert "banish" in st.player(0).leader_turn_keywords


def test_st28_003_kinemon():
    st = match(player(0, "VL:5000:Land of Wano"), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "ST28-003")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST28-003"]


def test_st28_004_momonosuke_leader_aura():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("m", "ST28-004")]), player(1, OPP))
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("m", "ST28-004")]), player(1, OPP))
    assert power(st, 0, "leader") == 5000


def test_st28_004_momonosuke_given_don_to_cost_area():
    st = match(player(0, LEADER, leader_don=1, don_given=2, characters=[ch("m", "ST28-004", don_attached=1, summoning_sick=True)]),
               player(1, OPP))
    assert _activate(st, "m")
    _to_choice(st)
    assert sorted(_options(st)) == ["don:char:m", "don:leader"]
    _pick(st, ["don:leader"])
    p = st.player(0)
    # Both given DON!! go to the cost area rested (not the DON!! deck); Rush and +1000 this turn.
    assert p.don_rested == 2 and p.leader_don == 0 and _inst(st, 0, "m").don_attached == 0
    assert "rush" in keywords(st, 0, "m") and power(st, 0, "m") == 8000
    assert not _activate(st, "m")  # Once Per Turn


def test_st28_004_momonosuke_needs_two_given_don():
    st = match(player(0, LEADER, leader_don=1, don_given=1, characters=[ch("m", "ST28-004", summoning_sick=True)]), player(1, OPP))
    _activate(st, "m")
    _drain(st)
    assert st.player(0).leader_don == 1 and "rush" not in keywords(st, 0, "m") and power(st, 0, "m") == 7000


def test_st28_005_yamato():
    st = match(player(0, LEADER, characters=[ch("y", "ST28-005", don_attached=2)]), player(1, OPP))
    assert power(st, 0, "y") == 2000 + 3000
    deck = ["V:2:2000:Land of Wano", "V:1:1000:Land of Wano", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST28-005")
    _drain(st)
    from test_script_eb03_a import _search_options

    assert "V:1:1000:Land of Wano" not in _search_options(st)
    _search_pick(st, ["V:2:2000:Land of Wano"])
    assert "V:2:2000:Land of Wano" in st.player(0).hand


# ================================================================ ST-29
def test_st29_001_luffy_leader():
    st = match(player(0, "ST29-001", life=["V:1:1000"] * 2, hand=["V:5:5000"], deck=["V:1:1000"] * 4), player(1, OPP))
    _attack(st, "leader")
    _pick(st, ["hand:0:V:5:5000"])
    assert "V:5:5000" in st.player(0).trash


def test_st29_002_usopp():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    play(st, 0, "ST29-002")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_st29_003_kaku():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("k", "ST29-003")]), player(1, OPP, life=["V:1:1000"] * 3))
    assert power(st, 0, "k") == 6000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "ST29-003")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st29_004_sanji():
    deck = [f"V:2:2000:{SHC}", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=4, deck=deck), player(1, OPP))
    play(st, 0, "ST29-004")
    _search_pick(st, [f"V:2:2000:{SHC}"])
    assert f"V:2:2000:{SHC}" in st.player(0).hand
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "ST29-004")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST29-004"]


def test_st29_005_jinbe():
    st = match(player(0, "ST29-001"), player(1, OPP))
    take_trigger(st, 0, "ST29-005")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST29-005"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST29-005")
    _drain(st)
    assert not st.player(0).characters


def test_st29_006_vanilla():
    assert ready("ST29-006") and ready("ST29-010")


def test_st29_007_chopper():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, hand=["V:9:9000"], characters=[ch("c", "ST29-007", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "c")
    _pick(st, ["life:top", "hand:0:V:9:9000"])
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000"
    st = match(player(0, LEADER, characters=[ch("l", "V:4:5000::Monkey.D.Luffy")]), player(1, OPP))
    take_trigger(st, 0, "ST29-007")
    _pick(st, ["l"])
    st.turn_seat = 1
    assert power(st, 0, "l") == 7000


def test_st29_008_nami():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("n", "ST29-008"), ch("e", "V:3:3000:Egghead")]), player(1, OPP))
    _opp_effect_ko(st, "e", "e")
    _drain(st)
    assert any(c.iid == "e" for c in st.player(0).characters) and st.player(0).life_face[0]


def test_st29_009_robin():
    st = match(player(0, "ST29-001"), player(1, OPP))
    take_trigger(st, 0, "ST29-009")
    _drain(st)
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_st29_010_vanilla():
    assert ready("ST29-010")


def test_st29_011_brook():
    st = match(player(0, LEADER, characters=[ch("b", "ST29-011")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_st29_012_luffy():
    st = match(player(0, "ST29-001", don_rested=1, characters=[ch("l", "ST29-012")]), player(1, OPP))
    assert _activate(st, "l")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST29-012")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST29-012"]


def test_st29_013_lucci():
    st = match(player(0, LEADER, life=["V:1:1000"] * 1), player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:4:4000"), ch("y", "V:3:3000")]))
    take_trigger(st, 0, "ST29-013")
    _to_choice(st)
    assert "x" not in _options(st)
    _pick(st, ["y"])
    assert [c.iid for c in st.player(1).characters] == ["x"]


def test_st29_014_zoro():
    st = match(player(0, LEADER, don_rested=1, hand=["V:1:1000", "ST29-012"], deck=["V:2:2000"] * 3, characters=[ch("z", "ST29-014")]),
               player(1, OPP))
    assert "rush_character" in keywords(st, 0, "z")
    assert _activate(st, "z")
    _to_choice(st)
    assert "hand:0:V:1:1000" not in _options(st)
    _pick(st, ["hand:1:ST29-012", "leader"])
    assert "V:2:2000" in st.player(0).hand and st.player(0).leader_don == 1


def test_st29_015_raw_heat_strike():
    st = match(player(0, LEADER, don_active=1, life=["V:1:1000"], hand=["ST29-015"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST29-015")
    _pick(st, ["leader", "leader"])
    assert power(st, 0, "leader") == 7000 and power(st, 1, "leader") == 3000


def test_st29_016_kizaru():
    st = match(player(0, "ST29-001", don_active=1), player(1, OPP))
    play(st, 0, "ST29-016")
    _drain(st)
    assert "blockerless" in st.player(0).leader_turn_keywords
    st = match(player(0, LEADER, don_active=1), player(1, OPP))
    play(st, 0, "ST29-016")
    _drain(st)
    assert "blockerless" not in st.player(0).leader_turn_keywords
    st = match(player(0, LEADER, don_active=1, hand=["ST29-016"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST29-016")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_st29_017_iai():
    st = match(player(0, LEADER, don_active=2, life=["V:1:1000"] * 2, hand=["ST29-017"]), player(1, OPP, characters=[ch("x", "V:3:3000")]),
               turn_seat=1)
    _counter(st, "ST29-017")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 9000 and not st.player(1).characters
    st = match(player(0, LEADER, hand=["V:5:5000"], deck=["V:1:1000"] * 4), player(1, OPP))
    take_trigger(st, 0, "ST29-017")
    _pick(st, ["hand:0:V:5:5000"])
    assert "V:5:5000" in st.player(0).trash

