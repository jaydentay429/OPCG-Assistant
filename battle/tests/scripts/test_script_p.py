"""Promotion (P-) cards and PRB01-001 run in script mode."""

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
    _options,
    _pick,
    _search_pick,
    _to_choice,
)
from test_script_op01_blue_purple import _look_to_bottom
from test_script_op03_blue_purple import _hit
from test_script_st01_10 import _cids, _don_total, _leader_act, _opp_attacks
from test_script_st11_20 import _look_keep
from test_script_st21_38_a import _opp_effect_ko

from battle.engine import effective_character_cost, effects_negated_now

LEADER = "VL:5000"
OPP = "VL:5000"
SHC = "Straw Hat Crew"
UNSUPPORTED: set[str] = set()


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _battle_ko(st, target, attacker_card="V:9:20000"):
    """The opponent attacks ``target`` (seat 0, rested) with a big Character."""
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", attacker_card))
    attack_unblocked(st, 1, "big", target)
    _drain(st)


def _alive(st, seat, iid):
    return any(c.iid == iid for c in st.player(seat).characters)


def _blocker_ok(st):
    return any(a["type"] == "block" and a.get("blocker_iid") for a in legal_actions(st, 1, catalog))


def test_all_p_ready():
    for cid in ("P-001", "P-002", "P-149", "P-162", "PRB01-001"):
        assert ready(cid), cid
    for cid in UNSUPPORTED:
        assert not ready(cid), cid


def test_p_001_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "P-001", don_attached=2)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "l")


def test_p_002_i_smell_adventure():
    st = match(player(0, LEADER, don_active=1, hand=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "P-002")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "P-002")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_p_003_kid():
    st = match(player(0, LEADER, characters=[ch("k", "P-003", don_attached=2)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "k")


def test_p_004_crocodile():
    st = match(player(0, LEADER, characters=[ch("c", "P-004", don_attached=1)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")
    st = match(player(0, LEADER, characters=[ch("c", "P-004")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "c")


def test_p_005_kaido():
    st = match(player(0, LEADER, don_active=2, characters=[ch("k", "P-005")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["don", "don"])
    _drain(st)
    assert "banish" in keywords(st, 0, "k")


def test_p_006_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "P-006", don_attached=2)]), player(1, OPP))
    assert power(st, 0, "l") == 7000


def test_p_007_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "P-007", don_attached=1, rested=True)]), player(1, OPP))
    _battle_ko(st, "l", "V:9:20000::Strike:Strike")
    assert _alive(st, 0, "l")
    st = match(player(0, LEADER, characters=[ch("l", "P-007", don_attached=1, rested=True)]), player(1, OPP))
    _battle_ko(st, "l", "V:9:20000::Slash:Slash")
    assert not _alive(st, 0, "l")


def test_p_008_yamato():
    st = match(player(0, LEADER, characters=[ch("y", "P-008")]), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("z", "V:3:3000")]))
    assert _activate(st, "y")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "z").rested


def test_p_009_law():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, hand=["V:1:1000"] * 6))
    play(st, 0, "P-009")
    _drain(st)
    assert len(st.player(1).hand) == 7 and len(st.player(1).life) == 3
    st = match(player(0, LEADER, don_active=6), player(1, OPP, hand=["V:1:1000"] * 5))
    play(st, 0, "P-009")
    _drain(st)
    assert len(st.player(1).life) == 4


