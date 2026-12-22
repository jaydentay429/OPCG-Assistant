"""OP-18 green cards (OP18-021 to OP18-040) run in script mode."""

from __future__ import annotations

from harness import (
    act,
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
)


def _opp_attacks(st, target="leader"):
    st.player(1).leader_don = 1
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": target})
    act(st, 0, {"type": "block", "blocker_iid": None})


def test_op18_021_franky_stage_counter_and_activate():
    st = match(player(0, "OP18-021", hand=["VS:3"], don_active=1, don_given=1), player(1, "OP01-001"), turn_seat=1)
    _opp_attacks(st)
    counters = [a for a in legal_actions(st, 0, catalog) if a["type"] == "counter"]
    assert counters and counters[0]["counter"] == 3000
    st = match(player(0, "OP18-021", hand=["VS:5", "VS:6"], don_active=3, don_given=3), player(1, "OP01-001"))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    assert st.pending_choice.options == ["hand:0:VS:5"]  # cost 6 Stage is not allowed
    choose(st, 0, "hand:0:VS:5")
    assert [s.card_id for s in st.player(0).stages] == ["VS:5"]
    assert st.player(0).don_given == 2  # DON!! -1 paid
    assert not any(a["type"] == "activate_main" and a.get("source_iid") == "leader" for a in legal_actions(st, 0, catalog))


