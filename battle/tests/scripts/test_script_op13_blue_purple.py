"""OP-13 blue and purple cards (OP13-041 to OP13-078) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
    _cids,
    _counter,
    _drain,
    _ids,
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
WB_L = "VL:5000:Whitebeard Pirates"
RP_L = "VL:5000:Roger Pirates"


def _field_don(p):
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def _attack(st, attacker, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def test_all_op13_041_078_ready():
    for n in range(41, 79):
        assert ready(f"OP13-{n:03d}"), n


def test_op13_041_izo():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP))
    play(st, 0, "OP13-041")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op13_042_newgate():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["V:1:1000"], characters=[ch("a", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP13-042")
    _pick(st, ["leader", "a"])
    p = st.player(0)
    assert len(p.hand) == 2 and len(p.trash) == 1
    assert "blocker" in keywords(st, 0, iid_of_card(st, "OP13-042"))


def test_op13_042_newgate_don():
    st = match(player(0, LEADER, don_active=10, don_given=14, don_rested=4, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP13-042")
    _pick(st, ["V:1:1000", "leader", "a"])
    p = st.player(0)
    assert p.leader_don == 2 and _inst(st, 0, "a").don_attached == 2


def iid_of_card(st, cid):
    return next(c.iid for c in st.player(0).characters if c.card_id == cid)


def test_op13_043_otama():
    st = match(player(0, LEADER, don_active=1, don_given=1, life=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP13-043")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1
    st = match(player(0, LEADER, don_active=1, don_given=1, life=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP13-043")
    _drain(st)
    assert st.player(0).hand == []


def test_op13_044_curiel():
    st = match(player(0, WB_L, don_rested=1, don_given=1, characters=[ch("c", "OP13-044")]), player(1, OPP))
    _attack(st, "c")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1
    st = match(player(0, LEADER, characters=[ch("c", "OP13-044", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "c")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op13_045_haruta():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 4, characters=[ch("h", "OP13-045")]), player(1, OPP))
    _attack(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 5
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("h", "OP13-045")]), player(1, OPP))
    _attack(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 5


def test_op13_046_vista():
    st = match(player(0, LEADER, hand=["V:1:1000:Whitebeard Pirates"], characters=[ch("v", "OP13-046", rested=True)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "v")
    _ko_by_battle(st, "v")
    _drain(st)
    assert _ids(st, 0) == ["v"] and st.player(0).hand == []
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("v", "OP13-046", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "v")
    _drain(st)
    assert _ids(st, 0) == []


def test_op13_047_fossa():
    st = match(player(0, LEADER, characters=[ch("w", "V:3:4000:Whitebeard Pirates"), ch("f", "OP13-047")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["w"])
    assert _ids(st, 0) == ["w"]


def test_op13_048_vanilla():
    assert ready("OP13-048")


def test_op13_049_vanilla():
    assert ready("OP13-049")


def test_op13_050_sandersonia():
    st = match(player(0, "VL:5000::Boa Hancock", don_active=2, don_given=2, hand=["V:3:5000::Boa Hancock", "V:4:5000::Boa Hancock"]), player(1, OPP))
    play(st, 0, "OP13-050")
    _to_choice(st)
    assert all("V:3:5000" in o for o in _options(st))
    _drain(st)
    assert "V:3:5000::Boa Hancock" in _cids(st, 0)


def test_op13_051_hancock():
    st = match(player(0, LEADER, characters=[ch("h", "OP13-051", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 2  # placeholder leaders are multicolored
    st = match(player(0, "OP14-020", characters=[ch("h", "OP13-051", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "h")
    _drain(st)
    assert st.player(0).hand == []


def test_op13_052_marigold():
    st = match(player(0, "VL:5000::Boa Hancock", don_active=5, don_given=5, hand=["V:6:7000::Boa Hancock"]), player(1, OPP))
    play(st, 0, "OP13-052")
    _drain(st)
    assert "V:6:7000::Boa Hancock" in _cids(st, 0)


def test_op13_053_teach():
    st = match(player(0, LEADER, characters=[ch("t", "OP13-053"), ch("w", "V:1:1000:Whitebeard Pirates")]), player(1, OPP))
    _attack(st, "t")
    _pick(st, ["w"])
    assert "w" not in _ids(st, 0) and len(st.player(0).hand) == 1 and "banish" in keywords(st, 0, "t")


def test_op13_054_yamato():
    st = match(player(0, LEADER, don_active=5, don_given=6, don_rested=1, life=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP13-054")
    _drain(st)
    assert len(st.player(0).hand) == 2 and st.player(0).leader_don == 1
    st = match(player(0, LEADER, don_active=5, don_given=6, don_rested=1, life=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP13-054")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).leader_don == 0


def test_op13_055_rakuyo():
    st = match(player(0, LEADER, characters=[ch("r", "OP13-055"), ch("w", "V:1:1000:Whitebeard Pirates"), ch("n", "V:1:1000")]), player(1, OPP))
    _attack(st, "r")
    _drain(st)
    assert power(st, 0, "w") == 2000 and power(st, 0, "n") == 1000 and power(st, 0, "r") == 5000


def test_op13_056_little_oars():
    st = match(player(0, WB_L, characters=[ch("o", "OP13-056")]), player(1, OPP))
    _attack(st, "o")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op13_057_event():
    st = match(player(0, LEADER, don_active=2, don_given=2, leader_don=0, life=["V:1:1000"]),
               player(1, OPP, characters=[ch("b", "V:1:1000", keywords=["blocker"])]))
    play(st, 0, "OP13-057")
    _drain(st)
    _attack(st, "leader")
    assert st.phase != "block" or not any(a.get("blocker_iid") == "b" for a in legal_actions(st, 1, catalog))
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP13-057"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-057")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op13_058_event():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:3:4000")]))
    play(st, 0, "OP13-058")
    _to_choice(st)
    if _options(st) == ["don"]:
        choose(st, 0, "don")
        _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(1).deck[-1] == "V:3:3000"


def test_op13_059_event():
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("o", "V:1:1000")]), player(1, OPP, characters=[ch("x", "V:6:7000")]))
    play(st, 0, "OP13-059")
    _pick(st, ["o", "x"])
    assert "V:1:1000" in st.player(0).hand and st.player(1).hand == ["V:6:7000"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP13-059")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op13_060_toki():
    st = match(player(0, LEADER, characters=[ch("t", "OP13-060")]), player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["t"])
    # Q&A: it may trash itself instead of being K.O.'d.
    assert _ids(st, 0) == [] and st.player(0).trash == ["OP13-060"]


def test_op13_061_inuarashi():
    st = match(player(0, LEADER, don_active=3, don_given=4, leader_don=1), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "OP13-061")
    _pick(st, ["x"])
    assert _field_don(st.player(0)) == 5 and _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "OP13-061")
    _drain(st)
    assert _field_don(st.player(0)) == 3 and _ids(st, 1) == ["x"]


def test_op13_062_crocus():
    st = match(player(0, LEADER, don_active=5, don_given=6, leader_don=1), player(1, OPP, characters=[ch("x", "V:1:3000"), ch("y", "V:1:4000")]))
    play(st, 0, "OP13-062")
    _drain(st)
    assert st.player(0).don_active == 1
    c = iid_of_card(st, "OP13-062")
    st.player(0).characters[0].summoning_sick = False
    _attack(st, c)
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:1:3000"]


def test_op13_063_oden():
    st = match(player(0, LEADER, don_active=5, don_given=6, leader_don=1), player(1, OPP))
    play(st, 0, "OP13-063")
    _drain(st)
    assert st.player(0).don_rested == 6 and "blocker" in keywords(st, 0, iid_of_card(st, "OP13-063"))


def test_op13_064_roger():
    st = match(player(0, LEADER, don_active=10, don_given=10, characters=[ch("n", "V:1:1000"), ch("r", "V:1:1000:Roger Pirates")]),
               player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP13-064")
    _drain(st)
    assert _field_don(st.player(0)) == 7 and power(st, 0, "leader") == 7000 and power(st, 1, "x") == 3000
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000 and power(st, 1, "x") == 3000


def test_op13_064_roger_negates():
    st = match(player(0, "OP13-004", life=["V:1:1000"] * 4, characters=[ch("g", "OP13-064")]), player(1, OPP))
    # Sabo's own −1000 is negated while Roger is on the field.
    assert power(st, 0, "leader") == 5000


def test_op13_065_shanks():
    deck = ["V:1:1000:Roger Pirates:Shanks", "V:2:2000:Roger Pirates", "V:3:3000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP13-065")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Roger Pirates"]
    _search_pick(st)


def test_op13_066_rayleigh():
    st = match(player(0, LEADER, don_active=8, don_given=9, leader_don=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP13-066")
    _pick(st, ["x"])
    r = iid_of_card(st, "OP13-066")
    assert _inst(st, 1, "x").rested and "rush" in keywords(st, 0, r)
    before = _field_don(st.player(0))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _field_don(st.player(0)) == before + 1


def test_op13_067_gaban():
    st = match(player(0, RP_L, don_active=6, don_given=6), player(1, OPP))
    play(st, 0, "OP13-067")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 1 and p.don_rested == 7


def test_op13_068_bullet():
    st = match(player(0, RP_L, don_active=8, don_given=8), player(1, OPP))
    play(st, 0, "OP13-068")
    _drain(st)
    b = iid_of_card(st, "OP13-068")
    assert _field_don(st.player(0)) == 9 and power(st, 0, b) == 6000
    st = match(player(0, LEADER, don_active=7, don_given=7, characters=[ch("b", "OP13-068")]), player(1, OPP))
    assert power(st, 0, "b") == 4000


def test_op13_069_tom():
    st = match(player(0, LEADER, don_active=3, don_given=3, trash=["VS:3", "VS:4"]), player(1, OPP))
    play(st, 0, "OP13-069")
    _drain(st)
    assert st.player(0).hand == ["VS:3"] and _field_don(st.player(0)) == 2


def test_op13_070_vanilla():
    assert ready("OP13-070")


def test_op13_071_nekomamushi():
    st = match(player(0, LEADER, don_active=8, don_given=8), player(1, OPP, characters=[ch("x", "V:5:3000"), ch("y", "V:1:4000")]))
    play(st, 0, "OP13-071")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_op13_072_buggy():
    st = match(player(0, RP_L, don_active=2, don_given=3, leader_don=1), player(1, OPP))
    play(st, 0, "OP13-072")
    _drain(st)
    assert _field_don(st.player(0)) == 4
    st = match(player(0, RP_L, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP13-072")
    _drain(st)
    assert _field_don(st.player(0)) == 2


def test_op13_073_vanilla():
    assert ready("OP13-073")


def test_op13_074_hera():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:2:3000:Homies", "V:2:4000:Homies"]), player(1, OPP))
    play(st, 0, "OP13-074")
    _to_choice(st)
    assert all("3000" in o for o in _options(st))
    _drain(st)
    assert "V:2:3000:Homies" in _cids(st, 0)


def test_op13_075_event():
    st = match(player(0, "VL:5000::Gol.D.Roger", don_active=2, don_given=3, leader_don=1), player(1, OPP))
    play(st, 0, "OP13-075")
    _drain(st)
    assert _field_don(st.player(0)) == 4
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP13-075"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-075")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op13_076_event():
    st = match(player(0, LEADER, don_active=5, don_given=6, leader_don=1), player(1, OPP, characters=[ch("x", "V:9:10000")]))
    play(st, 0, "OP13-076")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:9:10000")]))
    play(st, 0, "OP13-076")
    _drain(st)
    assert power(st, 1, "x") == 10000
    st = match(player(0, LEADER, hand=["OP13-076", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-076")
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 0, "leader") == 8000


def test_op13_077_event():
    st = match(player(0, LEADER, don_active=4, don_given=5, leader_don=1),
               player(1, OPP, characters=[ch("a", "V:4:4000"), ch("b", "V:3:3000"), ch("c", "V:5:5000", power_mod=-3000)]))
    play(st, 0, "OP13-077")
    _to_choice(st)
    assert "c" not in _options(st)
    _pick(st, ["a", "b"])
    assert _ids(st, 1) == ["c"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP13-077"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-077")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op13_078_oro_jackson():
    st = match(player(0, LEADER, characters=[ch("r", "V:3:4000:Roger Pirates")], stages=[ch("o", "OP13-078")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["r"])
    assert _ids(st, 0) == [] and st.player(0).don_rested == 1
    # A battle K.O. is not "by your opponent's effect".
    st = match(player(0, LEADER, characters=[ch("r", "V:3:4000:Roger Pirates", rested=True)], stages=[ch("o", "OP13-078")]), player(1, OPP),
               turn_seat=1)
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "r")
    _drain(st)
    assert st.player(0).don_rested == 0

