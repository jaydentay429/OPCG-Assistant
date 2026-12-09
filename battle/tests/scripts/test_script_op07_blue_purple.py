"""OP-07 blue and purple cards (leaders 038, 059; OP07-039 to OP07-078) run in script mode."""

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
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
SW_L = "VL:5000:The Seven Warlords of the Sea"
FOXY_L = "VL:5000:Foxy Pirates"
KUJA = "V:2:2000:Kuja Pirates"
FOXY = "V:2:2000:Foxy Pirates"
DECK = ["V:1:5000"] * 10


def test_all_op07_blue_purple_ready():
    for n in range(38, 79):
        assert ready(f"OP07-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op07_038_hancock_leader():
    st = match(player(0, "OP07-038", don_active=5, don_given=5, hand=["OP07-040"], deck=list(DECK)),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP07-040")
    _pick(st, ["don", "x"])
    _drain(st)
    p = st.player(0)
    assert "x" not in _ids(st, 1) and len(p.hand) == 1


def test_op07_038_hand_limit():
    st = match(player(0, "OP07-038", don_active=5, don_given=5, hand=["OP07-040", *["V:1:1000"] * 6], deck=list(DECK)),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP07-040")
    _pick(st, ["don", "x"])
    _drain(st)
    assert len(st.player(0).hand) == 6


def test_op07_059_foxy_leader():
    st = match(player(0, "OP07-059", don_active=3, don_given=3, characters=[ch(f"f{i}", FOXY) for i in range(3)]),
               player(1, OPP, characters=[ch("x", "V:3:4000", rested=True)]))
    st.player(1).leader_rested = True
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "x"})
    _pick(st, ["x"])
    o = st.player(1)
    assert o.leader_skip_untap and "x" in o.skip_untap_iids and st.player(0).don_active == 0


# ---------------------------------------------------------------- blue
def test_op07_039_weevil():
    st = match(player(0, LEADER, characters=[ch("w", "OP07-039", don_attached=1)]), player(1, OPP))
    st.player(0).deck = ["V:1:1000", "V:2:2000", "V:3:3000", *DECK]
    act(st, 0, {"type": "attack", "attacker_iid": "w", "target_iid": "leader"})
    _to_choice(st)
    choose(st, 0, "deck:bottom")
    _search_pick(st)
    assert st.player(0).deck[0] == "V:1:5000" and set(st.player(0).deck[-3:]) == {"V:1:1000", "V:2:2000", "V:3:3000"}


def test_op07_040_crocodile():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP07-040"]),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    play(st, 0, "OP07-040")
    _to_choice(st)
    choose(st, 0, "don")
    assert "y" not in _options(st)
    choose(st, 0, "x")
    assert st.player(1).hand == ["V:2:2000"]


def test_op07_041_gloriosa():
    deck = ["V:1:1000:Amazon Lily:Gloriosa (Grandma Nyon)", "V:2:2000:Kuja Pirates", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-041"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-041")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:Kuja Pirates"]


def test_op07_042_moria():
    st = match(player(0, SW_L, deck=list(DECK), characters=[ch("m", "OP07-042"), ch("o", "V:2:2000")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _to_choice(st)
    choose(st, 1, _options(st)[0])
    _pick(st, ["m", "o"])
    _drain(st)
    p = st.player(0)
    assert _ids(st, 0) == ["m"] and p.deck[-1] == "V:2:2000"


def test_op07_042_alone():
    st = match(player(0, SW_L, characters=[ch("m", "OP07-042")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _to_choice(st)
    choose(st, 1, _options(st)[0])
    _pick(st, ["m"])
    assert _ids(st, 0) == []


def test_op07_043_salome():
    st = match(player(0, "VL:5000::Boa Hancock", don_active=1, don_given=1, hand=["OP07-043"]), player(1, OPP))
    play(st, 0, "OP07-043")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op07_044_mihawk():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP07-044"]), player(1, OPP))
    play(st, 0, "OP07-044")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op07_045_jinbe():
    st = match(player(0, LEADER, don_active=4, don_given=4,
                      hand=["OP07-045", "V:4:5000:The Seven Warlords of the Sea:Jinbe", "V:4:5000:The Seven Warlords of the Sea:Kuma"]),
               player(1, OPP))
    play(st, 0, "OP07-045")
    _to_choice(st)
    assert _options(st) == ["hand:1:V:4:5000:The Seven Warlords of the Sea:Kuma"]


def test_op07_046_sengoku():
    deck = ["V:4:5000:The Seven Warlords of the Sea", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-046"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-046")
    _to_choice(st)
    _search_pick(st)
    assert "V:4:5000:The Seven Warlords of the Sea" in st.player(0).hand


def test_op07_047_law():
    st = match(player(0, LEADER, characters=[ch("l", "OP07-047")]), player(1, OPP, hand=[f"V:{i}:1000" for i in range(1, 7)]))
    assert _activate(st, "l")
    _drain(st)
    o = st.player(1)
    assert st.player(0).hand == ["OP07-047"] and len(o.hand) == 5


def test_op07_048_doflamingo():
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=["V:4:5000:The Seven Warlords of the Sea", *DECK],
                      characters=[ch("d", "OP07-048")]), player(1, OPP))
    assert _activate(st, "d")
    _to_choice(st)
    _pick(st, ["don"])
    _search_pick(st)
    new = [c for c in st.player(0).characters if c.iid != "d"]
    assert new and new[0].rested
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=["V:5:5000:The Seven Warlords of the Sea", "V:1:1000"],
                      characters=[ch("d", "OP07-048")]), player(1, OPP))
    assert _activate(st, "d")
    _to_choice(st)
    _pick(st, ["don"])
    _search_pick(st)
    assert st.player(0).deck == ["V:1:1000", "V:5:5000:The Seven Warlords of the Sea"]


def test_op07_049_buckin():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-049", "OP07-039"]), player(1, OPP))
    play(st, 0, "OP07-049")
    _drain(st)
    w = next(c for c in st.player(0).characters if c.card_id == "OP07-039")
    assert w.rested


def test_op07_050_sandersonia():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-050"], characters=[ch("k", KUJA)]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP07-050")
    _drain(st)
    assert st.player(1).hand == ["V:3:3000"]
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-050"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP07-050")
    _drain(st)
    assert "x" in _ids(st, 1)


def test_op07_051_hancock():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP07-051"]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("l", "V:3:3000::Monkey.D.Luffy"), ch("s", "V:1:1000")]))
    play(st, 0, "OP07-051")
    _to_choice(st)
    assert "l" not in _options(st)
    _pick(st, ["x", "s"])
    o = st.player(1)
    assert "x" in o.deny_attack_until_opp_end_iids and o.deck[-1] == "V:1:1000"


def test_op07_052_marigold():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP07-052"], characters=[ch("k", KUJA), ch("a", "V:1:1000:Amazon Lily")]),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP07-052")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:2:2000"


