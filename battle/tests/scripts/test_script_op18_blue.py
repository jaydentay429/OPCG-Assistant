"""OP-18 blue cards (OP18-041 to OP18-059) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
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
)

BW = "V:3:4000:Baroque Works"
BW_SMALL = "V:2:2000:Baroque Works"


def _drain(st, seat):
    """Resolve whatever the effect asks next by taking the first option."""
    for _ in range(10):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def test_all_blue_scripts_ready():
    for cid in ["OP18-041", "OP18-042", "OP18-044", "OP18-045", "OP18-046", "OP18-047", "OP18-048",
                "OP18-049", "OP18-050", "OP18-051", "OP18-052", "OP18-055", "OP18-056", "OP18-057",
                "OP18-058", "OP18-059"]:
        assert ready(cid), cid


def test_op18_041_all_sunday_leader_needs_base_3000():
    def run(victim):
        st = match(player(0, "OP18-041", characters=[ch("v", victim, rested=True)]),
                   player(1, "OP01-001", hand=["V:1:1000", "V:1:1000"], leader_don=2), turn_seat=1)
        hand0 = len(st.player(0).hand)
        attack_unblocked(st, 1, "leader", "v")
        _drain(st, 1)
        return len(st.player(0).hand) - hand0, len(st.player(1).hand)

    assert run(BW) == (1, 1)  # draw 1, opponent trashes 1
    assert run(BW_SMALL) == (0, 2)  # base power 2000: nothing
    assert run("V:3:4000") == (0, 2)  # not Baroque Works


def test_op18_042_hack_gives_rested_don_to_dressrosa_once():
    st = match(player(0, "OP18-041", don_rested=2,
                      characters=[ch("h", "OP18-042"), ch("d", "V:3:4000:Dressrosa"), ch("o", "V:3:4000")]),
               player(1, "OP01-001"))
    act(st, 0, {"type": "activate_main", "source_iid": "h"})
    _choose_if_needed(st, 0)
    assert "o" not in (st.pending_choice.options if st.pending_choice else [])
    if st.pending_choice:
        choose(st, 0, "d" if "d" in st.pending_choice.options else st.pending_choice.options[0])
    assert st.player(0).don_rested == 1
    assert not any(a["type"] == "activate_main" and a.get("source_iid") == "h" for a in legal_actions(st, 0, catalog))


def _choose_if_needed(st, seat):
    if st.pending_effect is not None:
        confirm(st, seat, True)


def test_op18_042_hack_on_ko_draws():
    st = match(player(0, "OP18-041", characters=[ch("h", "OP18-042", rested=True)]),
               player(1, "OP01-001", leader_don=1), turn_seat=1)
    hand0 = len(st.player(0).hand)
    attack_unblocked(st, 1, "leader", "h")
    assert len(st.player(0).hand) == hand0 + 1


def test_op18_044_beans_draw_then_trash_and_don_buff():
    st = match(player(0, "OP18-041", hand=["V:1:1000"], don_active=3, don_given=3), player(1, "OP01-001"))
    play(st, 0, "OP18-044")
    _drain(st, 0)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1
    b = iid_of(st, 0, "OP18-044")
    assert power(st, 0, b) == 4000
    next(c for c in st.player(0).characters if c.iid == b).don_attached = 1
    assert power(st, 0, b) == 4000 + 1000 + 1000  # DON!! +1000 and [DON!! x1] +1000


def test_op18_045_mr_prince_counts_events_and_is_sanji():
    from battle.effects import _treated_as_names

    st = match(player(0, "OP18-041", trash=["VE:1"] * 10 + ["V:1:1000"] * 3, characters=[ch("p", "OP18-045")]),
               player(1, "OP01-001"))
    assert power(st, 0, "p") == 6000
    st.player(0).trash = ["VE:1"] * 4
    assert power(st, 0, "p") == 4000
    assert "Sanji" in _treated_as_names(catalog("OP18-045"))


def test_op18_046_mr0_draws_and_gives_don():
    st = match(player(0, "OP18-041", don_active=9, don_given=9, don_rested=4, characters=[ch("a", "V:1:1000")]),
               player(1, "OP01-001"))
    hand0 = len(st.player(0).hand)
    play(st, 0, "OP18-046")
    _drain(st, 0)
    assert len(st.player(0).hand) == hand0 + 2
    total_attached = st.player(0).leader_don + sum(c.don_attached for c in st.player(0).characters)
    assert total_attached == 6  # 2 each: Leader, the old Character and Mr.0 itself


def test_op18_046_mr0_leader_base_7000_on_opponent_attack():
    st = match(player(0, "OP18-041", hand=["V:1:1000"], characters=[ch("m", "OP18-046")]),
               player(1, "OP01-001", leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st, 0)
    assert st.player(0).hand == [] and power(st, 0, "leader") == 7000


def test_op18_047_mr1_leader_unblockable():
    st = match(player(0, "OP18-041", don_active=2, don_given=2), player(1, "OP01-001"))
    play(st, 0, "OP18-047")
    assert "blockerless" in _leader_keywords(st, 0)
    st = match(player(0, "OP03-040", don_active=2, don_given=2), player(1, "OP01-001"))
    play(st, 0, "OP18-047")
    assert "blockerless" not in _leader_keywords(st, 0)


def _leader_keywords(st, seat):
    from battle.engine import live_leader_keywords

    return live_leader_keywords(st, seat, catalog)


def test_op18_048_doublefinger_rush_and_plays_bw():
    st = match(player(0, "OP18-041", hand=["V:5:6000:Baroque Works", "V:6:7000:Baroque Works", "V:2:2000"],
                      don_active=6, don_given=6), player(1, "OP01-001"))
    play(st, 0, "OP18-048")
    assert st.pending_choice.options == ["hand:0:V:5:6000:Baroque Works"]
    choose(st, 0, "hand:0:V:5:6000:Baroque Works")
    assert any(c.card_id == "V:5:6000:Baroque Works" for c in st.player(0).characters)
    assert can_attack(st, 0, iid_of(st, 0, "OP18-048"))


def test_op18_049_bon_kurei_searches_bw():
    deck = ["V:1:1000", BW, "V:1:1000", "V:1:1000", "V:1:1000", "V:9:9000"]
    st = match(player(0, "OP18-041", deck=deck, don_active=5, don_given=5, don_rested=1), player(1, "OP01-001"))
    play(st, 0, "OP18-049")
    ps = st.pending_search
    assert ps is not None and BW in ps.revealed
    act(st, 0, {"type": "search_pick", "card_id": BW} if False else _search_pick_action(st, BW))
    _finish_search(st)
    _drain(st, 0)
    assert BW in st.player(0).hand
    assert st.player(0).deck[0] == "V:9:9000"


def _search_pick_action(st, card_id):
    for a in legal_actions(st, 0, catalog):
        if "search" in a["type"] and a.get("card_id") == card_id:
            return a
    raise AssertionError(legal_actions(st, 0, catalog))


def _finish_search(st):
    for _ in range(20):
        if st.pending_search is None:
            return
        acts = [a for a in legal_actions(st, 0, catalog) if "search" in a["type"]]
        done = [a for a in acts if a["type"] in {"search_done", "search_finish", "search_confirm"}]
        act(st, 0, (done or acts)[0])


def test_op18_050_mr3_blocker_and_deny_attack():
    st = match(player(0, "OP18-041", don_active=5, don_given=5),
               player(1, "OP01-001", characters=[ch("big", "V:7:8000"), ch("huge", "V:8:9000")]))
    play(st, 0, "OP18-050")
    assert "blocker" in keywords(st, 0, iid_of(st, 0, "OP18-050"))
    # Only one legal target ("up to 1"): the engine takes it without asking.
    assert st.player(1).deny_attack_until_opp_end_iids == ["big"]
    act(st, 0, {"type": "end_turn"})
    assert not can_attack(st, 1, "big") and can_attack(st, 1, "huge")


def test_op18_050_needs_bw_leader():
    st = match(player(0, "OP03-040", don_active=5, don_given=5), player(1, "OP01-001", characters=[ch("big", "V:7:8000")]))
    play(st, 0, "OP18-050")
    assert st.pending_choice is None and st.player(1).deny_attack_until_opp_end_iids == []


def _pay_don(st, seat):
    while st.pending_choice is not None and st.pending_choice.options == ["don"]:
        choose(st, seat, "don")


def test_op18_051_merry_christmas_bottoms_two():
    st = match(player(0, "OP18-041", don_active=7, don_given=7),
               player(1, "OP01-001", characters=[ch("a", "V:6:7000"), ch("b", "V:5:6000"), ch("c", "V:7:8000")]))
    play(st, 0, "OP18-051")
    confirm(st, 0, True)
    _pay_don(st, 0)
    assert st.player(0).don_active == 0  # 2 to play + 5 for the cost
    assert "c" not in st.pending_choice.options
    choose(st, 0, "a")
    choose(st, 0, "b")
    assert [c.iid for c in st.player(1).characters] == ["c"]
    assert st.player(1).deck[-2:] in (["V:6:7000", "V:5:6000"], ["V:5:6000", "V:6:7000"])


def test_op18_052_valentine_plays_cost3_bw():
    st = match(player(0, "OP18-041", hand=[BW, "V:4:5000:Baroque Works"], don_active=5, don_given=5),
               player(1, "OP01-001"))
    play(st, 0, "OP18-052")
    assert st.pending_choice.options == [f"hand:0:{BW}"]
    choose(st, 0, f"hand:0:{BW}")
    assert any(c.card_id == BW for c in st.player(0).characters)


def test_op18_055_mr9_bounces_cost2():
    st = match(player(0, "OP18-041", don_active=3, don_given=3),
               player(1, "OP01-001", characters=[ch("s", "V:2:3000"), ch("m", "V:3:4000")]))
    play(st, 0, "OP18-055")
    assert st.pending_choice.options == ["s"]
    choose(st, 0, "s")
    assert "V:2:3000" in st.player(1).hand


def test_op18_056_mr13_cost_then_discard():
    st = match(player(0, "OP18-041", don_active=2, don_given=2, characters=[ch("b", BW), ch("o", "V:3:4000")]),
               player(1, "OP01-001", hand=["V:1:1000", "V:1:1000"]))
    play(st, 0, "OP18-056")
    if st.pending_effect is not None:
        confirm(st, 0, True)
    assert st.pending_choice.options == ["b"]  # not itself, not non-BW
    choose(st, 0, "b")
    _drain(st, 0)
    assert st.player(0).deck[-1] == BW and len(st.player(1).hand) == 1
    # No other BW Character: no discard.
    st = match(player(0, "OP18-041", don_active=2, don_given=2), player(1, "OP01-001", hand=["V:1:1000"]))
    play(st, 0, "OP18-056")
    _drain(st, 0)
    assert len(st.player(1).hand) == 1


def test_op18_057_atomic_dicer_main_and_counter():
    st = match(player(0, "OP18-041", don_active=4, don_given=4),
               player(1, "OP01-001", characters=[ch("t", "V:5:6000"), ch("x", "V:6:7000")]))
    play(st, 0, "OP18-057")
    confirm(st, 0, True)
    _pay_don(st, 0)
    assert st.pending_choice.options == ["t"]
    choose(st, 0, "t")
    assert st.player(0).don_active == 0 and "V:5:6000" in st.player(1).hand
    st = match(player(0, "OP18-041", hand=["OP18-057"], don_active=1, don_given=1),
               player(1, "OP01-001", leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP18-057"]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])
    _drain(st, 0)
    assert power(st, 0, "leader") == 8000


def test_op18_058_kingdom_doomed_cost_and_trigger():
    st = match(player(0, "OP18-041", don_active=3, don_given=3, characters=[ch("m", BW)]),
               player(1, "OP01-001", characters=[ch("t", "V:4:5000"), ch("x", "V:5:6000")]))
    play(st, 0, "OP18-058")
    confirm(st, 0, True)
    choose(st, 0, "m")
    assert BW in st.player(0).hand
    assert "x" not in st.pending_choice.options
    choose(st, 0, "t")
    assert st.player(1).deck[-1] == "V:4:5000"
    from battle.effects import card_has_trigger

    assert card_has_trigger(catalog("OP18-058"))


def test_op18_059_pray_main_needs_bw_card():
    st = match(player(0, "OP18-041", hand=[BW, "V:1:1000"], don_active=1, don_given=1), player(1, "OP01-001"))
    play(st, 0, "OP18-059")
    confirm(st, 0, True)
    _pay_don(st, 0)
    assert st.pending_choice.options == [f"hand:0:{BW}"]
    choose(st, 0, f"hand:0:{BW}")
    assert len(st.player(0).hand) == 3 and BW in st.player(0).trash


def test_op18_059_pray_counter_trash_for_3000():
    st = match(player(0, "OP18-041", hand=["OP18-059", "V:1:1000"]),
               player(1, "OP01-001", leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP18-059"]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])
    _drain(st, 0)
    assert power(st, 0, "leader") == 8000 and st.player(0).hand == []


def test_op18_058_trigger_runs_main():
    from harness import take_trigger

    st = match(player(0, "OP18-041", characters=[ch("m", BW)]),
               player(1, "OP01-001", characters=[ch("t", "V:4:5000")]))
    take_trigger(st, 0, "OP18-058")  # accepting the Trigger is the "you may"
    choose(st, 0, "m")
    _drain(st, 0)
    assert BW in st.player(0).hand and st.player(1).deck[-1] == "V:4:5000"
