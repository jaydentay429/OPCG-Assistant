"""OP-13 black and yellow cards and the three reprint-style 118-120 (OP13-079 to OP13-120) run in script mode."""

from __future__ import annotations

import random

from harness import (
    act,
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
IMU = "OP13-079"
EGG_L = "VL:5000:Egghead"
TRASH10 = ["V:1:1000"] * 10


def _attack(st, attacker, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def iid_of_card(st, cid, seat=0):
    return next(c.iid for c in st.player(seat).characters if c.card_id == cid)


def test_all_op13_079_120_ready():
    for n in range(79, 121):
        assert ready(f"OP13-{n:03d}"), n


def test_op13_079_imu_start_stage_and_deck_rule():
    from battle.engine import start_match, validate_battle_deck

    cards = {"OP13-099": 1, "OP13-085": 4, "OP13-087": 4, "OP13-088": 4, "OP13-090": 4, "OP13-093": 4, "OP13-094": 4, "OP13-095": 4,
             "OP13-086": 4, "OP13-092": 4, "OP13-096": 4, "OP13-089": 4, "OP13-083": 4, "OP13-080": 1}
    assert sum(cards.values()) == 50
    assert validate_battle_deck(IMU, cards, catalog) is None
    assert validate_battle_deck(IMU, dict(cards, **{"OP13-096": 3, "OP13-097": 1}), catalog) is None
    bad = dict(cards, **{"OP13-096": 3, "EB04-060": 1})
    if catalog("EB04-060").get("card_type_en") == "Event" and int(catalog("EB04-060").get("cost") or 0) >= 2:
        assert validate_battle_deck(IMU, bad, catalog)
    p0 = {"leader_card_id": IMU, "cards": cards, "user_id": "a"}
    p1 = {"leader_card_id": "OP14-020", "cards": {"V:1:1000": 50}, "user_id": "b"}
    st = start_match("T", p0, p1, catalog, rng=random.Random(3))
    p = st.player(0)
    # Q&A Q1065: up to 1, chosen from the deck before the opening hands are drawn.
    assert not p.hand and not st.player(1).hand and st.pending_choice.seat == 0
    choose(st, 0, st.pending_choice.options[0])
    assert len(p.hand) == len(st.player(1).hand) == 5 and st.mulligan_seat == st.first_seat
    assert [s.card_id for s in p.stages] == ["OP13-099"] and len(p.deck) + len(p.hand) == 49


def test_op13_079_imu_activate():
    st = match(player(0, IMU, hand=["V:1:1000"]), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _drain(st)
    assert st.player(0).trash == ["V:1:1000"] and len(st.player(0).hand) == 1
    assert not _activate(st, "leader")
    st = match(player(0, IMU, characters=[ch("c", "V:1:1000:Celestial Dragons")]), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "opt:0")
    _drain(st)
    assert _ids(st, 0) == [] and len(st.player(0).hand) == 1


def test_op13_080_nusjuro():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 7, characters=[ch("n", "OP13-080", summoning_sick=True)]),
               player(1, OPP, characters=[ch("x", "V:3:5000")], don_active=6, don_given=6, hand=["OP13-091"]))
    assert "rush" in keywords(st, 0, "n") and can_attack(st, 0, "n")
    st.player(0).trash = TRASH10
    _attack(st, "n")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000
    st = match(player(0, LEADER, trash=["V:1:1000"] * 7, characters=[ch("n", "OP13-080")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _drain(st)
    assert _ids(st, 0) == ["n"]


def test_op13_081_koala():
    from battle.engine import effective_character_cost

    st = match(player(0, "VL:5000:Revolutionary Army", don_rested=1, don_given=1, trash=["V:1:1000"], characters=[ch("k", "OP13-081")]),
               player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "k"), catalog) == 8
    assert _activate(st, "k")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1 and st.player(0).trash == [] and st.player(0).deck[-1] == "V:1:1000"
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("k", "OP13-081")]), player(1, OPP))
    assert not _activate(st, "k")  # no card in the trash to pay with
    assert st.player(0).leader_don == 0


