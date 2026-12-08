"""EB-05 red and green cards (EB05-001 to EB05-020, EB05-061) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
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


def test_all_eb05_red_green_ready():
    for n in list(range(1, 21)) + [61]:
        assert ready(f"EB05-{n:03d}"), n


def test_eb05_001_bonney():
    st = match(player(0, "VL:5000:Supernovas", don_active=5, don_given=5, hand=["V:1:2000", "V:1:2000", "V:1:3000"],
                      deck=["V:9:9000"] * 4), player(1, OPP))
    play(st, 0, "EB05-001")
    _drain(st)
    assert _cids(st, 0).count("V:1:2000") == 2 and len(st.player(0).hand) == 3
    st = match(player(0, LEADER, characters=[ch("b", "EB05-001")]), player(1, "VL:6000"))
    assert _activate(st, "b")
    _drain(st)
    st.turn_seat = 1
    assert power(st, 1, "leader") == 5000


def test_eb05_002_doll():
    deck = ["V:2:2000:Navy", "V:1:1000:Navy", "V:3:3000:Navy", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "EB05-002")
    _drain(st)
    act(st, 0, {"type": "select_search", "index": 0})
    act(st, 0, {"type": "select_search", "index": 2})
    act(st, 0, {"type": "confirm_search"})
    _search_pick(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 1


def test_eb05_003_vanilla_and_015():
    assert ready("EB05-003") and ready("EB05-015")


def test_eb05_015_vanilla():
    test_eb05_003_vanilla_and_015()


def test_eb05_004_baby5():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["VE:1", "VE:2"], deck=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "EB05-004")
    _drain(st)
    assert len(st.player(0).hand) == 4
    st = match(player(0, LEADER, hand=["V:5:6000"], characters=[ch("b", "EB05-004", rested=True)]), player(1, OPP, leader_don=2), turn_seat=1)
    attack_unblocked(st, 1, "leader", "b")
    _drain(st)
    c = st.player(0).characters
    assert [x.card_id for x in c] == ["V:5:6000"] and c[0].rested


def test_eb05_005_belo_betty():
    ra = "V:1:1000:Revolutionary Army"
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("a", ra), ch("b", ra), ch("c", "V:1:1000")]), player(1, OPP))
    play(st, 0, "EB05-005")
    _drain(st)
    # Placeholder Characters have no [Trigger], so nobody qualifies.
    assert power(st, 0, "a") == 1000
    st = match(player(0, LEADER, characters=[ch("b", "EB05-005")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "b")
    _drain(st)
    assert power(st, 1, "x") == 1000 and st.player(0).characters == []


def test_eb05_006_stussy():
    st = match(player(0, LEADER, characters=[ch("s", "EB05-006")]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    assert _activate(st, "s")
    for _ in range(6):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, 0, True)
        elif pc is not None:
            pick = "opt:1" if "opt:1" in pc.options else ("x" if "x" in pc.options else pc.options[0])
            choose(st, pc.seat, pick)
        else:
            break
    assert power(st, 1, "x") == 1000 and len(st.player(0).life) == 3


def test_eb05_007_monet():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["VE:1", "V:1:1000:Punk Hazard", "VE:2"]), player(1, OPP))
    play(st, 0, "EB05-007")
    _drain(st)
    assert len(st.player(0).hand) == 4
    st = match(player(0, LEADER, characters=[ch("m", "EB05-007")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert power(st, 0, "m") == 6000


def test_eb05_008_luffy_now():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["VE:1:red", "VE:1:red"]),
               player(1, OPP, characters=[ch("x", "V:5:7000", rested=True)]))
    st.player(0).hand = ["EB05-008", "EB05-009", "EB05-009"]
    play(st, 0, "EB05-008")
    _drain(st)
    assert power(st, 1, "x") == 0 and st.player(0).leader_don == 1
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB05-008"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-008")
    _drain(st)
    assert power(st, 0, "leader") == 9000


def test_eb05_009_fight_and_die():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("a", "V:1:4000"), ch("b", "V:5:5000")]), player(1, OPP))
    play(st, 0, "EB05-009")
    _drain(st)
    st.turn_seat = 1
    assert power(st, 0, "a") == 5000 and power(st, 0, "b") == 5000


def test_eb05_061_nami():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["EB05-009", "V:2:2000"]), player(1, OPP))
    st.player(0).hand = ["V:2:2000"]
    play(st, 0, "EB05-061")
    _drain(st)
    assert "V:2:2000" in _cids(st, 0)  # placeholders count as every colour
    st = match(player(0, LEADER, characters=[ch("n", "EB05-061", rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "n")
    _drain(st)
    assert _ids(st, 0) == ["n"] and len(st.player(0).life) == 3


FISH_L = "VL:5000:Fish-Man"


def test_eb05_010_robin_leader():
    st = match(player(0, "EB05-010", characters=[ch("w", "OP15-091", rested=True)]), player(1, OPP, leader_don=3), turn_seat=1)
    attack_unblocked(st, 1, "leader", "w")
    _drain(st)
    assert len(st.player(0).life) == 5
    # Not <Wisdom> (OP15-087 is <Strike>) → nothing.
    st = match(player(0, "EB05-010", characters=[ch("w", "OP15-087", rested=True)]), player(1, OPP, leader_don=3), turn_seat=1)
    attack_unblocked(st, 1, "leader", "w")
    _drain(st)
    assert len(st.player(0).life) == 4
    st = match(player(0, "EB05-010", characters=[ch("w", "OP15-091", rested=True)]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert _rested(st, 0) == []


def test_eb05_011_otohime():
    st = match(player(0, "VL:5000::Shirahoshi", don_active=1, don_given=1, life_face=[True, False, False, False]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB05-011")
    _drain(st)
    assert _rested(st, 1) == ["x"]
    st = match(player(0, "VL:5000::Shirahoshi", don_active=1, don_given=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB05-011")
    _drain(st)
    assert _rested(st, 1) == []


def test_eb05_012_camie():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "EB05-012")
    _drain(st)
    assert _rested(st, 1) == ["x"]


def test_eb05_013_shirley():
    st = match(player(0, FISH_L, don_active=1, don_given=1, characters=[ch("s", "EB05-013")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_eb05_014_shirahoshi():
    deck = ["V:3:3000::Megalo", "V:2:2000:Neptunian", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck + ["V:9:9000"]), player(1, OPP))
    play(st, 0, "EB05-014")
    _drain(st)
    act(st, 0, {"type": "select_search", "index": 0})
    act(st, 0, {"type": "select_search", "index": 1})
    act(st, 0, {"type": "confirm_search"})
    _search_pick(st)
    p = st.player(0)
    assert len(p.hand) == 2 and len(p.trash) == 3
    st = match(player(0, LEADER, characters=[ch("s", "EB05-014"), ch("n", "V:2:6000:Neptunian", summoning_sick=True)]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    assert can_attack(st, 0, "n")


def test_eb05_016_robin():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP15-087"]), player(1, OPP))
    play(st, 0, "EB05-016")
    _drain(st)
    assert "OP15-087" not in _cids(st, 0)  # <Strike>
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP15-104"]), player(1, OPP))
    play(st, 0, "EB05-016")
    _drain(st)
    assert "OP15-104" in _cids(st, 0)
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    take_trigger(st, 0, "EB05-016")
    _drain(st)
    assert _rested(st, 1) == ["x"]


def test_eb05_017_dancers():
    st = match(player(0, FISH_L, don_active=1, don_given=1, characters=[ch("d", "EB05-017")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).characters == []


def test_eb05_018_rebecca():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("x", "V:6:6000", rested=True)]))
    play(st, 0, "EB05-018")
    _drain(st)
    assert st.player(1).skip_untap_iids == ["x"]


def test_eb05_019_wano_counter_and_trigger():
    st = match(player(0, "VL:5000:Land of Wano", don_active=2, don_given=2, hand=["EB05-019"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-019")
    _drain(st)
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, hand=["V:3:6000:Land of Wano"]), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "EB05-019")
    _drain(st)
    assert "V:3:6000:Land of Wano" in _cids(st, 0)


def test_eb05_020_my_name_is_shirahoshi():
    st = match(player(0, "VL:5000::Shirahoshi", don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "EB05-020")
    _drain(st)
    assert len(st.player(0).hand) == 2 and st.player(0).leader_rested


def test_eb05_005_belo_betty_buffs_trigger_ra():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("a", "EB05-051"), ch("b", "EB05-051"), ch("c", "V:1:1000")]),
               player(1, OPP))
    play(st, 0, "EB05-005")
    _drain(st)
    assert power(st, 0, "a") == 6000 and power(st, 0, "b") == 6000 and power(st, 0, "c") == 1000


def test_eb05_020_needs_active_leader():
    st = match(player(0, "VL:5000::Shirahoshi", don_active=1, don_given=1, leader_rested=True), player(1, OPP))
    play(st, 0, "EB05-020")
    _drain(st)
    assert len(st.player(0).hand) == 0
