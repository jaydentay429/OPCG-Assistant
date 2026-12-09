"""EB-02 black and yellow cards (EB02-042 to EB02-061) run in script mode."""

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
SHC = "V:3:3000:Straw Hat Crew"
PURPLE_L = "OP14-060"


def _music(cid):
    deck = ["V:4:5000", "V:1:1000", "V:5:6000", "V:2:2000"] + ["V:1:1000"] * 6
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(deck)), player(1, OPP))
    play(st, 0, cid)
    _to_choice(st)
    assert _search_options(st) == ["V:4:5000", "V:5:6000"]
    _search_pick(st, ["V:5:6000"])
    assert "V:5:6000" in st.player(0).hand
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, cid)
    _to_choice(st)
    assert _search_options(st) == ["V:4:5000", "V:5:6000"]


def test_all_eb02_042_061_ready():
    for n in range(42, 62):
        assert ready(f"EB02-{n:03d}"), n


def test_eb02_042_vanilla():
    assert ready("EB02-042")


def test_eb02_043_vanilla():
    assert ready("EB02-043")


def test_eb02_044_sengoku():
    navy4 = "V:4:5000:Navy"
    st = match(player(0, LEADER, don_active=7, don_given=7, trash=["V:5:6000:Navy", navy4, "V:2:2000"]), player(1, OPP))
    play(st, 0, "EB02-044")
    _to_choice(st)
    assert len(_options(st)) == 1
    _drain(st)
    played = [c for c in st.player(0).characters if c.card_id == navy4]
    assert played and played[0].rested and "blocker" in keywords(st, 0, iid_sengoku(st))


def iid_sengoku(st):
    return next(c.iid for c in st.player(0).characters if c.card_id == "EB02-044")


def test_eb02_045_law():
    st = match(player(0, LEADER, don_active=5, don_given=5, trash=["V:1:1000", "V:2:2000"]), player(1, OPP, hand=["V:1:1000"] * 5))
    play(st, 0, "EB02-045")
    _to_choice(st)
    _pick(st, ["opt:0"])
    assert len(st.player(0).hand) == 1 and st.player(0).trash == []
    st = match(player(0, LEADER, don_active=5, don_given=5, trash=["V:1:1000", "V:2:2000"]), player(1, OPP, hand=["V:1:1000"] * 5))
    play(st, 0, "EB02-045")
    _to_choice(st)
    _pick(st, ["opt:1"])
    assert len(st.player(1).hand) == 4 and st.player(0).hand == []
    # With 1 card in the trash the cost cannot be paid.
    st = match(player(0, LEADER, don_active=5, don_given=5, trash=["V:1:1000"]), player(1, OPP))
    play(st, 0, "EB02-045")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).trash == ["V:1:1000"]


def test_eb02_046_hildon():
    st = match(player(0, LEADER, don_active=3, don_given=3, deck=["V:7:1000", "V:8:1000"] + ["V:1:1000"] * 6),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "EB02-046")
    _pick(st, ["x"])
    assert sorted(st.player(0).trash) == ["V:7:1000", "V:8:1000"]
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 2


def test_eb02_047_blueno():
    cp = "V:5:6000:CP9"
    st = match(player(0, LEADER, hand=["V:1:1000"], trash=[cp, "EB02-047", "V:6:7000:CP9"], characters=[ch("b", "EB02-047")]),
               player(1, OPP))
    assert _activate(st, "b")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == [cp] and st.player(0).hand == []
    st = match(player(0, LEADER, trash=[cp], characters=[ch("b", "EB02-047")]), player(1, OPP))
    if _activate(st, "b"):
        _drain(st)
    assert _ids(st, 0) == ["b"]


def test_eb02_048_brook():
    st = match(player(0, LEADER, don_active=5, don_given=5, trash=["EB01-047", "V:1:1000"]), player(1, OPP))
    play(st, 0, "EB02-048")
    _drain(st)
    assert "EB01-047" in st.player(0).hand
    st = match(player(0, LEADER, hand=["EB01-047", "ST08-012"], characters=[ch("b", "EB02-048", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "b")
    _to_choice(st)
    assert len(_options(st)) == 2
    _drain(st)
    assert any(c.card_id in {"EB01-047", "ST08-012"} for c in st.player(0).characters)


def test_eb02_049_garp():
    st = match(player(0, LEADER, don_active=5, don_given=5, don_rested=2), player(1, OPP))
    play(st, 0, "EB02-049")
    _drain(st)
    assert st.player(0).leader_don == 2
    st = match(player(0, "VL:5000::Monkey.D.Garp", characters=[ch("g", "EB02-049")]),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    assert _activate(st, "g")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and _inst(st, 0, "g").rested
    st = match(player(0, LEADER, characters=[ch("g", "EB02-049")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert not _activate(st, "g")


def test_eb02_050_kokoro_no_chizu():
    _music("EB02-050")


def test_eb02_051_three_pace():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:5:5000")]))
    play(st, 0, "EB02-051")
    _to_choice(st)
    _pick(st, ["opt:0", "x"])
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("y", "V:5:5000")]))
    play(st, 0, "EB02-051")
    _to_choice(st)
    _pick(st, ["opt:1", "y"])
    assert effective_character_cost(st, 1, _inst(st, 1, "y"), catalog) == 1


def test_eb02_052_enel():
    st = match(player(0, "VL:5000:Sky Island", characters=[ch("e", "EB02-052", summoning_sick=True)]), player(1, OPP))
    assert can_attack(st, 0, "e")
    st = match(player(0, LEADER, characters=[ch("e", "EB02-052", summoning_sick=True)]), player(1, OPP))
    assert not can_attack(st, 0, "e")
    st = match(player(0, LEADER, life=["V:1:1000"], hand=["V:2:2000"], characters=[ch("e", "EB02-052")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "e", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).life) == 2 and power(st, 0, "e") == 12000 and st.player(0).hand == []
    # Q&A: with 2 Life the +1000 does not happen.
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, hand=["V:2:2000"], characters=[ch("e", "EB02-052")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "e", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).life) == 2 and power(st, 0, "e") == 11000


def test_eb02_053_olga():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, life=["V:1:1000", "V:2:2000", "V:3:3000"]))
    play(st, 0, "EB02-053")
    _to_choice(st)
    assert sorted(_options(st)) == ["life_owner:opponent", "life_owner:self"]
    choose(st, 0, "life_owner:opponent")
    _to_choice(st)
    choose(st, 0, "life:bottom")
    _drain(st)
    assert st.player(1).life == ["V:2:2000", "V:3:3000", "V:1:1000"]


def test_eb02_054_sanji():
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "EB02-054")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 1
    assert "blocker" in keywords(st, 0, next(c.iid for c in p.characters))
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "EB02-054")
    _drain(st)
    assert st.player(0).hand == []