def test_op13_082_five_elders():
    fe = ["V:5:5000:Five Elders:A", "V:5:5000:Five Elders:B", "V:5:5000:Five Elders:B"]
    st = match(player(0, IMU, don_active=1, don_given=1, hand=["V:1:1000"], trash=fe, characters=[ch("f", "OP13-082"), ch("o", "V:1:1000")]),
               player(1, OPP))
    assert _activate(st, "f")
    for _ in range(10):
        _to_choice(st)
        if st.pending_choice is None:
            break
        choose(st, 0, st.pending_choice.options[0])
    names = sorted(_cids(st, 0))
    assert names == ["V:5:5000:Five Elders:A", "V:5:5000:Five Elders:B"]
    assert "OP13-082" in st.player(0).trash and "V:1:1000" in st.player(0).trash


def test_op13_083_saturn():
    deck = ["V:1:1000:Five Elders", "V:2:2000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=4, don_given=4, deck=deck), player(1, OPP))
    play(st, 0, "OP13-083")
    _drain(st)
    assert _search_options(st) == ["V:1:1000:Five Elders"]
    _search_pick(st)


def test_op13_084_ju_peter():
    st = match(player(0, LEADER, trash=TRASH10, characters=[ch("j", "OP13-084"), ch("f", "OP13-082"), ch("n", "V:1:1000")]), player(1, OPP))
    assert power(st, 0, "j") == 7000 and power(st, 0, "f") == 7000 and power(st, 0, "n") == 1000
    st.turn_seat = 1
    assert power(st, 0, "f") == 12000


def test_op13_085_vanilla():
    assert ready("OP13-085")


def test_op13_086_shalria():
    deck = ["V:1:1000:Celestial Dragons:Saint Shalria", "V:2:2000:Celestial Dragons", "V:3:3000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:5:5000"], deck=deck), player(1, OPP))
    play(st, 0, "OP13-086")
    _drain(st)
    assert _search_options(st) == ["V:2:2000:Celestial Dragons"]
    _search_pick(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 3 and p.deck == ["V:9:9000"]


def test_op13_087_charlos():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP13-087")
    _drain(st)
    assert len(st.player(0).trash) == 1 and "blocker" in keywords(st, 0, iid_of_card(st, "OP13-087"))


def test_op13_088_vanilla():
    assert ready("OP13-088")


def test_op13_089_warcury():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 7, characters=[ch("w", "OP13-089")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "w")
    st = match(player(0, LEADER, characters=[ch("w", "OP13-089", rested=True)]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "w")
    _ko_by_battle(st, "w")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op13_090_vanilla():
    assert ready("OP13-090")


def test_op13_091_mars():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:5000")]))
    play(st, 0, "OP13-091")
    _to_choice(st)
    choose(st, 0, st.pending_choice.options[0])
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_op13_092_mjosgard():
    st = match(player(0, LEADER, don_active=2, don_given=2, life=["V:1:1000"] * 3, trash=["VS:1:Mary Geoise", "VS:2:Mary Geoise"]), player(1, OPP))
    play(st, 0, "OP13-092")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["VS:1:Mary Geoise"]
    st = match(player(0, LEADER, don_active=2, don_given=2, life=["V:1:1000"] * 4, trash=["VS:1:Mary Geoise"]), player(1, OPP))
    play(st, 0, "OP13-092")
    _drain(st)
    assert st.player(0).stages == []


def test_op13_093_morgans():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP13-093")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2


def test_op13_094_york():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("c", "V:1:1000:Celestial Dragons"), ch("n", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP13-094")
    _to_choice(st)
    assert "n" not in _options(st)
    _pick(st, ["c"])
    assert power(st, 0, "c") == 3000


def test_op13_095_rosward():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:2:3000"), ch("z", "V:4:3000")]))
    play(st, 0, "OP13-095")
    _to_choice(st)
    choose(st, 0, st.pending_choice.options[0])
    _pick(st, ["x", "y"])
    assert _ids(st, 1) == ["z"]
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"], characters=[ch("o", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "OP13-095")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_op13_096_event():
    deck = ["V:1:1000:Celestial Dragons", "V:2:2000", "V:3:3000", "V:9:9000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP13-096")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:1:1000:Celestial Dragons"] and st.player(0).deck == ["V:9:9000"]
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP13-096")
    _drain(st)
    _search_pick(st)
    assert "V:1:1000:Celestial Dragons" in st.player(0).hand


def test_op13_097_event():
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("c", "V:1:1000:Celestial Dragons")]),
               player(1, OPP, characters=[ch("x", "V:6:7000")]))
    play(st, 0, "OP13-097")
    _drain(st)
    assert _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("x", "V:6:7000")]))
    play(st, 0, "OP13-097")
    _drain(st)
    assert _ids(st, 1) == ["x"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP13-097"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-097")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op13_098_event():
    st = match(player(0, IMU, don_active=2, don_given=2), player(1, OPP, stages=[ch("s", "VS:7")]))
    play(st, 0, "OP13-098")
    _drain(st)
    assert st.player(1).stages == []
    st = match(player(0, IMU, don_active=2, don_given=2), player(1, OPP, stages=[ch("s", "VS:6")]))
    play(st, 0, "OP13-098")
    _drain(st)
    assert len(st.player(1).stages) == 1
    st = match(player(0, IMU, don_active=1, don_given=1, hand=["OP13-098"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP13-098")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000


def test_op13_099_empty_throne():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 19, stages=[ch("t", "OP13-099")]), player(1, OPP))
    assert power(st, 0, "leader") == 6000
    st.turn_seat = 1
    assert power(st, 0, "leader") == 5000
    fe5 = "V:5:5000:Five Elders"
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=[fe5, "V:6:6000:Five Elders"], stages=[ch("t", "OP13-099")]), player(1, OPP))
    assert _activate(st, "t")
    _to_choice(st)
    assert all(fe5 in o for o in _options(st))
    _drain(st)
    assert fe5 in _cids(st, 0) and st.player(0).don_active == 2


