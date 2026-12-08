"""OP-15 yellow cards (OP15-098 to OP15-119, incl. purple OP15-118) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
    keywords,
    legal_actions,
    match,
    play,
    player,
    power,
    ready,
)

LEADER = "VL:5000"
OPP = "VL:5000"


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _ids(st, seat):
    return [c.iid for c in st.player(seat).characters]


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _rested(st, seat):
    return sorted(c.iid for c in st.player(seat).characters if c.rested)


def _attack_me(st, target="leader"):
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": target})


def _counter(st, cid, target="leader"):
    _attack_me(st, target)
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == cid]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])


def _activate(st, iid):
    for a in legal_actions(st, 0, catalog):
        if a["type"] == "activate_main" and a.get("source_iid") == iid:
            act(st, 0, a)
            return True
    return False


def _don_total(st, seat):
    p = st.player(seat)
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def _search_pick(st, want=None):
    for _ in range(10):
        if st.pending_search is None:
            break
        acts = legal_actions(st, 0, catalog)
        picks = [a for a in acts if a["type"] == "select_search" and not a.get("selected") and (want is None or a.get("card_id") in want)]
        rank = {"confirm_search": 0, "order_search_bottom": 1, "skip_search": 2}
        nxt = picks[0] if picks else min((a for a in acts if a["type"] in rank), key=lambda a: rank[a["type"]])
        act(st, 0, nxt)
    _drain(st)
    _drain(st)


from harness import take_trigger

SHC_L = "VL:5000:Straw Hat Crew"


SKY_L = "VL:5000:Sky Island"
SKY7 = "V:5:7000:Sky Island"


def test_all_op15_yellow_ready():
    for n in range(98, 120):
        assert ready(f"OP15-{n:03d}"), n


def test_op15_098_luffy_leader_life_instead():
    st = match(player(0, "OP15-098", characters=[ch("s", SKY7, rested=True)]), player(1, OPP, leader_don=5), turn_seat=1)
    attack_unblocked(st, 1, "leader", "s")
    _drain(st)
    p = st.player(0)
    assert _ids(st, 0) == ["s"] and len(p.life) == 3 and len(p.hand) == 1
    st = match(player(0, "OP15-098", life=[], characters=[ch("s", SKY7, rested=True)]), player(1, OPP, leader_don=5), turn_seat=1)
    attack_unblocked(st, 1, "leader", "s")
    _drain(st)
    assert _ids(st, 0) == []


def test_op15_099_urouge():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000:Supernovas"]), player(1, OPP))
    play(st, 0, "OP15-099")
    _drain(st)
    iid = st.player(0).characters[0].iid
    assert can_attack(st, 0, iid)
    st = match(player(0, LEADER, don_rested=1, don_given=1, life_face=[True, False, False, False], characters=[ch("u", "OP15-099")]),
               player(1, OPP))
    assert _activate(st, "u")
    _drain(st)
    p = st.player(0)
    assert p.leader_don == 1 and p.life_face[0] is False
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("u", "OP15-099")]), player(1, OPP))
    _activate(st, "u")
    _drain(st)
    assert st.player(0).leader_don == 0  # Q&A: already face-down → cannot pay


def test_op15_100_kamakiri():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("a", "V:6:6000")]))
    play(st, 0, "OP15-100")
    _drain(st)
    p = st.player(0)
    assert _ids(st, 1) == [] and p.characters == [] and len(p.life) == 3
    st = match(player(0, LEADER, don_active=5, don_given=5, life=[]), player(1, OPP, characters=[ch("a", "V:6:6000")]))
    play(st, 0, "OP15-100")
    _drain(st)
    assert _ids(st, 1) == ["a"] and len(st.player(0).characters) == 1


def test_op15_101_kalgara():
    deck = ["V:4:5000::Mont Blanc Noland", "V:3:3000:Shandian Warrior", "V:2:2000:Shandian Warrior", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"], deck=deck), player(1, OPP))
    play(st, 0, "OP15-101")
    _drain(st)
    act(st, 0, {"type": "select_search", "index": 0})
    act(st, 0, {"type": "select_search", "index": 1})
    act(st, 0, {"type": "confirm_search"})
    _search_pick(st)
    hand = st.player(0).hand
    assert len(hand) == 2 and all("Noland" in c or "Shandian" in c for c in hand)


def test_op15_102_gan_fall():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP15-102"], characters=[ch("s", SKY7)]),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("a", "V:2:2000"), ch("b", "V:3:3000")]))
    play(st, 0, "OP15-102")
    _drain(st)
    assert _rested(st, 1) == ["a"]


def test_op15_103_genbo_trigger():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "OP15-103")
    _drain(st)
    assert "OP15-103" in _cids(st, 0)
    st = match(player(0, LEADER, life=["V:1:1000"] * 3), player(1, OPP))
    take_trigger(st, 0, "OP15-103")
    _drain(st)
    assert "OP15-103" not in _cids(st, 0) and len(st.player(0).hand) == 1


def test_op15_104_conis():
    st = match(player(0, LEADER, don_active=1, don_given=1, life=["V:1:1000"] * 3, deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "OP15-104")
    _drain(st)
    assert len(st.player(0).trash) == 2 and len(st.player(0).hand) == 0
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "OP15-104")
    _drain(st)
    assert len(st.player(0).trash) == 0
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP15-104")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op15_105_bonney():
    st = match(player(0, LEADER, characters=[ch("b", "OP15-105"), ch("x", "V:5:6000")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    play(st, 1, "OP16-090")
    _drain(st)
    assert len(st.player(0).characters) == 2 and len(st.player(0).life) == 3


def test_op15_106_octoballoon():
    st = match(player(0, LEADER, hand=["V:2:2000:Sky Island"]), player(1, OPP))
    take_trigger(st, 0, "OP15-106")
    _drain(st)
    assert "V:2:2000:Sky Island" in _cids(st, 0)


def test_op15_107_vanilla():
    assert ready("OP15-107")


def test_op15_108_nami():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000", "V:2:2000:Sky Island", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP15-108")
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Sky Island"]


def test_op15_109_robin():
    st = match(player(0, SHC_L, don_active=7, don_given=7, hand=[SKY7], deck=["V:9:9000"] * 3), player(1, OPP))
    play(st, 0, "OP15-109")
    _drain(st)
    p = st.player(0)
    assert len(p.life) == 4 and SKY7 in _cids(st, 0)
    st = match(player(0, SHC_L, don_active=7, don_given=7, life=[], hand=[SKY7]), player(1, OPP))
    play(st, 0, "OP15-109")
    _drain(st)
    assert SKY7 not in _cids(st, 0)


def test_op15_110_braham():
    st = match(player(0, "VL:5000:Shandian Warrior", characters=[ch("b", "OP15-110", rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "b")
    _drain(st)
    assert len(st.player(0).life) == 5


def test_op15_111_noland():
    st = match(player(0, LEADER, characters=[ch("n", "OP15-111", don_attached=1), ch("k", "V:3:5000::Kalgara", summoning_sick=True)]),
               player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "n", "target_iid": "leader"})
    _drain(st)
    assert "rush" in keywords(st, 0, "k")


def test_op15_112_raki():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:3:3000:Shandian Warrior"]), player(1, OPP))
    play(st, 0, "OP15-112")
    _drain(st)
    assert "V:3:3000:Shandian Warrior" in _cids(st, 0) and "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_op15_113_zoro():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP15-113")
    _drain(st)
    assert len(st.player(0).life) == 5
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP15-113")
    _drain(st)
    assert len(st.player(0).life) == 4


def test_op15_114_wyper():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("a", "V:1:2000"), ch("b", "V:5:5000")]))
    play(st, 0, "OP15-114")
    _drain(st)
    assert _ids(st, 1) == ["b"] and power(st, 1, "b") == 3000 and st.player(0).life_face[0] is True
    st = match(player(0, LEADER, don_active=5, don_given=5, life_face=[True, False, False, False]),
               player(1, OPP, characters=[ch("a", "V:1:2000")]))
    play(st, 0, "OP15-114")
    _drain(st)
    assert _ids(st, 1) == ["a"]
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("w", "OP15-114")]), player(1, OPP))
    assert _activate(st, "w")
    _drain(st)
    st2 = match(player(0, SKY_L, don_rested=1, don_given=1, characters=[ch("w", "OP15-114")]), player(1, OPP))
    _activate(st2, "w")
    _drain(st2)
    assert st2.player(0).leader_don == 1 or st2.player(0).characters[0].don_attached == 1


def test_op15_115_impact_dial():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("a", "V:4:4000")]))
    play(st, 0, "OP15-115")
    _drain(st)
    assert _ids(st, 1) == [] and len(st.player(0).life) == 3
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("a", "V:4:4000")]))
    take_trigger(st, 0, "OP15-115")
    _drain(st)
    assert _ids(st, 1) == []


def test_op15_116_golden_rifle():
    st = match(player(0, SHC_L, don_active=1, don_given=1, hand=["V:1:1000"], deck=["V:9:9000"] * 3), player(1, OPP))
    play(st, 0, "OP15-116")
    _drain(st)
    p = st.player(0)
    assert len(p.life) == 4 and p.life[0] == "V:9:9000" and p.hand == []
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP15-116")
    _drain(st)
    assert len(st.player(0).life) == 4 and st.player(0).hand == ["V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP15-116"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP15-116")
    _drain(st)
    assert power(st, 0, "leader") == 9000


def test_op15_117_heso():
    st = match(player(0, SKY_L, don_active=1, don_rested=1, don_given=2), player(1, OPP))
    play(st, 0, "OP15-117")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).leader_don == 1
    for lead, n in ((SKY_L, 2), (LEADER, 0)):
        st = match(player(0, lead), player(1, OPP))
        take_trigger(st, 0, "OP15-117")
        _drain(st)
        assert len(st.player(0).hand) == n


def test_op15_118_enel():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"], deck=["V:2:2000"] * 6), player(1, OPP))
    play(st, 0, "OP15-118")
    _drain(st)
    _search_pick(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 1
    iid = p.characters[0].iid
    assert power(st, 0, iid) == 10000
    p.don_active = 7
    assert power(st, 0, iid) == 8000


def test_op15_119_luffy():
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("l", "OP15-119", summoning_sick=True)]), player(1, OPP))
    assert can_attack(st, 0, "l")
    # Opponent's Blocker on our turn → reveal Life top (cost 3) → +3000.
    st = match(player(0, LEADER, life=["V:3:3000"], characters=[ch("l", "OP15-119")]),
               player(1, OPP, characters=[ch("b", "OP15-112")]))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": "b"})
    _drain(st)
    assert power(st, 0, "l") == 10000
    # Opponent's Counter Event.
    st = match(player(0, LEADER, life=["V:2:2000"], characters=[ch("l", "OP15-119")]),
               player(1, OPP, don_active=1, don_given=1, hand=["OP15-116"]))
    act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 1, catalog) if a.get("card_id") == "OP15-116"]
    act(st, 1, ev[0])
    _drain(st)
    assert power(st, 0, "l") == 9000
