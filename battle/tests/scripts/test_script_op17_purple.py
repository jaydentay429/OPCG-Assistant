"""OP-17 purple cards (OP17-058 to OP17-078) run in script mode."""

from __future__ import annotations

from harness import (
    act,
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

from battle.engine import effective_counter

KAIDO = "OP17-058"
LEADER = "VL:5000"
AKP_LEADER = "VL:5000:Animal Kingdom Pirates"
OPP = "VL:5000"
BIG = "V:10:12000"


def _drain(st):
    for _ in range(12):
        assert st.pending_choice is None or st.pending_choice.target_kind != "hand_card" or st.pending_choice.seat == 0
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _ids(st, seat):
    return [c.iid for c in st.player(seat).characters]


def _don(st, seat=0):
    p = st.player(seat)
    return p.don_active, p.don_rested, p.don_given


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


def test_all_op17_purple_ready():
    for n in range(58, 79):
        assert ready(f"OP17-{n:03d}"), n


def test_op17_058_kaido_leader_don_minus_debuff_both_turns():
    st = match(player(0, KAIDO, don_active=2, don_given=2), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 1, "a") == 4000 and st.player(0).don_given == 1
    st = match(player(0, KAIDO, don_active=1, don_given=1, characters=[ch("m", "V:1:1000")]),
               player(1, OPP, leader_don=1, characters=[ch("a", "V:5:6000")]), turn_seat=1)
    _attack_me(st)
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 1, "a") == 4000 and st.player(0).don_given == 0


def test_op17_059_aramaki_draw_and_ko_two():
    st = match(player(0, LEADER, don_active=8, don_given=8),
               player(1, OPP, characters=[ch("a", "V:2:2000"), ch("b", "V:1:1000"), ch("c", "V:3:3000")]))
    play(st, 0, "OP17-059")
    _drain(st)
    assert len(st.player(0).hand) == 1 and _ids(st, 1) == ["c"] and st.player(0).don_given == 7


def test_op17_060_ulti_page_one():
    st = match(player(0, AKP_LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("a", "V:2:3000"), ch("b", "V:3:4000")]))
    play(st, 0, "OP17-060")
    _drain(st)
    assert _ids(st, 1) == ["b"] and _don(st) == (1, 6, 7)
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("a", "V:2:3000")]))
    play(st, 0, "OP17-060")
    _drain(st)
    assert _ids(st, 1) == ["a"] and st.player(0).don_given == 6


def test_op17_061_lead_performers_life_and_swap():
    st = match(player(0, AKP_LEADER, don_active=10, don_given=10, deck=["V:7:7000"] + ["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP17-061")
    _drain(st)
    assert st.player(0).life[0] == "V:7:7000" and len(st.player(0).life) == 5 and st.player(0).don_given == 9
    st = match(player(0, LEADER, hand=["OP17-064", "V:1:1000"], characters=[ch("l", "OP17-061")]), player(1, OPP))
    assert _activate(st, "l")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP17-064"] and "OP17-061" in st.player(0).trash


def test_op17_062_kaido_don_returned_once_on_your_turn():
    st = match(player(0, KAIDO, don_active=2, don_given=2, characters=[ch("k", "OP17-062")]), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    st.player(0).don_rested = 0
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st)
    # Returned 1 (2 -> 1), then +1 active from DON deck and set 1 active.
    assert st.player(0).don_given == 2 and st.player(0).don_active == 2


def test_op17_063_kaido_counter_aura_and_negate_ko():
    st = match(player(0, LEADER, hand=["V:5:6000", "OP17-064"], characters=[ch("k", "OP17-063")]), player(1, OPP))
    assert effective_counter(st, 0, "OP17-064", catalog) == 1000
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("k", "OP17-063", summoning_sick=True)]),
               player(1, OPP, characters=[ch("a", "V:6:6000"), ch("x", "V:7:7000")]))
    assert _activate(st, "k")
    _drain(st)
    assert _ids(st, 1) == ["x"] and st.player(0).don_given == 0
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("k", "OP17-063")]),
               player(1, OPP, characters=[ch("a", "V:6:6000")]))
    if _activate(st, "k"):
        _drain(st)
    assert _ids(st, 1) == ["a"]


