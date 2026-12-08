"""OP-02 blue and purple cards (leaders 049, 071, 072; OP02-050 to OP02-092, 120) run in script mode."""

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
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
ID = "Impel Down"
ID_L = f"VL:5000:{ID}"
IVANKOV_L = "OP02-049"
MAGELLAN_L = "OP02-071"
ZEPHYR_L = "OP02-072"
DECK = ["V:1:5000"] * 20


def test_all_op02_blue_purple_ready():
    for n in [*range(49, 93), 120]:
        assert ready(f"OP02-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op02_049_ivankov_leader():
    st = match(player(0, IVANKOV_L, deck=list(DECK)), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, IVANKOV_L, deck=list(DECK), hand=["V:1:1000"]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op02_071_magellan_leader():
    st = match(player(0, MAGELLAN_L, don_active=5), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP02-076")
    _pick(st, ["don", "x"])
    assert power(st, 0, "leader") == 6000
    st.player(0).don_active = 2
    play(st, 0, "OP02-090")
    _drain(st)
    assert power(st, 0, "leader") == 6000


def test_op02_072_zephyr_leader():
    st = match(player(0, ZEPHYR_L, don_active=4), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["don", "don", "don", "don", "x"])
    assert not st.player(1).characters and power(st, 0, "leader") == 6000 and st.player(0).don_active == 0


# ---------------------------------------------------------------- blue
def test_op02_050_inazuma():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("i", "OP02-050")]), player(1, OPP))
    assert power(st, 0, "i") == 7000 and "blocker" in keywords(st, 0, "i")
    st.player(0).hand.append("V:1:1000")
    assert power(st, 0, "i") == 5000


