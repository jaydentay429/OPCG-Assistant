"""OP-14 black and yellow cards (OP14-079 to OP14-120) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
    legal_actions,
    match,
    play,
    player,
    power,
    ready,
    take_trigger,
)

LEADER = "VL:5000"
OPP = "VL:5000"


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _ids(st, seat):
    return [c.iid for c in st.player(seat).characters]


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _rested(st, seat):
    return sorted(c.iid for c in st.player(seat).characters if c.rested)


def _attack_me(st, target="leader"):
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": target})


def _counter(st, cid, target="leader"):
    _attack_me(st, target)
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == cid]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])


def _activate(st, iid):
    for a in legal_actions(st, 0, catalog):
        if a["type"] == "activate_main" and a.get("source_iid") == iid:
            act(st, 0, a)
            return True
    return False


def _don_total(st, seat):
    p = st.player(seat)
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def _search_pick(st, want=None):
    for _ in range(10):
        if st.pending_search is None:
            break
        acts = legal_actions(st, 0, catalog)
        picks = [a for a in acts if a["type"] == "select_search" and not a.get("selected") and (want is None or a.get("card_id") in want)]
        rank = {"confirm_search": 0, "order_search_bottom": 1, "skip_search": 2}
        nxt = picks[0] if picks else min((a for a in acts if a["type"] in rank), key=lambda a: rank[a["type"]])
        act(st, 0, nxt)
    _drain(st)
    _drain(st)


def test_all_eb04_001_029_ready():
    for n in range(1, 30):
        assert ready(f"EB04-{n:03d}"), n


def test_eb04_001_bonney_leader():
    st = match(player(0, "EB04-001", life=["V:1:1000"]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, "EB04-001", life=["V:1:1000"] * 2), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "leader")
    _drain(st)
    assert power(st, 1, "x") == 2000 and len(st.player(0).life) == 1
SN_L = "VL:5000:Supernovas"


def _pick(st, want):
    for _ in range(12):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif pc is not None:
            nxt = next((w for w in want if w in pc.options), None)
            if nxt is None:
                choose(st, pc.seat, pc.options[0])
            else:
                want = list(want)
                want.remove(nxt)
                choose(st, pc.seat, nxt)
        else:
            return


FM_L = "VL:5000:Fish-Man"
DQ_L = "VL:5000:Donquixote Pirates"


def _ko_by_battle(st, target):
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", target)


BW_L = "VL:5000:Baroque Works"
TB_L = "VL:5000:Thriller Bark Pirates"
KUJA_L = "VL:5000:Kuja Pirates"


def test_all_op14_079_120_ready():
    for n in range(79, 121):
        assert ready(f"OP14-{n:03d}"), n


def test_op14_079_crocodile_leader():
    st = match(player(0, "OP14-079", don_active=4, don_given=4, hand=["EB04-049"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB04-049")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["x"]
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["EB04-049"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB04-049")
    _pick(st, ["x"])
    assert _ids(st, 1) == []
    st = match(player(0, "OP14-079", characters=[ch("b", "V:1:1000:Baroque Works")], deck=["V:1:1000"] * 5),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "leader")
    _pick(st, ["b", "x"])
    from battle.engine import effective_character_cost
    assert _ids(st, 0) == [] and effective_character_cost(st, 1, st.player(1).characters[0], catalog) == 0


def test_op14_080_moria_leader():
    st = match(player(0, "OP14-080", characters=[ch("t", "V:1:1000:Thriller Bark Pirates"), ch("o", "V:2:2000")]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["t"])
    assert power(st, 0, "leader") == 6000 and power(st, 0, "o") == 3000
    st = match(player(0, "OP14-080", hand=["V:1:1000"] * 3), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).life) == 5


def test_op14_081_spider_mice():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP14-081")
    _drain(st)
    assert len(st.player(0).trash) == 3
    st = match(player(0, LEADER, characters=[ch("s", "OP14-081", rested=True)]), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]),
               turn_seat=1)
    _ko_by_battle(st, "s")
    _pick(st, ["x"])
    assert "x" not in _ids(st, 1) and "y" in _ids(st, 1)


def test_op14_082_oinkchuck():
    st = match(player(0, LEADER, characters=[ch("o", "OP14-082", rested=True), ch("t", "V:3:3000:Thriller Bark Pirates")]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "o")
    _drain(st)
    from battle.engine import effective_character_cost
    t = next(c for c in st.player(0).characters if c.iid == "t")
    assert effective_character_cost(st, 0, t, catalog) == 7
    st = match(player(0, LEADER, trash=["V:2:2000:Thriller Bark Pirates"]), player(1, OPP))
    take_trigger(st, 0, "OP14-082")
    _drain(st)
    assert st.player(0).characters[0].rested


def test_op14_083_ms_wednesday():
    st = match(player(0, LEADER, characters=[ch("w", "OP14-083")]), player(1, OPP, characters=[ch("x", "V:1:5000", cost_mod=-1)]))
    assert _activate(st, "w")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_op14_084_ms_all_sunday():
    st = match(player(0, BW_L, don_active=7, don_given=7, trash=["V:4:4000:Baroque Works", "V:1:1000:Baroque Works"]), player(1, OPP))
    play(st, 0, "OP14-084")
    _drain(st)
    assert sorted(_cids(st, 0)) == sorted(["OP14-084", "V:4:4000:Baroque Works", "V:1:1000:Baroque Works"])


def test_op14_085_goldenweek():
    st = match(player(0, LEADER, characters=[ch("g", "OP14-085", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "g")
    _drain(st)
    assert st.player(0).hand == [] and len(st.player(0).trash) == 3


def test_op14_086_doublefinger():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 7, characters=[ch("z", "OP14-086"), ch("b", "V:3:3000:Baroque Works")]), player(1, OPP))
    from battle.engine import effective_character_cost
    assert power(st, 0, "z") == 7000 and effective_character_cost(st, 0, st.player(0).characters[1], catalog) == 5


def test_op14_087_valentine():
    st = match(player(0, BW_L, don_active=1, don_given=1, deck=["V:1:1000", "V:2:2000:Baroque Works", "V:1:1000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-087")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Baroque Works"] and len(st.player(0).trash) == 3


def test_op14_088_merry_christmas():
    st = match(player(0, BW_L, characters=[ch("m", "OP14-088", rested=True)]), player(1, OPP, stages=[ch("s", "VS:1")]), turn_seat=1)
    _ko_by_battle(st, "m")
    _pick(st, ["s"])
    assert len(st.player(0).hand) == 1 and st.player(1).stages == []


def test_op14_089_ryuma():
    st = match(player(0, LEADER, trash=["V:4:4000:Thriller Bark Pirates"]), player(1, OPP))
    take_trigger(st, 0, "OP14-089")
    _drain(st)
    assert _cids(st, 0) == ["V:4:4000:Thriller Bark Pirates"]


def test_op14_090_mr1():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:8:8000")]))
    play(st, 0, "OP14-090")
    _drain(st)
    m = _ids(st, 0)[0]
    st.player(1).characters[0].rested = True
    assert any(a.get("attacker_iid") == m and a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog))
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:7:7000", rested=True)]))
    play(st, 0, "OP14-090")
    _drain(st)
    m = _ids(st, 0)[0]
    assert not can_attack(st, 0, m)


def test_op14_091_mr2():
    st = match(player(0, LEADER, trash=["V:5:5000:Baroque Works"], characters=[ch("m", "OP14-091", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "m")
    _drain(st)
    assert "V:5:5000:Baroque Works" in _cids(st, 0)


def test_op14_092_mr3():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 3, characters=[ch("m", "OP14-092", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "m")
    _drain(st)
    assert "m" in _ids(st, 0) and st.player(0).trash == []


def test_op14_093_mr4():
    st = match(player(0, LEADER, trash=["V:8:8000:Baroque Works"], characters=[ch("m", "OP14-093", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "m")
    _drain(st)
    assert st.player(0).hand == ["V:8:8000:Baroque Works"]


def test_op14_094_mr5():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:8:8000")]))
    play(st, 0, "OP14-094")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "OP14-094")
    _drain(st)
    assert st.player(0).hand == []


def test_op14_095_vanilla():
    assert ready("OP14-095")


def test_op14_096_ground_death():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP14-096")
    _pick(st, ["don", "x"])
    assert st.player(1).characters[0].effects_negated
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP14-096"], trash=["V:1:1000"] * 10), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-096")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000


def test_op14_097_pirate_king():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000:Thriller Bark Pirates", "V:1:1000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-097")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:1:1000:Thriller Bark Pirates"]


def test_op14_098_crescent_cutlass():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", "V:3:3000:Baroque Works")]), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "OP14-098")
    _drain(st)
    from battle.engine import effective_character_cost
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert effective_character_cost(st, 0, st.player(0).characters[0], catalog) == 6


def test_op14_099_disappointed():
    st = match(player(0, LEADER), player(1, OPP), turn_seat=1)
    st.player(0).deck = ["V:1:1000:Baroque Works", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    take_trigger(st, 0, "OP14-099")
    _drain(st)
    _search_pick(st)
    assert "V:1:1000:Baroque Works" in st.player(0).hand


def test_op14_100_absalom():
    st = match(player(0, LEADER, characters=[ch("a", "OP14-100", rested=True)], deck=["V:1:1000:Thriller Bark Pirates", "V:1:1000", "V:1:1000"] * 2),
               player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "a")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:1:1000:Thriller Bark Pirates"]


def test_op14_101_vanilla():
    assert ready("OP14-101")


def test_op14_102_kumacy():
    st = match(player(0, LEADER, trash=["V:4:4000:Thriller Bark Pirates"]), player(1, OPP))
    take_trigger(st, 0, "OP14-102")
    _drain(st)
    assert _cids(st, 0) == ["V:4:4000:Thriller Bark Pirates"] and st.player(0).characters[0].rested


def test_op14_103_gloriosa():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["V:5:5000"]), player(1, OPP))
    play(st, 0, "OP14-103")
    _pick(st, ["life:top", "hand:0:V:5:5000"])
    assert st.player(0).life[0] == "V:5:5000" and len(st.player(0).life) == 4
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP14-103")
    _drain(st)
    assert _cids(st, 0) == ["OP14-103"]


def test_op14_104_moria():
    st = match(player(0, LEADER, don_active=8, don_given=8, trash=["V:4:4000:Thriller Bark Pirates"]), player(1, OPP))
    play(st, 0, "OP14-104")
    _pick(st, ["opt:1"])
    assert st.player(0).life[0] == "V:4:4000:Thriller Bark Pirates" and st.player(0).life_face[0]
    st = match(player(0, LEADER, trash=["V:4:4000"]), player(1, OPP))
    take_trigger(st, 0, "OP14-104")
    _drain(st)
    assert _cids(st, 0) == ["V:4:4000"]


def test_op14_105_gorgon_sisters():
    st = match(player(0, KUJA_L, don_rested=3, don_given=3, hand=["V:1:1000:Kuja Pirates"] * 3,
                      characters=[ch("g", "OP14-105"), ch("a", "V:1:1000")]), player(1, OPP))
    assert _activate(st, "g")
    _drain(st)
    p = st.player(0)
    assert p.leader_don == 1 and [c.don_attached for c in p.characters] == [1, 1] and len(p.hand) == 3
    st = match(player(0, KUJA_L), player(1, OPP))
    take_trigger(st, 0, "OP14-105")
    _drain(st)
    assert _cids(st, 0) == ["OP14-105"]


def test_op14_106_salome():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP14-106")
    _drain(st)
    assert _cids(st, 0) == ["OP14-106"]


def test_op14_107_shakuyaku():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"] * 2), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "OP14-107")
    _drain(st)
    assert len(st.player(0).hand) == 2 and len(st.player(0).trash) == 2
    st = match(player(0, KUJA_L), player(1, OPP))
    take_trigger(st, 0, "OP14-107")
    _drain(st)
    assert _cids(st, 0) == ["OP14-107"]


def test_op14_108_rayleigh():
    from battle.effects import apply_ops

    for leader, gone in (("OP14-041", True), ("OP14-020", False)):
        st = match(player(0, leader, hand=["OP14-108"]), player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:6:7000")]))
        apply_ops(st, 0, [{"op": "play_from_hand", "count": 1, "optional": False, "card_type": "character", "from_zone": "hand"}], catalog)
        _drain(st)
        assert (_ids(st, 1) == []) is gone, leader


def test_op14_109_cindry():
    st = match(player(0, LEADER, trash=["V:3:3000:Thriller Bark Pirates"]), player(1, OPP))
    take_trigger(st, 0, "OP14-109")
    _drain(st)
    assert _cids(st, 0) == ["V:3:3000:Thriller Bark Pirates"]


def test_op14_110_hogback():
    st = match(player(0, LEADER, trash=["OP14-106"], characters=[ch("h", "OP14-110", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "h")
    _drain(st)
    assert _cids(st, 0) == ["OP14-106"]


def test_op14_111_perona():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP14-111")
    _drain(st)
    st.turn_seat = 1
    assert not can_attack(st, 1, "x")


def test_op14_112_hancock():
    st = match(player(0, "VL:5000:The Seven Warlords of the Sea", don_active=9, don_given=9), player(1, OPP))
    play(st, 0, "OP14-112")
    _drain(st)
    assert len(st.player(0).life) == 5 and len(st.player(1).life) == 3 and len(st.player(1).hand) == 1
    st = match(player(0, LEADER, hand=["OP14-106"]), player(1, OPP))
    take_trigger(st, 0, "OP14-112")
    _drain(st)
    assert _cids(st, 0) == ["OP14-106"]


def test_op14_113_marguerite():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:9:9000"], deck=["V:1:1000:Amazon Lily", "V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP14-113")
    _drain(st)
    _search_pick(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1


def test_op14_114_ran():
    st = match(player(0, KUJA_L, don_rested=1, don_given=1, characters=[ch("r", "OP14-114")]), player(1, OPP))
    assert _activate(st, "r")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_op14_115_rindo():
    st = match(player(0, LEADER, characters=[ch("r", "OP14-115", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "r")
    _drain(st)
    assert len(st.player(0).life) == 4 and len(st.player(0).hand) == 1


def test_op14_116_salamander():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP14-116", "V:4:4000:Kuja Pirates"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-116")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000 and "V:4:4000:Kuja Pirates" in _cids(st, 0)


def test_op14_117_brick_bat():
    st = match(player(0, TB_L, don_active=1, don_given=1, hand=["OP14-117"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-117")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000


def test_op14_118_frighten_me():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, don_active=1, don_given=1, hand=["OP14-118"]),
               player(1, OPP, leader_don=1, characters=[ch("x", "V:3:3000")]), turn_seat=1)
    _counter(st, "OP14-118")
    _pick(st, ["x"])
    assert not can_attack(st, 1, "x")


def test_op14_119_mihawk():
    st = match(player(0, LEADER, characters=[ch("m", "OP14-119")]), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
    _pick(st, ["x"])
    st.turn_seat = 1
    assert not can_attack(st, 1, "x")
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("m", "OP14-119")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 0, "leader") == 7000


def test_op14_120_crocodile():
    st = match(player(0, LEADER, don_active=8, don_given=8), player(1, OPP, characters=[ch("x", "V:8:8000")]))
    play(st, 0, "OP14-120")
    _pick(st, ["x"])
    assert len(st.player(0).hand) == 1
    st.turn_seat = 1
    assert not can_attack(st, 1, "x")
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("c", "OP14-120", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "c")
    _drain(st)
    assert _cids(st, 0) == ["OP14-120"]
