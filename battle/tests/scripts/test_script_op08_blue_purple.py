"""OP-08 blue and purple cards (leaders 057, 058; OP08-040 to OP08-077, OP08-119) run in script mode."""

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
WB_L = "VL:5000:Whitebeard Pirates"
WB = "V:2:2000:Whitebeard Pirates"
WB2 = "V:3:3000:Whitebeard Pirates"
BMP_L = "VL:5000:Big Mom Pirates"
AKP_L = "VL:5000:Animal Kingdom Pirates"
DECK = ["V:1:1000"] * 8


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _field_don(p):
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def _place(st, token, where="deck:bottom"):
    """Answer a 「place 1 card from your hand at the top or bottom of your deck」 prompt."""
    _to_choice(st)
    choose(st, 0, next(o for o in _options(st) if o.endswith(token)))
    _to_choice(st)
    if st.pending_choice is not None and "deck:top" in _options(st):
        choose(st, 0, where)


def test_all_op08_blue_purple_ready():
    for n in [*range(40, 78), 119]:
        assert ready(f"OP08-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op08_057_king_leader():
    st = match(player(0, "OP08-057", don_active=4, don_given=4, deck=list(DECK), hand=["V:1:1000"] * 5), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "opt:0")
    _drain(st)
    assert len(st.player(0).hand) == 6 and st.player(0).don_given == 2
    st = match(player(0, "OP08-057", don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3
    assert not _activate(st, "leader")


def test_op08_058_pudding_leader():
    st = match(player(0, "OP08-058", don_given=0, life=["V:1:1000"] * 3), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["life:top"])
    p = st.player(0)
    assert p.life_face[:2] == [True, True] and p.don_rested == 1
    st = match(player(0, "OP08-058", life=["V:1:1000"] * 3), player(1, OPP))
    st.player(0).life_face = [False, True, False]
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).don_rested == 0


# ---------------------------------------------------------------- blue
def test_op08_040_atmos():
    st = match(player(0, WB_L, don_active=4, don_given=4, hand=["OP08-040", WB, WB2]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "OP08-040")
    _to_choice(st)
    while st.pending_choice is not None:
        opts = _options(st)
        choose(st, 0, "x" if "x" in opts else opts[0])
        _to_choice(st)
    p = st.player(0)
    assert "V:4:4000" in st.player(1).hand and sorted(p.hand) == sorted([WB, WB2])


def test_op08_041_aphelandra():
    st = match(player(0, "VL:5000:Kuja Pirates", characters=[ch("a", "OP08-041")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert _activate(st, "a")
    _pick(st, ["x"])
    assert "OP08-041" in st.player(0).hand and st.player(1).deck[-1] == "V:1:1000"


def test_op08_042_weevil():
    st = match(player(0, LEADER, characters=[ch("w", "OP08-042", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "w", "target_iid": "leader"})
    _pick(st, ["x"])
    assert "V:3:3000" in st.player(1).hand


def test_op08_043_newgate():
    st = match(player(0, WB_L, don_active=10, don_given=10, life=["V:1:1000"] * 2, hand=["OP08-043"]),
               player(1, OPP, hand=["V:1:1000"] * 3, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP08-043")
    _drain(st)
    assert [r.get("iid") for r in st.player(1).attack_tax_rules] == ["x"]
    st = match(player(0, WB_L, don_active=10, don_given=10, life=["V:1:1000"] * 3, hand=["OP08-043"]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP08-043")
    _drain(st)
    assert st.player(1).attack_tax_rules == []


def test_op08_044_kingdew():
    st = match(player(0, LEADER, hand=[WB, WB2], characters=[ch("k", "OP08-044")]), player(1, OPP))
    assert _activate(st, "k")
    _to_choice(st)
    while st.pending_choice is not None:
        choose(st, 0, _options(st)[0])
        _to_choice(st)
    assert power(st, 0, "k") == 6000 and len(st.player(0).hand) == 2
    assert not _activate(st, "k")


def test_op08_045_thatch():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("t", "OP08-045")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["t"])
    _drain(st)
    p = st.player(0)
    assert "OP08-045" in p.trash and p.hand == ["V:1:1000"]


def test_op08_046_shakuyaku():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP08-055", WB, WB2], characters=[ch("s", "OP08-046")]),
               player(1, OPP, hand=["V:1:1000"] * 5, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP08-055")
    _to_choice(st)
    while st.pending_choice is not None:
        opts = _options(st)
        choose(st, st.pending_choice.seat, "x" if "x" in opts else opts[0])
        _to_choice(st)
    _drain(st)
    # Removed by your effect → the opponent puts 1 card from hand at the bottom, then rest this.
    assert len(st.player(1).hand) == 4 and st.player(1).deck[-1] == "V:1:1000" and _inst(st, 0, "s").rested


def test_op08_047_jozu():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP08-047"], characters=[ch("a", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP08-047")
    _pick(st, ["a", "x"])
    assert "V:1:1000" in st.player(0).hand and "V:6:6000" in st.player(1).hand


def test_op08_048_vanilla():
    assert ready("OP08-048")


def test_op08_049_speed_jil():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP08-049"], deck=[WB, *DECK]), player(1, OPP))
    play(st, 0, "OP08-049")
    _to_choice(st)
    _search_pick(st, [])
    _drain(st)
    assert "rush" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP08-049"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP08-049")
    _to_choice(st)
    _search_pick(st, [])
    _drain(st)
    assert "rush" not in keywords(st, 0, _ids(st, 0)[0])


def test_op08_050_namule():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-050"], deck=["V:7:7000", "V:8:8000", *DECK]), player(1, OPP))
    play(st, 0, "OP08-050")
    _place(st, "V:7:7000", "deck:top")
    _place(st, "V:8:8000", "deck:bottom")
    _drain(st)
    p = st.player(0)
    assert p.hand == [] and p.deck[0] == "V:7:7000" and p.deck[-1] == "V:8:8000"
    assert "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_op08_051_buckin():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-051"], characters=[ch("w", "OP08-042")]), player(1, OPP))
    play(st, 0, "OP08-051")
    _pick(st, ["w"])
    assert power(st, 0, "w") == 7000


def test_op08_052_ace():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP08-052"], deck=[WB, *DECK]), player(1, OPP))
    play(st, 0, "OP08-052")
    _search_pick(st, [WB])
    _drain(st)
    assert WB in _cids(st, 0)


def test_op08_053_thank_you():
    deck = [WB, "OP08-052", "V:1:1000", *DECK]
    st = match(player(0, WB_L, don_active=1, don_given=1, deck=list(deck), hand=["OP08-053"]), player(1, OPP))
    play(st, 0, "OP08-053")
    _to_choice(st)
    assert sorted(_search_options(st)) == sorted([WB, "OP08-052"])
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP08-053")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op08_054_cant_take_our_king():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-054"], deck=[WB, *DECK]),
               player(1, OPP, characters=[ch("a", "V:4:5000")]), turn_seat=1)
    _counter(st, "OP08-054")
    _pick(st, ["leader"])
    _search_pick(st, [WB])
    _drain(st)
    assert power(st, 0, "leader") == 8000 and WB in _cids(st, 0)


def test_op08_055_phoenix_brand():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP08-055", WB, WB2]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP08-055")
    _to_choice(st)
    while st.pending_choice is not None:
        opts = _options(st)
        choose(st, 0, "x" if "x" in opts else opts[0])
        _to_choice(st)
    assert _ids(st, 1) == [] and st.player(1).deck[-1] == "V:6:6000"


def test_op08_056_moby_dick():
    st = match(player(0, LEADER, deck=["V:7:7000", *DECK], stages=[ch("m", "OP08-056")], characters=[ch("w", WB)]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]))
    st.turn_seat = 0
    st.player(0).hand = ["OP08-047"]
    st.player(0).don_active = 6
    st.player(0).don_given = 6
    play(st, 0, "OP08-047")
    _to_choice(st)
    choose(st, 0, "w")
    _to_choice(st)
    if st.pending_choice is not None and st.pending_choice.optional and "w" not in _options(st):
        act(st, 0, {"type": "skip_choice"})
    _place(st, "V:7:7000", "deck:top")
    _drain(st)
    assert st.player(0).deck[0] == "V:7:7000"


def test_op08_056_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP08-056")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP08-056"]


# ---------------------------------------------------------------- purple
def test_op08_059_alber():
    st = match(player(0, AKP_L, don_active=10, don_given=10, hand=["OP08-060"], characters=[ch("a", "OP08-059")]), player(1, OPP))
    assert _activate(st, "a")
    _pick(st, ["hand:0:OP08-060"])
    _drain(st)
    assert "OP08-060" in _cids(st, 0) and "OP08-059" in st.player(0).trash


def test_op08_060_king():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP08-060"]), player(1, OPP, don_active=5, don_given=5))
    play(st, 0, "OP08-060")
    _pick(st, ["don:active"])
    _drain(st)
    assert "rush" in keywords(st, 0, _ids(st, 0)[0])
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP08-060"]), player(1, OPP, don_active=4, don_given=4))
    play(st, 0, "OP08-060")
    _pick(st, ["don:active"])
    _drain(st)
    assert "rush" not in keywords(st, 0, _ids(st, 0)[0])


def test_op08_061_oven():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("o", "OP08-061")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "o", "target_iid": "leader"})
    _pick(st, ["don:active", "x"])
    assert _ids(st, 1) == []