def test_op02_051_ivankov():
    st = match(player(0, LEADER, don_active=7, deck=list(DECK), hand=["OP02-051", "OP02-050"]), player(1, OPP))
    play(st, 0, "OP02-051")
    _to_choice(st)
    assert len(st.player(0).hand) == 3
    _pick(st, [o for o in _options(st) if "OP02-050" in o])
    assert "OP02-050" in [c.card_id for c in st.player(0).characters]
    st = match(player(0, LEADER, don_active=7, deck=list(DECK), hand=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP02-051")
    _drain(st)
    assert len(st.player(0).hand) == 4


def test_op02_052_cabaji():
    st = match(player(0, LEADER, don_active=2, deck=list(DECK), characters=[ch("m", "OP02-060")]), player(1, OPP))
    play(st, 0, "OP02-052")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1
    st = match(player(0, LEADER, don_active=2, deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP02-052")
    _drain(st)
    assert st.player(0).hand == []


def test_op02_053_vanilla():
    assert ready("OP02-053") and ready("OP02-054") and ready("OP02-055") and ready("OP02-060")


def test_op02_054_vanilla():
    assert ready("OP02-054")


def test_op02_055_vanilla():
    assert ready("OP02-055")


def test_op02_056_doflamingo():
    st = match(player(0, LEADER, don_active=1, deck=["V:1:1000", "V:2:2000", "V:3:3000"] + DECK), player(1, OPP))
    play(st, 0, "OP02-056")
    _drain(st)
    for _ in range(8):
        acts = [a for a in legal_actions(st, 0, catalog) if a["type"] in {"order_search_bottom", "confirm_search", "select_search"}]
        if st.pending_search is None or not acts:
            break
        act(st, 0, acts[0])
    _drain(st)
    assert len(st.player(0).deck) == 23
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("d", "OP02-056", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:1:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "leader"})
    _pick(st, ["V:1:1000", "x"])
    assert st.player(1).deck[-1] == "V:1:5000"


def test_op02_057_kuma():
    st = match(player(0, LEADER, don_active=3, deck=["OP02-055", "V:1:1000"] + DECK), player(1, OPP))
    play(st, 0, "OP02-057")
    assert _search_options(st) == ["OP02-055"]
    _search_pick(st)
    assert st.player(0).hand == ["OP02-055"]


def test_op02_058_buggy():
    st = match(player(0, LEADER, don_active=1, deck=["OP02-058", "OP02-053", "OP02-050", "OP02-055", "OP02-054"] + DECK), player(1, OPP))
    play(st, 0, "OP02-058")
    assert _search_options(st) == ["OP02-050", "OP02-053"]
    _search_pick(st, ["OP02-050"])
    assert st.player(0).hand == ["OP02-050"]


def test_op02_059_hancock():
    st = match(player(0, LEADER, deck=list(DECK), hand=["V:1:1000", "V:2:2000", "V:3:3000"], characters=[ch("h", "OP02-059")]),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    _to_choice(st)
    choose(st, 0, _options(st)[0])
    _to_choice(st)
    assert st.pending_choice is not None
    choose(st, 0, None)
    assert len(st.player(0).hand) == 3 and len(st.player(0).trash) == 1


def test_op02_060_vanilla():
    assert ready("OP02-060")


def test_op02_061_morley():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("m", "OP02-061")]),
               player(1, OPP, characters=[ch("b", "OP02-081"), ch("h", "OP02-110")]))
    act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
    _drain(st)
    blocks = {a.get("blocker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "block"}
    assert "b" not in blocks and "h" not in blocks
    st = match(player(0, LEADER, hand=["V:1:1000", "V:1:1000"], characters=[ch("m", "OP02-061")]),
               player(1, OPP, characters=[ch("b", "OP02-081")]))
    act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
    _drain(st)
    assert "b" in {a.get("blocker_iid") for a in legal_actions(st, 1, catalog) if a["type"] == "block"}


def test_op02_062_luffy():
    st = match(player(0, LEADER, don_active=6, hand=["V:1:1000", "V:2:2000"]), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP02-062")
    _pick(st, ["V:1:1000", "V:2:2000", "x"])
    c = st.player(0).characters[0].iid
    assert st.player(1).hand == ["V:4:5000"] and "double_attack" in keywords(st, 0, c)


def test_op02_063_mr1():
    st = match(player(0, LEADER, don_active=1, trash=["OP02-068", "OP02-067", "OP02-090", "OP02-066"]), player(1, OPP))
    play(st, 0, "OP02-063")
    _to_choice(st)
    assert [o for o in _options(st) if "OP02-066" in o] and not [o for o in _options(st) if "OP02-066" not in o]
    _drain(st)
    assert st.player(0).hand == ["OP02-066"]


def test_op02_064_mr2():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("m", "OP02-064", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:2:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "m", "target_iid": "leader"})
    _pick(st, ["V:1:1000", "x"])
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    if st.phase == "trigger":
        act(st, 1, {"type": "trigger", "accept": False})
    _drain(st)
    assert st.player(1).deck[-1] == "V:2:5000" and not st.player(0).characters and st.player(0).deck[-1] == "OP02-064"


def test_op02_065_mr3():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("m", "OP02-065", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "m")
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "m").rested and st.player(0).hand == []


def test_op02_066_all_stars():
    st = match(player(0, ID_L, don_active=1, deck=list(DECK), hand=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP02-066")
    _pick(st, ["V:1:1000", "V:2:2000"])
    assert len(st.player(0).hand) == 2 and "V:1:1000" in st.player(0).trash
    st = match(player(0, LEADER, don_active=1, deck=list(DECK), hand=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP02-066")
    _pick(st, ["V:1:1000", "V:2:2000"])
    assert st.player(0).hand == []
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP02-066")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op02_067_arabesque():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP02-067")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:4:5000"]


def test_op02_068_gum_gum_rain():
    st = match(player(0, LEADER, hand=["OP02-068", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP02-068")
    _pick(st, ["V:1:1000", "leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:5000")]))
    take_trigger(st, 0, "OP02-068")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:2:5000"]


def test_op02_069_death_wink():
    st = match(player(0, LEADER, don_active=3, deck=list(DECK), hand=["OP02-069"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP02-069")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 11000 and len(st.player(0).hand) == 2
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:7:5000")]))
    take_trigger(st, 0, "OP02-069")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:7:5000"]


def test_op02_070_new_kama_land():
    st = match(player(0, IVANKOV_L, deck=list(DECK), hand=["V:1:1000"]), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP02-070"))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).stages[0].rested and len(st.player(0).trash) >= 1
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP02-070"))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).stages[0].rested


# ---------------------------------------------------------------- purple
def test_op02_073_little_sadi():
    st = match(player(0, LEADER, don_active=3, hand=["OP02-087", "OP02-081"]), player(1, OPP))
    play(st, 0, "OP02-073")
    _to_choice(st)
    assert all("OP02-081" not in o for o in _options(st))
    _drain(st)
    assert "OP02-087" in [c.card_id for c in st.player(0).characters]


def test_op02_074_saldeath():
    st = match(player(0, LEADER, characters=[ch("s", "OP02-074"), ch("b", "OP02-084")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b") and "blocker" not in keywords(st, 0, "s")


def test_op02_075_shiki():
    st = match(player(0, LEADER, don_active=1), player(1, OPP))
    take_trigger(st, 0, "OP02-075")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP02-075"]


def test_op02_076_shiryu():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP02-076")
    _pick(st, ["x"])
    assert not st.player(1).characters and st.player(0).don_active == 0


def test_op02_077_vanilla():
    assert ready("OP02-077") and ready("OP02-080") and ready("OP02-084") and ready("OP02-088")


def test_op02_078_daifugo():
    st = match(player(0, LEADER, don_active=5, hand=["OP02-077", "OP02-078"]), player(1, OPP))
    play(st, 0, "OP02-078")
    _to_choice(st)
    _pick(st, ["don", "don"] + [o for o in _options(st) if "OP02-077" in o])
    _to_choice(st)
    if st.pending_choice is not None:
        _pick(st, [o for o in _options(st) if "OP02-077" in o])
    assert "OP02-077" in [c.card_id for c in st.player(0).characters]


def test_op02_079_douglas_bullet():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP02-079")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op02_080_vanilla():
    assert ready("OP02-080")


def test_op02_081_blocker():
    st = match(player(0, LEADER, characters=[ch("d", "OP02-081")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "d")


def test_op02_082_byrnndi_world():
    st = match(player(0, LEADER, don_active=8, characters=[ch("b", "OP02-082")]), player(1, OPP))
    assert _activate(st, "b")
    _drain(st)
    assert power(st, 0, "b") == 800000


def test_op02_083_hannyabal():
    st = match(player(0, LEADER, don_active=1, deck=["OP02-083", "OP02-050", "OP02-081"] + DECK), player(1, OPP))
    play(st, 0, "OP02-083")
    assert _search_options(st) == ["OP02-081"]
    _search_pick(st)
    assert st.player(0).hand == ["OP02-081"]


def test_op02_084_vanilla():
    assert ready("OP02-084")


def test_op02_085_magellan():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, don_active=3))
    play(st, 0, "OP02-085")
    _drain(st)
    assert st.player(1).don_active == 2
    st = match(player(0, LEADER, characters=[ch("m", "OP02-085", rested=True)]), player(1, OPP, don_active=3), turn_seat=1)
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "m")
    _drain(st)
    assert st.player(1).don_active == 1


def test_op02_086_minokoala():
    st = match(player(0, ID_L, characters=[ch("m", "OP02-086", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "m")
    _ko_by_battle(st, "m")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op02_087_minotaur():
    st = match(player(0, ID_L, characters=[ch("m", "OP02-087", rested=True)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "m")
    _ko_by_battle(st, "m")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op02_088_vanilla():
    assert ready("OP02-088")


def test_op02_089_judgment_of_hell():
    st = match(player(0, LEADER, don_active=3, hand=["OP02-089"]), player(1, OPP, leader_don=1, characters=[ch("x", "V:1:5000")]), turn_seat=1)
    _counter(st, "OP02-089")
    _pick(st, ["don", "leader", "x"])
    assert power(st, 1, "x") == 2000 and power(st, 1, "leader") == 3000
    st = match(player(0, LEADER), player(1, OPP, don_active=6))
    take_trigger(st, 0, "OP02-089")
    _drain(st)
    assert st.player(1).don_active + st.player(1).leader_don + st.player(1).don_rested == 6


def test_op02_090_hydra():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP02-090")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000
    st = match(player(0, LEADER), player(1, OPP, don_active=4))
    take_trigger(st, 0, "OP02-090")
    _drain(st)
    assert st.player(1).don_active == 4  # 5 DON!! on the field (4 + 1 given): nothing


def test_op02_091_venom_road():
    st = match(player(0, LEADER, don_active=3), player(1, OPP))
    play(st, 0, "OP02-091")
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, LEADER), player(1, OPP, don_active=7))
    take_trigger(st, 0, "OP02-091")
    _drain(st)
    assert st.player(1).don_active + st.player(1).leader_don == 7


def test_op02_092_impel_down():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["OP02-081", "V:1:1000"] + DECK), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP02-092"))
    assert _activate(st, "s")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["OP02-081"] and st.player(0).stages[0].rested


def test_op02_120_uta():
    st = match(player(0, LEADER, don_active=8, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP02-120")
    _drain(st)
    assert power(st, 0, "a") == 2000 and power(st, 0, "leader") == 6000
    u = next(c.iid for c in st.player(0).characters if c.card_id == "OP02-120")
    assert power(st, 0, u) == 9000


def test_op02_helpers_used():
    assert can_attack
