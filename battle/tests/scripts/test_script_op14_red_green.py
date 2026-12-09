"""OP-14 red and green cards (OP14-001 to OP14-039) run in script mode."""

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
    take_trigger,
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


def test_all_eb04_001_029_ready():
    for n in range(1, 30):
        assert ready(f"EB04-{n:03d}"), n


def test_eb04_001_bonney_leader():
    st = match(player(0, "EB04-001", life=["V:1:1000"]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, "EB04-001", life=["V:1:1000"] * 2), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "leader")
    _drain(st)
    assert power(st, 1, "x") == 2000 and len(st.player(0).life) == 1

SN_L = "VL:5000:Supernovas"


def _pick(st, want):
    for _ in range(12):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif pc is not None:
            nxt = next((w for w in want if w in pc.options), None)
            if nxt is None:
                choose(st, pc.seat, pc.options[0])
            else:
                want = list(want)
                want.remove(nxt)
                choose(st, pc.seat, nxt)
        else:
            return


def test_all_op14_001_039_ready():
    for n in range(1, 40):
        assert ready(f"OP14-{n:03d}"), n


def test_op14_001_law_swap():
    st = match(player(0, "OP14-001", characters=[ch("a", "V:1:2000:Supernovas"), ch("b", "V:9:10000:Heart Pirates"), ch("c", "V:1:1000")]),
               player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["a", "b"])
    assert power(st, 0, "a") == 10000 and power(st, 0, "b") == 2000


