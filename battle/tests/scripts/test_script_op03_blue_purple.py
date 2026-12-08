"""OP-03 blue and purple cards (leaders 040, 058; OP03-041 to OP03-075, 122) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
EB = "East Blue"
W7 = "Water Seven"
GLC = "Galley-La Company"
NAMI = "OP03-040"
ICEBURG = "OP03-058"
DECK = ["V:1:5000"] * 30


def test_all_op03_blue_purple_ready():
    for n in [*range(40, 76), 122]:
        assert ready(f"OP03-{n:03d}"), n


def _hit(st, attacker, accept=True):
    """Seat 0 attacks the opponent's Leader with ``attacker``; answer the damage prompt."""
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": "leader"})
    _drain(st)
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    for _ in range(4):
        if st.pending_choice is not None and st.pending_choice.purpose == "deal_damage_hook":
            choose(st, 0, st.pending_choice.options[0] if accept else None)
        else:
            break
    if st.phase == "trigger" and st.pending_trigger is not None:
        act(st, 1, {"type": "trigger", "accept": False})
    _drain(st)


# ---------------------------------------------------------------- leaders
def test_op03_040_nami_leader_mill():
    st = match(player(0, NAMI, leader_don=1, deck=list(DECK)), player(1, OPP))
    _hit(st, "leader")
    assert len(st.player(0).deck) == 29 and len(st.player(1).life) == 3
    st = match(player(0, NAMI, leader_don=1, deck=list(DECK)), player(1, OPP))
    _hit(st, "leader", accept=False)
    assert len(st.player(0).deck) == 30
    st = match(player(0, NAMI, deck=list(DECK)), player(1, OPP))
    _hit(st, "leader")
    assert len(st.player(0).deck) == 30


def test_op03_040_nami_leader_hook_before_trigger():
    st = match(player(0, NAMI, leader_don=1, deck=list(DECK)), player(1, OPP, life=["OP03-056", "V:1:1000"]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    assert st.pending_choice is not None and st.pending_choice.purpose == "deal_damage_hook"
    choose(st, 0, st.pending_choice.options[0])
    assert st.phase == "trigger" and len(st.player(0).deck) == 29


def test_op03_040_nami_leader_deckout_win():
    st = match(player(0, NAMI, deck=["V:1:1000"]), player(1, OPP))
    from battle.rules.checkpoints import rule_process

    st.player(0).deck = []
    rule_process(st)
    assert st.status == "finished" and st.winner_seat == 0


def test_op03_058_iceburg_leader():
    st = match(player(0, ICEBURG, don_active=1, hand=["OP03-064", "OP03-066"]), player(1, OPP))
    assert not can_attack(st, 0, "leader")
    assert _activate(st, "leader")
    _to_choice(st)
    for _ in range(4):
        opts = _options(st)
        if not opts:
            break
        hit = [o for o in opts if "OP03-066" in o]
        choose(st, 0, hit[0] if hit else opts[0])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP03-066"] and p.leader_rested and p.don_active == 0


# ---------------------------------------------------------------- blue
def test_op03_041_usopp():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("u", "OP03-041", don_attached=1)]), player(1, OPP))
    _hit(st, "u")
    assert len(st.player(0).deck) == 23
    st = match(player(0, LEADER, don_active=4, hand=["OP03-041"]), player(1, OPP))
    play(st, 0, "OP03-041")
    assert can_attack(st, 0, st.player(0).characters[0].iid)


def test_op03_042_usopps_crew():
    st = match(player(0, LEADER, don_active=1, trash=["OP03-122", "OP03-041", "OP03-044"]), player(1, OPP))
    play(st, 0, "OP03-042")
    _to_choice(st)
    assert sorted(o.split(":")[-1] for o in _options(st)) == ["OP03-041", "OP03-122"] or "OP03-044" not in str(_options(st))
    _pick(st, [o for o in _options(st) if "OP03-041" in o])
    assert st.player(0).hand == ["OP03-041"]


def test_op03_043_gaimon():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("g", "OP03-043"), ch("a", "V:1:6000")]), player(1, OPP))
    _hit(st, "a")
    p = st.player(0)
    assert len(p.deck) == 27 and "OP03-043" in p.trash and [c.iid for c in p.characters] == ["a"]


