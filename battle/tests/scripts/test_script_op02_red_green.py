"""OP-02 red and green cards (leaders 001, 002, 025, 026; OP02-003 to OP02-048) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    keywords,
    legal_actions,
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
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
WB = "Whitebeard Pirates"
WB_L = f"VL:5000:{WB}"
WANO = "Land of Wano"
NEWGATE_L = "OP02-001"
GARP_L = "OP02-002"
KINEMON = "OP02-025"
SANJI_L = "OP02-026"
DECK = ["V:1:5000"] * 20


def test_all_op02_red_green_ready():
    for n in range(1, 49):
        assert ready(f"OP02-{n:03d}"), n


def _cost(st, seat, iid):
    from battle.engine import effective_character_cost

    return effective_character_cost(st, seat, _inst(st, seat, iid), catalog)


# ---------------------------------------------------------------- leaders
def test_op02_001_newgate_leader():
    st = match(player(0, NEWGATE_L, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"] and st.player(0).life == ["V:2:2000"]
    st = match(player(0, NEWGATE_L, life=[]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.status == "playing"


def test_op02_002_garp_leader():
    st = match(player(0, GARP_L, don_active=2, characters=[ch("a", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:7:5000"), ch("y", "V:8:5000")]))
    act(st, 0, {"type": "attach_don", "target_iid": "a"})
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 6
    act(st, 0, {"type": "attach_don", "target_iid": "leader"})
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 5


def test_op02_002_garp_leader_effect_given_don():
    st = match(player(0, GARP_L, don_rested=1, characters=[ch("h", "OP03-009")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "h")
    _pick(st, ["h", "x"])
    assert _cost(st, 1, "x") == 4


def test_op02_025_kinemon_leader():
    st = match(player(0, KINEMON, don_active=5, hand=["V:2:2000", f"V:3:3000:{WANO}", f"V:3:4000:{WANO}"]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    play(st, 0, "V:2:2000")
    assert st.player(0).don_active == 3
    play(st, 0, f"V:3:3000:{WANO}")
    assert st.player(0).don_active == 1
    assert not _activate(st, "leader")
    st = match(player(0, KINEMON, characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000")]), player(1, OPP))
    assert not _activate(st, "leader")


def test_op02_026_sanji_leader():
    st = match(player(0, SANJI_L, don_active=3, don_rested=2, hand=["OP02-028", "OP02-033"]), player(1, OPP))
    play(st, 0, "OP02-028")
    _drain(st)
    assert st.player(0).don_active == 2
    play(st, 0, "OP02-033")
    _drain(st)
    assert st.player(0).don_active == 0
    st = match(player(0, SANJI_L, don_active=3, don_rested=2, hand=["OP02-028"],
                      characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000"), ch("c", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP02-028")
    _drain(st)
    assert st.player(0).don_active == 0
    st = match(player(0, SANJI_L, don_active=4, don_rested=2, hand=["OP02-037"]), player(1, OPP))
    play(st, 0, "OP02-037")
    _drain(st)
    assert st.player(0).don_active == 1


# ---------------------------------------------------------------- red
def test_op02_003_vanilla():
    assert ready("OP02-003") and ready("OP02-006") and ready("OP02-007") and ready("OP02-020")


def test_op02_004_newgate():
    st = match(player(0, LEADER, don_active=9, life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "OP02-004")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    from battle.effects import apply_ops

    apply_ops(st, 0, [{"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}], catalog)
    assert len(st.player(0).life) == 2
    st = match(player(0, LEADER, characters=[ch("n", "OP02-004", don_attached=2)]), player(1, OPP, characters=[ch("x", "V:1:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "n", "target_iid": "leader"})
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op02_005_dadan():
    st = match(player(0, LEADER, don_active=2, deck=["OP02-010", "OP02-011", "OP02-016", "OP02-003", "OP02-006"] + DECK), player(1, OPP))
    play(st, 0, "OP02-005")
    assert _search_options(st) == ["OP02-010", "OP02-016"]
    _search_pick(st, ["OP02-016"])
    assert st.player(0).hand == ["OP02-016"]


def test_op02_006_vanilla():
    assert ready("OP02-006")


def test_op02_007_vanilla():
    assert ready("OP02-007")


def test_op02_008_jozu():
    st = match(player(0, WB_L, life=["V:1:1000"] * 2, characters=[ch("j", "OP02-008", don_attached=1, summoning_sick=True)]), player(1, OPP))
    assert can_attack(st, 0, "j")
    st = match(player(0, WB_L, life=["V:1:1000"] * 3, characters=[ch("j", "OP02-008", don_attached=1, summoning_sick=True)]), player(1, OPP))
    assert not can_attack(st, 0, "j")


def test_op02_009_squard():
    st = match(player(0, f"VL:5000:{WB}", don_active=3, life=["V:1:1000", "V:2:2000"]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP02-009")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 1000 and st.player(0).hand == ["V:1:1000"]
    st = match(player(0, LEADER, don_active=3, life=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP02-009")
    _drain(st)
    assert st.player(0).hand == []


def test_op02_010_dogura():
    st = match(player(0, NEWGATE_L, hand=["OP02-010", "OP02-016", "OP02-011"], characters=[ch("d", "OP02-010")]), player(1, OPP))
    assert _activate(st, "d")
    _to_choice(st)
    assert all("OP02-011" not in o for o in _options(st))
    _pick(st, [o for o in _options(st) if "OP02-016" in o])
    assert "OP02-016" in [c.card_id for c in st.player(0).characters]


def test_op02_011_vista():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:1:3000")]))
    play(st, 0, "OP02-011")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op02_012_blocker():
    st = match(player(0, LEADER, characters=[ch("b", "OP02-012")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_op02_013_ace():
    st = match(player(0, WB_L, don_active=7), player(1, OPP, characters=[ch("x", "V:3:5000"), ch("y", "V:3:5000")]))
    play(st, 0, "OP02-013")
    _pick(st, ["x", "y"])
    assert power(st, 1, "x") == 2000 and power(st, 1, "y") == 2000
    assert can_attack(st, 0, st.player(0).characters[0].iid)
    st = match(player(0, LEADER, don_active=7), player(1, OPP))
    play(st, 0, "OP02-013")
    _drain(st)
    assert not can_attack(st, 0, st.player(0).characters[0].iid)


def test_op02_014_whitey_bay():
    st = match(player(0, LEADER, characters=[ch("w", "OP02-014", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    targets = {a["target_iid"] for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a["attacker_iid"] == "w"}
    assert "x" in targets
    st = match(player(0, LEADER, characters=[ch("w", "OP02-014")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    targets = {a["target_iid"] for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a["attacker_iid"] == "w"}
    assert "x" not in targets


def test_op02_015_makino():
    st = match(player(0, NEWGATE_L, characters=[ch("m", "OP02-015"), ch("d", "OP02-010"), ch("v", "OP02-011")]), player(1, OPP))
    assert _activate(st, "m")
    _to_choice(st)
    assert "v" not in _options(st)
    _pick(st, ["d"])
    assert power(st, 0, "d") == 5000


def test_op02_016_magura():
    st = match(player(0, NEWGATE_L, don_active=1, characters=[ch("d", "OP02-010")]), player(1, OPP))
    play(st, 0, "OP02-016")
    _pick(st, ["d"])
    assert power(st, 0, "d") == 5000


def test_op02_017_deuce():
    st = match(player(0, LEADER, characters=[ch("d", "OP02-017", don_attached=2)]), player(1, OPP, characters=[ch("x", "V:1:2000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "leader"})
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op02_018_marco():
    st = match(player(0, LEADER, hand=[f"V:1:1000:{WB}"], life=["V:1:1000"] * 2, characters=[ch("m", "OP02-018", rested=True)]),
               player(1, OPP))
    assert "blocker" in keywords(st, 0, "m")
    _ko_by_battle(st, "m")
    _drain(st)
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP02-018"] and p.characters[0].rested
    st = match(player(0, LEADER, hand=[f"V:1:1000:{WB}"], life=["V:1:1000"] * 3, characters=[ch("m", "OP02-018", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "m")
    _drain(st)
    assert not st.player(0).characters


def test_op02_019_rakuyo():
    st = match(player(0, LEADER, characters=[ch("r", "OP02-019", don_attached=1), ch("a", f"V:1:1000:{WB}"), ch("b", f"V:1:1000:{WB} Allies"),
                                            ch("c", "V:1:1000")]), player(1, OPP))
    assert power(st, 0, "a") == 2000 and power(st, 0, "b") == 2000 and power(st, 0, "c") == 1000 and power(st, 0, "r") == 6000


def test_op02_020_vanilla():
    assert ready("OP02-020")


def test_op02_021_seaquake():
    st = match(player(0, WB_L, don_active=1), player(1, OPP, characters=[ch("x", "V:1:3000")]))
    play(st, 0, "OP02-021")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP02-021")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 3000  # 5000 + 1000 given DON!! − 3000


def test_op02_022_whitebeard_pirates():
    st = match(player(0, LEADER, don_active=1, deck=["OP02-021", f"V:1:1000:{WB} Allies"] + DECK), player(1, OPP))
    play(st, 0, "OP02-022")
    assert _search_options(st) == [f"V:1:1000:{WB} Allies"]
    _search_pick(st)
    assert st.player(0).hand == [f"V:1:1000:{WB} Allies"]


def test_op02_023_fool():
    st = match(player(0, LEADER, don_active=1, life=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP02-023")
    _drain(st)
    assert st.player(0).cannot_take_life
    st = match(player(0, LEADER, don_active=1, life=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP02-023")
    _drain(st)
    assert not st.player(0).cannot_take_life
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP02-023")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op02_024_moby_dick():
    st = match(player(0, NEWGATE_L, life=["V:1:1000"], characters=[ch("n", "OP02-004"), ch("a", f"V:1:1000:{WB}"), ch("c", "V:1:1000")]),
               player(1, OPP))
    st.player(0).stages.append(ch("s", "OP02-024"))
    assert power(st, 0, "leader") == 8000 and power(st, 0, "n") == 12000 and power(st, 0, "a") == 3000 and power(st, 0, "c") == 1000
    st.player(0).life.append("V:1:1000")
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP02-024")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP02-024"]


# ---------------------------------------------------------------- green
def test_op02_027_inuarashi():
    st = match(player(0, LEADER, don_rested=2, characters=[ch("i", "OP02-027")]), player(1, OPP, don_active=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["i"])
    assert st.player(0).characters
    st = match(player(0, LEADER, don_rested=1, don_active=1, characters=[ch("i", "OP02-027")]),
               player(1, OPP, don_active=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["i"])
    assert not st.player(0).characters


def test_op02_028_vanilla():
    assert ready("OP02-028") and ready("OP02-033") and ready("OP02-039") and ready("OP02-043")


def test_op02_029_carrot():
    st = match(player(0, LEADER, don_rested=2, characters=[ch("c", "OP02-029")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active >= 1


def test_op02_030_oden():
    st = match(player(0, LEADER, don_active=3, characters=[ch("o", "OP02-030", rested=True)]), player(1, OPP))
    assert _activate(st, "o")
    _drain(st)
    assert not _inst(st, 0, "o").rested and not _activate(st, "o")
    st = match(player(0, LEADER, deck=["OP02-027", "OP02-032", "OP02-031"] + DECK, characters=[ch("o", "OP02-030", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "o")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "OP02-027" in o])
    assert [c.card_id for c in st.player(0).characters] == ["OP02-027"]


def test_op02_031_toki():
    st = match(player(0, LEADER, characters=[ch("t", "OP02-031"), ch("y", "OP02-042")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "t")
    st = match(player(0, LEADER, characters=[ch("t", "OP02-031")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "t")


def test_op02_032_shishilian():
    st = match(player(0, LEADER, don_active=4, characters=[ch("c", "OP02-029", rested=True)]), player(1, OPP))
    play(st, 0, "OP02-032")
    _pick(st, ["don", "don", "c"])
    assert not _inst(st, 0, "c").rested


def test_op02_033_vanilla():
    assert ready("OP02-033")


def test_op02_034_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "OP02-034", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op02_035_law():
    st = match(player(0, LEADER, don_active=1, hand=["OP02-028", "V:2:2000"], characters=[ch("l", "OP02-035")]), player(1, OPP))
    assert _activate(st, "l")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "OP02-028" in o])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP02-028"] and "OP02-035" in p.hand


def test_op02_036_nami():
    st = match(player(0, LEADER, don_active=4, deck=["OP02-036", "OP02-028", "V:1:1000"] + DECK), player(1, OPP))
    play(st, 0, "OP02-036")
    _to_choice(st)
    _pick(st, ["don"])
    assert _search_options(st) == ["OP02-028"]
    _search_pick(st)
    assert st.player(0).hand == ["OP02-028"]


def test_op02_037_robin():
    st = match(player(0, LEADER, don_active=3, hand=["OP02-034", "OP02-028"]), player(1, OPP))
    play(st, 0, "OP02-037")
    _to_choice(st)
    assert all("OP02-028" not in o for o in _options(st))
    _pick(st, [o for o in _options(st) if "OP02-034" in o])
    assert "OP02-034" in [c.card_id for c in st.player(0).characters]


def test_op02_038_blocker():
    st = match(player(0, LEADER, characters=[ch("n", "OP02-038")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "n")


def test_op02_039_vanilla():
    assert ready("OP02-039")


def test_op02_040_brook():
    st = match(player(0, LEADER, don_active=4, hand=["OP02-028"]), player(1, OPP))
    play(st, 0, "OP02-040")
    _pick(st, [o for o in ["hand:0:OP02-028"]])
    _drain(st)
    assert "OP02-028" in [c.card_id for c in st.player(0).characters]


def test_op02_041_luffy():
    st = match(player(0, LEADER, don_active=7, hand=["OP02-040"]), player(1, OPP))
    play(st, 0, "OP02-041")
    _drain(st)
    assert "OP02-040" in [c.card_id for c in st.player(0).characters]
    assert "blocker" in keywords(st, 0, iid_of_card(st, "OP02-041"))


def iid_of_card(st, cid):
    return next(c.iid for c in st.player(0).characters if c.card_id == cid)


def test_op02_042_yamato():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:6:5000")]))
    play(st, 0, "OP02-042")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op02_043_vanilla():
    assert ready("OP02-043")


def test_op02_044_wanda():
    st = match(player(0, LEADER, don_active=2, hand=["OP02-044", "OP02-032"]), player(1, OPP))
    play(st, 0, "OP02-044")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "OP02-032" in o])
    assert "OP02-032" in [c.card_id for c in st.player(0).characters]


def test_op02_045_oni_giri():
    st = match(player(0, LEADER, don_active=3, hand=["OP02-045", "OP02-028", "OP02-034"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP02-045")
    _pick(st, ["leader"])
    _to_choice(st)
    assert all("OP02-034" not in o for o in _options(st))
    _pick(st, [o for o in _options(st) if "OP02-028" in o])
    assert power(st, 0, "leader") == 11000 and "OP02-028" in [c.card_id for c in st.player(0).characters]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP02-045")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op02_046_venaison_shoot():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:4:5000", rested=True)]))
    play(st, 0, "OP02-046")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, hand=["OP02-039"]), player(1, OPP))
    take_trigger(st, 0, "OP02-046")
    _drain(st)
    assert not st.player(0).characters
    st = match(player(0, LEADER, hand=["OP02-043"]), player(1, OPP))
    take_trigger(st, 0, "OP02-046")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP02-043"]


def test_op02_047_paradise_totsuka():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP02-047")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:5000", rested=True)]))
    take_trigger(st, 0, "OP02-047")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op02_048_land_of_wano():
    st = match(player(0, KINEMON, don_rested=1, hand=["OP02-031"]), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP02-048"))
    assert _activate(st, "s")
    _drain(st)
    p = st.player(0)
    assert p.don_active == 1 and p.stages[0].rested and "OP02-031" in p.trash


def test_op02_helpers_used():
    assert attack_unblocked and choose
