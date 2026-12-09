"""OP-03 red and green cards (leaders 001, 021, 022; OP03-002 to OP03-039) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    ch,
    choose,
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
    _ko_by_battle,
    _options,
    _pick,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
WB = "Whitebeard Pirates"
WB_L = f"VL:5000:{WB}"
EB = "East Blue"
EB_L = f"VL:5000:{EB}"
ACE = "OP03-001"
KURO = "OP03-021"
DECK = ["V:1:5000"] * 10


def test_all_op03_red_green_ready():
    for n in range(1, 40):
        assert ready(f"OP03-{n:03d}"), n


def _end_turn(st, seat=0):
    act(st, seat, {"type": "end_turn"})
    _drain(st)


# ---------------------------------------------------------------- leaders
def test_op03_001_ace_attacks():
    st = match(player(0, ACE, hand=["OP03-016", "OP03-020", "V:1:1000"]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _to_choice(st)
    _pick(st, ["OP03-016", "OP03-020"])
    assert power(st, 0, "leader") == 7000 and st.player(0).hand == ["V:1:1000"]


def test_op03_001_ace_is_attacked():
    st = match(player(0, ACE, hand=["OP03-019"]), player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _to_choice(st)
    _pick(st, ["OP03-019"])
    assert power(st, 0, "leader") == 6000


def test_op03_021_kuro_leader():
    st = match(player(0, KURO, leader_rested=True, don_active=3, characters=[ch("a", f"V:2:2000:{EB}"), ch("b", f"V:2:2000:{EB}")]),
               player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:6:7000")]))
    assert _activate(st, "leader")
    _pick(st, ["a", "b", "x"])
    p = st.player(0)
    assert not p.leader_rested and _inst(st, 0, "a").rested and _inst(st, 0, "b").rested
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested and p.don_active == 0


def test_op03_022_arlong_leader():
    st = match(player(0, "OP03-022", leader_don=2, don_active=1, hand=["OP03-029", "OP03-025"]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _to_choice(st)
    _pick(st, ["don", "OP03-029"])
    assert [c.card_id for c in st.player(0).characters] == ["OP03-029"]


# ---------------------------------------------------------------- red
def test_op03_002_adio():
    st = match(player(0, LEADER, characters=[ch("a", "OP03-002", don_attached=1)]),
               player(1, OPP, characters=[ch("b", "OP03-010"), ch("c", "OP03-031")]))
    st.player(1).characters[1].card_id = "OP03-045"
    act(st, 0, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    _drain(st)
    from harness import catalog, legal_actions

    blocks = {a.get("blocker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "block"}
    assert "b" not in blocks and "c" in blocks


def test_op03_003_izo():
    deck = [f"V:2:2000:{WB} Allies", "OP03-003", f"V:3:3000:{WB}"] + DECK
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "OP03-003")
    from test_script_eb03_a import _search_options

    assert _search_options(st) == [f"V:2:2000:{WB} Allies", f"V:3:3000:{WB}"]
    _search_pick(st, [f"V:2:2000:{WB} Allies"])
    assert st.player(0).hand == [f"V:2:2000:{WB} Allies"]


def test_op03_004_curiel():
    st = match(player(0, LEADER, don_active=4, hand=["OP03-004"]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    play(st, 0, "OP03-004")
    c = st.player(0).characters[0].iid
    assert not can_attack(st, 0, c)
    act(st, 0, {"type": "attach_don", "target_iid": c})
    from harness import catalog, legal_actions

    targets = {a["target_iid"] for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a["attacker_iid"] == c}
    assert targets == {"x"}
    st.player(0).characters[0].summoning_sick = False  # a later turn
    targets = {a["target_iid"] for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a["attacker_iid"] == c}
    assert targets == {"x", "leader"}


def test_op03_005_thatch():
    st = match(player(0, LEADER, characters=[ch("t", "OP03-005")]), player(1, OPP))
    assert _activate(st, "t")
    _drain(st)
    assert power(st, 0, "t") == 4000 and not _activate(st, "t")
    _end_turn(st)
    assert "OP03-005" in st.player(0).trash and not st.player(0).characters


def test_op03_005_thatch_returned_to_hand():
    st = match(player(0, LEADER, characters=[ch("t", "OP03-005")]), player(1, OPP))
    assert _activate(st, "t")
    _drain(st)
    st.player(0).characters = []
    st.player(0).hand.append("OP03-005")
    _end_turn(st)
    assert "OP03-005" in st.player(0).hand and "OP03-005" not in st.player(0).trash


def test_op03_006_vanilla():
    assert ready("OP03-006") and ready("OP03-007")


def test_op03_007_vanilla():
    assert ready("OP03-007")


def _battle(st, attacker_cid, target):
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", attacker_cid))
    attack_unblocked(st, 1, "big", target)


def test_op03_008_buggy():
    st = match(player(0, LEADER, characters=[ch("b", "OP03-008", rested=True)]), player(1, OPP))
    _battle(st, "OP03-006", "b")  # <Slash>
    assert [c.iid for c in st.player(0).characters] == ["b"]
    st = match(player(0, LEADER, characters=[ch("b", "OP03-008", rested=True)]), player(1, OPP))
    _battle(st, "OP03-007", "b")  # <Strike>
    assert not st.player(0).characters
    st = match(player(0, "OP03-001", don_active=1, deck=["OP03-019", "V:1:1000", "OP03-016"] + DECK), player(1, OPP))
    play(st, 0, "OP03-008")
    _search_pick(st, ["OP03-016"])
    assert st.player(0).hand == ["OP03-016"]


def test_op03_009_haruta():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("h", "OP03-009"), ch("x", "V:1:1000")]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["x"])
    assert _inst(st, 0, "x").don_attached == 1 and st.player(0).don_rested == 0
    assert not _activate(st, "h")


def test_op03_010_blocker():
    st = match(player(0, LEADER, characters=[ch("f", "OP03-010")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "f")


def test_op03_011_blamenco():
    st = match(player(0, LEADER, characters=[ch("b", "OP03-011", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_op03_012_teach():
    st = match(player(0, "OP03-001", deck=list(DECK), characters=[ch("t", "OP03-012"), ch("m", "OP03-013"), ch("s", "OP03-005")]),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "t", "target_iid": "leader"})
    _to_choice(st)
    assert "s" not in _options(st)
    _pick(st, ["m"])
    p = st.player(0)
    assert "OP03-013" in p.trash and len(p.hand) == 1 and power(st, 0, "t") == 7000


def test_op03_013_marco():
    st = match(player(0, LEADER, don_active=5, hand=["OP03-013"]), player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:3:4000")]))
    play(st, 0, "OP03-013")
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER, hand=["OP03-019"], characters=[ch("m", "OP03-013", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "m")
    _pick(st, ["OP03-019"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP03-013"] and p.characters[0].rested and "OP03-019" in p.trash


def test_op03_014_garp():
    st = match(player(0, "OP03-001", hand=["OP03-005", "OP03-010"], characters=[ch("g", "OP03-014")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "g", "target_iid": "leader"})
    _pick(st, ["OP03-005"])
    assert "OP03-005" in [c.card_id for c in st.player(0).characters]


def test_op03_015_lim():
    st = match(player(0, LEADER, characters=[ch("l", "OP03-015", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "l")
    _ko_by_battle(st, "l")
    _pick(st, ["big"])
    assert power(st, 1, "big") == 18000


def test_op03_016_flame_emperor():
    st = match(player(0, ACE, don_active=7, hand=["OP03-016"]), player(1, OPP, characters=[ch("x", "V:5:8000")]))
    play(st, 0, "OP03-016")
    _pick(st, ["x"])
    assert not st.player(1).characters and power(st, 0, "leader") == 8000
    from battle.effects import live_keywords  # noqa: F401
    st = match(player(0, LEADER, don_active=7, hand=["OP03-016"]), player(1, OPP, characters=[ch("x", "V:5:8000")]))
    play(st, 0, "OP03-016")
    _drain(st)
    assert st.player(1).characters and power(st, 0, "leader") == 5000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "OP03-016")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op03_016_double_attack_when_declined():
    st = match(player(0, ACE, don_active=7, hand=["OP03-016"]), player(1, OPP, characters=[ch("x", "V:5:8000")]))
    play(st, 0, "OP03-016")
    _pick(st, [])
    if st.pending_choice is not None:
        choose(st, 0, None)
    _drain(st)
    assert power(st, 0, "leader") == 8000
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    assert len(st.player(1).life) == 2


def test_op03_017_cross_fire():
    st = match(player(0, WB_L, don_active=2, hand=["OP03-017"]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-017")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 1000
    st = match(player(0, f"VL:5000:{WB} Allies", don_active=2, hand=["OP03-017"]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-017")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 1000
    st = match(player(0, LEADER, don_active=2, hand=["OP03-017"]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-017")
    _drain(st)
    assert power(st, 1, "x") == 5000


def test_op03_018_fire_fist():
    st = match(player(0, LEADER, don_active=3, hand=["OP03-018", "OP03-019"]),
               player(1, OPP, characters=[ch("x", "V:3:5000"), ch("y", "V:3:4000")]))
    play(st, 0, "OP03-018")
    _pick(st, ["OP03-019", "x", "y"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    take_trigger(st, 0, "OP03-018")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op03_019_fiery_doll():
    st = match(player(0, LEADER, don_active=2, hand=["OP03-019"]), player(1, OPP))
    play(st, 0, "OP03-019")
    _drain(st)
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-019")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") <= 0


def test_op03_020_striker():
    st = match(player(0, ACE, don_active=2, deck=["V:1:1000", "OP03-019"] + DECK), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP03-020"))
    assert _activate(st, "s")
    _search_pick(st, ["OP03-019"])
    assert st.player(0).hand == ["OP03-019"] and st.player(0).stages[0].rested


# ---------------------------------------------------------------- green
def test_op03_023_vanilla():
    assert ready("OP03-023")


def test_op03_024_gin():
    st = match(player(0, EB_L, don_active=4, hand=["OP03-024"]),
               player(1, OPP, characters=[ch("x", "V:4:5000"), ch("y", "V:3:5000"), ch("z", "V:5:5000")]))
    play(st, 0, "OP03-024")
    _pick(st, ["x", "y"])
    assert _inst(st, 1, "x").rested and _inst(st, 1, "y").rested and not _inst(st, 1, "z").rested


def test_op03_025_krieg():
    st = match(player(0, LEADER, don_active=6, hand=["OP03-025", "V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:4:5000", rested=True), ch("y", "V:3:5000", rested=True), ch("z", "V:3:5000")]))
    play(st, 0, "OP03-025")
    _pick(st, ["V:1:1000", "x", "y"])
    assert [c.iid for c in st.player(1).characters] == ["z"]
    st = match(player(0, LEADER, characters=[ch("k", "OP03-025", don_attached=1)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "k")


def test_op03_026_kuroobi():
    st = match(player(0, EB_L, don_active=4, hand=["OP03-026"]), player(1, OPP, characters=[ch("x", "V:9:5000")]))
    play(st, 0, "OP03-026")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-026")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-026"]


def test_op03_027_sham():
    st = match(player(0, EB_L, don_active=3, hand=["OP03-027", "OP03-034"]), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    play(st, 0, "OP03-027")
    _pick(st, ["x", "OP03-034"])
    assert "V:2:5000" in st.player(1).trash and "OP03-034" in [c.card_id for c in st.player(0).characters]
    st = match(player(0, EB_L, don_active=3, hand=["OP03-027", "OP03-034"], characters=[ch("b", "OP03-034")]), player(1, OPP))
    play(st, 0, "OP03-027")
    _drain(st)
    assert st.player(0).hand == ["OP03-034"]
    st = match(player(0, LEADER, don_active=3, hand=["OP03-027", "OP03-034"]), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    play(st, 0, "OP03-027")
    _drain(st)
    assert not _inst(st, 1, "x").rested and st.player(0).hand == ["OP03-034"]


def test_op03_028_jango():
    st = match(player(0, KURO, leader_rested=True, don_active=5, hand=["OP03-028"]), player(1, OPP))
    play(st, 0, "OP03-028")
    _pick(st, ["opt:0", "leader"])
    assert not st.player(0).leader_rested
    st = match(player(0, LEADER, don_active=5, hand=["OP03-028"]), player(1, OPP, characters=[ch("x", "V:9:5000")]))
    play(st, 0, "OP03-028")
    _pick(st, ["opt:1", "x"])
    assert st.player(0).characters[0].rested and _inst(st, 1, "x").rested


def test_op03_029_chew():
    st = match(player(0, LEADER, don_active=4, hand=["OP03-029"]), player(1, OPP, characters=[ch("x", "V:4:5000", rested=True)]))
    play(st, 0, "OP03-029")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-029")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-029"]


def test_op03_030_nami():
    st = match(player(0, KURO, don_active=2, deck=["OP03-030", "OP03-041", "OP03-024"] + DECK), player(1, OPP))
    play(st, 0, "OP03-030")
    from test_script_eb03_a import _search_options

    assert _search_options(st) == ["OP03-024"]
    _search_pick(st, ["OP03-024"])
    assert st.player(0).hand == ["OP03-024"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-030")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-030"]


def test_op03_031_blocker():
    st = match(player(0, LEADER, characters=[ch("p", "OP03-031")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "p")


def test_op03_032_buggy():
    st = match(player(0, LEADER, characters=[ch("b", "OP03-032", rested=True)]), player(1, OPP))
    _battle(st, "OP03-006", "b")
    assert [c.iid for c in st.player(0).characters] == ["b"]
    st = match(player(0, LEADER, characters=[ch("b", "OP03-032", rested=True)]), player(1, OPP))
    _battle(st, "OP03-007", "b")
    assert not st.player(0).characters


def test_op03_033_hatchan():
    st = match(player(0, EB_L), player(1, OPP))
    take_trigger(st, 0, "OP03-033")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-033"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-033")
    _drain(st)
    assert not st.player(0).characters and "OP03-033" in st.player(0).trash


def test_op03_034_buchi():
    st = match(player(0, LEADER, don_active=4, hand=["OP03-034"]),
               player(1, OPP, characters=[ch("x", "V:2:5000", rested=True), ch("y", "V:3:5000", rested=True)]))
    play(st, 0, "OP03-034")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_op03_035_vanilla():
    assert ready("OP03-035")


def test_op03_036_out_of_the_bag():
    st = match(player(0, KURO, leader_rested=True, don_active=3, hand=["OP03-036"], characters=[ch("a", f"V:2:2000:{EB}")]),
               player(1, OPP))
    play(st, 0, "OP03-036")
    _pick(st, ["a", "leader"])
    assert _inst(st, 0, "a").rested and not st.player(0).leader_rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:5000", rested=True)]))
    take_trigger(st, 0, "OP03-036")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op03_037_tooth_attack():
    st = match(player(0, EB_L, don_active=1, hand=["OP03-037"], characters=[ch("a", f"V:2:2000:{EB}")]),
               player(1, OPP, characters=[ch("x", "V:3:5000", rested=True)]))
    play(st, 0, "OP03-037")
    _pick(st, ["a", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, hand=["OP03-029", "OP03-025"]), player(1, OPP))
    take_trigger(st, 0, "OP03-037")
    _to_choice(st)
    assert "OP03-025" not in _options(st)
    _pick(st, ["OP03-029"])
    assert [c.card_id for c in st.player(0).characters] == ["OP03-029"]


def test_op03_038_gas_bomb():
    st = match(player(0, LEADER, don_active=1, hand=["OP03-038"]),
               player(1, OPP, characters=[ch("x", "V:2:5000"), ch("y", "V:1:5000"), ch("z", "V:3:5000")]))
    play(st, 0, "OP03-038")
    _pick(st, ["x", "y"])
    assert _inst(st, 1, "x").rested and _inst(st, 1, "y").rested and not _inst(st, 1, "z").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP03-038")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op03_039_one_two_jango():
    st = match(player(0, LEADER, don_active=1, hand=["OP03-039"], characters=[ch("a", "V:2:2000")]),
               player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP03-039")
    _pick(st, ["x", "a"])
    assert _inst(st, 1, "x").rested and power(st, 0, "a") == 3000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    take_trigger(st, 0, "OP03-039")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op03_counter_helper_unused():
    assert _counter
