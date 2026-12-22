"""OP-12 blue and purple cards (OP12-040 to OP12-080) run in script mode."""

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
    _ko_by_battle,
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
NAVY_L = "VL:5000:Navy"
SANJI_L = "OP12-041"
ROSI_L = "OP12-061"
KUZAN_L = "OP12-040"
EV = "VE:1:x"


def _attack(st, attacker, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def _iid(st, cid, seat=0):
    return next(c.iid for c in st.player(seat).characters if c.card_id == cid)


def test_all_op12_040_080_ready():
    for n in range(40, 81):
        assert ready(f"OP12-{n:03d}"), n


def test_op12_040_kuzan_leader():
    st = match(player(0, KUZAN_L, don_active=5, don_given=5, hand=["OP12-046", "V:1:1000", "V:1:1000"], deck=["V:2:2000"] * 4), player(1, OPP))
    play(st, 0, "OP12-046")
    _drain(st)
    assert st.player(0).hand == ["V:2:2000", "V:2:2000"]
    st = match(player(0, KUZAN_L, don_rested=1, don_given=1, hand=["V:1:1000"], deck=["V:2:2000"] * 4,
                      characters=[ch("o", "OP12-044")]), player(1, OPP))
    assert _activate(st, "o")
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert st.player(0).hand == ["V:2:2000"]


def test_op12_041_sanji_leader():
    st = match(player(0, SANJI_L, don_active=2, don_given=2, hand=["OP12-059"], deck=["V:2:2000"] * 3), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["hand:0:OP12-059"])
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"] and st.player(0).don_given == 1 and "OP12-059" in st.player(0).trash
    assert not _activate(st, "leader")
    st = match(player(0, SANJI_L, don_active=3, don_given=3), player(1, OPP, don_active=3, don_given=3))
    _attack(st, "leader")
    _drain(st)
    assert st.player(0).don_given == 4 and st.player(0).don_rested == 1
    st = match(player(0, SANJI_L, don_active=4, don_given=4), player(1, OPP, don_active=3, don_given=3))
    _attack(st, "leader")
    _drain(st)
    assert st.player(0).don_given == 4


def test_op12_042_alvida():
    from battle.engine import effective_character_cost

    st = match(player(0, LEADER, characters=[ch("a", "OP12-042"), ch("x", "V:5:1000"), ch("y", "V:6:1000")]), player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 5
    st.player(0).characters.pop()
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 4
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "OP12-042")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(1).deck[-1] == "V:1:1000"


def test_op12_043_kuzan():
    from battle.engine import effective_character_cost

    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("k", "OP12-043")]), player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "k"), catalog) == 7
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP12-043", "V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP12-043")
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert "x" in st.player(1).deny_attack_until_opp_end_iids


