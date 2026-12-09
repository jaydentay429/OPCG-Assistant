"""OP-17 black cards (OP17-079 to OP17-098) run in script mode."""

from __future__ import annotations

from harness import (
    act,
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
    take_trigger,
)

from battle.engine import effective_character_cost

LUFFY = "OP17-079"
LEADER = "VL:5000"
ELB_LEADER = "VL:5000:Elbaph"
OPP = "VL:5000"
BIG = "V:12:12000"
ELB = "V:2:2000:Elbaph"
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


def _cost(st, seat, iid):
    inst = next(c for c in st.player(seat).characters if c.iid == iid)
    return effective_character_cost(st, seat, inst, catalog)


def test_all_op17_black_ready():
    for n in range(79, 99):
        assert ready(f"OP17-{n:03d}"), n


def test_op17_079_luffy_leader_gives_cost12_blocker():
    st = match(player(0, LUFFY, characters=[ch("b", BIG), ch("s", "V:11:11000")]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "b") and "blocker" not in keywords(st, 0, "s")
    st = match(player(0, LEADER, characters=[ch("b", BIG)]), player(1, OPP), turn_seat=1)
    assert "blocker" not in keywords(st, 0, "b")


def test_op17_080_usopp_power_and_search_trash_rest():
    st = match(player(0, LEADER, characters=[ch("u", "OP17-080")]), player(1, OPP, characters=[ch("b", BIG)]))
    assert power(st, 0, "u") == 5000
    st = match(player(0, LEADER, characters=[ch("u", "OP17-080")]), player(1, OPP))
    assert power(st, 0, "u") == 2000
    st = match(player(0, LEADER, deck=["V:1:1000", ELB, "V:3:3000", "V:4:4000"], don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP17-080")
    ids = [a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")]
    assert set(ids) == {ELB}


def test_op17_081_gerd_cost_and_trash_return():
    st = match(player(0, ELB_LEADER, characters=[ch("g", "OP17-081")]), player(1, OPP))
    assert _cost(st, 0, "g") == 14
    st = match(player(0, LEADER, characters=[ch("g", "OP17-081")]), player(1, OPP))
    assert _cost(st, 0, "g") == 2
    st = match(player(0, LEADER, hand=["V:1:1000"], don_active=2, don_given=2, trash=["OP17-081", "V:9:9000", "V:8:8000"]), player(1, OPP))
    play(st, 0, "OP17-081")
    confirm(st, 0, True)
    if st.pending_choice is not None and st.pending_choice.target_kind == "hand_card":
        choose(st, 0, st.pending_choice.options[0])
    pc = st.pending_choice
    assert pc is not None and not any("OP17-081" in str(o) or "V:9:9000" in str(o) for o in pc.options), pc.options
    choose(st, 0, pc.options[0])
    assert "V:8:8000" in st.player(0).hand


def test_op17_082_sanji_draw2_trash2():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP17-082")
    _drain(st)
    assert st.player(0).hand == [] and len(st.player(0).trash) == 2


def test_op17_083_jinbe_blocker_and_power_with_12():
    st = match(player(0, LEADER, characters=[ch("j", "OP17-083"), ch("b", BIG)]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "j") and power(st, 0, "j") == 5000
    st = match(player(0, LEADER, characters=[ch("j", "OP17-083")]), player(1, OPP), turn_seat=1)
    assert "blocker" not in keywords(st, 0, "j") and power(st, 0, "j") == 2000


def test_op17_084_chopper_unblockable():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", BIG)]), player(1, OPP))
    play(st, 0, "OP17-084")
    choose(st, 0, "b")
    assert "blockerless" in keywords(st, 0, "b")


def test_op17_085_dorry_plays_brogy_then_no_more_characters():
    st = match(player(0, ELB_LEADER, hand=["V:1:1000"], don_active=7, don_given=7, trash=["OP17-092"]), player(1, OPP))
    play(st, 0, "OP17-085")
    _drain(st)
    assert sorted(c.card_id for c in st.player(0).characters) == ["OP17-085", "OP17-092"]
    assert st.player(0).hand == ["V:1:1000"] and st.player(0).don_active >= 1
    assert not any(a["type"] == "play_card" for a in legal_actions(st, 0, catalog))


def test_op17_092_brogy_plays_dorry_from_hand():
    st = match(player(0, ELB_LEADER, hand=["OP17-085"], don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP17-092")
    _drain(st)
    assert sorted(c.card_id for c in st.player(0).characters) == ["OP17-085", "OP17-092"]
    st = match(player(0, LEADER, hand=["OP17-085"], don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP17-092")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP17-092"]


def test_op17_086_nami_trash_elbaph_draw2():
    st = match(player(0, LEADER, hand=[ELB], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-086")
    _drain(st)
    assert len(st.player(0).hand) == 2 and st.player(0).trash == [ELB]


def test_op17_087_robin_debuff_with_12():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("b", BIG), ch("a", "V:5:6000")]))
    play(st, 0, "OP17-087")
    choose(st, 0, "a")
    assert power(st, 1, "a") == 3000


def test_op17_089_saul_cost_and_search():
    st = match(player(0, LEADER, characters=[ch("s", "OP17-089")]), player(1, OPP))
    assert _cost(st, 0, "s") == 16
    st = match(player(0, LEADER, deck=["V:1:1000", ELB, "V:3:3000"], don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP17-089")
    act(st, 0, next(a for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id") == ELB))
    for _ in range(3):
        acts = [a for a in legal_actions(st, 0, catalog) if a["type"] in {"confirm_search"}]
        if not acts:
            break
        act(st, 0, acts[0])
    assert ELB in st.player(0).hand and sorted(st.player(0).trash) == ["V:1:1000", "V:3:3000"]


def test_op17_090_franky_ko_and_091_brook_discard():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("b", BIG), ch("a", "V:2:2000")]))
    play(st, 0, "OP17-090")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op17_091_brook_opponent_discards():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("b", BIG)]), player(1, OPP, hand=["V:1:1000", "V:2:2000"]))
    play(st, 0, "OP17-091")
    assert st.pending_choice is not None and st.pending_choice.seat == 1
    _drain(st)
    assert len(st.player(1).hand) == 1


def test_op17_093_luffy_rush_and_replay():
    st = match(player(0, LEADER, don_active=8, don_given=8, characters=[ch("b", BIG)], trash=["V:2:2000"]), player(1, OPP))
    play(st, 0, "OP17-093")
    _drain(st)
    assert len(st.player(0).hand) == 1 and any(c.card_id == "V:2:2000" for c in st.player(0).characters)
    luffy = next(c.iid for c in st.player(0).characters if c.card_id == "OP17-093")
    assert can_attack(st, 0, luffy)


def test_op17_094_rodo_cost():
    st = match(player(0, ELB_LEADER, characters=[ch("r", "OP17-094")]), player(1, OPP))
    assert _cost(st, 0, "r") == 13


def test_op17_095_zoro_trash_three_to_bottom_instead():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 3, characters=[ch("z", "OP17-095"), ch("v", "V:3:4000")]), player(1, CP), turn_seat=1)
    st.player(1).hand.append("OP18-115")
    st.player(1).don_active = 4
    st.player(1).don_given = 4
    play(st, 1, "OP18-115")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, "v")
    _drain(st)
    assert _ids(st, 0) == ["z", "v"] and st.player(0).trash == []


def test_op17_096_counter_and_trigger():
    st = match(player(0, LEADER, hand=["OP17-096"], don_active=1, don_given=1, characters=[ch("b", BIG)]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-096")
    _drain(st)
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, trash=[ELB]), player(1, OPP))
    take_trigger(st, 0, "OP17-096")
    _drain(st)
    assert ELB in st.player(0).hand


def test_op17_097_minus_cost_all_and_counter():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("a", "V:3:3000"), ch("b", "V:5:5000")]))
    play(st, 0, "OP17-097")
    _drain(st)
    assert _cost(st, 1, "a") == 2 and _cost(st, 1, "b") == 4
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _cost(st, 1, "a") == 3
    st = match(player(0, LEADER, hand=["OP17-097"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-097")
    assert power(st, 0, "leader") == 8000


def test_op17_098_kong_gun():
    st = match(player(0, LEADER, don_active=7, don_given=7, characters=[ch("b", BIG)]),
               player(1, OPP, characters=[ch("a", "V:6:6000"), ch("c", "V:5:5000"), ch("x", "V:7:7000")]))
    play(st, 0, "OP17-098")
    _drain(st)
    assert _ids(st, 1) == ["x"]
    st = match(player(0, LEADER, hand=["OP17-098"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-098")
    assert power(st, 0, "leader") == 8000
