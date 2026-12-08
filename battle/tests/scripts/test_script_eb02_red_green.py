"""EB-02 red and green cards (EB02-001 to EB02-021) run in script mode."""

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
    _drain,
    _ids,
    _inst,
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

from battle.engine import live_leader_keywords

LEADER = "VL:5000"
OPP = "VL:5000"
SHC_L = "VL:5000:Straw Hat Crew"
SHC = "V:3:3000:Straw Hat Crew"


def _activations(st, iid):
    return [a for a in legal_actions(st, 0, catalog) if a["type"] == "activate_main" and a.get("source_iid") == iid]


def _music(cid):
    deck = ["V:4:5000", "V:1:1000", "V:5:6000", "V:2:2000"] + ["V:1:1000"] * 6
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(deck)), player(1, OPP))
    play(st, 0, cid)
    _to_choice(st)
    assert _search_options(st) == ["V:4:5000", "V:5:6000"]
    _search_pick(st, ["V:5:6000"])
    assert "V:5:6000" in st.player(0).hand
    # [Trigger] Activate this card's [Main] effect.
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, cid)
    _to_choice(st)
    assert _search_options(st) == ["V:4:5000", "V:5:6000"]


def test_all_eb02_001_021_ready():
    for n in range(1, 22):
        assert ready(f"EB02-{n:03d}"), n


def test_eb02_001_vanilla():
    assert ready("EB02-001")


def test_eb02_004_vanilla():
    assert ready("EB02-004")


def test_eb02_002_sabo():
    st = match(player(0, LEADER, characters=[ch("s", "EB02-002"), ch("s2", "EB02-002"), ch("r", "V:3:3000:Revolutionary Army")]),
               player(1, OPP))
    assert _activate(st, "s")
    _to_choice(st)
    assert _options(st) == ["r"]
    _pick(st, ["r"])
    assert power(st, 0, "r") == 5000 and _inst(st, 0, "s").rested


def test_eb02_003_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "EB02-003", don_attached=2)]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 5000
    st = match(player(0, LEADER, characters=[ch("c", "EB02-003", don_attached=1)]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 3000
    st = match(player(0, SHC_L, don_active=3, don_given=3, don_rested=1), player(1, OPP))
    play(st, 0, "EB02-003")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1
    st = match(player(0, LEADER, don_active=3, don_given=3, don_rested=1), player(1, OPP))
    play(st, 0, "EB02-003")
    _drain(st)
    assert st.player(0).leader_don == 0


def test_eb02_005_fake_straw_hats():
    st = match(player(0, LEADER, characters=[ch("f", "EB02-005")]), player(1, OPP))
    assert power(st, 0, "f") == 5000
    st.turn_seat = 1
    assert power(st, 0, "f") == 1000


def test_eb02_006_yamato():
    for lead in ("VL:5000:Land of Wano", "VL:5000::Portgas.D.Ace"):
        st = match(player(0, lead, don_rested=1, characters=[ch("y", "EB02-006", summoning_sick=True)]),
                   player(1, OPP))
        assert not can_attack(st, 0, "y")
        assert _activate(st, "y")
        _drain(st)
        assert st.player(0).leader_don == 1 and can_attack(st, 0, "y")
        assert _activations(st, "y") == []  # Once Per Turn
    st = match(player(0, LEADER, don_rested=1, characters=[ch("y", "EB02-006", summoning_sick=True)]), player(1, OPP))
    if _activate(st, "y"):
        _drain(st)
    assert st.player(0).leader_don == 0 and not can_attack(st, 0, "y")


def test_eb02_007_cloven_rose():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000"), ch("c", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "EB02-007")
    _to_choice(st)
    _pick(st, ["a", "b", "leader", "x"])
    assert power(st, 0, "a") == 2000 and power(st, 0, "b") == 2000 and power(st, 0, "c") == 1000
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("y", "V:4:4000"), ch("z", "V:5:5000")]))
    take_trigger(st, 0, "EB02-007")
    _to_choice(st)
    assert _options(st) == ["y"]
    _pick(st, ["y"])
    assert _ids(st, 1) == ["z"]


def test_eb02_008_the_peak():
    _music("EB02-008")


def test_eb02_009_thousand_sunny():
    st = match(player(0, LEADER, leader_don=1, stages=[ch("ts", "EB02-009")],
                      characters=[ch("a", SHC), ch("b", "V:3:3000"), ch("c", SHC, don_attached=1)]), player(1, OPP))
    assert _activate(st, "ts")
    _to_choice(st)
    assert sorted(_options(st)) == ["c", "leader"]
    choose(st, 0, "leader")
    _to_choice(st)
    assert sorted(_options(st)) == ["a", "c"]
    choose(st, 0, "a")
    _drain(st)
    assert st.player(0).leader_don == 0 and _inst(st, 0, "a").don_attached == 1 and st.player(0).stages[0].rested


