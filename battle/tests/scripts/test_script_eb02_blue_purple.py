"""EB-02 blue and purple cards (EB02-022 to EB02-041) run in script mode."""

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
    ready,
    take_trigger,
)
from test_script_eb03_a import (
    _activate,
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

from battle.engine import effective_character_cost

LEADER = "VL:5000"
OPP = "VL:5000"
SHC_L = "VL:5000:Straw Hat Crew"
SHC = "V:3:3000:Straw Hat Crew"
BLUE_L = "OP12-040"


def _music(cid):
    deck = ["V:4:5000", "V:1:1000", "V:5:6000", "V:2:2000"] + ["V:1:1000"] * 6
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(deck)), player(1, OPP))
    play(st, 0, cid)
    _to_choice(st)
    assert _search_options(st) == ["V:4:5000", "V:5:6000"]
    _search_pick(st, ["V:4:5000"])
    assert "V:4:5000" in st.player(0).hand
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, cid)
    _to_choice(st)
    assert _search_options(st) == ["V:4:5000", "V:5:6000"]


def test_all_eb02_022_041_ready():
    for n in range(22, 42):
        assert ready(f"EB02-{n:03d}"), n


def test_eb02_029_vanilla():
    assert ready("EB02-029")


def test_eb02_034_vanilla():
    assert ready("EB02-034")


def test_eb02_022_usopp():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:3:6000", "V:3:7000", "EB02-003"], characters=[ch("a", "V:5:5000")]),
               player(1, OPP))
    play(st, 0, "EB02-022")
    _to_choice(st)
    assert _options(st) == ["hand:0:V:3:6000"] or len(_options(st)) == 1
    _drain(st)
    assert "V:3:6000" in [c.card_id for c in st.player(0).characters]
    # Q&A: Usopp counts itself, so 2 others with 5000+ make 3.
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:3:6000"], characters=[ch("a", "V:5:5000"), ch("b", "V:5:5000")]),
               player(1, OPP))
    play(st, 0, "EB02-022")
    _drain(st)
    assert "V:3:6000" in st.player(0).hand


def test_eb02_023_crocodile():
    st = match(player(0, LEADER, don_active=8, don_given=8, characters=[ch("c", "EB02-023")]),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:1:1000")]))
    deck_before = list(st.player(0).deck)
    play(st, 0, "EB02-024")
    _pick(st, ["x"])
    assert "x" not in _ids(st, 1)
    assert st.pending_search is not None
    _search_pick(st)
    assert sorted(st.player(0).deck) == sorted(deck_before[2:] + st.player(0).deck[:0]) or len(st.player(0).deck) == len(deck_before)
    # Once Per Turn.
    play(st, 0, "EB02-024")
    _pick(st, ["y"])
    assert "y" not in _ids(st, 1) and st.pending_search is None
    # Not when your own Character is returned.
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("c", "EB02-023"), ch("m", "V:1:1000")]), player(1, OPP))
    play(st, 0, "EB02-024")
    _pick(st, ["m"])
    assert "m" not in _ids(st, 0) and st.pending_search is None


def test_eb02_024_sogeking():
    from battle.effects import _card_has_name

    assert _card_has_name(catalog("EB02-024"), "Usopp")
    st = match(player(0, LEADER, don_active=4, don_given=4, deck=["V:7:1000", "V:8:1000"] + ["V:1:1000"] * 10),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "EB02-024")
    _to_choice(st)
    _pick(st, ["x"])
    p = st.player(0)
    assert p.hand == [] and sorted(p.deck[-2:]) == ["V:7:1000", "V:8:1000"]
    assert _ids(st, 1) == ["y"] and "V:1:1000" in st.player(1).hand


def test_eb02_025_rosinante():
    deck = ["V:3:3000", "V:2:2000", "V:1:1000", "V:4:4000", "V:5:5000"] + ["V:1:1000"] * 5
    st = match(player(0, "VL:5000::Donquixote Rosinante", don_active=1, deck=list(deck), characters=[ch("r", "EB02-025")]), player(1, OPP))
    assert _activate(st, "r")
    _pick(st, ["don"])
    assert _search_options(st) == ["V:1:1000", "V:2:2000"]
    _search_pick(st, ["V:2:2000"])
    played = [c for c in st.player(0).characters if c.card_id == "V:2:2000"]
    assert played and played[0].rested and _inst(st, 0, "r").rested and st.player(0).don_active == 0
    st = match(player(0, LEADER, don_active=1, deck=list(deck), characters=[ch("r", "EB02-025")]), player(1, OPP))
    assert not _activate(st, "r")


