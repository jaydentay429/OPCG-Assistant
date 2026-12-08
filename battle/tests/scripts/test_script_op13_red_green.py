"""OP-13 leaders, red and green cards (OP13-001 to OP13-040) run in script mode."""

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
    _attack_me,
    _cids,
    _counter,
    _drain,
    _ids,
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
LUFFY_L = "VL:5000:Straw Hat Crew:Monkey.D.Luffy"


def _field_don(p):
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def test_all_op13_001_040_ready():
    for n in range(1, 41):
        assert ready(f"OP13-{n:03d}"), n


def test_op13_001_luffy_leader():
    st = match(player(0, "OP13-001", leader_don=1, don_active=3, don_given=4, characters=[ch("s", "V:3:4000:Straw Hat Crew")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _to_choice(st)
    choose(st, 0, "don")
    _to_choice(st)
    choose(st, 0, "don")
    _to_choice(st)
    if st.pending_choice is not None and st.pending_choice.options == ["don"]:
        choose(st, 0, None)
    _pick(st, ["leader"])
    assert st.player(0).don_rested == 2 and power(st, 0, "leader") == 9000


def test_op13_001_luffy_leader_too_many_active():
    st = match(player(0, "OP13-001", leader_don=1, don_active=6, don_given=7), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    assert st.pending_choice is None and st.pending_effect is None


def test_op13_002_ace_leader():
    st = match(player(0, "OP13-002", hand=["V:1:1000"], leader_don=1, don_given=1), player(1, OPP, leader_don=3), turn_seat=1)
    _attack_me(st)
    _drain(st)
    assert power(st, 1, "leader") == 6000 and st.player(0).hand == []
    act(st, 0, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    _drain(st)
    # Damage taken: the separate once-per-turn draw still works.
    assert len(st.player(0).hand) == 2


def test_op13_002_ace_leader_ko_draw():
    st = match(player(0, "OP13-002", leader_don=1, don_given=1, characters=[ch("b", "V:5:6000", rested=True)]), player(1, OPP), turn_seat=1)
    st.player(1).characters.append(ch("big", "V:9:20000"))
    act(st, 1, {"type": "attack", "attacker_iid": "big", "target_iid": "b"})
    _drain(st)
    if st.phase == "block":
        act(st, 0, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    _drain(st)
    assert "b" not in _ids(st, 0)
    assert len(st.player(0).hand) == 1


def test_op13_003_roger_leader():
    from battle.engine import inst_power

    st = match(player(0, "OP13-003", don_active=10, don_given=10), player(1, OPP))
    assert inst_power(st, 0, "leader", catalog) == 7000
    st = match(player(0, "OP13-003", don_active=9, don_given=9), player(1, OPP))
    assert power(st, 0, "leader") == 5000


def test_op13_003_roger_don_phase():
    st = match(player(0, OPP, don_active=2, don_given=2), player(1, "OP13-003", don_active=3, don_given=3))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(1).leader_don == 1


def test_op13_004_sabo_leader():
    st = match(player(0, "OP13-004", life=["V:1:1000"] * 4), player(1, OPP))
    assert power(st, 0, "leader") == 4000
    st = match(player(0, "OP13-004", life=["V:1:1000"] * 3, leader_don=1, characters=[ch("b", "V:8:9000"), ch("s", "V:1:1000")]), player(1, OPP))
    assert power(st, 0, "leader") == 7000 and power(st, 0, "s") == 2000


def test_op13_005_inazuma():
    st = match(player(0, LEADER, don_active=4, don_given=5, don_rested=1), player(1, OPP))
    play(st, 0, "OP13-005")
    _drain(st)
    assert st.player(0).leader_don == 1


def test_op13_006_woop_slap():
    st = match(player(0, LUFFY_L, don_active=1, don_given=3, don_rested=2), player(1, OPP))
    play(st, 0, "OP13-006")
    _drain(st)
    assert st.player(0).leader_don == 2


def test_op13_007_asl():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("a", "OP13-007")]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    assert _activate(st, "a")
    _pick(st, ["leader", "x"])
    assert st.player(0).leader_don == 1 and "a" not in _ids(st, 0) and power(st, 1, "x") == 2000


def test_op13_008_ivankov():
    st = match(player(0, LEADER, characters=[ch("r", "V:3:4000:Revolutionary Army"), ch("i", "OP13-008")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["r"])
    assert _ids(st, 0) == ["r"]


def test_op13_009_dadan():
    st = match(player(0, LEADER, characters=[ch("d", "OP13-009"), ch("m", "V:1:1000:Mountain Bandits")]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "d")
    st = match(player(0, LEADER, characters=[ch("d", "OP13-009")]), player(1, OPP))
    assert "double_attack" not in keywords(st, 0, "d")


def test_op13_010_vanilla():
    assert ready("OP13-010")


def test_op13_011_vanilla():
    assert ready("OP13-011")


def test_op13_012_vivi():
    deck = ["V:1:1000:Alabasta", "V:2:2000:Straw Hat Crew", "V:3:3000", "V:2:2000:Alabasta", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP13-012")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Alabasta", "V:2:2000:Straw Hat Crew"]
    _search_pick(st)


def test_op13_013_higuma():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("x", "V:3:2000", power_mod=-2000), ch("y", "V:1:1000")]))
    play(st, 0, "OP13-013")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_op13_014_rouge():
    st = match(player(0, "VL:5000::Portgas.D.Ace"), player(1, OPP))
    take_trigger(st, 0, "OP13-014")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000


def test_op13_015_makino():
    st = match(player(0, LUFFY_L, characters=[ch("m", "OP13-015")]), player(1, OPP))
    assert _activate(st, "m")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000 and _inst(st, 0, "m").rested


def test_op13_016_garp():
    deck = ["V:2:2000", "V:3:3000", "V:5:5000", "V:1:1000"]
    st = match(player(0, "VL:5000::Sabo", don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP13-016")
    _drain(st)
    assert _search_options(st) == ["V:3:3000", "V:5:5000"]
    _search_pick(st)
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP13-016")
    _drain(st)
    assert st.pending_search is None and st.player(0).hand == []


def test_op13_017_dragon():
    st = match(player(0, LEADER, characters=[ch("r", "V:3:4000:Revolutionary Army"), ch("d", "OP13-017")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["r"])
    assert _ids(st, 0) == ["r", "d"] and power(st, 0, "d") == 5000


def test_op13_018_vanilla():
    assert ready("OP13-018")


def test_op13_019_event():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:2:3000")]))
    play(st, 0, "OP13-019")
    _pick(st, ["x", "y"])
    assert power(st, 1, "x") == 3000 and _ids(st, 1) == ["x"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP13-019"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-019")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op13_020_event():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP13-020")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 1000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "OP13-020")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 1000


def test_op13_021_event():
    st = match(player(0, LUFFY_L, don_active=1, don_given=2, don_rested=1), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP13-021")
    _pick(st, ["leader", "x"])
    assert st.player(0).leader_don == 1 and power(st, 1, "x") == 4000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "OP13-021")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 4000


def test_op13_022_windmill_village():
    st = match(player(0, LEADER, characters=[ch("a", "V:1:2000"), ch("b", "V:1:3000")], stages=[ch("w", "OP13-022")]), player(1, OPP))
    assert _activate(st, "w")
    _to_choice(st)
    assert "b" not in _options(st)
    _pick(st, ["a"])
    assert power(st, 0, "a") == 3000 and st.player(0).stages[0].rested


def test_op13_023_uta():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["V:5:5000", "V:4:4000"]), player(1, OPP))
    play(st, 0, "OP13-023")
    _drain(st)
    p = st.player(0)
    assert p.don_active == 6
    playable = {p.hand[a["hand_index"]] for a in legal_actions(st, 0, catalog) if a["type"] == "play_card"}
    assert "V:5:5000" not in playable and "V:4:4000" in playable
    # Same turn, its [On K.O.] cannot play a base cost 5 Character (Q&A).
    u = next(c.iid for c in p.characters if c.card_id == "OP13-023")
    st.player(0).characters[0].rested = True
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", "V:9:20000"))
    act(st, 1, {"type": "attack", "attacker_iid": "big", "target_iid": u})
    if st.phase == "block":
        act(st, 0, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    _to_choice(st)
    assert not any("V:5:5000" in o for o in _options(st))


def test_op13_023_uta_on_ko():
    st = match(player(0, LEADER, hand=["V:5:5000"], characters=[ch("u", "OP13-023", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "u")
    _drain(st)
    played = next(c for c in st.player(0).characters if c.card_id == "V:5:5000")
    assert played.rested


def test_op13_024_gordon():
    st = match(player(0, LEADER, don_active=1, don_given=3, don_rested=2, hand=["V:1:1000:FILM"]), player(1, OPP))
    play(st, 0, "OP13-024")
    _drain(st)
    assert st.player(0).don_active == 0
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 2


def test_op13_025_koby():
    st = match(player(0, "VL:5000:::Strike", don_active=5, don_given=6, don_rested=1), player(1, OPP))
    play(st, 0, "OP13-025")
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, "VL:5000:FILM", don_active=5, don_given=6, don_rested=1), player(1, OPP))
    play(st, 0, "OP13-025")
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, LEADER, don_active=5, don_given=6, don_rested=1), player(1, OPP))
    play(st, 0, "OP13-025")
    _drain(st)
    assert st.player(0).don_active == 0 and "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_op13_026_sunny_kun():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("s", "OP13-026")]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    assert power(st, 0, "s") == 4000
    assert not _activate(st, "s")
    st.turn_seat = 1
    assert power(st, 0, "s") == 4000


def test_op13_027_sanji():
    st = match(player(0, "VL:5000:FILM", don_active=5, don_given=7, don_rested=2), player(1, OPP))
    play(st, 0, "OP13-027")
    _drain(st)
    assert st.player(0).don_active == 2
    st.player(0).don_active, st.player(0).don_rested = 0, 7
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 1


def test_op13_028_shanks():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP13-028")
    _drain(st)
    assert st.player(0).don_active == 10
    assert not any(a["type"] == "play_card" for a in legal_actions(st, 0, catalog))


def test_op13_029_vanilla():
    assert ready("OP13-029")


def test_op13_030_chopper():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP13-030")
    _drain(st)
    assert st.player(0).don_active == 2


def test_op13_031_law():
    st = match(player(0, LEADER, life=["V:1:1000"], characters=[ch("l", "OP13-031")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "l")
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:5:5000"], characters=[ch("o", "V:2:2000")]), player(1, OPP))
    play(st, 0, "OP13-031")
    _to_choice(st)
    _pick(st, ["o"])
    assert "V:2:2000" in st.player(0).hand and "V:5:5000" in _cids(st, 0)


def test_op13_032_robin():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, characters=[ch("x", "V:8:9000")]))
    play(st, 0, "OP13-032")
    _pick(st, ["x"])
    st.turn_seat = 1
    assert not can_attack(st, 1, "x")


def test_op13_033_franky():
    st = match(player(0, LEADER, characters=[ch("f", "OP13-033", rested=True)]), player(1, OPP, don_active=2, characters=[ch("x", "V:3:3000")]))
    _ko_by_battle(st, "f")
    _pick(st, ["x", "don"])
    assert _inst(st, 1, "x").rested


def test_op13_034_brook():
    st = match(player(0, "VL:5000:Straw Hat Crew", don_active=3, don_given=4, don_rested=1), player(1, OPP))
    play(st, 0, "OP13-034")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op13_035_bepo():
    st = match(player(0, LEADER, characters=[ch("b", "OP13-035", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "b").rested


def test_op13_036_vanilla():
    assert ready("OP13-036")


def test_op13_037_zoro():
    st = match(player(0, "VL:5000:FILM", don_active=4, don_given=6, don_rested=2), player(1, OPP))
    play(st, 0, "OP13-037")
    _drain(st)
    assert st.player(0).don_active == 2
    z = _ids(st, 0)[0]
    st.player(0).characters[0].rested = True
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, z).rested


def test_op13_038_event():
    st = match(player(0, LEADER, don_active=2, don_given=4, don_rested=2), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:5000")]))
    play(st, 0, "OP13-038")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 2
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP13-038")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op13_039_event():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP13-039"]),
               player(1, OPP, leader_don=1, characters=[ch("x", "V:4:5000", rested=True), ch("y", "V:5:5000", rested=True)]), turn_seat=1)
    _counter(st, "OP13-039")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:5000", rested=True)]))
    take_trigger(st, 0, "OP13-039")
    _pick(st, ["x"])
    assert _ids(st, 1) == []


def test_op13_040_event():
    st = match(player(0, LEADER, don_active=3, don_given=3),
               player(1, OPP, characters=[ch("x", "V:7:5000", rested=True), ch("y", "V:8:5000", rested=True)]))
    play(st, 0, "OP13-040")
    _to_choice(st)
    _pick(st, ["x"])
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP13-040"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-040")
    _drain(st)
    assert power(st, 0, "leader") == 8000
