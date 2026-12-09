"""OP-11 blue and purple cards (OP11-040 to OP11-081) run in script mode."""

from __future__ import annotations

from harness import (
    act,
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
from test_script_eb03_a import (
    _activate,
    _cids,
    _counter,
    _drain,
    _ids,
    _inst,
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
NAMI_L = "OP11-041"
KATA_L = "OP11-062"
BMP_L = "VL:5000:Big Mom Pirates"
GREEN_L = "OP14-020"
BLUE_L = "OP12-040"
PURPLE_L = "OP14-060"


def _opp_ko(st, target):
    st.turn_seat = 1
    opp = st.player(1)
    opp.don_active, opp.don_given = 6, 6
    play(st, 1, "OP15-100")
    _pick(st, [target])


def _declare(st, cost):
    _to_choice(st)
    assert st.pending_choice is not None and st.pending_choice.target_kind == "declare_cost", st.pending_choice
    choose(st, st.pending_choice.seat, f"cost:{cost}")


def _opp_attacks(st):
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})


def test_all_op11_041_081_ready():
    for n in range(40, 82):
        assert ready(f"OP11-{n:03d}"), n


SHC_CARD = "V:3:3000:Straw Hat Crew"


def _luffy_turn(don, deck_top=None):
    """Seat 1 ends its turn; seat 0 (OP11-040 Leader) starts its turn with ``don`` DON!! on the field."""
    deck = ["V:1:1000", "V:2:1000", SHC_CARD, "V:4:1000", "V:5:1000", "V:6:6000"] if deck_top is None else deck_top
    st = match(player(0, "OP11-040", don_active=don, deck=[*deck, *(["V:9:1000"] * 5)]), player(1, OPP), turn_seat=1)
    st.player(0).turns_completed = 1
    st.player(1).turns_completed = 1
    act(st, 1, {"type": "end_turn"})
    return st


def test_op11_040_luffy_leader_before_draw():
    st = _luffy_turn(8)
    # Refresh Phase: nothing drawn and no DON!! added yet (Q&A).
    assert st.pending_effect is not None and st.player(0).hand == [] and st.player(0).don_active == 8
    confirm(st, 0, True)
    act(st, 0, {"type": "select_search", "index": 2})
    act(st, 0, {"type": "select_choice", "target_iid": "deck:bottom"})
    while st.pending_search is not None:
        act(st, 0, {"type": "order_search_bottom", "index": 0})
    p = st.player(0)
    # The draw comes after the look, so it takes the 6th card; then the DON!! Phase adds 2.
    assert p.hand == [SHC_CARD, "V:6:6000"] and p.don_active == 10 and st.phase == "main"


def test_op11_040_luffy_leader_rest_on_top():
    st = _luffy_turn(8)
    confirm(st, 0, True)
    act(st, 0, {"type": "select_search", "index": 2})
    act(st, 0, {"type": "select_choice", "target_iid": "deck:top"})
    while st.pending_search is not None:
        act(st, 0, {"type": "order_search_bottom", "index": 0})
    assert st.player(0).hand == [SHC_CARD, "V:1:1000"]


def test_op11_040_luffy_leader_decline_or_short_don():
    st = _luffy_turn(8)
    confirm(st, 0, False)
    assert st.player(0).hand == ["V:1:1000"] and st.player(0).don_active == 10
    # 7 DON!! before the DON!! Phase is not enough, even though 9 are there after it.
    st = _luffy_turn(7)
    assert st.pending_effect is None and st.player(0).hand == ["V:1:1000"] and st.player(0).don_active == 9


def test_op11_041_nami_leader_draw():
    st = match(player(0, NAMI_L, leader_don=1, deck=["V:2:2000"] * 5), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"]


def test_op11_041_nami_leader_defend():
    st = match(player(0, NAMI_L, leader_don=1, hand=["V:1:1000"]), player(1, OPP), turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["hand:0:V:1:1000"])
    assert power(st, 0, "leader") == 7000 and st.player(0).trash == ["V:1:1000"]
    st = match(player(0, NAMI_L, hand=["V:1:1000"]), player(1, OPP), turn_seat=1)
    _opp_attacks(st)
    assert st.pending_effect is None


def test_op11_042_vito():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000:Firetank Pirates"]), player(1, OPP))
    play(st, 0, "OP11-042")
    _pick(st, ["hand:0:V:1:1000:Firetank Pirates"])
    assert "rush" in keywords(st, 0, _ids(st, 0)[0])


def test_op11_043_ichiji():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 4, characters=[ch("i", "OP11-043"), ch("g", "V:3:3000:GERMA 66")]), player(1, OPP),
               turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000 and len(st.player(0).trash) == 2
    st = match(player(0, LEADER, characters=[ch("i", "OP11-043"), ch("n", "V:3:3000")]), player(1, OPP), turn_seat=1)
    _opp_attacks(st)
    assert st.pending_effect is None and st.pending_choice is None


