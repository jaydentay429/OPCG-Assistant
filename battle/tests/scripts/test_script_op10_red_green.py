"""OP-10 red and green cards (leaders 001-003, 022; OP10-004 to OP10-041) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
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
PH = "V:2:2000:Punk Hazard"
ODY = "V:3:3000:ODYSSEY"
KIN6 = "OP12-025"  # Kin'emon, cost 6, vanilla


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def test_all_op10_red_green_ready():
    for n in [*range(1, 42)]:
        assert ready(f"OP10-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op10_001_smoker():
    st = match(player(0, "OP10-001", characters=[ch("n", "V:3:3000:Navy"), ch("p", "V:3:3000:Punk Hazard"), ch("x", "V:3:3000")]),
               player(1, OPP), turn_seat=1)
    assert power(st, 0, "n") == 4000 and power(st, 0, "p") == 4000 and power(st, 0, "x") == 3000
    st.turn_seat = 0
    assert power(st, 0, "n") == 3000
    st = match(player(0, "OP10-001", don_rested=3, don_given=3, characters=[ch("b", "V:7:7000")]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert st.player(0).don_active == 2
    assert not _activate(st, "leader")
    st = match(player(0, "OP10-001", don_rested=3, don_given=3, characters=[ch("b", "V:6:6000")]), player(1, OPP))
    assert not _activate(st, "leader")


def test_op10_002_caesar_leader():
    st = match(player(0, "OP10-002", leader_don=2, characters=[ch("p", PH), ch("q", "V:1:1000:Punk Hazard"), ch("r", "V:3:3000")]),
               player(1, OPP, characters=[ch("x", "V:3:4000"), ch("y", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _to_choice(st)
    assert _options(st) == ["p"]
    _pick(st, ["p", "x"])
    assert _ids(st, 1) == ["y"] and PH in st.player(0).hand
    st = match(player(0, "OP10-002", leader_don=1, characters=[ch("p", PH)]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert _ids(st, 0) == ["p"] and _ids(st, 1) == ["x"]


def test_op10_003_sugar_end_of_turn():
    st = match(player(0, "OP10-003", don_rested=1, don_given=1, characters=[ch("d", "V:5:6000:Donquixote Pirates")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, "OP10-003", don_rested=1, don_given=1, characters=[ch("d", "V:5:5000:Donquixote Pirates")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 0


def test_op10_003_sugar_event_gains_don():
    st = match(player(0, "OP10-003", don_active=2, don_given=2, hand=["OP10-018", "OP10-018"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-018")
    _drain(st)
    assert st.player(0).don_active == 1 and st.player(0).don_given == 3


def test_op10_022_law_leader():
    sn = "V:4:5000:Supernovas"
    st = match(player(0, "OP10-022", leader_don=1, life=[sn, "V:1:1000"], characters=[ch("a", "V:5:6000")]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["a"])
    assert sn in _cids(st, 0) and st.player(0).life == ["V:1:1000"] and "V:5:6000" in st.player(0).hand
    assert not _activate(st, "leader")
    # Not a {Supernovas} Character: it stays on top of the Life.
    st = match(player(0, "OP10-022", leader_don=1, life=["V:4:5000", "V:1:1000"], characters=[ch("a", "V:5:6000")]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["a"])
    assert st.player(0).life == ["V:4:5000", "V:1:1000"] and _ids(st, 0) == []
    # Total cost 4: cannot activate.
    st = match(player(0, "OP10-022", leader_don=1, life=[sn], characters=[ch("a", "V:4:6000")]), player(1, OPP))
    assert not _activate(st, "leader")


# ---------------------------------------------------------------- red
def test_op10_004_vergo():
    deck = ["OP10-004", "V:1:1000:Punk Hazard", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP10-004")
    _to_choice(st)
    assert _search_options(st) == ["V:1:1000:Punk Hazard"]
    _search_pick(st, ["V:1:1000:Punk Hazard"])
    assert st.player(0).hand == ["V:1:1000:Punk Hazard"]


def test_op10_005_sanji():
    st = match(player(0, LEADER, characters=[ch("s", "OP10-005", rested=True)]), player(1, OPP))
    assert power(st, 0, "s") == 6000
    _ko_by_battle(st, "s")
    _drain(st)
    assert _ids(st, 0) == [] and len(st.player(0).hand) == 1


def test_op10_006_caesar():
    deck = ["OP10-009", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=7, don_given=7, deck=deck), player(1, OPP))
    play(st, 0, "OP10-006")
    _to_choice(st)
    assert _search_options(st) == ["OP10-009"]
    _search_pick(st, ["OP10-009"])
    assert "OP10-009" in _cids(st, 0) and st.player(0).hand == []


def test_op10_007_ceaser_soldier():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=[PH, "V:3:3000:Punk Hazard", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP10-007")
    _to_choice(st)
    assert all(o.endswith(PH) for o in _options(st))
    _drain(st)
    assert PH in _cids(st, 0)


def test_op10_008_scotch():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP10-017"]), player(1, OPP))
    play(st, 0, "OP10-008")
    _drain(st)
    assert sorted(_cids(st, 0)) == ["OP10-008", "OP10-017"]
    assert "blocker" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP10-017"], characters=[ch("r", "OP10-017")]), player(1, OPP))
    play(st, 0, "OP10-008")
    _drain(st)
    assert st.player(0).hand == ["OP10-017"]


def test_op10_009_smiley():
    st = match(player(0, "VL:5000:Punk Hazard", don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP10-009")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP10-009")
    _drain(st)
    assert power(st, 1, "x") == 6000


def test_op10_010_brownbeard():
    st = match(player(0, LEADER, characters=[ch("b", "OP10-010"), ch("c", "V:5:6000")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "b") == 6000
    # Brownbeard with DON!! is itself 6000+, so 2 such Characters.
    st = match(player(0, LEADER, characters=[ch("b", "OP10-010", don_attached=1), ch("c", "V:5:6000")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "b") == 6000


def test_op10_011_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "OP10-011")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 6000 and "blocker" in keywords(st, 0, "c")
    st.turn_seat = 0
    assert power(st, 0, "c") == 4000


def test_op10_012_dragon_number_thirteen():
    st = match(player(0, LEADER, characters=[ch("d", "OP10-012")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "d")


def test_op10_013_vanilla():
    assert ready("OP10-013")


def test_op10_014_vanilla():
    assert ready("OP10-014")


def test_op10_015_mocha():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP10-015")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 5000


def test_op10_016_monet():
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("m", "OP10-016")]),
               player(1, OPP, characters=[ch("x", "V:5:6000")]))
    assert _activate(st, "m")
    _pick(st, ["leader", "x"])
    assert st.player(0).leader_don == 2 and power(st, 1, "x") == 5000 and _inst(st, 0, "m").rested


def test_op10_017_rock():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP10-008"]), player(1, OPP))
    play(st, 0, "OP10-017")
    _drain(st)
    assert sorted(_cids(st, 0)) == ["OP10-008", "OP10-017"]


def test_op10_018_ten_layer_igloo():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP10-018"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-018")
    _drain(st)
    assert power(st, 0, "leader") == 8000 and power(st, 1, "leader") == 4000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP10-018")
    _drain(st)
    assert power(st, 0, "leader") == 6000


def test_op10_019_divine_departure():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("x", "V:5:8000"), ch("y", "V:5:9000")]))
    play(st, 0, "OP10-019")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(0).don_active == 0
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:5:8000")]))
    play(st, 0, "OP10-019")
    _drain(st)
    assert _ids(st, 1) == ["x"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP10-019"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-019")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op10_020_gum_gum_ufo():
    st = match(player(0, LEADER, don_active=2, don_given=2, life=["V:1:1000"] * 2), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP10-020")
    _pick(st, ["x", "leader"])
    assert power(st, 1, "x") == 2000 and power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP10-020")
    _pick(st, ["x", "leader"])
    assert power(st, 1, "x") == 2000 and power(st, 0, "leader") == 5000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:3000"), ch("y", "V:2:4000")]))
    take_trigger(st, 0, "OP10-020")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_op10_021_punk_hazard():
    st = match(player(0, "VL:5000::Caesar Clown", don_rested=1, don_given=1, stages=[ch("s", "OP10-021")]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1 and st.player(0).stages[0].rested
    st = match(player(0, LEADER, don_rested=1, don_given=1, stages=[ch("s", "OP10-021")]), player(1, OPP))
    if _activate(st, "s"):
        _drain(st)
    assert st.player(0).leader_don == 0


# ---------------------------------------------------------------- green
def test_op10_023_issho():
    st = match(player(0, "VL:5000:Navy", don_active=5, don_given=5),
               player(1, OPP, characters=[ch("a", "V:5:6000"), ch("b", "V:4:5000"), ch("c", "V:6:7000")]))
    play(st, 0, "OP10-023")
    _to_choice(st)
    assert sorted(_options(st)) == ["a", "b"]
    _pick(st, ["a", "b"])
    assert _inst(st, 1, "a").rested and _inst(st, 1, "b").rested and not _inst(st, 1, "c").rested
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP10-023")
    _drain(st)
    assert not _inst(st, 1, "a").rested


def test_op10_024_newgate():
    rested = [ch("r1", "V:1:1000", rested=True), ch("r2", "V:1:1000", rested=True)]
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=rested),
               player(1, OPP, characters=[ch("a", "V:3:6000"), ch("b", "V:5:5000")]))
    play(st, 0, "OP10-024")
    _pick(st, ["a", "a"])
    assert _ids(st, 1) == ["b"]
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=rested[:1]), player(1, OPP, characters=[ch("a", "V:3:6000")]))
    play(st, 0, "OP10-024")
    _drain(st)
    assert _ids(st, 1) == ["a"] and not _inst(st, 1, "a").rested


def test_op10_025_enel():
    rested = [ch("r1", "V:1:1000", rested=True), ch("r2", "V:1:1000", rested=True)]
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=rested), player(1, OPP))
    play(st, 0, "OP10-025")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP10-025")
    _drain(st)
    assert st.player(0).hand == []


def test_op10_026_kinemon():
    st = match(player(0, LEADER, hand=[KIN6], trash=["OP10-027"], characters=[ch("k", "OP10-026")]), player(1, OPP))
    assert _activate(st, "k")
    _drain(st)
    assert _cids(st, 0) == [KIN6] and st.player(0).trash == [] and "OP10-026" in st.player(0).deck[-2:]
    # The trash Kin'emon must have 0 power.
    st = match(player(0, LEADER, hand=[KIN6], trash=["OP10-026"], characters=[ch("k", "OP10-026")]), player(1, OPP))
    if _activate(st, "k"):
        _drain(st)
    assert _cids(st, 0) == ["OP10-026"]


def test_op10_027_kinemon():
    st = match(player(0, LEADER, hand=[KIN6], trash=["OP10-026"], characters=[ch("k", "OP10-027")]), player(1, OPP))
    assert _activate(st, "k")
    _drain(st)
    assert _cids(st, 0) == [KIN6] and st.player(0).trash == []
    st = match(player(0, LEADER, hand=[KIN6], trash=["OP10-027"], characters=[ch("k", "OP10-027")]), player(1, OPP))
    if _activate(st, "k"):
        _drain(st)
    assert _cids(st, 0) == ["OP10-027"]


def test_op10_028_momonosuke():
    a9, b9 = "V:3:3000:The Akazaya Nine", "V:4:4000:The Akazaya Nine"
    deck = [a9, b9, "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=deck, characters=[ch("m", "OP10-028")]), player(1, OPP))
    assert _activate(st, "m")
    _pick(st, ["don", "don"])
    _search_pick(st, [a9, b9])
    assert sorted(st.player(0).hand) == [a9, b9] and _ids(st, 0) == [] and st.player(0).don_active == 0


def test_op10_029_mihawk():
    st = match(player(0, LEADER, don_active=5, don_given=5,
                      characters=[ch("o", ODY, rested=True), ch("r", "V:1:1000", rested=True), ch("big", "V:6:7000:ODYSSEY", rested=True)]),
               player(1, OPP))
    play(st, 0, "OP10-029")
    _drain(st)
    assert not _inst(st, 0, "o").rested and _inst(st, 0, "big").rested
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=[ch("o", ODY, rested=True)]), player(1, OPP))
    play(st, 0, "OP10-029")
    _drain(st)
    assert _inst(st, 0, "o").rested


def test_op10_030_smoker():
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("s", "OP10-030")]), player(1, OPP))
    assert "banish" in keywords(st, 0, "s")
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).don_active == 1
    if _activate(st, "s"):
        _drain(st)
    assert st.player(0).don_active == 1


def test_op10_031_vanilla():
    assert ready("OP10-031")


def test_op10_032_tashigi():
    st = match(player(0, LEADER, characters=[ch("t", "OP10-032"), ch("c", "V:4:5000")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["c"])
    assert sorted(_ids(st, 0)) == ["c", "t"] and _inst(st, 0, "t").rested
    # Rested Tashigi cannot pay.
    st = match(player(0, LEADER, characters=[ch("t", "OP10-032", rested=True), ch("c", "V:4:5000")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["c"])
    assert _ids(st, 0) == ["t"]


def test_op10_033_nami():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("a", ODY, rested=True), ch("b", ODY, rested=True)]),
               player(1, OPP, don_rested=2, don_given=2))
    play(st, 0, "OP10-033")
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(1).don_rested == 1
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("a", ODY, rested=True), ch("b", "V:1:1000", rested=True)]),
               player(1, OPP, don_rested=2, don_given=2))
    play(st, 0, "OP10-033")
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(1).don_rested == 0


def test_op10_034_franky():
    st = match(player(0, LEADER, characters=[ch("f", "OP10-034", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "f")
    _drain(st)
    assert _ids(st, 0) == ["f"] and len(st.player(0).hand) == 1 and len(st.player(0).life) == 3


def test_op10_035_brook():
    st = match(player(0, LEADER, characters=[ch("b", "OP10-035", rested=True)]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    _ko_by_battle(st, "b")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op10_036_perona():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP10-041"], characters=[ch("p", "OP10-036")]),
               player(1, OPP, characters=[ch("x", "V:6:7000")]))
    play(st, 0, "OP10-041")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and st.player(0).don_active == 1


def test_op10_037_lim():
    st = match(player(0, LEADER, characters=[ch("l", "OP10-037"), ch("o", ODY)]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["l", "o"])
    assert sorted(_ids(st, 0)) == ["l", "o"] and _inst(st, 0, "o").rested
    play(st, 1, "OP15-100")
    _pick(st, ["l"])
    assert _ids(st, 0) == ["o"]
    st = match(player(0, LEADER, characters=[ch("l", "OP10-037"), ch("o", ODY, rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["o"])
    assert not _inst(st, 0, "o").rested


def test_op10_038_zoro():
    rested = [ch("r1", "V:1:1000", rested=True), ch("r2", "V:1:1000", rested=True)]
    st = match(player(0, LEADER, characters=[ch("z", "OP10-038"), *rested]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "z") == 8000
    st = match(player(0, LEADER, characters=[ch("z", "OP10-038"), *rested[:1]]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "z") == 6000


def test_op10_039_dragon_fire_pistol():
    oa, ob, oc = "V:2:2000:ODYSSEY", "V:3:3000:ODYSSEY", "V:4:4000:ODYSSEY"
    deck = [oa, ob, oc, "OP10-039", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, "VL:5000:ODYSSEY", don_active=3, don_given=3, deck=deck), player(1, OPP))
    play(st, 0, "OP10-039")
    _to_choice(st)
    assert _search_options(st) == [oa, ob, oc]
    _search_pick(st, [oa, ob])
    assert sorted(st.player(0).hand) == [oa, ob]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:6:6000")]))
    take_trigger(st, 0, "OP10-039")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_op10_040_the_weak():
    st = match(player(0, LEADER, don_active=5, don_given=5),
               player(1, OPP, characters=[ch("a", "V:7:8000", rested=True), ch("b", "V:7:8000"), ch("c", "V:8:8000", rested=True)]))
    play(st, 0, "OP10-040")
    _to_choice(st)
    assert _options(st) == ["a"]
    _pick(st, ["a"])
    assert sorted(_ids(st, 1)) == ["b", "c"]
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP10-040"]),
               player(1, OPP, leader_don=1, characters=[ch("a", "V:7:8000", rested=True)]), turn_seat=1)
    _counter(st, "OP10-040")
    _pick(st, ["a"])
    assert _ids(st, 1) == []


def test_op10_041_radio_knife():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:5:6000"), ch("b", "V:6:7000")]))
    play(st, 0, "OP10-041")
    _pick(st, ["a", "a"])
    assert _ids(st, 1) == ["b"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:6000"), ch("y", "V:5:6000")]))
    take_trigger(st, 0, "OP10-041")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_op10_030_cannot_attack_unrelated():
    # Smoker [Banish] Character can still attack normally.
    st = match(player(0, LEADER, characters=[ch("s", "OP10-030")]), player(1, OPP))
    assert can_attack(st, 0, "s")
