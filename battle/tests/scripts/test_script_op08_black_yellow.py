"""OP-08 black and yellow cards (leader 098; OP08-078 to OP08-117) run in script mode."""

from __future__ import annotations

from harness import (
    act,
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
    _ids,
    _inst,
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

from battle.engine import effective_character_cost

LEADER = "VL:5000"
OPP = "VL:5000"
AKP_L = "VL:5000:Animal Kingdom Pirates"
AKP = "V:2:2000:Animal Kingdom Pirates"
BMP_L = "VL:5000:Big Mom Pirates"
SW_L = "VL:5000:Shandian Warrior"
SW = "V:3:3000:Shandian Warrior"
EGG = "V:1:1000:Egghead"
DECK = ["V:1:1000"] * 8


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _cost(st, seat, iid):
    return effective_character_cost(st, seat, _inst(st, seat, iid), catalog)


def test_all_op08_black_yellow_ready():
    for n in range(78, 118):
        assert ready(f"OP08-{n:03d}"), n


# ---------------------------------------------------------------- leader
def test_op08_098_kalgara_leader():
    st = match(player(0, "OP08-098", leader_don=1, don_active=2, don_given=3, life=["V:9:9000", "V:1:1000"], hand=[SW, "V:4:4000:Shandian Warrior"]),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _to_choice(st)
    assert _options(st) == [f"hand:0:{SW}"]
    _pick(st, [f"hand:0:{SW}"])
    _drain(st)
    p = st.player(0)
    assert SW in _cids(st, 0) and "V:9:9000" in p.hand and p.life == ["V:1:1000"]


def test_op08_098_kalgara_leader_zero_life():
    st = match(player(0, "OP08-098", leader_don=1, don_active=2, don_given=3, life=[], hand=[SW]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, [f"hand:0:{SW}"])
    _drain(st)
    assert SW in _cids(st, 0)


# ---------------------------------------------------------------- black
def test_op08_078_vanilla():
    assert ready("OP08-078")


def test_op08_079_kaido():
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP08-079", "V:1:1000"]),
               player(1, OPP, hand=["V:2:2000"], characters=[ch("x", "V:7:7000")]))
    play(st, 0, "OP08-079")
    _drain(st)
    k = _ids(st, 0)[0]
    assert _activate(st, k)
    _pick(st, ["hand:0:V:1:1000", "x"])
    _drain(st)
    assert _ids(st, 1) == [] and "V:7:7000" in st.player(1).trash and st.player(1).hand == []
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("k", "OP08-079")]),
               player(1, OPP, hand=["V:2:2000"], characters=[ch("x", "V:7:7000")]))
    assert _activate(st, "k")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert _ids(st, 1) == ["x"] and st.player(1).hand == ["V:2:2000"] and st.player(0).hand == []


def test_op08_080_queen():
    deck = ["OP08-080", AKP, "V:1:1000", "V:1:1000", "V:1:1000", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, hand=["OP08-080"]), player(1, OPP))
    play(st, 0, "OP08-080")
    _to_choice(st)
    assert _search_options(st) == [AKP]


