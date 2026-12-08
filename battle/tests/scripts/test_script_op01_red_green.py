"""OP-01 leaders 001-003, 031, red 004-030, 120 and green 032-059, 121 run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
SHC = "Straw Hat Crew"
WANO = "Land of Wano"
ODEN_L = "OP01-031"


def test_all_op01_red_green_ready():
    for n in [*range(1, 60), 120, 121]:
        assert ready(f"OP01-{n:03d}"), n


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


# ---------------------------------------------------------------- leaders
def test_op01_001_zoro_leader():
    st = match(player(0, "OP01-001", leader_don=1, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    assert power(st, 0, "a") == 2000
    st.player(0).leader_don = 2
    assert power(st, 0, "a") == 2000
    st.turn_seat = 1
    assert power(st, 0, "a") == 1000


def test_op01_002_law_leader():
    chars = [ch("r", "OP01-006")] + [ch(f"c{i}", "V:1:1000") for i in range(4)]
    st = match(player(0, "OP01-002", don_active=2, hand=["OP01-007", "OP01-033"], characters=chars), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "r")
    # OP01-006 is red: OP01-007 (red) can't be played, OP01-033 (green) can.
    _to_choice(st)
    opts = _options(st)
    assert any("OP01-033" in o for o in opts) and not any("OP01-007" in o for o in opts)
    _pick(st, [o for o in opts if "OP01-033" in o])
    assert any(c.card_id == "OP01-033" for c in st.player(0).characters)
    st = match(player(0, "OP01-002", don_active=2, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    assert not _activate(st, "leader")


def test_op01_003_luffy_leader():
    st = match(player(0, "OP01-003", don_active=4, characters=[ch("s", f"V:5:5000:{SHC}", rested=True), ch("x", "V:5:5000:Navy", rested=True)]),
               player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert not _inst(st, 0, "s").rested and power(st, 0, "s") == 6000 and _inst(st, 0, "x").rested


def test_op01_031_oden_leader():
    st = match(player(0, ODEN_L, don_rested=2, hand=[f"V:1:1000:{WANO}"]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, [])
    assert st.player(0).don_active == 2 and st.player(0).trash == [f"V:1:1000:{WANO}"]


# ---------------------------------------------------------------- red
def test_op01_004_usopp():
    st = match(player(0, LEADER, characters=[ch("u", "OP01-004", don_attached=1)]), player(1, OPP, hand=["OP01-028"], don_active=1))
    n = len(st.player(0).hand)
    _attack(st, "u", "leader")
    act(st, 1, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 1, catalog) if a.get("card_id") == "OP01-028"]
    act(st, 1, ev[0])
    _drain(st)
    assert len(st.player(0).hand) == n + 1


def test_op01_005_uta():
    st = match(player(0, LEADER, don_active=4, trash=["OP01-006", "OP01-005", "OP01-027"]), player(1, OPP))
    play(st, 0, "OP01-005")
    _to_choice(st)
    opts = _options(st)
    assert any("OP01-006" in o for o in opts) and not any("OP01-005" in o for o in opts) and not any("OP01-027" in o for o in opts)
    _pick(st, opts[:1])
    assert "OP01-006" in st.player(0).hand


def test_op01_006_otama():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP01-006")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_op01_007_caribou():
    st = match(player(0, LEADER, characters=[ch("c", "OP01-007", rested=True)]), player(1, OPP, characters=[ch("x", "V:1:4000")]))
    _ko_by_battle(st, "c")
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["big"]


def test_op01_008_cavendish():
    st = match(player(0, LEADER, don_active=4, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP01-008")
    _pick(st, [])
    iid = st.player(0).characters[0].iid
    assert "rush" in keywords(st, 0, iid) and len(st.player(0).life) == 1


def test_op01_009_carrot():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-009")
    _drain(st)
    assert any(c.card_id == "OP01-009" for c in st.player(0).characters)


def test_op01_010_vanilla():
    assert ready("OP01-010") and ready("OP01-012") and ready("OP01-018") and ready("OP01-023")


def test_op01_011_gordon():
    st = match(player(0, LEADER, don_active=2, hand=["V:3:3000"], deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP01-011")
    _pick(st, [o for o in ["hand:0:V:3:3000"]])
    assert st.player(0).deck[-1] == "V:3:3000" and st.player(0).hand == ["V:1:1000"]


def test_op01_012_vanilla():
    assert ready("OP01-012")


def test_op01_013_sanji():
    st = match(player(0, LEADER, don_rested=2, life=["V:1:1000", "V:2:2000"], characters=[ch("s", "OP01-013")]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, [])
    assert power(st, 0, "s") == 3000 + 2000 + 2000 and _inst(st, 0, "s").don_attached == 2


def test_op01_014_jinbe():
    st = match(player(0, LEADER, hand=["OP01-006", "OP01-027"], characters=[ch("j", "OP01-014", don_attached=1)]),
               player(1, OPP, characters=[ch("a", "V:5:9000")]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "j")
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "j"})
    _pick(st, ["hand:0:OP01-006"])
    assert any(c.card_id == "OP01-006" for c in st.player(0).characters)


def test_op01_015_chopper():
    st = match(player(0, LEADER, hand=["V:1:1000"], trash=["OP01-016", "OP01-015"], characters=[ch("c", "OP01-015", don_attached=1)]),
               player(1, OPP))
    _attack(st, "c")
    _to_choice(st)
    _pick(st, ["hand:0:V:1:1000"])
    _to_choice(st)
    assert not any("OP01-015" in o for o in _options(st))
    _pick(st, _options(st))
    assert "OP01-016" in st.player(0).hand


def test_op01_016_nami():
    deck = ["OP01-016", f"V:2:2000:{SHC}", "OP01-027", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "OP01-016")
    _to_choice(st)
    assert _search_options(st) == [f"V:2:2000:{SHC}"]
    _search_pick(st, [f"V:2:2000:{SHC}"])
    assert f"V:2:2000:{SHC}" in st.player(0).hand


def test_op01_017_robin():
    st = match(player(0, LEADER, characters=[ch("r", "OP01-017", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:3000")]))
    _attack(st, "r")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op01_018_vanilla():
    assert ready("OP01-018")


def test_op01_019_bartolomeo():
    st = match(player(0, LEADER, characters=[ch("b", "OP01-019", don_attached=2)]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "b") and power(st, 0, "b") == 2000 + 3000


def test_op01_020_hyogoro():
    st = match(player(0, LEADER, characters=[ch("h", "OP01-020", summoning_sick=True)]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["leader"])
    assert _inst(st, 0, "h").rested and power(st, 0, "leader") == 7000


def test_op01_021_franky():
    st = match(player(0, LEADER, characters=[ch("f", "OP01-021", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert any(a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a.get("attacker_iid") == "f")


def test_op01_022_brook():
    st = match(player(0, LEADER, characters=[ch("b", "OP01-022", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:1:5000"), ch("y", "V:1:5000")]))
    _attack(st, "b")
    _pick(st, ["x", "y"])
    assert power(st, 1, "x") == 3000 and power(st, 1, "y") == 3000


def test_op01_023_vanilla():
    assert ready("OP01-023")


def test_op01_024_luffy():
    st = match(player(0, LEADER, don_rested=2, characters=[ch("l", "OP01-024", rested=True)]), player(1, OPP))
    assert _activate(st, "l")
    _drain(st)
    assert _inst(st, 0, "l").don_attached == 2
    st.turn_seat = 1
    st.player(1).characters.append(ch("k", "OP01-017"))  # Robin: <Strike>
    st.player(1).leader_don = 9
    attack_unblocked(st, 1, "k", "l")
    _drain(st)
    assert [c.iid for c in st.player(0).characters] == ["l"]


def test_op01_025_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "OP01-025")]), player(1, OPP))
    assert "rush" in keywords(st, 0, "z")


def test_op01_026_red_hawk():
    st = match(player(0, LEADER, don_active=2, hand=["OP01-026"]), player(1, OPP, characters=[ch("x", "V:1:4000")]), turn_seat=1)
    _counter(st, "OP01-026")
    _pick(st, ["leader", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-026")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") <= 0


def test_op01_027_round_table():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP01-027")
    _pick(st, ["x"])
    assert power(st, 1, "x") <= 0


def test_op01_028_green_star():
    st = match(player(0, LEADER, don_active=1, hand=["OP01-028"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-028")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 3000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-028")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 6000 - 2000


def test_op01_029_radical_beam():
    st = match(player(0, LEADER, don_active=1, hand=["OP01-029"], life=["V:1:1000"] * 2), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-029")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, hand=["OP01-029"], life=["V:1:1000"] * 3), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-029")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-029")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op01_030_two_years():
    deck = [f"V:2:2000:{SHC}", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP01-030")
    _search_pick(st, [f"V:2:2000:{SHC}"])
    assert f"V:2:2000:{SHC}" in st.player(0).hand
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP01-030")
    _drain(st)
    _search_pick(st, [f"V:2:2000:{SHC}"])
    assert f"V:2:2000:{SHC}" in st.player(0).hand


def test_op01_120_shanks():
    st = match(player(0, LEADER, characters=[ch("s", "OP01-120")]), player(1, OPP, characters=[ch("b", "OP01-019")]))
    assert "rush" in keywords(st, 0, "s")
    _attack(st, "s")
    _drain(st)
    assert not any(a.get("blocker_iid") == "b" for a in legal_actions(st, 1, catalog))


# ---------------------------------------------------------------- green
def test_op01_032_ashura():
    st = match(player(0, LEADER, characters=[ch("a", "OP01-032", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:1:1000", rested=True), ch("y", "V:1:1000", rested=True)]))
    assert power(st, 0, "a") == 4000 + 1000 + 2000
    _inst(st, 1, "y").rested = False
    assert power(st, 0, "a") == 5000


def test_op01_033_izo():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:4:1000"), ch("y", "V:5:1000")]))
    play(st, 0, "OP01-033")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op01_034_inuarashi():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("i", "OP01-034", don_attached=2)]), player(1, OPP))
    _attack(st, "i")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op01_035_okiku():
    st = match(player(0, LEADER, characters=[ch("o", "OP01-035", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:1000")]))
    _attack(st, "o")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op01_036_vanilla():
    assert ready("OP01-036") and ready("OP01-043") and ready("OP01-045") and ready("OP01-053")


def test_op01_037_kawamatsu():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-037")
    _drain(st)
    assert any(c.card_id == "OP01-037" for c in st.player(0).characters)


def test_op01_038_kanjuro():
    st = match(player(0, LEADER, characters=[ch("k", "OP01-038", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:2:1000", rested=True), ch("y", "V:2:1000")]))
    _attack(st, "k")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER, hand=["V:1:1000", "V:2:2000"], characters=[ch("k", "OP01-038", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "k")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op01_039_killer():
    chars = [ch("k", "OP01-039", don_attached=1), ch("a", "V:1:1000"), ch("b", "V:1:1000")]
    st = match(player(0, LEADER, characters=chars), player(1, OPP, characters=[ch("x", "V:5:9000")]), turn_seat=1)
    n = len(st.player(0).hand)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "k"})
    _drain(st)
    assert len(st.player(0).hand) == n + 1


def test_op01_040_kinemon():
    st = match(player(0, ODEN_L, don_active=6, hand=["OP01-048", "OP01-034"]), player(1, OPP))
    play(st, 0, "OP01-040")
    _to_choice(st)
    assert any("OP01-048" in o for o in _options(st))
    _pick(st, [o for o in _options(st) if "OP01-048" in o])
    assert any(c.card_id == "OP01-048" for c in st.player(0).characters)
    st = match(player(0, LEADER, don_active=6, hand=["OP01-048"]), player(1, OPP))
    play(st, 0, "OP01-040")
    _drain(st)
    assert len(st.player(0).characters) == 1
    st = match(player(0, LEADER, characters=[ch("k", "OP01-040", don_attached=1), ch("n", "OP01-048", rested=True)]), player(1, OPP))
    _attack(st, "k")
    _pick(st, ["n"])
    assert not _inst(st, 0, "n").rested


def test_op01_041_momonosuke():
    deck = [f"V:1:1000:{WANO}", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck, characters=[ch("m", "OP01-041", summoning_sick=True)]), player(1, OPP))
    assert _activate(st, "m")
    _drain(st)
    _search_pick(st, [f"V:1:1000:{WANO}"])
    assert f"V:1:1000:{WANO}" in st.player(0).hand and _inst(st, 0, "m").rested


def test_op01_042_komurasaki():
    st = match(player(0, ODEN_L, don_active=4, characters=[ch("w", f"V:3:3000:{WANO}", rested=True)]), player(1, OPP))
    play(st, 0, "OP01-042")
    _pick(st, ["w"])
    assert not _inst(st, 0, "w").rested


def test_op01_043_vanilla():
    assert ready("OP01-043")


def test_op01_044_shachi():
    st = match(player(0, LEADER, don_active=6, hand=["OP01-050"]), player(1, OPP))
    play(st, 0, "OP01-044")
    _pick(st, [o for o in ["hand:0:OP01-050"]])
    assert {c.card_id for c in st.player(0).characters} == {"OP01-044", "OP01-050"}
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op01_045_vanilla():
    assert ready("OP01-045")


def test_op01_046_denjiro():
    st = match(player(0, ODEN_L, don_rested=2, characters=[ch("d", "OP01-046", don_attached=1)]), player(1, OPP))
    _attack(st, "d")
    _drain(st)
    assert st.player(0).don_active == 2
    st = match(player(0, LEADER, don_rested=2, characters=[ch("d", "OP01-046", don_attached=1)]), player(1, OPP))
    _attack(st, "d")
    _drain(st)
    assert st.player(0).don_active == 0


def test_op01_047_law():
    st = match(player(0, LEADER, don_active=5, characters=[ch("a", "OP01-006")]), player(1, OPP))
    play(st, 0, "OP01-047")
    _pick(st, ["a"])
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "OP01-006" in o])
    assert sorted(c.card_id for c in st.player(0).characters) == ["OP01-006", "OP01-047"]


def test_op01_048_nekomamushi():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:3:1000")]))
    play(st, 0, "OP01-048")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op01_049_bepo():
    st = match(player(0, LEADER, hand=["OP01-050", "OP01-049"], characters=[ch("b", "OP01-049", don_attached=1)]), player(1, OPP))
    _attack(st, "b")
    _to_choice(st)
    assert not any("OP01-049" in o for o in _options(st))
    _pick(st, [o for o in _options(st) if "OP01-050" in o])
    assert any(c.card_id == "OP01-050" for c in st.player(0).characters)


def test_op01_050_penguin():
    st = match(player(0, LEADER, don_active=6, hand=["OP01-044"], characters=[ch("s", "OP01-044")]), player(1, OPP))
    play(st, 0, "OP01-050")
    _drain(st)
    assert len(st.player(0).characters) == 2


def test_op01_051_kid():
    st = match(player(0, LEADER, characters=[ch("k", "OP01-051", rested=True, don_attached=1), ch("o", "V:1:1000", rested=True)]),
               player(1, OPP, characters=[ch("a", "V:5:5000")]), turn_seat=1)
    targets = {a.get("target_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "attack" and a.get("attacker_iid") == "a"}
    assert targets == {"k"}
    st = match(player(0, LEADER, hand=["OP01-006"], characters=[ch("k", "OP01-051")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, [o for o in ["hand:0:OP01-006"]])
    assert _inst(st, 0, "k").rested and any(c.card_id == "OP01-006" for c in st.player(0).characters)


def test_op01_052_raizo():
    st = match(player(0, LEADER, characters=[ch("r", "OP01-052"), ch("o", "V:1:1000", rested=True)]), player(1, OPP))
    n = len(st.player(0).hand)
    _attack(st, "r")
    _drain(st)
    assert len(st.player(0).hand) == n + 1


def test_op01_053_vanilla():
    assert ready("OP01-053")


def test_op01_054_drake():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:4:1000", rested=True), ch("y", "V:4:1000")]))
    play(st, 0, "OP01-054")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_op01_055_samurai():
    st = match(player(0, LEADER, don_active=1, characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP01-055")
    _pick(st, ["a", "b"])
    assert len(st.player(0).hand) == 2 and _inst(st, 0, "a").rested and _inst(st, 0, "b").rested


def test_op01_056_demon_face():
    st = match(player(0, LEADER, don_active=6),
               player(1, OPP, characters=[ch("x", "V:5:1000", rested=True), ch("y", "V:5:1000", rested=True), ch("z", "V:6:1000", rested=True)]))
    play(st, 0, "OP01-056")
    _pick(st, ["x", "y"])
    assert [c.iid for c in st.player(1).characters] == ["z"]


def test_op01_057_paradise_waterfall():
    st = match(player(0, LEADER, don_active=1, hand=["OP01-057"], characters=[ch("a", "V:1:1000", rested=True)]), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-057")
    _pick(st, ["leader", "a"])
    assert power(st, 0, "leader") == 7000 and not _inst(st, 0, "a").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:1000", rested=True)]))
    take_trigger(st, 0, "OP01-057")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op01_058_punk_gibson():
    st = match(player(0, LEADER, don_active=2, hand=["OP01-058"]), player(1, OPP, characters=[ch("x", "V:4:1000")]), turn_seat=1)
    _counter(st, "OP01-058")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 9000 and _inst(st, 1, "x").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:9:1000")]))
    take_trigger(st, 0, "OP01-058")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op01_059_be_beng():
    st = match(player(0, LEADER, don_active=3, hand=[f"V:1:1000:{WANO}"], characters=[ch("w", f"V:3:3000:{WANO}", rested=True)]),
               player(1, OPP))
    play(st, 0, "OP01-059")
    _pick(st, [f"hand:0:V:1:1000:{WANO}", "w"])
    assert not _inst(st, 0, "w").rested


def test_op01_121_yamato():
    st = match(player(0, LEADER, characters=[ch("y", "OP01-121")]), player(1, OPP))
    kws = keywords(st, 0, "y")
    assert "double_attack" in kws and "banish" in kws


def test_op01_helpers_used():
    assert can_attack and choose
