"""ST-30 to ST-38 cards run in script mode."""

from __future__ import annotations

from harness import (
    act,
    catalog,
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
    _search_options,
    _search_pick,
    _to_choice,
)
from test_script_st21_38_a import _opp_effect_ko

LEADER = "VL:5000"
OPP = "VL:5000"
SHC = "Straw Hat Crew"
BW = "Baroque Works"


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _opp_attacks(st, target="leader", attacker="leader"):
    st.turn_seat = 1
    st.player(1).leader_don = max(1, st.player(1).leader_don)
    act(st, 1, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def test_all_st30_38_ready():
    tops = {30: 17, 31: 5, 32: 5, 33: 5, 34: 5, 35: 5, 36: 5}
    for set_n, top in tops.items():
        for n in range(1, top + 1):
            cid = f"ST{set_n}-{n:03d}"
            assert ready(cid), cid
    for cid in ("ST37-001", "ST37-006", "ST37-007", "ST37-015", "ST38-001", "ST38-004", "ST38-008", "ST38-015"):
        assert ready(cid), cid


# ================================================================ ST-30
def test_st30_001_luffy_ace_leader():
    st = match(player(0, "ST30-001", characters=[ch("a", "V:5:7000")]), player(1, OPP))
    assert power(st, 0, "leader") == 4000
    st = match(player(0, "ST30-001", characters=[ch("a", "V:5:6000::Portgas.D.Ace"), ch("b", "V:5:6000")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "a") == 9000 and power(st, 0, "b") == 6000 and power(st, 0, "leader") == 6000


def test_st30_002_inazuma():
    deck = ["V:5:6000", "V:5:7000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST30-002")
    _drain(st)
    assert "V:5:7000" not in _search_options(st)
    _search_pick(st, ["V:5:6000"])
    assert "V:5:6000" in st.player(0).hand


def test_st30_003_newgate():
    st = match(player(0, LEADER, characters=[ch("n", "ST30-003"), ch("a", "V:5:6000"), ch("b", "V:5:7000")]), player(1, OPP))
    assert power(st, 0, "a") == 7000 and power(st, 0, "b") == 7000 and power(st, 0, "n") == 7000
    st.turn_seat = 1
    assert power(st, 0, "a") == 6000


def test_st30_004_ivankov():
    hand = ["V:5:6000", "V:4:6000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, hand=hand, deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "ST30-004")
    _to_choice(st)
    assert "hand:2:V:9:9000" not in _options(st)
    _pick(st, ["hand:0:V:5:6000", "hand:1:V:4:6000"])
    assert len(st.player(0).hand) == 3 + 3 - 2 and len(st.player(0).trash) == 2


def test_st30_005_vanilla():
    assert ready("ST30-005") and ready("ST30-013")


def test_st30_006_jinbe():
    st = match(player(0, LEADER, don_active=5, hand=["V:5:6000", "V:5:5000"], deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "ST30-006")
    _to_choice(st)
    assert _options(st) == ["hand:0:V:5:6000"]
    _pick(st, ["hand:0:V:5:6000"])
    assert st.player(0).hand == ["V:5:5000", "V:1:1000", "V:1:1000"]


def test_st30_007_ace():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:1:3000")]))
    play(st, 0, "ST30-007")
    _pick(st, ["don"])
    ace = st.player(0).characters[0].iid
    assert "rush" in keywords(st, 0, ace)
    _attack(st, ace)
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_st30_008_marco():
    st = match(player(0, LEADER, hand=["V:5:6000"], characters=[ch("m", "ST30-008", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "m")
    _ko_by_battle(st, "m")
    _pick(st, ["hand:0:V:5:6000"])
    _drain(st)
    marco = [c for c in st.player(0).characters if c.card_id == "ST30-008"]
    assert marco and marco[0].rested and "V:5:6000" in st.player(0).trash


def test_st30_009_little_oars():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 5, characters=[ch("o", "ST30-009"), ch("a", "V:5:6000")]), player(1, OPP))
    _opp_effect_ko(st, "a", "o")
    _drain(st)
    assert [c.iid for c in st.player(0).characters] == ["a"] and "ST30-009" in st.player(0).trash
    assert "V:1:1000" in st.player(0).hand


def test_st30_010_crocodile():
    st = match(player(0, LEADER, don_active=6),
               player(1, OPP, characters=[ch("x", "V:5:5000", rested=True), ch("y", "V:5:5000", rested=True)]))
    play(st, 0, "ST30-010")
    _pick(st, ["x"])
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)
    act(st, 0, {"type": "end_turn"})
    rested = {c.iid: c.rested for c in st.player(1).characters}
    assert rested["x"] is True and rested["y"] is False


def test_st30_011_buggy():
    st = match(player(0, LEADER, characters=[ch("b", "ST30-011"), ch("a", "V:5:6000")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")
    _opp_effect_ko(st, "a", "b")
    _drain(st)
    assert {c.iid for c in st.player(0).characters} == {"a", "b"} and _inst(st, 0, "b").rested


def test_st30_012_luffy():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("b", "ST21-007"), ch("x", "V:1:3000")]))
    play(st, 0, "ST30-012")
    _pick(st, ["don"])
    luffy = st.player(0).characters[0].iid
    _attack(st, luffy)
    _drain(st)
    assert _inst(st, 1, "b").rested and not _inst(st, 1, "x").rested


def test_st30_013_vanilla():
    assert ready("ST30-013")


def test_st30_014_mr3_two_don_each():
    st = match(player(0, LEADER, don_rested=4, characters=[ch("a", "V:3:6000"), ch("b", "V:4:6000"), ch("c", "V:3:5000"),
                                                          ch("m", "ST30-014")]), player(1, OPP))
    assert _activate(st, "m")
    _to_choice(st)
    _pick(st, ["a", "b"])
    don = {c.iid: c.don_attached for c in st.player(0).characters}
    assert don == {"a": 2, "b": 2, "c": 0, "m": 0} and _inst(st, 0, "m").rested and st.player(0).don_rested == 0


def test_st30_015_whitebeard_era():
    st = match(player(0, LEADER, don_active=1, hand=["ST30-015"], characters=[ch("a", "V:5:6000"), ch("b", "V:5:6000")]), player(1, OPP),
               turn_seat=1)
    _counter(st, "ST30-015")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "ST30-015")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st30_016_can_you_still_fight():
    chars = [ch("a", "V:5:6000::Portgas.D.Ace"), ch("l", "V:4:6000::Monkey.D.Luffy")]
    st = match(player(0, LEADER, don_active=1, hand=["ST30-016"], characters=chars), player(1, OPP), turn_seat=1)
    hand0 = len(st.player(0).hand)
    _counter(st, "ST30-016")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000 and len(st.player(0).hand) == hand0
    chars = [ch("a", "V:5:6000::Portgas.D.Ace"), ch("l", "V:4:5000::Monkey.D.Luffy")]
    st = match(player(0, LEADER, don_active=1, hand=["ST30-016"], characters=chars), player(1, OPP), turn_seat=1)
    _counter(st, "ST30-016")
    _pick(st, ["leader"])
    assert len(st.player(0).hand) == 0


def test_st30_017_big_trouble():
    deck = ["V:5:6000", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, deck=deck), player(1, OPP))
    take_trigger(st, 0, "ST30-017")
    _drain(st)
    _search_pick(st, ["V:5:6000"])
    assert "V:5:6000" in st.player(0).hand


# ================================================================ ST-31
def test_st31_001_sanji():
    st = match(player(0, LEADER, characters=[ch("s", "ST31-001", don_attached=2, summoning_sick=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "s")
    st = match(player(0, LEADER, don_active=5, hand=[f"V:5:5000:{SHC}:Sanji", f"V:4:4000:{SHC}"], deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "ST31-001")
    _to_choice(st)
    assert f"hand:0:V:5:5000:{SHC}:Sanji" not in _options(st)
    _pick(st, [f"hand:1:V:4:4000:{SHC}"])
    assert f"V:4:4000:{SHC}" in [c.card_id for c in st.player(0).characters]


def test_st31_002_jinbe():
    st = match(player(0, LEADER, don_active=5, hand=["ST31-005"], deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "ST31-002")
    _pick(st, ["hand:0:ST31-005"])
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["ST31-005"]


def test_st31_003_brook():
    st = match(player(0, LEADER, characters=[ch("b", "ST31-003"), ch("a", "V:1:1000", don_attached=3)]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "b") and power(st, 0, "b") == 6000
    st.turn_seat = 0
    assert power(st, 0, "b") == 3000


def test_st31_004_luffy():
    st = match(player(0, LEADER, don_active=7, characters=[ch("a", f"V:1:1000:{SHC}")]),
               player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:5:5000")]))
    play(st, 0, "ST31-004")
    _pick(st, ["x", "y"])
    _drain(st)
    assert power(st, 1, "x") + power(st, 1, "y") == 10000 - 2000
    st = match(player(0, LEADER, characters=[ch("l", "ST31-004", summoning_sick=True), ch("a", "V:1:1000", don_attached=3)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "l")


def test_st31_005_thousand_sunny():
    deck = [f"V:2:2000:{SHC}", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST31-005")
    _search_pick(st, [f"V:2:2000:{SHC}"])
    assert f"V:2:2000:{SHC}" in st.player(0).hand
    st = match(player(0, LEADER, don_rested=1, characters=[ch("l", "V:7:9000::Monkey.D.Luffy")]), player(1, OPP))
    st.player(0).stages.append(ch("s", "ST31-005"))
    assert _activate(st, "s")
    _pick(st, ["l"])
    assert _inst(st, 0, "l").don_attached == 1 and st.player(0).stages[0].rested


# ================================================================ ST-32
def test_st32_001_kinemon():
    st = match(player(0, LEADER, don_active=2, hand=["V:5:5000"], deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "ST32-001")
    _pick(st, ["don", "hand:0:V:5:5000"])
    assert st.player(0).don_active == 0 and len(st.player(0).hand) == 2 and "V:5:5000" in st.player(0).trash
    # A <Slash> Leader may be rested instead.
    slash = "VL:5000::Zoro:Slash"
    st = match(player(0, slash, don_active=1, hand=["V:5:5000"], deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "ST32-001")
    _pick(st, ["opt:0", "hand:0:V:5:5000"])
    assert st.player(0).leader_rested and len(st.player(0).hand) == 2


def test_st32_002_oden():
    st = match(player(0, LEADER, don_active=5, deck=["V:1:1000"] * 4), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "ST32-002")
    _pick(st, ["x"])
    assert len(st.player(0).hand) == 1 and st.player(1).characters[0].iid == "x"


def test_st32_003_mihawk():
    st = match(player(0, "VL:5000:::Slash", don_active=6, hand=["V:5:5000::Perona", "V:5:5000::Zoro:Slash", "V:5:5000"]), player(1, OPP))
    play(st, 0, "ST32-003")
    _to_choice(st)
    assert "hand:2:V:5:5000" not in _options(st) and "hand:0:V:5:5000::Perona" in _options(st)
    _pick(st, ["hand:1:V:5:5000::Zoro:Slash"])
    assert "V:5:5000::Zoro:Slash" in [c.card_id for c in st.player(0).characters]
    st = match(player(0, LEADER, hand=["V:2:2000"], deck=["V:1:1000"] * 4, characters=[ch("m", "ST32-003")]), player(1, OPP))
    _attack(st, "m")
    _pick(st, ["hand:0:V:2:2000"])
    assert "V:2:2000" in st.player(0).trash


def test_st32_004_rayleigh():
    st = match(player(0, "VL:5000:::Slash", characters=[ch("r", "ST32-004", summoning_sick=True)]), player(1, OPP))
    assert "rush_character" in keywords(st, 0, "r")
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:2:2000")]))
    play(st, 0, "ST32-004")
    _pick(st, ["x", "y"])
    assert _inst(st, 1, "x").rested and _inst(st, 1, "y").rested


def test_st32_005_zoro():
    st = match(player(0, "VL:5000:::Slash", don_active=1), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST32-005")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and "rush_character" in keywords(st, 0, st.player(0).characters[0].iid)


# ================================================================ ST-33
def test_st33_001_koby():
    st = match(player(0, LEADER, don_active=2, hand=["V:5:5000"], deck=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "ST33-001")
    _pick(st, ["hand:0:V:5:5000"])
    assert st.player(0).hand == ["V:1:1000"]


def test_st33_002_sakazuki():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("s", "ST33-002")]), player(1, OPP, hand=["V:1:1000"] * 6))
    _attack(st, "s")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert len(st.player(1).hand) == 5
    st = match(player(0, LEADER, hand=["V:4:4000:Navy"], characters=[ch("s", "ST33-002", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "s")
    _pick(st, ["hand:0:V:4:4000:Navy"])
    assert "V:4:4000:Navy" in [c.card_id for c in st.player(0).characters]


def test_st33_003_smoker():
    st = match(player(0, LEADER, don_active=2, hand=["V:5:5000"]), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:1:1000")]))
    play(st, 0, "ST33-003")
    _pick(st, ["hand:0:V:5:5000", "x", "y"])
    assert not st.player(1).characters


def test_st33_004_borsalino():
    from battle.engine import effective_play_cost

    st = match(player(0, LEADER, don_active=2, hand=["ST33-004", "V:1:1000"]), player(1, OPP))
    assert effective_play_cost(st, 0, "ST33-004", catalog) == 6
    play(st, 0, "ST33-001")
    _pick(st, ["hand:1:V:1:1000"])
    assert effective_play_cost(st, 0, "ST33-004", catalog) == 3


def test_st33_005_garp():
    st = match(player(0, "VL:5000:Navy", don_active=6, hand=["V:6:8000:Navy", "V:6:8000:Navy:Monkey.D.Garp"]), player(1, OPP))
    play(st, 0, "ST33-005")
    _to_choice(st)
    assert "hand:1:V:6:8000:Navy:Monkey.D.Garp" not in _options(st)
    _pick(st, ["hand:0:V:6:8000:Navy"])
    assert "V:6:8000:Navy" in [c.card_id for c in st.player(0).characters]


# ================================================================ ST-34
def test_st34_001_katakuri():
    st = match(player(0, "VL:5000:Big Mom Pirates", don_active=2, hand=["ST34-005"], characters=[ch("k", "ST34-001")]),
               player(1, OPP, characters=[ch("x", "V:1:2000")]))
    don0 = st.player(0).don_active + st.player(0).don_rested
    st.player(0).characters.append(ch("p", "ST34-005"))
    _attack(st, "p")
    _pick(st, ["don", "x"])
    _drain(st)
    assert st.player(0).don_active + st.player(0).don_rested == don0 - 1 + 2
    st = match(player(0, LEADER, hand=["V:7:8000"], characters=[ch("k", "ST34-001", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "k")
    _pick(st, ["hand:0:V:7:8000"])
    assert "V:7:8000" in [c.card_id for c in st.player(0).characters]


def test_st34_002_cracker():
    st = match(player(0, "VL:5000:Big Mom Pirates", don_active=4), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST34-002")
    _pick(st, ["x"])
    assert st.player(0).don_rested == 4 + 1 and not st.player(1).characters


def test_st34_003_brulee():
    deck = ["V:2:2000:Big Mom Pirates", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST34-003")
    _search_pick(st, ["V:2:2000:Big Mom Pirates"])
    assert "V:2:2000:Big Mom Pirates" in st.player(0).hand


def test_st34_004_linlin():
    st = match(player(0, LEADER, don_active=10, hand=["V:1:1000"], deck=["V:2:2000"] * 4), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "ST34-004")
    _pick(st, ["don", "don", "don", "don", "hand:0:V:1:1000", "x"])
    _drain(st)
    assert len(st.player(0).life) == 5 and power(st, 1, "x") == 0


def test_st34_005_tamago_pekoms():
    st = match(player(0, LEADER, don_active=1, characters=[ch("p", "ST34-005")]), player(1, OPP, characters=[ch("x", "V:1:2000")]))
    _attack(st, "p")
    _pick(st, ["don", "x"])
    assert not st.player(1).characters


# ================================================================ ST-35
def test_st35_001_hack():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:1:2000"), ch("y", "V:1:3000")]))
    play(st, 0, "ST35-001")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_st35_002_lindbergh():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "ST35-002")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_st35_003_karasu():
    st = match(player(0, LEADER, characters=[ch("k", "ST35-003")]), player(1, OPP, hand=["V:1:1000"] * 7))
    _attack(st, "k")
    _drain(st)
    assert len(st.player(0).trash) == 2 and len(st.player(1).hand) == 6
    st = match(player(0, LEADER, characters=[ch("k", "ST35-003")]), player(1, OPP, hand=["V:1:1000"] * 6))
    _attack(st, "k")
    _drain(st)
    assert len(st.player(1).hand) == 6


def test_st35_004_koala():
    st = match(player(0, LEADER, characters=[ch("k", "ST35-004")]), player(1, OPP))
    from battle.engine import effective_character_cost

    assert "blocker" in keywords(st, 0, "k") and effective_character_cost(st, 0, _inst(st, 0, "k"), catalog) == 8
    st = match(player(0, LEADER, don_active=7, don_rested=1, trash=["V:3:4000:Revolutionary Army"]), player(1, OPP))
    play(st, 0, "ST35-004")
    _pick(st, ["leader", "trash:0:V:3:4000:Revolutionary Army"])
    _drain(st)
    assert st.player(0).leader_don == 1 and "V:3:4000:Revolutionary Army" in [c.card_id for c in st.player(0).characters]


def test_st35_005_kuma():
    st = match(player(0, LEADER, characters=[ch("k", "ST35-005")]), player(1, OPP))
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 0, _inst(st, 0, "k"), catalog) == 8
    st = match(player(0, LEADER, don_active=5, don_rested=1, hand=["V:3:4000:Revolutionary Army"]), player(1, OPP))
    play(st, 0, "ST35-005")
    _pick(st, ["leader", "hand:0:V:3:4000:Revolutionary Army"])
    _drain(st)
    assert "V:3:4000:Revolutionary Army" in [c.card_id for c in st.player(0).characters]


# ================================================================ ST-36
def test_st36_001_cavendish():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["V:2:2000"] * 3, characters=[ch("c", "ST36-001", rested=True)]), player(1, OPP))
    life0 = len(st.player(0).life)
    _ko_by_battle(st, "c")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert len(st.player(0).life) == life0 + 1 and st.player(0).life[0] == "V:2:2000"


def test_st36_002_killer():
    st = match(player(0, "VL:5000:Kid Pirates", don_active=4, deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "ST36-002")
    _drain(st)
    assert len(st.player(0).life) == 5
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "ST36-002")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST36-002"]


def test_st36_003_apoo():
    st = match(player(0, "VL:5000:Supernovas"), player(1, OPP))
    take_trigger(st, 0, "ST36-003")
    _drain(st)
    st.turn_seat = 0
    assert power(st, 0, "leader") == 7000


def test_st36_004_bartolomeo():
    st = match(player(0, LEADER, don_active=1, hand=["V:1:1000", "V:2:2000:Supernovas"], deck=["V:3:3000"] * 3), player(1, OPP))
    play(st, 0, "ST36-004")
    _to_choice(st)
    assert _options(st) == ["hand:1:V:2:2000:Supernovas"]
    _pick(st, ["hand:1:V:2:2000:Supernovas"])
    assert st.player(0).hand == ["V:1:1000", "V:3:3000", "V:3:3000"]


def test_st36_005_kid():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("k", "ST36-005")]), player(1, OPP))
    st.player(0).life_face = [True, False, False]
    _opp_attacks(st)
    _to_choice(st)
    assert _options(st) == ["life:top"]
    _pick(st, ["life:top"])
    assert st.attack.target_iid == "k" and st.player(0).life_face[0] is False
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, don_rested=1, characters=[ch("k", "ST36-005")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["life:bottom"])
    assert st.player(0).life_face[-1] is True and st.player(0).leader_don == 1


# ================================================================ ST-37
def test_st37_001_luffy_leader_draw_then_trash_to_7():
    st = match(player(0, "ST37-001", hand=["V:1:1000"] * 6, deck=[f"V:{i}:1000" for i in range(1, 11)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).hand) == 8
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert len(st.player(0).hand) == 7


def test_st37_001_luffy_leader_alabasta_only_deck():
    from battle.engine import validate_battle_deck

    err = validate_battle_deck("ST37-001", {"ST22-002": 4}, catalog)
    assert err and "Alabasta" in err
    assert validate_battle_deck("ST37-001", {"ST37-006": 4}, catalog) == "Main deck must contain exactly 50 cards."


def test_st37_006_ace():
    st = match(player(0, LEADER, don_active=8), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "ST37-006")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000 and "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_st37_007_luffy():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("l", "ST37-007")]),
               player(1, OPP, characters=[ch("x", "V:1:10000"), ch("y", "V:1:11000")]))
    assert "rush" in keywords(st, 0, "l")
    assert _activate(st, "l")
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _to_choice(st)
    assert "y" not in _options(st)
    choose(st, 0, "x")
    from battle.engine import inst_effects_negated

    assert inst_effects_negated(st.player(1), "x")


def test_st37_015_minnow():
    st = match(player(0, LEADER, don_active=1, hand=["ST37-015"], characters=[ch("a", "V:1:1000:Alabasta")]), player(1, OPP), turn_seat=1)
    _counter(st, "ST37-015")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, hand=["ST37-015"], characters=[ch("a", "V:1:1000")]), player(1, OPP), turn_seat=1)
    _counter(st, "ST37-015")
    _drain(st)
    assert power(st, 0, "leader") == 5000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    take_trigger(st, 0, "ST37-015")
    _pick(st, ["x"])
    assert not st.player(1).characters and "V:1:5000" in st.player(1).trash


# ================================================================ ST-38
def test_st38_001_crocodile_leader():
    st = match(player(0, "ST38-001", hand=["V:5:5000"], deck=["V:1:1000"] * 3), player(1, OPP))
    _attack(st, "leader")
    _pick(st, ["hand:0:V:5:5000"])
    assert st.player(0).hand == ["V:1:1000"]
    st = match(player(0, "ST38-001", deck=["V:1:1000"] * 3, characters=[ch("a", f"V:3:3000:{BW}"), ch("b", f"V:2:2000:{BW}")]), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    assert _options(st) == ["a"]
    _pick(st, ["a"])
    assert [c.iid for c in st.player(0).characters] == ["b"] and st.player(0).hand == ["V:1:1000"]


def test_st38_004_goldenweek():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST38-004")
    _pick(st, ["x"])
    assert "V:2:2000" in st.player(1).hand
    st = match(player(0, LEADER, characters=[ch("g", "ST38-004", rested=True)]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    _ko_by_battle(st, "g")
    _pick(st, ["x"])
    assert "V:2:2000" in st.player(1).hand


def test_st38_008_mr0():
    st = match(player(0, LEADER, don_active=7, trash=[f"V:5:5000:{BW}"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST38-008")
    _pick(st, ["opt:1", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, trash=[f"V:5:5000:{BW}"], characters=[ch("m", "ST38-008", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "m")
    _pick(st, ["opt:0", f"trash:0:V:5:5000:{BW}"])
    _drain(st)
    assert f"V:5:5000:{BW}" in [c.card_id for c in st.player(0).characters]


def test_st38_015_fishbait():
    st = match(player(0, f"VL:5000:{BW}", don_active=1), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST38-015")
    _pick(st, ["opt:1", "x"])
    assert st.player(1).deck[-1] == "V:2:2000"
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST38-015")
    _drain(st)
    assert st.player(1).characters
    st = match(player(0, LEADER, don_active=1, hand=["ST38-015"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST38-015")
    _drain(st)
    assert power(st, 0, "leader") == 8000