def test_op08_081_guernica():
    cp = ["V:1:1000:CP9", "V:1:1000:CP0", "V:2:2000:CP9"]
    st = match(player(0, LEADER, trash=list(cp), characters=[ch("g", "OP08-081")]),
               player(1, OPP, characters=[ch("x", "V:0:1000"), ch("y", "V:1:1000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "g", "target_iid": "leader"})
    _to_choice(st)
    while st.pending_choice is not None:
        opts = _options(st)
        choose(st, 0, "x" if "x" in opts else opts[0])
        _to_choice(st)
    assert _ids(st, 1) == ["y"] and st.player(0).trash == []


def test_op08_082_sasaki():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("s", "OP08-082")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "s")
    _pick(st, ["don", "x"])
    assert _cost(st, 1, "x") == 3 and _inst(st, 0, "s").rested and st.player(0).don_active == 0


def test_op08_083_sheepshead():
    st = match(player(0, LEADER, characters=[ch("s", "OP08-083", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _cost(st, 1, "x") == 4
    st.turn_seat = 1
    assert _cost(st, 1, "x") == 5


def test_op08_084_jack():
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:9:9000"], characters=[ch("j", "OP08-084")]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _cost(st, 0, "j") == 11
    assert _activate(st, "j")
    _pick(st, ["hand:0:V:9:9000", "x"])
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).hand == ["V:1:1000"] and _inst(st, 0, "j").rested


def test_op08_085_jinbe():
    st = match(player(0, LEADER, characters=[ch("j", "OP08-085", don_attached=1), ch("b", "V:8:8000")]),
               player(1, OPP, characters=[ch("x", "V:4:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "j", "target_iid": "leader"})
    _pick(st, ["x"])
    assert _ids(st, 1) == []
    st = match(player(0, LEADER, characters=[ch("j", "OP08-085", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "j", "target_iid": "leader"})
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_op08_086_ginrummy():
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(DECK), hand=["OP08-086", "V:8:8000", "V:9:9000"]),
               player(1, OPP, characters=[ch("x", "V:0:1000")]))
    play(st, 0, "OP08-086")
    _pick(st, ["hand:0:V:8:8000", "hand:0:V:9:9000"])
    _drain(st)
    assert st.player(0).hand == ["V:1:1000", "V:1:1000"]


def test_op08_087_apoo():
    st = match(player(0, LEADER, characters=[ch("a", "OP08-087")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert "blocker" in keywords(st, 0, "a")
    assert _activate(st, "a")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 4
    assert not _activate(st, "a")


def test_op08_088_duval():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-088"], characters=[ch("c", "V:3:3000")]), player(1, OPP))
    play(st, 0, "OP08-088")
    _pick(st, ["c"])
    assert _cost(st, 0, "c") == 4
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _cost(st, 0, "c") == 4


def test_op08_089_vanilla():
    assert ready("OP08-089")


def test_op08_090_hamlet():
    smile = "V:2:2000:SMILE"
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-090"], trash=[smile, "V:3:3000:SMILE"]), player(1, OPP))
    play(st, 0, "OP08-090")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if o.endswith(smile)])
    _drain(st)
    assert smile in _cids(st, 0)


def test_op08_091_whos_who():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-091", "V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP08-091")
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert _ids(st, 1) == []
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP08-091")
    _pick(st, ["x"])
    assert _ids(st, 1) == []


def test_op08_092_page_one():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-092"], trash=["OP08-078"]), player(1, OPP))
    play(st, 0, "OP08-092")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if o.endswith("OP08-078")])
    _drain(st)
    assert "OP08-078" in _cids(st, 0)


def test_op08_093_drake():
    st = match(player(0, LEADER, characters=[ch("d", "OP08-093", don_attached=1)]), player(1, OPP))
    assert _cost(st, 0, "d") == 6
    st = match(player(0, LEADER, characters=[ch("d", "OP08-093")]), player(1, OPP))
    assert _cost(st, 0, "d") == 4


def test_op08_094_imperial_flame():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP08-094"], trash=["V:1:1000", "V:2:2000", "V:3:3000"]),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP08-094")
    _to_choice(st)
    while st.pending_choice is not None:
        opts = _options(st)
        choose(st, 0, "x" if "x" in opts else opts[0])
        _to_choice(st)
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).trash == ["OP08-094"]


def test_op08_095_iron_body():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP08-095"], trash=["V:1:1000"] * 10, characters=[ch("c", "V:1:1000")]),
               player(1, OPP))
    play(st, 0, "OP08-095")
    _pick(st, ["c"])
    st.turn_seat = 1
    assert power(st, 0, "c") == 3000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP08-095")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op08_096_peoples_dreams():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-096"], deck=["V:6:6000", *DECK]),
               player(1, OPP, characters=[ch("a", "V:4:5000")]), turn_seat=1)
    _counter(st, "OP08-096")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 10000 and "V:6:6000" in st.player(0).trash
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-096"], deck=["V:5:5000", *DECK]),
               player(1, OPP, characters=[ch("a", "V:4:5000")]), turn_seat=1)
    _counter(st, "OP08-096")
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_op08_097_heliceratops():
    st = match(player(0, AKP_L, don_active=3, don_given=3, hand=["OP08-097"]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP08-097")
    _pick(st, ["x", "x"])
    assert _ids(st, 1) == []
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP08-097")
    _pick(st, ["x"])
    assert _ids(st, 1) == []


# ---------------------------------------------------------------- yellow
def test_op08_099_vanilla():
    assert ready("OP08-099")


def test_op08_100_south_bird():
    deck = ["V:1:1000"] * 6 + ["OP05-117"] + DECK
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck), hand=["OP08-100"]), player(1, OPP))
    play(st, 0, "OP08-100")
    _search_pick(st, ["OP05-117"])
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP05-117"]


def test_op08_101_angel():
    st = match(player(0, BMP_L, deck=["V:7:7000", *DECK], life=["V:1:1000", "V:2:2000"], characters=[ch("a", "OP08-101")]), player(1, OPP))
    assert _activate(st, "a")
    _pick(st, ["life:top"])
    _drain(st)
    assert st.player(0).life == ["V:2:2000"] and "V:1:1000" in st.player(0).trash
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).life[0] == "V:7:7000"


