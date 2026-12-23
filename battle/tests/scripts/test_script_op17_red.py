"""OP-17 red cards (OP17-001 to OP17-019) run in script mode."""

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
    take_trigger,
)

NEWGATE = "OP17-001"
OPP = "OP01-001"
WB = "V:3:4000:Whitebeard Pirates"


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


def _counter(st, cid):
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    if st.pending_effect is not None and st.pending_effect.card_id == NEWGATE:
        confirm(st, 0, False)
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == cid]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])


def test_all_op17_red_ready():
    for n in [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]:
        assert ready(f"OP17-{n:03d}"), n
    assert ready("OP17-006")


def test_op17_001_newgate_leader_trash_for_4000_once():
    st = match(player(0, NEWGATE, hand=["V:1:1000", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st)
    assert power(st, 0, "leader") == 9000 and len(st.player(0).hand) == 1


def test_op17_002_atmos_and_009_haruta_opponent_turn_power():
    st = match(player(0, NEWGATE, characters=[ch("a", "OP17-002"), ch("h", "OP17-009")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "a") == 9000 and power(st, 0, "h") == 8000
    st.turn_seat = 0
    assert power(st, 0, "a") == 6000 and power(st, 0, "h") == 5000


def test_op17_003_izo_hits_rested_only_with_right_leader():
    st = match(player(0, NEWGATE, don_active=4, don_given=4),
               player(1, OPP, characters=[ch("r", "V:5:7000", rested=True), ch("a", "V:5:7000")]))
    play(st, 0, "OP17-003")
    assert st.pending_choice is None or st.pending_choice.options == ["r"]
    _drain(st)
    assert power(st, 1, "r") == 1000 and power(st, 1, "a") == 7000
    assert "rush_character" in keywords(st, 0, iid_of(st, 0, "OP17-003"))
    st = match(player(0, OPP, don_active=4, don_given=4), player(1, OPP, characters=[ch("r", "V:5:7000", rested=True)]))
    play(st, 0, "OP17-003")
    _drain(st)
    assert power(st, 1, "r") == 7000


def test_op17_004_gives_rush_to_wano_or_whitebeard():
    st = match(player(0, NEWGATE, don_active=3, don_given=3,
                      characters=[ch("w", "V:3:4000:Whitebeard Pirates Allies", summoning_sick=True), ch("o", "V:3:4000", summoning_sick=True)]),
               player(1, OPP))
    play(st, 0, "OP17-004")
    assert "o" not in st.pending_choice.options
    choose(st, 0, "w")
    assert can_attack(st, 0, "w")


def test_op17_005_newgate_cost_and_leader_8000():
    from battle.engine import effective_play_cost

    st = match(player(0, NEWGATE, hand=["OP17-005"]), player(1, OPP, characters=[ch("b", "V:9:10000")]))
    assert effective_play_cost(st, 0, "OP17-005", catalog) == 6
    st.player(1).characters = [ch("s", "V:9:9000")]
    assert effective_play_cost(st, 0, "OP17-005", catalog) == 10
    st = match(player(0, NEWGATE, don_active=10, don_given=10), player(1, OPP))
    play(st, 0, "OP17-005")
    assert power(st, 0, "leader") == 8000
    act(st, 0, {"type": "end_turn"})
    assert power(st, 0, "leader") == 8000  # still on the opponent's turn


def test_op17_005_needs_monocolor_leader():
    st = match(player(0, "OP18-001", don_active=10, don_given=10), player(1, OPP))  # Red/Blue
    play(st, 0, "OP17-005")
    assert power(st, 0, "leader") == 5000


def test_op17_007_oden_plays_wano_or_wb():
    st = match(player(0, NEWGATE, hand=["V:5:6000:Land of Wano", "V:6:7000:Whitebeard Pirates", "V:3:3000"], don_active=7, don_given=7),
               player(1, OPP))
    play(st, 0, "OP17-007")
    assert st.pending_choice.options == ["hand:0:V:5:6000:Land of Wano"]


def test_op17_008_jozu_newgate_leader_only():
    st = match(player(0, NEWGATE, don_active=6, don_given=6), player(1, OPP))
    play(st, 0, "OP17-008")
    assert power(st, 0, "leader") == 8000


def test_op17_009_haruta_kos_base_2000():
    st = match(player(0, NEWGATE, don_active=4, don_given=4), player(1, OPP, characters=[ch("s", "V:1:2000"), ch("b", "V:2:3000")]))
    play(st, 0, "OP17-009")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op17_010_fossa_blocker_until_opponent_end():
    st = match(player(0, NEWGATE, characters=[ch("f", "OP17-010")]), player(1, OPP, characters=[ch("b", "V:9:10000")]))
    act(st, 0, {"type": "activate_main", "source_iid": "f"})
    _drain(st)
    assert "blocker" in keywords(st, 0, "f") and power(st, 0, "f") == 5000
    act(st, 0, {"type": "end_turn"})
    assert "blocker" in keywords(st, 0, "f") and power(st, 0, "f") == 5000
    # Another Fossa on the field, or no 10000-power opponent: nothing happens.
    for mine, theirs in (([ch("f", "OP17-010"), ch("f2", "OP17-010")], [ch("b", "V:9:10000")]),
                         ([ch("f", "OP17-010")], [ch("b", "V:9:9000")])):
        st = match(player(0, NEWGATE, characters=mine), player(1, OPP, characters=theirs))
        for a in legal_actions(st, 0, catalog):
            if a["type"] == "activate_main" and a.get("source_iid") == "f":
                act(st, 0, a)
                _drain(st)
        assert "blocker" not in keywords(st, 0, "f") and power(st, 0, "f") == 3000


def test_op17_011_blamenco_needs_two_don():
    st = match(player(0, NEWGATE, characters=[ch("b", "OP17-011", don_attached=2)]), player(1, OPP, characters=[ch("t", "V:5:6000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _drain(st)
    assert power(st, 1, "t") == 2000


def test_op17_012_blenheim_plays_cost1_wb_on_ko():
    st = match(player(0, OPP, hand=["V:1:1000:Whitebeard Pirates", "V:1:1000"], characters=[ch("b", "OP17-012", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "b")
    _drain(st)
    assert any(c.card_id == "V:1:1000:Whitebeard Pirates" for c in st.player(0).characters)


def test_op17_013_ace_cost_and_rested_debuff():
    from battle.engine import effective_play_cost

    st = match(player(0, NEWGATE), player(1, OPP, characters=[ch("b", "V:9:10000")]))
    assert effective_play_cost(st, 0, "OP17-013", catalog) == 4
    st = match(player(0, NEWGATE, don_active=6, don_given=6), player(1, OPP, characters=[ch("r", "V:5:7000", rested=True)]))
    play(st, 0, "OP17-013")
    _drain(st)
    assert power(st, 1, "r") == 1000


def test_op17_014_whitey_bay_ko_and_trash_for_leader():
    st = match(player(0, NEWGATE, don_active=1, don_given=1), player(1, OPP, characters=[ch("s", "V:1:2000")]))
    play(st, 0, "OP17-014")
    _drain(st)
    assert _ids(st, 1) == []
    st = match(player(0, NEWGATE, characters=[ch("w", "OP17-014")]), player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    # Leader's own shield (OP17-001) may also ask; decline it, accept Whitey Bay.
    for _ in range(4):
        if st.pending_choice is not None and st.pending_choice.purpose == "trigger_order":
            choose(st, 0, st.pending_choice.options[0])
        pe = st.pending_effect
        if pe is None:
            break
        confirm(st, 0, pe.card_id == "OP17-014")
        _drain_choices = st.pending_choice
        if _drain_choices is not None:
            choose(st, 0, _drain_choices.options[0])
    assert "OP17-014" in st.player(0).trash and power(st, 0, "leader") == 6000


def test_op17_015_marco_ko_himself_instead():
    st = match(player(0, OPP, characters=[ch("m", "OP17-015"), ch("t", "V:1:1000")]), player(1, "OP03-099"), turn_seat=1)
    st.player(1).don_active = 4
    st.player(1).don_given = 4
    play(st, 1, "OP18-115")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, "t")
    confirm(st, 0, True)
    assert _ids(st, 0) == ["t"] and "OP17-015" in st.player(0).trash


def test_op17_015_marco_on_ko_returns():
    st = match(player(0, NEWGATE, hand=[WB], characters=[ch("m", "OP17-015", rested=True)]), player(1, OPP, leader_don=3), turn_seat=1)
    attack_unblocked(st, 1, "leader", "m")
    confirm(st, 0, True)
    _drain(st)
    assert any(c.card_id == "OP17-015" for c in st.player(0).characters) and st.player(0).hand == []


def test_op17_016_rakuyo_kos_two():
    st = match(player(0, NEWGATE, don_active=3, don_given=3),
               player(1, OPP, characters=[ch("a", "V:1:2000"), ch("b", "V:1:1000"), ch("c", "V:2:3000")]))
    play(st, 0, "OP17-016")
    _drain(st)
    assert _ids(st, 1) == ["c"]


def test_op17_017_counter_buff_then_debuff():
    st = match(player(0, NEWGATE, hand=["OP17-017"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-017")
    _drain(st)
    assert power(st, 0, "leader") == 7000 and power(st, 1, "leader") == 4000


def test_op17_018_main_and_counter_gate():
    st = match(player(0, NEWGATE, don_active=3, don_given=3), player(1, OPP, stages=[ch("s", "VS:3")]))
    play(st, 0, "OP17-018")
    _drain(st)
    assert st.player(1).stages == []
    for chars, want in (([ch("a", "V:7:8000"), ch("b", "V:7:8000")], 9000), ([ch("a", "V:7:8000")], 5000)):
        st = match(player(0, NEWGATE, hand=["OP17-018"], don_active=1, don_given=1, characters=chars),
                   player(1, OPP, leader_don=1), turn_seat=1)
        _counter(st, "OP17-018")
        _drain(st)
        assert power(st, 0, "leader") == want


def test_op17_019_search_and_trigger():
    st = match(player(0, NEWGATE, deck=["V:1:1000", WB, "V:2:2000", "V:3:3000", "V:4:4000", "V:9:9000"], don_active=1, don_given=1),
               player(1, OPP))
    play(st, 0, "OP17-019")
    ids = {a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")}
    assert ids == {WB}
    st = match(player(0, OPP), player(1, OPP))
    take_trigger(st, 0, "OP17-019")
    st.turn_seat = 0
    assert power(st, 0, "leader") == 6000
