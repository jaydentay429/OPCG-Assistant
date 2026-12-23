"""OP-18 red cards (OP18-001 to OP18-020) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    ch,
    choose,
    confirm,
    iid_of,
    keywords,
    match,
    play,
    player,
    power,
    ready,
)

ANIMAL_ALABASTA = "V:3:4000:Animal|Alabasta"


def test_all_red_scripts_ready():
    for cid in ["OP18-001", "OP18-002", "OP18-004", "OP18-006", "OP18-007", "OP18-008", "OP18-010",
                "OP18-011", "OP18-012", "OP18-013", "OP18-014", "OP18-016", "OP18-018"]:
        assert ready(cid), cid
    assert ready("OP18-003")  # vanilla


def test_op18_001_karoo_aura_and_ko_draw():
    st = match(
        player(0, "OP18-001", hand=[ANIMAL_ALABASTA], don_active=5, don_given=5,
               characters=[ch("aa", ANIMAL_ALABASTA), ch("a", "V:3:4000:Alabasta", rested=True)]),
        player(1, "VL:5000"),
    )
    assert power(st, 0, "aa") == 5000
    assert power(st, 0, "a") == 4000
    play(st, 0, ANIMAL_ALABASTA)
    new = next(c.iid for c in st.player(0).characters if c.iid not in {"aa", "a"})
    assert can_attack(st, 0, new)  # Rush from the Leader
    # Opponent's turn: aura still on; K.O. of an Alabasta Character draws once per turn.
    st.turn_seat = 1
    assert power(st, 0, "aa") == 5000
    st.player(1).leader_don = 2
    hand_before = len(st.player(0).hand)
    attack_unblocked(st, 1, "leader", "a")
    assert len(st.player(0).hand) == hand_before + 1


def test_op18_002_igaram_cost_is_optional():
    st = match(player(0, "OP18-001", hand=["V:1:1000:Alabasta", "V:1:1000"], don_active=5, don_given=5),
               player(1, "VL:5000"))
    play(st, 0, "OP18-002")
    assert st.pending_choice.options == ["hand:0:V:1:1000:Alabasta"]  # only Alabasta cards
    choose(st, 0, "hand:0:V:1:1000:Alabasta")
    assert len(st.player(0).hand) == 3  # 1 left + 2 drawn
    st = match(player(0, "OP18-001", hand=["V:1:1000:Alabasta"], don_active=5, don_given=5), player(1, "VL:5000"))
    play(st, 0, "OP18-002")
    choose(st, 0, None)
    assert st.player(0).hand == ["V:1:1000:Alabasta"]  # no cost paid, no draw


def test_op18_004_karoo_power_thresholds():
    st = match(player(0, "VL:5000", characters=[ch("k", "OP18-004")]), player(1, "VL:5000"))
    assert "rush" not in keywords(st, 0, "k")
    st.player(0).characters[0].power_mod = 1000
    assert {"rush"} <= set(keywords(st, 0, "k")) and "banish" not in keywords(st, 0, "k")
    st.player(0).characters[0].power_mod = 3000
    assert {"rush", "banish", "blockerless"} <= set(keywords(st, 0, "k"))


def test_op18_006_koza_needs_vivi_by_exact_name():
    st = match(player(0, "VL:5000", characters=[ch("k", "OP18-006")]), player(1, "VL:5000"))
    assert power(st, 0, "k") == 4000 and "rush" not in keywords(st, 0, "k")
    st.player(0).characters.append(ch("v", "OP18-011"))
    assert power(st, 0, "k") == 5000 and "rush" in keywords(st, 0, "k")


def test_op18_007_smoker_needs_navy_leader():
    st = match(player(0, "VL:5000", characters=[ch("s", "OP18-007")]), player(1, "VL:5000"))
    assert power(st, 0, "s") == 5000 and "banish" not in keywords(st, 0, "s")
    navy = next(cid for cid, row in __import__("harness")._CARDS.items()
                if row.get("card_type_en") == "Leader" and "Navy" in (row.get("traits_en") or []))
    st.player(0).leader_card_id = navy
    assert power(st, 0, "s") == 6000 and "banish" in keywords(st, 0, "s")


def test_op18_008_chaka_cost_draw_banish():
    st = match(player(0, "OP18-001", hand=["V:1:5000", "V:1:6000"], don_active=5, don_given=5), player(1, "VL:5000"))
    play(st, 0, "OP18-008")
    me = iid_of(st, 0, "OP18-008")
    assert st.pending_choice.options == ["hand:0:V:1:5000"]  # 6000-power card is not allowed
    choose(st, 0, "hand:0:V:1:5000")
    assert len(st.player(0).hand) == 3
    assert "banish" in keywords(st, 0, me)
    assert can_attack(st, 0, me)  # Rush with an Alabasta Leader


def test_op18_010_chopper_on_ko_adds_small_character():
    st = match(player(0, "OP18-001", characters=[ch("c", "OP18-010", rested=True)], trash=["V:1:4000", "V:1:5000"]),
               player(1, "VL:5000"), turn_seat=1)
    st.player(1).leader_don = 3
    attack_unblocked(st, 1, "leader", "c")
    # The Leader's own effect triggers at the same time: its controller picks the order.
    assert st.pending_choice.purpose == "trigger_order"
    choose(st, 0, next(k for k, v in st.pending_choice.option_labels.items() if v.startswith("OP18-010")))
    assert st.pending_choice.options == ["trash:0:V:1:4000"]
    choose(st, 0, "trash:0:V:1:4000")
    assert "V:1:4000" in st.player(0).hand


def test_op18_011_vivi_aura_and_opponent_turn_blocker():
    st = match(player(0, "VL:5000", characters=[ch("v", "OP18-011"), ch("aa", ANIMAL_ALABASTA)]), player(1, "VL:5000"))
    assert power(st, 0, "aa") == 5000
    assert power(st, 0, "v") == 0 and "blocker" not in keywords(st, 0, "v")
    st.turn_seat = 1
    assert power(st, 0, "aa") == 5000
    assert power(st, 0, "v") == 6000 and "blocker" in keywords(st, 0, "v")


def test_op18_012_pincers_when_attacking():
    st = match(player(0, "VL:5000", characters=[ch("p", "OP18-012"), ch("aa", ANIMAL_ALABASTA), ch("a", "V:3:4000:Alabasta")]),
               player(1, "VL:5000"))
    act(st, 0, {"type": "attack", "attacker_iid": "p", "target_iid": "leader"})
    assert set(st.pending_choice.options) == {"p", "aa"}  # both types needed
    choose(st, 0, "aa")
    assert power(st, 0, "aa") == 5000


def test_op18_013_pell_trashes_small_base_power():
    st = match(player(0, "OP18-001", hand=["V:1:5000"], don_active=5, don_given=5),
               player(1, "VL:5000", characters=[ch("x", "V:2:3000"), ch("y", "V:2:4000")]))
    play(st, 0, "OP18-013")
    choose(st, 0, "hand:0:V:1:5000")
    assert st.pending_choice.options == ["x"]
    choose(st, 0, "x")
    assert "V:2:3000" in st.player(1).trash and len(st.player(0).hand) == 2


def test_op18_014_ace_grants_rush():
    st = match(player(0, "VL:5000", hand=["V:3:4000:Alabasta"], don_active=5, don_given=5,
                      characters=[ch("ace", "OP18-014")]), player(1, "VL:5000"))
    play(st, 0, "V:3:4000:Alabasta")
    new = next(c.iid for c in st.player(0).characters if c.iid != "ace")
    assert not can_attack(st, 0, new)
    act(st, 0, {"type": "attack", "attacker_iid": "ace", "target_iid": "leader"})
    choose(st, 0, new)
    assert "rush" in keywords(st, 0, new)


def test_op18_016_luffy_banish_and_on_ko_play():
    st = match(player(0, "VL:5000", hand=["V:5:6000:Alabasta", "V:5:7000:Alabasta"],
                      characters=[ch("l", "OP18-016", rested=True)]), player(1, "VL:5000"), turn_seat=1)
    assert "banish" in keywords(st, 0, "l")
    st.player(1).leader_don = 3
    attack_unblocked(st, 1, "leader", "l")
    assert st.pending_choice.options == ["hand:0:V:5:6000:Alabasta"]


def test_op18_018_lets_go_karoo():
    st = match(player(0, "VL:5000", hand=[], don_active=5, don_given=5,
                      characters=[ch("a", "V:3:4000:Alabasta"), ch("b", "V:3:4000")]), player(1, "VL:5000"))
    play(st, 0, "OP18-018")
    assert power(st, 0, "a") == 5000 and power(st, 0, "b") == 4000


def test_op18_009_duck_troops_needs_nine_don():
    for don, expect_play in ((9, True), (8, False)):
        st = match(player(0, "VL:5000", hand=["OP18-004", "V:1:1000"], don_active=don, don_given=don,
                          characters=[ch("d", "OP18-009")]), player(1, "VL:5000"))
        assert "rush" in keywords(st, 0, "d")
        act(st, 0, {"type": "activate_main", "source_iid": "d"})
        choose(st, 0, "d")  # pay the cost: trash this Character
        assert "OP18-009" in st.player(0).trash
        if expect_play:
            assert st.pending_choice.options == ["hand:0:OP18-004"]  # only [Karoo]
            choose(st, 0, "hand:0:OP18-004")
            assert any(c.card_id == "OP18-004" for c in st.player(0).characters)
        else:
            assert st.pending_choice is None
            assert "OP18-004" in st.player(0).hand


def _opponent_attacks_leader(st):
    st.player(1).leader_don = 1
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})


def test_op18_015_eyelashes_on_opponents_attack():
    st = match(player(0, "OP18-001", characters=[ch("e", "OP18-015")]),
               player(1, "VL:5000", characters=[ch("x", "V:3:5000")]), turn_seat=1)
    _opponent_attacks_leader(st)
    confirm(st, 0, True)
    choose(st, 0, "e")  # trash this Character as the cost
    assert "OP18-015" in st.player(0).trash
    choose(st, 0, "x")
    assert power(st, 1, "x") == 2000


def test_op18_015_eyelashes_without_alabasta_leader_has_no_effect():
    st = match(player(0, "VL:5000", characters=[ch("e", "OP18-015")]),
               player(1, "VL:5000", characters=[ch("x", "V:3:5000")]), turn_seat=1)
    _opponent_attacks_leader(st)
    confirm(st, 0, True)
    choose(st, 0, "e")
    assert st.pending_choice is None and power(st, 1, "x") == 5000


def test_op18_019_quack_main_gate_and_counter():
    st = match(player(0, "VL:5000", don_active=3, don_given=3, characters=[ch("big", "V:7:7000")]),
               player(1, "VL:5000", characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP18-019")
    assert st.pending_choice is None and power(st, 1, "x") == 5000  # has a 7000 base power Character
    st = match(player(0, "VL:5000", don_active=3, don_given=3, characters=[ch("s", "V:6:6000")]),
               player(1, "VL:5000", characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP18-019")
    choose(st, 0, "x")
    assert power(st, 1, "x") == 2000
    st = match(player(0, "VL:5000", hand=["OP18-019"], don_active=3, don_given=3), player(1, "VL:5000"), turn_seat=1)
    _opponent_attacks_leader(st)
    act(st, 0, {"type": "block", "blocker_iid": None})
    before = power(st, 0, "leader")
    act(st, 0, {"type": "counter", "hand_index": 0, "card_id": "OP18-019", "counter": 0, "buff_target": "leader"})
    assert power(st, 0, "leader") == before + 3000


def test_op18_020_stop_fighting_vivi_leader():
    vivi_leader = next(cid for cid, row in __import__("harness")._CARDS.items()
                       if row.get("card_type_en") == "Leader" and row.get("name_en") == "Nefeltari Vivi")
    st = match(player(0, vivi_leader, hand=["OP18-020"], don_active=3, don_given=3),
               player(1, "VL:5000", characters=[ch("x", "V:3:5000")]), turn_seat=1)
    life_n = len(st.player(0).life)
    _opponent_attacks_leader(st)
    act(st, 0, {"type": "block", "blocker_iid": None})
    act(st, 0, {"type": "counter", "hand_index": 0, "card_id": "OP18-020", "counter": 0, "buff_target": "leader"})
    if st.pending_effect is not None:
        confirm(st, 0, True)
    assert st.player(0).life == [] and len(st.player(0).hand) == life_n
    assert power(st, 1, "x") == 0


def test_op18_005_kung_fu_jugon_counts_same_name():
    st = match(player(0, "VL:5000", characters=[ch("a", "OP18-005"), ch("b", "OP18-005"), ch("c", "V:1:1000")]),
               player(1, "VL:5000"))
    assert power(st, 0, "a") == 2000  # 0 + 1000 x 2 Jugons
    st.turn_seat = 1
    assert power(st, 0, "a") == 0


def test_op18_015_trashing_eyelashes_is_not_a_ko():
    """Rules: trashing a Character is not a K.O., so Karoo Leader's K.O. draw must not fire."""
    st = match(player(0, "OP18-001", characters=[ch("e", "OP18-015")]),
               player(1, "VL:5000", characters=[ch("x", "V:3:5000")]), turn_seat=1)
    _opponent_attacks_leader(st)
    confirm(st, 0, True)
    choose(st, 0, "e")
    assert st.player(0).hand == []
