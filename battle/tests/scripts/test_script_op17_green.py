"""OP-17 green cards (OP17-020 to OP17-038) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
)

SHANKS = "OP17-020"
LEADER = "VL:5000"
RHP_LEADER = "VL:5000:Red-Haired Pirates"
OPP = "VL:5000"
RHP = "V:3:4000:Red-Haired Pirates"
CP = "OP03-099"  # a CP Leader to play OP18-115 (K.O. a cost 5 or less Character)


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


def _rested(st, seat):
    return sorted(c.iid for c in st.player(seat).characters if c.rested)


def _counter(st, cid):
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == cid]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])


def _opp_kos_with_ten_finger_pistol(st, target):
    """Seat 1 (a CP Leader) plays OP18-115 on its turn and K.O.s ``target``."""
    st.turn_seat = 1
    st.player(1).hand.append("OP18-115")
    st.player(1).don_active = 4
    st.player(1).don_given = 4
    play(st, 1, "OP18-115")
    if st.pending_choice is not None and st.pending_choice.seat == 1:
        choose(st, 1, target)


def test_all_op17_green_ready():
    for n in range(20, 39):
        assert ready(f"OP17-{n:03d}"), n


def test_op17_020_shanks_leader_keeps_rested_character_down():
    for hand, don, pick in ((["V:1:1000"], 0, "opt:0"), ([], 1, "opt:1")):
        st = match(player(0, SHANKS, hand=list(hand), don_active=don, don_given=don),
                   player(1, OPP, characters=[ch("r", "V:5:6000", rested=True)]))
        act(st, 0, {"type": "activate_main", "source_iid": "leader"})
        pc = st.pending_choice
        if pc is not None and pc.target_kind == "effect_option":
            choose(st, 0, pick)
        _drain(st)
        assert (st.player(0).hand == [] and st.player(0).trash == ["V:1:1000"]) if hand else st.player(0).don_active == 0
        act(st, 0, {"type": "end_turn"})
        assert st.turn_seat == 1 and _rested(st, 1) == ["r"]
    # No cost to pay: cannot activate.
    st = match(player(0, SHANKS), player(1, OPP, characters=[ch("r", "V:5:6000", rested=True)]))
    for a in legal_actions(st, 0, catalog):
        if a["type"] == "activate_main" and a.get("source_iid") == "leader":
            act(st, 0, a)
            _drain(st)
    act(st, 0, {"type": "end_turn"})
    assert _rested(st, 1) == []


def test_op17_021_crone_oli_rests_a_card_instead():
    st = match(player(0, LEADER, characters=[ch("c", "OP17-021"), ch("r", RHP)], don_active=2, don_given=2),
               player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "r")
    assert st.pending_choice is not None or st.pending_effect is not None
    if st.pending_effect is not None:
        confirm(st, 0, True)
    if st.pending_choice is not None and st.pending_choice.seat == 0:
        choose(st, 0, "don" if "don" in st.pending_choice.options else st.pending_choice.options[0])
    assert "r" in _ids(st, 0)
    # A non-RHP Character is not protected.
    st = match(player(0, LEADER, characters=[ch("c", "OP17-021"), ch("v", "V:3:4000")], don_active=2, don_given=2),
               player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "v")
    assert st.pending_effect is None and "v" not in _ids(st, 0)


def test_op17_022_shanks_rush_don_and_rest_all():
    st = match(player(0, LEADER, don_active=10, don_given=10),
               player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:9:9000")]))
    play(st, 0, "OP17-022")
    _drain(st)
    assert st.player(0).don_active == 2 and _rested(st, 1) == ["a", "b"]
    assert can_attack(st, 0, st.player(0).characters[0].iid)


def test_op17_023_nami_rests_instead_of_ko():
    st = match(player(0, LEADER, characters=[ch("n", "OP17-023"), ch("s", "V:3:4000:Straw Hat Crew")]), player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "s")
    _drain(st)
    assert _ids(st, 0) == ["n", "s"] and _rested(st, 0) == ["n"]
    st = match(player(0, LEADER, characters=[ch("n", "OP17-023", rested=True), ch("s", "V:3:4000:East Blue")]), player(1, CP), turn_seat=1)
    _opp_kos_with_ten_finger_pistol(st, "s")
    _drain(st)
    assert _ids(st, 0) == ["n"]


def test_op17_024_gab_banish_and_rest():
    st = match(player(0, LEADER, don_active=8, don_given=8), player(1, OPP, characters=[ch("a", "V:9:9000")]))
    play(st, 0, "OP17-024")
    _drain(st)
    assert _rested(st, 1) == ["a"]
    assert "banish" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op17_025_building_snake_on_ko_and_don():
    st = match(player(0, LEADER, characters=[ch("b", "OP17-025", rested=True)]),
               player(1, OPP, leader_don=1, characters=[ch("r", "V:6:6000", rested=True), ch("x", "V:7:7000", rested=True)]),
               turn_seat=1)
    attack_unblocked(st, 1, "leader", "b")
    _drain(st)
    assert _ids(st, 1) == ["x"]
    for lead, want in (("OP17-020", 1), (LEADER, 0)):
        st = match(player(0, lead, characters=[ch("b", "OP17-025")], don_rested=1, don_given=1), player(1, OPP))
        for a in legal_actions(st, 0, catalog):
            if a["type"] == "activate_main" and a.get("source_iid") == "b":
                act(st, 0, a)
                _drain(st)
        assert st.player(0).leader_don == want


def test_op17_026_fugar_attack_needs_rhp_leader():
    for lead, want in ((RHP_LEADER, ["s"]), (LEADER, [])):
        st = match(player(0, lead, characters=[ch("f", "OP17-026")]), player(1, OPP, characters=[ch("s", "V:2:3000")]))
        act(st, 0, {"type": "attack", "attacker_iid": "f", "target_iid": "leader"})
        _drain(st)
        assert _rested(st, 1) == want


def test_op17_026_fugar_on_ko_draws():
    st = match(player(0, LEADER, characters=[ch("f", "OP17-026", rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "f")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op17_027_beckman_draws_and_rests_two():
    st = match(player(0, RHP_LEADER, don_active=7, don_given=7),
               player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:9:9000"), ch("c", "V:2:2000")]))
    play(st, 0, "OP17-027")
    _drain(st)
    assert len(st.player(0).hand) == 1 and _rested(st, 1) == ["a", "b"]
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, characters=[ch("a", "V:1:1000")]))
    play(st, 0, "OP17-027")
    _drain(st)
    assert st.player(0).hand == [] and _rested(st, 1) == []


def test_op17_028_bonk_punch_kos_rested_cost6():
    st = match(player(0, LEADER, don_active=4, don_given=4),
               player(1, OPP, characters=[ch("a", "V:6:6000"), ch("r", "V:6:6000", rested=True), ch("x", "V:7:7000", rested=True)]))
    play(st, 0, "OP17-028")
    _drain(st)
    assert _ids(st, 1) == ["a", "x"]


def test_op17_029_hongo_don_and_rest_two_small():
    st = match(player(0, LEADER, don_active=4, don_given=5),
               player(1, OPP, characters=[ch("a", "V:2:2000"), ch("b", "V:3:3000"), ch("c", "V:1:1000")]))
    play(st, 0, "OP17-029")
    _drain(st)
    assert st.player(0).don_active == 1 and _rested(st, 1) == ["a", "c"]


def test_op17_030_luffy_rush_for_a_don_and_untap():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP17-030")
    confirm(st, 0, True)
    _drain(st)
    iid = st.player(0).characters[0].iid
    assert st.player(0).don_active == 0 and can_attack(st, 0, iid)
    act(st, 0, {"type": "activate_main", "source_iid": iid})
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, LEADER, hand=["V:1:1000"] * 6, characters=[ch("l", "OP17-030")], don_rested=1, don_given=1), player(1, OPP))
    for a in legal_actions(st, 0, catalog):
        if a["type"] == "activate_main" and a.get("source_iid") == "l":
            act(st, 0, a)
            _drain(st)
    assert st.player(0).don_active == 0


def test_op17_031_yasopp_draw_rest_and_end_of_turn():
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=[ch("r", RHP, rested=True)]),
               player(1, OPP, characters=[ch("a", "V:8:8000"), ch("b", "V:9:9000")]))
    play(st, 0, "OP17-031")
    _drain(st)
    assert len(st.player(0).hand) == 1 and _rested(st, 1) == ["a"]
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not next(c for c in st.player(0).characters if c.iid == "r").rested


def test_op17_032_limejuice_search_3():
    st = match(player(0, LEADER, deck=["V:1:1000", RHP, "V:2:2000", RHP], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-032")
    ids = [a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")]
    assert set(ids) == {RHP}


def test_op17_033_lucky_roux_search_and_rest_leader():
    st = match(player(0, LEADER, deck=["V:1:1000", RHP, "V:2:2000", "V:2:2000"], don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP17-033")
    ids = [a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")]
    assert set(ids) == {RHP}
    st = match(player(0, LEADER, characters=[ch("l", "OP17-033")]), player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    assert st.pending_effect is not None
    confirm(st, 0, True)
    if st.pending_choice is not None and st.pending_choice.options == ["l"]:
        choose(st, 0, "l")
    if st.pending_choice is not None:
        choose(st, 0, "leader" if "leader" in st.pending_choice.options else st.pending_choice.options[0])
    assert "OP17-033" in st.player(0).trash and st.player(1).leader_rested


def test_op17_034_rockstar_don_and_leader_6000():
    st = match(player(0, RHP_LEADER.replace("5000", "4000"), characters=[ch("r", "OP17-034")], don_rested=1, don_given=1),
               player(1, "VL:6000"))
    act(st, 0, {"type": "activate_main", "source_iid": "r"})
    _drain(st)
    assert st.player(0).don_active == 1 and power(st, 0, "leader") == 6000
    act(st, 0, {"type": "end_turn"})
    assert power(st, 0, "leader") == 6000
    # Opponent Leader under 6000: nothing.
    st = match(player(0, RHP_LEADER.replace("5000", "4000"), characters=[ch("r", "OP17-034")], don_rested=1, don_given=1),
               player(1, OPP))
    for a in legal_actions(st, 0, catalog):
        if a["type"] == "activate_main" and a.get("source_iid") == "r":
            act(st, 0, a)
            _drain(st)
    assert st.player(0).don_active == 0 and power(st, 0, "leader") == 4000
    # Non-RHP Leader: DON only.
    st = match(player(0, "VL:4000", characters=[ch("r", "OP17-034")], don_rested=1, don_given=1), player(1, "VL:6000"))
    act(st, 0, {"type": "activate_main", "source_iid": "r"})
    _drain(st)
    assert st.player(0).don_active == 1 and power(st, 0, "leader") == 4000


def test_op17_036_main_rest_then_ko_two_and_counter():
    st = match(player(0, LEADER, don_active=7, don_given=7),
               player(1, OPP, characters=[ch("a", "V:6:6000"), ch("r", "V:5:5000", rested=True), ch("x", "V:7:7000", rested=True)]))
    play(st, 0, "OP17-036")
    confirm(st, 0, True)
    _drain(st)
    assert _ids(st, 1) == ["x"]
    for chars, want in (([ch("s", "OP17-022", rested=True)], 16000), ([], 5000)):
        st = match(player(0, LEADER, hand=["OP17-036"], don_active=1, don_given=1, characters=chars),
                   player(1, OPP, leader_don=1), turn_seat=1)
        act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": chars[0].iid if chars else "leader"})
        act(st, 0, {"type": "block", "blocker_iid": None})
        ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP17-036"]
        act(st, 0, ev[0])
        _drain(st)
        assert power(st, 0, chars[0].iid if chars else "leader") == want


def test_op17_037_search_and_counter_rest_a_card():
    st = match(player(0, LEADER, deck=["V:1:1000", RHP, "V:2:2000", "V:2:2000", "V:2:2000"], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-037")
    ids = [a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")]
    assert set(ids) == {RHP}
    st = match(player(0, LEADER, hand=["OP17-037"], don_active=2, don_given=2), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-037")
    _drain(st)
    assert power(st, 0, "leader") == 8000 and (st.player(0).leader_rested or st.player(0).don_active == 1)


def test_op17_038_rest_four_cards_and_counter_trash():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:9:9000")]))
    play(st, 0, "OP17-038")
    _drain(st)
    assert _rested(st, 1) == ["a"] and st.player(0).don_active + (0 if st.player(0).leader_rested else 1) == 1
    # Only 3 active cards: cannot pay.
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("a", "V:9:9000")]))
    play(st, 0, "OP17-038")
    _drain(st)
    assert _rested(st, 1) == []
    st = match(player(0, LEADER, hand=["OP17-038", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-038")
    _drain(st)
    assert power(st, 0, "leader") == 8000 and st.player(0).hand == []
