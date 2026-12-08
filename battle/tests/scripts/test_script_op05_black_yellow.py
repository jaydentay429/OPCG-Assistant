"""OP-05 black and yellow cards (leader 098; OP05-079 to OP05-117) run in script mode."""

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
    _inst,
    _ko_by_battle,
    _options,
    _pick,
    _search_pick,
)

LEADER = "VL:5000"
OPP = "VL:5000"
CD = "Celestial Dragons"
SI = "Sky Island"
DECK = ["V:1:5000"] * 10


def test_all_op05_black_yellow_ready():
    for n in range(79, 118):
        assert ready(f"OP05-{n:03d}"), n


def _cost(st, seat, iid):
    from battle.engine import effective_character_cost

    return effective_character_cost(st, seat, _inst(st, seat, iid), catalog)


# ---------------------------------------------------------------- leader
def test_op05_098_enel_leader():
    st = match(player(0, "OP05-098", life=["V:1:1000"], hand=["V:2:2000"], deck=["V:9:9000", *DECK]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    act(st, 0, {"type": "pass_counter"})
    _pick(st, ["hand:0:V:2:2000"])
    p = st.player(0)
    assert p.life == ["V:9:9000"] and len(p.hand) == 1 and len(p.trash) == 1


# ---------------------------------------------------------------- black
def test_op05_079_viola():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-079"]),
               player(1, OPP, trash=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]))
    play(st, 0, "OP05-079")
    _drain(st)
    assert len(st.player(1).trash) == 1 and len(st.player(1).deck) == 23


def test_op05_080_elizabello():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 20, characters=[ch("e", "OP05-080")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "e", "target_iid": "leader"})
    _drain(st)
    p = st.player(0)
    assert p.trash == [] and len(p.deck) == 40 and power(st, 0, "e") == 15000 and "double_attack" in keywords(st, 0, "e")


def test_op05_080_needs_20():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 19, characters=[ch("e", "OP05-080")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "e", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).trash) == 19 and power(st, 0, "e") == 5000


def test_op05_081_toy_soldier():
    st = match(player(0, LEADER, characters=[ch("t", "OP05-081")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "t")
    _pick(st, ["x"])
    assert _cost(st, 1, "x") == 1 and "OP05-081" in st.player(0).trash


def test_op05_082_shirahoshi():
    st = match(player(0, LEADER, trash=["V:1:1000", "V:2:2000"], characters=[ch("s", "OP05-082")]),
               player(1, OPP, hand=["V:1:1000"] * 6))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).trash == [] and len(st.player(1).hand) == 5
    st = match(player(0, LEADER, trash=["V:1:1000", "V:2:2000"], characters=[ch("s", "OP05-082")]),
               player(1, OPP, hand=["V:1:1000"] * 5))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).trash == [] and len(st.player(1).hand) == 5


def test_op05_083_vanilla():
    assert ready("OP05-083")


