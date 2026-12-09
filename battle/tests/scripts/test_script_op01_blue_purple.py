"""OP-01 leaders 060-062, 091, blue 063-090 and purple 092-119 run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
SWS = "The Seven Warlords of the Sea"
BW = "Baroque Works"
BW_L = f"VL:5000:{BW}"
AKP_L = "VL:5000:Animal Kingdom Pirates"


def test_all_op01_blue_purple_ready():
    for n in range(60, 120):
        assert ready(f"OP01-{n:03d}"), n


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _look_to_bottom(st):
    """Send all looked-at cards to the bottom (all top or all bottom: OP01-073 Q&A)."""
    choose(st, 0, "deck:bottom")
    while st.pending_search is not None:
        act(st, 0, {"type": "order_search_bottom", "index": 0})


# ---------------------------------------------------------------- leaders
def test_op01_060_doflamingo_leader():
    st = match(player(0, "OP01-060", leader_don=2, don_active=1, deck=["OP01-074"] + ["V:1:1000"] * 5), player(1, OPP))
    _attack(st, "leader")
    _pick(st, [o for o in ["deck_top:0:OP01-074"]])
    _drain(st)
    kuma = [c for c in st.player(0).characters if c.card_id == "OP01-074"]
    assert kuma and kuma[0].rested
    st = match(player(0, "OP01-060", leader_don=2, don_active=1, deck=["OP01-070"] + ["V:1:1000"] * 5), player(1, OPP))
    _attack(st, "leader")
    _drain(st)
    assert not st.player(0).characters and st.player(0).deck[0] == "OP01-070"


def test_op01_061_kaido_leader():
    st = match(player(0, "OP01-061", leader_don=1, don_active=0), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:1:1000")]))
    st.player(0).hand.append("OP01-115")
    st.player(0).don_active = 4
    play(st, 0, "OP01-115")
    _pick(st, ["x"])
    # Event +1 and Kaido +1.
    assert st.player(0).don_active == 2
    st.player(0).hand.append("OP01-115")
    st.player(0).don_active = 4
    play(st, 0, "OP01-115")
    _pick(st, ["y"])
    assert st.player(0).don_active == 1


def test_op01_062_crocodile_leader():
    st = match(player(0, "OP01-062", leader_don=1, don_active=2, hand=["OP01-090"]), player(1, OPP))
    play(st, 0, "OP01-090")
    _search_pick(st, [])
    _drain(st)
    assert len(st.player(0).hand) == 1
    st.player(0).hand = ["OP01-090"]
    st.player(0).don_active = 1
    play(st, 0, "OP01-090")
    _search_pick(st, [])
    _drain(st)
    assert len(st.player(0).hand) == 0


def test_op01_091_king_leader():
    st = match(player(0, "OP01-091", don_active=9, leader_don=1), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    assert power(st, 1, "x") == 4000
    st.player(0).don_active = 8
    assert power(st, 1, "x") == 5000


# ---------------------------------------------------------------- blue
def test_op01_063_arlong():
    st = match(player(0, LEADER, characters=[ch("a", "OP01-063", don_attached=1)]),
               player(1, OPP, hand=["OP01-090"], life=["V:1:1000", "V:2:2000"]))
    assert _activate(st, "a")
    _drain(st)
    assert _inst(st, 0, "a").rested and st.player(1).life == ["V:2:2000"] and st.player(1).deck[-1] == "V:1:1000"
    st = match(player(0, LEADER, characters=[ch("a", "OP01-063", don_attached=1)]),
               player(1, OPP, hand=["V:1:1000"], life=["V:1:1000", "V:2:2000"]))
    assert _activate(st, "a")
    _drain(st)
    assert len(st.player(1).life) == 2


def test_op01_064_alvida():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("a", "OP01-064", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:3:1000")]))
    _attack(st, "a")
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert not st.player(1).characters and "V:3:1000" in st.player(1).hand


def test_op01_065_vanilla():
    for cid in ("OP01-065", "OP01-066", "OP01-076", "OP01-081", "OP01-092", "OP01-103", "OP01-107", "OP01-110"):
        assert ready(cid)


def test_op01_066_vanilla():
    assert ready("OP01-066")


def test_op01_067_crocodile():
    from battle.engine import effective_play_cost

    st = match(player(0, LEADER, hand=["OP01-090", "OP01-089"], characters=[ch("c", "OP01-067", don_attached=1)]), player(1, OPP))
    assert "banish" in keywords(st, 0, "c")
    assert effective_play_cost(st, 0, "OP01-089", catalog) == 2
    assert effective_play_cost(st, 0, "OP01-090", catalog) == 0
    _inst(st, 0, "c").don_attached = 0
    assert effective_play_cost(st, 0, "OP01-089", catalog) == 3


def test_op01_068_moria():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("m", "OP01-068")]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "m")
    st.player(0).hand = ["V:1:1000"] * 4
    assert "double_attack" not in keywords(st, 0, "m")


def test_op01_069_caesar():
    st = match(player(0, LEADER, characters=[ch("c", "OP01-069", rested=True)], deck=["V:1:1000"] * 4 + ["OP01-072"]), player(1, OPP))
    _ko_by_battle(st, "c")
    _pick(st, [o for o in ["deck:4:OP01-072"]])
    assert any(c.card_id == "OP01-072" for c in st.player(0).characters) and "OP01-072" not in st.player(0).deck


def test_op01_070_mihawk():
    st = match(player(0, LEADER, don_active=9), player(1, OPP, characters=[ch("x", "V:7:1000"), ch("y", "V:8:1000")]))
    play(st, 0, "OP01-070")
    _to_choice(st)
    assert "x" in _options(st) and "y" not in _options(st)
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:7:1000"


def test_op01_071_jinbe():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:3:1000")]))
    play(st, 0, "OP01-071")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-071")
    _drain(st)
    assert any(c.card_id == "OP01-071" for c in st.player(0).characters)


def test_op01_072_smiley():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 3, characters=[ch("s", "OP01-072", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "s") == 1000 + 1000 + 3000
    st.turn_seat = 1
    assert power(st, 0, "s") == 1000


def test_op01_073_doflamingo():
    st = match(player(0, LEADER, don_active=3, deck=[f"V:{i}:1000" for i in range(1, 7)]), player(1, OPP))
    play(st, 0, "OP01-073")
    _look_to_bottom(st)
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)
    assert st.player(0).deck[0] == "V:6:1000" and len(st.player(0).deck) == 6


def test_op01_074_kuma():
    st = match(player(0, LEADER, hand=["OP01-075"], characters=[ch("k", "OP01-074", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "k")
    _pick(st, ["hand:0:OP01-075"])
    assert any(c.card_id == "OP01-075" for c in st.player(0).characters)


def test_op01_075_pacifista():
    from battle import card_scripts

    st = match(player(0, LEADER, characters=[ch("p", "OP01-075")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "p")
    assert card_scripts.get_script("OP01-075").get("max_copies") == 50


def test_op01_076_vanilla():
    assert ready("OP01-076")


def test_op01_077_perona():
    st = match(player(0, LEADER, don_active=1, deck=[f"V:{i}:1000" for i in range(1, 7)]), player(1, OPP))
    play(st, 0, "OP01-077")
    _look_to_bottom(st)
    assert st.player(0).deck[0] == "V:6:1000" and len(st.player(0).deck) == 6


def test_op01_078_hancock():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("h", "OP01-078", don_attached=1)]), player(1, OPP))
    _attack(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 6
    st = match(player(0, LEADER, hand=["V:1:1000"] * 6, characters=[ch("h", "OP01-078", don_attached=1)]), player(1, OPP))
    _attack(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 6


def test_op01_079_all_sunday():
    st = match(player(0, BW_L, trash=["OP01-090", "V:1:1000"], characters=[ch("a", "OP01-079", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "a")
    _pick(st, ["trash:0:OP01-090"])
    assert "OP01-090" in st.player(0).hand


def test_op01_080_doublefinger():
    st = match(player(0, LEADER, characters=[ch("d", "OP01-080", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "d")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op01_081_vanilla():
    assert ready("OP01-081")


def test_op01_082_monet():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-082")
    _drain(st)
    assert any(c.card_id == "OP01-082" for c in st.player(0).characters)


def test_op01_083_mr1():
    st = match(player(0, BW_L, trash=["OP01-090"] * 5, characters=[ch("m", "OP01-083", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "m") == 3000 + 1000 + 2000
    st.player(0).leader_card_id = LEADER
    assert power(st, 0, "m") == 4000


def test_op01_084_mr2():
    deck = [f"VE:1:{BW}", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, deck=deck, characters=[ch("m", "OP01-084", don_attached=1)]), player(1, OPP))
    _attack(st, "m")
    _to_choice(st)
    _search_pick(st, [f"VE:1:{BW}"])
    assert f"VE:1:{BW}" in st.player(0).hand


def test_op01_085_mr3():
    st = match(player(0, BW_L, don_active=2), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP01-085")
    _pick(st, ["x"])
    st.turn_seat = 1
    assert not any(a.get("attacker_iid") == "x" for a in legal_actions(st, 1, catalog) if a["type"] == "attack")


def test_op01_086_overheat():
    st = match(player(0, LEADER, don_active=2, hand=["OP01-086"]),
               player(1, OPP, characters=[ch("x", "V:3:1000"), ch("y", "V:3:1000", rested=True)]), turn_seat=1)
    _counter(st, "OP01-086")
    _to_choice(st)
    choose(st, 0, "leader")
    _to_choice(st)
    assert "x" in _options(st) and "y" not in _options(st)
    choose(st, 0, "x")
    assert "V:3:1000" in st.player(1).hand and power(st, 0, "leader") == 9000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:1000")]))
    take_trigger(st, 0, "OP01-086")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op01_087_officer_agents():
    st = match(player(0, LEADER, don_active=2, hand=["OP01-087", "OP01-085"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-087")
    _pick(st, [o for o in ["hand:0:OP01-085"]])
    _drain(st)
    assert any(c.card_id == "OP01-085" for c in st.player(0).characters)


def test_op01_088_desert_spada():
    st = match(player(0, LEADER, don_active=1, hand=["OP01-088"], deck=[f"V:{i}:1000" for i in range(1, 6)]), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-088")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER, hand=["V:9:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP01-088")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op01_089_crescent_cutlass():
    st = match(player(0, f"VL:5000:{SWS}", don_active=3, hand=["OP01-089"]), player(1, OPP, characters=[ch("x", "V:5:1000")]), turn_seat=1)
    _counter(st, "OP01-089")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op01_090_baroque_works():
    deck = ["OP01-090", "OP01-085", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "OP01-090")
    _to_choice(st)
    assert _search_options(st) == ["OP01-085"]
    _search_pick(st, ["OP01-085"])
    assert "OP01-085" in st.player(0).hand


# ---------------------------------------------------------------- purple
def test_op01_092_vanilla():
    assert ready("OP01-092")


def test_op01_093_ulti():
    st = match(player(0, LEADER, don_active=3), player(1, OPP))
    play(st, 0, "OP01-093")
    _pick(st, [])
    assert st.player(0).don_rested == 2 + 1 + 1


def test_op01_094_kaido():
    st = match(player(0, AKP_L, don_active=10, characters=[ch("a", "V:1:1000")]), player(1, OPP, characters=[ch("x", "V:9:1000")]))
    play(st, 0, "OP01-094")
    _pick(st, [])
    assert [c.card_id for c in st.player(0).characters] == ["OP01-094"] and not st.player(1).characters
    st = match(player(0, LEADER, don_active=10), player(1, OPP, characters=[ch("x", "V:9:1000")]))
    play(st, 0, "OP01-094")
    _pick(st, [])
    assert st.player(1).characters


def test_op01_095_kyoshirou():
    st = match(player(0, LEADER, don_active=8), player(1, OPP))
    play(st, 0, "OP01-095")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=7), player(1, OPP))
    play(st, 0, "OP01-095")
    _drain(st)
    assert len(st.player(0).hand) == 0


def test_op01_096_king():
    st = match(player(0, LEADER, don_active=9), player(1, OPP, characters=[ch("x", "V:3:1000"), ch("y", "V:2:1000")]))
    play(st, 0, "OP01-096")
    _pick(st, ["x", "y"])
    assert not st.player(1).characters


def test_op01_097_queen():
    st = match(player(0, LEADER, don_active=7), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP01-097")
    _pick(st, ["x"])
    q = st.player(0).characters[0].iid
    assert "rush" in keywords(st, 0, q) and power(st, 1, "x") == 3000


def test_op01_098_orochi():
    st = match(player(0, LEADER, don_active=1, deck=["V:1:1000"] * 5 + ["OP01-116"]), player(1, OPP))
    play(st, 0, "OP01-098")
    _drain(st)
    assert "OP01-116" in st.player(0).hand and "OP01-116" not in st.player(0).deck


def test_op01_099_semimaru():
    st = match(player(0, LEADER, characters=[ch("s", "OP01-099", rested=True), ch("h", "OP01-100", rested=True)]),
               player(1, OPP, characters=[ch("a", "V:9:20000")]), turn_seat=1)
    attack_unblocked(st, 1, "a", "h")
    _drain(st)
    assert any(c.iid == "h" for c in st.player(0).characters)
    st.player(1).characters[0].rested = False
    attack_unblocked(st, 1, "a", "s")
    _drain(st)
    assert not any(c.iid == "s" for c in st.player(0).characters)


def test_op01_100_higurashi():
    st = match(player(0, LEADER, characters=[ch("h", "OP01-100")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "h")


def test_op01_101_sasaki():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("s", "OP01-101", don_attached=1)]), player(1, OPP))
    _attack(st, "s")
    _pick(st, ["hand:0:V:1:1000"])
    assert st.player(0).don_rested == 1 and not st.player(0).hand


def test_op01_102_jack():
    st = match(player(0, LEADER, don_active=1, characters=[ch("j", "OP01-102")]), player(1, OPP, hand=["V:1:1000"]))
    _attack(st, "j")
    _pick(st, ["don", "hand:0:V:1:1000"])
    _drain(st)
    assert not st.player(1).hand


def test_op01_103_vanilla():
    assert ready("OP01-103")


def test_op01_104_speed():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-104")
    _drain(st)
    assert any(c.card_id == "OP01-104" for c in st.player(0).characters)


def test_op01_105_bao_huang():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, hand=["V:1:1000", "V:2:2000"]))
    play(st, 0, "OP01-105")
    _drain(st)
    assert len(st.player(1).hand) == 2


def test_op01_106_hawkins():
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "OP01-106")
    _drain(st)
    assert st.player(0).don_rested == 5
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-106")
    _drain(st)
    assert any(c.card_id == "OP01-106" for c in st.player(0).characters)


def test_op01_107_vanilla():
    assert ready("OP01-107")


def test_op01_108_kamazo():
    st = match(player(0, LEADER, don_active=1, characters=[ch("k", "OP01-108", rested=True)]), player(1, OPP, characters=[ch("x", "V:5:1000")]))
    _ko_by_battle(st, "k")
    _pick(st, ["don", "x"])
    assert [c.iid for c in st.player(1).characters] == ["big"]


def test_op01_109_whos_who():
    st = match(player(0, LEADER, don_active=7, characters=[ch("w", "OP01-109", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "w") == 3000 + 1000 + 1000
    st.player(0).don_active = 6
    assert power(st, 0, "w") == 4000


def test_op01_110_vanilla():
    assert ready("OP01-110")


def test_op01_111_black_maria():
    st = match(player(0, LEADER, don_active=1, characters=[ch("b", "OP01-111")]), player(1, OPP, characters=[ch("a", "V:5:5500")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "b"})
    _pick(st, ["don"])
    assert power(st, 0, "b") == 6000


def test_op01_112_page_one():
    st = match(player(0, LEADER, don_active=1, characters=[ch("p", "OP01-112")]), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    assert _activate(st, "p")
    _pick(st, ["don"])
    assert any(a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a.get("attacker_iid") == "p")


def test_op01_113_holedem():
    st = match(player(0, LEADER, characters=[ch("h", "OP01-113", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "h")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op01_114_drake():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, hand=["V:1:1000"]))
    play(st, 0, "OP01-114")
    _pick(st, ["don", "hand:0:V:1:1000"])
    _drain(st)
    assert not st.player(1).hand


def test_op01_115_marchoo():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:2:1000")]))
    play(st, 0, "OP01-115")
    _pick(st, ["x"])
    assert not st.player(1).characters and st.player(0).don_active == 1
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:1000")]))
    take_trigger(st, 0, "OP01-115")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op01_116_smile():
    deck = ["OP01-104", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=2, deck=deck), player(1, OPP))
    play(st, 0, "OP01-116")
    _search_pick(st, ["OP01-104"])
    _drain(st)
    assert any(c.card_id == "OP01-104" for c in st.player(0).characters)


def test_op01_117_sheeps_horn():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:6:1000")]))
    play(st, 0, "OP01-117")
    _pick(st, ["don", "x"])
    assert _inst(st, 1, "x").rested


def test_op01_118_ulti_mortar():
    st = match(player(0, LEADER, don_active=3, hand=["OP01-118"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-118")
    _pick(st, ["don", "don", "leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000 and len(st.player(0).hand) == 1
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-118")
    _drain(st)
    assert st.player(0).don_active == 1


def test_op01_119_thunder_bagua():
    st = match(player(0, LEADER, don_active=2, hand=["OP01-119"], life=["V:1:1000"] * 2), player(1, OPP), turn_seat=1)
    _counter(st, "OP01-119")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).don_rested == 2 + 1
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP01-119")
    _drain(st)
    assert st.player(0).don_active == 1
