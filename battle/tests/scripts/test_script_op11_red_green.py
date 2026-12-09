"""OP-11 red and green cards (OP11-001 to OP11-039) run in script mode."""

from __future__ import annotations

from harness import (
    act,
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
NAVY_L = "VL:5000:Navy"
FISH_L = "VL:5000:Fish-Man"
KOBY_L = "OP11-001"
JINBE_L = "OP11-021"
SHIRA_L = "OP11-022"


def _opp_ko(st, target):
    """The opponent's OP15-100 (a <Slash> Character) K.O.s ``target`` (seat 0) on the opponent's turn."""
    st.turn_seat = 1
    opp = st.player(1)
    opp.don_active, opp.don_given = 6, 6
    play(st, 1, "OP15-100")
    _pick(st, [target])


def _attack_targets(st, iid):
    return sorted(a["target_iid"] for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a["attacker_iid"] == iid)


def test_all_op11_001_039_ready():
    for n in range(1, 40):
        assert ready(f"OP11-{n:03d}"), n


def test_op11_001_koby_sword_rush():
    st = match(player(0, KOBY_L, characters=[ch("s", "V:3:3000:SWORD", summoning_sick=True), ch("n", "V:3:3000", summoning_sick=True)]),
               player(1, OPP, characters=[ch("x", "V:3:3000", rested=True)]))
    assert _attack_targets(st, "s") == ["x"]
    assert _attack_targets(st, "n") == []


def test_op11_001_koby_replace():
    trash = ["V:1:1000", "V:2:2000", "V:3:3000"]
    st = match(player(0, KOBY_L, trash=list(trash), characters=[ch("c", "V:4:7000:Navy")]), player(1, OPP))
    _opp_ko(st, "c")
    _drain(st)
    assert _ids(st, 0) == ["c"] and st.player(0).trash == [] and sorted(st.player(0).deck[-3:]) == sorted(trash)
    # Q&A: with 2 or fewer cards in the trash it cannot be used.
    st = match(player(0, KOBY_L, trash=["V:1:1000"] * 2, characters=[ch("c", "V:4:7000:Navy")]), player(1, OPP))
    _opp_ko(st, "c")
    _drain(st)
    assert _ids(st, 0) == []
    # Base power 8000 is not covered.
    st = match(player(0, KOBY_L, trash=list(trash), characters=[ch("c", "V:4:8000:Navy")]), player(1, OPP))
    _opp_ko(st, "c")
    _drain(st)
    assert _ids(st, 0) == []


def test_op11_002_ain():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "OP11-002")
    _pick(st, ["x", "x"])
    assert _ids(st, 1) == ["y"]


def test_op11_003_vanilla():
    assert ready("OP11-003")


