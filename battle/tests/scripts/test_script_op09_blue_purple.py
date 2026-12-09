"""OP-09 blue and purple cards (leaders 042, 061, 062; OP09-043 to OP09-080, OP09-119) run in script mode."""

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

LEADER = "VL:5000"
OPP = "VL:5000"
CG_L = "VL:5000:Cross Guild"
CG = "V:3:3000:Cross Guild"
SHC_L = "VL:5000:Straw Hat Crew"
SHC = "V:2:2000:Straw Hat Crew"
KID_L = "VL:5000:Kid Pirates"


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _field_don(p):
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def _no_defense(st):
    act(st, 0, {"type": "block", "blocker_iid": None})
    act(st, 0, {"type": "pass_counter"})
    _drain(st)


def _ret_don(st, n):
    """Answer a 「return 1 or more DON!!」 prompt with n DON!!, then stop."""
    _to_choice(st)
    for _ in range(n):
        opts = [o for o in _options(st) if o.startswith("don")]
        assert opts, _options(st)
        choose(st, 0, opts[0])
    if st.pending_choice is not None and any(o.startswith("don") for o in _options(st)):
        act(st, 0, {"type": "skip_choice"})


def test_all_op09_blue_purple_ready():
    for n in [*range(42, 81), 119]:
        assert ready(f"OP09-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op09_042_buggy_leader():
    st = match(player(0, "OP09-042", don_active=5, don_given=5, hand=["V:1:1000", CG]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["don"] * 5 + ["hand:0:V:1:1000", f"hand:0:{CG}"])
    _drain(st)
    p = st.player(0)
    assert _cids(st, 0) == [CG] and p.hand == [] and "V:1:1000" in p.trash and p.don_active == 0


def test_op09_061_luffy_leader_cost():
    st = match(player(0, "OP09-061", leader_don=1, don_given=1, characters=[ch("c", "V:3:3000")]), player(1, OPP))
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 0, _inst(st, 0, "c"), catalog) == 4
    st = match(player(0, "OP09-061", characters=[ch("c", "V:3:3000")]), player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "c"), catalog) == 3


def test_op09_061_luffy_leader_don_returned():
    st = match(player(0, "OP09-061", don_active=10, don_given=10, hand=["OP09-119"]), player(1, OPP))
    play(st, 0, "OP09-119")
    _ret_don(st, 2)
    _drain(st)
    p = st.player(0)
    # 10 − 2 returned + 1 active + 1 rested
    assert _field_don(p) == 10 and p.leader_once_used
    st = match(player(0, "OP09-061", don_active=10, don_given=10, hand=["OP09-119"]), player(1, OPP))
    play(st, 0, "OP09-119")
    _ret_don(st, 1)
    _drain(st)
    assert _field_don(st.player(0)) == 9


def test_op09_062_robin_leader():
    st = match(player(0, "OP09-062", hand=["OP09-077", "V:1:1000"]), player(1, OPP))
    from battle.effects import has_banish

    assert has_banish(catalog("OP09-062"))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _to_choice(st)
    assert _options(st) == ["hand:0:OP09-077"]
    _pick(st, ["hand:0:OP09-077"])
    p = st.player(0)
    assert p.don_rested == 1 and "OP09-077" in p.trash