def test_op11_044_judge():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("j", "OP11-044"), ch("g", "V:3:3000:GERMA 66"), ch("n", "V:3:3000")]),
               player(1, OPP))
    assert _activate(st, "j")
    _pick(st, ["hand:0:V:1:1000"])
    assert power(st, 0, "g") == 4000 and power(st, 0, "j") == 9000 and power(st, 0, "n") == 3000


def test_op11_045_vanilla():
    assert ready("OP11-045")


def test_op11_046_yonji():
    st = match(player(0, LEADER, characters=[ch("y", "OP11-046")]), player(1, OPP))
    _opp_ko(st, "y")
    _drain(st)
    assert _ids(st, 0) == ["y"]
    st = match(player(0, LEADER, characters=[ch("y", "OP11-046"), ch("n", "V:3:3000")]), player(1, OPP))
    _opp_ko(st, "y")
    _drain(st)
    assert _ids(st, 0) == ["n"]


def test_op11_047_reiju():
    deck = ["V:2:2000:GERMA 66", "V:3:3000", "V:4:4000", "V:5:5000", "V:6:6000", "V:9:9000"]
    st = match(player(0, "VL:5000:The Vinsmoke Family", don_active=4, don_given=4, deck=deck), player(1, OPP))
    play(st, 0, "OP11-047")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:GERMA 66"]
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:GERMA 66"] and len(st.player(0).trash) == 4


def test_op11_048_bege():
    deck = ["V:1:1000:Straw Hat Crew", "V:2:2000:Firetank Pirates", "V:3:3000", "V:4:4000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP11-048")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Firetank Pirates"]


def test_op11_049_carrot():
    st = match(player(0, LEADER, characters=[ch("c", "OP11-049")]), player(1, OPP), turn_seat=1)
    _opp_attacks(st)
    _drain(st)
    assert power(st, 0, "leader") == 6000 and _ids(st, 0) == []
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:9:9000"]), player(1, OPP))
    play(st, 0, "OP11-049")
    _drain(st)
    for _ in range(6):
        acts = [a for a in legal_actions(st, 0, catalog) if a["type"] in {"order_search_bottom", "confirm_search", "select_search"}]
        if st.pending_search is None or not acts:
            break
        act(st, 0, acts[0])
    _drain(st)
    assert sorted(st.player(0).deck[:3] + st.player(0).deck[-3:]).count("V:9:9000") >= 1 and len(st.player(0).deck) == 4


def test_op11_050_gotti():
    st = match(player(0, LEADER, hand=["V:1:1000:Firetank Pirates"], characters=[ch("g", "OP11-050")]),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "g", "target_iid": "leader"})
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000:Firetank Pirates")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _to_choice(st)
    assert _options(st) == ["x"]
    choose(st, 0, "x")
    assert st.player(1).deck[-1] == "V:1:1000"


def test_op11_051_sanji():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("x", "V:3:5000"), ch("y", "V:3:6000")]))
    play(st, 0, "OP11-051")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:3:5000"] and _ids(st, 1) == ["y"]
    deck = ["V:5:5000:Straw Hat Crew", "V:6:6000:Straw Hat Crew", "V:1:1000", "V:2:2000", "V:3:3000", "V:9:9000"]
    st = match(player(0, LEADER, deck=deck, characters=[ch("s", "OP11-051")]), player(1, OPP))
    _opp_ko(st, "s")
    _drain(st)
    assert _search_options(st) == ["V:5:5000:Straw Hat Crew"]
    _search_pick(st)
    assert "V:5:5000:Straw Hat Crew" in _cids(st, 0)


def test_op11_052_vanilla():
    assert ready("OP11-052")


def test_op11_053_vanilla():
    assert ready("OP11-053")


