"""Look-ahead AI (battle/ai_search.py) and the card-script entry cache."""

from __future__ import annotations

import random
from collections import Counter

from battle import ai_search, card_scripts
from battle.ai import pick_ai_action_smart, step_ai_once
from battle.engine import legal_actions
from battle.tests.scripts.harness import catalog, ch, match, player


def _board():
    p0 = player(
        0,
        "VL:5000::Me",
        hand=["V:2:3000", "V:4:5000", "V:1:2000"],
        deck=[f"V:{i % 5 + 1}:{1000 * (i % 6 + 1)}" for i in range(30)],
        life=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"],
        characters=[ch("c1", "V:3:5000")],
        don_active=5,
    )
    p1 = player(
        1,
        "VL:5000::Foe",
        hand=["V:5:6000", "V:3:4000"],
        deck=[f"V:{i % 4 + 2}:{1000 * (i % 5 + 2)}" for i in range(30)],
        life=["V:6:7000", "V:7:8000", "V:8:9000"],
        characters=[ch("e1", "V:2:3000", rested=True)],
    )
    return match(p0, p1)


def test_determinize_keeps_zone_sizes_and_cards():
    st = _board()
    me, op = st.player(0), st.player(1)
    op_before = Counter(op.hand + op.deck + op.life)
    me_before = Counter(me.deck + me.life)
    sizes = (len(op.hand), len(op.deck), len(op.life), len(me.hand), len(me.deck), len(me.life))
    hand_before = list(me.hand)
    ai_search._determinize(st, 0, random.Random(3))
    assert (len(op.hand), len(op.deck), len(op.life), len(me.hand), len(me.deck), len(me.life)) == sizes
    assert Counter(op.hand + op.deck + op.life) == op_before
    assert Counter(me.deck + me.life) == me_before
    # The AI's own hand is known to it and stays as it was.
    assert me.hand == hand_before


def test_determinize_keeps_face_up_life():
    st = _board()
    op = st.player(1)
    op.life_face = [True, False, False]
    top = op.life[0]
    for seed in range(5):
        ai_search._determinize(st, 0, random.Random(seed))
        assert op.life[0] == top


def test_search_returns_a_legal_action_and_leaves_state_alone():
    st = _board()
    st.players[0].is_ai = True
    before = (list(st.player(1).hand), list(st.player(0).deck), st.rng_seed, len(st.log))
    action = pick_ai_action_smart(st, 0, catalog)
    assert action is not None
    legal = legal_actions(st, 0, catalog)
    assert any(all(a.get(k) == v for k, v in action.items()) for a in legal)
    assert (list(st.player(1).hand), list(st.player(0).deck), st.rng_seed, len(st.log)) == before
    assert not ai_search.searching()


def test_ai_finishes_a_turn_with_search_on():
    st = _board()
    st.players[0].is_ai = True
    st.players[1].is_ai = True
    for _ in range(80):
        if st.turn_seat != 0 or st.status != "playing":
            break
        assert step_ai_once(st, catalog)
    assert st.turn_seat == 1 or st.status != "playing"


def test_evaluate_prefers_more_life_and_game_over():
    st = _board()
    base = ai_search.evaluate(st, 0, catalog)
    st.player(1).life.pop()
    assert ai_search.evaluate(st, 0, catalog) > base
    st.status = "finished"
    st.winner_seat = 0
    assert ai_search.evaluate(st, 0, catalog) == 1.0
    assert ai_search.evaluate(st, 1, catalog) == 0.0


def test_script_entry_cache_hands_out_copies():
    card_scripts.load_scripts(force=True)
    cid = "OP16-022"
    first = card_scripts.script_entry(cid)
    assert first["abilities"], "expected a scripted card"
    first["abilities"][0]["ops"] = []
    first["abilities"].clear()
    again = card_scripts.script_entry(cid)
    assert again["abilities"] and again["abilities"][0].get("ops")
    some = card_scripts.script_abilities(cid)
    some[0]["timing"] = "nope"
    assert card_scripts.script_abilities(cid)[0]["timing"] != "nope"


def test_search_flag_is_per_thread():
    import threading

    seen = []
    ai_search._local.active = True
    try:
        t = threading.Thread(target=lambda: seen.append(ai_search.searching()))
        t.start()
        t.join()
    finally:
        ai_search._local.active = False
    assert seen == [False]


def test_ai_quick_step_only_for_ai_ordering_cards_to_deck():
    from battle.ai import ai_quick_step
    from battle.state import PendingSearch

    st = _board()
    st.player(0).is_ai = True
    assert not ai_quick_step(st)
    st.pending_search = PendingSearch(
        seat=0, card_id="X", source_iid="x", revealed=["V:1:1000", "V:2:2000"], eligible=[], phase="order"
    )
    assert ai_quick_step(st)
    st.pending_search.phase = "pick"
    assert not ai_quick_step(st)
    st.pending_search.phase = "order"
    st.player(0).is_ai = False
    assert not ai_quick_step(st)
