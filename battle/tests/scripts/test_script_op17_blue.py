"""OP-17 blue cards (OP17-039 to OP17-057) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
)

XEBEC = "OP17-039"
LEADER = "VL:5000"
ROCKS_LEADER = "VL:5000:Rocks Pirates"
OPP = "VL:5000"
ROCK = "V:2:3000:Rocks Pirates"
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


def _opp_kos_with_ten_finger_pistol(st, target):
    st.turn_seat = 1
    st.player(1).hand.append("OP18-115")
    st.player(1).don_active = 4
    st.player(1).don_given = 4
    play(st, 1, "OP18-115")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, target)


def test_all_op17_blue_ready():
    for n in range(39, 58):
        assert ready(f"OP17-{n:03d}"), n


def test_op17_039_xebec_reveal_rocks_draws_two():
    for top, drawn in ((ROCK, 2), ("V:1:1000", 0)):
        st = match(player(0, XEBEC, hand=["V:1:1000"], deck=[top] + ["V:1:1000"] * 5), player(1, OPP))
        act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
        confirm(st, 0, True)
        _drain(st)
        assert st.player(0).trash == ["V:1:1000"] and len(st.player(0).hand) == drawn
        assert st.player(0).deck[0] == top or drawn


def test_op17_040_newgate_draw_and_leader_battle_buff():
    st = match(player(0, ROCKS_LEADER, don_active=6, don_given=6), player(1, OPP))
    play(st, 0, "OP17-040")
    assert len(st.player(0).hand) == 1
    st = match(player(0, ROCKS_LEADER, hand=["V:1:1000"], characters=[ch("n", "OP17-040")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    assert st.pending_effect is not None and st.pending_effect.card_id == "OP17-040"
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 0, "leader") == 8000 and st.player(0).hand == []
    # Non-Rocks Leader: no prompt.
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("n", "OP17-040")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    assert st.pending_effect is None


def test_op17_041_wang_zhi_bottoms_base_cost_1():
    st = match(player(0, LEADER, hand=["V:1:1000"], don_active=4, don_given=4),
               player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:1:2000"), ch("c", "V:2:2000")]))
    play(st, 0, "OP17-041")
    confirm(st, 0, True)
    _drain(st)
    assert _ids(st, 1) == ["c"] and st.player(1).deck[-2:] in (["V:1:1000", "V:1:2000"], ["V:1:2000", "V:1:1000"])


def test_op17_042_kaido_reveal_three_rocks():
    st = match(player(0, LEADER, hand=[ROCK, ROCK, ROCK], don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP17-042")
    _drain(st)
    assert power(st, 1, "a") == 3000 and len(st.player(0).hand) == 3
    st = match(player(0, LEADER, hand=[ROCK, ROCK, "V:1:1000"], don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP17-042")
    _drain(st)
    assert power(st, 1, "a") == 6000


def test_op17_043_ganzui_leader_6000_and_trash_two_instead():
    st = match(player(0, "VL:4000", don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP17-043")
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, hand=["V:1:1000", "V:2:2000"], characters=[ch("g", "OP17-043")]), player(1, CP), turn_seat=1)
    st.player(1).hand.append("OP18-115")
    _opp_kos_with_ten_finger_pistol(st, "g")
    _drain(st)
    assert _ids(st, 0) == ["g"] and st.player(0).hand == []


def test_op17_044_captain_john_taunt_and_loot():
    st = match(player(0, ROCKS_LEADER, characters=[ch("j", "OP17-044", rested=True), ch("o", "V:1:1000", rested=True)]),
               player(1, OPP), turn_seat=1)
    targets = {a.get("target_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "attack"}
    assert targets == {"j"}
    st = match(player(0, LEADER, characters=[ch("j", "OP17-044", rested=True), ch("o", "V:1:1000", rested=True)]),
               player(1, OPP), turn_seat=1)
    targets = {a.get("target_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "attack"}
    assert targets == {"j", "o", "leader"}
    st = match(player(0, ROCKS_LEADER, hand=["V:2:2000"], deck=["V:3:3000"] * 3, characters=[ch("j", "OP17-044")]), player(1, OPP))
    assert _activate(st, "j")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1 and st.player(0).characters[0].rested


def test_op17_045_kyo_trash_two_for_any_character():
    st = match(player(0, LEADER, hand=["V:1:1000", "V:2:2000"], characters=[ch("k", "OP17-045"), ch("v", "V:3:4000")]),
               player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "v")
    _drain(st)
    assert _ids(st, 0) == ["k", "v"] and st.player(0).hand == []
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP17-045")
    assert len(st.player(0).hand) == 1


def test_op17_046_gloriosa_bottoms_either_side():
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("m", "V:2:2000")]),
               player(1, OPP, characters=[ch("a", "V:6:6000"), ch("b", "V:5:5000")]))
    play(st, 0, "OP17-046")
    opts = set(st.pending_choice.options)
    assert {"m", "b"} <= opts and "a" not in opts and len(opts) == 3  # Gloriosa herself is a legal pick
    choose(st, 0, "b")
    assert _ids(st, 1) == ["a"] and st.player(1).deck[-1] == "V:5:5000"


def test_op17_047_shiki_end_of_turn_small_hand():
    for hand, moved in ((["V:1:1000"] * 2, 1), (["V:1:1000"] * 3, 0)):
        st = match(player(0, LEADER, hand=list(hand), characters=[ch("s", "OP17-047")]), player(1, OPP, hand=["V:9:9000"]))
        act(st, 0, {"type": "end_turn"})
        _drain(st)
        assert ("V:9:9000" in st.player(1).deck[-1:]) == bool(moved)


def test_op17_048_shiki_once_across_both_timings():
    st = match(player(0, LEADER, hand=[ROCK, ROCK], characters=[ch("s", "OP17-048")]),
               player(1, OPP, characters=[ch("a", "V:5:6000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 1, "a") == 3000 and len(st.player(0).hand) == 1
    # Non-Rocks hand card cannot pay.
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("s", "OP17-048")]), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert power(st, 1, "a") == 6000


def test_op17_049_linlin_opponent_chooses():
    for pick, hand0, hand1 in (("opt:0", 2, 3), ("opt:1", 0, 1)):
        st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, hand=["V:1:1000"] * 3))
        play(st, 0, "OP17-049")
        assert st.pending_choice is not None and st.pending_choice.seat == 1
        choose(st, 1, pick)
        _drain(st)
        assert len(st.player(0).hand) == hand0 and len(st.player(1).hand) == hand1
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("l", "OP17-049")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 0, "leader") == 6000


def test_op17_050_streusen_look_two_then_draw():
    st = match(player(0, LEADER, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-050")
    choose(st, 0, "deck:bottom")
    for _ in range(3):
        if st.pending_search is None:
            break
        act(st, 0, {"type": "order_search_bottom", "index": 0})
    _drain(st)
    assert st.player(0).hand == ["V:3:3000"] and sorted(st.player(0).deck[-2:]) == ["V:1:1000", "V:2:2000"]


def test_op17_052_don_marlon_blue_cost0_event():
    st = match(player(0, LEADER, don_active=3, don_given=3, trash=["OP17-055", "OP17-036", "OP17-019"]), player(1, OPP))
    play(st, 0, "OP17-052")
    _drain(st)
    assert st.player(0).hand == ["OP17-055"]


def test_op17_053_barbell_on_ko_and_buff():
    st = match(player(0, LEADER, characters=[ch("b", "OP17-053", rested=True)]),
               player(1, OPP, leader_don=3, hand=["V:1:1000", "V:2:2000", "V:3:3000"]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "b")
    _drain(st)
    assert len(st.player(1).hand) == 1
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("b", "OP17-053")]), player(1, OPP))
    assert _activate(st, "b")
    _drain(st)
    assert power(st, 0, "b") == 10000


def test_op17_054_stussy_deny_attack():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("a", "V:6:6000"), ch("x", "V:7:7000")]))
    play(st, 0, "OP17-054")
    _drain(st)  # only "a" (base cost 6) can be chosen
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    attackers = {a.get("attacker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "attack"}
    assert "a" not in attackers and "x" in attackers
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("s", "OP17-054")]), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).don_active == 0 and st.player(0).characters[0].rested
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("s", "OP17-054")]), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    if _activate(st, "s"):
        _drain(st)
    assert st.player(0).don_active == 2


def test_op17_055_xebec_unblockable_and_counter():
    st = match(player(0, XEBEC, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-055")
    _drain(st)
    assert st.player(0).don_active == 0 and "blockerless" in st.player(0).leader_turn_keywords
    st = match(player(0, ROCKS_LEADER, hand=["OP17-055"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-055")
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_op17_056_rocks_pirates_bounce_and_counter():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("a", "V:6:6000"), ch("x", "V:7:7000")]))
    play(st, 0, "OP17-056")
    _drain(st)
    assert _ids(st, 1) == ["x"] and st.player(1).hand == ["V:6:6000"]
    st = match(player(0, LEADER, hand=["OP17-056"], characters=[ch("r", ROCK, rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-056", target="r")
    _drain(st)
    assert power(st, 0, "r") == 5000


def test_op17_057_fullalead_stage():
    st = match(player(0, ROCKS_LEADER, hand=["V:1:1000"], stages=[ch("st", "OP17-057")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    assert st.pending_effect is not None
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 0, "leader") == 6000 and st.player(0).stages[0].rested and st.player(0).hand == []
