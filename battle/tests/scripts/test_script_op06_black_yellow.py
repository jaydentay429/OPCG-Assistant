"""OP-06 black and yellow cards (leader 080; OP06-081 to OP06-117) run in script mode."""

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
TBP_L = "VL:5000:Thriller Bark Pirates"
TBP = "Thriller Bark Pirates"
DECK = ["V:1:5000"] * 10


def _hand_ids(st, seat=0):
    return list(st.player(seat).hand)


def test_all_op06_black_yellow_ready():
    for n in range(80, 118):
        assert ready(f"OP06-{n:03d}"), n


def _finish_battle(st):
    _drain(st)
    if st.phase == "block":
        act(st, 1, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, 1, {"type": "pass_counter"})
    _drain(st)


# ---------------------------------------------------------------- leader
def test_op06_080_moria_leader():
    st = match(player(0, "OP06-080", don_active=2, don_given=3, leader_don=1, hand=["V:1:1000"],
                      deck=[f"V:4:5000:{TBP}:Zombie", "V:2:2000", *DECK]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["don", "hand:0:V:1:1000"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == [f"V:4:5000:{TBP}:Zombie"]
    assert p.don_active == 0 and p.hand == [] and p.trash == ["V:1:1000", "V:2:2000"]


# ---------------------------------------------------------------- black
def test_op06_081_absalom():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-081"], trash=["V:1:1000", "V:2:2000"]),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP06-081")
    _pick(st, ["x"])
    p = st.player(0)
    assert p.trash == [] and p.deck[-2:] in (["V:1:1000", "V:2:2000"], ["V:2:2000", "V:1:1000"])
    assert st.player(1).characters == []


def test_op06_081_absalom_needs_two_trash():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-081"], trash=["V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP06-081")
    _drain(st)
    assert len(st.player(1).characters) == 1


def test_op06_082_inuppe():
    st = match(player(0, TBP_L, don_active=2, don_given=2, hand=["OP06-082"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP06-082")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 0 and len(p.trash) == 2
    st = match(player(0, TBP_L, deck=list(DECK), characters=[ch("i", "OP06-082", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "i")
    _drain(st)
    assert len(st.player(0).trash) == 3  # Inuppe + 2 trashed
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-082"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP06-082")
    _drain(st)
    assert len(st.player(0).hand) == 0 and st.player(0).trash == []


def test_op06_083_oars():
    st = match(player(0, LEADER, characters=[ch("o", "OP06-083"), ch("t", f"V:2:2000:{TBP}")]), player(1, OPP))
    assert not can_attack(st, 0, "o")
    assert _activate(st, "o")
    _pick(st, ["t"])
    p = st.player(0)
    assert [c.iid for c in p.characters] == ["o"] and can_attack(st, 0, "o") and power(st, 0, "o") == 7000


def test_op06_084_jigoro():
    st = match(player(0, LEADER, characters=[ch("j", "OP06-084", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "j")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op06_085_kumacy():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 10, characters=[ch("k", "OP06-085", don_attached=2)]), player(1, OPP))
    assert power(st, 0, "k") == 5000 + 2000
    _inst(st, 0, "k").don_attached = 1
    assert power(st, 0, "k") == 4000


def test_op06_086_moria():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP06-086"], trash=["V:4:5000::Big", "V:2:2000::Small"]),
               player(1, OPP))
    play(st, 0, "OP06-086")
    _pick(st, ["trash:0:V:4:5000::Big", "trash:0:V:2:2000::Small", "trash:1:V:2:2000::Small"])
    p = st.player(0)
    by = {c.card_id: c for c in p.characters}
    assert set(by) == {"OP06-086", "V:4:5000::Big", "V:2:2000::Small"}
    assert not by["V:4:5000::Big"].rested and by["V:2:2000::Small"].rested


def test_op06_087_cerberus():
    assert "blocker" in (catalog("OP06-087") or {}).get("keywords", []) or ready("OP06-087")
    st = match(player(0, LEADER, characters=[ch("c", "OP06-087")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_op06_088_sai():
    st = match(player(0, "VL:5000:Dressrosa", characters=[ch("s", "OP06-088")]), player(1, OPP))
    assert power(st, 0, "s") == 6000
    st.player(0).leader_rested = True
    assert power(st, 0, "s") == 4000
    st = match(player(0, LEADER, characters=[ch("s", "OP06-088")]), player(1, OPP))
    assert power(st, 0, "s") == 4000


def test_op06_089_taralan():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-089"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP06-089")
    _drain(st)
    assert len(st.player(0).trash) == 3
    st = match(player(0, LEADER, deck=list(DECK), characters=[ch("t", "OP06-089", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "t")
    _drain(st)
    assert len(st.player(0).trash) == 4


def test_op06_090_hogback():
    trash = ["V:1:1000", "V:2:2000", f"V:3:3000:{TBP}:Zombie", "OP06-090"]
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-090"], trash=trash), player(1, OPP))
    play(st, 0, "OP06-090")
    _pick(st, ["otrash", f"trash:2:V:3:3000:{TBP}:Zombie"])
    p = st.player(0)
    assert f"V:3:3000:{TBP}:Zombie" in p.hand and "OP06-090" in p.trash


def test_op06_090_hogback_excludes_itself():
    trash = ["V:1:1000", "V:2:2000", "OP06-090"]
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-090"], trash=trash), player(1, OPP))
    play(st, 0, "OP06-090")
    _pick(st, [])
    p = st.player(0)
    assert p.hand == [] and len(p.deck) == 22


def test_op06_091_cindry():
    st = match(player(0, TBP_L, don_active=1, don_given=1, hand=["OP06-091"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP06-091")
    _drain(st)
    assert len(st.player(0).trash) == 5
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP06-091"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP06-091")
    _drain(st)
    assert st.player(0).trash == []


def test_op06_092_brook_trash():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP06-092"]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "OP06-092")
    _pick(st, ["opt:0", "x"])
    assert st.player(1).characters == [] and st.player(1).trash == ["V:4:4000"]


def test_op06_092_brook_bottom():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP06-092"]),
               player(1, OPP, trash=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]))
    play(st, 0, "OP06-092")
    _pick(st, ["opt:1"])
    assert len(st.player(1).trash) == 1


def test_op06_093_perona():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-093"]), player(1, OPP, hand=["V:1:1000"] * 5))
    play(st, 0, "OP06-093")
    _pick(st, ["opt:0"])
    assert len(st.player(1).hand) == 4
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-093"]), player(1, OPP, hand=["V:1:1000"] * 4))
    play(st, 0, "OP06-093")
    assert st.pending_choice is None and len(st.player(1).hand) == 4


def test_op06_094_lola_vanilla():
    assert ready("OP06-094")


def test_op06_095_shadows_asgard():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-095"],
                      characters=[ch("a", f"V:2:2000:{TBP}"), ch("b", f"V:1:1000:{TBP}"), ch("c", "V:2:2000")]), player(1, OPP))
    play(st, 0, "OP06-095")
    _pick(st, ["a", "b"])
    p = st.player(0)
    assert [c.iid for c in p.characters] == ["c"] and power(st, 0, "leader") == 8000


def test_op06_095_trigger():
    st = match(player(0, LEADER, hand=[], deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP06-095")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op06_096_nothing_at_all():
    st = match(player(0, LEADER, hand=["OP06-096"], characters=[ch("z", "V:7:5000", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 3
    st.player(0).don_given = 3
    life0 = len(st.player(0).life)
    _counter(st, "OP06-096", target="z")
    _drain(st)
    assert len(st.player(0).life) == life0 - 1
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    _drain(st)
    assert st.attack is None and any(c.iid == "z" for c in st.player(0).characters)


def test_op06_097_negative_hollow():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-097"]), player(1, OPP, hand=["V:1:1000", "V:2:2000"]))
    play(st, 0, "OP06-097")
    _drain(st)
    assert len(st.player(1).hand) == 1 and len(st.player(1).trash) == 1


def test_op06_097_trigger():
    st = match(player(0, LEADER), player(1, OPP, hand=["V:1:1000"]))
    take_trigger(st, 0, "OP06-097")
    _drain(st)
    assert st.player(1).hand == []


def test_op06_098_thriller_bark():
    st = match(player(0, TBP_L, don_active=1, don_given=1, trash=[f"V:2:3000:{TBP}:Zombie"]), player(1, OPP))
    st.player(0).stages.append(ch("s", "OP06-098"))
    assert _activate(st, "s")
    _pick(st, ["don", f"trash:0:V:2:3000:{TBP}:Zombie"])
    p = st.player(0)
    assert [c.card_id for c in p.characters] == [f"V:2:3000:{TBP}:Zombie"] and p.characters[0].rested and p.stages[0].rested


# ---------------------------------------------------------------- yellow
def test_op06_099_aisa():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP06-099"], life=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP06-099")
    assert st.pending_choice is not None
    _drain(st)
    assert sorted(st.player(0).life) == ["V:1:1000", "V:2:2000"] and len(st.player(1).life) == 4


def test_op06_100_inuarashi():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("i", "OP06-100", don_attached=2)]),
               player(1, OPP, life=["V:1:1000"] * 3, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "i", "target_iid": "leader"})
    assert "y" not in _options(st) or st.pending_effect is not None
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_op06_100_trigger():
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "OP06-100")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP06-100"]
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 4))
    take_trigger(st, 0, "OP06-100")
    _drain(st)
    assert st.player(0).characters == []


def test_op06_101_onami():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-101"]), player(1, OPP))
    play(st, 0, "OP06-101")
    _pick(st, ["leader"])
    p = st.player(0)
    assert "banish" in p.leader_turn_keywords or "banish" in p.leader_keywords_until_end


def test_op06_101_trigger():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP06-101")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op06_102_kamakiri():
    st = match(player(0, LEADER, characters=[ch("k", "OP06-102")]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    st.player(0).stages.append(ch("s", "VS:1:Sky Island"))
    assert _activate(st, "k")
    _pick(st, ["s", "x"])
    p = st.player(0)
    assert p.stages == [] and p.deck[-1] == "VS:1:Sky Island" and st.player(1).characters == []
    assert not _activate(st, "k")


def test_op06_102_trigger():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "OP06-102")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP06-102"]


def test_op06_103_kawamatsu():
    st = match(player(0, LEADER, hand=["V:1:1000", "V:1:1000"], characters=[ch("k", "OP06-103"), ch("z", "V:1:0")]),
               player(1, OPP))
    life0 = len(st.player(0).life)
    act(st, 0, {"type": "attack", "attacker_iid": "k", "target_iid": "leader"})
    _pick(st, ["z"])
    p = st.player(0)
    assert len(p.life) == life0 + 1 and "V:1:0" in p.life and not any(c.iid == "z" for c in p.characters)


def test_op06_104_kikunojo():
    st = match(player(0, LEADER, deck=["V:9:9000", *DECK], characters=[ch("k", "OP06-104", rested=True)]),
               player(1, OPP, life=["V:1:1000"] * 3))
    life0 = len(st.player(0).life)
    _ko_by_battle(st, "k")
    _drain(st)
    assert len(st.player(0).life) == life0 + 1 and st.player(0).life[0] == "V:9:9000"


def test_op06_104_trigger():
    st = match(player(0, LEADER), player(1, OPP, life=["V:1:1000"] * 2))
    take_trigger(st, 0, "OP06-104")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP06-104"]


def test_op06_105_genbo_vanilla():
    assert ready("OP06-105")


def test_op06_106_hiyori():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-106", "V:9:9000"], life=["V:1:1000", "V:2:2000"]),
               player(1, OPP))
    play(st, 0, "OP06-106")
    _pick(st, ["hand:0:V:9:9000"])
    p = st.player(0)
    assert p.life[0] == "V:9:9000" and len(p.life) == 2 and "V:9:9000" not in p.hand


def test_op06_107_momonosuke():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP06-107"], characters=[ch("w", "V:3:3000:Land of Wano")]),
               player(1, OPP))
    life0 = len(st.player(0).life)
    play(st, 0, "OP06-107")
    _pick(st, ["w"])
    p = st.player(0)
    assert len(p.life) == life0 + 1 and "V:3:3000:Land of Wano" in p.life and "blocker" in keywords(st, 0, p.characters[0].iid)


def test_op06_108_hitetsu_trigger():
    st = match(player(0, "VL:5000:Land of Wano"), player(1, OPP))
    take_trigger(st, 0, "OP06-108")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op06_109_denjiro():
    st = match(player(0, LEADER, characters=[ch("d", "OP06-109", don_attached=2)]),
               player(1, OPP, don_active=10, don_given=10, hand=["OP15-100"], life=["V:1:1000"] * 3), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["d"])
    assert any(c.iid == "d" for c in st.player(0).characters)


def test_op06_110_nekomamushi():
    st = match(player(0, LEADER, characters=[ch("n", "OP06-110", don_attached=2)]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a.get("attacker_iid") == "n"]
    assert any(a.get("target_iid") == "x" for a in acts)
    _inst(st, 0, "n").don_attached = 1
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "attack" and a.get("attacker_iid") == "n"]
    assert not any(a.get("target_iid") == "x" for a in acts)


def test_op06_111_braham():
    st = match(player(0, LEADER, characters=[ch("b", "OP06-111")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    st.player(0).stages.append(ch("s", "VS:1:Sky Island"))
    assert _activate(st, "b")
    _pick(st, ["s", "x"])
    assert _inst(st, 1, "x").rested and st.player(0).stages == []


def test_op06_112_raizo():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("r", "OP06-112")]), player(1, OPP, don_active=2, don_given=2))
    act(st, 0, {"type": "attack", "attacker_iid": "r", "target_iid": "leader"})
    _pick(st, ["hand:0:V:1:1000"])
    o = st.player(1)
    assert o.don_active == 1 and o.don_rested == 1


def test_op06_113_raki():
    st = match(player(0, LEADER, characters=[ch("r", "OP06-113")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "r")
    st.player(0).characters.append(ch("o", "V:2:2000:Shandian Warrior"))
    assert "blocker" in keywords(st, 0, "r")


def test_op06_114_wyper():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP06-114"],
                      deck=["OP05-117", "V:2:2000", "V:1:1000", "V:3:3000", "V:4:4000", *DECK]), player(1, OPP))
    st.player(0).stages.append(ch("s", "VS:1:Sky Island"))
    play(st, 0, "OP06-114")
    _pick(st, ["s"])
    _search_pick(st, ["OP05-117"])
    p = st.player(0)
    assert "OP05-117" in p.hand and p.stages == [] and p.deck[-5] == "VS:1:Sky Island"


def test_op06_115_counter():
    st = match(player(0, LEADER, hand=["OP06-115", "V:1:1000"]), player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    _counter(st, "OP06-115")
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 0, "leader") == 8000


def test_op06_115_trigger():
    st = match(player(0, LEADER, life=[], hand=["V:1:1000"], deck=["V:9:9000", *DECK]), player(1, OPP))
    take_trigger(st, 0, "OP06-115")
    _drain(st)
    p = st.player(0)
    assert p.life == ["V:9:9000"] and p.hand == []


def test_op06_116_reject_ko():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-116"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP06-116")
    _pick(st, ["opt:0", "x"])
    assert st.player(1).characters == []


def test_op06_116_reject_damage():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-116"], life=["V:2:2000"]), player(1, OPP, life=["V:1:1000"]))
    play(st, 0, "OP06-116")
    _pick(st, ["opt:1"])
    assert st.player(1).life == [] and st.player(0).hand == ["V:2:2000"]
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-116"], life=["V:2:2000"]), player(1, OPP, life=["V:1:1000"] * 2))
    play(st, 0, "OP06-116")
    _pick(st, ["opt:1"])
    assert len(st.player(1).life) == 2 and st.player(0).life == ["V:2:2000"]


def test_op06_116_trigger():
    st = match(player(0, LEADER, deck=list(DECK)), player(1, OPP))
    take_trigger(st, 0, "OP06-116")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op06_117_ark_maxim():
    st = match(player(0, LEADER, characters=[ch("e", "V:7:7000::Enel")]),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:1:1000"), ch("z", "V:3:3000")]))
    st.player(0).stages.append(ch("s", "OP06-117"))
    assert _activate(st, "s")
    _pick(st, ["e"])
    assert [c.iid for c in st.player(1).characters] == ["z"] and _inst(st, 0, "e").rested
