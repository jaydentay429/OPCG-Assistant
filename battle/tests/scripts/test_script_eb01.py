"""EB-01 cards run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
WANO = "Land of Wano"
BW_L = "VL:5000:Baroque Works"
ID_L = "VL:5000:Impel Down"
W7_L = "VL:5000:Water Seven"
SN_L = "VL:5000:Supernovas"


def test_all_eb01_ready():
    for n in range(1, 62):
        assert ready(f"EB01-{n:03d}"), n


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _opp_attacks(st, target="leader", attacker="leader"):
    st.turn_seat = 1
    st.player(1).leader_don = max(1, st.player(1).leader_don)
    act(st, 1, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


# ---------------------------------------------------------------- leaders
def test_eb01_001_oden_leader():
    from battle.engine import effective_counter

    st = match(player(0, "EB01-001", leader_don=1, hand=[f"V:3:3000:{WANO}"], characters=[ch("w", f"V:5:5000:{WANO}")]), player(1, OPP))
    st.player(0).hand = ["OP01-040", "OP01-021"]
    assert effective_counter(st, 0, "OP01-040", catalog) == 1000 and effective_counter(st, 0, "OP01-021", catalog) == 0
    _attack(st, "leader")
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st.turn_seat = 1
    assert power(st, 0, "leader") == 6000


def test_eb01_021_hannyabal_leader():
    st = match(player(0, "EB01-021", characters=[ch("i", "V:2:2000:Impel Down")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["i"])
    assert "V:2:2000:Impel Down" in st.player(0).hand and st.player(0).don_active >= 1


def test_eb01_040_kyros_leader():
    st = match(player(0, "EB01-040"), player(1, OPP, characters=[ch("x", "V:0:1000")]))
    assert _activate(st, "leader")
    _pick(st, ["x"])
    assert not st.player(1).characters and st.player(0).life_face and st.player(0).life_face[0]


# ---------------------------------------------------------------- red
def test_eb01_002_izo():
    st = match(player(0, LEADER, don_active=5, don_rested=1), player(1, OPP))
    play(st, 0, "EB01-002")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1
    st = match(player(0, f"VL:5000:{WANO}", hand=["V:1:1000"], characters=[ch("i", "EB01-002")]), player(1, OPP))
    _opp_attacks(st)
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 1, "leader") == 6000 - 2000


def test_eb01_003_kid_killer():
    st = match(player(0, LEADER, characters=[ch("k", "EB01-003")]), player(1, OPP, life=["V:1:1000"] * 2))
    assert "rush" in keywords(st, 0, "k")
    _attack(st, "k")
    _drain(st)
    assert power(st, 0, "k") == 7000


def test_eb01_004_koza():
    st = match(player(0, LEADER, characters=[ch("k", "EB01-004")]), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    _attack(st, "k")
    _pick(st, ["x"])
    assert power(st, 0, "leader") == 0 and power(st, 1, "x") == 2000


def test_eb01_005_vanilla():
    for cid in ("EB01-005", "EB01-018", "EB01-025", "EB01-032", "EB01-041", "EB01-055"):
        assert ready(cid)


def test_eb01_006_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "EB01-006", don_attached=2)]), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    assert "blocker" in keywords(st, 0, "c")
    _attack(st, "c")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_eb01_007_yamato():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("y", "EB01-007")]), player(1, OPP))
    assert _activate(st, "y")
    _pick(st, ["y"])
    assert _inst(st, 0, "y").don_attached == 1


def test_eb01_008_little_oars():
    st = match(player(0, LEADER, hand=["EB01-010"], characters=[ch("o", "EB01-008")]), player(1, OPP, don_active=10))
    st.turn_seat = 1
    play(st, 1, "OP15-100")
    _pick(st, ["hand:0:EB01-010", "o"])
    _drain(st)
    assert any(c.iid == "o" for c in st.player(0).characters) and "EB01-010" in st.player(0).trash


def test_eb01_009_just_shut_up():
    deck = ["V:3:3000:Animal", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, hand=["EB01-009"], deck=deck), player(1, OPP), turn_seat=1)
    _counter(st, "EB01-009")
    _search_pick(st, ["V:3:3000:Animal"])
    _drain(st)
    assert any(c.card_id == "V:3:3000:Animal" for c in st.player(0).characters)


def test_eb01_010_no_way():
    st = match(player(0, LEADER, don_active=3, hand=["EB01-010"]), player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:5:7000")]),
               turn_seat=1)
    _counter(st, "EB01-010")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "EB01-010")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_eb01_011_mini_merry():
    st = match(player(0, LEADER, characters=[ch("a", "V:1:1000", don_attached=1)]), player(1, OPP))
    st.player(0).stages.append(ch("m", "EB01-011"))
    assert _activate(st, "m")
    _pick(st, ["a"])
    assert not st.player(0).characters and st.player(0).deck[-1] == "V:1:1000" and len(st.player(0).hand) == 1


# ---------------------------------------------------------------- green
def test_eb01_012_cavendish():
    st = match(player(0, SN_L, don_active=5, don_rested=2), player(1, OPP))
    play(st, 0, "EB01-012")
    _drain(st)
    assert st.player(0).don_active == 2
    st = match(player(0, SN_L, don_active=5, don_rested=2, characters=[ch("c", "OP01-008")]), player(1, OPP))
    play(st, 0, "EB01-012")
    _drain(st)
    assert st.player(0).don_active == 0


def test_eb01_013_hiyori():
    st = match(player(0, LEADER, hand=[f"V:5:5000:{WANO}"], characters=[ch("h", "EB01-013")]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, [f"hand:0:V:5:5000:{WANO}"])
    assert [c.card_id for c in st.player(0).characters] == [f"V:5:5000:{WANO}"] and len(st.player(0).hand) == 1


def test_eb01_014_sanji():
    st = match(player(0, LEADER, don_rested=6, characters=[ch("s", "EB01-014", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "s") == 5000 + 1000 + 2000


def test_eb01_015_apoo():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:2:1000")]))
    play(st, 0, "EB01-015")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_eb01_016_bingoh():
    st = match(player(0, LEADER, characters=[ch("b", "EB01-016")]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    assert _activate(st, "b")
    _pick(st, ["x"])
    assert not st.player(1).characters and _inst(st, 0, "b").rested


def test_eb01_017_blueno():
    st = match(player(0, LEADER, characters=[ch("b", "EB01-017")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_eb01_018_vanilla():
    assert ready("EB01-018")


def test_eb01_019_off_white():
    deck = ["V:2:2000:Donquixote Pirates", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=2, hand=["EB01-019"], deck=deck), player(1, OPP), turn_seat=1)
    _counter(st, "EB01-019")
    _pick(st, ["leader"])
    _search_pick(st, ["V:2:2000:Donquixote Pirates"])
    assert "V:2:2000:Donquixote Pirates" in st.player(0).hand and power(st, 0, "leader") == 9000


def test_eb01_020_chambres():
    st = match(player(0, SN_L, don_active=1, hand=["OP01-048"], characters=[ch("r", "OP01-006")]), player(1, OPP))
    play(st, 0, "EB01-020")
    _to_choice(st)
    if st.pending_choice is not None and "r" in _options(st):
        choose(st, 0, "r")
        _to_choice(st)
    assert not any("OP01-006" in o for o in _options(st))
    _pick(st, [o for o in _options(st) if "OP01-048" in o])
    assert [c.card_id for c in st.player(0).characters] == ["OP01-048"]


# ---------------------------------------------------------------- blue
def test_eb01_022_inazuma():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 2, characters=[ch("i", "EB01-022")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert len(st.player(0).hand) == 4


def test_eb01_023_weevil():
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "EB01-023")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_eb01_024_hamlet():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 4, characters=[ch("h", "EB01-024"), ch("s", "EB01-025")]), player(1, OPP))
    assert power(st, 0, "s") == 6000 and power(st, 0, "h") == 5000
    st.player(0).hand.append("V:1:1000")
    assert power(st, 0, "s") == 5000


def test_eb01_025_vanilla():
    assert ready("EB01-025")


def test_eb01_026_bellett():
    st = match(player(0, LEADER, characters=[ch("b", "EB01-026", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:1000")]))
    _attack(st, "b")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_eb01_027_mr1():
    st = match(player(0, BW_L, don_active=5, trash=["OP01-090"] * 4), player(1, OPP))
    play(st, 0, "EB01-027")
    _drain(st)
    iid = st.player(0).characters[0].iid
    assert power(st, 0, iid) == 8000 and len(st.player(0).hand) == 1


def test_eb01_028_champion_rifle():
    st = match(player(0, ID_L, don_active=1, hand=["EB01-028"]),
               player(1, OPP, characters=[ch("x", "V:3:1000"), ch("y", "V:3:1000", rested=True)]), turn_seat=1)
    _counter(st, "EB01-028")
    _to_choice(st)
    choose(st, 0, "leader")
    _to_choice(st)
    assert st.pending_choice is None or st.pending_choice.seat == 1
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:1000")]))
    take_trigger(st, 0, "EB01-028")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:3:1000"


def test_eb01_029_goner():
    st = match(player(0, LEADER, don_active=1, hand=["EB01-029"], deck=["V:4:1000", "V:1:1000"], characters=[ch("a", "V:2:1000")]),
               player(1, OPP), turn_seat=1)
    _counter(st, "EB01-029")
    _pick(st, ["a"])
    assert "V:2:1000" in st.player(0).hand and st.player(0).deck == ["V:1:1000", "V:4:1000"]
    st = match(player(0, LEADER, don_active=1, hand=["EB01-029"], deck=["V:3:1000", "V:1:1000"], characters=[ch("a", "V:2:1000")]),
               player(1, OPP), turn_seat=1)
    _counter(st, "EB01-029")
    _drain(st)
    assert st.player(0).characters and st.player(0).deck[0] == "V:3:1000"
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:8:1000")]))
    take_trigger(st, 0, "EB01-029")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_eb01_030_loguetown():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["V:2:2000"] * 5), player(1, OPP))
    st.player(0).stages.append(ch("l", "EB01-030"))
    assert _activate(st, "l")
    _pick(st, ["hand:0:V:1:1000"])
    assert not st.player(0).stages and len(st.player(0).hand) == 2 and "EB01-030" in st.player(0).deck[-2:]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "EB01-030")
    _drain(st)
    assert st.player(0).stages


# ---------------------------------------------------------------- purple
def test_eb01_031_kalifa():
    st = match(player(0, W7_L, don_active=6, trash=["V:4:1000", "V:3:1000", "V:5:1000"]), player(1, OPP))
    play(st, 0, "EB01-031")
    _pick(st, ["don", "trash:0:V:4:1000", "trash:1:V:3:1000"])
    assert "V:4:1000" in st.player(0).hand and "V:5:1000" in st.player(0).trash


def test_eb01_032_vanilla():
    assert ready("EB01-032")


def test_eb01_033_blueno():
    st = match(player(0, W7_L, don_active=5, trash=["V:5:5000:Water Seven"]), player(1, OPP))
    play(st, 0, "EB01-033")
    _pick(st, ["don", "trash:0:V:5:5000:Water Seven"])
    assert any(c.card_id == "V:5:5000:Water Seven" for c in st.player(0).characters)


def test_eb01_034_ms_wednesday():
    st = match(player(0, BW_L, don_active=1, characters=[ch("w", "EB01-034")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "w")
    _opp_attacks(st)
    _pick(st, ["don"])
    assert st.player(0).don_active == 1


def test_eb01_035_ms_monday():
    st = match(player(0, BW_L, don_active=3), player(1, OPP))
    play(st, 0, "EB01-035")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, don_active=1), player(1, OPP))
    take_trigger(st, 0, "EB01-035")
    _pick(st, ["don"])
    assert any(c.card_id == "EB01-035" for c in st.player(0).characters)


def test_eb01_036_minochihuahua():
    st = match(player(0, ID_L, characters=[ch("m", "EB01-036", rested=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "m")
    _ko_by_battle(st, "m")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_eb01_037_mr9():
    st = match(player(0, LEADER, don_active=1, characters=[ch("m", "EB01-037")]), player(1, OPP, characters=[ch("x", "V:2:1000")]))
    _opp_attacks(st)
    _pick(st, ["don", "x"])
    assert not st.player(1).characters


def test_eb01_038_oh_come_my_way():
    st = match(player(0, BW_L, don_active=2, hand=["EB01-038"], characters=[ch("a", "V:1:1000")]), player(1, OPP), turn_seat=1)
    _counter(st, "EB01-038")
    _pick(st, ["don", "a"])
    _drain(st)
    assert st.attack is None or st.attack.target_iid == "a"
    st = match(player(0, LEADER, don_active=1), player(1, OPP))
    take_trigger(st, 0, "EB01-038")
    _pick(st, ["don"])
    assert len(st.player(0).hand) == 2


def test_eb01_039_ragnaraku():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:8:1000")]))
    play(st, 0, "EB01-039")
    _pick(st, ["don", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "EB01-039")
    _drain(st)
    assert st.player(0).don_active == 1


def test_eb01_061_bentham():
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "EB01-061")
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, LEADER, characters=[ch("b", "EB01-061", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    _attack(st, "b")
    _pick(st, ["x"])
    assert power(st, 0, "b") == 6000


# ---------------------------------------------------------------- black
def test_eb01_041_vanilla():
    assert ready("EB01-041")


def test_eb01_042_scarlet():
    st = match(player(0, LEADER, hand=["V:3:3000:Dressrosa"], characters=[ch("s", "EB01-042")]),
               player(1, OPP, characters=[ch("x", "V:3:1000")]))
    assert _activate(st, "s")
    _pick(st, ["hand:0:V:3:3000:Dressrosa", "x"])
    new = [c for c in st.player(0).characters if c.card_id == "V:3:3000:Dressrosa"]
    assert new and new[0].rested
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1


def test_eb01_043_spandine():
    st = match(player(0, LEADER, don_active=3, trash=["V:1:1000:CP9", "V:1:1000:CP0", "V:1:1000:CP9", "V:4:4000:CP9"]), player(1, OPP))
    play(st, 0, "EB01-043")
    _pick(st, ["trash:0:V:1:1000:CP9", "trash:1:V:1:1000:CP0", "trash:2:V:1:1000:CP9", "trash:0:V:4:4000:CP9"])
    _drain(st)
    new = [c for c in st.player(0).characters if c.card_id == "V:4:4000:CP9"]
    assert new and new[0].rested


def test_eb01_044_funkfreed():
    st = match(player(0, LEADER, characters=[ch("f", "EB01-044"), ch("s", "V:1:1000:CP9:Spandam")]), player(1, OPP))
    assert _activate(st, "f")
    _drain(st)
    assert _inst(st, 0, "f").rested


def test_eb01_045_brook():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:0:1000")]))
    play(st, 0, "EB01-045")
    _drain(st)
    assert "rush" in keywords(st, 0, st.player(0).characters[0].iid)
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "EB01-045")
    _drain(st)
    assert "rush" not in keywords(st, 0, st.player(0).characters[0].iid)


def test_eb01_046_brook():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "EB01-046")
    _pick(st, ["x", "x"])
    assert not st.player(1).characters


def test_eb01_047_laboon():
    st = match(player(0, LEADER, hand=["V:9:1000"], characters=[ch("l", "EB01-047")]),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    st.player(0).hand.append("OP15-100")
    st.player(0).don_active = 5
    play(st, 0, "OP15-100")
    _pick(st, ["x"])
    _drain(st)
    assert not st.player(1).characters and len(st.player(0).trash) >= 1


def test_eb01_048_laboon():
    st = match(player(0, LEADER, characters=[ch("l", "EB01-048")]), player(1, OPP, characters=[ch("x", "V:5:1000")]))
    assert _activate(st, "l")
    _pick(st, ["x"])
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1


def test_eb01_049_tbone():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:2:1000")]))
    play(st, 0, "EB01-049")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_eb01_050_i_want_to_live():
    st = match(player(0, LEADER, don_active=3, hand=["EB01-050"], trash=["V:1:1000"] * 30, life=["V:1:1000"]), player(1, OPP), turn_seat=1)
    _counter(st, "EB01-050")
    _drain(st)
    assert len(st.player(0).life) == 2


def test_eb01_051_finger_pistol():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:5:1000")]))
    play(st, 0, "EB01-051")
    _pick(st, ["x"])
    assert not st.player(1).characters and len(st.player(0).trash) >= 2
    st = match(player(0, LEADER, deck=["V:1:1000"] * 4), player(1, OPP, characters=[ch("x", "V:5:1000")]))
    take_trigger(st, 0, "EB01-051")
    _pick(st, ["x"])
    assert not st.player(1).characters


# ---------------------------------------------------------------- yellow
def test_eb01_052_viola():
    st = match(player(0, LEADER, don_active=2, life=["V:1:1000"] * 2, life_face=[True, True]), player(1, OPP))
    play(st, 0, "EB01-052")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _drain(st)
    assert not any(st.player(0).life_face)
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_eb01_053_gastino():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:3:1000")]))
    play(st, 0, "EB01-053")
    _pick(st, ["x"])
    _drain(st)
    assert not st.player(1).characters and "V:3:1000" in st.player(1).life
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    take_trigger(st, 0, "EB01-053")
    _pick(st, ["leader", "x"])
    assert power(st, 1, "x") == 2000


def test_eb01_054_gan_fall():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, life=["V:1:1000"], characters=[ch("x", "V:3:1000")]))
    play(st, 0, "EB01-054")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_eb01_055_vanilla():
    assert ready("EB01-055")


def test_eb01_056_flampe():
    st = match(player(0, LEADER, don_active=1, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "EB01-056")
    _pick(st, ["life:bottom"])
    _drain(st)
    assert len(st.player(0).hand) == 2 and len(st.player(0).life) == 1


def test_eb01_057_shirahoshi():
    st = match(player(0, LEADER, characters=[ch("s", "EB01-057")], life=["V:1:1000"]), player(1, OPP, don_active=10))
    assert "blocker" in keywords(st, 0, "s")
    st.turn_seat = 1
    play(st, 1, "OP15-100")
    _pick(st, ["s"])
    _drain(st)
    assert len(st.player(0).life) == 2


def test_eb01_058_cricket():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("c", "EB01-058", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "c") == 6000
    st.player(0).life.append("V:1:1000")
    assert power(st, 0, "c") == 4000


def test_eb01_059_kingdom_come():
    st = match(player(0, LEADER, don_active=6, life=["V:1:1000"] * 4), player(1, OPP, characters=[ch("x", "V:9:1000")]))
    play(st, 0, "EB01-059")
    _pick(st, ["x"])
    _drain(st)
    assert not st.player(1).characters and len(st.player(0).life) == 1
    # 2 Life each, this card on top: after the damage the total is 3 (Q&A).
    st = match(player(0, LEADER, life=["V:1:1000"]), player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:3:1000"), ch("y", "V:4:1000")]))
    take_trigger(st, 0, "EB01-059")
    _to_choice(st)
    assert "x" in _options(st) and "y" not in _options(st)


def test_eb01_060_kami():
    st = match(player(0, LEADER, don_active=4, trash=["V:7:7000:Sky Island:Enel"], life=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "EB01-060")
    _drain(st)
    assert len(st.player(0).life) == 1
    st = match(player(0, LEADER, hand=["V:9:1000"]), player(1, OPP))
    take_trigger(st, 0, "EB01-060")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_eb01_helpers_used():
    assert attack_unblocked and legal_actions
