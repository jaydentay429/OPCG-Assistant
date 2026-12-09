"""OP-15 red cards (OP15-001 to OP15-021) run in script mode."""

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
EB_C = "V:2:2000:East Blue"


def test_all_op15_red_ready():
    for n in range(1, 22):
        assert ready(f"OP15-{n:03d}"), n


def test_op15_001_krieg_leader():
    st = match(player(0, "OP15-001", leader_don=1, characters=[ch("e", EB_C)]), player(1, OPP, characters=[ch("a", "V:5:6000")]), turn_seat=1)
    assert power(st, 1, "a") == 4000
    st.player(0).characters.append(ch("x", "V:1:1000"))
    assert power(st, 1, "a") == 6000
    st = match(player(0, "OP15-001", leader_don=1), player(1, OPP, characters=[ch("a", "V:5:6000")]), turn_seat=1)
    assert power(st, 1, "a") == 6000  # Q&A: no Characters → no −2000
    st = match(player(0, "OP15-001"), player(1, OPP, characters=[ch("a", "V:5:6000", don_attached=2), ch("b", "V:5:6000", don_attached=1)]))
    assert _activate(st, "leader")
    _drain(st)
    assert _rested(st, 1) == ["a"]


def test_op15_002_lucy_trash_events_for_power():
    st = match(player(0, "OP15-002", hand=["VE:1", "VS:1", "V:1:1000"]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    assert len(st.pending_choice.options) == 2
    _drain(st)  # picks one card at a time until none are left
    assert power(st, 0, "leader") == 7000 and st.player(0).hand == ["V:1:1000"]


def test_op15_003_alvida_replace_and_give_don():
    st = match(player(0, LEADER, hand=["V:5:6000"], characters=[ch("a", "OP15-003", rested=True)]), player(1, OPP, leader_don=2), turn_seat=1)
    attack_unblocked(st, 1, "leader", "a")
    _drain(st)
    assert _ids(st, 0) == ["a"] and st.player(0).hand == []
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("a", "OP15-003")]),
               player(1, OPP, don_rested=2, don_given=2, characters=[ch("x", "V:1:1000")]))
    assert _activate(st, "a")
    _drain(st)
    # First DON!! goes to x (cost); the second (first option) goes to my own Leader.
    assert st.player(1).characters[0].don_attached == 1
    assert st.player(0).leader_don == 1 or st.player(1).leader_don == 1
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("a", "OP15-003")]), player(1, OPP, don_rested=2, don_given=2))
    assert not _activate(st, "a") or st.player(0).leader_don == 0  # Q&A: no opponent Character → cannot pay


def test_op15_004_sea_cat_needs_leader_0_power():
    for lp, want in ((-5000, 3000), (0, 6000)):
        st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("a", "V:5:6000")]))
        st.player(0).leader_power_mod = lp
        play(st, 0, "OP15-004")
        _drain(st)
        assert power(st, 1, "a") == want


def test_op15_005_cabaji_opp_don_given():
    for opp_don, want in ((1, 5000), (0, 3000)):
        st = match(player(0, LEADER, characters=[ch("c", "OP15-005")]), player(1, OPP, leader_don=opp_don))
        act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
        _drain(st)
        assert power(st, 0, "c") == want


def test_op15_006_cavendish_events_in_trash():
    st = match(player(0, LEADER, trash=["VE:1"] * 4, characters=[ch("c", "OP15-006")]), player(1, OPP))
    assert power(st, 0, "c") == 6000
    st.player(0).trash.pop()
    assert power(st, 0, "c") == 4000


def test_op15_007_gin_play_cost5():
    for lead, n in ((EB_L, 2), (LEADER, 1)):
        st = match(player(0, lead, don_active=6, don_given=6, hand=["V:5:5000"]), player(1, OPP))
        play(st, 0, "OP15-007")
        _drain(st)
        assert len(st.player(0).characters) == n


def test_op15_008_krieg_give_don_rush_and_debuff():
    st = match(player(0, LEADER, don_active=8, don_given=8),
               player(1, OPP, don_rested=3, don_given=3, characters=[ch("a", "V:5:6000"), ch("b", "V:5:6000")]))
    play(st, 0, "OP15-008")
    _drain(st)
    k = st.player(0).characters[0]
    assert "rush" in keywords(st, 0, k.iid) and st.player(1).characters[0].don_attached == 3
    assert _activate(st, k.iid)
    _drain(st)
    assert power(st, 1, "a") == 3000 and power(st, 1, "b") == 6000


