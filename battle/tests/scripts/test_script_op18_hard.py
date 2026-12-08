"""OP-18 cards that need replacement effects or rarer engine paths (round 2)."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    catalog,
    ch,
    choose,
    confirm,
    iid_of,
    keywords,
    legal_actions,
    match,
    play,
    player,
    power,
    ready,
    take_trigger,
)

YELLOW_OPP = "OP03-099"  # yellow Leader: can play Ten Finger Pistol (K.O. cost 5 or less)
BLUE_OPP = "OP18-041"  # blue Leader: can play Mr.9 (return cost 2 or less to hand)


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _opp_kos(st, target):
    """Seat 1 plays Ten Finger Pistol on its turn and picks ``target``."""
    st.turn_seat = 1
    st.player(1).don_active = max(4, st.player(1).don_active)
    st.player(1).don_given = max(4, st.player(1).don_given)
    play(st, 1, "OP18-115")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, target)


def _opp_bounces(st, target):
    """Seat 1 plays Mr.9 & Ms. Wednesday and returns ``target`` (cost 2 or less) to hand."""
    st.turn_seat = 1
    st.player(1).don_active = max(3, st.player(1).don_active)
    st.player(1).don_given = max(3, st.player(1).don_given)
    play(st, 1, "OP18-055")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, target)


def _finish_search(st, seat, dest="deck:bottom"):
    for _ in range(12):
        ps = st.pending_search
        if ps is None:
            return
        acts = legal_actions(st, seat, catalog)
        if ps.phase == "pick":
            act(st, seat, {"type": "skip_search"})
        elif ps.phase == "choose_dest":
            act(st, seat, {"type": "select_choice", "target_iid": dest})
        else:
            act(st, seat, next(a for a in acts if a["type"] == "order_search_bottom"))


def _ids(st, seat):
    return [c.iid for c in st.player(seat).characters]


def test_all_round2_ready():
    for cid in ["OP18-017", "OP18-026", "OP18-031", "OP18-037", "OP18-053", "OP18-054", "OP18-068", "OP18-069",
                "OP18-071", "OP18-082", "OP18-087", "OP18-097", "OP18-114"]:
        assert ready(cid), cid


def test_op18_017_zoro_leader_minus_2000_instead_once_per_turn():
    st = match(player(0, "OP18-001", characters=[ch("z", "OP18-017"), ch("a", "V:3:4000:Alabasta"), ch("b", "V:3:4000:Alabasta")]),
               player(1, YELLOW_OPP))
    _opp_kos(st, "a")
    confirm(st, 0, True)
    assert "a" in _ids(st, 0) and power(st, 0, "leader") == 3000
    # Once per turn: the second removal goes through.
    st.player(1).don_active = 4
    play(st, 1, "OP18-115")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, "b")
    assert st.pending_effect is None and "b" not in _ids(st, 0)


def test_op18_017_zoro_when_attacking_gives_rush():
    st = match(player(0, "OP18-001", characters=[ch("z", "OP18-017"), ch("a", "V:3:4000:Alabasta", summoning_sick=True)]),
               player(1, YELLOW_OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    assert set(st.pending_choice.options) == {"z", "a"}  # Zoro is Alabasta too
    choose(st, 0, "a")
    assert "rush" in keywords(st, 0, "a")


def test_op18_017_battle_ko_is_not_an_effect():
    st = match(player(0, "OP18-001", characters=[ch("z", "OP18-017"), ch("a", "V:3:4000:Alabasta", rested=True)]),
               player(1, YELLOW_OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "a")
    assert st.pending_effect is None and "a" not in _ids(st, 0)


def test_op18_026_sanji_trashes_himself_instead():
    st = match(player(0, "OP01-001", characters=[ch("s", "OP18-026"), ch("h", "V:2:2000:Straw Hat Crew")]),
               player(1, BLUE_OPP))
    _opp_bounces(st, "h")
    confirm(st, 0, True)
    assert _ids(st, 0) == ["h"] and "OP18-026" in st.player(0).trash


def test_op18_031_robin_rests_instead_on_opponent_turn_and_end_of_turn():
    st = match(player(0, "OP18-021", characters=[ch("r", "OP18-031"), ch("t", "V:3:4000")]), player(1, YELLOW_OPP))
    _opp_kos(st, "t")
    assert st.pending_choice.purpose == "replace_leave"
    choose(st, 0, "r")
    assert "t" in _ids(st, 0) and next(c for c in st.player(0).characters if c.iid == "r").rested
    st = match(player(0, "OP18-021", don_rested=2, characters=[ch("r", "OP18-031"), ch("w", "V:3:4000:Water Seven", rested=True)]),
               player(1, YELLOW_OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not next(c for c in st.player(0).characters if c.iid == "w").rested


def test_op18_037_yokozuna_can_rest_leader_don_or_stage():
    st = match(player(0, "OP18-021", characters=[ch("y", "OP18-037", rested=True)]),
               player(1, YELLOW_OPP, leader_don=3, don_active=2, stages=[ch("st", "VS:3")]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "y")
    attack_unblocked(st, 1, "leader", "y")
    opts = set(st.pending_choice.options)
    assert {"don", "st"} <= opts
    choose(st, 0, "st")
    assert st.player(1).stages[0].rested


def test_op18_053_father_day_top_or_bottom():
    st = match(player(0, BLUE_OPP, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:9:9000"], don_active=2, don_given=2), player(1, YELLOW_OPP))
    play(st, 0, "OP18-053")
    assert st.pending_search.eligible == []  # look only, nothing is taken
    _finish_search(st, 0)
    assert st.player(0).hand == []
    assert st.player(0).deck[0] == "V:9:9000" and sorted(st.player(0).deck[1:]) == ["V:1:1000", "V:2:2000", "V:3:3000"]
    st = match(player(0, BLUE_OPP, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:9:9000"], don_active=2, don_given=2), player(1, YELLOW_OPP))
    play(st, 0, "OP18-053")
    _finish_search(st, 0, dest="deck:top")
    assert st.player(0).deck[-1] == "V:9:9000"


def test_op18_054_mr8_trash_hand_instead_on_opponent_turn():
    bw = "V:2:2000:Baroque Works"
    st = match(player(0, BLUE_OPP, hand=["V:1:1000"], characters=[ch("m", "OP18-054"), ch("b", bw)]), player(1, BLUE_OPP))
    _opp_bounces(st, "b")
    _drain(st)
    assert "b" in _ids(st, 0) and st.player(0).hand == []


def test_op18_068_senor_pink_don_minus_instead_of_ko():
    st = match(player(0, "OP18-060", don_active=2, don_given=2, characters=[ch("p", "OP18-068", rested=True)]),
               player(1, YELLOW_OPP, leader_don=6), turn_seat=1)
    attack_unblocked(st, 1, "leader", "p")
    confirm(st, 0, True)
    p = st.player(0)
    assert "p" in _ids(st, 0) and p.don_active + p.don_rested == 1


def test_op18_068_senor_pink_on_play_deny_rest():
    st = match(player(0, "OP18-060", don_active=9, don_given=9),
               player(1, YELLOW_OPP, characters=[ch("t", "V:7:8000"), ch("x", "V:8:9000")]))
    play(st, 0, "OP18-068")
    _drain(st)
    assert st.player(1).deny_rest_until_opp_end_iids == ["t"]


def test_op18_069_sodomu_saves_franky_family():
    st = match(player(0, "OP18-060", don_active=1, don_given=1,
                      characters=[ch("s", "OP18-069"), ch("f", "V:3:4000:The Franky Family", rested=True)]),
               player(1, YELLOW_OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "f")
    confirm(st, 0, True)
    p = st.player(0)
    assert "f" in _ids(st, 0) and next(c for c in p.characters if c.iid == "s").rested and p.don_active == 0


def test_op18_071_trebol_shield_and_sugar_blocker():
    st = match(player(0, "OP18-060", don_active=1, don_given=1,
                      characters=[ch("t", "OP18-071"), ch("d", "V:2:2000:Donquixote Pirates")]), player(1, BLUE_OPP))
    _opp_bounces(st, "d")
    confirm(st, 0, True)
    assert "d" in _ids(st, 0) and st.player(0).don_active == 0
    st = match(player(0, "OP10-003", characters=[ch("t", "OP18-071")]), player(1, BLUE_OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "t") and power(st, 0, "t") == 8000
    st.turn_seat = 0
    assert power(st, 0, "t") == 6000


def test_op18_082_devon_copies_opponent_leader_power():
    st = match(player(0, "OP18-060", characters=[ch("d", "OP18-082")]), player(1, YELLOW_OPP, leader_don=0))
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "d") == 5000


def test_op18_087_stansen_only_big_characters():
    st = match(player(0, "OP18-060", characters=[ch("s", "OP18-087"), ch("g", "OP18-086")]), player(1, YELLOW_OPP))
    assert power(st, 0, "s") == 6000
    st.player(0).characters.append(ch("v", "V:3:4000"))
    assert power(st, 0, "s") == 4000


def test_op18_097_pentagram_reduces_holy_knights():
    from battle.engine import effective_play_cost

    st = match(player(0, "OP18-060", stages=[ch("p", "OP18-097")]), player(1, YELLOW_OPP))
    assert effective_play_cost(st, 0, "V:4:5000:Holy Knights of God", catalog) == 3
    assert effective_play_cost(st, 0, "V:4:5000:Five Elders", catalog) == 3
    assert effective_play_cost(st, 0, "V:1:1000:Holy Knights of God", catalog) == 1
    assert effective_play_cost(st, 0, "V:4:5000", catalog) == 4
    st = match(player(0, "OP03-076", stages=[ch("p", "OP18-097")]), player(1, YELLOW_OPP))
    assert effective_play_cost(st, 0, "V:4:5000:Holy Knights of God", catalog) == 4
    st = match(player(0, "OP18-060", deck=["V:1:1000"] * 5, don_active=1, don_given=1), player(1, YELLOW_OPP))
    hand0 = len(st.player(0).hand)
    play(st, 0, "OP18-097")
    assert len(st.player(0).hand) == hand0 + 1 and len(st.player(0).trash) == 2


def test_op18_114_wanze_reorder_life_and_trigger():
    st = match(player(0, "OP18-079", don_active=3, don_given=3, life=["V:1:1000", "V:2:2000", "V:3:3000"]), player(1, YELLOW_OPP))
    play(st, 0, "OP18-114")
    _finish_search(st, 0)
    assert sorted(st.player(0).life) == ["V:1:1000", "V:2:2000", "V:3:3000"]
    st = match(player(0, "OP18-079"), player(1, YELLOW_OPP, characters=[ch("t", "V:5:6000")]))
    take_trigger(st, 0, "OP18-114")
    _drain(st)
    assert st.player(1).characters == []