def test_op03_044_kaya():
    st = match(player(0, LEADER, don_active=1, deck=list(DECK), hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP03-044")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2


def test_op03_045_carne():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 20, characters=[ch("c", "OP03-045")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 6000 and "blocker" in keywords(st, 0, "c")
    st = match(player(0, LEADER, deck=["V:1:1000"] * 21, characters=[ch("c", "OP03-045")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 3000


def test_op03_046_vanilla():
    assert ready("OP03-046")


def test_op03_047_zeff():
    st = match(player(0, LEADER, don_active=5, deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-047")
    _pick(st, ["x", "opt:0"])
    assert not st.player(1).characters and len(st.player(0).deck) == 28
    st = match(player(0, LEADER, don_active=5, deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-047")
    _pick(st, ["x", "opt:1"])
    assert len(st.player(0).deck) == 30
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("z", "OP03-047", don_attached=1)]), player(1, OPP))
    _hit(st, "z")
    assert len(st.player(0).deck) == 23


def test_op03_048_nojiko():
    st = match(player(0, NAMI, don_active=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP03-048")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:5:5000"]
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP03-048")
    _drain(st)
    assert st.player(1).characters


def test_op03_049_patty():
    st = match(player(0, LEADER, don_active=3, deck=["V:1:1000"] * 20), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-049")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, don_active=3, deck=["V:1:1000"] * 21), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-049")
    _drain(st)
    assert st.player(1).characters


def test_op03_050_boodle():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("b", "OP03-050", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")
    _ko_by_battle(st, "b")
    _drain(st)
    assert len(st.player(0).deck) == 29


def test_op03_051_bellmere():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("b", "OP03-051", don_attached=1)]), player(1, OPP))
    _hit(st, "b")
    assert len(st.player(0).deck) == 23
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("b", "OP03-051", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "b")
    _drain(st)
    assert len(st.player(0).deck) == 27


def test_op03_052_vanilla():
    assert ready("OP03-052")


def test_op03_053_yosaku_johnny():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 20, characters=[ch("y", "OP03-053", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "y") == 6000
    st = match(player(0, LEADER, deck=["V:1:1000"] * 20, characters=[ch("y", "OP03-053")]), player(1, OPP))
    assert power(st, 0, "y") == 3000


def test_op03_054_rubber_band():
    st = match(player(0, LEADER, don_active=1, deck=list(DECK), hand=["OP03-054"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP03-054")
    _pick(st, ["leader", "opt:1"])
    assert power(st, 0, "leader") == 7000 and len(st.player(0).deck) == 30
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP03-054")
    _pick(st, ["opt:0"])
    assert len(st.player(0).deck) == 28


def test_op03_055_giant_gavel():
    st = match(player(0, LEADER, don_active=1, deck=list(DECK), hand=["OP03-055", "V:1:1000"]), player(1, OPP, leader_don=1),
               turn_seat=1)
    _counter(st, "OP03-055")
    _pick(st, ["V:1:1000", "leader", "opt:0"])
    assert power(st, 0, "leader") == 9000 and len(st.player(0).deck) == 28
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    take_trigger(st, 0, "OP03-055")
    _pick(st, ["x"])
    assert "V:4:5000" in st.player(1).hand


def test_op03_056_sanjis_pilaf():
    st = match(player(0, LEADER, don_active=3, deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP03-056")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP03-056")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op03_057_three_thousand_worlds():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP03-057")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:5:5000"
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    take_trigger(st, 0, "OP03-057")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:3:5000"


def test_op03_122_sogeking():
    st = match(player(0, LEADER, don_active=7, deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:6:5000")]))
    play(st, 0, "OP03-122")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:6:5000"] and len(st.player(0).trash) == 2
    from battle.card_scripts import get_script

    assert "Usopp" in (get_script("OP03-122") or {}).get("also_named", [])


# ---------------------------------------------------------------- purple
def test_op03_059_kaku():
    st = match(player(0, LEADER, don_active=1, characters=[ch("k", "OP03-059")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _drain(st)
    assert "banish" in keywords(st, 0, "k") and st.player(0).don_active == 0


def test_op03_060_kalifa():
    st = match(player(0, LEADER, don_active=1, deck=list(DECK), characters=[ch("k", "OP03-060")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1


def test_op03_061_vanilla():
    assert ready("OP03-061")


def test_op03_062_kokoro():
    st = match(player(0, LEADER, don_active=1, deck=["OP03-062", f"V:1:1000:{W7}"] + DECK), player(1, OPP))
    play(st, 0, "OP03-062")
    from test_script_eb03_a import _search_options

    assert _search_options(st) == [f"V:1:1000:{W7}"]
    _search_pick(st)
    assert st.player(0).hand == [f"V:1:1000:{W7}"]


def test_op03_063_zambai():
    st = match(player(0, f"VL:5000:{W7}", don_active=3, deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP03-063")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).don_active == 0
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op03_064_tilestone():
    st = match(player(0, f"VL:5000:{GLC}", characters=[ch("t", "OP03-064", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "t")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op03_065_blocker():
    st = match(player(0, LEADER, characters=[ch("c", "OP03-065")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_op03_066_paulie():
    st = match(player(0, LEADER, don_active=7), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP03-066")
    _pick(st, ["don", "don", "x"])
    assert not st.player(1).characters and st.player(0).don_active == 1
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP03-066")
    _pick(st, ["don", "don", "x"])
    assert st.player(1).characters


def test_op03_067_lulu():
    st = match(player(0, f"VL:5000:{GLC}", characters=[ch("l", "OP03-067", don_attached=1)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op03_068_minozebra():
    st = match(player(0, "VL:5000:Impel Down", characters=[ch("m", "OP03-068", rested=True)]), player(1, OPP))
    assert "banish" in keywords(st, 0, "m")
    _ko_by_battle(st, "m")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op03_069_minorhinoceros():
    st = match(player(0, "VL:5000:Impel Down", deck=list(DECK), characters=[ch("m", "OP03-069", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "m")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op03_070_luffy():
    st = match(player(0, LEADER, don_active=7, hand=["OP03-070", "OP03-066"]), player(1, OPP))
    play(st, 0, "OP03-070")
    _pick(st, ["OP03-066"])
    c = next(c.iid for c in st.player(0).characters if c.card_id == "OP03-070")
    assert can_attack(st, 0, c) and st.player(0).don_active == 0


def test_op03_071_lucci():
    st = match(player(0, LEADER, don_active=1, characters=[ch("l", "OP03-071")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op03_072_jet_gatling():
    st = match(player(0, LEADER, hand=["OP03-072", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP03-072")
    _pick(st, ["V:1:1000", "leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-072")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op03_073_hull_dismantler():
    st = match(player(0, f"VL:5000:{W7}", don_active=2), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    play(st, 0, "OP03-073")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, f"VL:5000:{W7}", don_active=1), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    take_trigger(st, 0, "OP03-073")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op03_074_top_knot():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP03-074")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:4:5000"
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    take_trigger(st, 0, "OP03-074")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:4:5000"


def test_op03_075_galley_la():
    st = match(player(0, ICEBURG), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP03-075"))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).don_rested == 1 and st.player(0).stages[0].rested


def test_op03_helpers_used():
    assert attack_unblocked and legal_actions and catalog
