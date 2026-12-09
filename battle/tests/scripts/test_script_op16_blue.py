"""OP-16 blue cards (OP16-041 to OP16-059) run in script mode."""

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
IMPEL_LEADER = "VL:5000:Impel Down"
OPP = "VL:5000"
IMP = "V:2:2000:Impel Down"
CP = "OP03-099"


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
BUGGY_L = "OP16-041"
PRISONER = next(k for k, v in catalog.__globals__["_CARDS"].items()
                if isinstance(v, dict) and v.get("name_en") == "Prisoner of Impel Down")
DRESS_STAGE = "VS:1:Dressrosa"
P1 = "V:6:6000:Impel Down:Prisoner of Impel Down"


def test_all_op16_blue_ready():
    for n in range(41, 60):
        assert ready(f"OP16-{n:03d}"), n


def test_op16_041_buggy_leader_plays_prisoner_when_impel_leaves():
    # K.O. in battle on the opponent's turn.
    st = match(player(0, BUGGY_L, leader_don=1, hand=[PRISONER], characters=[ch("i", IMP, rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "i")
    _drain(st)
    assert _cids(st, 0) == [PRISONER]
    # Needs DON!! x1.
    st = match(player(0, BUGGY_L, hand=[PRISONER], characters=[ch("i", IMP, rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "i")
    _drain(st)
    assert _cids(st, 0) == []
    # Not for a non-Impel Character.
    st = match(player(0, BUGGY_L, leader_don=1, hand=[PRISONER], characters=[ch("i", "V:2:2000", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "i")
    _drain(st)
    assert _cids(st, 0) == []


def test_op16_041_also_fires_on_bounce():
    # Crocodile returns its own Impel Down Character as a cost: that is "removed from the field".
    st = match(player(0, BUGGY_L, leader_don=1, don_active=4, don_given=5, hand=["OP16-045", PRISONER, "V:1:1000"],
                      characters=[ch("i", "V:2:2000:Impel Down")]), player(1, OPP))
    play(st, 0, "OP16-045")
    _drain(st)
    assert PRISONER in _cids(st, 0)


def test_op16_042_any_number():
    assert catalog.__globals__["_CARDS"]  # loaded
    from battle import card_scripts

    assert card_scripts.get_script("OP16-042").get("max_copies") == 50


def test_op16_043_usopp_rest_dressrosa_leader_or_stage():
    for lead, stages, want in (("VL:5000:Dressrosa", [], []), (LEADER, [ch("s", DRESS_STAGE)], []),
                               (LEADER, [ch("s", "VS:1")], ["a"]), (LEADER, [], ["a"])):
        st = match(player(0, lead, stages=stages, characters=[ch("u", "OP16-043", rested=True)]),
                   player(1, OPP, leader_don=1, characters=[ch("a", "V:5:6000")]), turn_seat=1)
        attack_unblocked(st, 1, "leader", "u")
        _drain(st)
        assert _ids(st, 1) == want, (lead, stages)


def test_op16_044_ivankov_blocker():
    st = match(player(0, LEADER, characters=[ch("i", "OP16-044")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "i")


def test_op16_045_crocodile_bounce_cost_then_play():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP16-045", IMP], characters=[ch("x", "V:3:3000")]),
               player(1, OPP))
    play(st, 0, "OP16-045")
    _drain(st)
    assert "V:3:3000" in st.player(0).hand and IMP in _cids(st, 0)
    # Declining the cost: nothing is played.
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP16-045", IMP], characters=[ch("x", "V:3:3000")]), player(1, OPP))
    play(st, 0, "OP16-045")
    if st.pending_effect is not None:
        confirm(st, 0, False)
    elif st.pending_choice is not None:
        choose(st, 0, None)
    assert IMP in st.player(0).hand and "x" in _ids(st, 0)


def test_op16_046_jinbe_vanilla():
    assert ready("OP16-046")


def test_op16_047_doflamingo_needs_opp_8_cards():
    st = match(player(0, LEADER, characters=[ch("d", "OP16-047")]), player(1, OPP, hand=["V:1:1000"] * 8))
    assert _activate(st, "d")
    _drain(st)
    assert len(st.player(1).hand) == 6 and _rested(st, 0) == ["d"]
    st = match(player(0, LEADER, characters=[ch("d", "OP16-047")]), player(1, OPP, hand=["V:1:1000"] * 7))
    assert not _activate(st, "d")


def test_op16_048_buggy_draw_play_and_blocker():
    for lead, n in ((IMPEL_LEADER, 1), (LEADER, 0)):
        st = match(player(0, lead, don_active=5, don_given=5, hand=[PRISONER]), player(1, OPP))
        play(st, 0, "OP16-048")
        _drain(st)
        assert _cids(st, 0).count(PRISONER) == n
    st = match(player(0, LEADER, characters=[ch("b", "OP16-048"), ch("p", PRISONER)]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _drain(st)
    assert "blocker" in keywords(st, 0, "p")


def test_op16_049_ace_rest_draw():
    st = match(player(0, LEADER, characters=[ch("a", "OP16-049")]), player(1, OPP))
    assert _activate(st, "a")
    _drain(st)
    assert len(st.player(0).hand) == 1 and _rested(st, 0) == ["a"]


def test_op16_050_olive_bounce_draw_trash():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP16-050"], characters=[ch("x", "V:2:2000")]), player(1, OPP))
    play(st, 0, "OP16-050")
    _drain(st)
    # Hand: returned filler + 2 drawn − 1 trashed.
    assert len(st.player(0).hand) == 2 and "x" not in _ids(st, 0)
    # A cost-1 Character cannot pay; Miss Olive (cost 5) can return herself.
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP16-050"], characters=[ch("x", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP16-050")
    if st.pending_effect is not None:
        confirm(st, 0, True)
    assert st.pending_choice is not None and "x" not in st.pending_choice.options and len(st.pending_choice.options) == 1


def test_op16_051_mohji_hand_5_or_less():
    for hand, drawn in ((5, 2), (6, 0)):
        st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP16-051"] + ["V:1:1000"] * hand), player(1, OPP))
        play(st, 0, "OP16-051")
        _drain(st)
        assert len(st.player(0).hand) == hand + drawn


def test_op16_052_luffy_gives_rested_don():
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("l", "OP16-052")]), player(1, OPP))
    assert _activate(st, "l")
    _drain(st)
    total = st.player(0).leader_don + sum(c.don_attached for c in st.player(0).characters)
    assert total == 1 and st.player(0).don_rested == 1
    assert not _activate(st, "l")


def test_op16_053_zoro_draw_hand_6_or_less():
    for hand, drawn in ((6, 1), (7, 0)):
        st = match(player(0, LEADER, hand=["V:1:1000"] * hand, characters=[ch("z", "OP16-053")]), player(1, OPP))
        act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
        _drain(st)
        assert len(st.player(0).hand) == hand + drawn


def test_op16_054_mr1_buff_and_draw():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("m", "OP16-054", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "m") == 6000
    st.player(0).hand.pop()
    assert power(st, 0, "m") == 3000
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP16-054")
    assert len(st.player(0).hand) == 1


def test_op16_055_mr2_copy_leader_power():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP16-055")
    assert len(st.player(0).hand) == 1
    for don, want in ((1, 8000), (0, 1000)):
        st = match(player(0, LEADER, characters=[ch("m", "OP16-055", don_attached=don)]), player(1, "VL:7000"))
        act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
        _drain(st)
        assert power(st, 0, "m") == want


def test_op16_056_mr3_trash_draw_deny_attack():
    st = match(player(0, LEADER, characters=[ch("m", "OP16-056")]), player(1, OPP, characters=[ch("a", "V:9:9000")]))
    assert _activate(st, "m")
    _drain(st)
    assert _ids(st, 0) == [] and len(st.player(0).hand) == 2
    assert not can_attack_after_turn(st, "a")


def can_attack_after_turn(st, iid):
    from harness import can_attack

    act(st, 0, {"type": "end_turn"})
    _drain(st)
    return can_attack(st, 1, iid)


def test_op16_057_counter_needs_two_prisoners_and_trigger():
    for chars, want in (([ch("p", PRISONER), ch("q", PRISONER)], 9000), ([ch("p", PRISONER)], 5000)):
        st = match(player(0, LEADER, hand=["OP16-057"], don_active=1, don_given=1, characters=chars),
                   player(1, OPP, leader_don=1), turn_seat=1)
        _attack_me(st)
        act(st, 0, {"type": "block", "blocker_iid": None})
        ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP16-057"]
        if ev:
            act(st, 0, ev[0])
            _drain(st)
        assert power(st, 0, "leader") == want
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP16-057")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op16_058_prisoners_7000_and_buggy_counter():
    st = match(player(0, LEADER, don_active=10, don_given=10, characters=[ch("p", PRISONER), ch("x", "V:6:6000")]), player(1, OPP))
    play(st, 0, "OP16-058")
    _drain(st)
    assert power(st, 0, "p") == 7000 and power(st, 0, "x") == 6000
    st = match(player(0, LEADER, don_active=9, don_given=9, characters=[ch("p", PRISONER)]), player(1, OPP))
    play(st, 0, "OP16-058")
    _drain(st)
    assert power(st, 0, "p") == 6000
    st = match(player(0, LEADER, hand=["OP16-058"], don_active=1, don_given=1, characters=[ch("b", "OP16-048", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st, "b")
    confirm(st, 0, False)  # Buggy's own [Blocker] grant is not needed here
    act(st, 0, {"type": "block", "blocker_iid": None})
    act(st, 0, next(a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP16-058"))
    _drain(st)
    assert power(st, 0, "b") == 10000


def test_op16_059_rest_7_play_two_impel():
    deck = [IMP, "V:3:6000:Impel Down", "V:7:7000:Impel Down", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, deck=deck, don_active=8, don_given=8), player(1, OPP))
    play(st, 0, "OP16-059")
    _drain(st)
    for _ in range(10):
        if st.pending_search is None:
            break
        acts = legal_actions(st, 0, catalog)
        picks = [a for a in acts if a["type"] == "select_search" and not a.get("selected")]
        nxt = picks[0] if picks else next(a for a in acts if a["type"] in {"confirm_search", "order_search_bottom"})
        act(st, 0, nxt)
        _drain(st)
    assert sorted(_cids(st, 0)) == sorted([IMP, "V:3:6000:Impel Down"])
    assert st.player(0).don_rested >= 8
    st = match(player(0, LEADER, hand=["OP16-059"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP16-059")
    assert power(st, 0, "leader") == 8000