def test_op12_044_sakazuki():
    st = match(player(0, NAVY_L, don_active=7, don_given=7, deck=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP12-044")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, LEADER, don_active=7, don_given=7, deck=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP12-044")
    _drain(st)
    assert st.player(0).hand == []


def test_op12_046_zephyr():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP12-046", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP12-046")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).trash == ["V:1:1000"]
    st = match(player(0, LEADER, characters=[ch("z", "OP12-046")]), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:6000")]))
    assert _activate(st, "z")
    _to_choice(st)
    assert _options(st) == ["z"]
    choose(st, 0, "z")
    _to_choice(st)
    assert sorted(_options(st)) == ["x"]
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:5:5000"] and _ids(st, 0) == []


def test_op12_047_sengoku():
    deck = ["V:1:1000:Navy", "OP12-047", "V:2:2000:Navy", "V:3:3000:Navy", "V:1:1000"]
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP12-047", "V:1:1000"], deck=deck), player(1, OPP))
    play(st, 0, "OP12-047")
    _pick(st, ["hand:0:V:1:1000"])
    assert "OP12-047" not in _search_options(st) and len(_search_options(st)) == 3
    _search_pick(st, ["V:1:1000:Navy", "V:2:2000:Navy"])
    assert sorted(st.player(0).hand) == ["V:1:1000:Navy", "V:2:2000:Navy"]


def test_op12_048_rosinante():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("r", "OP12-048"), ch("n", "OP12-050")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["n", "hand:0:V:1:1000"])
    assert "n" in _ids(st, 0) and _inst(st, 0, "r").rested and st.player(0).hand == []
    st = match(player(0, LEADER, hand=[], characters=[ch("r", "OP12-048"), ch("n", "OP12-050")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["n"])
    assert "n" not in _ids(st, 0)


def test_op12_050_saul():
    st = match(player(0, LEADER, characters=[ch("s", "OP12-050")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s")


def test_op12_051_hina():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("h", "OP12-051"), ch("a", "V:1:9000")]),
               player(1, OPP, characters=[ch("b", "OP12-050"), ch("c", "OP13-089")]))
    assert _activate(st, "h")
    _pick(st, ["hand:0:V:1:1000", "c"])
    _attack(st, "a")
    blocks = [a.get("blocker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "block"]
    assert "b" in blocks and "c" not in blocks


def test_op12_053_borsalino():
    st = match(player(0, NAVY_L, hand=["V:1:1000", "V:1:1000"], characters=[ch("b", "OP12-053")]),
               player(1, OPP, don_active=12, don_given=12, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "b") and power(st, 0, "b") == 6000
    play(st, 1, "OP15-100")
    _pick(st, ["b", "hand:0:V:1:1000"])
    assert "b" in _ids(st, 0) and len(st.player(0).hand) == 1
    play(st, 1, "OP15-100")
    _pick(st, ["b"])
    assert "b" not in _ids(st, 0)
    st = match(player(0, LEADER, characters=[ch("b", "OP12-053")]), player(1, OPP), turn_seat=1)
    assert "blocker" not in keywords(st, 0, "b")
    st = match(player(0, KUZAN_L, hand=["V:1:1000"], deck=["V:2:2000"] * 2, characters=[ch("b", "OP12-053")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["b", "hand:0:V:1:1000"])
    assert st.player(0).hand == ["V:2:2000"]


def test_op12_054_teach():
    st = match(player(0, "VL:5000:The Seven Warlords of the Sea", don_active=1, don_given=1),
               player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    play(st, 0, "OP12-054")
    _to_choice(st)
    assert sorted(_options(st)) == ["x"]


def test_op12_056_garp():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP12-056", "V:1:1000", "OP12-044", "OP12-045"]), player(1, OPP))
    play(st, 0, "OP12-056")
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _to_choice(st)
    opts = _options(st)
    assert any("OP12-044" in o for o in opts) and any("OP12-045" in o for o in opts)
    _pick(st, [o for o in opts if "OP12-044" in o])
    assert "OP12-044" in _cids(st, 0)


def test_op12_057_event():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-057", "V:1:1000"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-057")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).hand == []
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["V:2:2000"]), player(1, OPP))
    take_trigger(st, 0, "OP12-057")
    _pick(st, ["hand:0:V:1:1000"])
    assert st.player(0).hand == ["V:2:2000"]


def test_op12_058_event():
    wb = "V:9:9000:Whitebeard Pirates"
    st = match(player(0, "VL:5000:Whitebeard Pirates", don_active=9, don_given=9, hand=["OP12-058"], deck=[wb, "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP12-058")
    _pick(st, [f"deck:0:{wb}"])
    c = _iid(st, wb)
    assert "rush" in keywords(st, 0, c) and st.player(0).deck == ["V:1:1000"]
    st = match(player(0, "VL:5000:Whitebeard Pirates", don_active=9, don_given=9, hand=["OP12-058"], deck=["V:9:9000", "V:1:1000"]),
               player(1, OPP))
    play(st, 0, "OP12-058")
    _drain(st)
    assert st.player(0).deck == ["V:9:9000", "V:1:1000"] and st.player(0).characters == []


def test_op12_059_event():
    st = match(player(0, "OP12-041", don_active=1, don_given=1, hand=["OP12-059"], deck=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP12-059")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-059"], trash=[EV] * 4), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-059")
    _drain(st)
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-059"], trash=[EV] * 3), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-059")
    _drain(st)
    assert power(st, 0, "leader") == 9000  # Q&A: this card is the 4th Event
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-059"], trash=[EV] * 2), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-059")
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_op12_060_event():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP12-060"] + ["V:1:1000"] * 6, deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "OP12-060")
    _to_choice(st)
    act(st, 0, {"type": "select_choice", "target_iid": "opt:1"})
    _drain(st)
    assert len(st.player(0).hand) == 8
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP12-060"]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "OP12-060")
    _to_choice(st)
    act(st, 0, {"type": "select_choice", "target_iid": "opt:0"})
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:4:4000"]


def test_op12_061_rosinante_leader():
    st = match(player(0, ROSI_L, life=["V:1:1000"] * 2, characters=[ch("l", "OP12-073", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "l")
    _pick(st, ["life:top"])
    _drain(st)
    assert "l" in _ids(st, 0) and len(st.player(0).life) == 1
    from battle.engine import effective_play_cost

    st = match(player(0, ROSI_L, don_active=9, don_given=9, hand=["OP12-073", "V:2:2000"]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert effective_play_cost(st, 0, "OP12-073", catalog) == 5
    play(st, 0, "V:2:2000")
    assert effective_play_cost(st, 0, "OP12-073", catalog) == 5


def test_op12_062_sora():
    st = match(player(0, SANJI_L, don_active=1, don_given=1, deck=["V:1:1000"]), player(1, OPP, don_given=2, don_rested=2))
    play(st, 0, "OP12-062")
    _drain(st)
    assert st.player(0).don_given == 2 and st.player(0).hand == ["V:1:1000"]
    st = match(player(0, SANJI_L, don_active=3, don_given=3, deck=["V:1:1000"]), player(1, OPP, don_given=2, don_rested=2))
    play(st, 0, "OP12-062")
    _drain(st)
    assert st.player(0).hand == []


def test_op12_063_reiju():
    from battle.engine import effective_character_cost

    st = match(player(0, LEADER, trash=[EV] * 4, characters=[ch("r", "OP12-063")]), player(1, OPP))
    assert power(st, 0, "r") == 7000 and effective_character_cost(st, 0, _inst(st, 0, "r"), catalog) == 9
    assert "blocker" in keywords(st, 0, "r")
    st.player(0).trash = [EV] * 3
    assert power(st, 0, "r") == 5000


def test_op12_065_ivankov():
    st = match(player(0, LEADER, trash=[EV] * 4, characters=[ch("i", "OP12-065", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "i")
    _ko_by_battle(st, "i")
    _pick(st, [EV])
    _drain(st)
    assert EV in st.player(0).hand


def test_op12_066_carne():
    st = match(player(0, LEADER, trash=[EV] * 4, characters=[ch("c", "OP12-066")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")
    st.player(0).trash = []
    assert "blocker" not in keywords(st, 0, "c")


def test_op12_069_crocodile():
    st = match(player(0, "VL:5000:Baroque Works", don_active=1, don_given=1, characters=[ch("c", "OP12-069")]), player(1, OPP), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000 and st.player(0).don_given == 0


def test_op12_070_sanji():
    st = match(player(0, LEADER, trash=[EV] * 10, characters=[ch("s", "OP12-070")]), player(1, OPP))
    assert power(st, 0, "s") == 7000
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("s", "OP12-070")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["s"])
    _drain(st)
    assert "s" in _ids(st, 0) and st.player(0).don_given == 0


def test_op12_071_pudding():
    deck = ["OP12-070", EV, "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP12-071")
    _to_choice(st)
    assert sorted(_search_options(st)) == sorted(["OP12-070", EV])


def test_op12_072_zeff():
    st = match(player(0, SANJI_L, don_active=2, don_given=2, hand=["OP12-059"], characters=[ch("z", "OP12-072", summoning_sick=True)]),
               player(1, OPP))
    assert "rush" not in keywords(st, 0, "z")
    assert _activate(st, "leader")
    _drain(st)
    assert "rush" in keywords(st, 0, "z")


def test_op12_073_law():
    st = match(player(0, LEADER, don_active=7, don_given=7, characters=[ch("r", "OP12-048"), ch("h", "V:1:1000:Heart Pirates"),
                                                                        ch("o", "V:1:1000")]),
               player(1, OPP, don_given=8, don_rested=8))
    play(st, 0, "OP12-073")
    _drain(st)
    assert st.player(0).don_given == 8 and power(st, 0, "r") == 2000 and power(st, 0, "h") == 2000 and power(st, 0, "o") == 1000
    st = match(player(0, LEADER, don_active=7, don_given=7, characters=[ch("h", "V:1:1000:Heart Pirates")]),
               player(1, OPP, don_given=6, don_rested=6))
    play(st, 0, "OP12-073")
    _drain(st)
    assert st.player(0).don_given == 7 and power(st, 0, "h") == 1000


def test_op12_074_patty():
    st = match(player(0, SANJI_L, don_active=3, don_given=3, hand=["OP12-074", EV]), player(1, OPP))
    play(st, 0, "OP12-074")
    _pick(st, [f"hand:0:{EV}"])
    assert st.player(0).don_given == 4 and st.player(0).don_active == 1


def test_op12_075_all_sunday():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, don_given=5, don_rested=5, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP12-075")
    _to_choice(st)
    choose(st, 0, "x")
    pc = st.pending_choice
    assert pc is not None and pc.seat == 1 and pc.options == ["yes"]
    act(st, 1, {"type": "select_choice", "target_iid": "yes"})
    assert st.player(1).don_active == 1 and _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP12-075")
    _drain(st)
    assert "OP12-075" in _cids(st, 0) and st.player(0).don_given == 0


def test_op12_077_event():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP12-077"], characters=[ch("l", "OP12-073")]),
               player(1, OPP, characters=[ch("b", "OP12-050")]))
    play(st, 0, "OP12-077")
    _pick(st, ["l"])
    assert power(st, 0, "l") == 10000
    _attack(st, "l")
    assert not any(a["type"] == "block" and a.get("blocker_iid") == "b" for a in legal_actions(st, 1, catalog))
    st = match(player(0, LEADER, deck=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP12-077")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"]


def test_op12_078_event():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP12-078"], deck=["V:1:1000", "V:2:2000", "V:3:3000"]),
               player(1, OPP, don_given=3, don_rested=3, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP12-078")
    _pick(st, ["x"])
    assert st.player(0).hand == ["V:1:1000"] and power(st, 1, "x") == 2000
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP12-078"], deck=["V:1:1000", "V:2:2000", "V:3:3000"]),
               player(1, OPP, don_given=3, don_rested=3, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP12-078")
    _drain(st)
    assert st.player(0).hand == [] and power(st, 1, "x") == 5000


def test_op12_079_event():
    st = match(player(0, SANJI_L, don_active=1, don_given=1, hand=["OP12-079"], deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]),
               player(1, OPP))
    play(st, 0, "OP12-079")
    _search_pick(st, ["V:2:2000"])
    assert st.player(0).hand == ["V:2:2000"] and st.player(0).deck[0] == "V:4:4000"


def test_op12_080_baratie():
    st = match(player(0, SANJI_L, deck=[EV, "V:1:1000", "V:1:1000", "V:1:1000"], stages=[ch("b", "OP12-080")]), player(1, OPP))
    assert _activate(st, "b")
    _search_pick(st, [EV])
    assert st.player(0).stages == [] and EV in st.player(0).hand and "OP12-080" in st.player(0).deck
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP12-080")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP12-080"]


def test_op12_045_vanilla():
    assert ready("OP12-045")


def test_op12_049_vanilla():
    assert ready("OP12-049")


def test_op12_052_vanilla():
    assert ready("OP12-052")


def test_op12_055_vanilla():
    assert ready("OP12-055")


def test_op12_064_vanilla():
    assert ready("OP12-064")


def test_op12_067_vanilla():
    assert ready("OP12-067")


def test_op12_068_vanilla():
    assert ready("OP12-068")


def test_op12_076_vanilla():
    assert ready("OP12-076")