def test_op11_004_kujyaku():
    deck = ["OP11-004", "V:2:2000:Navy", "V:3:3000", "V:4:4000", "V:5:5000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP11-004")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Navy"]
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Navy"]
    st = match(player(0, LEADER, characters=[ch("k", "OP11-004"), ch("c", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["k", "c"])
    assert _ids(st, 0) == ["c"] and power(st, 0, "c") == 4000


def test_op11_005_smoker():
    st = match(player(0, LEADER, characters=[ch("s", "OP11-005", don_attached=1)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s")
    _opp_ko(st, "s")
    _drain(st)
    assert _ids(st, 0) == ["s"]
    st = match(player(0, LEADER, characters=[ch("s", "OP11-005")]), player(1, OPP))
    _opp_ko(st, "s")
    _drain(st)
    assert _ids(st, 0) == []
    # An Event is not a Character effect.
    st = match(player(0, LEADER, characters=[ch("s", "OP11-005", don_attached=1)]), player(1, OPP, don_active=6, don_given=6), turn_seat=1)
    play(st, 1, "OP11-018")
    _pick(st, ["s", "s"])
    assert _ids(st, 0) == []


def test_op11_006_zephyr():
    st = match(player(0, LEADER, characters=[ch("z", "OP11-006", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:3:8000::x:Special"), ch("y", "V:3:8000::y:Slash")]))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _to_choice(st)
    assert _options(st) == ["x"]
    choose(st, 0, "x")
    assert power(st, 1, "x") == 3000


def test_op11_007_tashigi():
    st = match(player(0, NAVY_L, characters=[ch("t", "OP11-007"), ch("n", "V:3:3000:Navy"), ch("o", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "t")
    _to_choice(st)
    assert sorted(_options(st)) == ["n", "t"]
    choose(st, 0, "n")
    assert power(st, 0, "n") == 5000 and _inst(st, 0, "t").rested
    st = match(player(0, LEADER, characters=[ch("t", "OP11-007")]), player(1, OPP))
    assert not _activate(st, "t")


def test_op11_008_doll():
    st = match(player(0, NAVY_L, don_active=4, don_given=4, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:5:8000")]))
    play(st, 0, "OP11-008")
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert power(st, 1, "x") == 2000 and "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_op11_009_robin():
    st = match(player(0, LEADER, characters=[ch("r", "OP11-009", don_attached=2)]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "r", "target_iid": "leader"})
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000
    st = match(player(0, LEADER, characters=[ch("r", "OP11-009", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "r", "target_iid": "leader"})
    _drain(st)
    assert power(st, 1, "x") == 5000


def test_op11_010_hibari():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP11-010")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000
    st = match(player(0, NAVY_L, characters=[ch("h", "OP11-010")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    st.player(0).leader_don = 1
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    _pick(st, ["leader"])
    assert power(st, 0, "h") == 7000
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)
    assert "x" in _attack_targets(st, "leader")


def test_op11_011_vanilla():
    assert ready("OP11-011")


def test_op11_012_franky():
    st = match(player(0, LEADER, characters=[ch("f", "OP11-012"), ch("c", "V:3:3000")]), player(1, OPP, don_active=2, don_given=2,
                                                                                               hand=["OP11-019"]))
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 1, catalog) if a.get("card_id") == "OP11-019"]
    act(st, 1, ev[0])
    for _ in range(6):
        if st.pending_choice is not None and st.pending_choice.seat == 1:
            choose(st, 1, st.pending_choice.options[0])
        elif st.pending_effect is not None:
            act(st, st.pending_effect.seat, {"type": "confirm_effect", "accept": True})
        else:
            break
    assert power(st, 0, "f") == 6000


def test_op11_013_prince_grus():
    st = match(player(0, LEADER, characters=[ch("g", "OP11-013")]),
               player(1, OPP, characters=[ch("b", "OP12-050", power_mod=-5000), ch("c", "OP12-050")]))
    act(st, 0, {"type": "attack", "attacker_iid": "g", "target_iid": "leader"})
    _drain(st)
    blocks = [a.get("blocker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "block"]
    assert "b" not in blocks and "c" in blocks


def test_op11_014_borsalino():
    st = match(player(0, LEADER, characters=[ch("b", "OP11-014"), ch("n", "V:3:3000:Navy")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert "blocker" in keywords(st, 0, "b")
    assert _activate(st, "b")
    _pick(st, ["n"])
    assert "x" in _attack_targets(st, "n")


def test_op11_015_vanilla():
    assert ready("OP11-015")


def test_op11_016_zoro():
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("z", "OP11-016")]), player(1, OPP))
    assert _activate(st, "z")
    _pick(st, ["z"])
    assert _inst(st, 0, "z").don_attached == 1
    assert not _activate(st, "z")


def test_op11_017_vanilla():
    assert ready("OP11-017")


def test_op11_018_honesty_impact():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("x", "V:5:9000"), ch("y", "V:5:6000")]))
    play(st, 0, "OP11-018")
    _pick(st, ["x", "x"])
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:7000"), ch("y", "V:5:6000")]))
    take_trigger(st, 0, "OP11-018")
    _to_choice(st)
    assert _options(st) == ["y"]


def test_op11_019_glorp_web():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP11-019"]), player(1, OPP, characters=[ch("x", "V:5:6000")]), turn_seat=1)
    _counter(st, "OP11-019")
    _pick(st, ["leader", "leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP11-019"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP11-019")
    _pick(st, ["leader", "leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP11-019")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op11_020_x_calibur():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("n", "V:3:3000:Navy")]),
               player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:5:5000")]))
    play(st, 0, "OP11-020")
    _pick(st, ["x", "y", "n"])
    assert power(st, 1, "x") == 3000 and power(st, 1, "y") == 3000 and power(st, 0, "n") == 4000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:4000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "OP11-020")
    _to_choice(st)
    assert _options(st) == ["x"]


def test_op11_021_jinbe_leader():
    st = match(player(0, JINBE_L, don_rested=2, don_given=2, characters=[ch("f", "V:3:3000:Fish-Man", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["f"])
    assert not _inst(st, 0, "f").rested


def test_op11_022_shirahoshi_leader():
    st = match(player(0, SHIRA_L, don_active=4, don_given=4, hand=["V:4:4000:Neptunian", "V:5:5000:Neptunian"],
                      life=["V:1:1000"] * 2, life_face=[False, False]),
               player(1, OPP))
    assert not any(a["type"] == "attack" and a["attacker_iid"] == "leader" for a in legal_actions(st, 0, catalog))
    assert _activate(st, "leader")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "V:4:4000" in o])
    assert "V:4:4000:Neptunian" in _cids(st, 0) and st.player(0).life_face[0] and st.player(0).don_rested == 1


def test_op11_023_arlong():
    from battle.engine import effective_play_cost as effective_hand_cost

    st = match(player(0, FISH_L, life=["V:1:1000"] * 3, hand=["OP11-023"]), player(1, OPP, don_rested=5, don_given=5))
    assert effective_hand_cost(st, 0, "OP11-023", catalog) == 4
    st = match(player(0, FISH_L, life=["V:1:1000"] * 3, hand=["OP11-023"]), player(1, OPP, don_rested=4, don_given=4))
    assert effective_hand_cost(st, 0, "OP11-023", catalog) == 7
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "OP11-023")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_op11_024_aladine():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:1:1000", "V:6:6000:Merfolk"], characters=[ch("a", "OP11-024")]),
               player(1, OPP))
    _opp_ko(st, "a")
    _pick(st, ["hand:0:V:1:1000"])
    assert "V:6:6000:Merfolk" in _cids(st, 0) and st.player(0).don_rested == 1


def test_op11_025_ishilly():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("i", "OP11-025")]), player(1, OPP), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000 and _inst(st, 0, "i").rested and st.player(0).don_rested == 1


def test_op11_026_vanilla():
    assert ready("OP11-026")


def test_op11_027_bulge_eyed():
    st = match(player(0, SHIRA_L, characters=[ch("b", "OP11-027", summoning_sick=True)]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    assert _attack_targets(st, "b") == ["x"]
    st = match(player(0, LEADER, characters=[ch("b", "OP11-027", summoning_sick=True)]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    assert _attack_targets(st, "b") == []


def test_op11_028_lord_of_the_coast():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True)]))
    play(st, 0, "OP11-028")
    _pick(st, ["x"])
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True), ch("y", "V:3:3000")]))
    take_trigger(st, 0, "OP11-028")
    _to_choice(st)
    assert _options(st) == ["x"]


def test_op11_029_praline():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "OP11-029")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_op11_030_shirahoshi():
    deck = ["V:2:2000:Fish-Man Island", "V:3:3000", "V:4:4000", "V:5:5000", "V:6:6000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, characters=[ch("s", "OP11-030")]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Fish-Man Island"] and st.player(0).don_rested == 1 and _inst(st, 0, "s").rested


def test_op11_031_jinbe():
    st = match(player(0, FISH_L, don_active=6, don_given=6), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:6000")]))
    play(st, 0, "OP11-031")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
    st = match(player(0, LEADER, characters=[ch("j", "OP11-031"), ch("m", "V:3:3000:Merfolk", summoning_sick=True)]),
               player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    assert _activate(st, "j")
    _pick(st, ["m"])
    assert _attack_targets(st, "m") == ["x"]


def test_op11_032_vanilla():
    assert ready("OP11-032")


def test_op11_033_vanilla():
    assert ready("OP11-033")


def test_op11_034_hatchan():
    st = match(player(0, FISH_L, characters=[ch("h", "OP11-034")]), player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    assert _activate(st, "h")
    _drain(st)
    assert st.player(1).deny_rest_until_opp_end_iids == ["x"] and _inst(st, 0, "h").rested


def test_op11_035_fisher_tiger():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "OP11-035")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:4:4000:Fish-Man"], characters=[ch("t", "OP11-035")]), player(1, OPP))
    _opp_ko(st, "t")
    _pick(st, [])
    assert "V:4:4000:Fish-Man" in _cids(st, 0)


def test_op11_036_spotted():
    deck = ["V:1:1000:Merfolk:Shirahoshi", "V:3:3000", "V:4:4000", "V:5:5000", "V:6:6000", "V:9:9000"]
    st = match(player(0, SHIRA_L, don_active=4, don_given=4, deck=deck), player(1, OPP))
    play(st, 0, "OP11-036")
    _drain(st)
    assert _search_options(st) == ["V:1:1000:Merfolk:Shirahoshi"]


def test_op11_037_poseidon():
    deck = ["VE:1:Fish-Man Island", "V:3:3000:Neptunian", "V:4:4000", "V:5:5000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP11-037")
    _drain(st)
    assert _search_options(st) == ["V:3:3000:Neptunian"]
    st = match(player(0, LEADER, deck=["V:1:1000"] * 3), player(1, OPP))
    take_trigger(st, 0, "OP11-037")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"]


def test_op11_038_elephant_gatling():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP11-038")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and st.player(0).don_rested == 2
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP11-038"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP11-038")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op11_039_vagabond_drill():
    st = match(player(0, FISH_L, don_active=1, don_given=1, hand=["OP11-039"]), player(1, OPP, characters=[ch("x", "V:3:3000")]), turn_seat=1)
    _counter(st, "OP11-039")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 8000 and _inst(st, 1, "x").rested
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "OP11-039")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
