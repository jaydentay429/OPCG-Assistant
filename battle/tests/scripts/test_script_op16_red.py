"""OP-16 red cards (OP16-001 to OP16-021) run in script mode."""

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

from battle.engine import effective_play_cost

ACE = "OP16-001"
LEADER = "VL:5000"
WB_LEADER = "VL:5000:Whitebeard Pirates"
RHP_LEADER = "VL:5000:Red-Haired Pirates"
OPP = "VL:5000"
E8 = "V:7:8000"          # Character card with exactly 8000 power
WB8 = "V:7:8000:Whitebeard Pirates"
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


def test_all_op16_red_ready():
    for n in [1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21]:
        assert ready(f"OP16-{n:03d}"), n


def test_op16_001_ace_rush_for_luffy_or_8000_wb():
    st = match(player(0, ACE, characters=[ch("w", WB8, summoning_sick=True), ch("s", "V:5:7000:Whitebeard Pirates", summoning_sick=True),
                                          ch("l", "OP16-015", summoning_sick=True)]), player(1, OPP))
    assert _activate(st, "leader")
    assert set(st.pending_choice.options) == {"w"}  # Q&A: 7000 WB does not count; Luffy needs 8000 too
    choose(st, 0, "w")
    assert can_attack(st, 0, "w")


def test_op16_002_izo_reveal_8000_draw():
    for hand, drawn in (([E8], 2), (["V:7:9000"], 1)):
        st = match(player(0, LEADER, hand=list(hand), don_active=1, don_given=1), player(1, OPP))
        play(st, 0, "OP16-002")
        _drain(st)
        assert len(st.player(0).hand) == drawn


def test_op16_003_newgate_leader_double_attack_and_debuff():
    st = match(player(0, LEADER, characters=[ch("n", "OP16-003")]), player(1, OPP))
    assert power(st, 0, "leader") == 7000
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert power(st, 0, "leader") == 5000
    st = match(player(0, LEADER, hand=[E8, E8], don_active=8, don_given=8), player(1, OPP, characters=[ch("a", "V:9:9000")]))
    play(st, 0, "OP16-003")
    _drain(st)
    assert power(st, 1, "a") == 3000 and len(st.player(0).hand) == 2


def test_op16_003_double_attack_on_leader():
    from battle.engine import live_leader_keywords

    st = match(player(0, LEADER, characters=[ch("n", "OP16-003")]), player(1, OPP))
    assert "double_attack" in live_leader_keywords(st, 0, catalog)


def test_op16_005_thatch_cost_with_8000_wb():
    st = match(player(0, LEADER, characters=[ch("w", WB8)]), player(1, OPP))
    assert effective_play_cost(st, 0, "OP16-005", catalog) == 5
    st = match(player(0, LEADER, characters=[ch("w", E8)]), player(1, OPP))
    assert effective_play_cost(st, 0, "OP16-005", catalog) == 8


def test_op16_006_shanks_rest_two_ko_4000():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("a", "V:3:4000"), ch("b", "V:4:5000")]))
    play(st, 0, "OP16-006")
    _drain(st)
    assert _ids(st, 1) == ["b"] and st.player(0).don_active == 0


def test_op16_007_jozu_reveal_debuff():
    st = match(player(0, LEADER, hand=[E8], don_active=7, don_given=7), player(1, OPP, characters=[ch("a", "V:3:4000")]))
    play(st, 0, "OP16-007")
    _drain(st)
    assert power(st, 1, "a") == 3000


def test_op16_008_squard_trash_10000_base():
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=[ch("t", "V:9:10000"), ch("u", "V:9:11000")]),
               player(1, OPP, characters=[ch("a", "V:7:8000"), ch("b", "V:8:9000")]))
    play(st, 0, "OP16-008")
    confirm(st, 0, True)
    pc = st.pending_choice
    if pc is not None and pc.seat == 0 and set(pc.options) <= {"t", "u"}:
        assert pc.options == ["t"]
        choose(st, 0, "t")
    _drain(st)
    assert "t" not in _ids(st, 0) and _ids(st, 1) == ["b"]


