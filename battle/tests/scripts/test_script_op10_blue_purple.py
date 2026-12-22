"""OP-10 blue and purple cards (leader 042; OP10-043 to OP10-080) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    catalog,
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

from battle.engine import effective_character_cost

LEADER = "VL:5000"
OPP = "VL:5000"
DR_L = "VL:5000:Dressrosa"
DQ_L = "VL:5000:Donquixote Pirates"
DR = "V:4:5000:Dressrosa"
DQ = "V:3:3000:Donquixote Pirates"
EV = "VE:2"


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _field_don(p):
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def test_all_op10_blue_purple_ready():
    for n in range(42, 81):
        assert ready(f"OP10-{n:03d}"), n


# ---------------------------------------------------------------- leader
def test_op10_042_usopp_cost():
    st = match(player(0, "OP10-042", characters=[ch("a", DR), ch("b", "V:1:1000:Dressrosa"), ch("c", "V:4:5000")]), player(1, OPP))
    costs = [effective_character_cost(st, 0, c, catalog) for c in st.player(0).characters]
    assert costs == [5, 1, 4]


def test_op10_042_usopp_draw():
    st = match(player(0, "OP10-042", characters=[ch("a", DR, rested=True)]), player(1, OPP))
    _ko_by_battle(st, "a")
    _drain(st)
    assert len(st.player(0).hand) == 1
    # Removed by the opponent's effect (OP15-100 K.O.), once per turn.
    st = match(player(0, "OP10-042", characters=[ch("a", DR), ch("b", DR)]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["a"])
    assert len(st.player(0).hand) == 1
    play(st, 1, "OP15-100")
    _pick(st, ["b"])
    assert len(st.player(0).hand) == 1
    # Not {Dressrosa}: no draw; 6 cards in hand: no draw.
    st = match(player(0, "OP10-042", hand=["V:1:1000"] * 6, characters=[ch("a", DR, rested=True)]), player(1, OPP))
    _ko_by_battle(st, "a")
    _drain(st)
    assert len(st.player(0).hand) == 6


# ---------------------------------------------------------------- blue
def test_op10_043_moocy():
    st = match(player(0, DR_L, don_active=2, don_given=2, characters=[ch("l", "V:5:6000::Monkey.D.Luffy")]), player(1, OPP))
    play(st, 0, "OP10-043")
    _pick(st, ["leader", "l"])
    assert "banish" in keywords(st, 0, "l") and st.player(0).leader_rested
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("l", "V:5:6000::Monkey.D.Luffy")]), player(1, OPP))
    play(st, 0, "OP10-043")
    _drain(st)
    assert "banish" not in keywords(st, 0, "l")


def _bounce_1(cid):
    st = match(player(0, LEADER, don_active=3, don_given=3, stages=[ch("s", "VS:1:Dressrosa")]),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, cid)
    _pick(st, ["s", "x"])
    assert _ids(st, 1) == ["y"] and st.player(0).stages[0].rested
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, cid)
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_op10_044_cub():
    _bounce_1("OP10-044")


def test_op10_045_cavendish():
    st = match(player(0, LEADER, characters=[ch("c", "OP10-045")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1


def test_op10_046_kyros():
    st = match(player(0, LEADER, don_active=7, don_given=7, characters=[ch("m", "V:5:5000")]),
               player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:6:6000")]))
    play(st, 0, "OP10-046")
    _to_choice(st)
    assert sorted(_options(st)) == ["m", "x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_op10_047_koala():
    ra = "V:3:3000:Revolutionary Army"
    st = match(player(0, LEADER, characters=[ch("k", "OP10-047"), ch("r", ra), ch("s", "V:2:2000:Revolutionary Army")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _to_choice(st)
    assert _options(st) == ["r"]
    _pick(st, ["r"])
    assert power(st, 0, "k") == 6000 and ra in st.player(0).hand


def test_op10_048_sai():
    _bounce_1("OP10-048")


def test_op10_049_sabo():
    st = match(player(0, LEADER, characters=[ch("s", "OP10-049"), ch("c", "V:6:8000")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["c"])
    assert _ids(st, 0) == ["c"] and "OP10-049" in st.player(0).hand


def test_op10_050_vanilla():
    assert ready("OP10-050")


def test_op10_051_hack():
    ra = "V:3:3000:Revolutionary Army"
    deck = [ra, "VE:1:Revolutionary Army", "V:1:1000"] + ["V:1:1000"] * 7
    st = match(player(0, LEADER, deck=deck, characters=[ch("h", "OP10-051", don_attached=1)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    _to_choice(st)
    assert _search_options(st) == [ra]
    _search_pick(st, [ra])
    assert st.player(0).hand == [ra]


def test_op10_052_bartolomeo():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "OP10-052")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(1).deck[-1] == "V:1:1000"
    assert "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_op10_053_bian():
    st = match(player(0, LEADER, characters=[ch("b", "OP10-053"), ch("t", "V:1:1000:The Tontattas")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")
    st = match(player(0, LEADER, characters=[ch("b", "OP10-053"), ch("t", "OP10-053")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "b")


def test_op10_054_vanilla():
    assert ready("OP10-054")


def test_op10_055_marco():
    st = match(player(0, LEADER, characters=[ch("m", "OP10-055", rested=True)]), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    assert "blocker" in keywords(st, 0, "m")
    _ko_by_battle(st, "m")
    _pick(st, ["x"])
    assert "x" not in _ids(st, 1)


def test_op10_056_mansherry():
    st = match(player(0, DR_L, don_active=2, don_given=2, characters=[ch("d", DR), ch("e", "V:3:3000:Dressrosa")]),
               player(1, OPP, characters=[ch("x", "V:4:5000"), ch("y", "V:5:6000")]))
    play(st, 0, "OP10-056")
    _pick(st, ["leader", "d", "x"])
    assert _ids(st, 1) == ["y"] and DR in st.player(0).hand and "e" in _ids(st, 0)


def test_op10_057_leo():
    da, db = "V:2:2000:Dressrosa", "VE:1:Dressrosa"
    deck = [da, db, "OP10-057", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, "VL:5000::Usopp", don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP10-057")
    _pick(st, ["leader"])
    assert _search_options(st) == sorted([da, db])
    _search_pick(st, [da, db])
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP10-057")
    _drain(st)
    assert st.player(0).hand == [] and not st.player(0).leader_rested


def test_op10_058_rebecca():
    big, small = "V:6:6000:Dressrosa", "V:3:3000:Dressrosa"
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=[big, small]), player(1, OPP, characters=[ch("x", "V:8:9000")]))
    play(st, 0, "OP10-058")
    _drain(st)
    chars = {c.card_id: c for c in st.player(0).characters}
    assert big in chars and small in chars and chars[small].rested and not chars[big].rested
    assert len(st.player(0).hand) == 1  # drew 1 (cost 8 Character on field)
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=[big]), player(1, OPP, characters=[ch("x", "V:8:9000")]))
    play(st, 0, "OP10-058")
    _drain(st)
    chars = {c.card_id: c for c in st.player(0).characters}
    assert not chars[big].rested
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=[big]), player(1, OPP))
    play(st, 0, "OP10-058")
    _drain(st)
    assert st.player(0).hand == [big]  # no cost 8 Character: nothing happens


def test_op10_059_follow_me():
    da = "V:2:2000:Dressrosa"
    deck = [da, "VE:1:Dressrosa", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP10-059")
    _to_choice(st)
    assert _search_options(st) == [da]
    _search_pick(st, [da])
    assert st.player(0).hand == [da]
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP10-059")
    _to_choice(st)
    assert _search_options(st) == [da]


def test_op10_060_barrier_pistol():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:5:7000")]))
    play(st, 0, "OP10-060")
    _drain(st)
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "OP10-060")
    _drain(st)
    assert _ids(st, 1) == []


def test_op10_061_bagworm():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    play(st, 0, "OP10-061")
    _drain(st)
    assert len(st.player(0).hand) == 1 and _ids(st, 1) == ["y"]
    st = match(player(0, LEADER, characters=[ch("m", "V:2:2000")]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    take_trigger(st, 0, "OP10-061")
    _to_choice(st)
    assert sorted(_options(st)) == ["m", "x"]


# ---------------------------------------------------------------- purple
def test_op10_062_violet():
    st = match(player(0, DQ_L, don_active=1, don_given=1, trash=[EV, "V:1:1000"], characters=[ch("v", "OP10-062", rested=True)]),
               player(1, OPP))
    assert "blocker" in keywords(st, 0, "v")
    _ko_by_battle(st, "v")
    _drain(st)
    assert EV in st.player(0).hand and st.player(0).don_given == 0
    st = match(player(0, LEADER, don_active=1, don_given=1, trash=[EV], characters=[ch("v", "OP10-062", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "v")
    _drain(st)
    assert EV not in st.player(0).hand


def test_op10_063_vinsmoke_sanji():
    g = "V:2:2000:Kingdom of GERMA"
    deck = [g, "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, "VL:5000:GERMA 66", don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP10-063")
    _to_choice(st)
    assert _search_options(st) == [g]
    _search_pick(st, [g])
    assert st.player(0).hand == [g]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP10-063")
    _drain(st)
    assert st.player(0).hand == [] and st.pending_search is None


def test_op10_064_clone_soldier():
    st = match(player(0, LEADER, characters=[ch("c", "OP10-064")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_op10_065_sugar():
    deck = [DQ, "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, characters=[ch("s", "OP10-065")]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["don"])
    _search_pick(st, [DQ])
    assert st.player(0).hand == [DQ] and _inst(st, 0, "s").rested and st.player(0).don_active == 0


def test_op10_066_giolla():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("g", "OP10-066")]),
               player(1, OPP, characters=[ch("x", "V:4:5000"), ch("a", "V:5:5000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    _pick(st, ["don", "don", "x"])
    assert _inst(st, 1, "x").rested and st.player(0).don_active == 0


def test_op10_067_senor_pink():
    st = match(player(0, LEADER, don_active=5, don_rested=1, don_given=6, trash=["VE:5", "VE:6"]), player(1, OPP))
    play(st, 0, "OP10-067")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "rested" in o] + ["VE:5"])
    _drain(st)
    p = st.player(0)
    assert "VE:5" in p.hand and "VE:6" in p.trash and p.don_given == 5 and p.don_active == 1


def test_op10_068_vanilla():
    assert ready("OP10-068")


def test_op10_069_fighting_fish():
    st = match(player(0, LEADER, don_active=1, don_given=2, characters=[ch("f", "OP10-069", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "f", "target_iid": "leader"})
    _to_choice(st)
    _pick(st, ["don:active", "x"])
    assert _ids(st, 1) == ["y"]


def test_op10_070_trebol():
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("w", "V:1:1000"), ch("s", "V:2:2000")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100", "OP15-100"]))
    play(st, 0, "OP10-070")
    _drain(st)
    assert "blocker" in keywords(st, 0, _ids(st, 0)[-1])
    st.turn_seat = 1
    play(st, 1, "OP15-100")
    _to_choice(st)
    if st.pending_choice is not None:
        assert "w" not in _options(st)
    _pick(st, ["s"])
    assert "w" in _ids(st, 0) and "s" not in _ids(st, 0)


def test_op10_071_doflamingo_on_play():
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=[DQ, "V:6:6000:Donquixote Pirates"]), player(1, OPP))
    play(st, 0, "OP10-071")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "don" in o][:1] + [f"hand:0:{DQ}"])
    _drain(st)
    assert DQ in _cids(st, 0) and st.player(0).don_given == 8


def test_op10_071_doflamingo_opp_attack():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("d", "OP10-071")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["don"])
    p = st.player(0)
    assert p.don_given == 2 and p.don_active == 1 and p.don_rested == 1


def test_op10_072_rosinante():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=[EV, "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP10-072")
    _drain(st)
    assert EV in st.player(0).trash and len(st.player(0).hand) == 3
    st = match(player(0, LEADER, don_rested=7, don_given=7, characters=[ch("r", "OP10-072")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 2
    st = match(player(0, LEADER, don_rested=6, don_given=6, characters=[ch("r", "OP10-072")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 0


def test_op10_073_vanilla():
    assert ready("OP10-073")


def test_op10_074_pica():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("p", "OP10-074")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["p"])
    assert _ids(st, 0) == ["p"] and st.player(0).don_rested == 2
    play(st, 1, "OP15-100")
    _pick(st, ["p"])
    assert _ids(st, 0) == []


def test_op10_075_foxy():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("f", "OP10-075")]), player(1, OPP, don_active=3, don_given=3))
    assert _activate(st, "f")
    _drain(st)
    assert len(st.player(0).hand) == 1 and _ids(st, 0) == []
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("f", "OP10-075")]), player(1, OPP, don_active=3, don_given=3))
    assert _activate(st, "f")
    _drain(st)
    assert st.player(0).hand == [] and _ids(st, 0) == []


def test_op10_076_baby5():
    st = match(player(0, DQ_L, don_active=3, don_given=3, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP10-076")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_given == 4 and st.player(0).don_active == 1
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP10-076")
    _drain(st)
    assert st.player(0).don_given == 3


def test_op10_077_bellamy():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("b", "OP10-077")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "b"})
    _pick(st, ["don", "don"])
    p = st.player(0)
    assert p.don_given == 3 and p.don_active == 1 and p.don_rested == 2


def test_op10_078_i_do_not_forgive():
    deck = [DQ, "OP10-078", "V:1:1000"] + ["V:1:1000"] * 7
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP10-078")
    _to_choice(st)
    assert _search_options(st) == [DQ]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP10-078"], deck=list(deck)), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-078")
    _to_choice(st)
    assert _search_options(st) == [DQ]


def test_op10_079_god_thread():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:6:6000")]))
    play(st, 0, "OP10-079")
    _pick(st, ["x"])
    _drain(st)
    assert _ids(st, 1) == ["y"] and st.player(0).don_given == 6 and st.player(0).don_active == 1
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP10-079")
    _drain(st)
    assert st.player(0).don_given == 1 and st.player(0).don_active == 1


def test_op10_080_little_black_bears():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP10-080"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-080")
    _drain(st)
    assert power(st, 0, "leader") == 9000 and len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP10-080"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-080")
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).hand == []
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP10-080")
    _drain(st)
    assert st.player(0).don_given == 1
