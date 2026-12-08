"""OP-04 black and yellow cards (OP04-077 to OP04-117) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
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
DR = "Dressrosa"
DR_L = f"VL:5000:{DR}"
WANO = "Land of Wano"
WANO_L = f"VL:5000:{WANO}"
DECK = ["V:1:5000"] * 10
TRASH15 = ["V:1:1000"] * 15


def test_all_op04_black_yellow_ready():
    for n in range(77, 118):
        assert ready(f"OP04-{n:03d}"), n


def _finish(st, defender=1):
    _drain(st)
    if st.phase == "block":
        act(st, defender, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, defender, {"type": "pass_counter"})
    _drain(st)


def _opp_ko(st, target, n=1):
    """Opponent K.O.s ``target`` with OP15-100 (cost 6 or less)."""
    st.turn_seat = 1
    st.player(1).don_active += 5 * n
    st.player(1).don_given += 5 * n
    play(st, 1, "OP15-100")
    _pick(st, ["hand:0:OP15-100", target])
    _drain(st)


# ---------------------------------------------------------------- black
def test_op04_077_ideo():
    st = match(player(0, LEADER, characters=[ch("i", "OP04-077")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "i")


def test_op04_078_vanilla():
    assert ready("OP04-078")


def test_op04_079_orlumbus():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("o", "OP04-079"), ch("d", f"V:2:2000:{DR}")]),
               player(1, OPP, characters=[ch("x", "V:5:6000")]))
    assert _activate(st, "o")
    _pick(st, ["x", "d"])
    from harness import catalog

    from battle.engine import effective_character_cost

    p = st.player(0)
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1
    assert len(p.trash) == 3 and [c.iid for c in p.characters] == ["o"]
    assert not _activate(st, "o")


def test_op04_080_gyats():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-080"], characters=[ch("d", f"V:3:6000:{DR}")]),
               player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP04-080")
    _pick(st, ["d"])
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "x"})


def test_op04_081_cavendish():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("c", "OP04-081", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:1:2000")]))
    assert can_attack(st, 0, "c")
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "x"})
    _pick(st, ["x"])
    p = st.player(0)
    assert p.leader_rested and len(p.trash) == 2


def test_op04_081_needs_don_for_active():
    st = match(player(0, LEADER, characters=[ch("c", "OP04-081")]), player(1, OPP, characters=[ch("x", "V:1:2000")]))
    from harness import catalog

    from battle.engine import legal_actions

    assert not any(a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog) if a["type"] == "attack")


def test_op04_082_kyros_on_play():
    st = match(player(0, "OP04-039", don_active=3, don_given=3, hand=["OP04-082"], deck=list(DECK)),
               player(1, OPP, characters=[ch("x", "V:1:2000")]))
    play(st, 0, "OP04-082")
    _pick(st, ["x"])
    assert st.player(1).characters == [] and len(st.player(0).trash) == 1


def test_op04_082_kyros_replacement():
    st = match(player(0, LEADER, characters=[ch("k", "OP04-082")], stages=[ch("s", "OP04-096")]),
               player(1, OPP, hand=["OP15-100"]))
    st.player(0).leader_rested = True
    _opp_ko(st, "k")
    _pick(st, ["s"])
    p = st.player(0)
    assert any(c.iid == "k" for c in p.characters) and p.stages[0].rested


def test_op04_082_kyros_rest_leader():
    st = match(player(0, LEADER, characters=[ch("k", "OP04-082")]), player(1, OPP, hand=["OP15-100"]))
    _opp_ko(st, "k")
    _pick(st, ["leader"])
    p = st.player(0)
    assert any(c.iid == "k" for c in p.characters) and p.leader_rested


def test_op04_083_sabo():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP04-083", "V:1:1000", "V:1:1000"], deck=list(DECK),
                      characters=[ch("a", "V:3:4000")]), player(1, OPP, hand=["OP15-100"]))
    play(st, 0, "OP04-083")
    _drain(st)
    assert len(st.player(0).hand) == 2 and len(st.player(0).trash) == 2
    _opp_ko(st, "a")
    assert any(c.iid == "a" for c in st.player(0).characters)


def test_op04_083_sabo_own_effects():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP04-083"], deck=list(DECK),
                      characters=[ch("o", "OP04-079"), ch("d", f"V:2:2000:{DR}")]), player(1, OPP))
    play(st, 0, "OP04-083")
    _drain(st)
    assert _activate(st, "o")
    _pick(st, ["d"])
    assert any(c.iid == "d" for c in st.player(0).characters)


def test_op04_084_stussy():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-084"], deck=["V:2:3000:CP9", "OP04-084", "V:3:3000:CP0"] + DECK),
               player(1, OPP))
    play(st, 0, "OP04-084")
    _drain(st)
    _search_pick(st)
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP04-084", "V:2:3000:CP9"] and sorted(p.trash) == ["OP04-084", "V:3:3000:CP0"]


def test_op04_085_suleiman():
    st = match(player(0, DR_L, don_active=3, don_given=3, hand=["OP04-085"], deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP04-085")
    _pick(st, ["x"])
    from harness import catalog

    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3 and len(st.player(0).trash) == 1
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("s", "OP04-085")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).trash == []


def test_op04_086_chinjao():
    st = match(player(0, LEADER, hand=["V:1:1000", "V:1:2000"], deck=list(DECK), characters=[ch("c", "OP04-086", don_attached=1)]),
               player(1, OPP, characters=[ch("x", "V:3:4000", rested=True)]))
    attack_unblocked(st, 0, "c", "x")
    _drain(st)
    p = st.player(0)
    assert st.player(1).characters == [] and len(p.hand) == 2 and len(p.trash) == 2


def test_op04_086_not_own_on_ko():
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("c", "OP04-086", don_attached=1, rested=True)]), player(1, OPP))
    _ko_by_battle(st, "c")
    _drain(st)
    assert st.player(0).hand == []


def test_op04_087_vanilla():
    assert ready("OP04-087")


def test_op04_088_hajrudin():
    st = match(player(0, LEADER, characters=[ch("h", "OP04-088")]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    assert _activate(st, "h")
    _pick(st, ["x"])
    from harness import catalog

    from battle.engine import effective_character_cost

    assert st.player(0).leader_rested and effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1


def test_op04_089_bartolomeo():
    st = match(player(0, LEADER, characters=[ch("b", "OP04-089")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")


def test_op04_090_luffy():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 7, characters=[ch("l", "OP04-090", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:3:4000")]))
    assert _activate(st, "l")
    _drain(st)
    p = st.player(0)
    assert not _inst(st, 0, "l").rested and p.trash == [] and len(p.deck) == 27
    assert can_attack(st, 0, "l")
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "x"})
    _finish(st)
    st.player(0).characters[0].rested = True
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    act(st, 1, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 0, "l").rested


def test_op04_090_needs_seven():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 6, characters=[ch("l", "OP04-090", rested=True)]), player(1, OPP))
    assert not _activate(st, "l") or _inst(st, 0, "l").rested


def test_op04_091_leo():
    st = match(player(0, DR_L, don_active=1, don_given=1, hand=["OP04-091"], deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:1:2000")]))
    play(st, 0, "OP04-091")
    _pick(st, ["x"])
    p = st.player(0)
    assert st.player(1).characters == [] and p.leader_rested and len(p.trash) == 2


def test_op04_092_rebecca():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-092"], deck=["OP04-092", f"V:2:2000:{DR}", "V:1:1000"] + DECK),
               player(1, OPP))
    play(st, 0, "OP04-092")
    _drain(st)
    _search_pick(st)
    p = st.player(0)
    assert p.hand == [f"V:2:2000:{DR}"] and sorted(p.trash) == ["OP04-092", "V:1:1000"]


def test_op04_093_king_kong_gun():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-093"], trash=["V:1:1000"] * 14,
                      characters=[ch("d", f"V:3:4000:{DR}")]), player(1, OPP))
    play(st, 0, "OP04-093")
    _pick(st, ["d"])
    assert power(st, 0, "d") == 10000 and "double_attack" in keywords(st, 0, "d")
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-093"], trash=["V:1:1000"] * 13,
                      characters=[ch("d", f"V:3:4000:{DR}")]), player(1, OPP))
    play(st, 0, "OP04-093")
    _pick(st, ["d"])
    assert power(st, 0, "d") == 10000 and "double_attack" not in keywords(st, 0, "d")


def test_op04_093_trigger():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP04-093")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op04_094_trueno_bastardo():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP04-094"], trash=["V:1:1000"] * 14),
               player(1, OPP, characters=[ch("x", "V:6:7000")]))
    play(st, 0, "OP04-094")
    _pick(st, ["x"])
    assert st.player(1).characters == []
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP04-094"]),
               player(1, OPP, characters=[ch("x", "V:6:7000"), ch("y", "V:4:5000")]))
    play(st, 0, "OP04-094")
    _to_choice(st)
    assert _options(st) == ["y"]


def test_op04_094_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "OP04-094")
    _pick(st, ["x"])
    assert st.player(1).characters == [] and st.player(0).leader_rested


def test_op04_095_barrier():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-095"], trash=["V:1:1000"] * 14), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-095")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-095"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP04-095")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op04_095_trigger():
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP04-095")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2  # this Event + the discard


def test_op04_096_corrida_coliseum():
    st = match(player(0, DR_L, don_active=4, don_given=4, hand=[f"V:3:5000:{DR}", "V:1:2000"], stages=[ch("s", "OP04-096")]),
               player(1, OPP, characters=[ch("x", "V:3:4000", rested=True)]))
    play(st, 0, f"V:3:5000:{DR}")
    d = st.player(0).characters[0].iid
    from harness import catalog

    from battle.engine import legal_actions

    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a.get("attacker_iid") == d]
    assert [a["target_iid"] for a in acts] == ["x"]
    play(st, 0, "V:1:2000")
    n = st.player(0).characters[1].iid
    assert not can_attack(st, 0, n)


# ---------------------------------------------------------------- yellow
def test_op04_097_otama():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-097"]),
               player(1, OPP, characters=[ch("a", "V:3:4000:Animal"), ch("n", "V:2:3000")]))
    play(st, 0, "OP04-097")
    _to_choice(st)
    assert _options(st) == ["a"]
    _pick(st, ["a"])
    foe = st.player(1)
    assert foe.life[0] == "V:3:4000:Animal" and foe.life_face[0]


def test_op04_098_toko():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-098", f"V:1:1000:{WANO}", f"V:1:1000:{WANO}"],
                      life=["V:1:1000"], deck=["V:2:2000"] + DECK), player(1, OPP))
    play(st, 0, "OP04-098")
    _drain(st)
    p = st.player(0)
    assert len(p.life) == 2 and p.life[0] == "V:2:2000" and p.hand == []


def test_op04_099_olin():
    st = match(player(0, LEADER, life=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP04-099")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-099"]
    st = match(player(0, LEADER, life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "OP04-099")
    _drain(st)
    assert st.player(0).characters == []


def test_op04_099_name():
    from harness import catalog

    from battle.effects import _card_has_name

    assert ready("OP04-099") and catalog("OP04-099")
    assert _card_has_name(catalog("OP04-099"), "Charlotte Linlin")


def test_op04_100_bege_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    take_trigger(st, 0, "OP04-100")
    _pick(st, ["x"])
    assert not can_attack(st, 1, "x")


def test_op04_101_carmel():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP04-101"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP04-101")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op04_101_trigger():
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:2:3000")]))
    take_trigger(st, 0, "OP04-101")
    _pick(st, ["x"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP04-101"] and st.player(1).characters == [] and p.hand == []


def test_op04_102_kinemon():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("k", "OP04-102", rested=True)]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["life:bottom"])
    p = st.player(0)
    assert not _inst(st, 0, "k").rested and len(p.life) == 3 and len(p.hand) == 1


def test_op04_103_hiyori():
    st = match(player(0, WANO_L, don_active=2, don_given=2, hand=["OP04-103"]), player(1, OPP))
    play(st, 0, "OP04-103")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-103")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-103"]


def test_op04_104_sanji():
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP04-104")
    _drain(st)
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP04-104"] and p.hand == []
    assert "blocker" in keywords(st, 0, p.characters[0].iid)


def test_op04_104_needs_hand():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-104")
    _drain(st)
    assert st.player(0).characters == []


def test_op04_105_amande():
    st = match(player(0, LEADER, hand=["V:1:1000", "OP04-113"], characters=[ch("a", "OP04-105")]),
               player(1, OPP, characters=[ch("x", "V:2:3000")]))
    assert _activate(st, "a")
    _to_choice(st)
    assert _options(st) == ["hand:1:OP04-113"]
    _pick(st, ["hand:1:OP04-113", "x"])
    assert _inst(st, 1, "x").rested and st.player(0).trash == ["OP04-113"]


def test_op04_106_bavarois():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("b", "OP04-106", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "b") == 6000
    st = match(player(0, LEADER, characters=[ch("b", "OP04-106", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "b") == 5000
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP04-106")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-106"]


def test_op04_107_vanilla():
    assert ready("OP04-107")


def test_op04_108_moscato():
    st = match(player(0, LEADER, characters=[ch("m", "OP04-108", don_attached=1), ch("n", "OP04-108")]), player(1, OPP))
    assert "banish" in keywords(st, 0, "m") and "banish" not in keywords(st, 0, "n")
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP04-108")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-108"]


def test_op04_109_tonoyasu():
    st = match(player(0, WANO_L, characters=[ch("t", "OP04-109")]), player(1, OPP))
    assert _activate(st, "t")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000 and st.player(0).characters == []


def test_op04_110_pound():
    st = match(player(0, LEADER, characters=[ch("p", "OP04-110", rested=True)]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    assert "blocker" in keywords(st, 0, "p")
    _ko_by_battle(st, "p")
    _pick(st, ["x", "life:bottom"])
    foe = st.player(1)
    assert "V:3:4000" in foe.life and not any(c.iid == "x" for c in foe.characters)


def test_op04_111_hera():
    st = match(player(0, LEADER, characters=[ch("h", "OP04-111"), ch("r", "OP04-113"), ch("o", "OP04-099", rested=True)]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["r", "o"])
    p = st.player(0)
    assert not _inst(st, 0, "o").rested and _inst(st, 0, "h").rested and p.trash == ["OP04-113"]


def test_op04_111_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-111")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-111"]


def test_op04_112_yamato():
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP04-112"], life=["V:1:1000"], deck=["V:2:2000"] + DECK),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:3:4000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP04-112")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    p = st.player(0)
    assert [c.iid for c in st.player(1).characters] == ["y"] and len(p.life) == 2


def test_op04_113_rabiyan():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-113")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP04-113"]


def test_op04_114_vanilla():
    assert ready("OP04-114")


def test_op04_115_gun_modoki():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-115"], characters=[ch("w", f"V:3:4000:{WANO}")]), player(1, OPP))
    play(st, 0, "OP04-115")
    _pick(st, ["life:top", "w"])
    p = st.player(0)
    assert "double_attack" in keywords(st, 0, "w") and len(p.life) == 3 and len(p.hand) == 1


def test_op04_115_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP04-115")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op04_116_diable_jambe():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-116"], life=["V:1:1000"] * 2),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:2:3000")]), turn_seat=1)
    _counter(st, "OP04-116")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 11000 and not any(c.iid == "x" for c in st.player(1).characters)
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP04-116"]),
               player(1, OPP, characters=[ch("x", "V:2:3000")]), turn_seat=1)
    _counter(st, "OP04-116")
    _pick(st, ["leader", "x"])
    assert any(c.iid == "x" for c in st.player(1).characters)


def test_op04_116_trigger():
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP04-116")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op04_117_heavenly_fire():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP04-117"]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP04-117")
    _pick(st, ["x", "life:top"])
    foe = st.player(1)
    assert foe.life[0] == "V:3:4000" and foe.characters == []


def test_op04_117_trigger():
    st = match(player(0, LEADER, hand=["V:2:2000"]), player(1, OPP))
    take_trigger(st, 0, "OP04-117")
    _pick(st, ["life:top", "hand:0:V:2:2000"])
    p = st.player(0)
    assert p.life[0] in {"V:2:2000", "V:1:1000"} and len(p.life) == 4
