"""OP-15 black cards (OP15-079 to OP15-097) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
    keywords,
    legal_actions,
    match,
    play,
    player,
    power,
    ready,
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


from harness import take_trigger

TBP_L = "VL:5000:Thriller Bark Pirates"
SHC_L = "VL:5000:Straw Hat Crew"
TB = "V:2:2000:Thriller Bark Pirates"
SH1 = "V:1:1000:Straw Hat Crew"
SH7 = "V:7:7000:Straw Hat Crew"


def _ko_mine(st, iid, power_=1):
    """Opponent attacks a rested Character of seat 0 with a big Leader."""
    st.turn_seat = 1
    st.player(1).leader_don = max(st.player(1).leader_don, power_)
    attack_unblocked(st, 1, "leader", iid)


def test_all_op15_black_ready():
    for n in range(79, 98):
        assert ready(f"OP15-{n:03d}"), n


def test_op15_079_absalom_ko_and_trigger():
    st = match(player(0, LEADER, trash=[TB], characters=[ch("a", "OP15-079", rested=True)]), player(1, OPP))
    _ko_mine(st, "a")
    _drain(st)
    assert TB in st.player(0).hand or "OP15-079" in st.player(0).hand
    st = match(player(0, LEADER, trash=[TB]), player(1, OPP))
    take_trigger(st, 0, "OP15-079")
    _drain(st)
    assert TB in st.player(0).hand
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP15-079")
    _drain(st)
    assert "OP15-079" not in st.player(0).hand and "OP15-079" in st.player(0).trash


def test_op15_080_oars():
    moria = ch("m", "V:6:10000::Gecko Moria")
    st = match(player(0, LEADER, characters=[ch("o", "OP15-080"), moria]), player(1, OPP))
    assert power(st, 0, "o") == 7000
    st = match(player(0, LEADER, characters=[ch("o", "OP15-080"), ch("m", "V:6:9000::Gecko Moria")]), player(1, OPP))
    assert power(st, 0, "o") == 0
    st = match(player(0, LEADER, characters=[ch("o", "OP15-080"), ch("p", "OP15-080"), ch("m", "V:6:10000::Gecko Moria")]), player(1, OPP))
    assert power(st, 0, "o") == 0
    st = match(player(0, "VL:10000::Gecko Moria", characters=[ch("o", "OP15-080")]), player(1, OPP))
    assert power(st, 0, "o") == 7000
    # On K.O.: 3 trash cards to the bottom, then this Character comes back.
    st = match(player(0, LEADER, trash=["V:1:1000"] * 3, characters=[ch("o", "OP15-080", rested=True)]), player(1, OPP))
    _ko_mine(st, "o")
    _drain(st)
    p = st.player(0)
    assert _cids(st, 0) == ["OP15-080"] and len(p.trash) == 0


def test_op15_081_sanji_and_084_hogback_mill5():
    for cid, lead in (("OP15-081", SHC_L), ("OP15-084", TBP_L)):
        st = match(player(0, lead, don_active=1, don_given=1, deck=["V:1:1000"] * 8), player(1, OPP))
        play(st, 0, cid)
        _drain(st)
        assert len(st.player(0).trash) == 5, cid
        st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000"] * 8), player(1, OPP))
        play(st, 0, cid)
        _drain(st)
        assert len(st.player(0).trash) == 0, cid


def test_op15_084_hogback_ko_draw():
    test_op15_081_sanji_and_084_hogback_mill5()
    st = match(player(0, LEADER, hand=["V:1:1000"] * 6, characters=[ch("h", "OP15-084", rested=True)]), player(1, OPP))
    _ko_mine(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 7
    st = match(player(0, LEADER, hand=["V:1:1000"] * 7, characters=[ch("h", "OP15-084", rested=True)]), player(1, OPP))
    _ko_mine(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 7


def test_op15_082_lola():
    st = match(player(0, LEADER, don_active=4, don_given=4, deck=["V:9:9000"] + ["V:8:8000"] * 5), player(1, OPP))
    play(st, 0, "OP15-082")
    _drain(st)
    assert len(st.player(0).trash) == 3
    st = match(player(0, LEADER, trash=["V:9:9000", "V:8:8000"], characters=[ch("l", "OP15-082", rested=True)]), player(1, OPP))
    _ko_mine(st, "l", 5)
    _drain(st)
    assert "V:8:8000" in st.player(0).hand or "OP15-082" in st.player(0).hand
    assert "V:9:9000" not in st.player(0).hand


def test_op15_083_spoil():
    st = match(player(0, LEADER, don_rested=1, don_given=1, trash=["V:1:1000"] * 14, characters=[ch("s", "OP15-083")]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    p = st.player(0)
    assert p.characters == [] and p.leader_don == 1
    st = match(player(0, LEADER, don_rested=1, don_given=1, trash=["V:1:1000"] * 13, characters=[ch("s", "OP15-083")]), player(1, OPP))
    _activate(st, "s")
    _drain(st)
    assert st.player(0).leader_don == 0


def test_op15_085_chopper():
    st = match(player(0, SHC_L, trash=["OP15-085", SH1], characters=[ch("c", "OP15-085")]), player(1, OPP))
    assert _activate(st, "c")
    _drain(st)
    assert st.player(0).hand == [SH1]
    st = match(player(0, LEADER, trash=[SH1], characters=[ch("c", "OP15-085")]), player(1, OPP))
    _activate(st, "c")
    _drain(st)
    assert st.player(0).hand == []


def test_op15_086_nami_rush():
    st = match(player(0, SHC_L, don_active=8, don_given=8, trash=[SH7, "V:8:8000:Straw Hat Crew"]), player(1, OPP))
    play(st, 0, "OP15-086")
    _drain(st)
    played = next(c for c in st.player(0).characters if c.card_id == SH7)
    assert can_attack(st, 0, played.iid)
    nami = next(c for c in st.player(0).characters if c.card_id == "OP15-086")
    assert not can_attack(st, 0, nami.iid)


def test_op15_087_robin():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:1:1000"], deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "OP15-087")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 2
    iid = p.characters[0].iid
    assert "blocker" not in keywords(st, 0, iid)
    p.trash.extend(["V:1:1000"] * 8)
    assert "blocker" in keywords(st, 0, iid)


def test_op15_088_docking_six():
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=[SH1, "V:3:3000", "V:4:4000", "V:5:5000"]), player(1, OPP))
    play(st, 0, "OP15-088")
    _drain(st)
    assert sorted(_cids(st, 0)) == sorted(["OP15-088", SH1])
    c = next(c for c in st.player(0).characters if c.card_id == "OP15-088")
    from battle.engine import effective_character_cost
    assert effective_character_cost(st, 0, c, catalog) == 11


def test_op15_089_vanilla():
    assert ready("OP15-089")


def test_op15_090_perona():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("p", "OP15-090"), ch("x", "V:5:6000")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    play(st, 1, "OP16-090")
    _drain(st)
    assert len(st.player(0).characters) == 2 and st.player(0).hand == []


def test_op15_091_margarita():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, trash=["V:3:3000"], deck=["V:1:1000"] * 3))
    play(st, 0, "OP15-091")
    _drain(st)
    assert st.player(1).trash == [] and st.player(1).deck[-1] == "V:3:3000"


def test_op15_092_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "OP15-092")]), player(1, OPP))
    assert power(st, 0, "l") == 7000
    st.player(0).trash = ["V:1:1000"] * 10
    assert power(st, 0, "l") == 9000
    st.player(0).trash = ["V:1:1000"] * 20
    assert power(st, 0, "leader") == 5000
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000
    st.player(0).trash = ["V:1:1000"] * 30
    assert power(st, 0, "l") == 10000


def test_op15_093_risky_brothers():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 14,
                      characters=[ch("r", "OP15-093"), ch("l", "V:5:6000::Monkey.D.Luffy", summoning_sick=True)]),
               player(1, OPP, characters=[ch("t", "V:1:1000", rested=True)]))
    assert _activate(st, "r")
    _drain(st)
    assert "rush_character" in keywords(st, 0, "l")
    inst = st.player(0).characters[0]
    assert "slash" in [a.lower() for a in inst.turn_attributes]


def test_op15_094_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "OP15-094"), ch("s", SH1)]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    assert "blocker" in keywords(st, 0, "z")
    play(st, 1, "OP16-090")
    _drain(st)
    assert _ids(st, 0) == ["s"]


def test_op15_095_gum_gum_storm():
    st = match(player(0, SHC_L, don_active=2, don_given=2, trash=["V:1:1000"] * 14), player(1, OPP))
    play(st, 0, "OP15-095")
    _drain(st)
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER, don_active=1, don_given=1, trash=["V:1:1000"] * 14, hand=["OP15-095"]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP15-095")
    _drain(st)
    assert power(st, 0, "leader") == 9000


def test_op15_096_swallow_bond():
    st = match(player(0, SHC_L, don_active=1, don_given=1, deck=["V:1:1000"] * 6), player(1, OPP))
    play(st, 0, "OP15-096")
    _drain(st)
    assert len(st.player(0).trash) == 6  # 5 milled + the Event
    st = match(player(0, LEADER, hand=["OP15-096", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP15-096")
    _drain(st)
    assert power(st, 0, "leader") == 8000 and st.player(0).hand == []


def test_op15_097_embarrassing():
    for n, denied in ((9, True), (8, False)):
        st = match(player(0, LEADER, don_active=1, don_given=1, trash=["V:1:1000"] * n),
                   player(1, OPP, characters=[ch("a", "V:5:5000")]))
        play(st, 0, "OP15-097")
        _drain(st)
        st.turn_seat = 1
        assert can_attack(st, 1, "a") is (not denied), n
    st = match(player(0, LEADER, trash=["V:1:1000"] * 9), player(1, OPP, characters=[ch("a", "V:5:5000")]))
    take_trigger(st, 0, "OP15-097")
    _drain(st)
    st.turn_seat = 0
    st.turn_seat = 1
    assert can_attack(st, 1, "a")  # Q&A: via [Trigger] the 9 cards are not enough