def test_op13_100_bonney_leader():
    st = match(player(0, "OP13-100", don_active=3, don_given=5, don_rested=2, hand=["EB03-054"]), player(1, OPP))
    play(st, 0, "EB03-054")
    for _ in range(10):
        if st.pending_effect is not None and "life" in str(st.pending_effect.ops).lower() and "trash_life" in str(st.pending_effect.ops):
            act(st, 0, {"type": "confirm_effect", "accept": False})
            continue
        if st.pending_effect is not None:
            act(st, 0, {"type": "confirm_effect", "accept": True})
            continue
        if st.pending_choice is not None:
            choose(st, 0, "leader" if "leader" in st.pending_choice.options else st.pending_choice.options[0])
            continue
        break
    assert st.player(0).leader_don == 2


def test_op13_101_vanilla():
    assert ready("OP13-101")


def test_op13_102_edison():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("e", "OP13-102")]),
               player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "e")
    _pick(st, ["x"])
    assert len(st.player(0).hand) == 1 and _inst(st, 1, "x").rested and "e" not in _ids(st, 0)
    st = match(player(0, LEADER, life=["V:1:1000"] * 4, characters=[ch("e", "OP13-102")]), player(1, OPP, life=["V:1:1000"] * 3))
    assert not _activate(st, "e")
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "OP13-102")
    _pick(st, ["x"])
    assert len(st.player(0).hand) == 1 and _inst(st, 1, "x").rested


def test_op13_103_vanilla():
    assert ready("OP13-103")


