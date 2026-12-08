"""OP-15 blue cards (OP15-039 to OP15-057) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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



DR_L = "VL:5000:Dressrosa"
DR3 = "V:3:3000:Dressrosa"
DR_EV = "VE:1:Dressrosa"


def test_all_op15_blue_ready():
    for n in range(39, 58):
        assert ready(f"OP15-{n:03d}"), n


def test_op15_039_rebecca_leader():
    st = match(player(0, "OP15-039", hand=[DR3], characters=[ch("d", "V:3:3000:Dressrosa:Dee")]), player(1, OPP))
    assert not any(a["type"] == "attack" and a["attacker_iid"] == "leader" for a in legal_actions(st, 0, catalog))
    assert _activate(st, "leader")
    _drain(st)
    assert st.player(0).leader_rested and DR3 in _cids(st, 0) and "V:3:3000:Dressrosa:Dee" in st.player(0).hand


def test_op15_040_viola_search():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=[DR3] + ["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP15-040")
    _drain(st)
    _search_pick(st)
    assert DR3 in st.player(0).hand


def test_op15_041_orlumbus():
    st = match(player(0, LEADER, characters=[ch("o", "OP15-041"), ch("x", "V:1:1000")]), player(1, OPP))
    st.player(0).characters[0].summoning_sick = True
    assert _activate(st, "o")
    choose(st, 0, "x")
    _drain(st)
    assert "rush" in keywords(st, 0, "o") and st.player(0).deck[-1] == "V:1:1000"


def test_op15_042_kyros():
    for lead, rush in (("VL:5000::Rebecca", True), (LEADER, False)):
        st = match(player(0, lead, don_active=3, don_given=3, hand=["V:1:1000"]), player(1, OPP))
        play(st, 0, "OP15-042")
        _drain(st)
        k = st.player(0).characters[0]
        assert ("rush" in keywords(st, 0, k.iid)) == rush
    st = match(player(0, LEADER, characters=[ch("k", "OP15-042", rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "k")
    _drain(st)
    assert "OP15-042" in st.player(0).hand


def test_op15_043_kelly_and_050_bobby():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP15-050"]), player(1, OPP))
    play(st, 0, "OP15-043")
    _drain(st)
    bobby = next(c for c in st.player(0).characters if c.card_id == "OP15-050")
    assert power(st, 0, bobby.iid) == 6000


def test_op15_050_bobby_alone():
    st = match(player(0, LEADER, characters=[ch("b", "OP15-050")]), player(1, OPP))
    assert power(st, 0, "b") == 3000


def test_op15_044_koala_event_search():
    st = match(player(0, LEADER, deck=[DR3, DR_EV] + ["V:1:1000"] * 5, characters=[ch("k", "OP15-044", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "k")
    _drain(st)
    acts = [a["card_id"] for a in legal_actions(st, 0, catalog) if a["type"] == "select_search"]
    assert acts == [DR_EV]
    _search_pick(st)
    assert DR_EV in st.player(0).hand


def test_op15_045_sai_and_048_chinjao_trash_event():
    for cid, cost in (("OP15-045", 5), ("OP15-048", 4)):
        st = match(player(0, LEADER, don_active=cost, don_given=cost, hand=[DR_EV]), player(1, OPP))
        play(st, 0, cid)
        _drain(st)
        assert len(st.player(0).hand) == 2
        st = match(player(0, LEADER, don_active=cost, don_given=cost, hand=["V:1:1000"]), player(1, OPP))
        play(st, 0, cid)
        _drain(st)
        assert st.player(0).hand == ["V:1:1000"]


def test_op15_048_chinjao_opp_turn_ko():
    test_op15_045_sai_and_048_chinjao_trash_event()
    st = match(player(0, LEADER, characters=[ch("c", "OP15-048", rested=True)]),
               player(1, OPP, leader_don=1, hand=["V:1:1000", "V:2:2000"]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "c")
    for _ in range(3):
        if st.pending_choice is not None:
            choose(st, st.pending_choice.seat, st.pending_choice.options[0])
    assert len(st.player(1).hand) == 1


def test_op15_046_sabo_activates_event_free():
    st = match(player(0, DR_L, don_active=7, don_given=7, hand=["OP15-055"]), player(1, OPP))
    play(st, 0, "OP15-046")
    _drain(st)
    assert "OP15-055" in st.player(0).trash and st.player(0).don_active == 0


def test_op15_047_sanji_unblockable():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("x", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP15-047")
    choose(st, 0, "x")
    assert "blockerless" in keywords(st, 0, "x")


def test_op15_049_vanilla():
    assert ready("OP15-049")


def test_op15_051_luffy_opp_turn():
    st = match(player(0, DR_L, characters=[ch("l", "OP15-051")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "l") == 7000
    st.turn_seat = 0
    assert power(st, 0, "l") == 4000


def test_op15_052_leo_bottom_instead():
    st = match(player(0, LEADER, characters=[ch("l", "OP15-052"), ch("x", "V:5:6000"), ch("y", "V:1:1000")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    play(st, 1, "OP16-090")
    _drain(st)
    assert len(st.player(0).characters) == 2


def test_op15_053_rebecca():
    st = match(player(0, LEADER, characters=[ch("r", "OP15-053", don_attached=1)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "r")
    st.player(0).characters[0].don_attached = 0
    assert "blocker" not in keywords(st, 0, "r")


def test_op15_054_memento_choose():
    st = match(player(0, "VL:5000::Lucy", don_active=4, don_given=4, hand=[DR3]), player(1, OPP, stages=[ch("s", "VS:1")]))
    play(st, 0, "OP15-054")
    pc = st.pending_choice
    assert pc is not None
    choose(st, 0, pc.options[1])
    _drain(st)
    assert st.player(1).stages == [] and "VS:1" in st.player(1).hand


def test_op15_055_go_ahead():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP15-055")
    choose(st, 0, st.pending_choice.options[0])
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op15_056_flame_fruit():
    st = match(player(0, "VL:5000::Lucy", don_active=7, don_given=7), player(1, OPP))
    play(st, 0, "OP15-056")
    _drain(st)
    assert power(st, 0, "leader") == 8000 and len(st.player(0).hand) == 2
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP))  # Q&A: still draws
    play(st, 0, "OP15-056")
    _drain(st)
    assert power(st, 0, "leader") == 5000 and len(st.player(0).hand) == 2


def test_op15_057_dressrosa_kingdom():
    st = match(player(0, DR_L, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP15-057")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, hand=[DR_EV], stages=[ch("s", "OP15-057")]), player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).stages[0].rested and power(st, 0, "leader") == 7000
