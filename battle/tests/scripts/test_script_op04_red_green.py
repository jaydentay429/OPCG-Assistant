"""OP-04 red and green cards (leaders 001, 019, 020; OP04-002 to OP04-038, 118, 119) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    ch,
    keywords,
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
    _options,
    _pick,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
ALA = "Alabasta"
ALA_L = f"VL:5000:{ALA}"
DP = "Donquixote Pirates"
DP_L = f"VL:5000:{DP}"
VIVI = "OP04-001"
DECK = ["V:1:5000"] * 10


def test_all_op04_red_green_ready():
    for n in [*range(1, 39), 118, 119]:
        assert ready(f"OP04-{n:03d}"), n


def _end_turn(st, seat=0):
    act(st, seat, {"type": "end_turn"})
    _drain(st)


# ---------------------------------------------------------------- leaders
def test_op04_001_vivi_leader():
    st = match(player(0, VIVI, don_active=3, don_given=3, deck=list(DECK), hand=["OP04-007"]), player(1, OPP))
    assert not can_attack(st, 0, "leader")
    play(st, 0, "OP04-007")
    c = st.player(0).characters[0].iid
    assert not can_attack(st, 0, c)
    assert _activate(st, "leader")
    _pick(st, [c])
    assert len(st.player(0).hand) == 1 and can_attack(st, 0, c)
    assert not _activate(st, "leader")


def test_op04_019_doflamingo_leader():
    st = match(player(0, "OP04-019", don_rested=3, don_given=3), player(1, OPP))
    _end_turn(st)
    assert st.player(0).don_active == 2 and st.player(0).don_rested == 1


def test_op04_020_issho_leader():
    st = match(player(0, "OP04-020", leader_don=1, don_active=1, don_given=2, characters=[ch("m", "V:5:6000", rested=True),
                                                                                          ch("b", "V:6:7000", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:3:4000")]))
    from harness import catalog

    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 2
    _end_turn(st)
    _pick(st, ["m"])
    assert not _inst(st, 0, "m").rested and _inst(st, 0, "b").rested
    st = match(player(0, "OP04-020", don_active=1, don_given=1), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3


# ---------------------------------------------------------------- red
def test_op04_002_igaram():
    st = match(player(0, ALA_L, deck=[f"V:2:2000:{ALA}"] + DECK, characters=[ch("i", "OP04-002")]), player(1, OPP))
    assert _activate(st, "i")
    _pick(st, ["leader"])
    _search_pick(st)
    p = st.player(0)
    assert p.hand == [f"V:2:2000:{ALA}"] and _inst(st, 0, "i").rested and power(st, 0, "leader") == 0
    st = match(player(0, ALA_L, deck=list(DECK), characters=[ch("i", "OP04-002")]), player(1, OPP))
    st.player(0).leader_rested = True
    assert not _activate(st, "i") or st.player(0).hand == []


def test_op04_003_usopp():
    st = match(player(0, LEADER, characters=[ch("u", "OP04-003", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:3:5000"), ch("y", "V:3:6000")]))
    from test_script_eb03_a import _ko_by_battle

    _ko_by_battle(st, "u")
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters if c.iid != "big"] == ["y"]


def test_op04_004_karoo():
    st = match(player(0, ALA_L, don_rested=3, don_given=3, characters=[ch("k", "OP04-004"), ch("a", f"V:2:2000:{ALA}"),
                                                                        ch("b", f"V:2:2000:{ALA}"), ch("n", "V:2:2000")]),
               player(1, OPP))
    assert _activate(st, "k")
    _drain(st)
    assert _inst(st, 0, "a").don_attached == 1 and _inst(st, 0, "b").don_attached == 1 and _inst(st, 0, "n").don_attached == 0
    assert _inst(st, 0, "k").don_attached == 1 and st.player(0).don_rested == 0


def test_op04_004_karoo_short_of_don():
    st = match(player(0, ALA_L, don_rested=1, don_given=1, characters=[ch("k", "OP04-004"), ch("a", f"V:2:2000:{ALA}"),
                                                                        ch("b", f"V:2:2000:{ALA}")]), player(1, OPP))
    assert _activate(st, "k")
    _to_choice(st)
    assert set(_options(st)) >= {"a", "b"}
    _pick(st, ["b"])
    assert _inst(st, 0, "b").don_attached == 1 and _inst(st, 0, "a").don_attached == 0


def test_op04_005_kung_fu_jugon():
    st = match(player(0, LEADER, characters=[ch("j", "OP04-005"), ch("k", "OP04-005")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "j")
    st = match(player(0, LEADER, characters=[ch("j", "OP04-005")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "j")


def test_op04_006_koza():
    st = match(player(0, LEADER, characters=[ch("k", "OP04-006")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "k") == 5000 and power(st, 0, "leader") == 0


def test_op04_007_vanilla():
    assert ready("OP04-007")


def test_op04_008_chaka():
    st = match(player(0, VIVI, characters=[ch("c", "OP04-008", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
    _pick(st, ["x", "x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER, characters=[ch("c", "OP04-008", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
    _drain(st)
    assert power(st, 1, "x") == 3000 and len(st.player(1).characters) == 1


def test_op04_009_duck_troops():
    st = match(player(0, LEADER, characters=[ch("d", "OP04-009")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "leader"})
    _drain(st)
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    assert power(st, 0, "leader") == 0
    _end_turn(st)
    assert "OP04-009" in st.player(0).hand and st.player(0).characters == []


def test_op04_010_chopper():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-010", "V:2:3000:Animal", "V:2:4000:Animal"]), player(1, OPP))
    play(st, 0, "OP04-010")
    _to_choice(st)
    assert _options(st) == ["hand:0:V:2:3000:Animal"]
    _pick(st, ["hand:0:V:2:3000:Animal"])
    assert [c.card_id for c in st.player(0).characters] == ["OP04-010", "V:2:3000:Animal"]


def test_op04_011_nami():
    st = match(player(0, LEADER, deck=["V:5:6000"] + DECK, characters=[ch("n", "OP04-011")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "n", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "n") == 6000 and st.player(0).deck[-1] == "V:5:6000" and st.player(0).deck[0] == "V:1:5000"
    st = match(player(0, LEADER, deck=["V:5:5000"] + DECK, characters=[ch("n", "OP04-011")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "n", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "n") == 3000 and st.player(0).deck[-1] == "V:5:5000"


def test_op04_012_cobra():
    st = match(player(0, LEADER, characters=[ch("c", "OP04-012"), ch("a", f"V:2:2000:{ALA}"), ch("n", "V:2:2000")]), player(1, OPP))
    assert power(st, 0, "a") == 3000 and power(st, 0, "n") == 2000 and power(st, 0, "c") == 0
    st.turn_seat = 1
    assert power(st, 0, "a") == 2000


def test_op04_013_pell():
    st = match(player(0, LEADER, characters=[ch("p", "OP04-013", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "p", "target_iid": "leader"})
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op04_014_luffy_banish():
    st = match(player(0, LEADER, characters=[ch("l", "OP04-014")]), player(1, OPP))
    assert "banish" in keywords(st, 0, "l")


def test_op04_015_zoro():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP04-015"]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP04-015")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_op04_016_bad_manners_kick():
    st = match(player(0, LEADER, hand=["OP04-016", "V:1:1000"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-016")
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 0, "leader") == 8000 and st.player(0).hand == []
    st = match(player(0, LEADER, hand=["OP04-016"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-016")
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_op04_016_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-016")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 2000 + 1000  # attacking Leader has 1 DON!!


def test_op04_017_happiness_punch():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-017"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-017")
    _pick(st, ["leader", "leader"])
    assert power(st, 1, "leader") == 2000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-017"]), player(1, OPP), turn_seat=1)
    st.player(0).leader_rested = True
    _counter(st, "OP04-017")
    _pick(st, ["leader", "leader"])
    assert power(st, 1, "leader") == 3000


def test_op04_018_enchanting_vertigo():
    st = match(player(0, ALA_L, don_active=3, don_given=3, hand=["OP04-018"]),
               player(1, OPP, characters=[ch("x", "V:3:4000"), ch("y", "V:3:4000")]))
    play(st, 0, "OP04-018")
    _pick(st, ["x", "x", "y"])
    assert power(st, 1, "x") == 2000 and power(st, 1, "y") == 2000
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-018"]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP04-018")
    _drain(st)
    assert power(st, 1, "x") == 4000


def test_op04_018_trigger():
    st = match(player(0, ALA_L), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    take_trigger(st, 0, "OP04-018")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_op04_118_vivi_rush_aura():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP04-015", "OP04-007"], characters=[ch("v", "OP04-118")]),
               player(1, OPP))
    play(st, 0, "OP04-015")
    _drain(st)
    zoro = next(c.iid for c in st.player(0).characters if c.card_id == "OP04-015")
    assert can_attack(st, 0, zoro)
    st.player(0).don_active = 1
    play(st, 0, "OP04-007")
    sanji = next(c.iid for c in st.player(0).characters if c.card_id == "OP04-007")
    assert not can_attack(st, 0, sanji)
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-118"], characters=[]), player(1, OPP))
    st.player(0).don_active = 7
    play(st, 0, "OP04-118")
    assert not can_attack(st, 0, st.player(0).characters[0].iid)


# ---------------------------------------------------------------- green
def test_op04_021_viola():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("v", "OP04-021")]),
               player(1, OPP, don_active=3, don_given=3, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    _drain(st)
    assert st.player(1).don_rested == 1 and st.player(0).don_rested == 2


def test_op04_022_eric():
    st = match(player(0, LEADER, characters=[ch("e", "OP04-022")]), player(1, OPP, characters=[ch("x", "V:1:2000"), ch("y", "V:2:2000")]))
    assert _activate(st, "e")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested and _inst(st, 0, "e").rested


def test_op04_023_vanilla():
    assert ready("OP04-023")


def test_op04_024_sugar_on_play():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-024"]),
               player(1, OPP, characters=[ch("x", "V:4:5000"), ch("y", "V:5:5000")]))
    play(st, 0, "OP04-024")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_op04_024_sugar_watch():
    st = match(player(0, DP_L, characters=[ch("s", "OP04-024", rested=True)]),
               player(1, OPP, don_active=4, don_given=4, hand=["V:1:1000", "V:2:2000"], characters=[ch("x", "V:4:5000")]), turn_seat=1)
    play(st, 1, "V:1:1000")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and _inst(st, 0, "s").rested
    play(st, 1, "V:2:2000")
    _drain(st)
    assert not any(c.rested for c in st.player(1).characters if c.card_id == "V:2:2000")
    st = match(player(0, LEADER, characters=[ch("s", "OP04-024")]),
               player(1, OPP, don_active=1, don_given=1, hand=["V:1:1000"], characters=[ch("x", "V:4:5000")]), turn_seat=1)
    play(st, 1, "V:1:1000")
    _drain(st)
    assert not _inst(st, 1, "x").rested and not _inst(st, 0, "s").rested


def test_op04_025_giolla():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("g", "OP04-025")]),
               player(1, OPP, characters=[ch("x", "V:4:9000"), ch("y", "V:3:4000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    _pick(st, ["y"])
    assert _inst(st, 1, "y").rested


def test_op04_026_senor_pink():
    st = match(player(0, DP_L, don_active=1, don_rested=1, don_given=2, characters=[ch("s", "OP04-026")]),
               player(1, OPP, characters=[ch("y", "V:3:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _pick(st, ["y"])
    assert _inst(st, 1, "y").rested and st.player(0).don_rested == 2
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    _end_turn(st)
    assert st.player(0).don_rested == 1


def test_op04_026_needs_dp_leader():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("s", "OP04-026")]),
               player(1, OPP, characters=[ch("y", "V:3:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert not _inst(st, 1, "y").rested


def test_op04_027_daddy_masterson():
    st = match(player(0, LEADER, characters=[ch("d", "OP04-027", don_attached=1, rested=True)]), player(1, OPP))
    _end_turn(st)
    assert not st.player(0).characters[0].rested
    st = match(player(0, LEADER, characters=[ch("d", "OP04-027", rested=True)]), player(1, OPP))
    _end_turn(st)
    assert st.player(0).characters[0].rested


def test_op04_028_diamante():
    st = match(player(0, LEADER, don_active=2, don_given=3, characters=[ch("d", "OP04-028", don_attached=1, rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "d")
    _end_turn(st)
    assert not st.player(0).characters[0].rested
    st = match(player(0, LEADER, don_active=1, don_given=2, characters=[ch("d", "OP04-028", don_attached=1, rested=True)]), player(1, OPP))
    _end_turn(st)
    assert st.player(0).characters[0].rested


def test_op04_029_dellinger():
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("d", "OP04-029")]), player(1, OPP))
    _end_turn(st)
    assert st.player(0).don_active == 1


def test_op04_030_trebol():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP04-030"]),
               player(1, OPP, characters=[ch("x", "V:5:6000", rested=True), ch("y", "V:5:6000")]))
    play(st, 0, "OP04-030")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("t", "OP04-030")]),
               player(1, OPP, characters=[ch("x", "V:4:9000"), ch("y", "V:4:4000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    _pick(st, ["y"])
    assert _inst(st, 1, "y").rested


def test_op04_031_doflamingo():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP04-031"]),
               player(1, OPP, characters=[ch("x", "V:3:4000", rested=True), ch("y", "V:3:4000", rested=True), ch("z", "V:3:4000")]))
    st.player(1).leader_rested = True
    play(st, 0, "OP04-031")
    _to_choice(st)
    assert set(_options(st)) == {"leader", "x", "y"}
    _pick(st, ["leader", "x", "y"])
    _end_turn(st)
    foe = st.player(1)
    assert foe.leader_rested and _inst(st, 1, "x").rested and _inst(st, 1, "y").rested


def test_op04_032_baby_5():
    st = match(player(0, LEADER, don_rested=3, don_given=3, characters=[ch("b", "OP04-032")]), player(1, OPP))
    _end_turn(st)
    assert st.player(0).don_active == 2 and st.player(0).characters == [] and "OP04-032" in st.player(0).trash


def test_op04_033_machvise():
    st = match(player(0, DP_L, don_active=4, don_rested=1, don_given=5, hand=["OP04-033"]),
               player(1, OPP, characters=[ch("y", "V:5:4000")]))
    play(st, 0, "OP04-033")
    _pick(st, ["y"])
    assert _inst(st, 1, "y").rested and st.player(0).don_rested == 5
    _end_turn(st)
    assert st.player(0).don_rested == 4
    st = match(player(0, LEADER, don_active=4, don_rested=1, don_given=5, hand=["OP04-033"]),
               player(1, OPP, characters=[ch("y", "V:5:4000")]))
    play(st, 0, "OP04-033")
    _drain(st)
    assert not _inst(st, 1, "y").rested
    _end_turn(st)
    assert st.player(0).don_rested == 5


def test_op04_034_lao_g():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("l", "OP04-034")]),
               player(1, OPP, characters=[ch("x", "V:3:4000", rested=True)]))
    _end_turn(st)
    assert st.player(1).characters == []
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("l", "OP04-034")]),
               player(1, OPP, characters=[ch("x", "V:3:4000", rested=True)]))
    _end_turn(st)
    assert len(st.player(1).characters) == 1


def test_op04_035_spiderweb():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-035"], characters=[ch("c", "V:2:2000", rested=True)]),
               player(1, OPP), turn_seat=1)
    _counter(st, "OP04-035")
    _pick(st, ["leader", "c"])
    assert power(st, 0, "leader") == 9000 and not _inst(st, 0, "c").rested


def test_op04_035_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-035")
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_op04_036_donquixote_family():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-036"], deck=[f"V:2:2000:{DP}"] + DECK), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-036")
    _to_choice(st)
    _search_pick(st)
    assert st.player(0).hand == [f"V:2:2000:{DP}"]


def test_op04_036_trigger():
    st = match(player(0, LEADER, deck=[f"V:2:2000:{DP}"] + DECK), player(1, OPP))
    take_trigger(st, 0, "OP04-036")
    _to_choice(st)
    _search_pick(st)
    assert f"V:2:2000:{DP}" in st.player(0).hand


def test_op04_037_flapping_thread():
    st = match(player(0, DP_L, don_active=2, don_given=2, hand=["OP04-037"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-037")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-037"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-037")
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_op04_037_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    take_trigger(st, 0, "OP04-037")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op04_038_weak_do_not_choose():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP04-038"]), player(1, OPP, characters=[ch("x", "V:6:7000")]))
    play(st, 0, "OP04-038")
    _pick(st, ["x", "x"])
    assert st.player(1).characters == []


def test_op04_038_trigger():
    st = match(player(0, LEADER, don_rested=6, don_given=6), player(1, OPP))
    take_trigger(st, 0, "OP04-038")
    _drain(st)
    assert st.player(0).don_active == 5


def test_op04_119_rosinante():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP04-119", "V:5:6000"]), player(1, OPP))
    play(st, 0, "OP04-119")
    _pick(st, ["hand:0:V:5:6000"])
    p = st.player(0)
    ros = next(c for c in p.characters if c.card_id == "OP04-119")
    assert ros.rested and [c.card_id for c in p.characters] == ["OP04-119", "V:5:6000"]


def test_op04_119_protection():
    st = match(player(0, LEADER, characters=[ch("r", "OP04-119", rested=True), ch("a", "V:5:6000"), ch("b", "V:5:6000", rested=True)]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["hand:0:OP15-100", "a"])
    _drain(st)
    assert any(c.iid == "a" for c in st.player(0).characters)
    play(st, 1, "OP15-100")
    _pick(st, ["hand:0:OP15-100", "b"])
    _drain(st)
    assert not any(c.iid == "b" for c in st.player(0).characters)


def test_op04_119_needs_rested():
    st = match(player(0, LEADER, characters=[ch("r", "OP04-119"), ch("a", "V:5:6000")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["hand:0:OP15-100", "a"])
    _drain(st)
    assert not any(c.iid == "a" for c in st.player(0).characters)


def test_op04_118_non_red_no_rush():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP04-023"], characters=[ch("v", "OP04-118")]), player(1, OPP))
    play(st, 0, "OP04-023")
    assert not can_attack(st, 0, next(c.iid for c in st.player(0).characters if c.card_id == "OP04-023"))


def test_attack_helper_used():
    assert callable(attack_unblocked)
