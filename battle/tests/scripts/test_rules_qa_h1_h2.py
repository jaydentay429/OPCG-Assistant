"""Official Q&A fixes: Double Attack vs 1 Life (FAQ Q36/Q400) and replacement prompts after an optional effect."""

from __future__ import annotations

from harness import (
    attack_unblocked,
    catalog,
    ch,
    choose,
    confirm,
    legal_actions,
    match,
    play,
    player,
)

DA = "P-028"  # [Double Attack] 6000


def _da_attack(opp_life: int):
    me = player(0, "VL:5000", characters=[ch("a", DA)])
    me.characters[0].don_attached = 0
    foe = player(1, "VL:5000", life=["V:1:1000"] * opp_life)
    st = match(me, foe)
    attack_unblocked(st, 0, "a", "leader")
    return st


def test_double_attack_one_life_does_not_win():
    st = _da_attack(1)
    assert st.status == "playing"
    assert st.player(1).life == []
    assert st.phase == "main"


def test_double_attack_two_life_takes_both():
    st = _da_attack(2)
    assert st.status == "playing"
    assert st.player(1).life == []


def test_double_attack_zero_life_still_wins():
    st = _da_attack(0)
    assert st.status == "finished"


def test_single_hit_at_zero_life_still_wins():
    me = player(0, "VL:5000", characters=[ch("a", "V:5:6000")])
    foe = player(1, "VL:5000", life=[])
    st = match(me, foe)
    attack_unblocked(st, 0, "a", "leader")
    assert st.status == "finished"


def test_replace_prompt_survives_optional_effect_confirm():
    # P2 (Kaido, Animal Kingdom leader) plays OP01-094 and pays DON!! -6 to K.O. all;
    # P1 is OP11-001 Koby with a Navy Character: the replacement prompt must reach P1.
    me = player(0, "OP11-001", characters=[ch("n", "V:2:3000:Navy")], trash=["V:1:1000"] * 5)
    foe = player(1, "VL:5000:Animal Kingdom Pirates", don_active=10, don_deck_size=0)
    st = match(me, foe, turn_seat=1)
    play(st, 1, "OP01-094")
    assert st.pending_effect is not None and st.pending_effect.seat == 1
    confirm(st, 1, True)
    for _ in range(8):
        if st.pending_choice is not None and st.pending_choice.seat == 1:
            choose(st, 1, st.pending_choice.options[0])
        else:
            break
    # The game must not be stuck: P1 is asked about Koby's replacement.
    assert st.pending_effect is not None, "replacement prompt was cleared"
    assert st.pending_effect.seat == 0
    confirm(st, 0, True)
    assert [c.iid for c in st.player(0).characters] == ["n"]
    assert len(st.player(0).trash) == 2
    acts = {a.get("type") for a in legal_actions(st, 1, catalog)}
    assert "end_turn" in acts


def _da_vs_replacer(opp_life: int):
    me = player(0, "VL:5000", characters=[ch("a", DA)])
    foe = player(1, "VL:5000", life=["V:1:1000"] * opp_life, characters=[ch("g", "EB05-052")])
    st = match(me, foe)
    attack_unblocked(st, 0, "a", "leader")
    assert st.pending_choice is not None and st.pending_choice.purpose == "replace_life_damage"
    choose(st, 1, "g")
    return st


def test_double_attack_zero_life_first_hit_replaced_second_hit_still_wins():
    # The replaced first hit took no Life card, so the second hit at 0 Life still defeats.
    st = _da_vs_replacer(0)
    assert st.status == "finished"


def test_double_attack_one_life_first_hit_replaced_second_hit_takes_life():
    st = _da_vs_replacer(1)
    assert st.status == "playing"
    assert st.player(1).life == []