def test_eb02_055_jinbe_trigger():
    # Q&A: the Life count does not include this card.
    st = match(player(0, "VL:5000:Fish-Man", life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "EB02-055")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["EB02-055"]
    st = match(player(0, "VL:5000:Fish-Man", life=["V:1:1000"] * 3), player(1, OPP))
    take_trigger(st, 0, "EB02-055")
    _drain(st)
    assert st.player(0).characters == []
    st = match(player(0, LEADER, life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "EB02-055")
    _drain(st)
    assert st.player(0).characters == []


def test_eb02_056_vegapunk():
    sci = "V:4:4000:Scientist"
    deck = ["V:1:1000", sci, "EB02-056", "V:6:6000:Scientist", "V:2:2000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:9:1000"], deck=list(deck)),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "EB02-056")
    _to_choice(st)
    assert _search_options(st) == [sci]
    _search_pick(st, [sci])
    assert sci in [c.card_id for c in st.player(0).characters] and st.player(0).trash == ["V:9:1000"]
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:9:1000"], deck=list(deck)),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:1:1000"), ch("z", "V:1:1000")]))
    play(st, 0, "EB02-056")
    _search_pick(st, [sci])
    assert st.player(0).hand == ["V:9:1000"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "EB02-056")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_eb02_057_mad_treasure():
    st = match(player(0, LEADER, life=["V:7:1000", "V:8:1000"], characters=[ch("m", "EB02-057")]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
    _to_choice(st)
    _pick(st, ["life:top", "x", "life:top"])
    p, foe = st.player(0), st.player(1)
    assert "V:7:1000" in p.hand and _ids(st, 1) == ["y"]
    assert "V:3:3000" in foe.life
    idx = foe.life.index("V:3:3000")
    assert foe.life_face[idx]


def test_eb02_058_uuuuus():
    _music("EB02-058")


def test_eb02_059_counter():
    yellow_shc = "V:5:5000:Straw Hat Crew"
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"], hand=["EB02-059", yellow_shc, "V:6:6000:Straw Hat Crew"]),
               player(1, OPP), turn_seat=1)
    _counter(st, "EB02-059")
    _pick(st, ["leader"])
    _drain(st)
    assert yellow_shc in [c.card_id for c in st.player(0).characters]
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"] * 2, hand=["EB02-059", yellow_shc]),
               player(1, OPP), turn_seat=1)
    _counter(st, "EB02-059")
    _drain(st)
    assert st.player(0).characters == []
    # Only yellow cards: a green {Straw Hat Crew} Character (EB02-019) cannot be played.
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"], hand=["EB02-059", "EB02-019"]),
               player(1, OPP), turn_seat=1)
    _counter(st, "EB02-059")
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(0).characters == [] and "EB02-019" in st.player(0).hand


def test_eb02_060_merry_go():
    st = match(player(0, LEADER, stages=[ch("m", "EB02-060")], characters=[ch("a", SHC), ch("b", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "m")
    _to_choice(st)
    _pick(st, ["a"])
    assert power(st, 0, "a") == 4000 and st.player(0).life_face[0] and st.player(0).stages[0].rested
    st.turn_seat = 1
    assert power(st, 0, "a") == 4000


def test_eb02_061_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "EB02-061", summoning_sick=True)]), player(1, OPP, don_active=5))
    assert can_attack(st, 0, "l")
    st = match(player(0, LEADER, characters=[ch("l", "EB02-061", summoning_sick=True)]), player(1, OPP, don_active=4))
    assert not can_attack(st, 0, "l")
    st = match(player(0, PURPLE_L, characters=[ch("l", "EB02-061", summoning_sick=True)]), player(1, OPP, don_active=5))
    assert not can_attack(st, 0, "l")
    st = match(player(0, LEADER, don_active=2, life=["V:7:1000", "V:1:1000"], characters=[ch("l", "EB02-061")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _drain(st)
    p = st.player(0)
    assert p.don_active == 0 and not _inst(st, 0, "l").rested and "V:7:1000" in p.hand and len(p.life) == 1