def test_op15_009_koby_leader_minus_instead():
    st = match(player(0, LEADER, characters=[ch("k", "OP15-009"), ch("x", "V:5:6000")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    st.player(1).hand.append("OP16-090")
    play(st, 1, "OP16-090")
    _drain(st)
    assert len(st.player(0).characters) == 2


def test_op15_010_nezumi_give_either_side():
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("n", "OP15-010")]),
               player(1, OPP, don_rested=1, don_given=1, characters=[ch("a", "V:5:6000")]))
    assert _activate(st, "n")
    pc = st.pending_choice
    assert set(pc.options) == {"leader-0", "n", "leader-1", "a"}
    choose(st, 0, "a")
    assert st.player(1).characters[0].don_attached == 1 and st.player(1).don_rested == 0 and st.player(0).don_rested == 1


def test_op15_011_pearl():
    st = match(player(0, EB_L, characters=[ch("p", "OP15-011")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "p") == 6000 and "blocker" in keywords(st, 0, "p")
    st = match(player(0, EB_L, characters=[ch("p", "OP15-011", rested=True)]),
               player(1, OPP, leader_don=3, characters=[ch("a", "V:5:6000"), ch("b", "V:5:7000")]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "p")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op15_012_buggy_give_and_draw():
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("b", "OP15-012")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    if st.pending_choice is not None:
        choose(st, 0, "b")
    _drain(st)
    assert power(st, 0, "b") == 5000


def test_op15_013_pincers_cost_minus_2():
    from battle.engine import effective_play_cost as effective_hand_cost

    st = match(player(0, LEADER, hand=["OP15-013"]), player(1, OPP))
    assert effective_hand_cost(st, 0, "OP15-013", catalog) == 4
    st.player(0).leader_power_mod = -5000
    assert effective_hand_cost(st, 0, "OP15-013", catalog) == 2


def test_op15_014_bartolomeo():
    st = match(player(0, LEADER, hand=["VE:1"], characters=[ch("b", "OP15-014", rested=True)]), player(1, OPP, leader_don=2), turn_seat=1)
    attack_unblocked(st, 1, "leader", "b")
    _drain(st)
    assert _ids(st, 0) == ["b"] and st.player(0).hand == []
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP15-019"]), player(1, OPP))
    play(st, 0, "OP15-014")
    _drain(st)
    assert "OP15-019" in st.player(0).trash and len(st.player(0).hand) == 1 and st.player(0).don_active == 0


def test_op15_015_higuma():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, don_rested=1, don_given=1, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP15-015")
    _drain(st)
    assert st.player(1).characters[0].don_attached == 1 and power(st, 1, "a") == 5000  # DON!! only counts on its owner's turn


def test_op15_016_vanilla():
    assert ready("OP15-016")


def test_op15_017_morgan():
    st = match(player(0, LEADER, characters=[ch("m", "OP15-017")]), player(1, OPP, don_rested=2, don_given=2, characters=[ch("x", "V:1:1000")]))
    assert "blocker" in keywords(st, 0, "m")
    assert _activate(st, "m")
    _drain(st)
    assert st.player(1).don_rested == 0


def test_op15_018_mohji_ko_with_don():
    st = match(player(0, LEADER, characters=[ch("m", "OP15-018")]),
               player(1, OPP, characters=[ch("a", "V:2:2000", don_attached=1), ch("b", "V:2:2000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op15_019_barrier_bulls():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP15-019")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and len(st.player(0).hand) == 1
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("a", "V:5:6000")]), turn_seat=1)
    take_trigger(st, 0, "OP15-019")
    _drain(st)
    assert power(st, 1, "a") == 2000


def test_op15_020_fire_fist():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["V:1:1000", "V:1:1000"]),
               player(1, OPP, characters=[ch("a", "V:5:6000"), ch("b", "V:5:8000")]))
    play(st, 0, "OP15-020")
    for _ in range(8):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, 0, True)
        elif pc is not None:
            if pc.target_kind == "hand_card":
                act(st, 0, {"type": "select_choice", "target_iids": pc.options[:2]}) if pc.multi_select else choose(st, 0, pc.options[0])
            else:
                choose(st, 0, "b" if "b" in pc.options else pc.options[0])
        else:
            break
    assert power(st, 0, "leader") == 8000 and _ids(st, 1) == ["a"]


def test_op15_021_just_watch_me():
    from battle.engine import effective_play_cost as effective_hand_cost

    st = match(player(0, LEADER, hand=["OP15-021"], trash=["VE:1"] * 4), player(1, OPP))
    assert effective_hand_cost(st, 0, "OP15-021", catalog) == 1
    st.player(0).trash.pop()  # Q&A: 3 Events → no reduction
    assert effective_hand_cost(st, 0, "OP15-021", catalog) == 4
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP15-021")
    _drain(st)
    assert power(st, 1, "a") == 3000
