"""OP-18 black cards (OP18-079 to OP18-097) run in script mode."""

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

CD_LEADER = "OP18-060"  # Saint Gunko: Celestial Dragons, Purple/Black
BLACK_LEADER = "OP03-076"
OPP = "OP01-001"
HK = "V:4:5000:Holy Knights of God"
HK_BIG = "V:7:7000:Holy Knights of God"
SHAMROCK = "OP18-119"
SLEEPTIDS = "OP18-093"


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _maybe_confirm(st):
    # Activate: Main abilities start when the player taps them; no extra "use it?" prompt.
    if st.pending_effect is not None:
        confirm(st, st.pending_effect.seat, True)


def _cost(st, seat, iid):
    from battle.engine import effective_character_cost

    inst = next(c for c in st.player(seat).characters if c.iid == iid)
    return effective_character_cost(st, seat, inst, catalog)


def test_all_black_scripts_ready():
    for cid in ["OP18-079", "OP18-081", "OP18-083", "OP18-084", "OP18-085", "OP18-086", "OP18-088", "OP18-089",
                "OP18-091", "OP18-092", "OP18-093", "OP18-094", "OP18-095", "OP18-096"]:
        assert ready(cid), cid
    assert ready("OP18-090")  # vanilla


def test_op18_079_spandam_adds_life_for_cp_card():
    st = match(player(0, "OP18-079", hand=["V:1:1000:CP9", "V:1:1000"], don_active=2, don_given=2,
                      deck=["V:5:5000"] + ["V:1:1000"] * 5), player(1, OPP))
    life0 = len(st.player(0).life)
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _maybe_confirm(st)
    assert st.pending_choice.options == ["hand:0:V:1:1000:CP9"]
    _drain(st)
    p = st.player(0)
    assert len(p.life) == life0 + 1 and "V:5:5000" in p.life and "V:5:5000" not in p.deck
    assert p.leader_rested and p.don_active == 0 and "V:1:1000:CP9" in p.trash


def test_op18_079_spandam_needs_cp_card():
    st = match(player(0, "OP18-079", hand=["V:1:1000"], don_active=2, don_given=2), player(1, OPP))
    life0 = len(st.player(0).life)
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "activate_main"]
    if acts:
        act(st, 0, acts[0])
        _drain(st)
    assert len(st.player(0).life) == life0 and st.player(0).don_active == 2