def test_op05_084_charlos():
    st = match(player(0, LEADER, characters=[ch("c", "OP05-084")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _cost(st, 1, "x") == 1
    st.player(0).characters.append(ch("o", "V:1:1000"))
    assert _cost(st, 1, "x") == 5
    st = match(player(0, LEADER, characters=[ch("c", "OP05-084")]), player(1, OPP, characters=[ch("x", "V:5:5000")]), turn_seat=1)
    assert _cost(st, 1, "x") == 5


def test_op05_085_cobra():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-085"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP05-085")
    _drain(st)
    p = st.player(0)
    assert len(p.trash) == 1 and "blocker" in keywords(st, 0, p.characters[0].iid)


def test_op05_086_vivi():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 10, characters=[ch("v", "OP05-086")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "v")
    st.player(0).trash.pop()
    assert "blocker" not in keywords(st, 0, "v")


def test_op05_087_hakuba():
    st = match(player(0, LEADER, characters=[ch("h", "OP05-087", don_attached=1), ch("o", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    _pick(st, ["o", "x"])
    assert not any(c.iid == "o" for c in st.player(0).characters) and _cost(st, 1, "x") == 0


def test_op05_088_mansherry():
    st = match(player(0, LEADER, don_active=1, don_given=1, trash=["V:1:1000", "V:2:2000", "V:4:4000"], characters=[ch("m", "OP05-088")]),
               player(1, OPP))
    assert _activate(st, "m")
    _pick(st, ["don", "trash:0:V:1:1000", "trash:0:V:2:2000", "trash:0:V:4:4000"])
    p = st.player(0)
    assert p.hand == ["V:4:4000"] and p.trash == []


def test_op05_089_mjosgard():
    st = match(player(0, LEADER, don_active=1, don_given=1, trash=["V:1:1000", "V:2:2000"],
                      characters=[ch("m", "OP05-089"), ch("o", "V:3:3000")]), player(1, OPP))
    assert _activate(st, "m")
    _pick(st, ["don", "o", "trash:0:V:1:1000"])
    p = st.player(0)
    assert p.hand == ["V:1:1000"] and _inst(st, 0, "o").rested


def test_op05_090_riku():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP05-090"], characters=[ch("d", "V:3:3000:Dressrosa")]), player(1, OPP))
    play(st, 0, "OP05-090")
    _pick(st, ["d"])
    assert power(st, 0, "d") == 5000
    st = match(player(0, LEADER, characters=[ch("r", "OP05-090", rested=True), ch("d", "V:3:3000:Dressrosa")]), player(1, OPP))
    _ko_by_battle(st, "r")
    _pick(st, ["d"])
    assert power(st, 0, "d") == 5000


def test_op05_091_rebecca():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP05-091"], trash=["OP05-079", "OP05-087"]), player(1, OPP))
    play(st, 0, "OP05-091")
    _pick(st, ["trash:1:OP05-087"])
    p = st.player(0)
    assert "OP05-087" in p.hand
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP05-091", "OP05-082"], trash=["OP05-087"]), player(1, OPP))
    play(st, 0, "OP05-091")
    _pick(st, ["trash:0:OP05-087", "hand:0:OP05-082"])
    p = st.player(0)
    sh = next(c for c in p.characters if c.card_id == "OP05-082")
    assert sh.rested


def test_op05_092_rosward():
    st = match(player(0, LEADER, characters=[ch("r", "OP05-092")]), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    assert _cost(st, 1, "x") == 1


def test_op05_093_lucci():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP05-093"], trash=["V:1:1000"] * 3),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:1:1000"), ch("z", "V:3:3000")]))
    play(st, 0, "OP05-093")
    _pick(st, ["x", "y"])
    assert [c.iid for c in st.player(1).characters] == ["z"] and st.player(0).trash == []


def test_op05_094_patchwork():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-094"]), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True)]))
    play(st, 0, "OP05-094")
    _pick(st, ["x", "x"])
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.turn_seat == 1 and _inst(st, 1, "x").rested


def test_op05_094_trigger():
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP05-094")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2


def test_op05_095_dragon_claw():
    st = match(player(0, LEADER, hand=["OP05-095"], trash=["V:1:1000"] * 15),
               player(1, OPP, characters=[ch("x", "V:3:9000"), ch("y", "V:4:4000")]), turn_seat=1)
    st.player(0).don_active = 2
    _counter(st, "OP05-095")
    _pick(st, ["leader", "y"])
    assert power(st, 0, "leader") == 9000 and [c.iid for c in st.player(1).characters] == ["x"]


def test_op05_096_bid_ko_and_draw():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-096"], deck=list(DECK), characters=[ch("c", f"V:3:0:{CD}")]),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "OP05-096")
    _pick(st, ["opt:0", "x"])
    assert st.player(1).characters == [] and len(st.player(0).hand) == 1


def test_op05_096_bid_life():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-096"], deck=list(DECK)),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    life0 = len(st.player(1).life)
    play(st, 0, "OP05-096")
    _pick(st, ["opt:2", "x"])
    assert st.player(1).characters == [] and len(st.player(1).life) == life0 + 1 and st.player(0).hand == []


def test_op05_096_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    take_trigger(st, 0, "OP05-096")
    _pick(st, ["opt:1", "x"])
    assert st.player(1).hand[-1] == "V:6:6000"


def test_op05_097_mary_geoise():
    from battle.engine import effective_play_cost

    st = match(player(0, LEADER, hand=[f"V:3:3000:{CD}", f"V:1:1000:{CD}", "V:3:3000"]), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP05-097"))
    assert effective_play_cost(st, 0, f"V:3:3000:{CD}", catalog) == 2
    assert effective_play_cost(st, 0, f"V:1:1000:{CD}", catalog) == 1
    assert effective_play_cost(st, 0, "V:3:3000", catalog) == 3


# ---------------------------------------------------------------- yellow
def test_op05_099_amazon_opponent_trashes_life():
    st = match(player(0, LEADER, characters=[ch("a", "OP05-099")]), player(1, OPP), turn_seat=1)
    life1 = len(st.player(1).life)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st) if st.pending_effect is None else act(st, 0, {"type": "confirm_effect", "accept": True}) if False else None
    for _ in range(6):
        if st.pending_effect is not None:
            from harness import confirm

            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            if pc.seat == 1 and "opt:0" in pc.options:
                choose(st, 1, "opt:0")
            else:
                choose(st, pc.seat, pc.options[0])
        else:
            break
    assert len(st.player(1).life) == life1 - 1 and _inst(st, 0, "a").rested and power(st, 1, "leader") == 5000


def test_op05_099_amazon_power():
    st = match(player(0, LEADER, characters=[ch("a", "OP05-099")]), player(1, OPP), turn_seat=1)
    life1 = len(st.player(1).life)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["opt:1", "leader"])
    assert len(st.player(1).life) == life1 and power(st, 1, "leader") == 3000


def test_op05_100_enel():
    st = match(player(0, LEADER, characters=[ch("e", "OP05-100", rested=True)]), player(1, OPP))
    life0 = len(st.player(0).life)
    _ko_by_battle(st, "e")
    _drain(st)
    p = st.player(0)
    assert any(c.iid == "e" for c in p.characters) and len(p.life) == life0 - 1 and len(p.trash) == 1
    assert "rush" in keywords(st, 0, "e")


def test_op05_100_negated_by_luffy():
    st = match(player(0, LEADER, characters=[ch("e", "OP05-100", rested=True), ch("l", "V:5:5000::Monkey.D.Luffy")]), player(1, OPP))
    _ko_by_battle(st, "e")
    _drain(st)
    assert not any(c.iid == "e" for c in st.player(0).characters)


def test_op05_101_ohm():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP05-101"],
                      deck=["OP05-110", "V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000", *DECK]), player(1, OPP))
    play(st, 0, "OP05-101")
    _search_pick(st, ["OP05-110"])
    _pick(st, ["hand:0:OP05-110"])
    p = st.player(0)
    assert sorted(c.card_id for c in p.characters) == ["OP05-101", "OP05-110"]
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("o", "OP05-101")]), player(1, OPP))
    assert power(st, 0, "o") == 6000


