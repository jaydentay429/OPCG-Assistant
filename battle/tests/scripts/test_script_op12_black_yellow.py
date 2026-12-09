"""OP-12 black and yellow cards (OP12-081 to OP12-119) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    catalog,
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
RA_L = "VL:5000:Revolutionary Army"
SN_L = "VL:5000:Supernovas"
KOALA_L = "OP12-081"


def _cost(st, seat, iid):
    from battle.engine import effective_character_cost

    return effective_character_cost(st, seat, _inst(st, seat, iid), catalog)


def _opp_ko(st, target):
    """The opponent's OP15-100 K.O.s ``target`` (seat 0) on the opponent's turn."""
    st.turn_seat = 1
    opp = st.player(1)
    opp.don_active, opp.don_given = 6, 6
    play(st, 1, "OP15-100")
    _pick(st, [target])


def test_all_op12_081_119_ready():
    for n in range(81, 120):
        assert ready(f"OP12-{n:03d}"), n


def test_op12_081_koala_leader_draw():
    big = [ch("a", "V:8:8000"), ch("b", "V:4:5000:Revolutionary Army")]
    st = match(player(0, KOALA_L, leader_don=1, characters=[*big, ch("h", "OP12-089")], deck=["V:2:2000"] * 5), player(1, OPP))
    # OP12-089 is cost 4 + 4 with a {Revolutionary Army} Leader: Koala is RA, so a (8) and h (8) count.
    assert _cost(st, 0, "h") == 8
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert "V:2:2000" in st.player(0).hand
    st = match(player(0, KOALA_L, leader_don=1, characters=big, deck=["V:2:2000"] * 5), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).hand == []


def test_op12_081_koala_leader_life():
    st = match(player(0, KOALA_L), player(1, OPP, don_active=8, don_given=8, hand=["V:8:8000"]), turn_seat=1)
    play(st, 1, "V:8:8000")
    assert st.pending_effect is not None and st.pending_effect.seat == 0
    _drain(st)
    assert len(st.player(1).life) == 3 and st.player(1).hand == ["V:1:1000"]
    # Once per turn.
    st.player(1).don_active = 8
    play(st, 1, "V:8:8000")
    assert st.pending_effect is None and len(st.player(1).life) == 3
    # Base cost 7 played from hand: no.
    st = match(player(0, KOALA_L), player(1, OPP, don_active=8, don_given=8, hand=["V:7:7000"]), turn_seat=1)
    play(st, 1, "V:7:7000")
    assert st.pending_effect is None and len(st.player(1).life) == 4


def test_op12_081_koala_trigger_play_is_not_character_effect():
    st = match(player(0, KOALA_L, leader_don=1), player(1, SN_L))
    st.player(1).life.insert(0, "OP12-101")
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    act(st, 1, {"type": "trigger", "accept": True})
    assert "OP12-101" in _cids(st, 1)
    assert st.pending_effect is None and len(st.player(1).life) == 4


def test_op12_082_vanilla():
    assert ready("OP12-082")


def test_op12_083_vanilla():
    assert ready("OP12-083")


def test_op12_084_ivankov():
    st = match(player(0, RA_L, don_active=3, don_given=3, deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP12-084")
    _drain(st)
    assert len(st.player(0).trash) == 3 and len(st.player(0).deck) == 2
    assert "blocker" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP12-084")
    _drain(st)
    assert st.player(0).trash == []


def test_op12_085_karasu():
    st = match(player(0, RA_L, characters=[ch("k", "OP12-085")]), player(1, OPP, hand=["V:1:1000"] * 5))
    assert _cost(st, 0, "k") == 8
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _to_choice(st)
    if st.pending_choice is not None:
        choose(st, st.pending_choice.seat, st.pending_choice.options[0])
    assert len(st.player(1).hand) == 4
    st = match(player(0, RA_L, characters=[ch("k", "OP12-085")]), player(1, OPP, hand=["V:1:1000"] * 4))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(1).hand) == 4
    st = match(player(0, LEADER, characters=[ch("k", "OP12-085")]), player(1, OPP))
    assert _cost(st, 0, "k") == 5


def test_op12_086_koala():
    deck = ["OP12-086", "V:2:2000:Straw Hat Crew:Nico Robin", "V:3:3000:Revolutionary Army", "V:9:9000"]
    st = match(player(0, RA_L, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP12-086")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Straw Hat Crew:Nico Robin", "V:3:3000:Revolutionary Army"]
    _search_pick(st, ["V:3:3000:Revolutionary Army"])
    assert st.player(0).hand == ["V:3:3000:Revolutionary Army"]
    assert sorted(st.player(0).trash) == ["OP12-086", "V:2:2000:Straw Hat Crew:Nico Robin"] and st.player(0).deck == ["V:9:9000"]


def test_op12_087_robin():
    st = match(player(0, KOALA_L, characters=[ch("r", "OP12-087")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "r") and _cost(st, 0, "r") == 9
    st = match(player(0, LEADER, characters=[ch("r", "OP12-087")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "r") and _cost(st, 0, "r") == 6
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"]), player(1, OPP, hand=["V:2:2000"] * 5))
    play(st, 0, "OP12-087")
    _pick(st, ["hand:0:V:1:1000"])
    assert st.player(0).trash == ["V:1:1000"] and len(st.player(1).hand) == 3


def test_op12_088_vanilla():
    assert ready("OP12-088")


def test_op12_089_hack():
    st = match(player(0, RA_L, characters=[ch("h", "OP12-089", rested=True)]), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    assert "blocker" in keywords(st, 0, "h") and _cost(st, 0, "h") == 8
    _ko_by_battle(st, "h")
    _to_choice(st)
    assert sorted(_options(st)) == ["x"]
    choose(st, 0, "x")
    assert _ids(st, 1) == ["y", "big"] or sorted(_ids(st, 1)) == ["big", "y"]


def test_op12_090_belo_betty():
    st = match(player(0, LEADER, characters=[ch("b", "OP12-090")], deck=["V:1:1000"] * 4), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _pick(st, ["x"])
    assert len(st.player(0).trash) == 2 and _cost(st, 1, "x") == 3


def test_op12_091_poker():
    st = match(player(0, LEADER, trash=["V:1:1000", "V:2:2000", "V:3:3000"],
                      characters=[ch("p", "OP12-091"), ch("s", "V:3:3000:SMILE"), ch("t", "V:3:3000:SMILE"), ch("n", "V:3:3000")]),
               player(1, OPP))
    assert _activate(st, "p")
    _pick(st, ["s", "t"])
    assert st.player(0).trash == [] and len(st.player(0).deck) == 23
    assert power(st, 0, "s") == 5000 and power(st, 0, "t") == 5000 and power(st, 0, "n") == 3000
    assert not _activate(st, "p")
    st = match(player(0, LEADER, trash=["V:1:1000"] * 2, characters=[ch("p", "OP12-091")]), player(1, OPP))
    assert not _activate(st, "p") or st.player(0).trash == ["V:1:1000"] * 2


def test_op12_092_vanilla():
    assert ready("OP12-092")


def test_op12_093_morley():
    st = match(player(0, RA_L, characters=[ch("m", "OP12-093")]), player(1, OPP))
    assert _cost(st, 0, "m") == 8


def test_op12_094_dragon():
    ra = "V:2:2000:Revolutionary Army"
    st = match(player(0, RA_L, don_active=8, don_given=8, trash=[ra, ra, ra, "V:6:6000"]), player(1, OPP))
    play(st, 0, "OP12-094")
    _drain(st)
    assert "V:6:6000" in _cids(st, 0) and st.player(0).deck[-3:] == [ra, ra, ra]
    st = match(player(0, RA_L, don_active=8, don_given=8, trash=[ra, ra, "V:6:6000"]), player(1, OPP))
    play(st, 0, "OP12-094")
    _drain(st)
    assert "V:6:6000" not in _cids(st, 0)


def test_op12_095_lindbergh():
    st = match(player(0, RA_L, don_active=4, don_given=4, hand=["V:1:1000"], deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "OP12-095")
    _pick(st, ["hand:0:V:1:1000"])
    assert st.player(0).hand == ["V:2:2000"] and st.player(0).trash == ["V:1:1000"]
    assert _cost(st, 0, _ids(st, 0)[0]) == 8


def test_op12_096_ursa_shock():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:6:6000")]))
    play(st, 0, "OP12-096")
    _to_choice(st)
    assert _options(st) == ["x"]
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("a", "V:8:8000")]),
               player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:6:6000"), ch("z", "V:7:7000")]))
    play(st, 0, "OP12-096")
    _to_choice(st)
    assert sorted(_options(st)) == ["x", "y"]
    choose(st, 0, "y")
    assert sorted(_ids(st, 1)) == ["x", "z"]
    st = match(player(0, LEADER, deck=["V:1:1000", "V:2:2000", "V:3:3000"]), player(1, OPP))
    take_trigger(st, 0, "OP12-096")
    _drain(st)
    assert "V:1:1000" in st.player(0).hand and "V:2:2000" in st.player(0).trash


def test_op12_097_captains_assembled():
    deck = ["OP12-097", "V:3:3000:Revolutionary Army", "V:2:2000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP12-097")
    _drain(st)
    assert _search_options(st) == ["V:3:3000:Revolutionary Army"]
    _search_pick(st)
    assert st.player(0).hand == ["V:3:3000:Revolutionary Army"] and st.player(0).deck == ["V:9:9000"]
    st = match(player(0, LEADER, deck=["V:3:3000:Revolutionary Army", "V:2:2000", "V:1:1000", "V:9:9000"]), player(1, OPP))
    take_trigger(st, 0, "OP12-097")
    _drain(st)
    _search_pick(st)
    assert "V:3:3000:Revolutionary Army" in st.player(0).hand


def test_op12_098_hair_removal_fist():
    st = match(player(0, RA_L, don_active=1, don_given=1, hand=["OP12-098"], characters=[ch("m", "OP12-093")]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-098")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-098"], characters=[ch("m", "OP12-093")]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-098")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER, deck=["V:1:1000", "V:2:2000", "V:3:3000"]), player(1, OPP))
    take_trigger(st, 0, "OP12-098")
    _drain(st)
    assert "V:1:1000" in st.player(0).hand and "V:2:2000" in st.player(0).trash


def test_op12_099_kalgara():
    st = match(player(0, LEADER, leader_don=1, don_active=4, don_given=5, characters=[ch("k", "OP12-099"), ch("k2", "OP12-099")],
                      deck=["V:2:2000"] * 5),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    # Q&A: the second copy's draw is blocked by the first copy's restriction.
    assert st.player(0).hand == ["V:2:2000"]
    play(st, 0, "OP12-095")
    _drain(st)
    assert st.player(0).hand.count("V:2:2000") <= 1


def test_op12_100_sabo():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("s", "OP12-100")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s") and _cost(st, 0, "s") == 8
    st = match(player(0, LEADER, characters=[ch("s", "OP12-100")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "s")
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["L:1"] + ["V:1:1000"] * 3, deck=["V:2:2000", "V:3:3000", "V:9:9000"]), player(1, OPP))
    play(st, 0, "OP12-100")
    _pick(st, ["hand:0:L:1"])
    assert len(st.player(0).life) == 3 and sorted(st.player(0).hand) == ["V:2:2000", "V:3:3000"] and st.player(0).trash == ["L:1"]


def test_op12_101_bonney():
    st = match(player(0, SN_L, characters=[ch("b", "OP12-101")]), player(1, OPP))
    assert _activate(st, "b")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and _inst(st, 0, "b").rested
    st = match(player(0, LEADER, characters=[ch("b", "OP12-101")]), player(1, OPP))
    assert not _activate(st, "b")
    st = match(player(0, SN_L), player(1, OPP))
    take_trigger(st, 0, "OP12-101")
    _drain(st)
    assert "OP12-101" in _cids(st, 0)


def test_op12_102_shirahoshi_replace():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, life_face=[False, False], characters=[ch("s", "OP12-102"), ch("c", "V:6:6000")]),
               player(1, OPP))
    _opp_ko(st, "c")
    _drain(st)
    assert sorted(_ids(st, 0)) == ["c", "s"] and st.player(0).life_face[0]


def test_op12_102_shirahoshi_neptunian():
    st = match(player(0, LEADER, characters=[ch("s", "OP12-102"), ch("n", "V:3:3000:Neptunian")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "n") == 5000
    st = match(player(0, LEADER, characters=[ch("s", "OP12-102"), ch("s2", "OP12-102"), ch("n", "V:3:3000:Neptunian")]), player(1, OPP),
               turn_seat=1)
    assert power(st, 0, "n") == 3000
    st = match(player(0, LEADER, characters=[ch("s", "OP12-102"), ch("n", "V:3:3000:Neptunian")]), player(1, OPP))
    assert power(st, 0, "n") == 3000


def test_op12_103_vanilla():
    assert ready("OP12-103")


def test_op12_104_sentomaru():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "OP12-104")
    _to_choice(st)
    assert _options(st) == ["x"]


def test_op12_105_lammy():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("l", "OP12-106")]), player(1, OPP))
    play(st, 0, "OP12-105")
    _pick(st, ["l"])
    assert power(st, 0, "l") == 9000


def test_op12_106_law():
    st = match(player(0, LEADER, characters=[ch("l", "OP12-106")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "l")


def test_op12_107_doflamingo():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("d", "OP12-107", summoning_sick=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "d")
    st = match(player(0, LEADER, characters=[ch("d", "OP12-107", summoning_sick=True)]), player(1, OPP))
    assert "rush" not in keywords(st, 0, "d")
    st = match(player(0, LEADER, deck=["V:2:2000"] * 3, characters=[ch("d", "OP12-107", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "d")
    _drain(st)
    assert st.player(0).life[0] == "V:2:2000" and len(st.player(0).life) == 5


def test_op12_108_rosinante():
    deck = ["V:6:7000:Heart Pirates:Trafalgar Law", "V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP12-108")
    _drain(st)
    assert _search_options(st) == ["V:6:7000:Heart Pirates:Trafalgar Law"]
    _search_pick(st)
    assert st.player(0).hand == ["V:6:7000:Heart Pirates:Trafalgar Law"] and st.player(0).deck[0] == "V:9:9000"


def test_op12_109_pacifista():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    take_trigger(st, 0, "OP12-109")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and "OP12-109" in st.player(0).hand and "OP12-109" not in st.player(0).trash


def test_op12_110_vanilla():
    assert ready("OP12-110")


def test_op12_111_vanilla():
    assert ready("OP12-111")


def test_op12_112_baby5():
    st = match(player(0, "OP12-081", deck=["V:1:1000"] * 4), player(1, OPP))
    take_trigger(st, 0, "OP12-112")
    _drain(st)
    assert st.player(0).hand.count("V:1:1000") == 2
    st = match(player(0, "OP14-020", deck=["V:1:1000"] * 4), player(1, OPP))
    take_trigger(st, 0, "OP12-112")
    _drain(st)
    assert "V:1:1000" not in st.player(0).hand


def test_op12_113_zoro():
    st = match(player(0, SN_L, hand=["V:4:4000:Supernovas", "V:5:5000:Supernovas"], characters=[ch("z", "OP12-113", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "z")
    _to_choice(st)
    assert len(_options(st)) == 1 and "V:4:4000:Supernovas" in _options(st)[0]
    choose(st, 0, _options(st)[0])
    played = next(c for c in st.player(0).characters if c.card_id == "V:4:4000:Supernovas")
    assert played.rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    take_trigger(st, 0, "OP12-113")
    _pick(st, ["x"])
    assert _ids(st, 1) == [] and "OP12-113" in st.player(0).hand


def test_op12_114_vanilla():
    assert ready("OP12-114")


def test_op12_115_i_love_you():
    law = "V:6:7000:Heart Pirates:Trafalgar Law"
    st = match(player(0, LEADER, don_active=1, don_given=1, life=["V:1:1000"] * 2, hand=["OP12-115"], trash=[law]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-115")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000 and st.player(0).hand == [law]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-115"], trash=[law]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-115")
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(0).hand == []


def test_op12_116_bell():
    deck = ["V:3:3000:Shandian Warrior", "VE:1:Shandian Warrior", "V:4:4000:Jaya:Mont Blanc Noland", "V:5:5000:Shandian Warrior", "V:1:1000"]
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=deck), player(1, OPP))
    play(st, 0, "OP12-116")
    _drain(st)
    assert _search_options(st) == ["V:3:3000:Shandian Warrior", "V:4:4000:Jaya:Mont Blanc Noland", "V:5:5000:Shandian Warrior"]
    _search_pick(st, ["V:3:3000:Shandian Warrior", "V:4:4000:Jaya:Mont Blanc Noland"])
    assert sorted(st.player(0).hand) == ["V:3:3000:Shandian Warrior", "V:4:4000:Jaya:Mont Blanc Noland"]


def test_op12_117_slam_gibson():
    st = match(player(0, SN_L, don_active=6, don_given=6, characters=[ch("m", "V:3:3000")]), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "OP12-117")
    _to_choice(st)
    assert sorted(_options(st)) == ["m", "x"]
    choose(st, 0, "x")
    _to_choice(st)
    choose(st, 0, "life:bottom")
    assert st.player(1).life[-1] == "V:9:9000" and not st.player(1).life_face[-1] and len(st.player(0).life) == 4
    assert st.player(0).don_rested == 6
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-117"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-117")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op12_118_bonney():
    st = match(player(0, LEADER, don_active=5, don_given=10, don_rested=5, hand=["V:1:1000"], deck=["V:2:2000"] * 3,
                      characters=[ch("a", "V:1:1000", rested=True), ch("b", "V:1:1000", rested=True), ch("c", "V:1:1000", rested=True)]),
               player(1, OPP))
    play(st, 0, "OP12-118")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert st.player(0).hand.count("V:2:2000") == 2 and st.player(0).trash == ["V:1:1000"]
    assert st.player(0).don_active == 1
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "OP12-118")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_active == 0


def test_op12_119_kuma():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"], deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "OP12-119")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    k = _ids(st, 0)[0]
    assert st.player(0).life[0] == "V:2:2000" and len(st.player(0).life) == 5 and _cost(st, 0, k) == 8
    st = match(player(0, LEADER, deck=["V:2:2000"] * 3, characters=[ch("k", "OP12-119", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "k")
    _drain(st)
    assert len(st.player(0).life) == 5