def test_eb02_026_vivi():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "EB02-026")
    _drain(st)
    assert len(st.player(0).hand) == 7
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"] * 6), player(1, OPP))
    play(st, 0, "EB02-026")
    _drain(st)
    assert len(st.player(0).hand) == 6
    st = match(player(0, BLUE_L, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "EB02-026")
    _drain(st)
    assert st.player(0).hand == []


def test_eb02_027_vista():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:1:2000")]))
    play(st, 0, "EB02-027")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(1).deck[-1] == "V:1:1000"


def test_eb02_028_ace():
    deck = ["V:3:3000", "V:2:2000", "EB02-025", "V:4:4000", "V:2:2000:Event"] + ["V:1:1000"] * 5
    st = match(player(0, "VL:5000:Whitebeard Pirates", don_active=5, don_given=5, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB02-028")
    _to_choice(st)
    assert _search_options(st) == ["EB02-025", "V:2:2000", "V:2:2000:Event"]
    _search_pick(st, ["V:2:2000"])
    _drain(st)
    played = [c for c in st.player(0).characters if c.card_id == "V:2:2000"]
    assert played and played[0].rested
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB02-028")
    _drain(st)
    assert st.pending_search is None and len(st.player(0).characters) == 1


def test_eb02_030_counter():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["V:1:1000", "V:2:2000", "EB02-030"], characters=[ch("c", "V:3:3000", rested=True)]),
               player(1, OPP), turn_seat=1)
    _counter(st, "EB02-030", "c")
    _to_choice(st)
    if st.phase == "counter" and st.pending_choice is None:
        act(st, 0, {"type": "pass_counter"})
    _to_choice(st)
    assert sorted(_options(st)) == ["hand:0:V:1:1000", "hand:1:V:2:2000"]
    choose(st, 0, "hand:1:V:2:2000")
    _drain(st)
    assert _ids(st, 0) == ["c"] and st.player(0).trash.count("V:2:2000") == 1 and "V:1:1000" in st.player(0).hand
    # "you may": declining lets the Character be K.O.'d.
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["V:1:1000", "EB02-030"], characters=[ch("c", "V:3:3000", rested=True)]),
               player(1, OPP), turn_seat=1)
    _counter(st, "EB02-030", "c")
    _to_choice(st)
    if st.phase == "counter" and st.pending_choice is None:
        act(st, 0, {"type": "pass_counter"})
    _to_choice(st)
    choose(st, 0, None)
    _drain(st)
    assert _ids(st, 0) == [] and st.player(0).hand == ["V:1:1000"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "EB02-030")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_eb02_031_hope():
    _music("EB02-031")


def test_eb02_032_iceburg():
    deck = ["V:1:1000"] * 6 + ["OP03-075"] + ["V:1:1000"] * 6
    st = match(player(0, LEADER, don_active=3, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB02-032")
    _to_choice(st)
    assert _search_options(st) == ["OP03-075"]
    _search_pick(st, ["OP03-075"])
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP03-075"]


def test_eb02_033_klabautermann():
    st = match(player(0, LEADER, stages=[ch("m", "EB02-041")], characters=[ch("k", "EB02-033")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "k")
    st = match(player(0, LEADER, characters=[ch("k", "EB02-033")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "k")


def test_eb02_035_sanji_pudding():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, don_active=5))
    play(st, 0, "EB02-035")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, don_active=5))
    play(st, 0, "EB02-035")
    _drain(st)
    assert st.player(0).hand == []
    # Returning 2 DON!! at once (EB02-010's cost) adds 1 active DON!!.
    st = match(player(0, "EB02-010", don_rested=5, characters=[ch("s", "EB02-035"), ch("b", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    p = st.player(0)
    assert p.don_rested == 3 and p.don_active == 1


def test_eb02_036_robin():
    deck = ["V:1:1000", SHC, "V:2:2000"] + ["V:1:1000"] * 6
    st = match(player(0, LEADER, don_active=1, deck=list(deck), characters=[ch("r", "EB02-036", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "r")
    _ko_by_battle(st, "r")
    _to_choice(st)
    assert _search_options(st) == [SHC]
    _search_pick(st, [SHC])
    assert SHC in st.player(0).hand and st.player(0).don_active == 0


def test_eb02_037_franky():
    st = match(player(0, SHC_L, don_active=3, don_given=3), player(1, OPP, don_active=5))
    play(st, 0, "EB02-037")
    _drain(st)
    assert st.player(0).don_rested == 4
    st = match(player(0, SHC_L, don_active=6, don_given=6), player(1, OPP, don_active=5))
    play(st, 0, "EB02-037")
    _drain(st)
    assert st.player(0).don_rested == 3
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, don_active=5))
    play(st, 0, "EB02-037")
    _drain(st)
    assert st.player(0).don_rested == 3
    st = match(player(0, SHC_L, don_active=2, characters=[ch("f", "EB02-037")]), player(1, OPP, don_active=5))
    act(st, 0, {"type": "attack", "attacker_iid": "f", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).don_rested == 1


def test_eb02_038_magellan():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:2:2000:Impel Down", "V:3:3000:Impel Down"]), player(1, OPP))
    play(st, 0, "EB02-038")
    _drain(st)
    assert sorted(c.card_id for c in st.player(0).characters) == ["EB02-038", "V:2:2000:Impel Down"]


def test_eb02_039_germa():
    ichiji_hand = "V:3:4000:GERMA 66:Vinsmoke Ichiji"
    ichiji_big = "V:5:6000:GERMA 66:Vinsmoke Ichiji"
    niji_big = "V:5:6000:GERMA 66:Vinsmoke Niji"
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=[ichiji_hand], trash=[niji_big, ichiji_big]), player(1, OPP, don_active=4))
    play(st, 0, "EB02-039")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == [ichiji_big] and ichiji_hand in st.player(0).trash
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=[ichiji_hand], trash=[ichiji_big]), player(1, OPP, don_active=4))
    play(st, 0, "EB02-039")
    _drain(st)
    assert st.player(0).characters == [] and ichiji_hand in st.player(0).trash


def test_eb02_040_brand_new_world():
    _music("EB02-040")


def test_eb02_041_merry_go():
    st = match(player(0, SHC_L, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "EB02-041")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "EB02-041")
    _drain(st)
    assert st.player(0).hand == []
    st = match(player(0, LEADER, don_active=3, stages=[ch("m", "EB02-041")], characters=[ch("a", SHC), ch("b", "V:3:3000")]),
               player(1, OPP, don_active=5))
    assert _activate(st, "m")
    _to_choice(st)
    assert _options(st) == ["a"]
    _pick(st, ["a"])
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 5 and st.player(0).stages[0].rested
    act(st, 0, {"type": "end_turn"})
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 5
    st = match(player(0, LEADER, don_active=6, stages=[ch("m", "EB02-041")], characters=[ch("a", SHC)]), player(1, OPP, don_active=5))
    assert not _activate(st, "m")
