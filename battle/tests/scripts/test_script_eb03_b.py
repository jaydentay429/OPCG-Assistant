"""EB-03 purple, black and yellow cards and the two Uta / Law cards (EB03-030 to EB03-062) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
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
    FX,
    _activate,
    _cids,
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

LEADER = "VL:5000"
OPP = "VL:5000"


def _field_don(p):
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def test_all_eb03_030_062_ready():
    for n in range(30, 63):
        assert ready(f"EB03-{n:03d}"), n


def test_eb03_030_vanilla():
    assert ready("EB03-030")


def test_eb03_040_vanilla():
    assert ready("EB03-040")


def test_eb03_031_reiju():
    st = match(player(0, "VL:5000::Sanji", don_active=6, don_given=6, trash=["OP15-019"]), player(1, OPP))
    play(st, 0, "EB03-031")
    _drain(st)
    p = st.player(0)
    assert _field_don(p) == 5 and len(p.hand) == 1 and power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, don_active=6, don_given=6, trash=["OP15-019"]), player(1, OPP))
    play(st, 0, "EB03-031")
    _drain(st)
    assert _field_don(st.player(0)) == 6 and st.player(0).hand == []


def test_eb03_032_flampe():
    st = match(player(0, "VL:5000::Charlotte Katakuri", don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "EB03-032")
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_eb03_033_brulee():
    from battle.engine import _fire_don_returned

    st = match(player(0, "VL:5000:Big Mom Pirates", don_active=2, don_given=2, characters=[ch("b", "EB03-033")]), player(1, OPP), turn_seat=1)
    st.player(0).don_active = 1
    st.player(0).don_given = 1
    _fire_don_returned(st, 0, 1, catalog)
    _drain(st)
    assert st.player(0).don_rested == 1
    _fire_don_returned(st, 0, 1, catalog)
    _drain(st)
    assert st.player(0).don_rested == 1  # once per turn
    st = match(player(0, "VL:5000:Big Mom Pirates", characters=[ch("b", "EB03-033")]), player(1, OPP))
    _fire_don_returned(st, 0, 1, catalog)
    _drain(st)
    assert st.player(0).don_rested == 0


def test_eb03_034_linlin():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["V:1:1000"], deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "EB03-034")
    _pick(st, ["V:1:1000"])
    p = st.player(0)
    assert len(p.hand) == 1 and p.deck[0] in {"V:1:1000", "V:2:2000"} and p.don_active == 1
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("l", "EB03-034", rested=True)]), player(1, OPP))
    life = len(st.player(0).life)
    _ko_by_battle(st, "l")
    _drain(st)
    assert len(st.player(0).life) == life + 1 and st.player(0).don_given == 0


def test_eb03_035_pudding():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, don_active=5, don_given=5))
    play(st, 0, "EB03-035")
    _drain(st)
    assert st.player(0).don_rested == 5 and "blocker" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, don_active=5, don_given=5))
    play(st, 0, "EB03-035")
    _drain(st)
    assert _field_don(st.player(0)) == 6


def test_eb03_036_baby5():
    st = match(player(0, LEADER, don_active=5, don_given=5),
               player(1, OPP, characters=[ch("a", "V:3:3000"), ch("b", "V:2:3000"), ch("c", "V:4:3000")]))
    play(st, 0, "EB03-036")
    _pick(st, ["a", "b"])
    assert _ids(st, 1) == ["c"] and _field_don(st.player(0)) == 4


def test_eb03_037_lim():
    st = match(player(0, "VL:5000:ODYSSEY", don_active=7, don_given=7, characters=[ch("o", "V:1:1000:ODYSSEY"), ch("n", "V:1:1000")]),
               player(1, OPP))
    play(st, 0, "EB03-037")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and power(st, 0, "o") == 2000 and power(st, 0, "n") == 1000
    st = match(player(0, "VL:5000:ODYSSEY", don_active=6, don_given=6), player(1, OPP))
    play(st, 0, "EB03-037")
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_eb03_038_event():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("g", "V:1:1000:GERMA 66")]), player(1, OPP, don_active=5, don_given=5))
    play(st, 0, "EB03-038")
    _drain(st)
    assert _field_don(st.player(0)) == 5  # resting pays, it does not return: 3 + 2
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("g", "V:1:1000:GERMA 66"), ch("x", "V:1:1000")]),
               player(1, OPP, don_active=5, don_given=5))
    play(st, 0, "EB03-038")
    _drain(st)
    assert _field_don(st.player(0)) == 3
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, don_active=5, don_given=5))
    play(st, 0, "EB03-038")
    _drain(st)
    assert _field_don(st.player(0)) == 3
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB03-038"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB03-038")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_eb03_039_ulti():
    st = match(player(0, "VL:5000:Animal Kingdom Pirates", don_active=6, don_given=6, hand=["V:4:6000"], deck=["V:1:1000"] * 5,
                      trash=[FX, "V:5:7000"]), player(1, OPP))
    play(st, 0, "EB03-039")
    _to_choice(st)
    choose(st, 0, next(o for o in _options(st) if "V:4:6000" in o))
    _to_choice(st)
    opts = _options(st)
    assert opts and all(o.endswith("V:4:6000") for o in opts)
    _drain(st)
    assert "V:4:6000" in _cids(st, 0)
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:4:6000"], trash=["V:4:6000"]), player(1, OPP))
    play(st, 0, "EB03-039")
    _drain(st)
    assert st.player(0).hand == ["V:4:6000"] and _cids(st, 0) == ["EB03-039"]


def test_eb03_041_kujyaku():
    st = match(player(0, LEADER, characters=[ch("k", "EB03-041"), ch("s", "V:6:5000:SWORD"), ch("t", "V:7:5000:SWORD")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "k") == 8000 and power(st, 0, "s") == 7000 and power(st, 0, "t") == 5000
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:1:1000:Navy"]), player(1, OPP))
    play(st, 0, "EB03-041")
    _drain(st)
    assert len(st.player(0).hand) == 2 and st.player(0).trash == ["V:1:1000:Navy"]


def test_eb03_042_koala():
    from battle.engine import effective_character_cost

    st = match(player(0, "VL:5000:Revolutionary Army", characters=[ch("k", "EB03-042")]), player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "k"), catalog) == 8
    st = match(player(0, LEADER, characters=[ch("k", "EB03-042")]), player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "k"), catalog) == 4
    st = match(player(0, LEADER, hand=["V:6:6000:Revolutionary Army", "V:6:6000::Koala"], trash=["V:5:5000::Nico Robin"],
                      characters=[ch("k", "EB03-042", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "k")
    _to_choice(st)
    opts = _options(st)
    assert not any(o.endswith("Koala") for o in opts) and any(o.endswith("Nico Robin") for o in opts)
    _pick(st, [o for o in opts if o.endswith("Nico Robin")])
    assert _cids(st, 0) == ["V:5:5000::Nico Robin"]


def test_eb03_043_stussy():
    st = match(player(0, LEADER, don_active=7, don_given=7, trash=["V:1:1000:CP9", "V:1:1000:CP0", "V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "EB03-043")
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).trash == ["V:1:1000"]
    st = match(player(0, LEADER, don_active=7, don_given=7, trash=["V:1:1000:CP9"]), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "EB03-043")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_eb03_044_black_maria():
    st = match(player(0, LEADER, don_active=6, don_given=6, deck=["ST04-017", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000", "V:2:2000"]),
               player(1, OPP))
    play(st, 0, "EB03-044")
    _drain(st)
    _search_pick(st, ["ST04-017"])
    assert [s.card_id for s in st.player(0).stages] == ["ST04-017"]
    assert "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_eb03_045_perona():
    tb = "V:2:3000:Thriller Bark Pirates"
    st = match(player(0, LEADER, don_active=4, don_given=5, don_rested=1, trash=[tb] + ["V:1:1000"] * 9), player(1, OPP))
    play(st, 0, "EB03-045")
    _pick(st, ["leader"])
    p = st.player(0)
    assert p.leader_don == 1
    played = next(c for c in p.characters if c.card_id == tb)
    assert played.rested
    st = match(player(0, LEADER, don_active=4, don_given=4, trash=[tb] + ["V:1:1000"] * 8), player(1, OPP))
    play(st, 0, "EB03-045")
    _drain(st)
    assert tb not in _cids(st, 0)


def test_eb03_046_zala():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:8:9000")]))
    play(st, 0, "EB03-046")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:7:9000")]))
    play(st, 0, "EB03-046")
    _drain(st)
    assert st.player(0).hand == []
    st = match(player(0, LEADER, characters=[ch("z", "EB03-046", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "z")
    _drain(st)
    assert len(st.player(0).trash) == 3


def test_eb03_047_valentine():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "EB03-047")
    _drain(st)
    assert len(st.player(0).trash) == 3
    st = match(player(0, LEADER, characters=[ch("v", "EB03-047", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "v")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_eb03_048_rebecca():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["VS:1:Dressrosa"], deck=["VS:2:Dressrosa", "V:1:1000", "V:1:1000", "VS:1", "V:1:1000"]),
               player(1, OPP))
    play(st, 0, "EB03-048")
    _drain(st)
    assert _search_options(st) == ["VS:2:Dressrosa"]
    _search_pick(st, ["VS:2:Dressrosa"])
    assert [s.card_id for s in st.player(0).stages] == ["VS:1:Dressrosa"]


def test_eb03_049_event():
    tb6, tb4 = "V:6:7000:Thriller Bark Pirates", "V:4:5000:Thriller Bark Pirates"
    st = match(player(0, "VL:5000::Perona", don_active=8, don_given=8, hand=[tb6], trash=[tb4]), player(1, OPP))
    play(st, 0, "EB03-049")
    for _ in range(10):
        _to_choice(st)
        hit = next((o for o in _options(st) if o.endswith(tb6)), None)
        if hit:
            choose(st, 0, hit)
            break
        choose(st, 0, _options(st)[0])
    _drain(st)
    assert sorted(_cids(st, 0)) == sorted([tb6, tb4]) and st.player(0).don_rested == 8
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=[tb6]), player(1, OPP))
    play(st, 0, "EB03-049")
    _drain(st)
    assert _cids(st, 0) == []
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB03-049"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB03-049")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_eb03_050_conis():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("s", "V:3:4000:Sky Island"), ch("n", "V:3:4000")]), player(1, OPP))
    play(st, 0, "EB03-050")
    _to_choice(st)
    assert "n" not in _options(st)
    _pick(st, ["s"])
    assert "double_attack" in keywords(st, 0, "s")


def test_eb03_051_smoothie():
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000"] * 3, life_face=[True, False, True]),
               player(1, OPP, characters=[ch("x", "V:2:3000")]))
    play(st, 0, "EB03-051")
    _pick(st, ["x"])
    assert _ids(st, 1) == [] and not any(st.player(0).life_face)
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000"] * 3, life_face=[False] * 3),
               player(1, OPP, characters=[ch("x", "V:2:3000")]))
    play(st, 0, "EB03-051")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_eb03_052_shirahoshi():
    st = match(player(0, "VL:5000::Shirahoshi", life=["V:1:1000"] * 2, characters=[ch("s", "EB03-052"), ch("n", "V:2:2000:Neptunian")]),
               player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    assert len(st.player(0).life) == 3 and power(st, 0, "n") == 3000 and "s" not in _ids(st, 0)
    st = match(player(0, LEADER, characters=[ch("s", "EB03-052")]), player(1, OPP))
    assert not _activate(st, "s")


def test_eb03_053_nami():
    st = match(player(0, LEADER, don_active=5, don_given=6, don_rested=1), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "EB03-053")
    _drain(st)
    assert st.player(0).leader_don == 1 and len(st.player(1).life) == 2 and len(st.player(1).hand) == 1
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, life=["V:1:1000"] * 2))
    play(st, 0, "EB03-053")
    _drain(st)
    assert len(st.player(1).life) == 2
    st = match(player(0, LEADER, hand=["V:5:6000"], life=["V:1:1000"] * 2, life_face=[False, False],
                      characters=[ch("n", "EB03-053", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "n")
    _drain(st)
    assert st.player(0).life_face[0] and "V:5:6000" in _cids(st, 0)


def test_eb03_054_robin():
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000", "V:2:2000"], deck=["V:3:3000"] * 3), player(1, OPP))
    play(st, 0, "EB03-054")
    _drain(st)
    assert st.player(0).life == ["V:3:3000", "V:2:2000"]
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "EB03-054")
    _drain(st)
    assert "EB03-054" in _cids(st, 0) and st.player(0).hand == []


def test_eb03_055_robin():
    st = match(player(0, "VL:5000:Straw Hat Crew", don_active=7, don_given=7, life=["V:1:1000", "V:2:2000"], deck=["V:3:3000"] * 3),
               player(1, OPP))
    play(st, 0, "EB03-055")
    _drain(st)
    assert len(st.player(0).life) == 3
    st = match(player(0, LEADER, don_active=7, don_given=7, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "EB03-055")
    _drain(st)
    assert len(st.player(0).life) <= 2
    st = match(player(0, LEADER, characters=[ch("r", "EB03-055", rested=True)]), player(1, OPP, life=["V:1:1000"] * 3))
    _ko_by_battle(st, "r")
    _drain(st)
    assert len(st.player(1).life) == 2


def test_eb03_056_belo_betty():
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"] * 2, life_face=[False, False]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:3000")]))
    play(st, 0, "EB03-056")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(0).life_face[0]


def test_eb03_057_yamato():
    st = match(player(0, "VL:5000:Land of Wano", don_active=5, don_given=8, don_rested=3), player(1, OPP))
    play(st, 0, "EB03-057")
    _drain(st)
    assert st.player(0).leader_don == 3
    st = match(player(0, LEADER, characters=[ch("y", "EB03-057", rested=True)]), player(1, OPP, life=["V:1:1000"] * 3))
    _ko_by_battle(st, "y")
    _drain(st)
    assert len(st.player(1).life) == 2 and len(st.player(1).trash) == 1


def test_eb03_058_lilith():
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "EB03-058")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "EB03-058")
    _drain(st)
    assert st.player(0).hand == []
    st = match(player(0, "VL:5000::Vegapunk"), player(1, OPP))
    take_trigger(st, 0, "EB03-058")
    _drain(st)
    assert "EB03-058" in _cids(st, 0)


def test_eb03_059_s_snake():
    st = match(player(0, "VL:5000:Egghead", don_active=6, don_given=6, hand=["EB03-054", "V:1:1000"], life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "EB03-059")
    _to_choice(st)
    assert all("EB03-054" in o for o in _options(st))
    _drain(st)
    assert st.player(0).life[0] == "EB03-054" and st.player(0).life_face[0]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:6:5000"), ch("l", "V:5:5000::Monkey.D.Luffy")]))
    take_trigger(st, 0, "EB03-059")
    _to_choice(st)
    assert "l" not in _options(st)
    _pick(st, ["x"])
    st.turn_seat = 1
    assert not can_attack(st, 1, "x")


def test_eb03_060_event():
    deck = ["V:1:1000", "V:3:3000", "V:9:9000", "V:2:2000", "V:5:5000"]
    st = match(player(0, "VL:5000::Nami", don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB03-060")
    _drain(st)
    assert _search_options(st) == ["V:2:2000", "V:3:3000"]
    _search_pick(st, ["V:3:3000"])
    assert st.player(0).hand == ["V:3:3000"]
    st = match(player(0, "VL:5000::Nami", deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "EB03-060")
    _drain(st)
    _search_pick(st)
    assert len(st.player(0).hand) == 1


def test_eb03_061_uta():
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("u", "EB03-061")]),
               player(1, OPP, don_active=2, characters=[ch("x", "V:4:5000"), ch("y", "V:5:5000")]))
    assert _activate(st, "u")
    _to_choice(st)
    _pick(st, ["x"])
    assert st.player(0).don_active == 1 and _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested
    assert not _activate(st, "u")
    # Q&A: no rested DON!!: the rest part still works.
    st = match(player(0, LEADER, characters=[ch("u", "EB03-061")]), player(1, OPP, don_active=2, characters=[ch("x", "V:4:5000")]))
    assert _activate(st, "u")
    _pick(st, ["don"])
    assert st.player(1).don_active == 1
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("u", "EB03-061"), ch("f", "V:1:1000:FILM", rested=True)]),
               player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "f").rested


def test_eb03_062_law():
    st = match(player(0, LEADER, hand=["V:1:1000", "V:7:8000::Trafalgar Law"], life=["V:1:1000"] * 2, deck=["V:3:3000"] * 3,
                      characters=[ch("l", "EB03-062")]), player(1, OPP))
    assert can_attack(st, 0, "l") or "rush" in keywords(st, 0, "l")
    assert _activate(st, "l")
    _pick(st, [o for o in (st.pending_choice.options if st.pending_choice else []) if "V:1:1000" in o])
    _drain(st)
    p = st.player(0)
    assert len(p.life) == 3 and "V:7:8000::Trafalgar Law" in _cids(st, 0) and "l" not in _ids(st, 0)