def _king_and_black_maria():
    for cid, want in (("OP17-064", 7000), ("OP17-072", 6000)):
        st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("k", cid)]), player(1, OPP, leader_don=1), turn_seat=1)
        _attack_me(st)
        confirm(st, 0, True)
        _drain(st)
        assert power(st, 0, "leader") == want and st.player(0).hand == []


def test_op17_065_queen_draw_and_two_cannot_attack():
    st = match(player(0, LEADER, don_active=10, don_given=10),
               player(1, OPP, characters=[ch("a", "V:5:5000"), ch("b", "V:4:4000"), ch("x", "V:6:6000")]))
    play(st, 0, "OP17-065")
    _drain(st)
    assert len(st.player(0).hand) == 1
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    attackers = {a.get("attacker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "attack"}
    assert "a" not in attackers and "b" not in attackers and "x" in attackers


def _orochi_and_kanjuro():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("b", BIG)], deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP17-066")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP17-066")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_given == 2
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("b", BIG)]), player(1, OPP, characters=[ch("a", "V:9:9000")]))
    play(st, 0, "OP17-067")
    _drain(st)
    assert st.player(1).characters[0].rested


def test_op17_068_sasaki_trash_two_for_two_rested_don():
    st = match(player(0, AKP_LEADER, hand=["V:1:1000", "V:2:2000"], don_given=3, characters=[ch("s", "OP17-068")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_given == 5 and st.player(0).don_rested == 2


def test_op17_069_jack_debuff():
    st = match(player(0, AKP_LEADER, don_active=10, don_given=10), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP17-069")
    _drain(st)
    assert power(st, 1, "a") == 4000


def test_op17_071_whos_who_ko_and_trigger():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("a", "V:2:2000"), ch("b", "V:2:3000")]))
    play(st, 0, "OP17-071")
    _drain(st)
    assert _ids(st, 1) == []
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP17-071")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP17-071"]


def _hawkins_and_yamato():
    st = match(player(0, AKP_LEADER, hand=["V:1:1000"], don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP17-073")
    _drain(st)
    assert st.player(0).don_given == 4 and st.player(0).don_active == 1
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP17-074")
    _drain(st)
    assert st.player(0).don_given == 4 and st.player(0).don_rested == 4


def test_op17_075_drake_don_minus_two_trash_opponent_hand():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, hand=["V:1:1000", "V:2:2000"]))
    play(st, 0, "OP17-075")
    _drain(st)  # official Q&A: you pick face-down, so the opponent never gets the choice
    assert len(st.player(1).hand) == 1 and len(st.player(1).trash) == 1 and st.player(0).don_given == 2


def test_op17_076_counter_and_trigger():
    st = match(player(0, LEADER, hand=["OP17-076", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-076")
    _drain(st)
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP17-076")
    _drain(st)
    assert st.player(0).don_given == 0 and len([c for c in st.player(0).hand if c != "OP17-076"]) == 2


def _ramp_events():
    for cid, rest in (("OP17-077", 3), ("OP17-078", 2)):
        st = match(player(0, AKP_LEADER, hand=["V:1:1000", "V:2:2000"], don_active=rest + (1 if cid.endswith("77") else 2), don_given=6),
                   player(1, OPP))
        play(st, 0, cid)
        _drain(st)
        assert st.player(0).hand == [] and st.player(0).don_given == 9
    st = match(player(0, LEADER, hand=["OP17-077"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-077")
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).don_given == 0
    st = match(player(0, LEADER, hand=["OP17-078"], don_active=2, don_given=2), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-078")
    _drain(st)
    assert power(st, 0, "leader") == 9000


def test_op17_064_king_trash_for_battle_buff():
    _king_and_black_maria()


def test_op17_066_orochi_needs_cost_10():
    _orochi_and_kanjuro()


def test_op17_067_kanjuro_needs_cost_10():
    _orochi_and_kanjuro()


def test_op17_072_black_maria_trash_for_battle_buff():
    _king_and_black_maria()


def test_op17_073_hawkins_gain_active_don():
    _hawkins_and_yamato()


def test_op17_074_yamato_gain_rested_don():
    _hawkins_and_yamato()


def test_op17_077_ramp_and_leader_counter():
    _ramp_events()


def test_op17_078_ramp_and_counter():
    _ramp_events()
