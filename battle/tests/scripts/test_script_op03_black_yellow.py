"""OP-03 black and yellow cards (leaders 076, 077, 099; OP03-078 to OP03-121, 123) run in script mode."""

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
CP9 = "CP9"
CP_L = f"VL:5000:{CP9}"
BMP = "Big Mom Pirates"
BMP_L = f"VL:5000:{BMP}"
LUCCI = "OP03-076"
LINLIN = "OP03-077"
KATAKURI = "OP03-099"
DECK = ["V:1:5000"] * 20


def test_all_op03_black_yellow_ready():
    for n in [*range(76, 122), 123]:
        assert ready(f"OP03-{n:03d}"), n


def _attack(st, attacker, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


# ---------------------------------------------------------------- leaders
def test_op03_076_lucci_leader():
    st = match(player(0, LUCCI, leader_rested=True, don_active=2, hand=["V:1:1000", "V:1:2000", "OP03-097"]),
               player(1, OPP, characters=[ch("x", "V:0:1000"), ch("y", "V:0:1000")]))
    play(st, 0, "OP03-096")
    _pick(st, ["opt:0", "x", "V:1:1000", "V:1:2000"])
    p = st.player(0)
    assert not p.leader_rested and p.hand == ["OP03-097"]


def test_op03_076_lucci_leader_decline_keeps_once():
    st = match(player(0, LUCCI, leader_rested=True, don_active=4, hand=["V:1:1000", "V:1:2000"]),
               player(1, OPP, characters=[ch("x", "V:0:1000"), ch("y", "V:0:1000")]))
    play(st, 0, "OP03-096")
    choose(st, 0, "opt:0")
    choose(st, 0, "x")
    from harness import confirm

    confirm(st, 0, False)
    assert st.player(0).leader_rested and len(st.player(0).hand) == 2
    st.player(0).don_active = 2
    play(st, 0, "OP03-096")
    _pick(st, ["opt:0", "y", "V:1:1000", "V:1:2000"])
    assert not st.player(0).leader_rested and st.player(0).hand == []
    st.player(0).leader_rested = True
    st.player(0).hand = ["V:1:1000", "V:1:2000"]
    st.player(1).characters.append(ch("z", "V:0:1000"))
    st.player(0).don_active = 2
    play(st, 0, "OP03-096")
    _pick(st, ["opt:0", "z"])
    assert st.player(0).leader_rested and len(st.player(0).hand) == 2


def test_op03_077_linlin_leader():
    st = match(player(0, LINLIN, leader_don=2, don_active=2, deck=list(DECK), hand=["V:1:1000"], life=["V:1:1000"]), player(1, OPP))
    _attack(st, "leader")
    _drain(st)
    p = st.player(0)
    assert len(p.life) == 2 and p.hand == [] and p.don_active == 0
    st = match(player(0, LINLIN, leader_don=2, don_active=2, deck=list(DECK), hand=["V:1:1000"], life=["V:1:1000"] * 2),
               player(1, OPP))
    _attack(st, "leader")
    _drain(st)
    assert len(st.player(0).life) == 2


def test_op03_099_katakuri_leader():
    st = match(player(0, KATAKURI, leader_don=1, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    _attack(st, "leader")
    _pick(st, ["life_owner:self"])
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, KATAKURI, leader_don=1, life=[]), player(1, OPP, life=[]))
    _attack(st, "leader")
    _drain(st)
    assert power(st, 0, "leader") == 7000


# ---------------------------------------------------------------- black
def test_op03_078_issho():
    st = match(player(0, LEADER, characters=[ch("i", "OP03-078", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 2
    st = match(player(0, LEADER, don_active=8), player(1, OPP, hand=["V:1:1000"] * 6))
    play(st, 0, "OP03-078")
    _drain(st)
    assert len(st.player(1).hand) == 4
    st = match(player(0, LEADER, don_active=8), player(1, OPP, hand=["V:1:1000"] * 5))
    play(st, 0, "OP03-078")
    _drain(st)
    assert len(st.player(1).hand) == 5


def test_op03_079_vergo():
    st = match(player(0, LEADER, characters=[ch("v", "OP03-079", rested=True, don_attached=1)]), player(1, OPP))
    _ko_by_battle(st, "v")
    assert st.player(0).characters
    st = match(player(0, LEADER, characters=[ch("v", "OP03-079", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "v")
    assert not st.player(0).characters


def test_op03_080_kaku():
    st = match(player(0, LEADER, don_active=5, trash=["OP03-087", "OP03-082", "V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-080")
    _pick(st, [])
    _drain(st)
    assert not st.player(1).characters and st.player(0).trash == ["V:1:1000"]


def test_op03_080_kaku_cp_includes():
    st = match(player(0, LEADER, don_active=5, trash=["OP03-084", "OP03-093", "V:1:1000:Navy"]),
               player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-080")
    _drain(st)
    assert not st.player(1).characters  # {CP6} and {CP7} are types including "CP"


def test_op03_081_kalifa():
    st = match(player(0, LEADER, don_active=4, deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP03-081")
    _pick(st, ["x"])
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1 and len(st.player(0).trash) == 2


def test_op03_082_vanilla():
    assert ready("OP03-082")


def test_op03_083_corgy():
    deck = ["A:1", "B:1", "C:1", "D:1", "E:1"]
    deck = ["V:1:1000:a", "V:1:1000:b", "V:1:1000:c", "V:1:1000:d", "V:1:1000:e", "V:1:1000:f"] + DECK
    st = match(player(0, LEADER, don_active=1, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP03-083")
    _search_pick(st, ["V:1:1000:a", "V:1:1000:b"])
    p = st.player(0)
    assert sorted(p.trash) == ["V:1:1000:a", "V:1:1000:b"] and p.deck[0] == "V:1:1000:f" and p.hand == []


def test_op03_084_vanilla():
    assert ready("OP03-084") and ready("OP03-085") and ready("OP03-087")


def test_op03_085_vanilla():
    assert ready("OP03-085")


def test_op03_086_spandam():
    st = match(player(0, CP_L, don_active=1, deck=["OP03-086", "OP03-093", "V:1:1000"] + DECK), player(1, OPP))
    play(st, 0, "OP03-086")
    assert _search_options(st) == ["OP03-093"]
    _search_pick(st)
    assert st.player(0).hand == ["OP03-093"] and sorted(st.player(0).trash) == ["OP03-086", "V:1:1000"]


def test_op03_087_vanilla():
    assert ready("OP03-087")


def test_op03_088_fukurou():
    st = match(player(0, LEADER, characters=[ch("f", "OP03-088")]), player(1, OPP, don_active=5, hand=["OP15-100"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "f")
    play(st, 1, "OP15-100")
    _pick(st, ["f"])
    assert st.player(0).characters
    # Its own controller's effect cannot K.O. it either.
    st = match(player(0, CP_L, don_active=2, hand=["OP03-097"], characters=[ch("f", "OP03-088")]), player(1, OPP))
    from battle.effects import apply_ops

    apply_ops(st, 0, [{"op": "ko", "target_iid": "f", "target_kind": "own_character", "optional": False}], catalog)
    assert st.player(0).characters


def test_op03_089_brannew_exact_navy():
    deck = ["V:1:1000:Former Navy", "V:1:1000:Neo Navy", "V:2:2000:Navy"] + DECK
    st = match(player(0, LEADER, don_active=2, deck=list(deck)), player(1, OPP))
    play(st, 0, "OP03-089")
    assert _search_options(st) == ["V:2:2000:Navy"]
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Navy"]


def test_op03_090_blueno():
    st = match(player(0, LEADER, characters=[ch("b", "OP03-090", don_attached=1)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")
    st = match(player(0, LEADER, trash=["OP03-087", "OP03-090"], characters=[ch("b", "OP03-090", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "b")
    _pick(st, [o for o in ["trash:0:OP03-087"]])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP03-087"] and p.characters[0].rested


def test_op03_091_helmeppo():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "OP03-081")]))
    play(st, 0, "OP03-091")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 0


def test_op03_092_lucci():
    st = match(player(0, LEADER, don_active=6, trash=["OP03-087", "OP03-082"]), player(1, OPP))
    play(st, 0, "OP03-092")
    _drain(st)
    c = st.player(0).characters[0].iid
    from harness import can_attack

    assert can_attack(st, 0, c) and st.player(0).trash == []


def test_op03_093_wanze():
    st = match(player(0, CP_L, don_active=2, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP03-093")
    _pick(st, ["V:1:1000", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, don_active=2, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP03-093")
    _drain(st)
    assert st.player(1).characters


def test_op03_094_air_door():
    st = match(player(0, CP_L, don_active=4, deck=["OP03-090", "OP03-092", "V:1:1000", "V:1:1000", "V:1:1000"] + DECK), player(1, OPP))
    play(st, 0, "OP03-094")
    assert _search_options(st) == ["OP03-090"]
    _search_pick(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-090"]
    st = match(player(0, LEADER, trash=["OP03-087", "OP03-089"]), player(1, OPP))
    take_trigger(st, 0, "OP03-094")
    _to_choice(st)
    _pick(st, [o for o in _options(st) if "OP03-087" in o])
    assert [c.card_id for c in st.player(0).characters] == ["OP03-087"]


def test_op03_095_soap_sheep():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:3:5000"), ch("y", "V:4:5000")]))
    play(st, 0, "OP03-095")
    _pick(st, ["x", "y"])
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1
    assert effective_character_cost(st, 1, _inst(st, 1, "y"), catalog) == 2
    st = match(player(0, LEADER), player(1, OPP, hand=["V:1:1000", "V:1:2000"]))
    take_trigger(st, 0, "OP03-095")
    _drain(st)
    assert len(st.player(1).hand) == 1


def test_op03_096_tempest_kick():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:0:5000"), ch("y", "V:1:5000")]))
    play(st, 0, "OP03-096")
    _pick(st, ["opt:0", "x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER, don_active=2), player(1, OPP))
    st.player(1).stages.append(ch("s", "OP03-098"))
    play(st, 0, "OP03-096")
    _pick(st, ["opt:1", "s"])
    assert not st.player(1).stages
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP03-096")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op03_097_six_king_pistol():
    st = match(player(0, LEADER, hand=["OP03-097", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP03-097")
    _pick(st, ["V:1:1000", "leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    take_trigger(st, 0, "OP03-097")
    _pick(st, ["x"])
    assert not st.player(1).characters and len(st.player(0).hand) == 1


def test_op03_098_enies_lobby():
    st = match(player(0, CP_L), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    st.player(0).stages.append(ch("s", "OP03-098"))
    assert _activate(st, "s")
    _pick(st, ["x"])
    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-098")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP03-098"]


# ---------------------------------------------------------------- yellow
def test_op03_100_kingbaum():
    st = match(player(0, LEADER, life=["V:1:1000", "V:2:2000", "V:3:3000"]), player(1, OPP))
    take_trigger(st, 0, "OP03-100")
    _pick(st, ["life:bottom"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == ["OP03-100"] and "V:3:3000" in p.trash


def test_op03_100_kingbaum_no_life():
    st = match(player(0, LEADER, life=[]), player(1, OPP))
    take_trigger(st, 0, "OP03-100")
    _drain(st)
    assert not st.player(0).characters


def test_op03_101_vanilla():
    assert ready("OP03-101") and ready("OP03-103")


def test_op03_102_sanji():
    st = match(player(0, LEADER, deck=["V:9:9000"] + DECK, life=["V:1:1000", "V:2:2000"], characters=[ch("s", "OP03-102", don_attached=2)]),
               player(1, OPP))
    _attack(st, "s")
    _pick(st, ["life:bottom"])
    p = st.player(0)
    assert p.hand == ["V:2:2000"] and p.life[0] == "V:9:9000" and len(p.life) == 2


def test_op03_103_vanilla():
    assert ready("OP03-103")


def test_op03_104_shirley():
    st = match(player(0, LEADER, don_active=3, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP03-104")
    _drain(st)
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op03_105_oven():
    st = match(player(0, LEADER, hand=["OP03-100", "V:1:1000"], characters=[ch("o", "OP03-105", don_attached=1)]), player(1, OPP))
    _attack(st, "o")
    _to_choice(st)
    assert all("V:1:1000" not in o for o in _options(st))
    _pick(st, [o for o in _options(st) if "OP03-100" in o])
    assert power(st, 0, "o") == 8000


def test_op03_106_vanilla():
    assert ready("OP03-106")


def test_op03_107_blocker():
    st = match(player(0, LEADER, characters=[ch("g", "OP03-107")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "g")


def test_op03_108_cracker():
    st = match(player(0, LEADER, life=["V:1:1000"], characters=[ch("c", "OP03-108", don_attached=1)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "c") and power(st, 0, "c") == 7000
    st = match(player(0, LEADER, characters=[ch("c", "OP03-108", don_attached=1)]), player(1, OPP))
    assert "double_attack" not in keywords(st, 0, "c")
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP03-108")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-108"]


def test_op03_109_chiffon():
    st = match(player(0, LEADER, don_active=2, deck=["V:9:9000"] + DECK, life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP03-109")
    _pick(st, ["life:top"])
    p = st.player(0)
    assert "V:1:1000" in p.trash and p.life == ["V:9:9000", "V:2:2000"]


def test_op03_110_smoothie():
    st = match(player(0, LEADER, life=["V:1:1000", "V:2:2000"], characters=[ch("s", "OP03-110")]), player(1, OPP))
    _attack(st, "s")
    _pick(st, ["life:top"])
    assert power(st, 0, "s") == 7000 and st.player(0).hand == ["V:1:1000"]
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP03-110")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-110"]


def test_op03_111_vanilla():
    assert ready("OP03-111")


def test_op03_112_pudding():
    st = match(player(0, LEADER, don_active=1, deck=["OP03-112", "OP03-102", f"V:1:1000:{BMP}", "V:1:1000"] + DECK), player(1, OPP))
    play(st, 0, "OP03-112")
    assert _search_options(st) == ["OP03-102", f"V:1:1000:{BMP}"]
    _search_pick(st, ["OP03-102"])
    assert st.player(0).hand == ["OP03-102"]


def test_op03_113_perospero():
    st = match(player(0, LEADER, deck=[f"V:1:1000:{BMP}"] + DECK, characters=[ch("p", "OP03-113", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "p")
    _drain(st)
    st.turn_seat = 0
    _search_pick(st)
    assert st.player(0).hand == [f"V:1:1000:{BMP}"]
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "OP03-113")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-113"]


def test_op03_114_linlin():
    st = match(player(0, BMP_L, don_active=10, deck=["V:9:9000"] + DECK), player(1, OPP))
    play(st, 0, "OP03-114")
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000" and len(st.player(1).life) == 3
    st = match(player(0, LEADER, don_active=10, deck=["V:9:9000"] + DECK), player(1, OPP))
    play(st, 0, "OP03-114")
    _drain(st)
    assert len(st.player(0).life) == 4 and len(st.player(1).life) == 4


def test_op03_115_streusen():
    st = match(player(0, LEADER, don_active=1, hand=["OP03-100"]), player(1, OPP, characters=[ch("x", "V:1:5000")]))
    play(st, 0, "OP03-115")
    _pick(st, [o for o in ["OP03-100", "x"]])
    assert not st.player(1).characters


def test_op03_116_shirahoshi():
    st = match(player(0, LEADER, don_active=5, deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP03-116")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-116")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-116"]


def test_op03_117_napoleon():
    st = match(player(0, LINLIN, characters=[ch("n", "OP03-117"), ch("x", "V:1:1000")]), player(1, OPP))
    assert _activate(st, "n")
    _to_choice(st)
    assert "x" not in _options(st)
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000 and _inst(st, 0, "n").rested
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert power(st, 0, "leader") == 6000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP03-117")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP03-117"]


def test_op03_118_ikoku():
    st = match(player(0, LEADER, don_active=2, hand=["OP03-118"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP03-118")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 10000
    st = match(player(0, LEADER, deck=["V:9:9000"] + DECK, hand=["V:1:1000", "V:1:2000"]), player(1, OPP))
    take_trigger(st, 0, "OP03-118")
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000"


def test_op03_119_mochi():
    st = match(player(0, LEADER, don_active=2, life=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP03-119")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:4:5000")]))
    play(st, 0, "OP03-119")
    _drain(st)
    assert st.player(1).characters
    st = match(player(0, LEADER, hand=["OP03-108", "OP03-114"]), player(1, OPP))
    take_trigger(st, 0, "OP03-119")
    _pick(st, [o for o in ["OP03-108"]])
    assert [c.card_id for c in st.player(0).characters] == ["OP03-108"]


def test_op03_120_tropical_torment():
    st = match(player(0, LEADER, don_active=3), player(1, OPP))
    play(st, 0, "OP03-120")
    _drain(st)
    assert len(st.player(1).life) == 3
    st = match(player(0, LEADER, don_active=3), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "OP03-120")
    _drain(st)
    assert len(st.player(1).life) == 3


def test_op03_121_thunder_bolt():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP03-121")
    _pick(st, ["x"])
    assert not st.player(1).characters and len(st.player(0).life) == 3
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP03-121")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_op03_123_katakuri():
    st = match(player(0, LEADER, don_active=8), player(1, OPP, characters=[ch("x", "V:8:5000")]))
    play(st, 0, "OP03-123")
    _pick(st, ["x", "life:bottom"])
    assert not st.player(1).characters and st.player(1).life[-1] == "V:8:5000" and st.player(1).life_face[-1]


def test_op03_helpers_used():
    assert attack_unblocked and legal_actions and choose