def test_p_010_kaido():
    st = match(player(0, LEADER, characters=[ch("k", "P-010")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _don_total(st, 0) >= 1


def test_p_011_uta_leader():
    st = match(player(0, "P-011", don_active=1, characters=[ch("v", "V:1:1000"), ch("e", "P-017")]), player(1, OPP))
    assert _leader_act(st)
    _pick(st, ["don"])
    _to_choice(st)
    assert "e" not in _options(st)
    _pick(st, ["v"])
    assert power(st, 0, "v") == 3000


def test_p_013_gordon():
    st = match(player(0, LEADER, characters=[ch("g", "P-013")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "g")
    _pick(st, ["x"])
    _drain(st)
    assert power(st, 1, "x") == 2000 and st.player(0).deck[-1] == "P-013"


def test_p_014_koby():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "P-014")
    _drain(st)
    assert "P-014" in _cids(st, 0)


def test_p_017_law():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "P-017")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_p_018_bartolomeo():
    st = match(player(0, LEADER, characters=[ch("b", "P-018")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_p_019_bepo():
    st = match(player(0, LEADER, characters=[ch("b", "P-019", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:3000"), ch("y", "V:1:4000")]))
    _attack(st, "b")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert not _alive(st, 1, "x")


def test_p_020_helmeppo():
    st = match(player(0, LEADER, don_active=1), player(1, OPP))
    play(st, 0, "P-020")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_p_024_king_of_the_pirates():
    st = match(player(0, LEADER, don_active=2, characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000")]), player(1, OPP))
    play(st, 0, "P-024")
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "P-024")
    _pick(st, ["leader"])
    st.turn_seat = 0
    assert power(st, 0, "leader") == 6000


def test_p_025_smoker():
    st = match(player(0, LEADER, characters=[ch("s", "P-025", don_attached=1, rested=True)]), player(1, OPP))
    _battle_ko(st, "s", "V:9:20000::Slash:Slash")
    assert _alive(st, 0, "s")
    st = match(player(0, LEADER, characters=[ch("s", "P-025", don_attached=1, rested=True)]), player(1, OPP))
    _battle_ko(st, "s", "V:9:20000::Special:Special")
    assert not _alive(st, 0, "s")
    st = match(player(0, LEADER, characters=[ch("s", "P-025", don_attached=1, rested=True)]), player(1, OPP, leader_don=9))
    st.turn_seat = 1
    attack_unblocked(st, 1, "leader", "s")
    _drain(st)
    assert not _alive(st, 0, "s")


def test_p_026_morgan():
    st = match(player(0, LEADER, characters=[ch("m", "P-026")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "m")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 2


def test_p_027_general_franky():
    st = match(player(0, LEADER, characters=[ch("f", "P-027"), ch("a", "V:1:3000"), ch("b", "V:1:4000")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "a") == 4000 and power(st, 0, "b") == 4000
    st.turn_seat = 0
    assert power(st, 0, "a") == 3000


def test_p_028_ace():
    st = match(player(0, LEADER, characters=[ch("a", "P-028")]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "a")


def test_p_029_bartolomeo():
    st = match(player(0, LEADER, characters=[ch("b", "P-029"), ch("f", "V:1:1000:FILM", rested=True), ch("b2", "P-018", rested=True)]),
               player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _to_choice(st)
    _pick(st, ["f"])
    _drain(st)
    assert not _inst(st, 0, "f").rested and _inst(st, 0, "b").rested and _inst(st, 0, "b2").rested


def test_p_030_jinbe():
    st = match(player(0, LEADER, characters=[ch("j", "P-030", rested=True)]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    _battle_ko(st, "j")
    _pick(st, ["x"])
    _drain(st)
    assert not _alive(st, 1, "x") and "V:3:3000" in st.player(1).deck


def test_p_031_uta():
    st = match(player(0, LEADER, don_active=5), player(1, OPP))
    play(st, 0, "P-031")
    _drain(st)
    assert st.player(0).don_rested == 6


def test_p_032_sengoku():
    st = match(player(0, LEADER, characters=[ch("s", "P-032", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3


def test_p_033_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "P-033")]), player(1, OPP))
    assert _activate(st, "l")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).deck[-1] == "P-033"


def test_p_034_sanji():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("s", "P-034", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "s") == 7000


def test_p_035_luffy():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("l", "P-035", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:1:1000", cost_mod=-1)]))
    _attack(st, "l")
    _pick(st, ["hand:0:V:1:1000", "x"])
    _drain(st)
    assert not st.player(1).characters


def test_p_036_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "P-036")]), player(1, OPP))
    _attack(st, "l")
    _to_choice(st)
    choose(st, 0, "life:top")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "l") == 5000 and power(st, 0, "leader") == 6000


def test_p_037_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "P-037"), ch("a", "V:1:1000", rested=True)]), player(1, OPP))
    _attack(st, "l")
    _drain(st)
    assert power(st, 0, "l") == 5000
    st = match(player(0, LEADER, characters=[ch("l", "P-037")]), player(1, OPP))
    _attack(st, "l")
    _drain(st)
    assert power(st, 0, "l") == 4000


def test_p_038_law():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "P-038")
    _pick(st, ["x"])
    _drain(st)
    assert st.player(0).leader_rested and not st.player(1).characters


def test_p_039_bellamy():
    st = match(player(0, LEADER, life=[], characters=[ch("b", "P-039", don_attached=2)]), player(1, OPP))
    assert power(st, 0, "b") == 10000 and "banish" in keywords(st, 0, "b")


def test_p_040_kaido():
    st = match(player(0, LEADER, characters=[ch("k", "P-040", rested=True)]), player(1, OPP, don_active=10))
    _battle_ko(st, "k", "V:9:30000")
    assert _alive(st, 0, "k")
    st = match(player(0, LEADER, characters=[ch("k", "P-040", rested=True)]), player(1, OPP, don_active=9))
    _battle_ko(st, "k", "V:9:30000")
    assert not _alive(st, 0, "k")


def test_p_042_zoro():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "P-042")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_p_043_luffy():
    st = match(player(0, LEADER, don_active=7), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "P-043")
    _pick(st, ["x"])
    assert "V:3:3000" in st.player(1).hand


def test_p_044_sabo():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 4, characters=[ch("s", "P-044", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "s") == 7000
    st.player(0).hand.append("V:1:1000")
    assert power(st, 0, "s") == 5000


def test_p_045_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "P-045")]), player(1, OPP))
    assert "banish" in keywords(st, 0, "z")


def test_p_046_yamato():
    st = match(player(0, LEADER, don_active=1, hand=["V:1:1000", "V:2:2000"], deck=["V:3:3000"] * 10), player(1, OPP))
    play(st, 0, "P-046")
    _drain(st)
    assert st.player(0).hand == ["V:3:3000", "V:3:3000"] and st.player(0).deck[-2:] in (["V:1:1000", "V:2:2000"], ["V:2:2000", "V:1:1000"])


def test_p_047_luffy_leader():
    st = match(player(0, "P-047", leader_don=1, hand=["V:1:1000"] * 3), player(1, OPP))
    _attack(st, "leader")
    _drain(st)
    assert len(st.player(0).hand) == 4


def test_p_048_arlong():
    st = match(player(0, LEADER, characters=[ch("a", "P-048", don_attached=1)]), player(1, OPP, hand=["V:1:1000", "V:2:2000"]))
    _attack(st, "a")
    _drain(st)
    assert len(st.player(1).hand) == 1


def test_p_049_usopp():
    st = match(player(0, LEADER, don_active=2, deck=[f"V:{i}:1000" for i in range(1, 11)]), player(1, OPP))
    play(st, 0, "P-049")
    _look_to_bottom(st)
    assert st.player(0).deck[0] == "V:6:1000" and len(st.player(0).deck) == 10


def test_p_050_sanji():
    st = match(player(0, LEADER, characters=[ch("s", "P-050", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "s") == 7000 and "blocker" in keywords(st, 0, "s")


def test_p_051_shanks():
    st = match(player(0, LEADER, hand=["V:1:1000", "V:2:2000"], characters=[ch("s", "P-051")]), player(1, OPP))
    _attack(st, "s")
    _to_choice(st)
    for _ in range(4):
        pc = st.pending_choice
        if pc is None:
            break
        hand_opts = [o for o in pc.options if o.startswith("hand:")]
        choose(st, 0, hand_opts[0] if hand_opts else pc.options[-1])
        _to_choice(st)
    _drain(st)
    assert power(st, 0, "s") == 9000 + 1000 * len(st.player(0).trash) and st.player(0).trash


def test_p_052_mihawk():
    st = match(player(0, LEADER, characters=[ch("m", "P-052", don_attached=1, rested=True)]), player(1, OPP))
    _battle_ko(st, "m", "V:9:20000::Slash:Slash")
    assert _alive(st, 0, "m")


def test_p_053_nami():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "P-053")
    _pick(st, ["x"])
    assert "V:3:3000" in st.player(1).hand


def test_p_054_garp():
    st = match(player(0, LEADER, characters=[ch("g", "P-054", don_attached=1, rested=True)]), player(1, OPP))
    _battle_ko(st, "g", "V:9:20000::Strike:Strike")
    assert _alive(st, 0, "g")


def test_p_055_luffy():
    st = match(player(0, LEADER, don_active=4, hand=["V:1:1000", "V:2:2000"]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:5:5000")]))
    play(st, 0, "P-055")
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")  # only 2 cards in hand, so the second trash follows
    _to_choice(st)
    assert not st.player(0).hand and st.pending_choice is not None and st.pending_choice.seat == 1
    choose(st, 1, "x")
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["y"] and st.player(1).deck[-1] == "V:3:3000"


def test_p_056_zoro():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "P-056")
    _pick(st, ["don", "don", "x"])
    assert "V:5:5000" in st.player(1).hand


def test_p_057_fleeting_lullaby():
    st = match(player(0, "ST11-001", don_active=3), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    play(st, 0, "P-057")
    _pick(st, ["x"])
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    play(st, 0, "P-057")
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 1, "x").rested


def test_p_058_where_the_wind_blows():
    st = match(player(0, "ST11-001", don_active=2, characters=[ch("f", "V:1:1000:FILM", rested=True)]), player(1, OPP))
    play(st, 0, "P-058")
    _drain(st)
    assert _inst(st, 0, "f").rested
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "f").rested
    st = match(player(0, LEADER, characters=[ch("f", "V:1:1000:FILM", rested=True)]), player(1, OPP))
    take_trigger(st, 0, "P-058")
    _drain(st)
    assert not _inst(st, 0, "f").rested


def test_p_059_worlds_continuation():
    st = match(player(0, "VL:5000::Uta", don_active=2, hand=["P-059"], characters=[ch("a", "V:1:1000"), ch("b", "V:2:2000")]),
               player(1, OPP), turn_seat=1)
    _counter(st, "P-059")
    _to_choice(st)
    choose(st, 0, "a")
    _to_choice(st)
    choose(st, 0, "b")
    _to_choice(st)
    choose(st, 0, "leader")
    _drain(st)
    assert sorted(st.player(0).hand) == ["V:1:1000", "V:2:2000"] and power(st, 0, "leader") == 9000


def test_p_059_stop_after_one():
    st = match(player(0, "VL:5000::Uta", don_active=2, hand=["P-059"], characters=[ch("a", "V:1:1000"), ch("b", "V:2:2000")]),
               player(1, OPP), turn_seat=1)
    _counter(st, "P-059")
    _to_choice(st)
    choose(st, 0, "a")
    _to_choice(st)
    choose(st, 0, None)
    _to_choice(st)
    choose(st, 0, "leader")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"] and power(st, 0, "leader") == 7000


def test_p_059_needs_uta_leader():
    st = match(player(0, LEADER, don_active=2, hand=["P-059"], characters=[ch("a", "V:1:1000")]), player(1, OPP), turn_seat=1)
    _counter(st, "P-059")
    _drain(st)
    assert _cids(st, 0) == ["V:1:1000"] and power(st, 0, "leader") == 5000


def test_p_060_tot_musica():
    st = match(player(0, "ST11-001", don_active=2), player(1, OPP, don_active=3))
    play(st, 0, "P-060")
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(0).leader_rested and st.player(1).don_rested == 2


def test_p_062_hody_hyouzou():
    st = match(player(0, LEADER, characters=[ch("h", "P-062")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "h")
    _pick(st, ["x"])
    _drain(st)
    assert _inst(st, 1, "x").rested and power(st, 0, "h") == 7000 and len(st.player(0).life) == 3


def test_p_063_jinbe():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "P-063")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_p_065_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "P-065")]), player(1, OPP, characters=[ch("x", "V:1:1000", cost_mod=-1)]))
    _attack(st, "c")
    _drain(st)
    assert power(st, 0, "c") == 6000


def test_p_066_hancock():
    st = match(player(0, LEADER, characters=[ch("h", "P-066"), ch("k", "V:1:1000:Kuja Pirates")]), player(1, OPP))
    assert power(st, 0, "k") == 2000 and power(st, 0, "h") == 6000


def test_p_067_kid():
    st = match(player(0, LEADER, characters=[ch("k", "P-067", rested=True), ch("a", "V:1:1000", rested=True)]), player(1, OPP, leader_don=1))
    st.turn_seat = 1
    targets = {a.get("target_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "attack"}
    assert targets == {"k"}


def test_p_068_sanji():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 10, characters=[ch("s", "P-068")]), player(1, OPP))
    assert _activate(st, "s")
    _look_keep(st)
    assert "P-068" in st.player(0).trash


def test_p_069_koala():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("k", "P-069")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_p_070_carrot():
    st = match(player(0, LEADER, characters=[ch("c", "P-070")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_p_071_marco():
    st = match(player(0, LEADER, characters=[ch("m", "P-071", rested=True)]), player(1, OPP))
    _battle_ko(st, "m")
    _drain(st)
    assert "P-071" in st.player(0).hand


def test_p_072_ryuma():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "P-072")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER, characters=[ch("r", "P-072", rested=True)]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    _battle_ko(st, "r")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_p_073_sabo():
    st = match(player(0, LEADER, characters=[ch("s", "P-073")]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["life:top"])
    _drain(st)
    assert power(st, 0, "s") == 6000


def test_p_074_ace():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 10, characters=[ch("a", "P-074")]), player(1, OPP))
    assert _activate(st, "a")
    _look_keep(st)
    assert "P-074" in st.player(0).hand


def test_p_075_luffy():
    st = match(player(0, LEADER, don_active=7, don_rested=1), player(1, OPP))
    play(st, 0, "P-075")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("l", "P-075"), ch("b", "V:8:8000")]), player(1, OPP))
    _attack(st, "l")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert len(st.player(0).trash) == 1


def test_p_076_sakazuki_leader():
    st = match(player(0, "P-076", hand=["V:1:1000:Navy", "V:1:1000"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _leader_act(st)
    _to_choice(st)
    assert "hand:1:V:1:1000" not in _options(st)
    _pick(st, ["hand:0:V:1:1000:Navy", "x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 4


def test_p_077_ulti():
    st = match(player(0, LEADER, don_active=5, stages=[ch("s", "OP03-075", rested=True)], characters=[ch("u", "P-077")]), player(1, OPP))
    st.player(0).don_active = 8
    play(st, 0, "OP02-120")
    _pick(st, ["don", "don"])
    _drain(st)
    # 8 DON on the field, 2 returned, then 1 added rested; the purple Stage is set active.
    assert _don_total(st, 0) == 7 and not st.player(0).stages[0].rested


def test_p_082_crocodile():
    st = match(player(0, "VL:5000:Cross Guild", don_active=5), player(1, OPP, characters=[ch("x", "V:1:2000"), ch("y", "V:1:3000")]))
    play(st, 0, "P-082")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:1:2000"
    st = match(player(0, "VL:5000:Navy", don_active=5), player(1, OPP, characters=[ch("x", "V:1:2000")]))
    play(st, 0, "P-082")
    _drain(st)
    assert st.player(1).characters


def test_p_083_shanks():
    st = match(player(0, LEADER, hand=["V:1:1000", "VE:1:"], characters=[ch("s", "P-083", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "s")
    _to_choice(st)
    assert not any("VE:" in o for o in _options(st))
    _pick(st, ["hand:0:V:1:1000", "x"])
    _drain(st)
    assert power(st, 1, "x") == 4000 and len(st.player(0).hand) == 2


def _can_attack(st, seat, iid):
    return any(a["type"] == "attack" and a.get("attacker_iid") == iid for a in legal_actions(st, seat, catalog))


def test_p_084_buggy_cost_3_or_4_cannot_attack():
    st = match(player(0, "VL:5000::Buggy", characters=[ch("b", "P-084"), ch("x", "V:3:3000"), ch("y", "V:2:2000")]),
               player(1, OPP, characters=[ch("o4", "V:4:4000"), ch("o5", "V:5:5000")]))
    assert not _can_attack(st, 0, "b") and not _can_attack(st, 0, "x") and _can_attack(st, 0, "y")
    st.turn_seat = 1
    assert not _can_attack(st, 1, "o4") and _can_attack(st, 1, "o5")
    # Without a [Buggy] Leader only Buggy himself cannot attack.
    st = match(player(0, LEADER, characters=[ch("b", "P-084"), ch("x", "V:3:3000")]), player(1, OPP))
    assert not _can_attack(st, 0, "b") and _can_attack(st, 0, "x")


def test_p_084_buggy_on_play():
    st = match(player(0, LEADER, don_active=7, hand=["P-084", "V:6:6000:Cross Guild", "V:7:7000:Cross Guild"]), player(1, OPP))
    play(st, 0, "P-084")
    _to_choice(st)
    assert _options(st) == ["hand:0:V:6:6000:Cross Guild"]
    _pick(st, ["hand:0:V:6:6000:Cross Guild"])
    assert "V:6:6000:Cross Guild" in _cids(st, 0)


def test_p_085_bonney():
    st = match(player(0, "VL:5000:Supernovas", don_active=5), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "P-085")
    _pick(st, ["x"])
    _drain(st)
    assert "V:4:4000" in st.player(1).life


def test_p_086_law_leader():
    st = match(player(0, "P-086", don_active=3, hand=["V:4:4000:Heart Pirates", "V:4:4000"], characters=[ch("a", "V:1:3000")]),
               player(1, OPP))
    assert _leader_act(st)
    _pick(st, ["don", "don", "don", "a"])
    _to_choice(st)
    assert not any(o.endswith(":V:4:4000") for o in _options(st))
    _pick(st, ["hand:0:V:4:4000:Heart Pirates"])
    assert "V:4:4000:Heart Pirates" in _cids(st, 0) and st.player(0).deck[-1] == "V:1:3000"


def test_p_088_law():
    st = match(player(0, "VL:5000:Supernovas", life=["V:1:1000"] * 2), player(1, OPP, life=["V:1:1000"] * 2))
    take_trigger(st, 0, "P-088")
    _drain(st)
    assert "P-088" in _cids(st, 0)
    st = match(player(0, "VL:5000:Supernovas"), player(1, OPP))
    take_trigger(st, 0, "P-088")
    _drain(st)
    assert "P-088" not in _cids(st, 0)


def test_p_090_smoothie():
    st = match(player(0, LEADER, don_active=1, hand=["V:3:3000:Big Mom Pirates", "V:5:5000:Big Mom Pirates"],
                      characters=[ch("s", "P-090", rested=True)]), player(1, OPP, don_active=3))
    _battle_ko(st, "s")
    _to_choice(st)
    _pick(st, ["don"])
    _to_choice(st)
    assert not any("V:5:5000" in o for o in _options(st))
    _pick(st, ["hand:0:V:3:3000:Big Mom Pirates"])
    assert "V:3:3000:Big Mom Pirates" in _cids(st, 0)


def test_p_091_shirahoshi():
    st = match(player(0, LEADER, don_active=4, hand=["V:5:5000:Neptunian", "V:5:5000"]), player(1, OPP))
    play(st, 0, "P-091")
    _pick(st, ["hand:0:V:5:5000:Neptunian"])
    assert "V:5:5000:Neptunian" in _cids(st, 0)
    n = next(c.iid for c in st.player(0).characters if c.card_id == "V:5:5000:Neptunian")
    s = next(c.iid for c in st.player(0).characters if c.card_id == "P-091")
    _inst(st, 0, s).summoning_sick = False
    assert _activate(st, s)
    _pick(st, [n])
    assert "rush_character" in keywords(st, 0, n)


def test_p_092_koby():
    st = match(player(0, "VL:5000:Navy", characters=[ch("k", "P-092")]), player(1, OPP))
    _attack(st, "k")
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st.turn_seat = 1
    assert power(st, 0, "k") == 4000


def test_p_093_law():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, don_active=4))
    play(st, 0, "P-093")
    _drain(st)
    assert _don_total(st, 0) == 5


def test_p_094_zoro():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:2:2000", rested=True)]))
    play(st, 0, "P-094")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_p_095_sanji():
    st = match(player(0, LEADER, hand=["VE:1:", "V:1:1000"], characters=[ch("s", "P-095")]), player(1, OPP))
    _opp_attacks(st)
    _to_choice(st)
    assert "hand:1:V:1:1000" not in _options(st)
    _pick(st, ["hand:0:VE:1:", "leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_p_097_shanks():
    st = match(player(0, LEADER, don_active=10, characters=[ch("a", "V:1:5000")]), player(1, OPP, characters=[ch("b", "ST21-007")]))
    play(st, 0, "P-097")
    _drain(st)
    _attack(st, "a")
    _drain(st)
    assert not _blocker_ok(st)


def test_p_098_buggy():
    st = match(player(0, LEADER, don_active=10), player(1, OPP))
    play(st, 0, "P-098")
    _drain(st)
    assert "P-098" not in _cids(st, 0) and st.player(0).deck[-1] == "P-098"
    chars = [ch(f"c{i}", "V:5:5000") for i in range(4)]
    st = match(player(0, LEADER, don_active=10, characters=chars), player(1, OPP))
    play(st, 0, "P-098")
    _drain(st)
    assert "P-098" in _cids(st, 0)


def test_p_099_luffy():
    st = match(player(0, LEADER, don_active=10, characters=[ch("l", "P-099")]), player(1, OPP))
    _attack(st, "l")
    _pick(st, ["don"] * 10)
    _drain(st)
    assert not _inst(st, 0, "l").rested


def test_p_100_teach():
    st = match(player(0, LEADER, characters=[ch("t", "P-100")]), player(1, OPP, characters=[ch("x", "ST01-013", don_attached=1)]))
    _attack(st, "t")
    _drain(st)
    assert st.player(1).leader_effects_negated and effects_negated_now(st, 1, "x", catalog)


def test_p_101_chopper():
    st = match(player(0, LEADER, don_active=4, don_rested=1), player(1, OPP))
    play(st, 0, "P-101")
    _drain(st)
    assert st.player(0).leader_don == 1


def test_p_102_nami():
    st = match(player(0, f"VL:5000:{SHC}", don_active=4, don_rested=2), player(1, OPP))
    play(st, 0, "P-102")
    _drain(st)
    assert st.player(0).don_active == 2


def test_p_103_ace():
    st = match(player(0, LEADER, don_active=4, don_rested=1, deck=["V:1:1000", "V:2:2000"] + ["V:3:3000"] * 5), player(1, OPP))
    play(st, 0, "P-103")
    for _ in range(6):
        _to_choice(st)
        pc = st.pending_choice
        if pc is None:
            break
        choose(st, pc.seat, pc.options[0])
    _drain(st)
    assert not st.player(0).hand and st.player(0).leader_don == 1


def test_p_104_shanks():
    st = match(player(0, LEADER, don_active=10, characters=[ch("s", "P-104", cost_mod=-2)]), player(1, OPP))
    _opp_effect_ko(st, "s")
    assert _alive(st, 0, "s")


def test_p_105_sabo():
    st = match(player(0, "VL:5000:Revolutionary Army", characters=[ch("s", "P-105")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s") and effective_character_cost(st, 0, _inst(st, 0, "s"), catalog) == 8
    st = match(player(0, LEADER, don_active=4, don_rested=1), player(1, OPP))
    play(st, 0, "P-105")
    _pick(st, ["life:top", "leader"])
    _drain(st)
    assert st.player(0).leader_don == 1 and len(st.player(0).life) == 3


def test_p_106_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "P-106"), ch("e", "V:1:1000:Egghead", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["e"])
    _drain(st)
    assert not _inst(st, 0, "e").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    take_trigger(st, 0, "P-106")
    _pick(st, ["x"])
    _drain(st)
    assert not st.player(1).characters and len(st.player(0).hand) == 1


def test_p_107_roger():
    st = match(player(0, LEADER, don_active=10), player(1, OPP))
    play(st, 0, "P-107")
    _drain(st)
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000


def test_p_108_luffy():
    st = match(player(0, LEADER, don_rested=2, characters=[ch("l", "P-108", rested=True)]), player(1, OPP))
    _battle_ko(st, "l")
    _drain(st)
    assert st.player(0).don_active == 2


def test_p_109_ace():
    st = match(player(0, LEADER, don_active=5, don_rested=1, deck=["V:1:1000"] * 10), player(1, OPP))
    play(st, 0, "P-109")
    _look_keep(st)
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(0).leader_don == 1


def test_p_111_robin():
    st = match(player(0, LEADER, don_active=1, characters=[ch("r", "P-111"), ch("s", f"V:1:1000:{SHC}")]), player(1, OPP))
    _opp_effect_ko(st, "s", "yes", "don")
    _drain(st)
    assert _alive(st, 0, "s")


def test_p_112_nami():
    st = match(player(0, "VL:5000::Nami", don_active=5, don_rested=1, hand=["V:2:2000"]), player(1, OPP))
    play(st, 0, "P-112")
    _pick(st, ["leader", "hand:0:V:2:2000"])
    _drain(st)
    assert st.player(0).leader_don == 1 and "V:2:2000" in _cids(st, 0)
    # Not a [Nami] Leader: neither part happens (note in the script).
    st = match(player(0, "VL:5000::Zoro", don_active=5, don_rested=1, hand=["V:2:2000"]), player(1, OPP))
    play(st, 0, "P-112")
    _drain(st)
    assert st.player(0).leader_don == 0 and "V:2:2000" in st.player(0).hand


def test_p_113_bonney():
    st = match(player(0, LEADER, characters=[ch("b", "P-113", don_attached=2)]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "b") and power(st, 0, "b") == 6000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "P-113")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_p_114_zoro():
    st = match(player(0, LEADER, don_active=1, characters=[ch("z", "P-114", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "z").rested
    st = match(player(0, LEADER, characters=[ch("z", "P-114", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 0, "z").rested


def test_p_115_hancock():
    st = match(player(0, LEADER, don_active=6, don_rested=1), player(1, OPP))
    play(st, 0, "P-115")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1
    st = match(player(0, LEADER, hand=["ST07-007", "V:2:2000"]), player(1, OPP))
    take_trigger(st, 0, "P-115")
    _to_choice(st)
    assert not any("V:2:2000" in o for o in _options(st))
    _pick(st, ["hand:0:ST07-007"])
    assert "ST07-007" in _cids(st, 0)


def test_p_116_robin():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 7, hand=["V:2:2000"], characters=[ch("r", "P-116", rested=True)]), player(1, OPP))
    _battle_ko(st, "r")
    _pick(st, ["hand:0:V:2:2000"])
    _drain(st)
    assert len(st.player(0).hand) == 1 and "V:2:2000" in st.player(0).trash


def test_p_117_nami_leader_mill_and_deckout_win():
    st = match(player(0, "P-117", leader_don=1, deck=["V:1:5000"] * 30), player(1, OPP))
    _hit(st, "leader")
    assert len(st.player(0).deck) == 29 and len(st.player(1).life) == 3
    from battle.rules.checkpoints import rule_process

    st.player(0).deck = []
    rule_process(st)
    assert st.status == "finished" and st.winner_seat == 0


def test_p_117_nami_leader_east_blue_only_deck():
    from battle.engine import validate_battle_deck

    err = validate_battle_deck("P-117", {"ST22-002": 4}, catalog)
    assert err and "East Blue" in err
    assert validate_battle_deck("P-117", {"OP04-041": 4}, catalog) == "Main deck must contain exactly 50 cards."


def test_p_118_lilith():
    st = match(player(0, "VL:5000:Egghead", don_active=6, hand=["V:5:5000:Egghead", "ST07-007", "V:5:5000"]), player(1, OPP))
    play(st, 0, "P-118")
    _to_choice(st)
    opts = _options(st)
    assert any("Egghead" in o for o in opts) and any("ST07-007" in o for o in opts) and not any(o.endswith(":V:5:5000") for o in opts)
    _pick(st, [next(o for o in opts if "Egghead" in o)])


def test_p_120_sanji():
    st = match(player(0, LEADER, don_active=4, characters=[ch("a", "V:1:9000")]), player(1, OPP))
    st.player(0).hand.append("P-120")
    assert not any(a.get("type") == "play_card" and st.player(0).hand[a["hand_index"]] == "P-120" for a in legal_actions(st, 0, catalog))
    attack_unblocked(st, 0, "a", "leader")
    _drain(st)
    assert any(a.get("type") == "play_card" and st.player(0).hand[a["hand_index"]] == "P-120" for a in legal_actions(st, 0, catalog))


def test_p_121_brook():
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "P-121")
    _drain(st)
    assert len(st.player(0).trash) == 3
    st = match(player(0, LEADER, characters=[ch("b", "P-121", rested=True)]), player(1, OPP, hand=["V:1:1000"] * 3))
    _battle_ko(st, "b")
    _drain(st)
    assert len(st.player(1).hand) == 1


def test_p_135_luffy():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "P-135")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_p_136_usopp():
    st = match(player(0, f"VL:5000:{SHC}", don_rested=1, characters=[ch("u", "P-136")]), player(1, OPP))
    assert _activate(st, "u")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_p_137_sanji():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("s", "P-137")]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "s")
    _attack(st, "s")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_p_138_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "P-138")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 6000


def test_p_139_nami():
    st = match(player(0, LEADER, characters=[ch("n", "P-139", don_attached=1)]), player(1, OPP))
    _attack(st, "n")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_p_140_luffy():
    st = match(player(0, LEADER, don_active=7, don_rested=2), player(1, OPP))
    play(st, 0, "P-140")
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(0).leader_don == 2


def test_p_141_zoro():
    st = match(player(0, LEADER, don_active=7), player(1, OPP))
    play(st, 0, "P-141")
    _pick(st, ["leader"])
    assert power(st, 1, "leader") == 4000


def test_p_142_merry_go():
    st = match(player(0, LEADER, stages=[ch("m", "P-142")], characters=[ch("s", f"V:1:8000:{SHC}", rested=True)]), player(1, OPP))
    _battle_ko(st, "s", "V:9:20000")
    _pick(st, ["yes"])
    _drain(st)
    assert _alive(st, 0, "s") and not st.player(0).stages


def test_p_143_crocodile():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:1:1000", cost_mod=-1)]))
    play(st, 0, "P-143")
    _drain(st)
    c = next(c.iid for c in st.player(0).characters if c.card_id == "P-143")
    assert "rush" in keywords(st, 0, c)


def test_p_144_all_sunday():
    st = match(player(0, LEADER, don_active=5, characters=[ch("b", "V:1:1000:Baroque Works")]), player(1, OPP))
    play(st, 0, "P-144")
    _pick(st, ["b"])
    _drain(st)
    assert not _alive(st, 0, "b") and len(st.player(0).hand) == 1


def test_p_145_wednesday():
    st = match(player(0, LEADER, don_active=4, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "P-145")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, characters=[ch("w", "P-145", rested=True)]), player(1, OPP, hand=["V:1:1000"] * 6))
    _battle_ko(st, "w")
    _drain(st)
    assert len(st.player(1).hand) == 4


def test_p_146_goldenweek():
    st = match(player(0, LEADER, characters=[ch("g", "P-146", rested=True)]), player(1, OPP, characters=[ch("x", "V:1:1000", cost_mod=-1)]))
    _battle_ko(st, "g")
    _pick(st, ["x"])
    _drain(st)
    assert len(st.player(0).hand) == 1 and _inst(st, 1, "x").rested


def test_p_147_valentine():
    st = match(player(0, LEADER, characters=[ch("v", "P-147"), ch("b", "V:8:8000")]), player(1, OPP))
    assert power(st, 0, "v") == 5000
    st = match(player(0, LEADER, trash=["V:2:2000:Baroque Works"], characters=[ch("v", "P-147", rested=True)]), player(1, OPP))
    _battle_ko(st, "v")
    _drain(st)
    assert "V:2:2000:Baroque Works" in st.player(0).hand


def test_p_148_mr3():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("m", "P-148"), ch("b", "V:8:8000")]), player(1, OPP))
    assert _activate(st, "m")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1 and "blocker" in keywords(st, 0, "m")


def test_p_149_mr5():
    st = match(player(0, LEADER, don_active=5, hand=["V:1:1000"], characters=[ch("b", "V:8:8000")]), player(1, OPP))
    play(st, 0, "P-149")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    c = next(c.iid for c in st.player(0).characters if c.card_id == "P-149")
    assert len(st.player(0).hand) == 2 and "rush_character" in keywords(st, 0, c)


def test_p_155_law():
    st = match(player(0, LEADER, hand=["ST07-007", "V:1:1000"], characters=[ch("l", "P-155")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "l")
    _to_choice(st)
    assert "hand:1:V:1:1000" not in _options(st)
    _pick(st, ["hand:0:ST07-007", "x"])
    _drain(st)
    assert power(st, 1, "x") == 3000
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "P-155")
    _drain(st)
    assert "P-155" in _cids(st, 0)


def test_p_160_vivi():
    deck = ["V:1:1000::Wis:Wisdom", "V:2:2000"] + ["V:3:3000"] * 6
    st = match(player(0, LEADER, don_active=3, deck=deck), player(1, OPP))
    play(st, 0, "P-160")
    _drain(st)
    _search_pick(st, ["V:1:1000::Wis:Wisdom"])
    _drain(st)
    assert len(st.player(0).trash) == 1
    st = match(player(0, LEADER, life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "P-160")
    _drain(st)
    _search_pick(st)
    _drain(st)
    assert "P-160" in _cids(st, 0)


def test_p_162_mr_prince():
    deck = ["V:1:1000:Alabasta", "V:2:2000"] + ["V:3:3000"] * 6
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "P-162")
    _drain(st)
    _search_pick(st, ["V:1:1000:Alabasta"])
    _drain(st)
    assert len(st.player(0).trash) == 1


def test_prb01_001_sanji_leader():
    st = match(player(0, "PRB01-001", characters=[ch("a", "V:8:8000", summoning_sick=True), ch("o", "P-031", summoning_sick=True)]),
               player(1, OPP))
    assert _leader_act(st)
    _to_choice(st)
    assert "o" not in _options(st)
    _pick(st, ["a"])
    assert "rush" in keywords(st, 0, "a")