def test_op18_022_luffy_leader_stands_up_once():
    st = match(player(0, "OP18-022", don_given=3, leader_don=3), player(1, "OP01-001"))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    assert st.player(0).leader_rested is False
    st2 = match(player(0, "OP18-022", don_given=2, leader_don=2), player(1, "OP01-001"))
    act(st2, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    assert st2.pending_effect is None and st2.player(0).leader_rested is True  # needs DON!! x3


def test_op18_023_gaimon_grants_banish_to_east_blue():
    st = match(player(0, "OP18-022", don_active=1, don_given=1, characters=[ch("e", "V:3:4000:East Blue"), ch("o", "V:3:4000")]),
               player(1, "OP01-001"))
    play(st, 0, "OP18-023")
    gaimon = iid_of(st, 0, "OP18-023")  # Gaimon is East Blue too
    assert set(st.pending_choice.options) == {"e", gaimon}
    choose(st, 0, "e")
    assert "banish" in keywords(st, 0, "e")


def test_op18_024_kokoro_blocker_and_end_of_turn():
    st = match(player(0, "OP18-022", leader_rested=True, characters=[ch("k", "OP18-024")]), player(1, "OP01-001"))
    assert "blocker" in keywords(st, 0, "k")
    act(st, 0, {"type": "end_turn"})
    choose(st, 0, "k")
    assert "OP18-024" in st.player(0).trash and st.player(0).leader_rested is False


def test_op18_025_gonbe_only_when_rested():
    st = match(player(0, "OP18-022", leader_rested=True, characters=[ch("g", "OP18-025")]), player(1, "OP01-001"))
    act(st, 0, {"type": "end_turn"})
    # Turn passed; Leader still rested because Gonbe was active.
    assert st.player(0).leader_rested is True
    st = match(player(0, "OP18-022", leader_rested=True, characters=[ch("g", "OP18-025", rested=True)]), player(1, "OP01-001"))
    act(st, 0, {"type": "end_turn"})
    assert st.player(0).leader_rested is False


LUFFY_L = "VL:5000::Monkey.D.Luffy"


def test_op18_027_zoro_sogeking_leader_base_7000():
    def lead(leader=LUFFY_L, don=3, rested=False):
        st = match(player(0, leader, leader_don=don, characters=[ch("z", "OP18-027")]), player(1, "VL:5000"), turn_seat=1)
        st.player(0).leader_rested = rested
        return power(st, 0, "leader")

    # Opponent's turn, active Luffy Leader with 3 DON!! given: base 7000 (given DON!! add nothing on this turn).
    assert lead() == 7000
    assert lead(don=2) == 5000 and lead(rested=True) == 5000 and lead(leader="VL:5000::Zoro") == 5000
    st = match(player(0, LUFFY_L, leader_don=3, characters=[ch("z", "OP18-027")]), player(1, "VL:5000"))
    assert power(st, 0, "leader") == 8000  # own turn: only the 3 DON!!


def test_op18_027_zoro_sogeking_on_play():
    st = match(player(0, "VL:5000", don_active=5, don_rested=2, hand=["OP18-027"]),
               player(1, "VL:5000", characters=[ch("t", "V:6:6000"), ch("u", "V:7:7000")]))
    play(st, 0, "OP18-027")
    assert st.player(0).don_active == 2
    assert st.pending_choice.options == ["t"]  # only the cost 6 Character can be picked
    choose(st, 0, "t")
    assert st.player(1).deny_rest_until_opp_end_iids == ["t"]


def test_op18_028_chimney_rests_gonbe_and_self():
    st = match(player(0, "OP18-022", leader_rested=True, characters=[ch("c", "OP18-028"), ch("g", "OP18-025")]),
               player(1, "OP01-001"))
    act(st, 0, {"type": "activate_main", "source_iid": "c"})
    if st.pending_choice:
        choose(st, 0, "g")
    assert st.player(0).leader_rested is False
    assert all(c.rested for c in st.player(0).characters)


def test_op18_028_chimney_needs_luffy_leader():
    st = match(player(0, "OP18-021", leader_rested=True, characters=[ch("c", "OP18-028"), ch("g", "OP18-025")]),
               player(1, "OP01-001"))
    act(st, 0, {"type": "activate_main", "source_iid": "c"})
    if st.pending_choice:
        choose(st, 0, "g")
    assert st.player(0).leader_rested is True


def test_op18_029_chopper_gives_don_and_stands():
    st = match(player(0, "OP18-022", don_rested=4, don_given=4, characters=[ch("t", "OP18-029")]), player(1, "OP01-001"))
    assert "rush" in keywords(st, 0, "t")
    act(st, 0, {"type": "attack", "attacker_iid": "t", "target_iid": "leader"})
    if st.pending_effect is not None:
        confirm(st, 0, True)
    assert st.player(0).leader_don == 3
    assert st.player(0).characters[0].rested is False


def test_op18_030_nami_minus_2000_when_rested_on_opponents_turn():
    st = match(player(0, "OP18-022", characters=[ch("n", "OP18-030", rested=True)]), player(1, "OP01-001"))
    assert power(st, 0, "n") == 6000
    st.turn_seat = 1
    assert power(st, 0, "n") == 4000
    st.player(0).characters[0].rested = False
    assert power(st, 0, "n") == 6000


def test_op18_032_buggy_freezes_rested_character():
    st = match(player(0, "OP18-022", don_active=5, don_given=5),
               player(1, "OP01-001", characters=[ch("x", "V:5:8000", rested=True), ch("y", "V:5:9000", rested=True), ch("z", "V:1:1000")]))
    play(st, 0, "OP18-032")
    assert st.pending_choice.options == ["x"]
    choose(st, 0, "x")
    act(st, 0, {"type": "end_turn"})
    rested = {c.iid: c.rested for c in st.player(1).characters}
    assert rested["x"] is True and rested["y"] is False


def test_op18_033_banban_stands_a_character():
    st = match(player(0, "OP18-022", characters=[ch("b", "OP18-033"), ch("r", "V:3:4000", rested=True)]), player(1, "OP01-001"))
    assert "blocker" in keywords(st, 0, "b")
    act(st, 0, {"type": "end_turn"})
    choose(st, 0, "b")  # trash this Character as the cost
    choose(st, 0, "r")
    assert "OP18-033" in st.player(0).trash
    assert next(c for c in st.player(0).characters if c.iid == "r").rested is False


def test_op18_034_franky_plays_then_rests_with_big_stage():
    st = match(player(0, "OP18-022", don_active=6, don_given=6, hand=["V:5:6000:The Franky Family", "V:6:7000:Straw Hat Crew"],
                      stages=[]),
               player(1, "OP01-001", characters=[ch("x", "V:6:7000"), ch("y", "V:7:8000")]))
    play(st, 0, "OP18-034")
    assert st.pending_choice.options == ["hand:0:V:5:6000:The Franky Family"]
    choose(st, 0, "hand:0:V:5:6000:The Franky Family")
    assert st.pending_choice is None  # no Stage with cost 5+, so no rest


def test_op18_036_luffy_end_of_turn():
    st = match(player(0, "OP18-022", leader_rested=True, characters=[ch("l", "OP18-036")]), player(1, "OP01-001"))
    act(st, 0, {"type": "end_turn"})
    choose(st, 0, "l")
    assert st.player(0).leader_rested is False and len(st.player(0).hand) == 1


def test_op18_038_search_sogeking_or_straw_hat():
    deck = ["V:1:1000::Sogeking", "V:1:1000:Straw Hat Crew", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, "OP18-022", don_active=1, don_given=1, deck=deck), player(1, "OP01-001"))
    play(st, 0, "OP18-038")
    assert st.pending_search.eligible == [0, 1]


def test_op18_039_giant_axe_luffy_only_and_draw_if_leader_active():
    st = match(player(0, "OP18-022", hand=["OP18-039"], don_active=1, don_given=1,
                      characters=[ch("l", "OP18-036"), ch("o", "V:2:3000")]), player(1, "OP01-001"), turn_seat=1)
    _opp_attacks(st)
    act(st, 0, {"type": "counter", "hand_index": 0, "card_id": "OP18-039", "counter": 0, "buff_target": "leader"})
    assert set(st.pending_choice.options) == {"leader", "l"}
    before = power(st, 0, "leader")
    choose(st, 0, "leader")
    assert power(st, 0, "leader") == before + 2000
    assert len(st.player(0).hand) == 1  # Leader is active: draw 1


def test_op18_040_flambe_shot_kos_rested_only():
    st = match(player(0, "OP18-022", don_active=4, don_given=4),
               player(1, "OP01-001", characters=[ch("x", "V:7:8000", rested=True), ch("y", "V:7:8000"), ch("z", "V:8:9000", rested=True)]))
    play(st, 0, "OP18-040")
    assert st.pending_choice.options == ["x"]
    choose(st, 0, "x")
    assert "V:7:8000" in st.player(1).trash