# ---------------------------------------------------------------- blue
def test_op09_043_alvida():
    st = match(player(0, CG_L, hand=["OP09-043", "V:5:5000"], characters=[ch("a", "OP09-043", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "a")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "V:5:5000" in o])
    _drain(st)
    assert _cids(st, 0) == ["V:5:5000"]
    st = match(player(0, LEADER, hand=["V:5:5000"], characters=[ch("a", "OP09-043", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "a")
    _drain(st)
    assert _cids(st, 0) == []


def test_op09_044_izo():
    w = "V:2:2000:Land of Wano"
    deck = [w, "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, deck=deck, hand=["V:9:9000"], characters=[ch("i", "OP09-044")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "i", "target_iid": "leader"})
    _search_pick(st, [w])
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1


def test_op09_045_cabaji():
    st = match(player(0, LEADER, characters=[ch("c", "OP09-045", rested=True), ch("m", "OP09-053")]),
               player(1, OPP, characters=[ch("a", "V:5:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "c"})
    _no_defense(st)
    assert "c" in _ids(st, 0)
    st = match(player(0, LEADER, characters=[ch("c", "OP09-045", rested=True)]), player(1, OPP, characters=[ch("a", "V:5:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "c"})
    _no_defense(st)
    assert "c" not in _ids(st, 0)


def test_op09_046_crocodile():
    bw = "V:4:4000:Baroque Works"
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP09-046", bw, "V:4:4000"]), player(1, OPP))
    play(st, 0, "OP09-046")
    _to_choice(st)
    assert all("Baroque" in o for o in _options(st) if o.startswith("hand"))
    _pick(st, [f"hand:0:{bw}"])
    assert bw in _cids(st, 0)


def test_op09_047_oden():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 5, characters=[ch("o", "OP09-047", rested=True)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "o")
    _ko_by_battle(st, "o")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op09_048_mihawk():
    st = match(player(0, LEADER, don_active=6, don_given=6, deck=["V:1:1000"] * 5, hand=["OP09-048"]), player(1, OPP))
    play(st, 0, "OP09-048")
    _drain(st)
    assert len(st.player(0).hand) == 1 and "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_op09_049_vanilla():
    assert ready("OP09-049")


def test_op09_050_nami():
    ev = "VE:1"
    deck = [ev, "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, deck=deck, characters=[ch("n", "OP09-050")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "n", "target_iid": "leader"})
    _to_choice(st)
    assert _search_options(st) == [ev]


def test_op09_051_buggy():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP09-051"]), player(1, OPP, characters=[ch("x", "V:8:8000")]))
    play(st, 0, "OP09-051")
    _drain(st)
    assert _ids(st, 1) == [] and _cids(st, 0) == [] and "OP09-051" in st.player(0).deck
    many = [ch(f"b{i}", "V:5:5000") for i in range(4)]
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP09-051"], characters=many), player(1, OPP))
    play(st, 0, "OP09-051")
    _drain(st)
    assert "OP09-051" in _cids(st, 0)


def test_op09_052_marco():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("m", "OP09-052")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]))
    st.turn_seat = 1
    play(st, 1, "OP15-100")
    _pick(st, ["m", "hand:0:V:1:1000"])
    _drain(st)
    assert _cids(st, 0) == ["OP09-052"] and st.player(0).characters[0].rested


def test_op09_053_mohji():
    deck = ["OP09-054", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=deck, hand=["OP09-053"]), player(1, OPP))
    play(st, 0, "OP09-053")
    _search_pick(st, ["OP09-054"])
    _pick(st, ["hand:0:OP09-054"])
    _drain(st)
    assert sorted(_cids(st, 0)) == ["OP09-053", "OP09-054"]


def test_op09_054_richie():
    st = match(player(0, LEADER, characters=[ch("r", "OP09-054")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "r")


def test_op09_055_vanilla():
    assert ready("OP09-055")


def test_op09_056_mr3():
    deck = ["OP09-056", CG, "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, hand=["OP09-056"]), player(1, OPP))
    play(st, 0, "OP09-056")
    _to_choice(st)
    assert _search_options(st) == [CG]


def test_op09_057_cross_guild():
    deck = [CG, "V:1:1000", "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck), hand=["OP09-057"]), player(1, OPP))
    play(st, 0, "OP09-057")
    _search_pick(st, [CG])
    assert CG in st.player(0).hand
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP09-057")
    _to_choice(st)
    assert _search_options(st) == [CG]


def test_op09_058_special_muggy_ball():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP09-058"]),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("y", "V:5:5000"), ch("z", "V:7:7000")]))
    play(st, 0, "OP09-058")
    _to_choice(st)
    assert st.pending_choice.seat == 1 and sorted(_options(st)) == ["x", "y"]
    choose(st, 1, "y")
    assert sorted(_ids(st, 1)) == ["x", "z"] and "V:5:5000" in st.player(1).hand
    st = match(player(0, LEADER, characters=[ch("m", "V:3:3000")]), player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    take_trigger(st, 0, "OP09-058")
    _to_choice(st)
    assert sorted(_options(st)) == ["m", "x"]


def test_op09_059_steam_murder():
    st = match(player(0, LEADER, hand=["OP09-059", "V:1:1000", "V:2:2000"], deck=["V:9:9000"] * 5, don_active=2, don_given=2),
               player(1, OPP), turn_seat=1)
    _counter(st, "OP09-059")
    _pick(st, ["leader", "hand:0:V:1:1000", "hand:0:V:2:2000"])
    _drain(st)
    p = st.player(0)
    assert power(st, 0, "leader") == 8000 and p.trash.count("V:9:9000") == 2 and p.hand == []


def test_op09_059_trigger():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 3), player(1, OPP))
    take_trigger(st, 0, "OP09-059")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"]


def test_op09_060_karaburi():
    st = match(player(0, CG_L, hand=["V:1:1000", "V:2:2000"], deck=["V:3:3000"] * 5, stages=[ch("k", "OP09-060")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["hand:0:V:1:1000", "hand:0:V:2:2000"])
    _drain(st)
    p = st.player(0)
    assert p.hand == ["V:3:3000", "V:3:3000"] and p.deck[-2:] in (["V:1:1000", "V:2:2000"], ["V:2:2000", "V:1:1000"])
    assert p.stages[0].rested


# ---------------------------------------------------------------- purple
def test_op09_063_vanilla():
    assert ready("OP09-063")


def test_op09_064_killer():
    st = match(player(0, KID_L, don_active=5, don_given=5, hand=["OP09-064"], leader_rested=True), player(1, OPP))
    play(st, 0, "OP09-064")
    _pick(st, ["don:rested"])
    _drain(st)
    assert not st.player(0).leader_rested and st.player(0).don_given == 4


def test_op09_065_sanji():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP09-065"]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP09-065")
    _ret_don(st, 1)
    _drain(st)
    iid = _ids(st, 0)[0]
    assert "rush" in keywords(st, 0, iid) and _inst(st, 1, "x").rested and st.player(0).don_given == 6


def test_op09_066_jinbe():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-066"]),
               player(1, OPP, don_active=6, don_given=6, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP09-066")
    _drain(st)
    assert _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-066"]),
               player(1, OPP, don_active=4, don_given=4, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP09-066")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_op09_067_vanilla():
    assert ready("OP09-067")


def test_op09_068_chopper():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("c", "OP09-068", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _ret_don(st, 1)
    _drain(st)
    assert not _inst(st, 0, "c").rested and "blocker" in keywords(st, 0, "c")


def test_op09_069_law():
    h = "V:2:2000:Heart Pirates"
    deck = ["V:1:1000:Heart Pirates", h, "V:1:1000", "V:1:1000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck, hand=["OP09-069"]), player(1, OPP))
    play(st, 0, "OP09-069")
    _to_choice(st)
    assert _search_options(st) == [h]


def test_op09_070_nami():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP09-070"]), player(1, OPP))
    play(st, 0, "OP09-070")
    _ret_don(st, 1)
    _pick(st, ["leader"])
    _drain(st)
    p = st.player(0)
    assert p.leader_don == 2 and _field_don(p) == 4


def test_op09_071_robin():
    st = match(player(0, LEADER, characters=[ch("r", "OP09-071")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "r")


def test_op09_072_franky():
    st = match(player(0, LEADER, don_active=6, don_given=6, deck=["V:1:1000"] * 5, hand=["OP09-072", "V:9:9000"]), player(1, OPP))
    play(st, 0, "OP09-072")
    _pick(st, ["don:rested", "don:rested", "hand:0:V:9:9000"])
    _drain(st)
    p = st.player(0)
    assert p.hand == ["V:1:1000", "V:1:1000"] and p.don_given == 4 and "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_op09_073_brook():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", "OP09-073")]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000"), ch("z", "V:5:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _ret_don(st, 1)
    _pick(st, ["x", "y"])
    assert power(st, 1, "x") == 1000 and power(st, 1, "y") == 2000 and power(st, 1, "z") == 5000


def test_op09_074_pell():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP09-119"], characters=[ch("p", "OP09-074")]), player(1, OPP))
    play(st, 0, "OP09-119")
    _ret_don(st, 1)
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 6000


def test_op09_075_kid():
    st = match(player(0, KID_L, don_active=3, don_given=3, life=["V:1:1000", "V:2:2000"], hand=["OP09-075"]), player(1, OPP))
    play(st, 0, "OP09-075")
    _pick(st, ["life:top"])
    _drain(st)
    p = st.player(0)
    assert "V:1:1000" in p.hand and p.don_given == 4 and p.don_active == 1
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000", "V:2:2000"], hand=["OP09-075"]), player(1, OPP))
    play(st, 0, "OP09-075")
    _pick(st, ["life:top"])
    _drain(st)
    assert st.player(0).don_given == 3


def test_op09_076_zoro():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-076"]), player(1, OPP))
    play(st, 0, "OP09-076")
    _ret_don(st, 1)
    _drain(st)
    p = st.player(0)
    assert p.don_given == 4 and p.don_active == 1


def test_op09_077_gum_gum_thunder():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-077"]),
               player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:5:7000")]))
    play(st, 0, "OP09-077")
    _pick(st, ["don:active", "don:active", "x"])
    _drain(st)
    assert _ids(st, 1) == ["y"] and st.player(0).don_given == 2
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP09-077")
    _drain(st)
    assert st.player(0).don_given == 2 and st.player(0).don_active == 2


def test_op09_078_gum_gum_giant():
    st = match(player(0, SHC_L, don_active=3, don_given=3, hand=["OP09-078", "V:9:9000"], deck=["V:1:1000"] * 5), player(1, OPP), turn_seat=1)
    _counter(st, "OP09-078")
    _pick(st, ["don:rested", "don:rested", "hand:0:V:9:9000", "leader"])
    _drain(st)
    p = st.player(0)
    assert power(st, 0, "leader") == 9000 and p.hand == ["V:1:1000", "V:1:1000"] and p.don_given == 1
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP09-078", "V:9:9000"], deck=["V:1:1000"] * 5), player(1, OPP), turn_seat=1)
    _counter(st, "OP09-078")
    _pick(st, ["don:rested", "don:rested", "hand:0:V:9:9000"])
    _drain(st)
    assert power(st, 0, "leader") == 5000 and st.player(0).hand == []


def test_op09_079_gum_gum_jump_rope():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP09-079"], deck=["V:1:1000"] * 5),
               player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:6000")]))
    play(st, 0, "OP09-079")
    _pick(st, ["don:active", "don:active", "x"])
    _drain(st)
    assert _inst(st, 1, "x").rested and st.player(0).hand == ["V:1:1000"]


def test_op09_080_sunny():
    st = match(player(0, LEADER, don_active=1, don_given=1, stages=[ch("s", "OP09-080")], characters=[ch("c", SHC)]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]))
    st.turn_seat = 1
    play(st, 1, "OP15-100")
    _pick(st, ["c"])
    _drain(st)
    p = st.player(0)
    assert p.stages[0].rested and p.don_given == 2 and p.don_rested == 1


def test_op09_119_luffy():
    st = match(player(0, LEADER, don_active=10, don_given=10, deck=["V:1:1000"] * 5, hand=["OP09-119"]), player(1, OPP))
    play(st, 0, "OP09-119")
    _ret_don(st, 1)
    _drain(st)
    iid = _ids(st, 0)[0]
    assert st.player(0).hand == ["V:1:1000"] and "rush" in keywords(st, 0, iid) and can_attack(st, 0, iid)