def test_op08_062_katakuri():
    st = match(player(0, BMP_L, hand=["OP08-063"], characters=[ch("k", "OP08-062")]), player(1, OPP, don_active=6, don_given=6))
    assert _activate(st, "k")
    _pick(st, ["hand:0:OP08-063"])
    _drain(st)
    assert "OP08-063" in _cids(st, 0)
    st = match(player(0, BMP_L, hand=["OP08-063"], characters=[ch("k", "OP08-062")]), player(1, OPP, don_active=5, don_given=5))
    assert _activate(st, "k")
    _drain(st)
    assert "OP08-063" in st.player(0).hand


def test_op08_063_katakuri():
    st = match(player(0, LEADER, don_active=6, don_given=6, life=["V:1:1000"] * 2, hand=["OP08-063"]), player(1, OPP))
    st.player(0).life_face = [True, False]
    play(st, 0, "OP08-063")
    _pick(st, ["life:top"])
    p = st.player(0)
    assert p.life_face[0] is False and p.don_given == 7 and p.don_active == 1


def test_op08_064_cracker():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-072"], characters=[ch("c", "OP08-064")]), player(1, OPP))
    assert _activate(st, "c")
    _pick(st, ["don:active", "hand:0:OP08-072"])
    _drain(st)
    assert "OP08-072" in _cids(st, 0)