def test_op14_002_urouge():
    st = match(player(0, LEADER, characters=[ch("u", "OP14-002", don_attached=3)]), player(1, OPP, characters=[ch("x", "V:2:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "u", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).hand) == 1 and _ids(st, 1) == []
    st = match(player(0, LEADER, characters=[ch("u", "OP14-002")]), player(1, OPP, characters=[ch("x", "V:2:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "u", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).hand == [] and _ids(st, 1) == ["x"]


def test_op14_003_bege():
    # OP15-100 (Kamakiri, 6000 base) cannot K.O. it; OP17-009 style low-power Characters can't either.
    st = match(player(0, LEADER, characters=[ch("b", "OP14-003")]), player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _drain(st)
    assert _ids(st, 0) == []
    st = match(player(0, LEADER, characters=[ch("b", "OP14-003")]), player(1, OPP, don_active=9, don_given=9, hand=["OP17-009"]), turn_seat=1)
    play(st, 1, "OP17-009")
    _drain(st)
    assert _ids(st, 0) == ["b"]


def test_op14_004_cavendish():
    st = match(player(0, LEADER, characters=[ch("c", "OP14-004", summoning_sick=True)]), player(1, OPP))
    assert not can_attack(st, 0, "c")
    st.player(0).characters[0].don_attached = 3
    assert can_attack(st, 0, "c")


def test_op14_005_killer():
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("k", "OP14-005")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_op14_006_shachi_penguin():
    st = match(player(0, LEADER, characters=[ch("s", "OP14-006", don_attached=3)]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert power(st, 1, "x") == 3000


def test_op14_007_vanilla():
    assert ready("OP14-007")


def test_op14_008_vanilla():
    assert ready("OP14-008")


def test_op14_009_law_swap_with_leader():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 2, characters=[ch("l", "OP14-009"), ch("big", "V:9:9000")]),
               player(1, OPP, leader_don=3), turn_seat=1)
    _attack_me(st)
    _pick(st, ["big"])
    assert power(st, 0, "leader") == 9000 and power(st, 0, "big") == 5000


def test_op14_010_hawkins():
    st = match(player(0, LEADER, characters=[ch("h", "OP14-010", rested=True)], deck=["V:1:2000:Supernovas", "V:1:1000"] * 3),
               player(1, OPP), turn_seat=1)
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "h")
    _drain(st)
    _search_pick(st)
    assert _cids(st, 0) == ["V:1:2000:Supernovas"]


def test_op14_011_bartolomeo():
    st = match(player(0, LEADER, characters=[ch("b", "OP14-011", don_attached=2)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")
    st.player(0).characters[0].don_attached = 1
    assert "blocker" not in keywords(st, 0, "b")


def test_op14_012_bepo():
    st = match(player(0, LEADER, don_rested=2, don_given=5, characters=[ch("b", "OP14-012", don_attached=3)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 2


def test_op14_013_luffy():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000::Monkey.D.Luffy", "V:2:2000:Supernovas", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-013")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Supernovas"]


def test_op14_014_kid():
    st = match(player(0, SN_L, don_active=4, don_given=4, hand=["V:2:2000"]), player(1, OPP))
    play(st, 0, "OP14-014")
    _drain(st)
    assert "V:2:2000" in _cids(st, 0)


def test_op14_015_zoro():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "OP14-015")
    _drain(st)
    z = _ids(st, 0)[0]
    assert can_attack(st, 0, z)
    act(st, 0, {"type": "attack", "attacker_iid": z, "target_iid": "leader"})
    _drain(st)
    assert power(st, 1, "x") == 4000


def test_op14_016_drake():
    st = match(player(0, LEADER, characters=[ch("s", "V:3:4000:Supernovas"), ch("d", "OP14-016")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["s"])
    assert len(st.player(0).characters) == 2 and power(st, 0, "leader") == 3000


def test_op14_017_chambres():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:7:9000")]))
    play(st, 0, "OP14-017")
    _pick(st, ["a", "b"])
    assert power(st, 1, "a") == 9000 and power(st, 1, "b") == 1000


def test_op14_018_counterattack():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP14-018"], characters=[ch("c", "V:8:8000")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-018")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, hand=["V:2:2000"]), player(1, OPP))
    take_trigger(st, 0, "OP14-018")
    _drain(st)
    assert _cids(st, 0) == ["V:2:2000"]


def test_op14_019_plan():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["VE:1:Supernovas", "V:2:2000:Straw Hat Crew", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-019")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Straw Hat Crew"]


def test_op14_020_mihawk_leader():
    st = match(player(0, "OP14-020"), player(1, "VL:5000"))
    assert power(st, 0, "leader") == 5000
    st = match(player(0, "OP14-020"), player(1, "OP14-001"))
    assert power(st, 0, "leader") == 6000
    st = match(player(0, "OP14-020", don_rested=3, don_given=3, hand=["V:1:1000"], characters=[ch("c", "V:5:6000")]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["leader"])
    p = st.player(0)
    assert p.don_active == 3 and p.leader_rested
    assert not any(a["type"] == "play_card" for a in legal_actions(st, 0, catalog))


def test_op14_021_issho():
    st = match(player(0, LEADER, characters=[ch("i", "OP14-021")]), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True)]))
    act(st, 0, {"type": "attack", "attacker_iid": "i", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).life) == 3 and len(st.player(0).hand) == 1 and "x" in st.player(1).skip_untap_iids


def test_op14_022_usopp():
    st = match(player(0, "VL:5000:FILM", don_rested=3, don_given=3, characters=[ch("u", "OP14-022")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 2


def test_op14_023_kikunojo():
    st = match(player(0, LEADER, characters=[ch("k", "OP14-023", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not st.player(0).characters[0].rested


def test_op14_024_kinemon():
    st = match(player(0, LEADER, don_active=4, don_given=7, don_rested=3, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-024")
    _drain(st)
    assert st.player(0).don_active == 3
    assert not any(a["type"] == "play_card" for a in legal_actions(st, 0, catalog))
    st = match(player(0, LEADER, characters=[ch("k", "OP14-024", rested=True)]), player(1, OPP, characters=[ch("x", "V:1:1000")]), turn_seat=1)
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "k")
    _pick(st, ["x"])
    assert st.player(1).characters[0].rested


def test_op14_025_kuro():
    st = match(player(0, "VL:5000::Kuro", don_active=7, don_given=7, hand=["V:6:6000:East Blue"]), player(1, OPP))
    play(st, 0, "OP14-025")
    _drain(st)
    assert "V:6:6000:East Blue" in _cids(st, 0)


def test_op14_026_oden():
    st = match(player(0, LEADER, characters=[ch("o", "OP14-026", rested=True)]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "o") == 7000
    st.player(0).characters[0].rested = False
    assert power(st, 0, "o") == 5000


def test_op14_027_shanks():
    st = match(player(0, LEADER, characters=[ch("s", "OP14-027")]), player(1, OPP, characters=[ch("x", "V:5:7000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert st.player(1).characters[0].rested
    st.turn_seat = 1
    assert power(st, 1, "x") == 6000


def test_op14_028_johnny():
    st = match(player(0, LEADER, characters=[ch("j", "OP14-028")]), player(1, OPP, characters=[ch("x", "V:2:3000", rested=True)]))
    act(st, 0, {"type": "attack", "attacker_iid": "j", "target_iid": "leader"})
    _drain(st)
    assert _ids(st, 1) == []


def test_op14_029_tashigi():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("t", "OP14-029")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["t", "don"])
    assert _ids(st, 0) == ["t"]
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("t", "OP14-029")]), player(1, OPP))
    assert _activate(st, "t")
    _pick(st, ["don", "don"])
    st.turn_seat = 1
    assert power(st, 0, "t") == 8000


def test_op14_030_vanilla():
    assert ready("OP14-030")


def test_op14_031_nami():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("a", "V:8:8000"), ch("b", "V:3:3000")]))
    play(st, 0, "OP14-031")
    _drain(st)
    assert _rested(st, 1) == ["a", "b"]
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 4


def test_op14_032_humandrill():
    st = match(player(0, LEADER, characters=[ch("h", "OP14-032")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    _drain(st)
    assert st.player(1).characters[0].rested


def test_op14_033_perona():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP, characters=[ch("a", "V:5:5000"), ch("b", "V:4:4000")]))
    play(st, 0, "OP14-033")
    _drain(st)
    st.turn_seat = 1
    assert not can_attack(st, 1, "a") and not can_attack(st, 1, "b")
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:5:5000"], characters=[ch("p", "OP14-033", rested=True)]), player(1, OPP), turn_seat=1)
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "p")
    _pick(st, ["don"])
    assert _cids(st, 0) == ["V:5:5000"]


def test_op14_034_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "OP14-034"), ch("s", "V:4:5000:Straw Hat Crew"), ch("t", "V:3:3000:Straw Hat Crew")]),
               player(1, OPP))
    assert power(st, 0, "s") == 6000 and power(st, 0, "t") == 3000
    st = match(player(0, LEADER, characters=[ch("s", "V:4:5000:Straw Hat Crew"), ch("l", "OP14-034")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["s", "l"])
    assert len(st.player(0).characters) == 2


def test_op14_035_yosaku():
    st = match(player(0, LEADER, characters=[ch("y", "OP14-035")]), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    act(st, 0, {"type": "attack", "attacker_iid": "y", "target_iid": "leader"})
    _drain(st)
    assert "x" in st.player(1).skip_untap_iids


def test_op14_036_strive():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP14-036"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-036")
    _pick(st, ["don", "leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("x", "V:5:7000")]))
    take_trigger(st, 0, "OP14-036")
    _pick(st, ["don", "x"])
    assert st.player(1).characters[0].rested


def test_op14_037_for_fun():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:5:7000", rested=True)]))
    play(st, 0, "OP14-037")
    _pick(st, ["don", "don", "don", "x"])
    assert _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP14-037"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-037")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op14_038_faces_of_trash():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:5:7000")]))
    play(st, 0, "OP14-038")
    _pick(st, ["don", "don", "x"])
    assert len(st.player(0).hand) == 1 and st.player(1).characters[0].rested


def test_op14_039_coffin_boat():
    st = match(player(0, "VL:5000::Dracule Mihawk", don_active=1, don_given=3, don_rested=2), player(1, OPP))
    play(st, 0, "OP14-039")
    _drain(st)
    assert len(st.player(0).hand) == 1
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_active == 1
