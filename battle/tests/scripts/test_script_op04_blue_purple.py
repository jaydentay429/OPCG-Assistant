"""OP-04 blue and purple cards (leaders 039, 040, 058; OP04-041 to OP04-076) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    ch,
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
    _inst,
    _ko_by_battle,
    _options,
    _pick,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
AKP = "Animal Kingdom Pirates"
AKP_L = f"VL:5000:{AKP}"
BW = "Baroque Works"
BW_L = f"VL:5000:{BW}"
W7 = "Water Seven"
W7_L = f"VL:5000:{W7}"
DR = "Dressrosa"
DECK = ["V:1:5000"] * 10


def test_all_op04_blue_purple_ready():
    for n in range(39, 77):
        assert ready(f"OP04-{n:03d}"), n


def _finish(st, defender=1):
    _drain(st)
    if st.phase == "block":
        act(st, defender, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, defender, {"type": "pass_counter"})
    _drain(st)


def _opp_attacks(st, attacker="x", target="leader"):
    act(st, 1, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


# ---------------------------------------------------------------- leaders
def test_op04_039_rebecca_leader():
    from harness import can_attack

    st = match(player(0, "OP04-039", don_active=1, don_given=1, hand=["V:1:1000"] * 6, deck=[f"V:2:2000:{DR}", "V:1:1000"] + DECK),
               player(1, OPP))
    assert not can_attack(st, 0, "leader")
    assert _activate(st, "leader")
    _to_choice(st)
    _search_pick(st)
    p = st.player(0)
    assert f"V:2:2000:{DR}" in p.hand and p.trash == ["V:1:1000"] and p.don_rested == 1
    st = match(player(0, "OP04-039", don_active=1, don_given=1, hand=["V:1:1000"] * 7, deck=list(DECK)), player(1, OPP))
    assert not _activate(st, "leader")


def test_op04_040_queen_leader_draw():
    st = match(player(0, "OP04-040", leader_don=1, hand=["V:1:1000"], life=["V:1:1000"] * 3, deck=["V:2:2000"] + DECK), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert "V:2:2000" in st.player(0).hand and len(st.player(0).life) == 3


def test_op04_040_queen_leader_life_option():
    st = match(player(0, "OP04-040", leader_don=1, life=["V:1:1000"] * 3, deck=["V:2:2000"] + DECK, characters=[ch("k", "V:8:9000")]),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _to_choice(st)
    assert _options(st) == ["opt:0", "opt:1"]
    _pick(st, ["opt:1"])
    p = st.player(0)
    assert p.life[0] == "V:2:2000" and len(p.life) == 4 and p.hand == []


def test_op04_040_queen_leader_too_many():
    st = match(player(0, "OP04-040", leader_don=1, hand=["V:1:1000"] * 2, life=["V:1:1000"] * 3, deck=list(DECK)), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op04_058_crocodile_leader():
    st = match(player(0, "OP04-058", don_active=2, don_given=2, characters=[ch("m", "OP04-070")]),
               player(1, OPP, characters=[ch("x", "V:3:9000"), ch("y", "V:3:4000")]), turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["y"])
    p = st.player(0)
    assert power(st, 1, "y") == 3000 and p.don_active == 2 and p.don_given == 2


# ---------------------------------------------------------------- blue
def test_op04_041_apis():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-041", "V:1:1000", "V:1:2000"],
                      deck=["V:2:2000:East Blue"] + DECK), player(1, OPP))
    play(st, 0, "OP04-041")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:East Blue"]


def test_op04_042_ipponmatsu():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-042"], deck=list(DECK),
                      characters=[ch("z", "V:5:6000:x:Zoro:Slash"), ch("s", "V:5:6000:x:Usopp:Ranged")]), player(1, OPP))
    play(st, 0, "OP04-042")
    _to_choice(st)
    assert "s" not in _options(st)
    _pick(st, ["z"])
    assert power(st, 0, "z") == 9000 and len(st.player(0).trash) == 1


def test_op04_043_ulti_hand_or_bottom():
    st = match(player(0, LEADER, characters=[ch("u", "OP04-043", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:2:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "u", "target_iid": "leader"})
    _pick(st, ["opt:1", "x"])
    assert st.player(1).deck[-1] == "V:2:3000"
    st = match(player(0, LEADER, characters=[ch("u", "OP04-043", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:2:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "u", "target_iid": "leader"})
    _pick(st, ["opt:0", "x"])
    assert st.player(1).hand == ["V:2:3000"]


def test_op04_044_kaido():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP04-044"]),
               player(1, OPP, characters=[ch("x", "V:8:9000"), ch("y", "V:3:4000"), ch("z", "V:4:5000")]))
    play(st, 0, "OP04-044")
    _pick(st, ["x", "y"])
    assert sorted(st.player(1).hand) == ["V:3:4000", "V:8:9000"]


def test_op04_045_king():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP04-045"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP04-045")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op04_046_queen():
    st = match(player(0, AKP_L, don_active=4, don_given=4, hand=["OP04-046"], deck=["OP04-055", "OP04-047", "V:1:1000"] + DECK),
               player(1, OPP))
    play(st, 0, "OP04-046")
    _drain(st)
    _search_pick(st)
    assert sorted(st.player(0).hand) == ["OP04-047", "OP04-055"]
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP04-046"], deck=["OP04-055"] + DECK), player(1, OPP))
    play(st, 0, "OP04-046")
    _drain(st)
    assert st.player(0).hand == []


def test_op04_047_ice_oni():
    st = match(player(0, LEADER, characters=[ch("i", "OP04-047", don_attached=6)]),
               player(1, OPP, characters=[ch("x", "V:5:9000", rested=True)]))
    attack_unblocked(st, 0, "i", "x")
    _drain(st)
    assert st.player(1).characters == [] and st.player(1).deck[-1] == "V:5:9000"


def test_op04_047_ice_oni_ko_goes_to_trash():
    st = match(player(0, LEADER, characters=[ch("i", "OP04-047", don_attached=6)]),
               player(1, OPP, characters=[ch("x", "V:5:2000", rested=True)]))
    attack_unblocked(st, 0, "i", "x")
    _drain(st)
    assert st.player(1).trash == ["V:5:2000"]


def test_op04_047_ice_oni_cost_limit():
    st = match(player(0, LEADER, characters=[ch("i", "OP04-047", don_attached=6)]),
               player(1, OPP, characters=[ch("x", "V:6:9000", rested=True)]))
    attack_unblocked(st, 0, "i", "x")
    _drain(st)
    assert len(st.player(1).characters) == 1


def test_op04_048_sasaki():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-048", "V:7:7000", "V:8:8000"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP04-048")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 2 and len(p.deck) == 10


def test_op04_049_jack():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("j", "OP04-049", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "j")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op04_050_hanger():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["V:2:2000"] + DECK, characters=[ch("h", "OP04-050")]), player(1, OPP))
    assert _activate(st, "h")
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"] and _inst(st, 0, "h").rested


def test_op04_051_whos_who():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-051"], deck=["OP04-051", f"V:2:2000:{AKP}"] + DECK),
               player(1, OPP))
    play(st, 0, "OP04-051")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == [f"V:2:2000:{AKP}"]


def test_op04_052_black_maria():
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(DECK), characters=[ch("b", "OP04-052")]), player(1, OPP))
    assert _activate(st, "b")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).don_rested == 2 and _inst(st, 0, "b").rested


def test_op04_052_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-052")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-052"]


def test_op04_053_page_one():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP04-056", "V:3:3000"], deck=["V:2:2000"] + DECK,
                      characters=[ch("p", "OP04-053", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP04-056")
    _pick(st, ["x", "hand:0:V:3:3000"])
    p = st.player(0)
    assert len(p.hand) == 1 and p.deck[-1] in {"V:3:3000", "V:2:2000"}


def test_op04_053_needs_don():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP04-056"], deck=list(DECK), characters=[ch("p", "OP04-053")]),
               player(1, OPP))
    play(st, 0, "OP04-056")
    _drain(st)
    assert st.player(0).hand == []


def test_op04_054_vanilla():
    assert ready("OP04-054")


def test_op04_055_plague_rounds():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-055", "OP04-047"], trash=["OP04-047"]),
               player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP04-055")
    _pick(st, ["hand:0:OP04-047", "x"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP04-047"] and st.player(1).deck[-1] == "V:4:5000" and p.hand == []


def test_op04_055_trigger():
    st = match(player(0, LEADER, hand=["OP04-047"], trash=["OP04-047"]), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    take_trigger(st, 0, "OP04-055")
    _pick(st, ["hand:0:OP04-047", "x"])
    assert [c.card_id for c in st.player(0).characters] == ["OP04-047"]


def test_op04_056_red_roc():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP04-056"]), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "OP04-056")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:9:9000"


def test_op04_056_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:5000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "OP04-056")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_op04_057_dragon_twister():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-057"]), player(1, OPP, characters=[ch("x", "V:1:2000")]),
               turn_seat=1)
    _counter(st, "OP04-057")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 9000 and st.player(1).characters == []


def test_op04_057_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:6:7000")]))
    take_trigger(st, 0, "OP04-057")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:6:7000"]


# ---------------------------------------------------------------- purple
def test_op04_059_iceburg():
    st = match(player(0, W7_L, don_active=1, don_given=1, characters=[ch("i", "OP04-059")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    _opp_attacks(st)
    _drain(st)
    assert "blocker" in keywords(st, 0, "i") and st.player(0).don_given == 0


def test_op04_060_crocodile():
    st = match(player(0, BW_L, don_active=10, don_given=10, hand=["OP04-060"], deck=["V:2:2000"] + DECK), player(1, OPP))
    play(st, 0, "OP04-060")
    _drain(st)
    p = st.player(0)
    assert p.life[0] == "V:2:2000" and len(p.life) == 5 and p.don_given == 8


def test_op04_060_on_opponent_attack():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:1:1000"], deck=["V:2:2000"] + DECK, characters=[ch("c", "OP04-060")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["hand:0:V:1:1000"])
    p = st.player(0)
    assert p.hand == ["V:2:2000"] and p.trash == ["V:1:1000"] and p.don_given == 0


def test_op04_061_tom():
    st = match(player(0, W7_L, characters=[ch("t", "OP04-061")]), player(1, OPP))
    assert _activate(st, "t")
    _drain(st)
    p = st.player(0)
    assert p.don_rested == 1 and p.characters == []


def test_op04_062_vanilla():
    assert ready("OP04-062")


def test_op04_063_franky():
    st = match(player(0, W7_L, don_active=1, don_given=1, characters=[ch("f", "OP04-063")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op04_064_ms_all_sunday():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP04-064"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP04-064")
    _drain(st)
    p = st.player(0)
    assert p.don_given == 6 and len(p.hand) == 1


def test_op04_064_trigger():
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP04-064")
    _drain(st)
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP04-064"]


def test_op04_065_goldenweek():
    st = match(player(0, BW_L, don_active=2, don_given=2, hand=["OP04-065"]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP04-065")
    _pick(st, ["x"])
    st.turn_seat = 1
    from harness import can_attack

    assert not can_attack(st, 1, "x")


def test_op04_065_trigger():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP04-065")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-065"] and st.player(0).don_given == 0


def test_op04_066_valentine():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-066"], deck=[f"V:2:2000:{BW}"] + DECK), player(1, OPP))
    play(st, 0, "OP04-066")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == [f"V:2:2000:{BW}"]


def test_op04_066_trigger_needs_don():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-066")
    _drain(st)
    assert st.player(0).characters == []


def test_op04_067_merry_christmas():
    st = match(player(0, LEADER, characters=[ch("m", "OP04-067")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "m")
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP04-067")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-067"]


def test_op04_068_yokozuna():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("y", "OP04-068")]),
               player(1, OPP, characters=[ch("x", "V:3:9000"), ch("z", "V:2:2000")]), turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["z"])
    assert st.player(1).hand == ["V:2:2000"] and "blocker" in keywords(st, 0, "y")


def test_op04_069_mr2():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("m", "OP04-069")]),
               player(1, OPP, characters=[ch("x", "V:3:7000", don_attached=1)]), turn_seat=1)
    _opp_attacks(st)
    _drain(st)
    assert power(st, 0, "m") == 8000


def test_op04_069_trigger():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP04-069")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-069"]


def test_op04_070_mr3():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("m", "OP04-070")]),
               player(1, OPP, characters=[ch("x", "V:3:9000"), ch("y", "V:3:4000")]), turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["y"])
    assert power(st, 1, "y") == 3000 and st.player(0).don_given == 1


def test_op04_071_mr4():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("m", "OP04-071")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    _opp_attacks(st)
    _drain(st)
    assert "blocker" in keywords(st, 0, "m") and power(st, 0, "m") == 7000


def test_op04_072_mr5():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("m", "OP04-072")]),
               player(1, OPP, characters=[ch("x", "V:3:9000"), ch("y", "V:4:4000")]), turn_seat=1)
    _opp_attacks(st)
    _pick(st, ["y"])
    assert [c.iid for c in st.player(1).characters] == ["x"] and _inst(st, 0, "m").rested


def test_op04_073_mr13():
    st = match(player(0, LEADER, characters=[ch("m", "OP04-073"), ch("b", f"V:2:2000:{BW}"), ch("n", "V:2:2000")]), player(1, OPP))
    assert _activate(st, "m")
    _pick(st, ["b"])
    p = st.player(0)
    assert [c.iid for c in p.characters] == ["n"] and p.don_active == 1


def test_op04_073_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-073")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-073"]


def test_op04_074_colors_trap():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-074"]), player(1, OPP, characters=[ch("y", "V:4:4000")]),
               turn_seat=1)
    _counter(st, "OP04-074")
    _pick(st, ["leader", "y"])
    assert power(st, 0, "leader") == 6000 and _inst(st, 1, "y").rested and st.player(0).don_given == 1


def test_op04_074_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-074")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op04_075_nez_palm():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-075"], life=["V:1:1000"] * 2), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-075")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 11000 and st.player(0).don_given == 4
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-075"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-075")
    _pick(st, ["leader"])
    assert st.player(0).don_given == 3


def test_op04_075_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-075")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op04_076_weakness():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-076"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-076")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000 and st.player(0).don_given == 1


def test_op04_076_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-076")
    _drain(st)
    assert st.player(0).don_active == 1
