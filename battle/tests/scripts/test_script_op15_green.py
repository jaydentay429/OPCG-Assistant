"""OP-15 green cards (OP15-022 to OP15-038) run in script mode."""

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



EB_L = "VL:5000:East Blue"


def test_all_op15_green_ready():
    for n in range(22, 39):
        assert ready(f"OP15-{n:03d}"), n


def test_op15_022_brook_leader():
    st = match(player(0, "OP15-022", deck=["V:1:1000"] * 3, characters=[ch("c", "V:2:2000", rested=True)]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert st.player(0).deck == [] and not st.player(0).characters[0].rested and st.status == "playing"
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.status == "finished" and st.winner_seat == 1  # loses at the end of that turn
    st = match(player(0, "OP15-022", deck=["V:1:1000"] * 6, characters=[ch("c", "V:2:2000", rested=True)]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert len(st.player(0).deck) == 2 and st.player(0).characters[0].rested


def test_op15_023_arlong():
    st = match(player(0, LEADER, characters=[ch("a", "OP15-023")]),
               player(1, OPP, don_active=1, don_rested=1, don_given=2, characters=[ch("x", "V:1:1000")]))
    assert _activate(st, "a")
    _drain(st)  # cost: rested DON!! to x; then the opponent's active DON!! (errata) to the first option
    assert st.player(1).don_rested == 0 and st.player(1).don_active == 0
    st = match(player(0, LEADER, characters=[ch("a", "OP15-023", rested=True)]),
               player(1, OPP, leader_don=3, characters=[ch("x", "V:1:1000", rested=True)]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "a")
    _drain(st)
    assert len(st.player(1).skip_untap_iids) >= 1


def test_op15_024_usopp():
    st = match(player(0, LEADER, characters=[ch("u", "OP15-024")]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "u")
    st = match(player(0, LEADER, characters=[ch("u", "OP15-024", rested=True)]),
               player(1, OPP, leader_don=2, characters=[ch("a", "V:7:7000")]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "u")
    _drain(st)
    assert st.player(1).leader_rested or _rested(st, 1) == ["a"]


def test_op15_025_kuro():
    st = match(player(0, LEADER, don_active=7, don_given=7),
               player(1, OPP, don_active=2, don_given=2, characters=[ch("a", "V:5:6000", rested=True, don_attached=1)]))
    play(st, 0, "OP15-025")
    _drain(st)
    assert st.player(1).characters[0].don_attached == 3
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(1).characters[0].rested


def test_op15_026_jango():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000:East Blue"] + ["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP15-026")
    _drain(st)
    _search_pick(st)
    assert "V:1:1000:East Blue" in st.player(0).hand
    st = match(player(0, LEADER, characters=[ch("j", "OP15-026")]), player(1, OPP, don_rested=1, don_given=1, characters=[ch("a", "V:1:1000")]))
    assert _activate(st, "j")
    _drain(st)
    assert _ids(st, 0) == [] and st.player(1).characters[0].don_attached == 1


def test_op15_027_mihawk_rest_with_don():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:1:1000", don_attached=1), ch("b", "V:1:1000")]))
    play(st, 0, "OP15-027")
    _drain(st)
    assert _rested(st, 1) == ["a"]


def test_op15_028_meowban_active_don():
    for lead, given in ((EB_L, 1), (LEADER, 0)):
        st = match(player(0, lead, don_active=1, don_given=1), player(1, OPP, don_active=1, don_given=1, characters=[ch("a", "V:1:1000")]))
        play(st, 0, "OP15-028")
        _drain(st)
        assert st.player(1).characters[0].don_attached == given


def test_op15_029_kuma_cannot_be_rested():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP15-029")
    _drain(st)
    assert "a" in st.player(1).deny_rest_until_opp_end_iids


def test_op15_030_vanilla():
    assert ready("OP15-030")


def test_op15_031_purinpurin_cost_equals_don():
    st = match(player(0, LEADER, don_active=2, don_given=2),
               player(1, OPP, characters=[ch("a", "V:2:2000", rested=True, don_attached=2), ch("b", "V:3:3000", rested=True, don_attached=2)]))
    play(st, 0, "OP15-031")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op15_032_brook():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP15-032")
    _drain(st)
    assert st.player(1).leader_rested or _rested(st, 1) == ["a"] or st.player(1).don_rested
    st = match(player(0, "VL:5000:Straw Hat Crew", characters=[ch("b", "OP15-032"), ch("x", "V:8:8000", rested=True)]), player(1, OPP))
    assert _activate(st, "b")
    _drain(st)
    assert _ids(st, 0) == ["x"] and not st.player(0).characters[0].rested


def test_op15_033_hody():
    st = match(player(0, "VL:5000:Fish-Man", don_active=4, don_given=4), player(1, OPP))
    st.player(0).leader_rested = True
    play(st, 0, "OP15-033")
    _drain(st)
    assert not st.player(0).leader_rested and len(st.player(0).life) == 3 and len(st.player(0).hand) == 1


def test_op15_034_yorki():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", "OP15-032")]), player(1, OPP))
    play(st, 0, "OP15-034")
    _drain(st)
    assert power(st, 0, "b") == 8000


def test_op15_035_laboon_rest_two_instead():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("l", "OP15-035"), ch("x", "V:5:6000")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    play(st, 1, "OP16-090")
    _drain(st)
    assert len(st.player(0).characters) == 2


def test_op15_036_ryuma():
    st = match(player(0, LEADER, don_active=6, don_given=6),
               player(1, OPP, characters=[ch("a", "V:4:4000", rested=True), ch("b", "V:4:4000")]))
    play(st, 0, "OP15-036")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op15_037_outcome_search():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["OP15-037", "V:1:1000:East Blue"] + ["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP15-037")
    _drain(st)
    acts = [a["card_id"] for a in legal_actions(st, 0, catalog) if a["type"] == "select_search"]
    assert acts == ["V:1:1000:East Blue"]
    _search_pick(st)
    st = match(player(0, LEADER), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP15-037")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op15_038_order():
    st = match(player(0, LEADER, don_active=1, don_given=1),
               player(1, OPP, characters=[ch("a", "V:8:8000", rested=True, don_attached=2), ch("b", "V:8:8000", rested=True, don_attached=1)]))
    play(st, 0, "OP15-038")
    _drain(st)
    assert "a" in st.player(1).skip_untap_iids and "b" not in st.player(1).skip_untap_iids
    st = match(player(0, LEADER, hand=["OP15-038"], don_active=1, don_given=1, characters=[ch("k", "OP15-008", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP15-038", target="k")
    _drain(st)
    assert power(st, 0, "k") == 13000
