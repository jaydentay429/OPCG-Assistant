"""OP-08 red and green cards (leaders 001, 002, 021; OP08-003 to OP08-039, OP08-118) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    ch,
    choose,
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
DK_L = "VL:5000:Drum Kingdom"
MINKS_L = "VL:5000:Minks"
DK = "V:2:2000:Drum Kingdom"
ANIMAL = "V:2:2000:Animal"
MINK = "V:2:2000:Minks"
DECK = ["V:1:1000"] * 8


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def test_all_op08_red_green_ready():
    for n in [*range(1, 40), 118]:
        assert ready(f"OP08-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op08_001_chopper_leader():
    st = match(player(0, "OP08-001", don_rested=3, don_given=3,
                      characters=[ch("a", ANIMAL), ch("b", DK), ch("c", "V:2:2000:Animal|Drum Kingdom"), ch("x", "V:2:2000")]),
               player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    assert "x" not in _options(st)
    _pick(st, ["a", "b", "c"])
    p = st.player(0)
    assert [c.don_attached for c in p.characters] == [1, 1, 1, 0] and p.don_rested == 0
    assert not _activate(st, "leader")


def test_op08_002_marco_leader():
    st = match(player(0, "OP08-002", leader_don=1, don_given=1, deck=list(DECK), hand=["V:9:9000"]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, next(o for o in _options(st) if "V:9:9000" in o))
    _to_choice(st)
    if st.pending_choice is not None and "deck:top" in _options(st):
        choose(st, 0, "deck:bottom")
    _pick(st, ["x"])
    p = st.player(0)
    assert p.deck[-1] == "V:9:9000" and p.hand == ["V:1:1000"] and power(st, 1, "x") == 3000
    st = match(player(0, "OP08-002", deck=list(DECK)), player(1, OPP))
    assert not _activate(st, "leader")


def test_op08_021_carrot_leader():
    st = match(player(0, "OP08-021", characters=[ch("m", MINK)]), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:6000")]))
    assert _activate(st, "leader")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
    st = match(player(0, "OP08-021", characters=[ch("m", "V:2:2000")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert not _activate(st, "leader")


# ---------------------------------------------------------------- red
def test_op08_003_twenty_doctors():
    st = match(player(0, LEADER, characters=[ch("d", "OP08-003")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "d")


def test_op08_004_kuromarimo():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP08-004"], characters=[ch("c", "OP08-005")]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP08-004")
    _drain(st)
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP08-004"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP08-004")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_op08_005_chess():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-005", "OP08-004"]),
               player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP08-005")
    _pick(st, ["x", "hand:0:OP08-004"])
    _drain(st)
    assert power(st, 1, "x") == 4000 and sorted(_cids(st, 0)) == ["OP08-004", "OP08-005"]
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-005", "OP08-004"], characters=[ch("k", "OP08-004")]),
               player(1, OPP))
    play(st, 0, "OP08-005")
    _drain(st)
    assert "OP08-004" in st.player(0).hand


def test_op08_006_chessmarimo():
    st = match(player(0, LEADER, trash=["OP08-004", "OP08-005"], characters=[ch("c", "OP08-006")]), player(1, OPP))
    assert power(st, 0, "c") == 8000
    st = match(player(0, LEADER, trash=["OP08-004", "OP08-006"], characters=[ch("c", "OP08-006")]), player(1, OPP))
    assert power(st, 0, "c") == 6000


def test_op08_007_chopper():
    deck = ["V:2:4000:Animal", "V:2:5000:Animal", "V:1:1000", "V:1:1000", "V:1:1000"] + DECK
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=list(deck), hand=["OP08-007"]), player(1, OPP))
    play(st, 0, "OP08-007")
    _to_choice(st)
    assert _search_options(st) == ["V:2:4000:Animal"]
    _search_pick(st, ["V:2:4000:Animal"])
    _drain(st)
    c = next(c for c in st.player(0).characters if c.card_id == "V:2:4000:Animal")
    assert c.rested


def test_op08_008_dalton():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-008"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP08-008")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000
    st = match(player(0, LEADER, life=["V:9:9000", "V:1:1000"], characters=[ch("d", "OP08-008", don_attached=1)]), player(1, OPP))
    assert _activate(st, "d")
    _pick(st, ["life:top"])
    assert "rush" in keywords(st, 0, "d") and st.player(0).hand == ["V:9:9000"]


def test_op08_009_vanilla():
    assert ready("OP08-009")


def test_op08_010_hiking_bear():
    st = match(player(0, LEADER, characters=[ch("h", "OP08-010", don_attached=1), ch("a", ANIMAL)]), player(1, OPP))
    assert _activate(st, "h")
    _to_choice(st)
    assert _options(st) == ["a"] or _options(st) == []
    _drain(st)
    assert power(st, 0, "a") == 3000


def test_op08_011_vanilla():
    assert ready("OP08-011")


def test_op08_012_lapins():
    st = match(player(0, DK_L, characters=[ch("l", "OP08-012", don_attached=2)]),
               player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _drain(st)
    assert _ids(st, 1) == ["y"]


def test_op08_013_robson():
    st = match(player(0, LEADER, characters=[ch("r", "OP08-013", don_attached=2)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "r")
    st = match(player(0, LEADER, characters=[ch("r", "OP08-013", don_attached=1)]), player(1, OPP))
    assert "rush" not in keywords(st, 0, "r")


def test_op08_014_wapol():
    st = match(player(0, LEADER, characters=[ch("w", "OP08-014", don_attached=1)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "w", "target_iid": "leader"})
    _drain(st)
    st.turn_seat = 1
    assert power(st, 0, "w") == 8000


def test_op08_015_kureha():
    deck = ["OP08-015", "OP08-007", DK, "V:1:1000"] + DECK
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, hand=["OP08-015"]), player(1, OPP))
    play(st, 0, "OP08-015")
    _to_choice(st)
    assert sorted(_search_options(st)) == sorted(["OP08-007", DK])


def test_op08_016_hiriluk():
    st = match(player(0, "OP08-001", characters=[ch("h", "OP08-016"), ch("c", "OP08-007"), ch("x", "V:2:2000")]), player(1, OPP))
    assert _activate(st, "h")
    _drain(st)
    assert power(st, 0, "c") == 7000 and power(st, 0, "x") == 2000 and _inst(st, 0, "h").rested
    st = match(player(0, LEADER, characters=[ch("h", "OP08-016"), ch("c", "OP08-007")]), player(1, OPP))
    _activate(st, "h")
    _drain(st)
    assert power(st, 0, "c") == 5000


def test_op08_017_never_shoot_you():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP08-017"]), player(1, OPP, characters=[ch("a", "V:4:5000")]),
               turn_seat=1)
    _counter(st, "OP08-017")
    _pick(st, ["leader", "a"])
    assert power(st, 0, "leader") == 9000 and power(st, 1, "a") == 4000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP08-017")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op08_018_cloven_rose():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP08-018"], characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP08-018")
    _pick(st, ["a", "b", "x"])
    assert power(st, 0, "a") == 2000 and power(st, 0, "b") == 2000 and power(st, 1, "x") == 1000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP08-018")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 3000  # 5000 + 1 DON!! on their turn − 3000


def test_op08_019_munch_munch():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-019"], characters=[ch("a", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP08-019")
    _pick(st, ["a"])
    assert power(st, 0, "a") == 4000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:6000")]))
    take_trigger(st, 0, "OP08-019")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_op08_020_drum_kingdom():
    st = match(player(0, LEADER, stages=[ch("s", "OP08-020")], characters=[ch("d", DK), ch("x", "V:2:2000")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "d") == 3000 and power(st, 0, "x") == 2000 and power(st, 0, "leader") == 5000
    st.turn_seat = 0
    assert power(st, 0, "d") == 2000


def test_op08_118_rayleigh():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP08-118"]),
               player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:4:4000"), ch("z", "V:3:3000")]))
    play(st, 0, "OP08-118")
    _to_choice(st)
    choose(st, 0, "x")
    _to_choice(st)
    assert "x" not in _options(st)
    _pick(st, ["y", "z"])
    assert power(st, 1, "x") == 2000 and power(st, 1, "y") == 2000 and _ids(st, 1) == ["x", "y"]


# ---------------------------------------------------------------- green
def test_op08_022_inuarashi():
    st = match(player(0, MINKS_L, don_active=5, don_given=5, hand=["OP08-022"]),
               player(1, OPP, characters=[ch("x", "V:5:5000", rested=True), ch("y", "V:4:4000", rested=True), ch("z", "V:6:6000", rested=True)]))
    play(st, 0, "OP08-022")
    _pick(st, ["x", "y"])
    assert sorted(st.player(1).skip_untap_iids) == ["x", "y"]


def test_op08_023_carrot():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-023"]),
               player(1, OPP, characters=[ch("x", "V:7:7000", rested=True), ch("y", "V:8:8000", rested=True)]))
    play(st, 0, "OP08-023")
    _drain(st)
    assert st.player(1).skip_untap_iids == ["x"]


def test_op08_024_concelot():
    st = match(player(0, LEADER, characters=[ch("c", "OP08-024")]), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
    _drain(st)
    assert st.player(1).skip_untap_iids == ["x"]


def test_op08_025_shishilian():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-025"]),
               player(1, OPP, characters=[ch("x", "V:3:3000", rested=True), ch("y", "V:3:3000")]))
    play(st, 0, "OP08-025")
    _drain(st)
    assert st.player(1).skip_untap_iids == ["x"]


def test_op08_026_giovanni():
    st = match(player(0, LEADER, characters=[ch("g", "OP08-026", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    act(st, 0, {"type": "attack", "attacker_iid": "g", "target_iid": "leader"})
    _drain(st)
    assert st.player(1).skip_untap_iids == ["x"]


def test_op08_027_vanilla():
    assert ready("OP08-027")


def test_op08_028_nekomamushi():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-028"]),
               player(1, OPP, don_rested=5, don_given=5, characters=[ch("x", "V:1:1000", rested=True), ch("y", "V:1:1000", rested=True)]))
    play(st, 0, "OP08-028")
    _drain(st)
    assert "rush" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-028"]), player(1, OPP, don_rested=6, don_given=6))
    play(st, 0, "OP08-028")
    _drain(st)
    assert "rush" not in keywords(st, 0, _ids(st, 0)[0])


def test_op08_029_pekoms():
    st = match(player(0, LEADER, characters=[ch("p", "OP08-029"), ch("m", "V:3:3000:Minks")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _drain(st)
    assert "m" in _ids(st, 0)
    st = match(player(0, LEADER, characters=[ch("p", "OP08-029", rested=True), ch("m", "V:3:3000:Minks")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["m"])
    assert "m" not in _ids(st, 0)


def test_op08_030_pedro():
    st = match(player(0, LEADER, characters=[ch("p", "OP08-030", rested=True)]),
               player(1, OPP, don_active=2, don_given=2, characters=[ch("x", "V:6:6000", rested=True)]))
    assert "blocker" in keywords(st, 0, "p")
    _ko_by_battle(st, "p")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _pick(st, ["x"])
    assert "x" not in _ids(st, 1)


def test_op08_031_miyagi():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-031"], characters=[ch("m", "V:2:2000:Minks", rested=True)]),
               player(1, OPP))
    play(st, 0, "OP08-031")
    _drain(st)
    assert not _inst(st, 0, "m").rested


def test_op08_032_milky():
    st = match(player(0, MINKS_L, don_rested=1, don_given=1, characters=[ch("m", "OP08-032")]), player(1, OPP))
    assert _activate(st, "m")
    _drain(st)
    assert st.player(0).don_active == 1 and _inst(st, 0, "m").rested


def test_op08_033_roddy():
    st = match(player(0, MINKS_L, don_active=1, don_given=1, hand=["OP08-033"]),
               player(1, OPP, don_rested=6, don_given=6, characters=[ch("x", "V:2:2000", rested=True)]))
    play(st, 0, "OP08-033")
    _drain(st)
    assert _ids(st, 1) == []


def test_op08_034_wanda():
    deck = ["OP08-034", MINK, "V:1:1000", "V:1:1000", "V:1:1000"] + DECK
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, hand=["OP08-034"]), player(1, OPP))
    play(st, 0, "OP08-034")
    _to_choice(st)
    assert _search_options(st) == [MINK]


def test_op08_035_vanilla():
    assert ready("OP08-035")


def test_op08_036_electrical_luna():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-036"]),
               player(1, OPP, characters=[ch("x", "V:7:7000", rested=True), ch("y", "V:8:8000", rested=True), ch("z", "V:2:2000")]))
    play(st, 0, "OP08-036")
    _drain(st)
    assert st.player(1).skip_untap_iids == ["x"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    take_trigger(st, 0, "OP08-036")
    _drain(st)
    assert _inst(st, 1, "x").rested


def test_op08_037_garchu():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-037"], characters=[ch("m", MINK)]),
               player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "OP08-037")
    _pick(st, ["m", "x"])
    assert _inst(st, 0, "m").rested and _inst(st, 1, "x").rested


def test_op08_038_never_sell_a_comrade():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-038"], characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000")]),
               player(1, OPP))
    play(st, 0, "OP08-038")
    _pick(st, ["a", "b"])
    assert _inst(st, 0, "a").rested and _inst(st, 0, "b").rested
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    st.player(1).hand = ["OP15-100"]
    st.player(1).don_active = 5
    st.player(1).don_given = max(st.player(1).don_given, 5)
    play(st, 1, "OP15-100")
    _drain(st)
    assert sorted(_ids(st, 0)) == ["a", "b"]


def test_op08_039_zou():
    st = match(player(0, MINKS_L, don_rested=1, don_given=1, stages=[ch("z", "OP08-039")], characters=[ch("m", MINK, rested=True)]),
               player(1, OPP))
    assert _activate(st, "z")
    _drain(st)
    assert st.player(0).don_active == 1
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "m").rested


def test_op08_029_pekoms_own_effects():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("p", "OP08-029"), ch("o", "OP04-079"),
                                                                ch("m", "V:3:3000:Minks|Dressrosa")]), player(1, OPP))
    assert _activate(st, "o")
    _pick(st, ["m"])
    assert "m" in _ids(st, 0)