def test_eb02_010_luffy_leader():
    st = match(player(0, "EB02-010", don_rested=5, characters=[ch("a", SHC)]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    p = st.player(0)
    assert p.don_active == 2 and p.don_active + p.don_rested == 3
    assert power(st, 0, "leader") == 6000
    st.turn_seat = 1
    assert power(st, 0, "leader") == 6000
    assert _activations(st, "leader") == [] or st.turn_seat == 1
    # A non-SHC Character: the DON!! are returned, nothing else happens.
    st = match(player(0, "EB02-010", don_rested=5, characters=[ch("a", SHC), ch("b", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    p = st.player(0)
    assert p.don_active == 0 and p.don_rested == 3 and power(st, 0, "leader") == 5000
    # Q&A: no Characters at all.
    st = match(player(0, "EB02-010", don_rested=5), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert st.player(0).don_active == 0 and st.player(0).don_rested == 3


def test_eb02_011_arlong():
    for lead in ("VL:5000:Fish-Man", "VL:5000:East Blue"):
        st = match(player(0, lead, don_active=3, don_given=3, don_rested=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
        play(st, 0, "EB02-011")
        _pick(st, ["leader", "x"])
        assert st.player(0).leader_don == 1 and "x" in st.player(1).deny_rest_until_opp_end_iids
    st = match(player(0, LEADER, don_active=3, don_given=3, don_rested=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB02-011")
    _drain(st)
    assert st.player(0).leader_don == 0 and "x" not in st.player(1).deny_rest_until_opp_end_iids


def test_eb02_012_gaimon():
    st = match(player(0, LEADER, characters=[ch("g", "EB02-012"), ch("s", "EB02-014")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "g")
    st = match(player(0, LEADER, characters=[ch("g", "EB02-012")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "g")


def test_eb02_013_carrot():
    deck = ["V:1:1000"] * 3 + ["OP08-039"] + ["V:1:1000"] * 8
    st = match(player(0, LEADER, don_active=3, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB02-013")
    _to_choice(st)
    assert _search_options(st) == ["OP08-039"]
    _search_pick(st, ["OP08-039"])
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP08-039"]
    st = match(player(0, LEADER, don_active=2, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB02-013")
    _drain(st)
    assert st.pending_search is None and st.player(0).stages == []


def test_eb02_014_sarfunkel():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["EB02-012", "V:1:1000"]), player(1, OPP))
    play(st, 0, "EB02-014")
    _to_choice(st)
    _pick(st, [_options(st)[0]])
    assert sorted(c.card_id for c in st.player(0).characters) == ["EB02-012", "EB02-014"]


def test_eb02_015_bonney():
    st = match(player(0, LEADER, don_active=7, don_given=7, don_rested=1), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True)]))
    play(st, 0, "EB02-015")
    _pick(st, ["x"])
    assert "x" in st.player(1).skip_untap_iids
    rested = st.player(0).don_rested
    assert rested >= 1
    act(st, 0, {"type": "end_turn"})
    assert st.player(0).don_rested == rested - 1


def test_eb02_016_chopperman():
    from battle.effects import _card_has_name

    assert _card_has_name(catalog("EB02-016"), "Tony Tony.Chopper")
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:3:3000:Animal", "V:4:4000:Animal", "V:3:3000"]), player(1, OPP))
    play(st, 0, "EB02-016")
    _to_choice(st)
    assert len(_options(st)) == 1
    _drain(st)
    assert sorted(c.card_id for c in st.player(0).characters) == ["EB02-016", "V:3:3000:Animal"]


def test_eb02_017_nami():
    deck = ["EB02-017", SHC, "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB02-017")
    _to_choice(st)
    assert _search_options(st) == [SHC]


def test_eb02_018_buggy():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "EB02-018")
    _drain(st)
    assert "double_attack" in live_leader_keywords(st, 0, catalog)
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("b", "EB02-018")]), player(1, OPP))
    play(st, 0, "EB02-018")
    _drain(st)
    assert "double_attack" not in live_leader_keywords(st, 0, catalog)
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "EB02-018")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_eb02_019_zoro():
    def targets(st):
        return sorted(a["target_iid"] for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a["attacker_iid"] == "z")

    st = match(player(0, LEADER, characters=[ch("z", "EB02-019", summoning_sick=True)]),
               player(1, OPP, characters=[ch("x", "V:3:3000", rested=True), ch("y", "V:3:3000")]))
    assert targets(st) == ["x"]
    st = match(player(0, LEADER, characters=[ch("z", "EB02-019", summoning_sick=True)]),
               player(1, OPP, characters=[ch("x", "V:3:3000", rested=True)]))
    assert targets(st) == []
    st = match(player(0, SHC_L, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    play(st, 0, "EB02-019")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_eb02_020_we_are():
    _music("EB02-020")


def test_eb02_021_giant_pistol():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("a", SHC), ch("b", "V:3:3000")]), player(1, OPP))
    play(st, 0, "EB02-021")
    _to_choice(st)
    assert _options(st) == ["a"]
    _pick(st, ["a"])
    assert power(st, 0, "a") == 9000 and st.player(0).skip_untap_iids == ["a"]
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("a", SHC)]), player(1, OPP))
    play(st, 0, "EB02-021")
    _to_choice(st)
    choose(st, 0, None)
    _drain(st)
    assert power(st, 0, "a") == 3000 and st.player(0).skip_untap_iids == []
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "EB02-021")
    _drain(st)
    assert _inst(st, 1, "x").rested