def test_op08_102_opera():
    st = match(player(0, LEADER, don_active=6, don_given=6, life=["V:1:1000"] * 3, hand=["OP08-102", "V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP08-102")
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _to_choice(st)
    assert _options(st) == ["x"]


def test_op08_103_custard():
    st = match(player(0, LEADER, life=["V:9:9000", "V:1:1000"], characters=[ch("c", "OP08-103"), ch("d", "V:2:2000")]), player(1, OPP))
    assert _activate(st, "c")
    _pick(st, ["life:top", "d"])
    st.turn_seat = 1
    assert power(st, 0, "d") == 3000 and "V:9:9000" in st.player(0).hand


def test_op08_104_poire():
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:9:9000"]), player(1, OPP))
    take_trigger(st, 0, "OP08-104")
    _pick(st, ["hand:0:V:9:9000"])
    _drain(st)
    assert "OP08-104" in _cids(st, 0) and st.player(0).hand == ["V:1:1000"]


def test_op08_105_bonney():
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:9:9000"], characters=[ch("b", "OP08-105", don_attached=1)]),
               player(1, OPP, life=["V:1:1000", "V:2:2000"]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": None})
    act(st, 1, {"type": "pass_counter"})
    _to_choice(st)
    _pick(st, ["hand:0:V:9:9000"])
    _drain(st)
    assert len(st.player(0).hand) == 2 and "V:9:9000" in st.player(0).trash


def test_op08_105_trigger():
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:9:9000"]), player(1, OPP))
    take_trigger(st, 0, "OP08-105")
    _pick(st, ["hand:0:V:9:9000"])
    _drain(st)
    assert st.player(0).hand == ["V:1:1000", "V:1:1000"]


def test_op08_106_nami():
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=list(DECK), hand=["OP08-106", "OP08-105"]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP08-106")
    _to_choice(st)
    assert _options(st) == ["hand:0:OP08-105"]
    _pick(st, ["hand:0:OP08-105", "x"])
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).hand == ["V:1:1000"]


def test_op08_107_nitro():
    st = match(player(0, "OP08-058", characters=[ch("n", "OP08-107")]), player(1, OPP))
    assert _activate(st, "n")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op08_108_vanilla():
    assert ready("OP08-108")


def test_op08_109_noland():
    st = match(player(0, SW_L, don_active=5, don_given=5, deck=["V:7:7000", *DECK], life=["V:1:1000"], hand=["OP08-109"],
                      characters=[ch("k", "OP08-099")]), player(1, OPP))
    play(st, 0, "OP08-109")
    _drain(st)
    assert st.player(0).life[0] == "V:7:7000"
    st = match(player(0, SW_L, don_active=5, don_given=5, deck=list(DECK), life=["V:1:1000"], hand=["OP08-109"]), player(1, OPP))
    play(st, 0, "OP08-109")
    _drain(st)
    assert st.player(0).life == ["V:1:1000"]


def test_op08_110_wyper():
    deck = ["V:1:1000", "OP05-117", "V:1:1000", "V:1:1000", "V:1:1000", *DECK]
    st = match(player(0, LEADER, don_active=4, don_given=4, deck=deck, hand=["OP08-110"]), player(1, OPP))
    play(st, 0, "OP08-110")
    _search_pick(st, ["OP05-117"])
    _pick(st, ["hand:0:OP05-117"])
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP05-117"]


def test_op08_111_s_shark():
    st = match(player(0, LEADER, characters=[ch("s", "OP08-111", don_attached=1)]), player(1, OPP, characters=[ch("b", "OP08-087")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    blocks = [a for a in legal_actions(st, 1, catalog) if a["type"] == "block" and a.get("blocker_iid")]
    assert blocks == []
    st = match(player(0, LEADER, life=["V:1:1000"], hand=["V:9:9000"]), player(1, OPP))
    take_trigger(st, 0, "OP08-111")
    _pick(st, ["hand:0:V:9:9000"])
    _drain(st)
    assert _cids(st, 0) == ["OP08-111"]


def test_op08_112_s_snake():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-112"]),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("l", "OP08-118")]))
    play(st, 0, "OP08-112")
    _pick(st, ["x"])
    st.turn_seat = 1
    assert not can_attack(st, 1, "x")


def test_op08_113_s_bear():
    st = match(player(0, LEADER, life=["V:1:1000"], hand=["V:9:9000"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP08-113")
    _pick(st, ["hand:0:V:9:9000", "x"])
    _drain(st)
    assert _cids(st, 0) == ["OP08-113"] and _ids(st, 1) == []
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, hand=["V:9:9000"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP08-113")
    _pick(st, ["hand:0:V:9:9000"])
    _drain(st)
    assert _cids(st, 0) == [] and _ids(st, 1) == ["x"]


def test_op08_114_s_hawk():
    st = match(player(0, LEADER, life=["V:1:1000"], characters=[ch("h", "OP08-114", don_attached=1)]), player(1, OPP, life=["V:1:1000"] * 2))
    assert power(st, 0, "h") == 8000
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("h", "OP08-114", don_attached=1)]), player(1, OPP, life=["V:1:1000"] * 2))
    assert power(st, 0, "h") == 6000


def test_op08_115_earth_will_not_lose():
    st = match(player(0, SW_L, don_active=1, don_given=1, hand=["OP08-115"]), player(1, OPP, characters=[ch("a", "V:4:5000")]), turn_seat=1)
    _counter(st, "OP08-115")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:9:9000"]), player(1, OPP))
    take_trigger(st, 0, "OP08-115")
    _pick(st, ["hand:0:V:9:9000"])
    _drain(st)
    assert st.player(0).hand == ["V:1:1000", "V:1:1000"]


def test_op08_116_burn_bazooka():
    st = match(player(0, LEADER, don_active=2, don_given=2, life=["V:9:9000", "V:1:1000"], hand=["OP08-116", SW]),
               player(1, OPP, characters=[ch("a", "V:4:5000")]), turn_seat=1)
    _counter(st, "OP08-116")
    _pick(st, ["leader", "life:top", f"hand:0:{SW}"])
    _drain(st)
    p = st.player(0)
    assert power(st, 0, "leader") == 9000 and p.life[0] == SW and "V:9:9000" in p.hand


def test_op08_117_burn_blade():
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:9:9000"], hand=["OP08-117"]), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "OP08-117")
    _pick(st, ["life:top", "x"])
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).life == []
    st = match(player(0, LEADER, life=["V:9:9000"], hand=["V:2:2000"]), player(1, OPP))
    take_trigger(st, 0, "OP08-117")
    _pick(st, ["life:top", "hand:0:V:2:2000"])
    _drain(st)
    assert st.player(0).life == ["V:2:2000"] and st.player(0).hand == ["V:9:9000"]