def test_op13_104_hiyori():
    st = match(player(0, LEADER, hand=["V:1:1000"], life=["V:1:1000"] * 2, characters=[ch("h", "OP13-104", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "h")
    _ko_by_battle(st, "h")
    _drain(st)
    assert len(st.player(0).life) == 3 and st.player(0).hand == []


def test_op13_105_momonosuke():
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP13-105")
    _to_choice(st)
    assert st.pending_search is not None and sorted(st.pending_search.revealed) == ["V:1:1000", "V:2:2000"]
    _search_pick(st)
    assert sorted(st.player(0).life) == ["V:1:1000", "V:2:2000"]


def test_op13_106_conney():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP13-106")
    _drain(st)
    c = iid_of_card(st, "OP13-106")
    assert "blocker" not in keywords(st, 0, c)
    st = match(player(0, LEADER, characters=[ch("c", "OP13-106")]), player(1, OPP))
    take_trigger(st, 0, "OP13-020")
    _drain(st)
    assert "blocker" in keywords(st, 0, "c")


def test_op13_107_vanilla():
    assert ready("OP13-107")


def test_op13_108_bonney():
    st = match(player(0, EGG_L, don_active=9, don_given=9), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "OP13-108")
    _drain(st)
    b = iid_of_card(st, "OP13-108")
    assert can_attack(st, 0, b) and len(st.player(1).hand) == 1 and len(st.player(1).life) == 2
    st = match(player(0, LEADER, don_active=9, don_given=9), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "OP13-108")
    _drain(st)
    assert st.player(1).hand == []
    st = match(player(0, LEADER, life=[]), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    take_trigger(st, 0, "OP13-108")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op13_109_bonney():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, life_face=[False, False], characters=[ch("b", "OP13-109")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["b"])
    assert _ids(st, 0) == ["b"] and st.player(0).life_face[0]
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, life_face=[True, False], characters=[ch("b", "OP13-109")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["b"])
    assert _ids(st, 0) == []
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP13-109")
    _drain(st)
    assert len(st.player(0).hand) == 2 and sorted(st.player(0).trash) == ["OP13-109", "V:1:1000"]


def test_op13_110_stussy():
    st = match(player(0, EGG_L, don_active=7, don_given=7, hand=["EB03-054", "V:3:3000"]), player(1, OPP))
    play(st, 0, "OP13-110")
    _to_choice(st)
    assert all("EB03-054" in o for o in _options(st))
    choose(st, 0, _options(st)[0])
    assert "EB03-054" in _cids(st, 0)


def test_op13_111_vanilla():
    assert ready("OP13-111")


def test_op13_112_vegapunk():
    st = match(player(0, LEADER, leader_don=1, characters=[ch("v", "OP13-112"), ch("o", "V:1:1000", don_attached=1)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "v")
    st = match(player(0, LEADER, leader_don=1, characters=[ch("v", "OP13-112")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "v")


def test_op13_113_lilith():
    deck = ["EB03-054", "OP13-113", "V:1:1000", "V:2:2000", "V:3:3000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP13-113")
    _drain(st)
    assert _search_options(st) == ["EB03-054"]
    _search_pick(st)
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP13-113")
    _drain(st)
    _search_pick(st)
    assert "EB03-054" in st.player(0).hand and "OP13-113" not in _cids(st, 0)


def test_op13_114_s_snake():
    st = match(player(0, LEADER, don_active=4, don_given=4, life=["V:1:1000"] * 2, life_face=[False, False]),
               player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP13-114")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000 and st.player(0).life_face[0]
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP13-114")
    _drain(st)
    assert "OP13-114" in _cids(st, 0)


def test_op13_115_event():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP13-115"]), player(1, OPP, leader_don=1, life=["V:1:1000"] * 2), turn_seat=1)
    _counter(st, "OP13-115")
    _pick(st, ["leader", "leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP13-115"]), player(1, OPP, leader_don=1, life=["V:1:1000"] * 3), turn_seat=1)
    _counter(st, "OP13-115")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP13-115")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op13_116_event():
    deck = ["V:1:1000:Supernovas", "VE:1:Supernovas", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP13-116")
    _drain(st)
    assert _search_options(st) == ["V:1:1000:Supernovas"]
    _search_pick(st)
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP13-116")
    _drain(st)
    _search_pick(st)
    assert "V:1:1000:Supernovas" in st.player(0).hand


def test_op13_117_event():
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"], life_face=[False]),
               player(1, OPP, characters=[ch("x", "V:6:7000"), ch("y", "V:7:7000")]))
    play(st, 0, "OP13-117")
    _to_choice(st)
    assert _options(st) == ["life:top"]
    choose(st, 0, "life:top")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP13-117")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op13_118_luffy():
    st = match(player(0, LEADER, don_active=6, don_given=10, don_rested=4, hand=["V:5:5000"]), player(1, OPP))
    play(st, 0, "OP13-118")
    _drain(st)
    assert st.player(0).don_active == 4
    assert not any(a["type"] == "play_card" for a in legal_actions(st, 0, catalog))
    assert "double_attack" in keywords(st, 0, iid_of_card(st, "OP13-118"))
    st = match(player(0, "OP14-020", don_active=11, don_given=11, hand=["V:5:5000"]), player(1, OPP))
    play(st, 0, "OP13-118")
    _drain(st)
    assert any(a["type"] == "play_card" for a in legal_actions(st, 0, catalog))


def test_op13_119_ace():
    st = match(player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("a", "OP13-119", summoning_sick=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "a")
    st = match(player(0, LEADER, don_active=6, don_given=7, don_rested=1),
               player(1, OPP, hand=["V:4:4000"], characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP13-119")
    _pick(st, ["leader", "x"])
    _drain(st)
    assert st.player(0).leader_don == 1 and "V:4:4000" in _cids(st, 1) and "V:5:5000" in st.player(1).hand


def test_op13_120_sabo():
    from battle.engine import effective_character_cost

    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("s", "OP13-120"), ch("o", "V:9:9000")]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["o", "leader"])
    assert effective_character_cost(st, 0, _inst(st, 0, "o"), catalog) == 11 and st.player(0).leader_don == 1
    assert not _activate(st, "s")