def test_op16_009_jil_trash_8000_rush_and_buff():
    st = match(player(0, LEADER, hand=[E8], don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP16-009")
    _drain(st)
    iid = st.player(0).characters[0].iid
    assert can_attack(st, 0, iid) and power(st, 0, iid) == 7000
    act(st, 0, {"type": "end_turn"})
    assert power(st, 0, iid) == 7000


def test_op16_010_namule_ko_base_2000():
    st = match(player(0, LEADER, hand=[E8], don_active=1, don_given=1), player(1, OPP, characters=[ch("a", "V:2:2000"), ch("b", "V:2:3000")]))
    play(st, 0, "OP16-010")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op16_011_vista_draw_and_attack_ko_two():
    st = match(player(0, LEADER, characters=[ch("v", "OP16-011", don_attached=1)]),
               player(1, OPP, characters=[ch("a", "V:2:2000"), ch("b", "V:1:1000"), ch("c", "V:2:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "v", "target_iid": "leader"})
    _drain(st)
    assert _ids(st, 1) == ["c"]


def test_op16_012_beckman_plays_shanks_at_10_don():
    for don, played in ((10, True), (9, False)):
        st = match(player(0, RHP_LEADER, hand=["OP16-006"], don_active=don, don_given=don), player(1, OPP))
        play(st, 0, "OP16-012")
        _drain(st)
        assert ("OP16-006" in _cids(st, 0)) == played


def test_op16_013_mcguy_on_ko():
    st = match(player(0, LEADER, characters=[ch("m", "OP16-013", rested=True)]),
               player(1, OPP, leader_don=3, characters=[ch("a", "V:7:8000"), ch("b", "V:8:9000")]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "m")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op16_014_marco_ko_himself_for_another():
    st = match(player(0, LEADER, characters=[ch("m", "OP16-014"), ch("v", "V:3:4000")]), player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "v")
    confirm(st, 0, True)
    _drain(st)
    assert "v" in _ids(st, 0)


def test_op16_015_luffy_cost_and_base_7000():
    for lead, don, cost in ((ACE, 6, 2), (ACE, 5, 4), (LEADER, 6, 4)):
        st = match(player(0, lead, don_active=don, don_given=don), player(1, OPP))
        assert effective_play_cost(st, 0, "OP16-015", catalog) == cost
    st = match(player(0, "VL:3000", hand=[E8], characters=[ch("l", "OP16-015")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 0, "leader") == 7000 and power(st, 0, "l") == 7000


def test_op16_017_oars_needs_big_wb():
    st = match(player(0, LEADER, characters=[ch("o", "OP16-017")]), player(1, OPP))
    assert power(st, 0, "o") == 4000
    st = match(player(0, LEADER, characters=[ch("o", "OP16-017"), ch("w", WB8)]), player(1, OPP))
    assert power(st, 0, "o") == 4000  # cost 7 is not enough
    st = match(player(0, LEADER, characters=[ch("o", "OP16-017"), ch("w", "V:8:8000:Whitebeard Pirates")]), player(1, OPP))
    assert power(st, 0, "o") == 8000


def test_op16_018_rockstar_trash_6000_once():
    st = match(player(0, LEADER, hand=["V:5:6000"], characters=[ch("r", "OP16-018"), ch("h", "V:3:4000:Red-Haired Pirates")]),
               player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "h")
    _drain(st)
    assert "h" in _ids(st, 0) and st.player(0).hand == []
    st = match(player(0, LEADER, hand=["V:5:5000"], characters=[ch("r", "OP16-018"), ch("h", "V:3:4000:Red-Haired Pirates")]),
               player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "h")
    _drain(st)
    assert "h" not in _ids(st, 0)


def test_op16_019_play_two_8000_wb_and_trigger():
    st = match(player(0, LEADER, hand=[WB8, WB8, "V:7:9000:Whitebeard Pirates"], don_active=9, don_given=9), player(1, OPP))
    play(st, 0, "OP16-019")
    _drain(st)
    assert _cids(st, 0) == [WB8, WB8]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP16-019")
    st.turn_seat = 0
    assert power(st, 0, "leader") == 6000


def test_op16_020_draw_and_counter():
    st = match(player(0, LEADER, hand=[E8], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP16-020")
    _drain(st)
    assert len(st.player(0).hand) == 2 and st.player(0).don_active == 0
    st = match(player(0, LEADER, hand=["OP16-020", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP16-020")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op16_021_moby_dick_search_and_don():
    st = match(player(0, WB_LEADER, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP16-021")
    assert st.pending_search is not None
    st = match(player(0, LEADER, don_rested=1, don_given=1, stages=[ch("s", "OP16-021")], characters=[ch("c", "V:3:4000")]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).stages == [] and "OP16-021" in st.player(0).trash
    assert st.player(0).leader_don + sum(c.don_attached for c in st.player(0).characters) == 1
