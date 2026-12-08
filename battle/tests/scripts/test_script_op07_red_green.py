"""OP-07 red and green cards (leaders 001, 019; OP07-002 to OP07-037) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
    catalog,
    ch,
    choose,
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
    _counter,
    _drain,
    _inst,
    _ko_by_battle,
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
RA = "V:2:2000:Revolutionary Army"
DECK = ["V:1:5000"] * 10


def test_all_op07_red_green_ready():
    for n in range(1, 38):
        assert ready(f"OP07-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op07_001_dragon_leader_moves_two_don():
    st = match(player(0, "OP07-001", characters=[ch("a", "V:2:2000", don_attached=1), ch("b", "V:2:2000", don_attached=1),
                                                  ch("c", "V:2:2000")], leader_don=1),
               player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "a")
    assert "a" not in _options(st)
    choose(st, 0, "c")
    # The second DON!! must come from another card and goes to the same Character.
    assert "c" not in _options(st) and "a" not in _options(st)
    choose(st, 0, "b")
    _drain(st)
    p = st.player(0)
    assert [c.don_attached for c in p.characters] == [0, 0, 2] and p.leader_don == 1
    assert not _activate(st, "leader")


def test_op07_019_bonney_leader():
    st = match(player(0, "OP07-019", don_active=2, don_given=2, characters=[ch("c", "V:3:4000")]),
               player(1, OPP, characters=[ch("x", "V:3:4000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    _to_choice(st)
    _pick(st, ["don", "x"])
    assert _inst(st, 1, "x").rested and st.player(0).don_rested == 1


# ---------------------------------------------------------------- red
def test_op07_002_ain_sets_power_zero():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP07-002"]),
               player(1, OPP, characters=[ch("x", "V:5:6000", power_mod=2000)]))
    play(st, 0, "OP07-002")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 0
    st.player(1).characters[0].power_mod += 1000
    assert power(st, 1, "x") == 1000


def test_op07_003_outlook():
    st = match(player(0, LEADER, characters=[ch("o", "OP07-003")]),
               player(1, OPP, characters=[ch("x", "V:3:4000"), ch("y", "V:3:4000")]))
    assert _activate(st, "o")
    _pick(st, ["x", "y"])
    assert power(st, 1, "x") == 2000 and power(st, 1, "y") == 2000
    assert "OP07-003" in st.player(0).trash


def test_op07_004_dadan():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-004", "V:1:1000"],
                      deck=["V:1:3000", "V:2:2000:X", *DECK]), player(1, OPP))
    play(st, 0, "OP07-004")
    _pick(st, ["hand:0:V:1:1000"])
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:X"]
    _search_pick(st)
    assert "V:2:2000:X" in st.player(0).hand


def test_op07_005_carina():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-005"]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP07-005")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op07_006_sterry():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-006", "V:1:1000"], deck=["V:2:2000", *DECK]),
               player(1, OPP))
    play(st, 0, "OP07-006")
    _drain(st)
    p = st.player(0)
    assert power(st, 0, "leader") == 0 and len(p.hand) == 1 and len(p.trash) == 1


def test_op07_007_vanilla():
    assert ready("OP07-007")


def test_op07_008_tanaka_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-008")
    _drain(st)
    assert any(c.card_id == "OP07-008" for c in st.player(0).characters)


def test_op07_009_dogura_magura():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-009"], characters=[ch("a", "OP07-013"), ch("b", "OP07-012")]),
               player(1, OPP))
    play(st, 0, "OP07-009")
    _to_choice(st)
    assert _options(st) == ["a"] or "b" not in _options(st)
    _pick(st, ["a"])
    assert "double_attack" in keywords(st, 0, "a")


def test_op07_010_baccarat():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("b", "OP07-010")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 0, "leader") == 7000


def test_op07_011_bluejam():
    st = match(player(0, LEADER, characters=[ch("b", "OP07-011", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:2:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _to_choice(st)
    assert _options(st) == ["x"]
    choose(st, 0, "x")
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_op07_012_porchemy():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-012"]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP07-012")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_op07_013_masked_deuce():
    ace_l = "VL:5000::Portgas.D.Ace"
    deck = ["V:2:2000::Portgas.D.Ace", "VE:1", "V:1:1000", *DECK]
    st = match(player(0, ace_l, don_active=1, don_given=1, hand=["OP07-013"], deck=list(deck)), player(1, OPP))
    play(st, 0, "OP07-013")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000::Portgas.D.Ace", "VE:1"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-013"], deck=list(deck)), player(1, OPP))
    play(st, 0, "OP07-013")
    _drain(st)
    assert st.pending_search is None and st.player(0).deck[0] == "V:2:2000::Portgas.D.Ace"


def test_op07_014_moda_your_turn_only():
    ace_l = "VL:5000::Portgas.D.Ace"
    st = match(player(0, ace_l, don_active=1, don_given=1, hand=["OP07-014"]), player(1, OPP))
    play(st, 0, "OP07-014")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op07_015_dragon():
    st = match(player(0, LEADER, don_active=8, don_rested=2, don_given=10, hand=["OP07-015"]), player(1, OPP))
    play(st, 0, "OP07-015")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 2
    d = st.player(0).characters[0].iid
    assert can_attack(st, 0, d)


def test_op07_016_galaxy_wink():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-016"], characters=[ch("r", RA)]),
               player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP07-016")
    _pick(st, ["r", "x"])
    assert power(st, 0, "r") == 4000 and power(st, 1, "x") == 3000
    st = match(player(0, LEADER, characters=[ch("r", RA)]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    take_trigger(st, 0, "OP07-016")
    _pick(st, ["r", "x"])
    assert power(st, 0, "r") == 4000


def test_op07_017_dragon_breath():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-017"]),
               player(1, OPP, characters=[ch("x", "V:3:3000")], stages=[ch("s", "VS:1")]))
    play(st, 0, "OP07-017")
    _pick(st, ["x", "s"])
    o = st.player(1)
    assert o.characters == [] and o.stages == []


def test_op07_018_keep_out_lasts_to_my_next_turn():
    st = match(player(0, LEADER, hand=["OP07-018"], characters=[ch("r", RA)]), player(1, OPP, characters=[ch("x", "V:3:9000")]),
               turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP07-018")
    _pick(st, ["r"])
    assert power(st, 0, "r") == 4000
    act(st, 0, {"type": "pass_counter"}) if st.phase == "counter" else None
    from battle.engine import _clear_turn_duration_effects

    _clear_turn_duration_effects(st)  # opponent's End Phase
    st.turn_seat, st.turn_number = 0, st.turn_number + 1
    assert power(st, 0, "r") == 4000
    _clear_turn_duration_effects(st)  # my End Phase
    assert power(st, 0, "r") == 2000


# ---------------------------------------------------------------- green
def test_op07_020_aladine():
    st = match(player(0, "VL:5000:Fish-Man", hand=["V:3:3000:Merfolk", "V:4:3000:Merfolk"], characters=[ch("a", "OP07-020", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "a")
    _to_choice(st)
    assert _options(st) == ["hand:0:V:3:3000:Merfolk"]
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["V:3:3000:Merfolk"]


def test_op07_021_urouge():
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("u", "OP07-021")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active >= 1


def test_op07_022_otama():
    deck = ["V:1:1000:Land of Wano:Otama", "V:2:2000:Land of Wano", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-022"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-022")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:Land of Wano"]


def test_op07_023_caribou():
    st = match(player(0, LEADER, don_rested=6, don_given=6, characters=[ch("c", "OP07-023")]), player(1, OPP))
    assert power(st, 0, "c") == 6000
    st.player(0).don_rested = 5
    assert power(st, 0, "c") == 5000


def test_op07_024_koala():
    st = match(player(0, LEADER, characters=[ch("k", "OP07-024"), ch("f", "V:5:5000:Fish-Man")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    _pick(st, ["f"])
    assert _inst(st, 0, "k").rested and "blocker" in keywords(st, 0, "f")


def test_op07_025_coribou():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-025", "V:4:5000::Caribou"]), player(1, OPP))
    play(st, 0, "OP07-025")
    _drain(st)
    car = next(c for c in st.player(0).characters if c.card_id == "V:4:5000::Caribou")
    assert car.rested


def test_op07_026_bonney_freezes_rested_don():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP07-026"]), player(1, OPP, don_rested=2, don_given=2))
    play(st, 0, "OP07-026")
    _to_choice(st)
    assert _options(st) == ["don"]
    choose(st, 0, "don")
    assert st.player(1).skip_untap_don == 1


def test_op07_027_vanilla():
    assert ready("OP07-027")


def test_op07_028_vanilla():
    assert ready("OP07-028")


def test_op07_029_hawkins():
    st = match(player(0, "VL:5000:Supernovas", characters=[ch("h", "OP07-029")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"], characters=[ch("x", "V:3:4000")]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "h")
    play(st, 1, "OP15-100")
    _pick(st, ["h", "x"])
    _drain(st)
    assert any(c.iid == "h" for c in st.player(0).characters) and _inst(st, 1, "x").rested


def test_op07_030_pappag():
    st = match(player(0, LEADER, characters=[ch("p", "OP07-030")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "p")
    st.player(0).characters.append(ch("c", "V:1:1000::Camie"))
    assert "blocker" in keywords(st, 0, "p")


def test_op07_031_bartolomeo_cost_rest_counts():
    # Resting your own Character to pay OP07-036's cost is "rested by your effect" (Q&A).
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-036"], deck=["V:2:2000", *DECK],
                      characters=[ch("b", "OP07-031"), ch("k", "V:3:4000")]),
               player(1, OPP))
    play(st, 0, "OP07-036")
    _pick(st, ["leader", "k"])
    _drain(st)
    p = st.player(0)
    assert _inst(st, 0, "k").rested and len(p.hand) == 0 and "V:2:2000" in p.trash


def test_op07_032_fisher_tiger():
    st = match(player(0, "VL:5000:Merfolk", don_active=5, don_given=5, hand=["OP07-032"]),
               player(1, OPP, characters=[ch("x", "V:6:4000"), ch("y", "V:7:4000")]))
    play(st, 0, "OP07-032")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
    t = st.player(0).characters[0].iid
    acts = [a for a in legal_actions(st, 0, catalog) if a.get("type") == "attack" and a.get("attacker_iid") == t]
    assert acts and all(a.get("target_iid") != "leader" for a in acts)


def _kamakiri_ko(st, target):
    play(st, 1, "OP15-100")
    _to_choice(st)
    choose(st, 1, _options(st)[0])  # trash Kamakiri (cost)
    _pick(st, [target])
    return [c.iid for c in st.player(0).characters]


def test_op07_033_luffy_protects_small():
    def board(*extra):
        return match(player(0, LEADER, characters=[ch("l", "OP07-033"), ch("a", "V:3:3000"), *extra]),
                     player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)

    assert "a" in _kamakiri_ko(board(ch("b", "V:2:2000")), "a")
    assert "l" not in _kamakiri_ko(board(ch("b", "V:2:2000")), "l")
    assert "a" not in _kamakiri_ko(board(), "a")


def test_op07_034_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "OP07-034"), ch("a", "V:1:1000"), ch("b", "V:1:1000")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "z") == 4000


def test_op07_035_karmic_punishment():
    st = match(player(0, LEADER, hand=["OP07-035"], characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000"), ch("c", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP07-035")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    take_trigger(st, 0, "OP07-035")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op07_036_asura():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-036"], characters=[ch("k", "V:3:4000")]),
               player(1, OPP, characters=[ch("x", "V:5:4000")]))
    play(st, 0, "OP07-036")
    _pick(st, ["leader", "k", "x"])
    assert power(st, 0, "leader") == 8000 and _inst(st, 0, "k").rested and _inst(st, 1, "x").rested


def test_op07_036_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP07-036")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op07_037_more_pizza():
    deck = ["V:1:1000:Supernovas", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-037"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-037")
    _to_choice(st)
    assert _search_options(st) == ["V:1:1000:Supernovas"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-037")
    _drain(st)
    assert len(st.player(0).hand) == 1
