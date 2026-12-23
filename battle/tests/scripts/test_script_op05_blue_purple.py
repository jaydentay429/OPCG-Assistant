"""OP-05 blue and purple cards (leaders 041, 060; OP05-042 to OP05-078, 118, 119) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
    catalog,
    ch,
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
    _inst,
    _ko_by_battle,
    _pick,
    _search_pick,
)

LEADER = "VL:5000"
OPP = "VL:5000"
BLUE_L = "OP14-040"
SHC = "Straw Hat Crew"
KP = "Kid Pirates"
DECK = ["V:1:5000"] * 10


def test_all_op05_blue_purple_ready():
    for n in [*range(41, 79), 118, 119]:
        assert ready(f"OP05-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op05_041_sakazuki_leader():
    st = match(player(0, "OP05-041", hand=["V:1:1000"], deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "leader")
    _pick(st, ["hand:0:V:1:1000"])
    assert st.player(0).hand == ["V:1:5000"]
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["x"])
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 2


def test_op05_060_luffy_leader():
    st = match(player(0, "OP05-060", don_active=3, don_given=3, life=["V:2:2000", "V:1:1000"]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    p = st.player(0)
    assert p.hand == ["V:2:2000"] and p.don_active == 4
    st = match(player(0, "OP05-060", don_active=2, don_given=2, life=["V:2:2000"]), player(1, OPP))
    assert not _activate(st, "leader") or st.player(0).hand == []


# ---------------------------------------------------------------- blue
def test_op05_042_issho():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP05-042"]), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "OP05-042")
    _pick(st, ["x"])
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.turn_seat == 1 and not can_attack(st, 1, "x")


def test_op05_043_ulti():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP05-043"], deck=["V:9:9000", "V:2:2000", "V:3:3000", *DECK]),
               player(1, OPP))
    play(st, 0, "OP05-043")
    _search_pick(st, ["V:9:9000"])
    p = st.player(0)
    assert p.hand == ["V:9:9000"] and len(p.deck) == 12
    st = match(player(0, BLUE_L, don_active=4, don_given=4, hand=["OP05-043"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP05-043")
    assert st.pending_search is None and st.player(0).hand == []


def test_op05_044_vanilla():
    assert ready("OP05-044")


def test_op05_045_stainless():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("s", "OP05-045")]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    assert _activate(st, "s")
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert st.player(1).characters == [] and st.player(1).deck[-1] == "V:2:2000"


def test_op05_046_dalmatian():
    st = match(player(0, LEADER, hand=["V:9:9000"], deck=list(DECK), characters=[ch("d", "OP05-046", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "d")
    _pick(st, ["hand:0:V:9:9000"])
    p = st.player(0)
    assert p.deck[-1] == "V:9:9000" and p.hand == ["V:1:5000"]


def test_op05_047_hawkins():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 3, deck=list(DECK), characters=[ch("h", "OP05-047")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "h"})
    _drain(st)
    assert len(st.player(0).hand) == 4 and power(st, 0, "h") == 6000
    st = match(player(0, LEADER, hand=["V:1:1000"] * 4, deck=list(DECK), characters=[ch("h", "OP05-047")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "h"})
    _drain(st)
    assert len(st.player(0).hand) == 4 and power(st, 0, "h") == 5000


def test_op05_048_bastille():
    st = match(player(0, LEADER, characters=[ch("b", "OP05-048", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_049_haccha():
    st = match(player(0, LEADER, characters=[ch("h", "OP05-049", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:3:3000"]


def test_op05_050_hina():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-050", *["V:1:1000"] * 5], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP05-050")
    _drain(st)
    assert len(st.player(0).hand) == 6
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-050", *["V:1:1000"] * 6], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP05-050")
    _drain(st)
    assert len(st.player(0).hand) == 6


def test_op05_051_borsalino():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP05-051"]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "OP05-051")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_052_maynard():
    st = match(player(0, LEADER, characters=[ch("m", "OP05-052")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "m")


def test_op05_053_mozambia():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-050"], deck=list(DECK), characters=[ch("m", "OP05-053")]),
               player(1, OPP))
    st.player(0).don_active = st.player(0).don_given = 3
    play(st, 0, "OP05-050")
    _drain(st)
    assert power(st, 0, "m") == 4000


def test_op05_054_garp():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-054"], deck=["V:2:2000", "V:3:3000", *DECK]), player(1, OPP))
    play(st, 0, "OP05-054")
    _drain(st)
    p = st.player(0)
    assert p.hand == [] and sorted(p.deck[-2:]) == ["V:2:2000", "V:3:3000"]


def _place_all(st, dest):
    for _ in range(20):
        if st.pending_search is None:
            break
        if st.pending_search.phase == "choose_dest":
            act(st, 0, {"type": "select_choice", "target_iid": f"deck:{dest}"})
        else:
            acts = legal_actions(st, 0, catalog)
            act(st, 0, next(a for a in acts if a["type"] in {"skip_search", "order_search_bottom"}))


def test_op05_055_drake():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP05-055"], deck=["V:2:2000", "V:3:3000", *DECK]), player(1, OPP))
    play(st, 0, "OP05-055")
    _drain(st)
    _place_all(st, "bottom")
    deck = st.player(0).deck
    assert len(deck) == 12 and deck[:2] == ["V:1:5000", "V:1:5000"] and {"V:2:2000", "V:3:3000"} <= set(deck[-5:])


def test_op05_056_barrels():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-056"], deck=list(DECK), characters=[ch("o", "V:3:3000")]),
               player(1, OPP))
    play(st, 0, "OP05-056")
    _pick(st, ["o"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP05-056"] and p.deck[-1] == "V:3:3000" and len(p.hand) == 1


def test_op05_057_hound_blaze():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-057"]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP05-057")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 8000 and st.player(1).characters == []


def test_op05_057_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP05-057")
    _pick(st, ["x"])
    assert st.player(1).hand[-1] == "V:3:3000"


def test_op05_058_waste():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP05-058", *["V:1:1000"] * 7], characters=[ch("a", "V:3:3000"), ch("b", "V:4:4000")]),
               player(1, OPP, hand=["V:1:1000"] * 7, characters=[ch("x", "V:2:2000"), ch("y", "V:5:5000")]))
    play(st, 0, "OP05-058")
    _drain(st)
    assert [c.iid for c in st.player(0).characters] == ["b"] and [c.iid for c in st.player(1).characters] == ["y"]
    assert len(st.player(0).hand) == 5 and len(st.player(1).hand) == 5


def test_op05_058_trigger():
    st = match(player(0, LEADER, characters=[ch("a", "V:2:2000")]), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    take_trigger(st, 0, "OP05-058")
    _drain(st)
    assert st.player(0).characters == [] and [c.iid for c in st.player(1).characters] == ["y"]


def test_op05_059_violence():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP05-059"], deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP05-059")
    _pick(st, ["x"])
    assert len(st.player(0).hand) == 1 and st.player(1).hand[-1] == "V:5:5000"
    st = match(player(0, BLUE_L, don_active=5, don_given=5, hand=["OP05-059"], deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP05-059")
    assert st.pending_choice is None and st.player(0).hand == [] and len(st.player(1).characters) == 1


def test_op05_059_trigger():
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP05-059")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op05_118_kaido():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP05-118"], deck=list(DECK)), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "OP05-118")
    _drain(st)
    assert len(st.player(0).hand) == 4
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP05-118"], deck=list(DECK)), player(1, OPP, life=["V:1:1000"] * 4))
    play(st, 0, "OP05-118")
    _drain(st)
    assert st.player(0).hand == []


# ---------------------------------------------------------------- purple
def test_op05_061_usohachi():
    st = match(player(0, LEADER, don_active=7, don_given=8, characters=[ch("u", "OP05-061", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:4:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "u", "target_iid": "leader"})
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op05_062_onami():
    st = match(player(0, LEADER, don_active=10, don_given=10, characters=[ch("n", "OP05-062")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "n")
    st.player(0).don_active = st.player(0).don_given = 9
    assert "blocker" not in keywords(st, 0, "n")


def test_op05_063_orobi():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP05-063"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP05-063")
    _pick(st, ["x"])
    assert st.player(1).characters == []
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP05-063"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP05-063")
    _drain(st)
    assert len(st.player(1).characters) == 1


def test_op05_064_killer():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-064"],
                      deck=["OP05-064", f"V:2:2000:{KP}", "V:1:1000", "V:3:3000", "V:4:4000", *DECK]), player(1, OPP))
    play(st, 0, "OP05-064")
    _search_pick(st, [f"V:2:2000:{KP}"])
    assert st.player(0).hand == [f"V:2:2000:{KP}"]


def test_op05_065_vanilla():
    assert ready("OP05-065")


def test_op05_066_jinbe():
    st = match(player(0, LEADER, don_rested=10, don_given=10, characters=[ch("j", "OP05-066")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "j") == 7000 and "blocker" in keywords(st, 0, "j")
    st.player(0).don_rested = st.player(0).don_given = 9
    assert power(st, 0, "j") == 6000


def test_op05_067_zoro_juurou():
    st = match(player(0, LEADER, don_given=0, life=["V:1:1000"] * 3, characters=[ch("z", "OP05-067")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, LEADER, life=["V:1:1000"] * 4, characters=[ch("z", "OP05-067")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).don_active == 0


def test_op05_068_chopaemon():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP05-068"],
                      characters=[ch("a", "OP05-065", rested=True), ch("b", "OP05-063", rested=True)]), player(1, OPP))
    play(st, 0, "OP05-068")
    assert "a" not in (st.pending_choice.options if st.pending_choice else [])
    _pick(st, ["b"])
    assert not _inst(st, 0, "b").rested and _inst(st, 0, "a").rested


def test_op05_069_law():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("l", "OP05-069")],
                      deck=["V:2:2000:Heart Pirates", "V:1:1000", "V:3:3000", "V:4:4000", "V:5:5000", *DECK]),
               player(1, OPP, don_active=2, don_given=2))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _search_pick(st, ["V:2:2000:Heart Pirates"])
    assert st.player(0).hand == ["V:2:2000:Heart Pirates"]


def test_op05_070_franosuke():
    st = match(player(0, LEADER, don_active=7, don_given=8, hand=["OP05-070"]), player(1, OPP))
    st.player(0).don_active = 8
    st.player(0).don_given = 8
    play(st, 0, "OP05-070")
    iid = next(c.iid for c in st.player(0).characters if c.card_id == "OP05-070")
    assert not can_attack(st, 0, iid)
    act(st, 0, {"type": "attach_don", "target_iid": iid}) if any(
        a["type"] == "attach_don" and a.get("target_iid") == iid for a in legal_actions(st, 0, catalog)) else _inst(st, 0, iid).__setattr__("don_attached", 1)
    assert can_attack(st, 0, iid)


def test_op05_071_bepo():
    st = match(player(0, LEADER, characters=[ch("b", "OP05-071")]), player(1, OPP, don_active=1, don_given=1, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_op05_072_honekichi():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP05-072"]),
               player(1, OPP, characters=[ch("x", "V:3:5000"), ch("y", "V:3:4000")]))
    play(st, 0, "OP05-072")
    _pick(st, ["x", "y"])
    assert power(st, 1, "x") == 3000 and power(st, 1, "y") == 2000


def test_op05_073_doublefinger():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP05-073", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP05-073")
    _pick(st, ["hand:0:V:1:1000"])
    p = st.player(0)
    assert p.don_rested == 5 and p.don_given == 5


def test_op05_073_trigger():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    take_trigger(st, 0, "OP05-073")
    _pick(st, ["don"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP05-073"] and p.don_given == 1


def test_op05_074_kid():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-077"], characters=[ch("k", "OP05-074")]),
               player(1, OPP, characters=[ch("x", "V:3:6000")]))
    play(st, 0, "OP05-077")
    _pick(st, ["don", "x"])
    p = st.player(0)
    assert p.don_given == 3 and power(st, 1, "x") == 1000 and "blocker" in keywords(st, 0, "k")


def test_op05_075_mr1():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:3:3000:Baroque Works"], characters=[ch("m", "OP05-075")]),
               player(1, OPP), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["don", "hand:0:V:3:3000:Baroque Works"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP05-075", "V:3:3000:Baroque Works"] and p.don_given == 0


def test_op05_076_at_sea():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-076"], deck=[f"V:2:2000:{KP}", "V:1:1000", "V:3:3000", *DECK]),
               player(1, OPP))
    play(st, 0, "OP05-076")
    _search_pick(st, [f"V:2:2000:{KP}"])
    assert st.player(0).hand == [f"V:2:2000:{KP}"]


def test_op05_076_trigger():
    st = match(player(0, LEADER, deck=[f"V:2:2000:{SHC}", "V:1:1000", "V:3:3000", *DECK]), player(1, OPP))
    take_trigger(st, 0, "OP05-076")
    _search_pick(st, [f"V:2:2000:{SHC}"])
    assert f"V:2:2000:{SHC}" in st.player(0).hand


def test_op05_077_gamma_knife_trigger():
    st = match(player(0, LEADER, don_given=0), player(1, OPP))
    take_trigger(st, 0, "OP05-077")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op05_078_punk_rotten():
    st = match(player(0, f"VL:5000:{KP}", don_active=3, don_given=3, hand=["OP05-078"]), player(1, OPP))
    play(st, 0, "OP05-078")
    _pick(st, ["don", "leader"])
    assert power(st, 0, "leader") == 10000


def test_op05_078_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP05-078")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op05_119_luffy_extra_turn():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP05-119"], characters=[ch("a", "V:3:3000"), ch("b", "V:2:2000")]),
               player(1, OPP))
    play(st, 0, "OP05-119")
    _drain(st)
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP05-119"] and p.don_given == 0
    assert sorted(p.deck[-2:]) == ["V:2:2000", "V:3:3000"]
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.turn_seat == 0
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.turn_seat == 1


def test_op05_119_luffy_gain_don():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("l", "OP05-119")]), player(1, OPP))
    assert _activate(st, "l")
    _pick(st, ["don"])
    p = st.player(0)
    assert p.don_given == 2 and p.don_active == 1 and p.don_rested == 1