def test_op11_054_nami():
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:9:9000"]), player(1, OPP))
    play(st, 0, "OP11-054")
    for _ in range(8):
        pc = st.pending_choice
        if st.pending_effect is not None:
            act(st, 0, {"type": "confirm_effect", "accept": True})
        elif pc is not None:
            choose(st, 0, pc.options[0])
        else:
            break
    assert len(st.player(0).hand) == 1 and len(st.player(0).deck) == 3
    st = match(player(0, BLUE_L, don_active=5, don_given=5, deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP11-054")
    _drain(st)
    assert st.player(0).hand == []


def test_op11_055_vanilla():
    assert ready("OP11-055")


def test_op11_056_brook():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "OP11-056")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(1).deck[-1] == "V:1:1000"


def test_op11_057_pedro():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 4, characters=[ch("p", "OP11-057")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "p")
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("p", "OP11-057")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "p")


def test_op11_058_luffy():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("l", "OP11-058")]), player(1, OPP))
    assert not any(a["type"] == "attack" and a["attacker_iid"] == "l" for a in legal_actions(st, 0, catalog))
    st = match(player(0, LEADER, hand=["V:1:1000"] * 4, characters=[ch("l", "OP11-058")]), player(1, OPP))
    assert any(a["type"] == "attack" and a["attacker_iid"] == "l" for a in legal_actions(st, 0, catalog))


def test_op11_059_king_cobra():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP11-059", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]), player(1, OPP),
               turn_seat=1)
    _counter(st, "OP11-059")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP11-059"] + ["V:1:1000"] * 5), player(1, OPP), turn_seat=1)
    _counter(st, "OP11-059")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    take_trigger(st, 0, "OP11-059")
    _drain(st)
    assert _ids(st, 1) == ["y"]