def _teach_trash(extra_chars=(), leader="OP09-081"):
    chars = [ch("v", "OP18-080"), *extra_chars]
    st = match(player(0, leader, hand=["V:1:1000", "V:2:2000"], deck=["V:3:3000"] * 5, characters=chars), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _drain(st)
    return st


def test_op18_080_van_augur_draw_on_teach_trash():
    st = _teach_trash()
    assert len(st.player(0).hand) == 2 and "V:3:3000" in st.player(0).hand
    # Once Per Turn: a second trash this turn does not draw again.
    st.player(0).leader_once_used = False
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op18_080_van_augur_needs_no_other_van_augur():
    st = _teach_trash(extra_chars=[ch("v2", "OP18-080")])
    assert len(st.player(0).hand) == 1


def test_op18_080_van_augur_ignores_other_effects():
    st = match(player(0, BLACK_LEADER, don_active=1, hand=["V:1:1000", "OP09-081"], deck=["V:3:3000"] * 5,
                      characters=[ch("v", "OP18-080")]), player(1, OPP))
    st.player(0).hand_trashed_by_effect_this_turn = False
    from battle.engine import fire_hand_trash_by_effect

    fire_hand_trash_by_effect(st, 0, catalog, effect_card_id="OP09-081", trashed_count=1)  # not the Leader's effect
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op18_080_van_augur_on_ko_draw():
    st = match(player(0, BLACK_LEADER, deck=["V:3:3000"] * 5, characters=[ch("v", "OP18-080", rested=True)]),
               player(1, OPP, characters=[ch("big", "V:9:20000")]), turn_seat=1)
    attack_unblocked(st, 1, "big", "v")
    _drain(st)
    assert st.player(0).hand == ["V:3:3000"]


def test_op18_081_oars_needs_moria_character():
    st = match(player(0, BLACK_LEADER, characters=[ch("o", "OP18-081"), ch("m", "OP09-085")]), player(1, OPP))
    assert {"double_attack", "blocker"} <= set(keywords(st, 0, "o"))
    st = match(player(0, "OP14-080", characters=[ch("o", "OP18-081")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "o")  # Moria Leader is not a Moria Character


def test_op18_083_killingham_plays_sleeptids_from_trash():
    st = match(player(0, CD_LEADER, trash=[SLEEPTIDS, HK], don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP18-083")
    _drain(st)
    assert any(c.card_id == SLEEPTIDS for c in st.player(0).characters)
    assert HK in st.player(0).trash


def test_op18_083_killingham_on_ko_trash_two_to_return():
    # Not Saint Gunko's Leader: its "played from trash" draw would change the hand count.
    st = match(player(0, BLACK_LEADER, hand=["V:1:1000", "V:1:1000"], characters=[ch("k", "OP18-083", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "k")
    confirm(st, 0, True)
    _drain(st)
    assert st.player(0).hand == [] and any(c.card_id == "OP18-083" for c in st.player(0).characters)


def test_op18_084_gunko_search_and_replay():
    deck = ["V:1:1000", HK, "V:2:2000", "V:3:3000", "V:9:9000"]
    st = match(player(0, CD_LEADER, deck=deck, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP18-084")
    picks = [a for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id") == HK]
    assert picks
    act(st, 0, picks[0])
    for _ in range(10):
        if st.pending_search is None:
            break
        acts = [a for a in legal_actions(st, 0, catalog) if "search" in a["type"]]
        done = [a for a in acts if not a.get("card_id")]
        act(st, 0, (done or acts)[0])
    p = st.player(0)
    assert HK in p.hand and {"V:1:1000", "V:2:2000", "V:3:3000"} <= set(p.trash) and p.deck == ["V:9:9000"]
    st = match(player(0, CD_LEADER, trash=[HK, HK_BIG], don_active=4, don_given=4, characters=[ch("g", "OP18-084")]),
               player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "g"})
    _maybe_confirm(st)
    for _ in range(5):
        if st.pending_choice and st.pending_choice.options == ["don"]:
            choose(st, 0, "don")
    assert st.player(0).don_active == 0
    assert not any(HK_BIG in o for o in st.pending_choice.options)
    _drain(st)
    assert any(c.card_id == HK for c in st.player(0).characters)


def test_op18_085_cerberus_choose_one_keyword():
    st = match(player(0, CD_LEADER, characters=[ch("c", "OP18-085"), ch("s", SHAMROCK, summoning_sick=True), ch("o", "V:1:1000")]),
               player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "c"})
    _maybe_confirm(st)
    pc = st.pending_choice
    assert pc.purpose == "choose_effect" and len(pc.options) == 3
    labels = pc.option_labels
    banish = next(tok for tok, lab in labels.items() if lab == "Banish")
    choose(st, 0, banish)
    _drain(st)
    assert "OP18-085" in st.player(0).hand
    assert "banish" in keywords(st, 0, "s") and "banish" not in keywords(st, 0, "o")


def test_op18_086_goldberg_cost_and_on_ko():
    st = match(player(0, BLACK_LEADER, characters=[ch("g", "OP18-086", rested=True)]),
               player(1, OPP, leader_don=1, characters=[ch("t", "V:4:5000"), ch("x", "V:5:6000")]), turn_seat=1)
    assert _cost(st, 0, "g") == 15
    attack_unblocked(st, 1, "leader", "g")
    assert st.pending_choice.options == ["t"] or st.player(1).characters[0].iid == "x"
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["x"]


def test_op18_088_sommers_needs_six_don():
    st = match(player(0, CD_LEADER, don_active=6, don_given=6),
               player(1, OPP, characters=[ch("t", "V:4:5000"), ch("x", "V:5:6000")]))
    play(st, 0, "OP18-088")
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["x"]


def test_op18_089_dorry_trade_discards():
    st = match(player(0, BLACK_LEADER, hand=["V:1:1000"], don_active=4, don_given=4),
               player(1, OPP, hand=["V:1:1000", "V:1:1000"]))
    play(st, 0, "OP18-089")
    _drain(st)
    assert st.player(0).hand == [] and len(st.player(1).hand) == 1
    assert _cost(st, 0, iid_of(st, 0, "OP18-089")) == 16


def test_op18_091_brogy_when_attacking_returns_cheap_character():
    st = match(player(0, BLACK_LEADER, hand=["V:1:1000"], trash=["V:2:2000", "V:3:3000"],
                      characters=[ch("b", "OP18-091")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"]


def test_op18_092_zoro_cost12_and_trash10():
    st = match(player(0, BLACK_LEADER, characters=[ch("z", "OP18-092", summoning_sick=True)]),
               player(1, OPP, characters=[ch("g", "OP18-086")]))
    assert power(st, 0, "z") == 5000  # opponent's +12 Goldberg counts
    assert not can_attack(st, 0, "z")
    st.player(0).trash = ["V:1:1000"] * 10
    assert can_attack(st, 0, "z")
    st.player(1).characters = []
    assert power(st, 0, "z") == 2000


def test_op18_093_sleeptids_any_number_and_blocker():
    from battle.effects import max_deck_copies

    assert max_deck_copies(catalog(SLEEPTIDS)) == 50
    st = match(player(0, BLACK_LEADER, characters=[ch("s", SLEEPTIDS)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s")


def test_op18_094_search_elbaph():
    st = match(player(0, BLACK_LEADER, deck=["V:1:1000", "V:2:2000:Elbaph", "V:3:3000", "V:4:4000", "V:5:5000", "V:9:9000"],
                      don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP18-094")
    ids = {a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")}
    assert ids == {"V:2:2000:Elbaph"}


def test_op18_095_needs_celestial_leader_and_takes_sleeptids_or_hk():
    deck = [SLEEPTIDS, HK, "V:1:1000", "V:2:2000", "V:3:3000", "V:9:9000"]
    st = match(player(0, CD_LEADER, deck=list(deck), don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP18-095")
    ids = {a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")}
    assert ids == {SLEEPTIDS, HK}
    st = match(player(0, BLACK_LEADER, deck=list(deck), don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP18-095")
    assert st.pending_search is None and st.player(0).deck == deck


def test_op18_096_main_and_counter():
    st = match(player(0, CD_LEADER, trash=[HK], don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP18-096")
    confirm(st, 0, True)
    _drain(st)
    assert any(c.card_id == HK for c in st.player(0).characters) and st.player(0).don_active == 0
    # Rule 8-4-2: the Event itself is trashed first, so 9 + this card = 10.
    for trash, want in ((["V:1:1000"] * 9, 9000), (["V:1:1000"] * 8, 5000)):
        st = match(player(0, CD_LEADER, hand=["OP18-096"], trash=list(trash), don_active=1, don_given=1),
                   player(1, OPP, leader_don=1), turn_seat=1)
        act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
        act(st, 0, {"type": "block", "blocker_iid": None})
        ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP18-096"]
        act(st, 0, ev[0])
        _drain(st)
        assert power(st, 0, "leader") == want


def test_op18_081_oars_trigger_plays_thriller_bark_rested():
    from harness import take_trigger

    st = match(player(0, BLACK_LEADER, trash=["V:4:4000:Thriller Bark Pirates", "V:5:5000:Thriller Bark Pirates"]), player(1, OPP))
    take_trigger(st, 0, "OP18-081")
    _drain(st)
    chars = st.player(0).characters
    assert [c.card_id for c in chars] == ["V:4:4000:Thriller Bark Pirates"] and chars[0].rested


def test_op18_094_trigger_draws():
    from harness import take_trigger

    st = match(player(0, BLACK_LEADER), player(1, OPP))
    hand0 = len(st.player(0).hand)
    take_trigger(st, 0, "OP18-094")
    assert len(st.player(0).hand) == hand0 + 1


def test_op18_095_trigger_runs_main_only_with_celestial_leader():
    from harness import take_trigger

    deck = [HK, "V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000", "V:9:9000"]
    st = match(player(0, CD_LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP18-095")
    assert st.pending_search is not None
    st = match(player(0, BLACK_LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP18-095")
    assert st.pending_search is None and "OP18-095" in st.player(0).trash
