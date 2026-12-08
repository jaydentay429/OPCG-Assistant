"""OP-09 black and yellow cards (leader 081; OP09-082 to OP09-117) run in script mode."""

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

from battle.engine import effective_character_cost, effects_negated_now

LEADER = "VL:5000"
OPP = "VL:5000"
BB_L = "VL:5000:Blackbeard Pirates"
BB = "V:2:2000:Blackbeard Pirates"
RA_L = "VL:5000:Revolutionary Army"
RA = "V:3:3000:Revolutionary Army"
EGG_L = "VL:5000:Egghead"
ROBIN_L = "OP09-062"
TRIG = "OP09-110"  # a Character with [Trigger] (Pierre, cost 2)
DECK = ["V:1:1000"] * 8


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _cost(st, seat, iid):
    return effective_character_cost(st, seat, _inst(st, seat, iid), catalog)


def test_all_op09_black_yellow_ready():
    for n in range(81, 118):
        assert ready(f"OP09-{n:03d}"), n


# ---------------------------------------------------------------- leader
def test_op09_081_teach_leader_own_on_play():
    st = match(player(0, "OP09-081", don_active=2, don_given=2, hand=["OP09-087"]), player(1, OPP, hand=["V:1:1000"] * 5))
    play(st, 0, "OP09-087")
    _drain(st)
    assert len(st.player(1).hand) == 5 and _cids(st, 0) == ["OP09-087"]


def test_op09_081_teach_leader_opp_on_play():
    st = match(player(0, "OP09-081", hand=["V:1:1000"]), player(1, OPP, don_active=2, don_given=2, deck=list(DECK), hand=["OP09-110"]))
    assert _activate(st, "leader")
    _pick(st, ["hand:0:V:1:1000"])
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    st.player(1).hand = ["OP09-110"]
    play(st, 1, "OP09-110")
    _drain(st)
    assert st.player(1).hand == [] and _cids(st, 1) == ["OP09-110"]


# ---------------------------------------------------------------- black
def test_op09_082_vanilla():
    assert ready("OP09-082")


def test_op09_083_van_augur():
    st = match(player(0, BB_L, deck=list(DECK), characters=[ch("v", "OP09-083")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "v")
    _drain(st)
    assert _cost(st, 1, "x") == 2 and _inst(st, 0, "v").rested
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("v", "OP09-083", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "v")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op09_084_catarina_devon():
    st = match(player(0, BB_L, characters=[ch("c", "OP09-084")]), player(1, OPP))
    assert _activate(st, "c")
    _pick(st, ["opt:2"])
    assert "blocker" in keywords(st, 0, "c")
    assert not _activate(st, "c")
    st = match(player(0, LEADER, characters=[ch("c", "OP09-084")]), player(1, OPP))
    assert not _activate(st, "c")


def test_op09_085_moria():
    tb = "V:2:2000:Thriller Bark Pirates"
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-085"], trash=[tb, "V:3:3000:Thriller Bark Pirates"]),
               player(1, OPP))
    play(st, 0, "OP09-085")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if o.endswith(tb)])
    _drain(st)
    p = st.player(0)
    assert tb in _cids(st, 0) and next(c for c in p.characters if c.card_id == tb).rested


