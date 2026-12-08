"""OP-11 black and yellow cards (OP11-082 to OP11-119) run in script mode."""

from __future__ import annotations

from harness import (
    act,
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
    _cids,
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

LEADER = "VL:5000"
OPP = "VL:5000"
NAVY_L = "VL:5000:Navy"
SHIRA_L = "OP11-022"
SN_L = "VL:5000:Supernovas"


def _opp_ko(st, target):
    st.turn_seat = 1
    opp = st.player(1)
    opp.don_active, opp.don_given = 6, 6
    play(st, 1, "OP15-100")
    _pick(st, [target])


def _attack_targets(st, iid):
    return sorted(a["target_iid"] for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a["attacker_iid"] == iid)


def test_all_op11_082_119_ready():
    for n in range(82, 120):
        assert ready(f"OP11-{n:03d}"), n


def test_op11_082_aramaki():
    st = match(player(0, NAVY_L, deck=["V:1:1000"] * 4, characters=[ch("a", "OP11-082"), ch("n", "V:3:3000:Navy")]),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert _activate(st, "a")
    _pick(st, ["a", "n"])
    assert "x" in _attack_targets(st, "n") and len(st.player(0).trash) == 3
    st = match(player(0, LEADER, deck=["V:1:1000"] * 4, characters=[ch("a", "OP11-082"), ch("n", "V:3:3000:Navy")]),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert _activate(st, "a")
    _pick(st, ["a", "n"])
    assert "x" not in _attack_targets(st, "n") and len(st.player(0).trash) == 3


def test_op11_083_caribou():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP11-083")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).trash == ["V:1:1000"]


def test_op11_084_kuzan():
    st = match(player(0, LEADER, don_active=4, don_given=4, deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP11-084")
    _drain(st)
    assert len(st.player(0).trash) == 3
    st = match(player(0, LEADER, characters=[ch("k", "OP11-084"), ch("n", "V:3:3000:Navy")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _pick(st, ["n"])
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    assert "x" in _attack_targets(st, "n")


def test_op11_085_orochi():
    st = match(player(0, LEADER, don_active=3, don_given=3, trash=["V:5:5000:SMILE", "V:6:6000:SMILE"]), player(1, OPP))
    play(st, 0, "OP11-085")
    _to_choice(st)
    assert len(_options(st)) == 1 and "V:5:5000:SMILE" in _options(st)[0]


def test_op11_086_coribou():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP11-086")
    _drain(st)
    st = match(player(0, LEADER, trash=["OP11-083"], characters=[ch("c", "OP11-086")]), player(1, OPP))
    assert _activate(st, "c")
    _pick(st, ["c"])
    assert _cids(st, 0) == ["OP11-083"]


def test_op11_087_vanilla():
    assert ready("OP11-087")


def test_op11_088_shu():
    st = match(player(0, LEADER, characters=[ch("s", "OP11-088")]), player(1, OPP, characters=[ch("a", "V:3:5000::a:Slash")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "s") == 10000
    st = match(player(0, LEADER, characters=[ch("s", "OP11-088")]), player(1, OPP, characters=[ch("a", "V:3:5000::a:Strike")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "s") == 5000


def test_op11_089_vanilla():
    assert ready("OP11-089")


def test_op11_090_briscola():
    st = match(player(0, LEADER, characters=[ch("b", "OP11-090")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_op11_091_berry_good():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, trash=["VE:1:x", "V:1:1000", "VE:2:x"]))
    play(st, 0, "OP11-091")
    _drain(st)
    assert st.player(1).trash == ["V:1:1000"] and sorted(st.player(1).deck[-2:]) == ["VE:1:x", "VE:2:x"]


def test_op11_092_helmeppo():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:8:8000:SWORD"], deck=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP11-092")
    _pick(st, ["hand:0:V:8:8000:SWORD"])
    assert "V:8:8000:SWORD" in _cids(st, 0) and st.player(0).hand == ["V:1:1000"]
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert "V:8:8000:SWORD" not in _cids(st, 0) and st.player(0).deck[-1] == "V:8:8000:SWORD"


def test_op11_093_vanilla():
    assert ready("OP11-093")


def test_op11_094_vanilla():
    assert ready("OP11-094")


def test_op11_095_garp():
    navy = ["V:1:1000:Navy"] * 3
    st = match(player(0, LEADER, don_active=8, don_given=9, don_rested=1, trash=list(navy), characters=[ch("b", "V:9:9000")]),
               player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "OP11-095")
    _pick(st, ["leader", "x"])
    assert st.player(0).leader_don == 1 and _ids(st, 1) == [] and st.player(0).trash == []
    st = match(player(0, LEADER, don_active=8, don_given=8, trash=list(navy)), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "OP11-095")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["x"]


def test_op11_096_ripper():
    st = match(player(0, LEADER, characters=[ch("r", "OP11-096"), ch("n", "OP11-093")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "r")
    st = match(player(0, LEADER, characters=[ch("r", "OP11-096")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "r")


def test_op11_097_losing_my_edge():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP11-097"], trash=["OP11-090"] + ["V:9:9000"] * 9), player(1, OPP), turn_seat=1)
    _counter(st, "OP11-097")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 6000 and st.player(0).hand == ["OP11-090"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP11-097"], trash=["OP11-090"] + ["V:9:9000"] * 7), player(1, OPP), turn_seat=1)
    _counter(st, "OP11-097")
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(0).hand == []


def test_op11_098_blue_hole():
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=["V:1:1000"] * 5), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    play(st, 0, "OP11-098")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and len(st.player(0).trash) == 4
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP11-098")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op11_099_navy_officer():
    deck = ["OP11-099", "V:2:2000:Navy", "V:3:3000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP11-099")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Navy"]
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Navy"] and st.player(0).deck == ["V:9:9000"]


def test_op11_100_otohime():
    st = match(player(0, SHIRA_L, don_active=1, don_given=1, life=["V:1:1000"] * 2, life_face=[True, False], deck=["V:2:2000"] * 3),
               player(1, OPP))
    play(st, 0, "OP11-100")
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"] and not st.player(0).life_face[0]


def test_op11_101_bege():
    st = match(player(0, LEADER, characters=[ch("b", "OP11-101"), ch("s", "V:5:6000:Supernovas")]), player(1, OPP))
    _opp_ko(st, "s")
    _drain(st)
    assert _ids(st, 0) == ["b"] and st.player(0).life[0] == "V:5:6000:Supernovas" and len(st.player(0).life) == 5


def test_op11_102_camie():
    st = match(player(0, LEADER, characters=[ch("c", "OP11-102"), ch("a", "V:3:3000")]),
               player(1, OPP, don_active=2, don_given=2, hand=["OP11-019"]))
    act(st, 0, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 1, catalog) if a.get("card_id") == "OP11-019"]
    act(st, 1, ev[0])
    for _ in range(6):
        if st.pending_choice is not None and st.pending_choice.seat == 1:
            choose(st, 1, st.pending_choice.options[0])
        elif st.pending_effect is not None:
            act(st, st.pending_effect.seat, {"type": "confirm_effect", "accept": True})
        else:
            break
    assert len(st.player(0).life) == 3 and len(st.player(1).life) == 3


def test_op11_103_long_jaw():
    st = match(player(0, SHIRA_L, life=["V:1:1000"] * 2, life_face=[True, False], characters=[ch("l", "OP11-103")]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "l")
    _pick(st, ["x"])
    assert _ids(st, 1) == [] and _inst(st, 0, "l").rested


def test_op11_104_shirley():
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000"] * 2, life_face=[True, False],
                      deck=["V:2:2000:Fish-Man Island", "V:3:3000", "V:4:4000", "V:9:9000"]), player(1, OPP))
    play(st, 0, "OP11-104")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Fish-Man Island"]


def test_op11_105_vanilla():
    assert ready("OP11-105")


def test_op11_106_zeus():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP11-106")
    _pick(st, ["life:bottom", "x"])
    assert len(st.player(0).life) == 3 and _ids(st, 1) == []


def test_op11_107_topknot():
    st = match(player(0, SHIRA_L, life=["V:1:1000"] * 2, life_face=[True, False], characters=[ch("t", "OP11-107")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "t")
    assert _activate(st, "t")
    _drain(st)
    _inst(st, 0, "t").rested = True
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "t").rested


def test_op11_108_neptune():
    st = match(player(0, SHIRA_L, don_active=5, don_given=5, life=["V:1:1000"] * 2, life_face=[True, False], hand=["V:1:1000"],
                      deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "OP11-108")
    _pick(st, ["hand:0:V:1:1000"])
    assert sorted(st.player(0).hand) == ["V:2:2000", "V:2:2000"] and not st.player(0).life_face[0]


def test_op11_109_pappag():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:2:2000"] * 3, characters=[ch("c", "OP11-102")]), player(1, OPP))
    play(st, 0, "OP11-109")
    _drain(st)
    assert st.player(0).hand == [] and len(st.player(0).trash) == 2
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "OP11-109")
    _drain(st)
    assert st.player(0).trash == []


def test_op11_110_fukaboshi():
    st = match(player(0, SHIRA_L, characters=[ch("f", "OP11-110")]), player(1, OPP))
    _opp_ko(st, "f")
    _drain(st)
    assert _ids(st, 0) == ["f"] and st.player(0).leader_rested
    st = match(player(0, LEADER, characters=[ch("f", "OP11-110")]), player(1, OPP))
    _opp_ko(st, "f")
    _drain(st)
    assert _ids(st, 0) == []


def test_op11_111_vanilla():
    assert ready("OP11-111")


def test_op11_112_megalo():
    st = match(player(0, SHIRA_L, characters=[ch("m", "OP11-112")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "m") == 6000
    st = match(player(0, SHIRA_L, characters=[ch("m", "OP11-112")]), player(1, OPP))
    assert power(st, 0, "m") == 2000


def test_op11_113_vanilla():
    assert ready("OP11-113")


def test_op11_114_red_hawk():
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"] * 2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP11-114")
    _pick(st, ["x"])
    assert _ids(st, 1) == [] and st.player(0).don_rested == 4
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"]), player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP11-114")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_op11_115_not_my_type():
    st = match(player(0, SHIRA_L, don_active=1, don_given=1, hand=["OP11-115"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP11-115")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    take_trigger(st, 0, "OP11-115")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_op11_116_ultramarine():
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("m", "V:3:3000")]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP11-116")
    _pick(st, ["x", "life:top"])
    assert st.player(1).life[0] == "V:6:6000" and st.player(1).life_face[0] and len(st.player(0).life) == 4


def test_op11_117_fish_man_island():
    st = match(player(0, SHIRA_L, life=["V:1:1000"] * 2, life_face=[False, False], stages=[ch("s", "OP11-117")],
                      characters=[ch("n", "V:3:3000:Neptunian"), ch("o", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "s")
    _to_choice(st)
    if _options(st) == ["life:top"]:
        choose(st, 0, "life:top")
        _to_choice(st)
    assert _options(st) == ["n"]
    choose(st, 0, "n")
    assert power(st, 0, "n") == 4000 and st.player(0).life_face[0]


def test_op11_118_luffy():
    st = match(player(0, LEADER, don_rested=1, don_given=1, hand=["V:1:1000"], characters=[ch("l", "OP11-118")]),
               player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert "rush" in keywords(st, 0, "l")
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _pick(st, ["hand:0:V:1:1000", "x", "l"])
    assert st.player(1).hand == ["V:4:4000"] and _inst(st, 0, "l").don_attached == 1


def test_op11_119_koby():
    st = match(player(0, LEADER, don_active=8, don_given=8, characters=[ch("c", "V:3:3000")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "OP11-119")
    _pick(st, ["c"])
    assert "x" in _attack_targets(st, "c")
    st = match(player(0, LEADER, trash=["V:1:1000", "V:2:2000"], characters=[ch("k", "OP11-119")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000 and st.player(0).trash == []
