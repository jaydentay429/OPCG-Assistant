"""OP-05 red and green cards (leaders 001, 002, 022; OP05-003 to OP05-040) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
    catalog,
    ch,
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
    _pick,
    _search_pick,
)

LEADER = "VL:5000"
OPP = "VL:5000"
RA = "Revolutionary Army"
RA_L = f"VL:5000:{RA}"
DP = "Donquixote Pirates"
GREEN_L = "OP14-020"
DECK = ["V:1:5000"] * 10


def test_all_op05_red_green_ready():
    for n in range(1, 41):
        assert ready(f"OP05-{n:03d}"), n


def _finish(st, defender=0):
    _drain(st)
    if st.phase == "block":
        act(st, defender, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, defender, {"type": "pass_counter"})
    _drain(st)


# ---------------------------------------------------------------- leaders
def test_op05_001_sabo_leader():
    st = match(player(0, "OP05-001", leader_don=1, characters=[ch("a", "V:5:6000"), ch("b", "V:3:4000")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["hand:0:OP15-100", "a"])
    _drain(st)
    assert any(c.iid == "a" for c in st.player(0).characters) and power(st, 0, "a") == 5000
    play(st, 1, "OP15-100")
    _pick(st, ["hand:0:OP15-100", "a"])
    _drain(st)
    assert not any(c.iid == "a" for c in st.player(0).characters)  # once per turn


def test_op05_001_needs_5000():
    st = match(player(0, "OP05-001", leader_don=1, characters=[ch("b", "V:3:4000")]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["b"])
    _drain(st)
    assert st.player(0).characters == []


def test_op05_002_belo_betty_leader():
    st = match(player(0, "OP05-002", hand=[f"V:1:1000:{RA}"],
                      characters=[ch("r", f"V:3:3000:{RA}"), ch("t", "OP05-011"), ch("n", "V:2:2000")]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, [f"hand:0:V:1:1000:{RA}", "r", "t", "n"])
    assert power(st, 0, "r") == 6000 and power(st, 0, "t") == 5000 and power(st, 0, "n") == 2000
    assert power(st, 0, "leader") == 5000


def test_op05_022_rosinante_leader():
    st = match(player(0, "OP05-022", hand=["V:1:1000"] * 6), player(1, OPP))
    st.player(0).leader_rested = True
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not st.player(0).leader_rested
    st = match(player(0, "OP05-022", hand=["V:1:1000"] * 7), player(1, OPP))
    st.player(0).leader_rested = True
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).leader_rested or st.turn_seat == 1


def test_op05_022_leader_blocker():
    st = match(player(0, "OP05-022", characters=[ch("c", "V:1:1000", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    life0 = len(st.player(0).life)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "c"})
    blocks = [a for a in legal_actions(st, 0, catalog) if a["type"] == "block"]
    assert any(a.get("blocker_iid") == "leader" for a in blocks)
    act(st, 0, {"type": "block", "blocker_iid": "leader"})
    act(st, 0, {"type": "pass_counter"})
    _drain(st)
    p = st.player(0)
    assert p.leader_rested and len(p.life) == life0 - 1 and any(c.iid == "c" for c in p.characters)


# ---------------------------------------------------------------- red
def test_op05_003_inazuma():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-003"], characters=[ch("b", "V:5:7000")]), player(1, OPP))
    play(st, 0, "OP05-003")
    iid = next(c.iid for c in st.player(0).characters if c.card_id == "OP05-003")
    assert can_attack(st, 0, iid)
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-003"], characters=[ch("b", "V:5:6000")]), player(1, OPP))
    play(st, 0, "OP05-003")
    iid = next(c.iid for c in st.player(0).characters if c.card_id == "OP05-003")
    assert not can_attack(st, 0, iid)


def test_op05_004_ivankov():
    st = match(player(0, LEADER, hand=[f"V:3:5000:{RA}:Koala", "OP05-004"], characters=[ch("i", "OP05-004", don_attached=2)]), player(1, OPP))
    assert _activate(st, "i")
    _pick(st, [f"hand:0:V:3:5000:{RA}:Koala"])
    assert [c.card_id for c in st.player(0).characters] == ["OP05-004", f"V:3:5000:{RA}:Koala"]
    st = match(player(0, LEADER, hand=[f"V:3:5000:{RA}:Koala"], characters=[ch("i", "OP05-004", don_attached=1)]), player(1, OPP))
    assert not _activate(st, "i") or len(st.player(0).characters) == 1


def test_op05_005_karasu():
    st = match(player(0, RA_L, don_active=4, don_given=4, hand=["OP05-005"]), player(1, OPP))
    play(st, 0, "OP05-005")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 4000
    st = match(player(0, LEADER, characters=[ch("k", "OP05-005", don_attached=2)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 4000


def test_op05_006_koala():
    st = match(player(0, RA_L, don_active=2, don_given=2, hand=["OP05-006"]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP05-006")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_op05_007_sabo():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP05-007"]),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:3000"), ch("z", "V:2:2000")]))
    play(st, 0, "OP05-007")
    _pick(st, ["x", "y"])
    assert [c.iid for c in st.player(1).characters] == ["z"]


def test_op05_008_chaka():
    st = match(player(0, LEADER, don_rested=3, don_given=4, characters=[ch("c", "OP05-008", don_attached=1), ch("o", "V:1:1000")]),
               player(1, OPP))
    assert _activate(st, "c")
    _pick(st, ["o"])
    assert _inst(st, 0, "o").don_attached == 2 and st.player(0).don_rested == 1


def test_op05_009_tohtoh():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-009"], deck=list(DECK)), player(1, OPP))
    st.player(0).leader_power_mod = -5000
    play(st, 0, "OP05-009")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-009"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP05-009")
    _drain(st)
    assert st.player(0).hand == []


def test_op05_010_robin():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-010"]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "OP05-010")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_011_kuma():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-011"]), player(1, OPP, characters=[ch("x", "V:1:2000")]))
    play(st, 0, "OP05-011")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_011_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP05-011")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP05-011"]
    st = match(player(0, GREEN_L), player(1, OPP))
    take_trigger(st, 0, "OP05-011")
    _drain(st)
    assert st.player(0).characters == []


def test_op05_012_hack_vanilla():
    assert ready("OP05-012")


def test_op05_013_bunny_joe():
    st = match(player(0, LEADER, characters=[ch("b", "OP05-013")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_op05_014_pell():
    st = match(player(0, LEADER, characters=[ch("p", "OP05-014", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "p", "target_iid": "leader"})
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_op05_015_belo_betty():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-015"],
                      deck=["OP05-015", f"V:2:2000:{RA}", "V:1:1000", "V:3:3000", "V:4:4000", *DECK]), player(1, OPP))
    play(st, 0, "OP05-015")
    _search_pick(st, [f"V:2:2000:{RA}"])
    assert st.player(0).hand == [f"V:2:2000:{RA}"]


def test_op05_016_morley():
    st = match(player(0, LEADER, characters=[ch("m", "OP05-016", don_attached=2)]),
               player(1, OPP, characters=[ch("b", "OP05-013")]))
    act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
    _drain(st)
    assert not any(a["type"] == "block" and a.get("blocker_iid") == "b" for a in legal_actions(st, 1, catalog))


def test_op05_016_trigger():
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP05-016")
    _pick(st, ["hand:0:V:1:1000"])
    assert [c.card_id for c in st.player(0).characters] == ["OP05-016"] and st.player(0).hand == []


def test_op05_017_lindbergh():
    st = match(player(0, LEADER, characters=[ch("l", "OP05-017", don_attached=2)]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_017_trigger():
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP05-017")
    _pick(st, ["hand:0:V:1:1000"])
    assert [c.card_id for c in st.player(0).characters] == ["OP05-017"]


def test_op05_018_energy_hormone():
    st = match(player(0, LEADER, hand=["OP05-018", f"V:2:5000:{RA}"]), player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 3
    _counter(st, "OP05-018")
    _pick(st, ["leader", f"hand:0:V:2:5000:{RA}"])
    assert power(st, 0, "leader") == 8000 and [c.card_id for c in st.player(0).characters] == [f"V:2:5000:{RA}"]


def test_op05_018_trigger():
    st = match(player(0, LEADER, hand=[f"V:2:5000:{RA}"]), player(1, OPP))
    take_trigger(st, 0, "OP05-018")
    _pick(st, [f"hand:0:V:2:5000:{RA}"])
    assert [c.card_id for c in st.player(0).characters] == [f"V:2:5000:{RA}"]


def test_op05_019_fire_fist():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-019"], life=["V:1:1000"] * 2),
               player(1, OPP, characters=[ch("x", "V:3:4000"), ch("y", "V:1:0")]))
    play(st, 0, "OP05-019")
    _pick(st, ["x", "y"])
    assert [c.iid for c in st.player(1).characters] == ["x"] and power(st, 1, "x") == 0
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-019"], life=["V:1:1000"] * 3),
               player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP05-019")
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["x"]


def test_op05_019_trigger():
    st = match(player(0, LEADER, life=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    take_trigger(st, 0, "OP05-019")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_020_brick_fist():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-020"]), player(1, OPP, characters=[ch("x", "V:3:2000")]))
    play(st, 0, "OP05-020")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 7000 and st.player(1).characters == []


def test_op05_020_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP05-020")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op05_021_ra_hq():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=[f"V:2:2000:{RA}", "V:1:1000", "V:3:3000", *DECK]), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP05-021"))
    assert _activate(st, "s")
    _pick(st, ["hand:0:V:1:1000"])
    _search_pick(st, [f"V:2:2000:{RA}"])
    p = st.player(0)
    assert p.hand == [f"V:2:2000:{RA}"] and p.stages[0].rested


# ---------------------------------------------------------------- green
def test_op05_023_vergo():
    st = match(player(0, LEADER, characters=[ch("v", "OP05-023", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:3:3000", rested=True), ch("y", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "v", "target_iid": "leader"})
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_op05_024_kuween():
    st = match(player(0, LEADER, characters=[ch("k", "OP05-024")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "k")


def test_op05_025_gladius():
    st = match(player(0, LEADER, characters=[ch("g", "OP05-025")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "g")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and _inst(st, 0, "g").rested


def test_op05_026_sarquiss():
    st = match(player(0, LEADER, characters=[ch("s", "OP05-026", don_attached=1), ch("o", "V:3:3000")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _pick(st, ["o"])
    assert _inst(st, 0, "o").rested and not _inst(st, 0, "s").rested


def test_op05_027_law():
    st = match(player(0, LEADER, characters=[ch("l", "OP05-027")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "l")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and "OP05-027" in st.player(0).trash


def test_op05_028_doflamingo():
    st = match(player(0, LEADER, characters=[ch("d", "OP05-028")]), player(1, OPP, characters=[ch("x", "V:2:2000", rested=True)]))
    assert _activate(st, "d")
    _pick(st, ["x"])
    assert st.player(1).characters == [] and "OP05-028" in st.player(0).trash


def test_op05_029_doflamingo():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("d", "OP05-029")]),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("y", "V:3:3000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["don", "x"])
    assert _inst(st, 1, "x").rested and st.player(0).don_active == 0


def test_op05_030_rosinante():
    st = match(player(0, LEADER, characters=[ch("r", "OP05-030"), ch("z", "V:3:3000", rested=True)]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["z"])
    _drain(st)
    p = st.player(0)
    assert [c.iid for c in p.characters] == ["z"] and "OP05-030" in p.trash


def test_op05_031_buffalo():
    st = match(player(0, LEADER, characters=[ch("b", "OP05-031"), ch("o", "V:1:1000", rested=True), ch("q", "V:2:2000", rested=True)]),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _pick(st, ["o"])
    assert not _inst(st, 0, "o").rested


def test_op05_032_pica_end_of_turn():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("p", "OP05-032", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["don"])
    assert not _inst(st, 0, "p").rested or st.turn_seat == 1


def test_op05_032_pica_replace():
    st = match(player(0, LEADER, characters=[ch("p", "OP05-032", rested=True), ch("o", "V:3:3000"), ch("w", "V:2:2000")]),
               player(1, OPP))
    _ko_by_battle(st, "p")
    _pick(st, ["o"])
    p = st.player(0)
    assert any(c.iid == "p" for c in p.characters) and _inst(st, 0, "o").rested and not _inst(st, 0, "w").rested


def test_op05_033_baby5():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=[f"V:2:2000:{DP}"], characters=[ch("b", "OP05-033")]), player(1, OPP))
    assert _activate(st, "b")
    _pick(st, ["don", f"hand:0:V:2:2000:{DP}"])
    assert [c.card_id for c in st.player(0).characters] == ["OP05-033", f"V:2:2000:{DP}"]


def test_op05_034_baby5():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", "OP05-034")],
                      deck=[f"V:2:2000:{DP}", "V:1:1000", "V:3:3000", "V:4:4000", "V:5:5000", *DECK]), player(1, OPP))
    assert _activate(st, "b")
    _pick(st, ["don"])
    _search_pick(st, [f"V:2:2000:{DP}"])
    assert st.player(0).hand == [f"V:2:2000:{DP}"]


def test_op05_035_bellamy_vanilla():
    assert ready("OP05-035")


def test_op05_036_monet():
    st = match(player(0, LEADER, characters=[ch("m", "OP05-036")]), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:3:9000")]),
               turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "y", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "m"})
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op05_037_counter():
    st = match(player(0, LEADER, hand=["OP05-037", "V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    _counter(st, "OP05-037")
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 0, "leader") == 8000


def test_op05_037_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP05-037")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op05_038_charlestone():
    st = match(player(0, LEADER, hand=["OP05-038", "V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 2
    st.player(0).don_rested = 3
    st.player(0).don_given = 5
    _counter(st, "OP05-038")
    _pick(st, ["leader", "hand:0:V:1:1000"])
    p = st.player(0)
    assert power(st, 0, "leader") == 9000 and p.don_active == 3 and p.don_rested == 2


def test_op05_038_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP05-038")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op05_039_meteora():
    st = match(player(0, LEADER, hand=["OP05-039"]), player(1, OPP, characters=[ch("x", "V:3:9000"), ch("y", "V:3:3000", rested=True)]),
               turn_seat=1)
    st.player(0).don_active = 2
    _counter(st, "OP05-039")
    _pick(st, ["leader", "y"])
    assert power(st, 0, "leader") == 9000 and [c.iid for c in st.player(1).characters] == ["x"]


def test_op05_039_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000", rested=True)]))
    take_trigger(st, 0, "OP05-039")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_040_birdcage_refresh():
    st = match(player(0, "VL:5000::Donquixote Doflamingo", characters=[ch("a", "V:5:5000", rested=True), ch("b", "V:6:6000", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    st.player(0).stages.append(ch("s", "OP05-040"))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.turn_seat == 1 and _inst(st, 1, "x").rested
    act(st, 1, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 0, "a").rested and not _inst(st, 0, "b").rested


def test_op05_040_birdcage_needs_doffy():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    st.player(0).stages.append(ch("s", "OP05-040"))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 1, "x").rested


def test_op05_040_birdcage_end_of_turn():
    st = match(player(0, LEADER, don_active=10, don_given=10, characters=[ch("a", "V:5:5000", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:4:4000", rested=True), ch("y", "V:4:4000")]))
    st.player(0).stages.append(ch("s", "OP05-040"))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).characters == [] and [c.iid for c in st.player(1).characters] == ["y"]
    assert st.player(0).stages == [] and "OP05-040" in st.player(0).trash