def test_op09_086_burgess():
    st = match(player(0, BB_L, trash=["V:1:1000"] * 9, characters=[ch("b", "OP09-086")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _drain(st)
    assert "b" in _ids(st, 0)
    st.turn_seat = 0
    assert power(st, 0, "b") == 7000


def test_op09_087_pudding():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP09-087"]), player(1, OPP, hand=["V:1:1000"] * 5))
    play(st, 0, "OP09-087")
    _drain(st)
    assert len(st.player(1).hand) == 4
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP09-087"]), player(1, OPP, hand=["V:1:1000"] * 4))
    play(st, 0, "OP09-087")
    _drain(st)
    assert len(st.player(1).hand) == 4


def test_op09_088_shiryu():
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:2:2000", "V:3:3000"], characters=[ch("s", "OP09-088", don_attached=1)]),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _pick(st, ["hand:0:V:2:2000", "hand:0:V:3:3000"])
    assert st.player(0).hand == ["V:1:1000", "V:1:1000"]


def test_op09_089_stronger():
    st = match(player(0, BB_L, deck=list(DECK), hand=["V:2:2000"], characters=[ch("s", "OP09-089")]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "s")
    _pick(st, ["hand:0:V:2:2000", "x"])
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"] and "OP09-089" in st.player(0).trash and _cost(st, 1, "x") == 3


def test_op09_090_doc_q():
    st = match(player(0, BB_L, characters=[ch("q", "OP09-090")]), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    assert _activate(st, "q")
    _drain(st)
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("q", "OP09-090", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "q")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op09_091_shot():
    st = match(player(0, LEADER, characters=[ch("s", "OP09-091")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s")


def test_op09_092_teach():
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:9:9000"], characters=[ch("t", "OP09-092")]),
               player(1, OPP, hand=["V:1:1000"] * 4))
    assert _activate(st, "t")
    _pick(st, ["hand:0:V:9:9000"])
    _drain(st)
    assert st.player(0).hand.count("V:1:1000") == 2 and "V:9:9000" not in st.player(0).hand
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:9:9000", "V:9:9000"], characters=[ch("t", "OP09-092")]),
               player(1, OPP, hand=["V:1:1000"] * 4))
    assert not _activate(st, "t")


def test_op09_093_teach():
    st = match(player(0, BB_L, don_active=10, don_given=10, hand=["OP09-093"]),
               player(1, "OP09-001", characters=[ch("x", "OP09-091"), ch("y", "V:2:2000")]))
    play(st, 0, "OP09-093")
    _drain(st)
    t = _ids(st, 0)[0]
    assert "blocker" in keywords(st, 0, t)
    assert _activate(st, t)
    _pick(st, ["leader", "x"])
    _drain(st)
    assert st.player(1).leader_effects_negated and effects_negated_now(st, 1, "x", catalog)
    st.turn_seat = 1
    assert not can_attack(st, 1, "x") and can_attack(st, 1, "y")
    st = match(player(0, BB_L, characters=[ch("t", "OP09-093")]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    assert not _activate(st, "t")


def test_op09_094_vanilla():
    assert ready("OP09-094")


def test_op09_095_lafitte():
    deck = [BB, "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, characters=[ch("l", "OP09-095")]), player(1, OPP))
    assert _activate(st, "l")
    _pick(st, ["don"])
    _search_pick(st, [BB])
    assert st.player(0).hand == [BB] and _inst(st, 0, "l").rested and st.player(0).don_active == 0


def test_op09_096_my_era():
    deck = ["OP09-096", BB, "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck), hand=["OP09-096"]), player(1, OPP))
    play(st, 0, "OP09-096")
    _to_choice(st)
    assert _search_options(st) == [BB]
    _search_pick(st, [BB])
    _drain(st)
    p = st.player(0)
    assert p.hand == [BB] and p.trash.count("OP09-096") == 2 and "V:1:1000" in p.trash
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP09-096")
    _to_choice(st)
    assert _search_options(st) == [BB]


def test_op09_097_dark_water():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP09-097"]), player(1, "OP09-001", characters=[ch("a", "V:4:5000")]),
               turn_seat=1)
    _counter(st, "OP09-097")
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(1).leader_effects_negated and power(st, 1, "leader") == 1000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "OP09-091")]))
    take_trigger(st, 0, "OP09-097")
    _pick(st, ["x"])
    assert effects_negated_now(st, 1, "x", catalog)


def test_op09_098_black_hole():
    st = match(player(0, BB_L, don_active=4, don_given=4, hand=["OP09-098"]),
               player(1, OPP, characters=[ch("x", "OP09-091"), ch("y", "V:5:5000")]))
    play(st, 0, "OP09-098")
    _pick(st, ["x"])
    _drain(st)
    assert _ids(st, 1) == ["y"]
    st = match(player(0, BB_L, don_active=4, don_given=4, hand=["OP09-098"]), player(1, OPP, characters=[ch("y", "V:5:5000")]))
    play(st, 0, "OP09-098")
    _pick(st, ["y"])
    _drain(st)
    assert _ids(st, 1) == ["y"] and effects_negated_now(st, 1, "y", catalog)
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP09-098")
    _pick(st, ["leader"])
    assert st.player(1).leader_effects_negated


def test_op09_099_beehive():
    deck = [BB, "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, deck=deck, hand=["V:9:9000"], stages=[ch("b", "OP09-099")]), player(1, OPP))
    assert _activate(st, "b")
    _pick(st, ["hand:0:V:9:9000"])
    _search_pick(st, [BB])
    p = st.player(0)
    assert p.hand == [BB] and p.stages[0].rested and "V:9:9000" in p.trash


# ---------------------------------------------------------------- yellow
def test_op09_100_karasu():
    st = match(player(0, RA_L, life=["V:1:1000"], characters=[]), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "OP09-100")
    _drain(st)
    assert "OP09-100" in _cids(st, 0) and "blocker" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, RA_L, life=["V:1:1000"] * 2), player(1, OPP, life=["V:1:1000"] * 4))
    take_trigger(st, 0, "OP09-100")
    _drain(st)
    assert _cids(st, 0) == []


def test_op09_101_kuzan():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-101"]),
               player(1, OPP, hand=["V:1:1000", "V:2:2000"], life=["V:9:9000"], characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP09-101")
    _to_choice(st)
    assert _options(st) == ["x"] or "x" in _options(st)
    _pick(st, ["x", "life:top"])
    _drain(st)
    p1 = st.player(1)
    assert _ids(st, 1) == ["y"] and "V:3:3000" in p1.life and len(p1.hand) == 1


def test_op09_102_dr_clover():
    deck = [TRIG, "V:1:1000", "V:2:2000"] + ["V:1:1000"] * 5
    st = match(player(0, ROBIN_L, don_active=1, don_given=1, deck=list(deck), hand=["OP09-102"]), player(1, OPP))
    play(st, 0, "OP09-102")
    _to_choice(st)
    assert _search_options(st) == [TRIG]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck), hand=["OP09-102"]), player(1, OPP))
    play(st, 0, "OP09-102")
    _drain(st)
    assert st.pending_search is None and st.player(0).hand == []


def test_op09_103_koala():
    st = match(player(0, LEADER, don_active=6, don_given=6, deck=list(DECK), life=["V:9:9000", "V:8:8000"], hand=["OP09-103", RA]),
               player(1, OPP))
    play(st, 0, "OP09-103")
    _pick(st, ["life:top", f"hand:0:{RA}"])
    _drain(st)
    p = st.player(0)
    assert RA in _cids(st, 0) and "V:9:9000" in p.hand and "V:1:1000" in p.hand
    st = match(player(0, LEADER, don_active=6, don_given=6, deck=list(DECK), life=["V:9:9000", "V:8:8000"], hand=["OP09-103"]),
               player(1, OPP))
    play(st, 0, "OP09-103")
    _pick(st, ["life:top"])
    _drain(st)
    assert st.player(0).hand == ["V:9:9000"]


def test_op09_104_sabo():
    st = match(player(0, LEADER, don_active=7, don_given=7, life=["V:9:9000", "V:8:8000"], hand=["OP09-104", RA]), player(1, OPP))
    play(st, 0, "OP09-104")
    _pick(st, [f"hand:0:{RA}", "life:top"])
    _drain(st)
    p = st.player(0)
    assert RA in p.hand and len(p.life) == 2
    st = match(player(0, LEADER, don_active=7, don_given=7, life=["V:9:9000"], hand=["OP09-104"]), player(1, OPP))
    play(st, 0, "OP09-104")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).life == ["V:9:9000"]


def test_op09_104_trigger():
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP09-104")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, "OP14-020", deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP09-104")
    _drain(st)
    assert st.player(0).hand == []