def test_op08_065_vanilla():
    assert ready("OP08-065")


def test_op08_066_brulee():
    st = match(player(0, LEADER, don_given=0, characters=[ch("b", "OP08-066", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")
    _ko_by_battle(st, "b")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op08_067_pudding():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP08-060"], characters=[ch("p", "OP08-067")]), player(1, OPP))
    play(st, 0, "OP08-060")
    _pick(st, ["don:active"])
    _drain(st)
    p = st.player(0)
    assert _field_don(p) == 8 and p.don_rested >= 1


def test_op08_068_perospero():
    st = match(player(0, LEADER, characters=[ch("p", "OP08-068", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "p")
    _drain(st)
    assert st.player(0).don_rested == 1
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP08-068")
    _pick(st, ["don:active"])
    _drain(st)
    assert "OP08-068" in _cids(st, 0) and st.player(0).don_given == 0


def test_op08_069_linlin():
    st = match(player(0, LEADER, don_active=10, don_given=10, deck=["V:7:7000", *DECK], life=["V:1:1000"], hand=["OP08-069", "V:9:9000"]),
               player(1, OPP, life=["V:2:2000"], characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP08-069")
    _pick(st, ["don:active", "hand:0:V:9:9000", "x", "life:top"])
    _drain(st)
    assert st.player(0).life[0] == "V:7:7000" and st.player(1).life[0] == "V:6:6000" and _ids(st, 1) == []


def test_op08_070_baron_tamago():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP08-073"], characters=[ch("b", "OP08-070", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "b")
    _pick(st, ["don:active", "hand:0:OP08-073"])
    _drain(st)
    assert "OP08-073" in _cids(st, 0)


def test_op08_071_niwatori():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["OP08-070", *DECK], characters=[ch("n", "OP08-071", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "n")
    _to_choice(st)
    while st.pending_choice is not None:
        opts = _options(st)
        pick = [o for o in opts if o.endswith("OP08-070")] or opts
        choose(st, 0, pick[0])
        _to_choice(st)
    _drain(st)
    assert "OP08-070" in _cids(st, 0) and "OP08-070" not in st.player(0).deck


def test_op08_072_biscuit_warrior():
    st = match(player(0, LEADER, characters=[ch("b", "OP08-072")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_op08_073_hiyoko():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["OP08-071", *DECK], characters=[ch("h", "OP08-073", rested=True)]),
               player(1, OPP))
    _ko_by_battle(st, "h")
    _to_choice(st)
    while st.pending_choice is not None:
        opts = _options(st)
        pick = [o for o in opts if o.endswith("OP08-071")] or opts
        choose(st, 0, pick[0])
        _to_choice(st)
    _drain(st)
    assert "OP08-071" in _cids(st, 0)


def test_op08_074_black_maria():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("b", "OP08-074")]), player(1, OPP, don_active=4, don_given=4))
    assert _activate(st, "b")
    _drain(st)
    assert _field_don(st.player(0)) == 7
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _field_don(st.player(0)) == 4


def test_op08_075_candy_maiden():
    st = match(player(0, LEADER, don_active=2, don_given=2, life=["V:1:1000"] * 2, hand=["OP08-075"]),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    st.player(0).life_face = [True, True]
    play(st, 0, "OP08-075")
    _pick(st, ["don:active", "x"])
    _drain(st)
    assert _inst(st, 1, "x").rested and st.player(0).life_face == [False, False]


def test_op08_076_its_to_die_for():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-076"]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP08-076")
    _drain(st)
    assert st.player(0).don_given == 5
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP08-076"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP08-076")
    _drain(st)
    assert st.player(0).don_given == 4


def test_op08_077_conquest_of_the_sea():
    st = match(player(0, AKP_L, don_active=8, don_given=8, hand=["OP08-077"]),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("y", "V:5:5000"), ch("z", "V:7:7000")]))
    play(st, 0, "OP08-077")
    _pick(st, ["don:active", "don:active", "x", "y"])
    assert _ids(st, 1) == ["z"]


def test_op08_119_kaido_linlin():
    st = match(player(0, LEADER, don_active=10, don_given=10, deck=["V:7:7000", *DECK], life=["V:1:1000"],
                      characters=[ch("k", "OP08-119"), ch("a", "V:1:1000")]),
               player(1, OPP, life=["V:2:2000", "V:3:3000"], characters=[ch("x", "V:9:9000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _to_choice(st)
    while st.pending_choice is not None and str(_options(st)[0]).startswith("don"):
        choose(st, 0, _options(st)[0])
        _to_choice(st)
    _drain(st)
    assert _ids(st, 0) == ["k"] and _ids(st, 1) == [] and st.player(0).life[0] == "V:7:7000" and st.player(1).life == ["V:3:3000"]