def test_op07_053_ace():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP07-053"], deck=["V:1:1000", "V:2:2000", *DECK]), player(1, OPP))
    play(st, 0, "OP07-053")
    _drain(st)
    assert st.player(0).hand == [] and "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op07_054_marguerite():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-054"]), player(1, OPP))
    play(st, 0, "OP07-054")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op07_055_snake_dance():
    st = match(player(0, LEADER, hand=["OP07-055"], characters=[ch("c", "V:2:2000")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 2
    _counter(st, "OP07-055")
    _pick(st, ["leader", "c"])
    assert power(st, 0, "leader") == 9000 and "V:2:2000" in st.player(0).hand


def test_op07_055_trigger():
    st = match(player(0, LEADER, characters=[ch("c", "V:2:2000")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP07-055")
    _pick(st, ["c", "x"])
    assert "V:2:2000" in st.player(0).hand and "V:5:5000" in st.player(1).hand


def test_op07_056_slave_arrow():
    st = match(player(0, LEADER, hand=["OP07-056"], characters=[ch("c", "V:2:2000"), ch("s", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP07-056")
    _to_choice(st)
    assert "s" not in _options(st)
    _pick(st, ["c", "leader"])
    assert power(st, 0, "leader") == 9000


def test_op07_056_trigger():
    st = match(player(0, LEADER, hand=["V:5:5000"], deck=["V:1:1000", "V:2:2000", *DECK]), player(1, OPP))
    take_trigger(st, 0, "OP07-056")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op07_057_perfume_femur():
    st = match(player(0, SW_L, don_active=2, don_given=2, hand=["OP07-057"]), player(1, OPP))
    play(st, 0, "OP07-057")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    take = match(player(0, LEADER), player(1, OPP))
    take_trigger(take, 0, "OP07-057")
    _drain(take)
    assert len(take.player(0).hand) == 1


def test_op07_058_island_of_women():
    st = match(player(0, "VL:5000:Kuja Pirates", hand=["V:1:1000"], characters=[ch("k", KUJA)], stages=[ch("s", "OP07-058")]),
               player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["hand:0:V:1:1000", "k"])
    assert st.player(0).hand == [KUJA] and st.player(0).stages[0].rested


# ---------------------------------------------------------------- purple
def test_op07_060_itomimizu():
    st = match(player(0, FOXY_L, don_given=0, characters=[ch("i", "OP07-060")]), player(1, OPP))
    assert _activate(st, "i")
    _drain(st)
    assert st.player(0).don_rested == 1
    assert not _activate(st, "i")
    st = match(player(0, FOXY_L, characters=[ch("i", "OP07-060"), ch("j", "OP07-060")]), player(1, OPP))
    assert not _activate(st, "i")


def test_op07_061_sanji():
    st = match(player(0, "VL:5000:The Vinsmoke Family", don_active=2, don_given=2, hand=["OP07-061"]), player(1, OPP))
    play(st, 0, "OP07-061")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 1 and p.don_active + p.don_rested == 1


def test_op07_062_reiju():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP07-062"], characters=[ch("v", "V:1:1000:The Vinsmoke Family")]),
               player(1, OPP, don_active=2, don_given=2))
    play(st, 0, "OP07-062")
    _drain(st)
    assert "V:1:1000:The Vinsmoke Family" in st.player(0).hand


def test_op07_063_capote():
    st = match(player(0, FOXY_L, don_active=3, don_given=3, hand=["OP07-063"]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP07-063")
    _pick(st, ["x"])
    assert "x" in st.player(1).deny_attack_until_opp_end_iids


def test_op07_064_sanji_cost():
    from battle.engine import effective_play_cost

    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-064"]), player(1, OPP, don_active=4, don_given=4))
    assert effective_play_cost(st, 0, "OP07-064", catalog) == 3
    st.player(1).don_given = st.player(1).don_active = 3
    assert effective_play_cost(st, 0, "OP07-064", catalog) == 6


def test_op07_065_gina():
    st = match(player(0, FOXY_L, don_active=1, don_given=1, hand=["OP07-065"]), player(1, OPP, don_active=1, don_given=1))
    play(st, 0, "OP07-065")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op07_066_chopper():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP07-066"]), player(1, OPP, don_active=2, don_given=2))
    play(st, 0, "OP07-066")
    _drain(st)
    assert st.player(0).don_rested == 3


def test_op07_067_vanilla():
    assert ready("OP07-067")


def test_op07_068_hamburg():
    st = match(player(0, LEADER, characters=[ch("h", "OP07-068", don_attached=1)]), player(1, OPP, don_active=2, don_given=2))
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op07_069_pickles():
    st = match(player(0, LEADER, characters=[ch("p", "OP07-069"), ch("f", FOXY)]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _to_choice(st)
    choose(st, 1, _options(st)[0])
    _pick(st, ["f"])
    assert "f" in _ids(st, 0)


def test_op07_070_big_bun():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP07-070", "V:4:5000:Foxy Pirates"]), player(1, OPP, don_active=6, don_given=6))
    play(st, 0, "OP07-070")
    _drain(st)
    assert len(st.player(0).characters) == 2


def test_op07_071_foxy():
    st = match(player(0, FOXY_L, characters=[ch("f", "OP07-071")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert power(st, 1, "x") == 3000
    st.turn_seat = 1
    assert power(st, 1, "x") == 2000
    st.turn_seat = 0
    assert _activate(st, "f")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op07_072_porche():
    deck = ["V:3:3000:Foxy Pirates", *DECK]
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP07-072", "V:2:4000"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-072")
    _to_choice(st)
    _pick(st, ["don"]) if st.pending_choice else None
    _search_pick(st)
    _drain(st)
    assert len(st.player(0).characters) == 2


def test_op07_073_luffy():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("l", "OP07-073", rested=True)]),
               player(1, OPP, characters=[ch(f"x{i}", "V:1:1000") for i in range(3)]))
    assert _activate(st, "l")
    _drain(st)
    assert not _inst(st, 0, "l").rested and st.player(0).don_active == 0


def test_op07_074_monda():
    st = match(player(0, FOXY_L, characters=[ch("m", "OP07-074")]), player(1, OPP))
    assert _activate(st, "m")
    _drain(st)
    assert st.player(0).don_rested == 1 and "OP07-074" in st.player(0).trash


def test_op07_075_slow_slow_beam():
    st = match(player(0, LEADER, hand=["OP07-075"], don_active=2, don_given=2),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    _counter(st, "OP07-075")
    _pick(st, ["don", "x"])
    assert power(st, 1, "leader") == 3000 and power(st, 1, "x") == 7000


def test_op07_076_beam_sword():
    st = match(player(0, LEADER, hand=["OP07-076"], don_active=3, don_given=3),
               player(1, OPP, characters=[ch("x", "V:3:9000"), ch("y", "V:2:2000")]), turn_seat=1)
    _counter(st, "OP07-076")
    _pick(st, ["don", "leader", "y"])
    assert power(st, 0, "leader") == 7000 and _inst(st, 1, "y").rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-076")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op07_077_claim_one_piece():
    deck = ["V:2:2000:Big Mom Pirates", *DECK]
    st = match(player(0, "VL:5000:Animal Kingdom Pirates", don_active=1, don_given=1, hand=["OP07-077"], deck=deck), player(1, OPP))
    play(st, 0, "OP07-077")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:Big Mom Pirates"]


def test_op07_078_megaton():
    st = match(player(0, "VL:5000::Foxy", don_active=3, don_given=3, hand=["OP07-078"]), player(1, OPP, don_active=3, don_given=3))
    st.player(0).leader_rested = True
    play(st, 0, "OP07-078")
    _pick(st, ["leader"])
    assert not st.player(0).leader_rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP07-078")
    _drain(st)
    assert st.player(0).don_active == 1
