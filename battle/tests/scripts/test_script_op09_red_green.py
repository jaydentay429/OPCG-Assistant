"""OP-09 red and green cards (leaders 001, 022; OP09-002 to OP09-041, OP09-118) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
    catalog,
    ch,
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
RH_L = "VL:5000:Red-Haired Pirates"
ODY_L = "VL:5000:ODYSSEY"
ODY = "V:3:3000:ODYSSEY"


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _rested(n=2):
    return [ch(f"r{i}", "V:1:1000", rested=True) for i in range(n)]


def test_all_op09_red_green_ready():
    for n in [*range(1, 42), 118]:
        assert ready(f"OP09-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op09_001_shanks():
    st = match(player(0, "OP09-001"), player(1, OPP, leader_don=1, characters=[ch("x", "V:5:6000"), ch("a", "V:4:5000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    _pick(st, ["a"])
    assert power(st, 1, "a") == 4000
    st = match(player(0, "OP09-001"), player(1, OPP, leader_don=1, characters=[ch("a", "V:4:5000"), ch("b", "V:4:5000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    act(st, 0, {"type": "confirm_effect", "accept": False, "source_iid": "leader", "card_id": "OP09-001"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    act(st, 0, {"type": "pass_counter"})
    _drain(st)
    act(st, 1, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _to_choice(st)
    assert st.pending_choice is not None and "b" in _options(st)


def test_op09_022_lim_leader():
    st = match(player(0, "OP09-022", don_active=3, don_given=3, hand=[ODY]), player(1, OPP))
    play(st, 0, ODY)
    _drain(st)
    assert st.player(0).characters[0].rested
    st = match(player(0, "OP09-022", don_active=3, don_given=3, hand=["V:5:6000:ODYSSEY", "V:6:6000:ODYSSEY"]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["don", "don", "don", "hand:0:V:5:6000:ODYSSEY"])
    p = st.player(0)
    assert _cids(st, 0) == ["V:5:6000:ODYSSEY"] and p.characters[0].rested and p.don_given == 4 and p.don_rested == 4
    assert not _activate(st, "leader")


def test_op09_022_lim_leader_not_rested_by_effect():
    # Q&A: a Character played rested by the Leader is not "rested by your effect" (OP10-036 Perona).
    st = match(player(0, "OP09-022", don_active=3, don_given=3, don_rested=1, hand=[ODY], characters=[ch("p", "OP10-036")]),
               player(1, OPP))
    play(st, 0, ODY)
    _drain(st)
    assert st.player(0).don_active == 0


# ---------------------------------------------------------------- red
def test_op09_002_uta():
    rh = "V:2:2000:Red-Haired Pirates"
    deck = [rh, "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP09-002")
    _to_choice(st)
    assert _search_options(st) == [rh]


def test_op09_003_shachi_penguin():
    st = match(player(0, LEADER, characters=[ch("s", "OP09-003")]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _pick(st, ["x"])
    assert power(st, 1, "x") == 4000


def test_op09_004_shanks():
    st = match(player(0, LEADER, characters=[ch("s", "OP09-004", summoning_sick=True)]),
               player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:2:2000")]))
    assert power(st, 1, "x") == 5000 and power(st, 1, "y") == 1000 and can_attack(st, 0, "s")
    st.turn_seat = 1
    assert power(st, 1, "x") == 5000


def test_op09_005_rayleigh():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:1:1000"]),
               player(1, OPP, characters=[ch("a", "V:5:5000"), ch("b", "V:5:6000")]))
    play(st, 0, "OP09-005")
    _drain(st)
    assert len(st.player(0).hand) == 2 and len(st.player(0).trash) == 1
    assert "blocker" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("a", "V:5:5000"), ch("b", "V:4:4000")]))
    play(st, 0, "OP09-005")
    _drain(st)
    assert st.player(0).hand == []


def test_op09_006_vanilla():
    assert ready("OP09-006")


def test_op09_007_heat():
    st = match(player(0, "VL:4000", don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP09-007")
    _drain(st)
    assert power(st, 0, "leader") == 5000
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP09-007")
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_op09_008_building_snake():
    st = match(player(0, LEADER, characters=[ch("b", "OP09-008")]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    assert _activate(st, "b")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000 and _ids(st, 0) == [] and st.player(0).deck[-1] == "OP09-008"


def test_op09_009_beckman():
    st = match(player(0, LEADER, don_active=7, don_given=7),
               player(1, OPP, characters=[ch("x", "OP10-005"), ch("y", "V:5:7000")]))
    play(st, 0, "OP09-009")
    _pick(st, ["x"])
    # Trashed, not K.O.'d: OP10-005's [On K.O.] draw does not happen.
    assert _ids(st, 1) == ["y"] and "OP10-005" in st.player(1).trash and st.player(1).hand == []


def test_op09_010_bonk_punch():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-012"]), player(1, OPP))
    play(st, 0, "OP09-010")
    _drain(st)
    assert sorted(_cids(st, 0)) == ["OP09-010", "OP09-012"]
    st = match(player(0, LEADER, characters=[ch("b", "OP09-010", don_attached=1)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "b") == 8000


def test_op09_011_hongo():
    st = match(player(0, RH_L, characters=[ch("h", "OP09-011")]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    assert _activate(st, "h")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 4000 and _inst(st, 0, "h").rested
    st = match(player(0, LEADER, characters=[ch("h", "OP09-011")]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    if _activate(st, "h"):
        _drain(st)
    assert power(st, 1, "x") == 6000


def test_op09_012_monster():
    st = match(player(0, LEADER, characters=[ch("m", "OP09-012"), ch("b", "OP09-010")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["b"])
    assert _ids(st, 0) == ["b"] and "OP09-012" in st.player(0).trash
    # Battle K.O. is not covered.
    st = match(player(0, LEADER, characters=[ch("m", "OP09-012"), ch("b", "OP09-010", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "b")
    _drain(st)
    assert _ids(st, 0) == ["m"]


def test_op09_013_yasopp():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP09-013")
    _drain(st)
    assert power(st, 0, "leader") == 6000
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, characters=[ch("y", "OP09-013", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "y", "target_iid": "leader"})
    _pick(st, ["x"])
    assert power(st, 1, "x") == 5000


def test_op09_014_limejuice():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("a", "V:5:6000")]),
               player(1, OPP, characters=[ch("b", "OP09-054"), ch("c", "OP09-048")]))
    play(st, 0, "OP09-014")
    _to_choice(st)
    assert _options(st) == ["b"]
    _pick(st, ["b"])
    act(st, 0, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    blocks = [a for a in legal_actions(st, 1, catalog) if a["type"] == "block"]
    assert all(a.get("blocker_iid") != "b" for a in blocks)


def test_op09_015_lucky_roux():
    st = match(player(0, RH_L, characters=[ch("l", "OP09-015", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:5:7000")]))
    assert "blocker" in keywords(st, 0, "l")
    _ko_by_battle(st, "l")
    _pick(st, ["x"])
    assert "x" not in _ids(st, 1)


def test_op09_016_vanilla():
    assert ready("OP09-016")


def test_op09_017_wire():
    st = match(player(0, "VL:7000:Kid Pirates", characters=[ch("w", "OP09-017", don_attached=1, summoning_sick=True)]), player(1, OPP))
    assert can_attack(st, 0, "w")
    st = match(player(0, "VL:6000:Kid Pirates", characters=[ch("w", "OP09-017", don_attached=1, summoning_sick=True)]), player(1, OPP))
    assert not can_attack(st, 0, "w")
    st = match(player(0, "VL:7000", characters=[ch("w", "OP09-017", don_attached=1, summoning_sick=True)]), player(1, OPP))
    assert not can_attack(st, 0, "w")


def test_op09_018_get_out():
    st = match(player(0, LEADER, don_active=3, don_given=3),
               player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:2:3000"), ch("c", "V:2:2000")]))
    play(st, 0, "OP09-018")
    _to_choice(st)
    _pick(st, ["a", "b"])
    assert _ids(st, 1) == ["c"]


def test_op09_019_nobody_hurts():
    st = match(player(0, RH_L, don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:9000")]))
    play(st, 0, "OP09-019")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 6000 and len(st.player(0).hand) == 1
    st = match(player(0, RH_L, don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:7000")]))
    play(st, 0, "OP09-019")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 4000 and st.player(0).hand == []
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP09-019")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op09_020_come_on():
    rh = "V:2:2000:Red-Haired Pirates"
    deck = [rh, "OP09-020", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP09-020")
    _to_choice(st)
    assert _search_options(st) == [rh]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP09-020")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op09_021_red_force():
    st = match(player(0, RH_L, stages=[ch("s", "OP09-021")]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    assert _activate(st, "s")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 5000 and st.player(0).stages[0].rested


def test_op09_118_roger():
    st = match(player(0, LEADER, life=[], characters=[ch("r", "OP09-118", summoning_sick=True)]),
               player(1, OPP, characters=[ch("b", "OP09-054")]))
    assert can_attack(st, 0, "r")
    act(st, 0, {"type": "attack", "attacker_iid": "r", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": "b"})
    _drain(st)
    assert st.status == "finished" and st.winner_seat == 0
    st = match(player(0, LEADER, characters=[ch("r", "OP09-118")]), player(1, OPP, characters=[ch("b", "OP09-054")]))
    act(st, 0, {"type": "attack", "attacker_iid": "r", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": "b"})
    _drain(st)
    assert st.status == "playing"


# ---------------------------------------------------------------- green
def test_op09_023_adio():
    st = match(player(0, ODY_L, don_active=9, don_given=10, don_rested=1), player(1, OPP))
    play(st, 0, "OP09-023")
    _drain(st)
    assert st.player(0).don_active == 3
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("a", "OP09-023")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["don", "leader"])
    assert power(st, 0, "leader") == 7000


def test_op09_024_usopp():
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=_rested()), player(1, OPP))
    play(st, 0, "OP09-024")
    _drain(st)
    assert st.player(0).hand == [] and len(st.player(0).trash) == 2


def test_op09_025_crocodile():
    st = match(player(0, ODY_L, characters=[ch("c", "OP09-025", rested=True)]), player(1, "VL:20000", leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "c"})
    _drain(st)
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    assert _ids(st, 0) == ["c"]
    st = match(player(0, ODY_L, characters=[ch("c", "OP09-025", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "c")
    assert _ids(st, 0) == []


def test_op09_026_sakazuki():
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=_rested()), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP09-026")
    _pick(st, ["x"])
    assert _ids(st, 1) == []


def test_op09_027_sabo():
    # Sabo is rested by attacking, so he counts toward the 3.
    st = match(player(0, LEADER, characters=[ch("s", "OP09-027"), *_rested(2)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, characters=[ch("s", "OP09-027"), *_rested(1)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).hand == []


def test_op09_028_sanji():
    st = match(player(0, LEADER, life=["V:1:1000", "V:2:2000"], trash=[ODY, "V:5:5000:ODYSSEY"], characters=[ch("s", "OP09-028", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "s")
    _drain(st)
    assert ODY in _cids(st, 0) and _inst(st, 0, _ids(st, 0)[0]).rested and len(st.player(0).life) == 1


def test_op09_029_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "OP09-029"), ch("o", ODY, rested=True), ch("p", "V:5:5000:ODYSSEY", rested=True)]),
               player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "o").rested and _inst(st, 0, "p").rested


def test_op09_030_law():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:3:3000:ODYSSEY"]), player(1, OPP))
    play(st, 0, "OP09-030")
    _drain(st)
    assert _cids(st, 0) == ["V:3:3000:ODYSSEY"] and "OP09-030" in st.player(0).hand


def test_op09_031_doflamingo():
    st = match(player(0, LEADER, characters=[ch("d", "OP09-031", rested=True), *_rested(1)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "d")
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "d").rested and _inst(st, 0, "r0").rested
    st = match(player(0, LEADER, characters=[ch("d", "OP09-031", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 0, "d").rested


def test_op09_032_rosinante():
    st = match(player(0, LEADER, characters=[ch("r", "OP09-032", rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert not _inst(st, 0, "r").rested
    act(st, 0, {"type": "block", "blocker_iid": "r"})


def test_op09_033_robin():
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("o", ODY), ch("s", "V:3:3000:Straw Hat Crew"), *_rested()]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100"]))
    play(st, 0, "OP09-033")
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    play(st, 1, "OP15-100")
    _to_choice(st)
    assert "o" not in _options(st) and "s" not in _options(st)


def test_op09_034_perona():
    tb = "V:2:2000:Thriller Bark Pirates"
    deck = [tb, "V:4:5000::Dracule Mihawk", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP09-034")
    _to_choice(st)
    assert _search_options(st) == sorted([tb, "V:4:5000::Dracule Mihawk"])
    _search_pick(st, [tb])
    assert st.player(0).hand == [] and st.player(0).trash == [tb]


def test_op09_035_ace():
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=_rested()), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP09-035")
    _drain(st)
    assert _inst(st, 1, "x").rested


def test_op09_036_luffy():
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=_rested()), player(1, OPP, don_active=2, don_given=2,
                                                                                                   characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP09-036")
    _to_choice(st)
    assert "x" in _options(st) and any("don" in o for o in _options(st))
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op09_037_lim():
    deck = [ODY, "OP09-037", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=deck), player(1, OPP))
    play(st, 0, "OP09-037")
    _to_choice(st)
    assert _search_options(st) == [ODY]
    st = match(player(0, LEADER, characters=[ch("l", "OP09-037", rested=True), *_rested(3)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "l").rested and _inst(st, 0, "r0").rested


def test_op09_038_vanilla():
    assert ready("OP09-038")


def test_op09_039_cuatro_jet():
    st = match(player(0, ODY_L, don_active=1, don_given=1, hand=["OP09-039"], characters=_rested()), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP09-039")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:5000", rested=True), ch("y", "V:4:5000")]))
    take_trigger(st, 0, "OP09-039")
    _drain(st)
    assert _ids(st, 1) == ["y"]


def test_op09_040_thunder_lance():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=_rested()), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP09-040")
    _pick(st, ["x"])
    assert _ids(st, 1) == []
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    take_trigger(st, 0, "OP09-040")
    _drain(st)
    assert _inst(st, 1, "x").rested


def test_op09_041_soul_franky():
    st = match(player(0, ODY_L, don_active=1, don_given=1, hand=["OP09-041"], characters=_rested()), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP09-041")
    _pick(st, ["leader", "r0", "r1"])
    assert power(st, 0, "leader") == 7000 and not _inst(st, 0, "r0").rested and not _inst(st, 0, "r1").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    take_trigger(st, 0, "OP09-041")
    _drain(st)
    assert _inst(st, 1, "x").rested


def test_op09_033_nami_own_effects():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP09-033"], deck=["V:1:1000"] * 8,
                      characters=_rested() + [ch("o", "OP04-079"), ch("s", "V:3:3000:Straw Hat Crew|Dressrosa")]), player(1, OPP))
    play(st, 0, "OP09-033")
    _drain(st)
    assert _activate(st, "o")
    _pick(st, ["s"])
    assert any(c.iid == "s" for c in st.player(0).characters)