def test_op09_105_sanji():
    st = match(player(0, EGG_L, deck=["V:7:7000"] + list(DECK), hand=["V:2:2000", "V:3:3000", "V:4:4000"], life=["V:9:9000"]),
               player(1, OPP))
    take_trigger(st, 0, "OP09-105")
    _pick(st, ["hand:0:V:2:2000", "hand:0:V:3:3000"])
    _drain(st)
    p = st.player(0)
    assert p.life[0] == "V:7:7000" and p.hand == ["V:4:4000"]


def test_op09_106_olvia():
    st = match(player(0, ROBIN_L, don_active=1, don_given=1, hand=["OP09-106"]), player(1, OPP))
    play(st, 0, "OP09-106")
    _drain(st)
    assert power(st, 0, "leader") == 8000
    st = match(player(0, ROBIN_L, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP09-106")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP09-106")
    _drain(st)
    assert st.player(0).hand == []


def test_op09_107_robin():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP09-107"]), player(1, OPP, life=["V:1:1000", "V:2:2000", "V:3:3000"]))
    play(st, 0, "OP09-107")
    _drain(st)
    assert st.player(1).life == ["V:2:2000", "V:3:3000"]
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP09-107"]), player(1, OPP, life=["V:1:1000", "V:2:2000"]))
    play(st, 0, "OP09-107")
    _drain(st)
    assert len(st.player(1).life) == 2
    st = match(player(0, LEADER, hand=["V:3:3000"]), player(1, OPP))
    take_trigger(st, 0, "OP09-107")
    _pick(st, ["hand:0:V:3:3000"])
    assert "V:3:3000" in _cids(st, 0)


def test_op09_108_kuma():
    st = match(player(0, RA_L, life=["V:1:1000"]), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "OP09-108")
    _drain(st)
    assert _cids(st, 0) == ["OP09-108"]


def test_op09_109_saul():
    st = match(player(0, ROBIN_L), player(1, OPP))
    take_trigger(st, 0, "OP09-109")
    _drain(st)
    assert _cids(st, 0) == ["OP09-109"] and "blocker" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP09-109")
    _drain(st)
    assert _cids(st, 0) == []


def test_op09_110_pierre():
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(DECK), hand=["OP09-110", "V:5:5000", "V:6:6000"]), player(1, OPP))
    play(st, 0, "OP09-110")
    _pick(st, ["hand:0:V:5:5000", "hand:0:V:6:6000"])
    _drain(st)
    assert st.player(0).hand == ["V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP09-110")
    _drain(st)
    assert "OP09-110" in _cids(st, 0)