def test_op11_060_wedding():
    deck = ["OP11-060", "V:2:2000:Straw Hat Crew", "V:3:3000", "V:4:4000", "V:5:5000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP11-060")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Straw Hat Crew"]
    st = match(player(0, BLUE_L, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP11-060")
    _drain(st)
    assert st.pending_search is None


def test_op11_061_jet_culverin():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    play(st, 0, "OP11-061")
    _drain(st)
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    take_trigger(st, 0, "OP11-061")
    _drain(st)
    assert _ids(st, 1) == ["y"]


def test_op11_062_katakuri_leader():
    st = match(player(0, KATA_L, don_active=2, don_given=2), player(1, OPP, deck=["V:3:3000"] * 3))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "leader") == 6000 and st.player(0).don_given == 1
    # Once per turn across both timings.
    st = match(player(0, KATA_L, don_active=2, don_given=2), player(1, OPP), turn_seat=1)
    _opp_attacks(st)
    _drain(st)
    assert power(st, 0, "leader") == 6000


def test_op11_063_sadi():
    st = match(player(0, "VL:5000:Impel Down", don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP11-063")
    _drain(st)
    assert _inst(st, 1, "x").rested and st.player(0).don_given == 2


def test_op11_064_vanilla():
    assert ready("OP11-064")


def test_op11_065_anana():
    st = match(player(0, LEADER, characters=[ch("a", "OP11-065"), ch("b", "OP11-068")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "a")
    st = match(player(0, LEADER, characters=[ch("a", "OP11-065"), ch("b", "OP11-065")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "a")


def test_op11_066_oven_match():
    st = match(player(0, LEADER, characters=[ch("o", "OP11-066")]),
               player(1, OPP, deck=["V:4:4000", "V:1:1000"], characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    assert _activate(st, "o")
    _declare(st, 4)
    _drain(st)
    assert _ids(st, 1) == ["y"] and st.player(0).don_rested == 1 and st.player(1).deck[0] == "V:4:4000"


def test_op11_066_oven_miss():
    st = match(player(0, LEADER, characters=[ch("o", "OP11-066")]),
               player(1, OPP, deck=["V:4:4000", "V:1:1000"], characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "o")
    _declare(st, 3)
    _drain(st)
    assert _ids(st, 1) == ["x"] and st.player(0).don_given == 0


def test_op11_067_katakuri():
    st = match(player(0, LEADER, characters=[ch("k", "OP11-067"), ch("a", "V:3:3000:Big Mom Pirates", rested=True),
                                             ch("b", "V:2:2000:Big Mom Pirates", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["a"])
    assert not _inst(st, 0, "a").rested and _inst(st, 0, "b").rested and st.player(0).don_given == 1


def test_op11_068_vanilla():
    assert ready("OP11-068")


def test_op11_069_brulee():
    st = match(player(0, BMP_L, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP11-069")
    _drain(st)
    assert len(st.player(0).life) == 3 and st.player(0).don_given == 4 and st.player(0).don_active == 1


def test_op11_070_pudding():
    deck = ["V:1:1000:Big Mom Pirates", "V:2:2000:Big Mom Pirates", "V:3:3000", "V:4:4000", "V:5:5000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP11-070")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Big Mom Pirates"]
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("p", "OP11-070")]), player(1, OPP))
    assert _activate(st, "p")
    _drain(st)
    assert st.player(0).don_given == 0 and _inst(st, 0, "p").rested


def test_op11_071_perospero():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["V:2:2000"] * 3, characters=[ch("p", "OP11-071")]), player(1, OPP, deck=["V:5:5000"] * 3))
    assert _activate(st, "p")
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _declare(st, 5)
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"] and st.player(0).don_active == 1


def test_op11_072_mont_dor():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("m", "OP11-072")]), player(1, OPP, trash=["V:1:1000"]))
    assert _activate(st, "m")
    _drain(st)
    assert st.player(1).trash == [] and st.player(1).deck[-1] == "V:1:1000" and len(st.player(0).life) == 3


def test_op11_073_linlin():
    st = match(player(0, BMP_L, characters=[ch("l", "OP11-073", summoning_sick=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "l")
    st = match(player(0, LEADER, don_active=5, don_given=5, characters=[ch("l", "OP11-073")]), player(1, OPP, deck=["V:2:2000"] * 3), turn_seat=1)
    _opp_attacks(st)
    _to_choice(st)
    _declare(st, 2)
    _drain(st)
    assert power(st, 0, "leader") == 7000 and st.player(0).don_given == 0


def test_op11_074_streusen():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("s", "OP11-074")]),
               player(1, OPP, deck=["V:1:1000"] * 2, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "s")
    _declare(st, 1)
    _drain(st)
    assert _inst(st, 1, "x").rested


def test_op11_075_saul():
    st = match(player(0, "VL:5000::Nico Robin", don_active=7, don_given=7, deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP11-075")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, LEADER, don_active=7, don_given=7, deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP11-075")
    _drain(st)
    assert st.player(0).hand == []


def test_op11_076_hannyabal():
    st = match(player(0, "VL:5000:Impel Down", don_active=5, don_given=5, hand=["V:3:3000:Impel Down", "V:4:4000:Impel Down"]), player(1, OPP))
    play(st, 0, "OP11-076")
    _to_choice(st)
    assert len(_options(st)) == 1 and "V:3:3000" in _options(st)[0]


def test_op11_077_randolph():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("r", "OP11-077"), ch("b", "V:3:3000:Big Mom Pirates")]),
               player(1, OPP))
    play(st, 0, "OP11-063")
    _pick(st, ["b"])
    from battle.engine import effective_character_cost

    assert st.player(0).don_given == 1
    assert effective_character_cost(st, 0, _inst(st, 0, "b"), catalog) == 5


def test_op11_078_vanilla():
    assert ready("OP11-078")


def test_op11_079_event():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP11-079"]), player(1, OPP, deck=["V:3:3000"] * 3), turn_seat=1)
    _counter(st, "OP11-079")
    _declare(st, 3)
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 10000
    st = match(player(0, LEADER, deck=["V:1:1000"] * 3), player(1, OPP))
    take_trigger(st, 0, "OP11-079")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"]


def test_op11_080_gear_two():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP11-080")
    _drain(st)
    assert st.player(0).don_given == 4 and st.player(0).don_rested == 4
    st = match(player(0, PURPLE_L, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP11-080")
    _drain(st)
    assert st.player(0).don_given == 3
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP11-080"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP11-080")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op11_081_cognac():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, deck=["V:8:8000"] * 2, characters=[ch("x", "V:8:8000")]))
    play(st, 0, "OP11-081")
    _declare(st, 8)
    _drain(st)
    assert _ids(st, 1) == []
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP11-081")
    _drain(st)
    assert st.player(0).don_active == 1
