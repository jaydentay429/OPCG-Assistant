"""OP-02 black cards (leader 093; OP02-094 to OP02-119, 121) run in script mode."""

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
    _activate,
    _counter,
    _drain,
    _inst,
    _ko_by_battle,
    _options,
    _pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
SMOKER_L = "OP02-093"
DECK = ["V:1:5000"] * 20


def test_all_op02_black_ready():
    for n in [*range(93, 120), 121]:
        assert ready(f"OP02-{n:03d}"), n


def _cost(st, seat, iid):
    from battle.engine import effective_character_cost

    return effective_character_cost(st, seat, _inst(st, seat, iid), catalog)


def _attack(st, attacker, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def test_op02_093_smoker_leader():
    st = match(player(0, SMOKER_L, leader_don=1), player(1, OPP, characters=[ch("x", "V:1:5000"), ch("y", "V:1:5000")]))
    assert _activate(st, "leader")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 0 and power(st, 0, "leader") == 7000 and not _activate(st, "leader")
    st = match(player(0, SMOKER_L, leader_don=1), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    assert _activate(st, "leader")
    _pick(st, ["x"])
    assert power(st, 0, "leader") == 6000
    st = match(player(0, SMOKER_L), player(1, OPP))
    assert not _activate(st, "leader")


def test_op02_094_isuka():
    st = match(player(0, LEADER, characters=[ch("i", "OP02-094", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    attack_unblocked(st, 0, "i", "x")
    _drain(st)
    assert not st.player(1).characters and not _inst(st, 0, "i").rested


def test_op02_095_onigumo():
    st = match(player(0, LEADER, characters=[ch("o", "OP02-095")]), player(1, OPP, characters=[ch("x", "V:0:1000")]))
    assert "banish" in keywords(st, 0, "o")
    st = match(player(0, LEADER, characters=[ch("o", "OP02-095")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert "banish" not in keywords(st, 0, "o")


def test_op02_096_kuzan():
    st = match(player(0, LEADER, don_active=4, deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP02-096")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, characters=[ch("k", "OP02-096")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "k")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 1


def test_op02_097_vanilla():
    assert ready("OP02-097") and ready("OP02-107") and ready("OP02-109") and ready("OP02-116")


def test_op02_098_koby():
    st = match(player(0, LEADER, don_active=3, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP02-098")
    _pick(st, ["V:1:1000", "x"])
    assert not st.player(1).characters


def test_op02_099_sakazuki():
    st = match(player(0, LEADER, don_active=6, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP02-099")
    _pick(st, ["V:1:1000", "x"])
    assert not st.player(1).characters


def test_op02_100_jango():
    st = match(player(0, LEADER, characters=[ch("j", "OP02-100", rested=True), ch("f", "OP02-111")]), player(1, OPP))
    _ko_by_battle(st, "j")
    assert "j" in [c.iid for c in st.player(0).characters]
    st = match(player(0, LEADER, characters=[ch("j", "OP02-100", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "j")
    assert not st.player(0).characters


def test_op02_101_strawberry():
    st = match(player(0, LEADER, characters=[ch("s", "OP02-101")]), player(1, OPP, characters=[ch("b", "OP02-108"), ch("x", "V:0:1000")]))
    _attack(st, "s")
    _drain(st)
    assert "b" not in {a.get("blocker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "block"}
    st = match(player(0, LEADER, characters=[ch("s", "OP02-101")]), player(1, OPP, characters=[ch("b", "OP02-108")]))
    _attack(st, "s")
    _drain(st)
    assert "b" in {a.get("blocker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "block"}


def test_op02_102_smoker():
    st = match(player(0, LEADER, characters=[ch("s", "OP02-102")]), player(1, OPP, don_active=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["s"])
    assert st.player(0).characters
    st = match(player(0, LEADER, characters=[ch("s", "OP02-102")]), player(1, OPP, characters=[ch("x", "V:0:1000")]))
    _attack(st, "s")
    _drain(st)
    assert power(st, 0, "s") == 6000


def test_op02_103_sengoku():
    st = match(player(0, LEADER, characters=[ch("s", "OP02-103", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "s")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 3


def test_op02_104_sentomaru():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP02-104")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP02-104"]


def test_op02_105_tashigi():
    st = match(player(0, LEADER, characters=[ch("t", "OP02-105", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "t")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 2


def test_op02_106_tsuru():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP02-106")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 3


def test_op02_107_vanilla():
    assert ready("OP02-107")


def test_op02_108_blocker():
    st = match(player(0, LEADER, characters=[ch("r", "OP02-108")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "r")


def test_op02_109_vanilla():
    assert ready("OP02-109")


def test_op02_110_hina():
    st = match(player(0, LEADER, characters=[ch("h", "OP02-110")]), player(1, OPP, characters=[ch("a", "V:9:9000"), ch("x", "V:6:5000")]),
               turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    _drain(st)
    act(st, 0, {"type": "block", "blocker_iid": "h"})
    _pick(st, ["x"])
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    _drain(st)
    assert not any(a["type"] == "attack" and a["attacker_iid"] == "x" for a in legal_actions(st, 1, catalog))


def test_op02_111_fullbody():
    st = match(player(0, LEADER, characters=[ch("f", "OP02-111"), ch("j", "OP02-100")]), player(1, OPP))
    _attack(st, "f")
    _drain(st)
    assert power(st, 0, "f") == 6000


def test_op02_112_bellmere():
    st = match(player(0, LEADER, characters=[ch("b", "OP02-112")]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    assert _activate(st, "b")
    _pick(st, ["x", "leader"])
    assert _cost(st, 1, "x") == 2 and power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, characters=[ch("b", "OP02-112")]), player(1, OPP))
    assert _activate(st, "b")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op02_113_helmeppo():
    st = match(player(0, LEADER, characters=[ch("h", "OP02-113")]), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    _attack(st, "h")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 0 and power(st, 0, "h") == 5000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP02-113")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP02-113"]


def test_op02_114_borsalino():
    st = match(player(0, LEADER, characters=[ch("b", "OP02-114")]), player(1, OPP, don_active=5, hand=["OP15-100"]), turn_seat=1)
    assert power(st, 0, "b") == 6000 and "blocker" in keywords(st, 0, "b")
    play(st, 1, "OP15-100")
    _pick(st, ["b"])
    assert st.player(0).characters
    st = match(player(0, LEADER, characters=[ch("b", "OP02-114")]), player(1, OPP))
    assert power(st, 0, "b") == 5000


def test_op02_115_garp():
    st = match(player(0, LEADER, characters=[ch("g", "OP02-115", don_attached=2)]), player(1, OPP, characters=[ch("x", "V:0:5000")]))
    _attack(st, "g")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op02_116_vanilla():
    assert ready("OP02-116")


def test_op02_117_ice_age():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:6:5000")]))
    play(st, 0, "OP02-117")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 1
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    take_trigger(st, 0, "OP02-117")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op02_118_yasakani():
    st = match(player(0, LEADER, don_active=1, hand=["OP02-118", "V:1:1000"], characters=[ch("c", "V:1:1000", rested=True)]),
               player(1, OPP, characters=[ch("a", "V:9:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "c"})
    _drain(st)
    if st.phase == "block":
        act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP02-118"]
    act(st, 0, ev[0])
    _pick(st, ["V:1:1000", "c"])
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    _drain(st)
    assert [c.iid for c in st.player(0).characters] == ["c"]
    assert not st.player(0).characters[0].battle_ko_shields and not st.player(0).characters[0].effect_ko_shields
    st = match(player(0, LEADER), player(1, OPP))
    st.player(1).stages.append(ch("s", "OP02-024"))
    take_trigger(st, 0, "OP02-118")
    _pick(st, ["s"])
    assert not st.player(1).stages


def test_op02_119_meteor_volcano():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP02-119")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP02-119")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2


def test_op02_121_kuzan():
    st = match(player(0, LEADER, don_active=10), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:8:5000")]))
    play(st, 0, "OP02-121")
    _to_choice(st)
    assert "x" in _options(st) and "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"] and _cost(st, 1, "y") == 3
    st.player(0).characters = []
    assert _cost(st, 1, "y") == 8


def test_op02_helpers_used():
    assert choose and _counter and _options
