"""OP-07 black and yellow cards (leaders 079, 097; OP07-080 to OP07-096, OP07-098 to OP07-119) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
    catalog,
    ch,
    choose,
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
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
EGG_L = "VL:5000:Egghead"
VEGA = "OP07-097"
CPC = "V:2:2000:CP9"
DECK = ["V:1:5000"] * 10


def _cost(st, seat, iid):
    from battle.engine import effective_character_cost

    return effective_character_cost(st, seat, _inst(st, seat, iid), catalog)


def test_all_op07_black_yellow_ready():
    for n in range(79, 120):
        assert ready(f"OP07-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op07_079_lucci_leader():
    st = match(player(0, "OP07-079", deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["x"])
    assert len(st.player(0).trash) == 2 and _cost(st, 1, "x") == 2


def test_op07_097_vegapunk_leader():
    st = match(player(0, VEGA, don_active=1, don_given=1, hand=["V:5:6000:Egghead"]), player(1, OPP))
    assert not can_attack(st, 0, "leader")
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "don")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _pick(st, ["hand:0:V:5:6000:Egghead"])
    p = st.player(0)
    assert p.life[0] == "V:5:6000:Egghead" and p.life_face and p.life_face[0]


def test_op07_097_play_but_not_event():
    st = match(player(0, VEGA, don_active=1, don_given=1, hand=["VE:1:Egghead", "V:5:6000:Egghead"]), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "don")
    _to_choice(st)
    choose(st, 0, "opt:0")
    _to_choice(st)
    assert _options(st) == ["hand:1:V:5:6000:Egghead"]
    _pick(st, ["hand:1:V:5:6000:Egghead"])
    assert [c.card_id for c in st.player(0).characters] == ["V:5:6000:Egghead"]


# ---------------------------------------------------------------- black
def test_op07_080_kaku():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP07-080"], trash=[CPC, CPC]),
               player(1, OPP, characters=[ch("x", "V:5:3000")]))
    play(st, 0, "OP07-080")
    _pick(st, ["x"])
    assert st.player(0).trash == [] and _cost(st, 1, "x") == 2


def test_op07_081_kalifa():
    st = match(player(0, LEADER, characters=[ch("k", "OP07-081", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:3000")]))
    assert _cost(st, 1, "x") == 4
    _inst(st, 0, "k").don_attached = 0
    assert _cost(st, 1, "x") == 5


def test_op07_082_john():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-082"], deck=list(DECK)),
               player(1, OPP, characters=[ch("x", "V:5:3000")]))
    play(st, 0, "OP07-082")
    _pick(st, ["x"])
    assert len(st.player(0).trash) == 2 and _cost(st, 1, "x") == 4


def test_op07_083_moria():
    tb = "V:1:1000:Thriller Bark Pirates"
    st = match(player(0, LEADER, trash=[tb] * 4, characters=[ch("m", "OP07-083")]), player(1, OPP))
    assert _activate(st, "m")
    _drain(st)
    from harness import keywords

    assert "banish" in keywords(st, 0, "m") and power(st, 0, "m") == 6000 and st.player(0).trash == []


def test_op07_084_blocker():
    assert ready("OP07-084")


def test_op07_085_stussy_can_trash_itself():
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP07-085"]), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "OP07-085")
    _to_choice(st)
    s = _options(st)[0]
    _pick(st, [s, "x"])
    assert st.player(0).characters == [] and st.player(1).characters == []


def test_op07_086_spandam():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-086"], deck=list(DECK)),
               player(1, OPP, characters=[ch("x", "V:5:3000")]))
    play(st, 0, "OP07-086")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 3


def test_op07_087_baskerville():
    st = match(player(0, LEADER, characters=[ch("b", "OP07-087")]), player(1, OPP, characters=[ch("x", "V:0:1000")]))
    assert power(st, 0, "b") == 6000
    st.player(1).characters = [ch("x", "V:1:1000")]
    assert power(st, 0, "b") == 3000


def test_op07_088_hattori():
    st = match(player(0, "VL:5000::Rob Lucci", don_active=1, don_given=1, hand=["OP07-088"]), player(1, OPP))
    play(st, 0, "OP07-088")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op07_089_vanilla():
    assert ready("OP07-089")


def test_op07_090_morgans():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-090"]),
               player(1, OPP, hand=["V:1:1000", "V:2:2000"], deck=["V:3:3000", *DECK]))
    play(st, 0, "OP07-090")
    _drain(st)
    o = st.player(1)
    assert len(o.trash) == 1 and len(o.hand) == 2 and "V:3:3000" in o.hand


def test_op07_091_luffy_any_number():
    big = "V:4:4000"
    st = match(player(0, LEADER, trash=[big] * 7 + ["V:3:3000"], characters=[ch("l", "OP07-091")]),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _to_choice(st)
    choose(st, 0, "x")
    _to_choice(st)
    assert _options(st) == [f"count:{i}" for i in range(8)]
    choose(st, 0, "count:6")
    p = st.player(0)
    assert "V:2:2000" in st.player(1).trash and power(st, 0, "l") == 8000
    assert p.trash == [big, "V:3:3000"] and p.deck[-6:] == [big] * 6


def test_op07_092_joseph():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-092"], trash=[CPC, CPC]),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "OP07-092")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op07_093_lucci():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP07-093"], trash=["V:1:1000"] * 3),
               player(1, OPP, hand=["V:2:2000"], trash=["V:7:7000", "V:8:8000"]))
    play(st, 0, "OP07-093")
    _to_choice(st)
    while st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, _options(st)[0])
        _to_choice(st)
    assert _options(st) == ["otrash:0:V:7:7000", "otrash:1:V:8:8000", "otrash:2:V:2:2000"]
    choose(st, 0, "otrash:1:V:8:8000")
    o = st.player(1)
    assert o.deck[-1] == "V:8:8000" and "V:8:8000" not in o.trash and st.player(0).trash == []


def test_op07_094_shave():
    st = match(player(0, LEADER, hand=["OP07-094"], trash=["V:1:1000"] * 10, characters=[ch("c", CPC)]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP07-094")
    _pick(st, ["leader", "c"])
    assert power(st, 0, "leader") == 7000 and CPC in st.player(0).hand
    st = match(player(0, LEADER, characters=[ch("c", "V:1:1000")]), player(1, OPP))
    take_trigger(st, 0, "OP07-094")
    _pick(st, ["c"])
    assert "V:1:1000" in st.player(0).hand


def test_op07_095_iron_body():
    st = match(player(0, LEADER, hand=["OP07-095"], trash=["V:1:1000"] * 10), player(1, OPP, characters=[ch("x", "V:3:9000")]),
               turn_seat=1)
    st.player(0).don_active = 2
    _counter(st, "OP07-095")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 11000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-095")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op07_096_tempest_kick():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-096"], trash=["V:1:1000"] * 10),
               player(1, OPP, characters=[ch("x", "V:5:3000")]))
    play(st, 0, "OP07-096")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 2 and len(st.player(0).hand) == 1
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP07-096")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op07_118_sabo():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP07-118", "V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:3:3000")]))
    play(st, 0, "OP07-118")
    _pick(st, ["hand:0:V:1:1000", "x", "y"])
    assert st.player(1).characters == []


# ---------------------------------------------------------------- yellow
def test_op07_098_atlas():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("a", "OP07-098", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "a")
    assert "a" in _ids(st, 0)
    st = match(player(0, VEGA), player(1, OPP))
    take_trigger(st, 0, "OP07-098")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP07-098"]


def test_op07_099_usopp_trigger():
    st = match(player(0, EGG_L), player(1, OPP))
    take_trigger(st, 0, "OP07-099")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op07_100_edison():
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"] * 2, hand=["OP07-100", "V:1:1000", "V:1:1000"]),
               player(1, OPP))
    play(st, 0, "OP07-100")
    _drain(st)
    assert len(st.player(0).hand) == 2 and len(st.player(0).trash) == 2
    st = match(player(0, VEGA), player(1, OPP))
    take_trigger(st, 0, "OP07-100")
    _drain(st)
    assert len(st.player(0).characters) == 1


def test_op07_101_shaka_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-101")
    _drain(st)
    assert st.player(0).characters == []
    st = match(player(0, VEGA), player(1, OPP))
    take_trigger(st, 0, "OP07-101")
    _drain(st)
    assert len(st.player(0).characters) == 1


def test_op07_102_jinbe_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP07-102")
    _pick(st, ["x"])
    assert "V:4:4000" in st.player(1).hand and "OP07-102" in st.player(0).hand


def test_op07_103_chopper_trigger():
    from harness import keywords

    st = match(player(0, LEADER, characters=[ch("e", "V:2:2000:Egghead")]), player(1, OPP))
    take_trigger(st, 0, "OP07-103")
    _pick(st, ["e"])
    assert "blocker" in keywords(st, 0, "e") and "OP07-103" in st.player(0).hand


def test_op07_104_robin_trigger():
    st = match(player(0, EGG_L), player(1, OPP))
    take_trigger(st, 0, "OP07-104")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op07_105_pythagoras():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, trash=["V:4:5000:Egghead"], characters=[ch("p", "OP07-105", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "p")
    _drain(st)
    new = [c for c in st.player(0).characters if c.card_id == "V:4:5000:Egghead"]
    assert new and new[0].rested


def test_op07_106_fuza():
    st = match(player(0, LEADER, life=["V:1:1000"], characters=[ch("f", "OP07-106", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "f", "target_iid": "leader"})
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op07_107_franky_trigger():
    st = match(player(0, LEADER, life=[]), player(1, OPP))
    take_trigger(st, 0, "OP07-107")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP07-107"]
    st = match(player(0, LEADER, life=["V:1:1000"] * 3), player(1, OPP))
    take_trigger(st, 0, "OP07-107")
    _drain(st)
    assert st.player(0).characters == [] and "OP07-107" in st.player(0).trash


def test_op07_108_vanilla():
    assert ready("OP07-108")


def test_op07_109_luffy():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("l", "OP07-109")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "l")
    _pick(st, ["x"])
    assert st.player(1).characters == [] and len(st.player(0).hand) == 1
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("l", "OP07-109")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "l")
    _drain(st)
    assert "x" in _ids(st, 1) and len(st.player(0).hand) == 1


def test_op07_110_york():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP07-110"]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP07-110")
    _to_choice(st)
    choose(st, 0, "life:bottom")
    _pick(st, ["x"])
    assert len(st.player(0).life) == 3 and st.player(1).characters == []


def test_op07_111_lilith():
    deck = ["V:3:5000:Egghead:Lilith", "V:2:2000:Egghead", *DECK]
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-111"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-111")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:Egghead"]


def test_op07_112_lucy():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, deck=["V:9:9000", *DECK], characters=[ch("l", "OP07-112")]),
               player(1, OPP, characters=[ch("x", "V:4:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _to_choice(st)
    choose(st, 0, "life:top")
    _pick(st, ["x"])
    p = st.player(0)
    assert _inst(st, 1, "x").rested and p.life[0] == "V:9:9000" and len(p.life) == 2


def test_op07_113_zoro_trigger():
    st = match(player(0, EGG_L), player(1, OPP))
    take_trigger(st, 0, "OP07-113")
    _pick(st, ["leader"])
    assert st.player(1).leader_rested


def test_op07_114_brilliant_mind():
    deck = ["V:2:2000:Egghead", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-114"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-114")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:Egghead"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-114")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op07_115_re_quasar():
    st = match(player(0, LEADER, hand=["OP07-115"], life=["V:1:1000"] * 2), player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP07-115")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER, trash=["V:5:6000:Egghead"]), player(1, OPP))
    take_trigger(st, 0, "OP07-115")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["V:5:6000:Egghead"]


def test_op07_116_blaze_slice():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-116"]),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "OP07-116")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 6000 and _inst(st, 1, "x").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP07-116")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op07_117_egghead_stage():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("e", "V:5:6000:Egghead", rested=True)],
                      stages=[ch("s", "OP07-117")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "e").rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-117")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP07-117"]


def test_op07_119_ace():
    st = match(player(0, LEADER, don_active=10, don_given=10, life=["V:1:1000"], deck=["V:2:2000", *DECK], hand=["OP07-119"]),
               player(1, OPP))
    play(st, 0, "OP07-119")
    _drain(st)
    a = st.player(0).characters[0].iid
    assert len(st.player(0).life) == 2 and can_attack(st, 0, a)
    st = match(player(0, LEADER, don_active=10, don_given=10, life=["V:1:1000"] * 2, hand=["OP07-119"]), player(1, OPP))
    play(st, 0, "OP07-119")
    _drain(st)
    assert not can_attack(st, 0, st.player(0).characters[0].iid)
