"""EB-04 red, green and blue cards (EB04-001 to EB04-029) run in script mode."""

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
    st = match(player(0, "EB04-001", life=["V:1:1000"]), player(1, OPP))
    _activate(st, "leader")
    _drain(st)
    assert len(st.player(0).life) == 1


def test_eb04_002_bonney():
    deck = ["V:1:1000:Egghead::Jewelry Bonney", "V:1:1000", "V:2:2000:Straw Hat Crew", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000:Egghead:Jewelry Bonney", "V:1:1000", "V:2:2000:Straw Hat Crew", "V:1:1000"]),
               player(1, OPP))
    del deck
    play(st, 0, "EB04-002")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Straw Hat Crew"]


def test_eb04_003_smoker_tashigi():
    st = match(player(0, "VL:5000:Navy", characters=[ch("s", "EB04-003")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "leader") == 7000
    st.turn_seat = 0
    assert power(st, 0, "leader") == 5000


def test_eb04_004_zeff():
    st = match(player(0, LEADER, characters=[ch("z", "EB04-004")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_eb04_005_law():
    st = match(player(0, LEADER, characters=[ch("l", "EB04-005")]), player(1, OPP, characters=[ch("a", "V:3:5000")]))
    assert not can_attack(st, 0, "l")
    st.player(1).characters.append(ch("b", "V:4:6000"))
    assert can_attack(st, 0, "l")


def test_eb04_006_moda():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000"] * 6 + ["EB04-010"]), player(1, OPP))
    play(st, 0, "EB04-006")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["EB04-010"]


def test_eb04_007_zoro():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, characters=[ch("x", "V:7:8000", rested=True)]))
    play(st, 0, "EB04-007")
    _drain(st)
    iid = _ids(st, 0)[0]
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000
    st.turn_seat = 0
    assert _activate(st, iid)
    _drain(st)
    assert any(a.get("attacker_iid") == iid and a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog))


def test_eb04_008_distorted_future():
    st = match(player(0, LEADER, don_active=1, don_given=1, life=["V:1:1000"] * 2), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "EB04-008")
    _drain(st)
    assert power(st, 1, "x") == 2000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB04-008"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB04-008")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_eb04_009_rayleigh_farewell():
    st = match(player(0, "VL:5000::Silvers Rayleigh", don_active=1, don_given=1), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "EB04-009")
    _drain(st)
    assert power(st, 1, "x") == 3000 and st.player(0).leader_don == 1
    st = match(player(0, "VL:5000::Silvers Rayleigh", hand=["EB04-009"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB04-009")
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_eb04_010_lulucia():
    st = match(player(0, LEADER, stages=[ch("s", "EB04-010")], characters=[ch("a", "V:1:1000"), ch("b", "V:2:2000")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "a") == 6000 and power(st, 0, "b") == 2000
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, characters=[ch("x", "V:5:6000", don_attached=0)]))
    play(st, 0, "EB04-010")
    _drain(st)
    assert power(st, 1, "x") == 0


def test_eb04_011_scaled_neptunian():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["V:1:1000"], characters=[ch("n", "V:2:2000:Neptunian")],
                      deck=["V:3:3000"] * 4), player(1, OPP))
    play(st, 0, "EB04-011")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 2


def test_eb04_012_kikunojo():
    st = match(player(0, "VL:5000:Land of Wano", don_active=7, don_given=7, leader_rested=True), player(1, OPP))
    play(st, 0, "EB04-012")
    _drain(st)
    assert _activate(st, _ids(st, 0)[0])
    _drain(st)
    assert not st.player(0).leader_rested


def test_eb04_013_carrot():
    st = match(player(0, "VL:5000:Minks", don_active=8, don_given=8, leader_rested=True,
                      characters=[ch("a", "V:1:1000:Minks", rested=True), ch("b", "V:1:1000:Minks", rested=True)]), player(1, OPP))
    play(st, 0, "EB04-013")
    _drain(st)
    assert not st.player(0).leader_rested and _rested(st, 0) == []


def test_eb04_014_sukiyaki():
    st = match(player(0, "VL:5000:Land of Wano", don_rested=1, don_given=1, characters=[ch("s", "EB04-014")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s") and _activate(st, "s")
    _drain(st)
    assert st.player(0).leader_don == 1


def test_eb04_015_jinbe():
    st = match(player(0, "VL:5000:Fish-Man", don_active=1, don_given=1, hand=["V:6:7000"], characters=[ch("j", "EB04-015", rested=True)]),
               player(1, OPP, leader_don=4), turn_seat=1)
    attack_unblocked(st, 1, "leader", "j")
    _drain(st)
    assert _cids(st, 0) == ["V:6:7000"]


def test_eb04_016_bird_neptunian():
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("b", "EB04-016")]), player(1, OPP))
    assert _activate(st, "b")
    _drain(st)
    assert st.player(0).don_active == 1 and st.player(0).cannot_active_don_by_character
    nep = [ch("b", "EB04-016"), ch("n1", "V:1:1000:Neptunian"), ch("n2", "V:1:1000:Neptunian")]
    st = match(player(0, LEADER, characters=nep), player(1, OPP, characters=[ch("x", "V:8:8000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "b", "target_iid": "leader"})
    _drain(st)
    assert _rested(st, 1) == ["x"]


def test_eb04_017_mystoms():
    minks = [ch("m", "EB04-017"), ch("a", "V:1:1000:Minks"), ch("b", "V:1:1000:Minks")]
    st = match(player(0, LEADER, characters=minks), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    from battle.engine import effective_character_cost
    assert effective_character_cost(st, 1, st.player(1).characters[0], catalog) == 4
    st = match(player(0, "VL:5000:Minks", don_active=6, don_given=6, hand=["V:5:5000:Minks"]), player(1, OPP))
    play(st, 0, "EB04-017")
    _drain(st)
    assert "V:5:5000:Minks" in _cids(st, 0)


def test_eb04_018_megalo():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:7:8000", rested=True)]))
    play(st, 0, "EB04-018")
    _drain(st)
    assert _ids(st, 1) == []


def test_eb04_019_eleclaw():
    st = match(player(0, "VL:5000:Minks", don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB04-019")
    _drain(st)
    assert st.player(1).characters[0].cost_mod == -3
    st = match(player(0, "VL:5000:Minks", don_active=1, don_given=1, hand=["EB04-019"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB04-019")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_eb04_020_shark_brick_fist():
    st = match(player(0, "VL:5000:Fish-Man", don_active=1, don_given=1, hand=["EB04-020"], characters=[ch("f", "V:2:2000:Fish-Man", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB04-020")
    _drain(st)
    assert power(st, 0, "leader") == 8000 and _rested(st, 0) == []
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "EB04-020")
    _drain(st)
    assert _rested(st, 1) == ["x"]


def test_eb04_021_igaram():
    st = match(player(0, "VL:5000::Nefeltari Vivi", don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "EB04-021")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_rested=1, don_given=1, hand=["V:1:1000"], characters=[ch("i", "EB04-021")]), player(1, OPP))
    assert _activate(st, "i")
    _drain(st)
    assert st.player(0).leader_don == 1


def test_eb04_022_issho():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:1:1000"] * 2), player(1, OPP, hand=["V:2:2000"] * 6))
    play(st, 0, "EB04-022")
    _drain(st)
    assert len(st.player(1).hand) == 4
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("i", "EB04-022", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "i", "target_iid": "leader"})
    _drain(st)
    assert power(st, 1, "x") == 1000


def test_eb04_023_chaka_pell():
    st = match(player(0, LEADER, don_active=8, don_given=8), player(1, OPP))
    play(st, 0, "EB04-023")
    _drain(st)
    assert len(st.player(0).hand) == 2 and power(st, 0, "leader") == 0


def test_eb04_024_terracotta():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("t", "EB04-024"), ch("a", "V:3:3000:Alabasta")]), player(1, OPP))
    assert _activate(st, "t")
    for _ in range(6):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, 0, True)
        elif pc is not None:
            choose(st, pc.seat, "a" if "a" in pc.options else pc.options[0])
        else:
            break
    assert "blockerless" in keywords(st, 0, "a")


def test_eb04_025_vivi():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["V:8:8000:Alabasta"]), player(1, OPP, hand=["V:1:1000"]))
    play(st, 0, "EB04-025")
    _drain(st)
    assert "V:8:8000:Alabasta" in _cids(st, 0) and st.player(1).hand == []


def test_eb04_026_bluegrass():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "EB04-026")
    _drain(st)
    assert _ids(st, 1) == []


def test_eb04_027_hancock():
    st = match(player(0, LEADER, hand=["EB05-051"]), player(1, OPP))
    take_trigger(st, 0, "EB04-027")
    _drain(st)
    assert "EB05-051" in _cids(st, 0)


def test_eb04_028_ice_time():
    st = match(player(0, "VL:5000:Navy", don_active=5, don_given=5, hand=["V:1:1000"]),
               player(1, OPP, characters=[ch("a", "V:5:6000"), ch("b", "V:5:7000")]))
    play(st, 0, "EB04-028")
    _drain(st)
    st.turn_seat = 1
    assert not can_attack(st, 1, "a") and not can_attack(st, 1, "b")


def test_eb04_029_ladys_teardrops():
    st = match(player(0, "VL:5000::Sanji", don_active=1, don_given=1, deck=["V:1:1000", "VE:1", "V:1:1000"]), player(1, OPP))
    play(st, 0, "EB04-029")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["VE:1"] and len(st.player(0).trash) == 3
    st = match(player(0, "VL:5000::Sanji", don_active=1, don_given=1, hand=["EB04-029", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB04-029")
    _drain(st)
    assert power(st, 0, "leader") == 9000
