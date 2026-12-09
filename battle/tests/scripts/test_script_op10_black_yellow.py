"""OP-10 black and yellow cards (leader 099; OP10-081 to OP10-119) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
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
SN_L = "VL:5000:Supernovas"
SN = "V:4:5000:Supernovas"


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def test_all_op10_black_yellow_ready():
    for n in range(81, 120):
        assert ready(f"OP10-{n:03d}"), n


# ---------------------------------------------------------------- black
def test_op10_081_usopp():
    st = match(player(0, DR_L, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    play(st, 0, "OP10-081")
    _pick(st, ["leader", "x"])
    assert _ids(st, 1) == ["y"] and len(st.player(0).trash) == 2
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP10-081")
    _drain(st)
    assert _ids(st, 1) == ["x"] and st.player(0).trash == []


def test_op10_082_kuzan():
    st = match(player(0, LEADER, characters=[ch("k", "OP10-082"), ch("c", "V:3:3000")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _to_choice(st)
    assert "k" not in _options(st)
    bb = "V:5:6000:Blackbeard Pirates"
    st = match(player(0, LEADER, trash=[bb, "V:6:7000:Blackbeard Pirates"], characters=[ch("k", "OP10-082")]), player(1, OPP))
    assert _activate(st, "k")
    _to_choice(st)
    assert all("OP10-082" not in o for o in _options(st))
    _pick(st, [o for o in _options(st) if o.endswith(bb)])
    assert _cids(st, 0) == [bb] and len(st.player(0).hand) == 1 and "OP10-082" in st.player(0).trash


def test_op10_083_momonosuke():
    st = match(player(0, DR_L, characters=[ch("m", "OP10-083")]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    assert _activate(st, "m")
    _pick(st, ["leader", "x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3
    assert _inst(st, 0, "m").rested and st.player(0).leader_rested


def test_op10_084_vanilla():
    assert ready("OP10-084")


def test_op10_085_burgess():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 8, characters=[ch("b", "OP10-085", don_attached=1, summoning_sick=True)]),
               player(1, OPP))
    assert can_attack(st, 0, "b")
    st = match(player(0, LEADER, trash=["V:1:1000"] * 7, characters=[ch("b", "OP10-085", don_attached=1, summoning_sick=True)]),
               player(1, OPP))
    assert not can_attack(st, 0, "b")


def test_op10_086_shiryu():
    st = match(player(0, LEADER, characters=[ch("s", "OP10-086")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "s") == 7000
    st = match(player(0, "VL:5000:Blackbeard Pirates", don_active=4, don_given=4),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP10-086")
    _drain(st)
    s = _ids(st, 0)[0]
    assert _activate(st, s)
    _drain(st)
    assert _ids(st, 1) == ["y"]
    assert not _activate(st, s)
    st = match(player(0, "VL:5000:Blackbeard Pirates", characters=[ch("s", "OP10-086")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert not _activate(st, "s")


def test_op10_087_chopper():
    st = match(player(0, DR_L, characters=[ch("c", "OP10-087")]), player(1, OPP, hand=["V:1:1000"] * 5))
    assert _activate(st, "c")
    _pick(st, ["leader"])
    assert len(st.player(1).hand) == 4 and len(st.player(0).trash) == 2
    st = match(player(0, DR_L, characters=[ch("c", "OP10-087")]), player(1, OPP, hand=["V:1:1000"] * 4))
    assert _activate(st, "c")
    _pick(st, ["leader"])
    assert len(st.player(1).hand) == 4 and st.player(0).trash == []


def test_op10_088_nami():
    st = match(player(0, DR_L, characters=[ch("n", "OP10-088")]), player(1, OPP))
    assert _activate(st, "n")
    _pick(st, ["leader"])
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2 and _inst(st, 0, "n").rested


def test_op10_089_vanilla():
    assert ready("OP10-089")


def test_op10_090_franky():
    dr = "V:3:3000:Dressrosa"
    st = match(player(0, LEADER, trash=[dr, "V:4:4000:Dressrosa"], characters=[ch("f", "OP10-090", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "f")
    _ko_by_battle(st, "f")
    _drain(st)
    played = [c for c in st.player(0).characters if c.card_id == dr]
    assert played and played[0].rested


def test_op10_091_brook():
    st = match(player(0, DR_L, characters=[ch("b", "OP10-091")]), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    assert _activate(st, "b")
    _pick(st, ["leader", "x"])
    assert _ids(st, 1) == ["y"] and len(st.player(0).trash) == 2


def test_op10_092_perona():
    tb = "V:1:1000:Thriller Bark Pirates"
    st = match(player(0, LEADER, trash=[tb, tb, "V:1:1000"], characters=[ch("p", "OP10-092"), ch("c", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "p")
    _to_choice(st)
    _pick(st, [f"trash:0:{tb}", f"trash:1:{tb}", "c"])
    _drain(st)
    assert power(st, 0, "c") == 5000 and power(st, 0, "p") == 5000 and st.player(0).trash == ["V:1:1000"]
    assert not _activate(st, "p")


def test_op10_093_saint_homing():
    st = match(player(0, LEADER, characters=[ch("h", "OP10-093"), ch("c", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["c"])
    assert effective_character_cost(st, 0, _inst(st, 0, "c"), catalog) == 6 and _ids(st, 0) == ["c"]
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert effective_character_cost(st, 0, _inst(st, 0, "c"), catalog) == 6


def test_op10_094_ryuma():
    st = match(player(0, LEADER, characters=[ch("r", "OP10-094", don_attached=1)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "r")
    st = match(player(0, LEADER, characters=[ch("r", "OP10-094")]), player(1, OPP))
    assert "double_attack" not in keywords(st, 0, "r")


def test_op10_095_zoro():
    st = match(player(0, DR_L, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:4:5000"), ch("y", "V:5:5000")]))
    play(st, 0, "OP10-095")
    _pick(st, ["leader", "x"])
    assert _ids(st, 1) == ["y"] and len(st.player(0).trash) == 2


def test_op10_096_no_longer_need():
    wl = "V:8:9000:The Seven Warlords of the Sea"
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("w", wl), ch("x", "V:3:3000")]))
    play(st, 0, "OP10-096")
    _drain(st)
    assert _ids(st, 1) == ["x"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("w", wl), ch("v", "V:4:5000:The Seven Warlords of the Sea")]))
    take_trigger(st, 0, "OP10-096")
    _drain(st)
    assert _ids(st, 1) == ["w"]


def test_op10_097_rhino_schneider():
    dr = "V:3:3000:Dressrosa"
    st = match(player(0, LEADER, don_active=1, don_given=1, trash=["V:1:1000"] * 9, characters=[ch("d", dr)]), player(1, OPP))
    play(st, 0, "OP10-097")
    _drain(st)
    assert power(st, 0, "d") == 5000 and "banish" in keywords(st, 0, "d")
    st = match(player(0, LEADER, don_active=1, don_given=1, trash=["V:1:1000"] * 8, characters=[ch("d", dr)]), player(1, OPP))
    play(st, 0, "OP10-097")
    _drain(st)
    assert power(st, 0, "d") == 5000 and "banish" not in keywords(st, 0, "d")
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP10-097")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op10_098_liberation():
    opp = [ch("a", "V:6:7000"), ch("b", "V:4:5000"), ch("c", "V:7:8000")]
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("m", "V:1:1000")]), player(1, OPP, characters=opp))
    play(st, 0, "OP10-098")
    _pick(st, ["a", "b"])
    assert _ids(st, 1) == ["c"]
    opp = [ch("a", "V:6:7000"), ch("b", "V:4:5000")]
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("m", "V:1:1000")]), player(1, OPP, characters=opp))
    play(st, 0, "OP10-098")
    _drain(st)
    assert _ids(st, 1) == ["a", "b"]


def test_op10_098_liberation_trigger():
    st = match(player(0, LEADER), player(1, "OP10-001", characters=[ch("x", "OP10-011")]))
    take_trigger(st, 0, "OP10-098")
    _pick(st, ["leader", "x"])
    st.turn_seat = 1
    assert st.player(1).leader_effects_negated and "blocker" not in keywords(st, 1, "x")


def test_op10_118_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "OP10-118")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["l"])
    assert _ids(st, 0) == ["l"]
    play(st, 1, "OP15-100")
    _pick(st, ["l"])
    assert _ids(st, 0) == []


def test_op10_118_luffy_attack():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 3, characters=[ch("l", "OP10-118")]), player(1, OPP, hand=["V:1:1000"] * 5))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).trash == [] and len(st.player(1).hand) == 4
    st = match(player(0, LEADER, trash=["V:1:1000"] * 3, characters=[ch("l", "OP10-118")]), player(1, OPP, hand=["V:1:1000"] * 4))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).trash == [] and len(st.player(1).hand) == 4


# ---------------------------------------------------------------- yellow
def test_op10_099_kid_leader():
    st = match(player(0, "OP10-099", life=["V:1:1000"] * 3, characters=[ch("s", SN, rested=True), ch("t", "V:2:2000:Supernovas", rested=True)]),
               player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["life:top", "s"])
    assert not _inst(st, 0, "s").rested and "blocker" in keywords(st, 0, "s")
    assert st.player(0).life_face[:1] == [True]


def test_op10_099_kid_leader_active_target():
    st = match(player(0, "OP10-099", life=["V:1:1000"] * 3, characters=[ch("s", SN)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["s"])
    assert "blocker" in keywords(st, 0, "s")


def test_op10_100_inazuma():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("i", "OP10-100", don_attached=1)]),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:4:5000"), ch("y", "V:5:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "i", "target_iid": "leader"})
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
    # [Trigger]: total Life after this card left is 4.
    st = match(player(0, "VL:5000:Revolutionary Army", life=["V:1:1000"] * 2), player(1, OPP, life=["V:1:1000"] * 2))
    take_trigger(st, 0, "OP10-100")
    _drain(st)
    assert _cids(st, 0) == ["OP10-100"]
    st = match(player(0, LEADER, life=["V:1:1000"] * 2), player(1, OPP, life=["V:1:1000"] * 2))
    take_trigger(st, 0, "OP10-100")
    _drain(st)
    assert _cids(st, 0) == []


def test_op10_101_vanilla():
    assert ready("OP10-101")


def test_op10_102_ivankov():
    ra = "V:3:3000:Revolutionary Army"
    st = match(player(0, LEADER, life=["V:1:1000"], characters=[ch("i", "OP10-102"), ch("a", ra), ch("b", ra)]), player(1, OPP))
    assert _activate(st, "i")
    _pick(st, ["i", "a", "b"])
    assert power(st, 0, "a") == 4000 and power(st, 0, "i") == 7000
    assert st.player(0).life == [] and len(st.player(0).hand) == 1
    assert not _activate(st, "i")
    st = match(player(0, LEADER, life=[], characters=[ch("i", "OP10-102")]), player(1, OPP))
    assert _activate(st, "i")
    _pick(st, ["i"])
    assert power(st, 0, "i") == 7000


def _life_swap(cid, good, bad):
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000", "V:2:2000"], hand=[good, bad]), player(1, OPP))
    play(st, 0, cid)
    _to_choice(st)
    _pick(st, ["life:top", f"hand:0:{good}"])
    _drain(st)
    p = st.player(0)
    assert p.life[0] == good and p.life_face[0] is True and "V:1:1000" in p.hand and bad in p.hand


def test_op10_103_bege():
    _life_swap("OP10-103", SN, "V:4:5000")


def test_op10_104_caribou():
    st = match(player(0, SN_L, characters=[ch("c", "OP10-104", don_attached=1, rested=True)]), player(1, OPP, life=["V:1:1000"] * 3))
    _ko_by_battle(st, "c")
    assert _ids(st, 0) == ["c"]
    st = match(player(0, SN_L, characters=[ch("c", "OP10-104", don_attached=1, rested=True)]), player(1, OPP, life=["V:1:1000"] * 2))
    _ko_by_battle(st, "c")
    assert _ids(st, 0) == []


def test_op10_105_vanilla():
    assert ready("OP10-105")


def test_op10_106_killer():
    kp = "V:2:2000:Kid Pirates"
    deck = [kp, SN, "V:1:1000"] + ["V:1:1000"] * 7
    st = match(player(0, SN_L, deck=list(deck), characters=[ch("k", "OP10-106", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "k")
    _to_choice(st)
    assert _search_options(st) == sorted([kp, SN])
    _search_pick(st, [kp])
    assert st.player(0).hand == [kp]
    st = match(player(0, LEADER, deck=list(deck), characters=[ch("k", "OP10-106", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "k")
    _drain(st)
    assert st.player(0).hand == [] and st.pending_search is None


def test_op10_107_bonney():
    _life_swap("OP10-107", "V:5:6000:Supernovas", SN)
    st = match(player(0, LEADER, characters=[ch("b", "OP10-107")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_op10_108_apoo():
    st = match(player(0, LEADER, characters=[ch("a", "OP10-108"), ch("s", SN)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "a")
    st = match(player(0, LEADER, characters=[ch("a", "OP10-108"), ch("s", "OP10-108")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "a")
    st = match(player(0, LEADER, characters=[ch("a", "OP10-108"), ch("s", "OP10-038")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "a")


def test_op10_109_hawkins():
    st = match(player(0, LEADER, characters=[ch("h", "OP10-109", rested=True)]), player(1, OPP, life=["V:1:1000"] * 3))
    _ko_by_battle(st, "h")
    _drain(st)
    assert len(st.player(1).life) == 2
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP10-109")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op10_110_heat_wire():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, life=["V:1:1000"] * 3,
                                                                    characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP10-110")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
    st = match(player(0, LEADER, life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "OP10-110")
    _drain(st)
    assert _cids(st, 0) == ["OP10-110"]
    st = match(player(0, LEADER, life=["V:1:1000"] * 3), player(1, OPP))
    take_trigger(st, 0, "OP10-110")
    _drain(st)
    assert _cids(st, 0) == []


def test_op10_111_luffy():
    deck = ["OP10-111", SN, "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP10-111")
    _to_choice(st)
    assert _search_options(st) == [SN]


def test_op10_112_kid():
    st = match(player(0, LEADER, don_active=8, don_given=8), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "OP10-112")
    _drain(st)
    assert len(st.player(1).life) == 2 and st.player(0).characters[0].rested
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("k", "OP10-112")]), player(1, OPP, life=["V:1:1000"] * 2))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert len(st.player(0).trash) == 1
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("k", "OP10-112")]), player(1, OPP, life=["V:1:1000"] * 3))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).trash == []


def test_op10_113_zoro():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("z", "OP10-113", summoning_sick=True)]),
               player(1, OPP, life=["V:1:1000"] * 3))
    assert can_attack(st, 0, "z")
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("z", "OP10-113", summoning_sick=True)]),
               player(1, OPP, life=["V:1:1000"] * 3))
    assert not can_attack(st, 0, "z")
    st = match(player(0, SN_L, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP10-113")
    _drain(st)
    assert _cids(st, 0) == ["OP10-113"] and st.player(0).hand == []


def test_op10_114_drake():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("d", "OP10-114")]),
               player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:4:5000")]))
    assert _activate(st, "d")
    _drain(st)
    assert _inst(st, 1, "x").rested and _inst(st, 0, "d").rested
    st = match(player(0, LEADER, life=["V:1:1000"] * 4, characters=[ch("d", "OP10-114")]),
               player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:4:5000")]))
    if _activate(st, "d"):
        _drain(st)
    assert not _inst(st, 1, "x").rested


def test_op10_115_meet_again():
    st = match(player(0, LEADER, don_active=2, don_given=2, life=[], hand=["OP10-115"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-115")
    _drain(st)
    assert power(st, 0, "leader") == 9000 and len(st.player(0).hand) == 1
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    take_trigger(st, 0, "OP10-115")
    _drain(st)
    assert _ids(st, 1) == ["y"]


def test_op10_116_damned_punk():
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000", "V:2:2000"]),
               player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP10-116")
    _pick(st, ["life_owner:self", "life:bottom", "x"])
    _drain(st)
    assert st.player(0).life == ["V:2:2000", "V:1:1000"] and _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=4, don_given=4, life=[]), player(1, OPP, life=[], characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP10-116")
    _drain(st)
    assert _ids(st, 1) == []


def test_op10_117_room():
    st = match(player(0, LEADER, don_active=1, don_given=1, life=["V:1:1000"], hand=["OP10-117"], characters=[ch("c", "V:5:5000", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-117")
    _pick(st, ["leader", "c"])
    assert power(st, 0, "leader") == 8000 and not _inst(st, 0, "c").rested
    st = match(player(0, LEADER, don_active=1, don_given=1, life=["V:1:1000"] * 2, hand=["OP10-117"]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP10-117")
    _drain(st)
    assert power(st, 0, "leader") == 5000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP10-117")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op10_119_law():
    st = match(player(0, SN_L, don_active=7, don_rested=1, don_given=8, life=["V:1:1000"], hand=[SN, "V:3:3000"]), player(1, OPP))
    play(st, 0, "OP10-119")
    _pick(st, [f"hand:0:{SN}", "leader"])
    _drain(st)
    p = st.player(0)
    assert p.life[0] == SN and p.life_face[0] is False and p.leader_don == 1
    st = match(player(0, LEADER, don_active=7, don_rested=1, don_given=8, life=["V:1:1000"], hand=[SN]), player(1, OPP))
    play(st, 0, "OP10-119")
    _drain(st)
    p = st.player(0)
    assert p.life[0] == SN and p.leader_don == 0