def test_op09_111_brook():
    st = match(player(0, EGG_L), player(1, OPP, hand=["V:1:1000"] * 6))
    take_trigger(st, 0, "OP09-111")
    _drain(st)
    assert len(st.player(1).hand) == 4
    st = match(player(0, EGG_L), player(1, OPP, hand=["V:1:1000"] * 5))
    take_trigger(st, 0, "OP09-111")
    _drain(st)
    assert len(st.player(1).hand) == 5


def test_op09_112_belo_betty():
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=list(DECK), life=["V:1:1000"] * 2, hand=["OP09-112"]), player(1, OPP))
    play(st, 0, "OP09-112")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=list(DECK), life=["V:1:1000"] * 3, hand=["OP09-112"]), player(1, OPP))
    play(st, 0, "OP09-112")
    _drain(st)
    assert st.player(0).hand == []
    st = match(player(0, RA_L, life=["V:1:1000"]), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "OP09-112")
    _drain(st)
    assert _cids(st, 0) == ["OP09-112"]


def test_op09_113_vanilla():
    assert ready("OP09-113")


def test_op09_114_lindbergh():
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000"] * 2, hand=["OP09-114"]),
               player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    play(st, 0, "OP09-114")
    _drain(st)
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000"] * 3, hand=["OP09-114"]),
               player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP09-114")
    _drain(st)
    assert _ids(st, 1) == ["x"]
    st = match(player(0, LEADER, life=["V:1:1000"]), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "OP09-114")
    _drain(st)
    assert _cids(st, 0) == ["OP09-114"]


def test_op09_115_ice_age_trident():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP09-115"]),
               player(1, OPP, characters=[ch("x", TRIG), ch("y", "V:2:2000")]))
    play(st, 0, "OP09-115")
    _drain(st)
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP09-115")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op09_116_dont_underestimate_miracles():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP09-116"]), player(1, OPP, characters=[ch("a", "V:4:5000")]), turn_seat=1)
    _counter(st, "OP09-116")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER, hand=[RA]), player(1, OPP))
    take_trigger(st, 0, "OP09-116")
    _pick(st, [f"hand:0:{RA}"])
    assert RA in _cids(st, 0)


def test_op09_117_dereshi():
    deck = [TRIG, "OP09-115", "OP09-117", "V:1:1000", "V:2:2000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=list(deck), hand=["OP09-117"]), player(1, OPP))
    play(st, 0, "OP09-117")
    _to_choice(st)
    assert sorted(_search_options(st)) == sorted([TRIG, "OP09-115"])
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP09-117")
    _drain(st)
    assert len(st.player(0).hand) == 1