def test_op05_102_gedatsu():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP05-102"]),
               player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "OP05-102")
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_op05_103_kotori():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-103"], characters=[ch("h", "OP05-111")]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP05-103")
    _pick(st, ["x"])
    assert st.player(1).characters == []
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-103"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP05-103")
    _drain(st)
    assert len(st.player(1).characters) == 1


def test_op05_104_conis():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-104", "V:9:9000"], deck=list(DECK)), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP05-117"))
    play(st, 0, "OP05-104")
    _pick(st, ["s", "hand:0:V:9:9000"])
    p = st.player(0)
    assert p.stages == [] and p.deck[-1] == "OP05-117" and p.trash == ["V:9:9000"] and len(p.hand) == 1


def test_op05_105_satori_trigger():
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP05-105")
    _pick(st, ["hand:0:V:1:1000"])
    assert [c.card_id for c in st.player(0).characters] == ["OP05-105"]


def test_op05_106_shura():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-106"],
                      deck=["OP05-106", f"V:3:3000:{SI}", "V:1:1000", "V:2:2000", "V:4:4000", *DECK]), player(1, OPP))
    play(st, 0, "OP05-106")
    _search_pick(st, [f"V:3:3000:{SI}"])
    assert st.player(0).hand == [f"V:3:3000:{SI}"]


def test_op05_106_trigger():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP05-106")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP05-106"]


def test_op05_107_spacey():
    st = match(player(0, "OP05-060", don_active=3, don_given=3, characters=[ch("s", "OP05-107")]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert power(st, 0, "s") == 6000


def test_op05_108_vanilla():
    assert ready("OP05-108")


def test_op05_109_pagaya():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=list(DECK), characters=[ch("p", "OP05-109")]), player(1, OPP))
    take_trigger(st, 0, "OP05-094")
    _drain(st)
    p = st.player(0)
    assert len(p.trash) >= 4  # trigger: draw 2 trash 1, Pagaya: draw 2 trash 2


def test_op05_110_vanilla():
    assert ready("OP05-110")


def test_op05_111_hotori():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP05-111", "OP05-103"]),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:3:3000")]))
    life1 = len(st.player(1).life)
    play(st, 0, "OP05-111")
    _pick(st, ["hand:0:OP05-103", "x"])
    assert st.player(1).characters == [] and len(st.player(1).life) == life1 + 1
    assert "OP05-103" in [c.card_id for c in st.player(0).characters]


def test_op05_112_mckinley():
    st = match(player(0, LEADER, hand=[f"V:1:1000:{SI}"], characters=[ch("m", "OP05-112", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "m")
    _pick(st, [f"hand:0:V:1:1000:{SI}"])
    assert [c.card_id for c in st.player(0).characters] == [f"V:1:1000:{SI}"]


def test_op05_113_yama():
    st = match(player(0, LEADER, characters=[ch("y", "OP05-113")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "y")


def test_op05_114_el_thor():
    st = match(player(0, LEADER, hand=["OP05-114"]), player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP05-114")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, hand=["OP05-114"]), player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP05-114")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op05_114_trigger():
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 4, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP05-114")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_115_amaru():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-115"], life=["V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "OP05-115")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 8000 and _inst(st, 1, "x").rested


def test_op05_115_trigger():
    st = match(player(0, LEADER, life=["V:1:1000"], hand=["V:1:1000", "V:2:2000"], deck=["V:9:9000", *DECK]), player(1, OPP))
    take_trigger(st, 0, "OP05-115")
    _pick(st, ["hand:0:V:1:1000", "hand:0:V:2:2000"])
    p = st.player(0)
    assert p.life[0] == "V:9:9000" and p.hand == []


def test_op05_116_hino_bird_zap():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP05-116"]),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP05-116")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_116_trigger():
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 4, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP05-116")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op05_117_upper_yard():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP05-117"],
                      deck=[f"V:3:3000:{SI}", "V:1:1000", "V:2:2000", "V:4:4000", "V:5:5000", *DECK]), player(1, OPP))
    play(st, 0, "OP05-117")
    _search_pick(st, [f"V:3:3000:{SI}"])
    assert st.player(0).hand == [f"V:3:3000:{SI}"]
