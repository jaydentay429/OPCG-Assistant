"""OP-16 green cards (OP16-022 to OP16-040) run in script mode."""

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

LUFFY_L = "OP16-022"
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


def test_all_op16_green_ready():
    for n in [22, 24, 25, 26, 27, *range(29, 41)]:
        assert ready(f"OP16-{n:03d}"), n


def test_op16_022_luffy_leader_only_impel_down():
    st = match(player(0, LUFFY_L, don_rested=3, don_given=3, characters=[ch("a", IMP)]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert st.player(0).don_active == 2
    for chars in ([], [ch("a", IMP), ch("b", "V:2:2000")]):  # Q&A: no Characters does not count
        st = match(player(0, LUFFY_L, don_rested=3, don_given=3, characters=chars), player(1, OPP))
        assert not _activate(st, "leader")


def test_op16_024_inazuma_only_on_opponent_effect_ko():
    st = match(player(0, LEADER, characters=[ch("i", "OP16-024")]), player(1, CP, characters=[ch("a", "V:5:6000")]), turn_seat=1)
    st.player(1).hand.append("OP18-115")
    st.player(1).don_active = 4
    st.player(1).don_given = 4
    play(st, 1, "OP18-115")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, "i")
    _drain(st)
    assert _ids(st, 0) == [] and _rested(st, 1) == ["a"]
    st = match(player(0, LEADER, characters=[ch("i", "OP16-024", rested=True)]),
               player(1, OPP, leader_don=1, characters=[ch("a", "V:5:6000")]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "i")
    _drain(st)
    assert _ids(st, 0) == [] and _rested(st, 1) == []


def test_op16_025_bunkov_and_029_antlerkov_play_cost2():
    for me, partner in (("OP16-025", "OP16-029"), ("OP16-029", "OP16-025")):
        st = match(player(0, LEADER, hand=["V:2:3000"], characters=[ch("b", me), ch("p", partner)]), player(1, OPP))
        act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
        _drain(st)
        assert "V:2:3000" in _cids(st, 0)
        st = match(player(0, LEADER, hand=["V:2:3000"], characters=[ch("b", me)]), player(1, OPP))
        act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
        _drain(st)
        assert "V:2:3000" not in _cids(st, 0)


def test_op16_029_antlerkov_needs_bunkov():
    test_op16_025_bunkov_and_029_antlerkov_play_cost2()


def test_op16_026_ivankov_search_then_play():
    st = match(player(0, LEADER, hand=["V:2:3000"], deck=[IMP, "V:1:1000", "V:1:1000"], don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP16-026")
    act(st, 0, next(a for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id") == IMP))
    for _ in range(6):
        if st.pending_search is None:
            break
        acts = [a for a in legal_actions(st, 0, catalog) if a["type"] in {"confirm_search", "order_search_bottom"}]
        act(st, 0, acts[0])
    _drain(st)
    assert IMP in st.player(0).hand or IMP in _cids(st, 0)
    assert len(st.player(0).characters) == 2


def test_op16_027_jinbe_don_buff():
    st = match(player(0, LEADER, characters=[ch("j", "OP16-027", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "j") == 5000


def test_op16_030_law_skip_untap_and_end_of_turn():
    st = match(player(0, LEADER, don_active=8, don_given=8, characters=[ch("g", "V:5:5000", rested=True), ch("h", "V:6:6000", rested=True)]),
               player(1, OPP, characters=[ch("a", "V:5:6000", rested=True)]))
    play(st, 0, "OP16-030")
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    # V: fillers are every colour, so both are green; only cost 5 or less is set active.
    assert not next(c for c in st.player(0).characters if c.iid == "g").rested
    assert next(c for c in st.player(0).characters if c.iid == "h").rested
    assert _rested(st, 1) == ["a"]


def test_op16_031_buggy_plays_prisoner():
    prisoner = next(k for k, v in catalog.__globals__["_CARDS"].items()
                    if isinstance(v, dict) and v.get("name_en") == "Prisoner of Impel Down")
    st = match(player(0, LEADER, hand=[prisoner], characters=[ch("b", "OP16-031", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "b")
    _drain(st)
    assert _cids(st, 0) == [prisoner]


def test_op16_032_hancock_cannot_be_rested():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, characters=[ch("a", "V:5:6000"), ch("l", "OP16-034")]))
    play(st, 0, "OP16-032")
    _drain(st)  # Luffy is not a legal pick, so "a" is the only one
    assert "a" in st.player(1).deny_rest_until_opp_end_iids and "l" not in st.player(1).deny_rest_until_opp_end_iids
    assert "blockerless" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op16_033_morley_rest_two_instead_of_ko():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("m", "OP16-033", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "m")
    _drain(st)
    assert _ids(st, 0) == ["m"]


def test_op16_034_luffy_distinct_names_and_search():
    st = match(player(0, LEADER, characters=[ch("l", "OP16-034", don_attached=1), ch("a", "V:1:1000"), ch("b", "V:2:2000"), ch("c", "V:2:2000")]),
               player(1, OPP))
    # Base 0, DON +1000, +1000 for each different name: Luffy, Filler1-1000, Filler2-2000 (twice counts once).
    assert power(st, 0, "l") == 4000
    st.turn_seat = 1
    assert power(st, 0, "l") == 0


def test_op16_035_zoro_rest_then_trash_for_don():
    st = match(player(0, LEADER, hand=["V:1:1000"], don_active=7, don_rested=3, don_given=10), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP16-035")
    choose(st, 0, "a")
    _drain(st)
    assert _rested(st, 1) == ["a"] and st.player(0).hand == [] and st.player(0).leader_don == 3


def test_op16_036_bentham_rest_and_copy_leader():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:4:6000")]))
    play(st, 0, "OP16-036")
    _drain(st)
    assert _rested(st, 1) == ["a"]
    st = match(player(0, LEADER, characters=[ch("b", "OP16-036")]), player(1, "VL:7000"))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "b") == 7000


def test_op16_037_mr3_needs_impel_leader():
    for lead, want in ((IMPEL_LEADER, ["a"]), (LEADER, [])):
        st = match(player(0, lead, don_active=2, don_given=2), player(1, OPP, characters=[ch("a", "V:5:6000")]))
        play(st, 0, "OP16-037")
        _drain(st)
        assert _rested(st, 1) == want


def test_op16_038_five_impel_names_set_all_active():
    names = [f"V:2:{p}:Impel Down" for p in (1000, 2000, 3000, 4000, 5000)]
    st = match(player(0, LEADER, don_active=7, don_given=7, characters=[ch(f"c{i}", n, rested=True) for i, n in enumerate(names)]),
               player(1, OPP))
    st.player(0).leader_rested = True
    play(st, 0, "OP16-038")
    _drain(st)
    assert not st.player(0).leader_rested and _rested(st, 0) == []
    st = match(player(0, LEADER, hand=["OP16-038"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP16-038")
    assert power(st, 0, "leader") == 8000


def test_op16_039_double_attack_rest_and_trigger():
    st = match(player(0, IMPEL_LEADER, don_active=1, don_given=1, characters=[ch("l", "OP16-034")]),
               player(1, OPP, characters=[ch("a", "V:3:3000"), ch("b", "V:2:2000"), ch("x", "V:4:4000")]))
    play(st, 0, "OP16-039")
    _drain(st)
    assert "double_attack" in keywords(st, 0, "l") and _rested(st, 1) == ["a", "b"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP16-039")
    _drain(st)
    assert st.player(1).leader_rested


def test_op16_040_hammer_rifle_needs_both_names():
    for chars, kept in (([ch("l", "OP16-034"), ch("m", "OP16-037")], True), ([ch("l", "OP16-034")], False)):
        st = match(player(0, LEADER, don_active=1, don_given=1, characters=chars),
                   player(1, OPP, characters=[ch("a", "V:6:6000", rested=True)]))
        play(st, 0, "OP16-040")
        _drain(st)
        act(st, 0, {"type": "end_turn"})
        assert (_rested(st, 1) == ["a"]) == kept
