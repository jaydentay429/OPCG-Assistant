"""EB-05 blue and purple cards (EB05-021 to EB05-040) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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


def test_all_eb05_blue_purple_ready():
    for n in range(21, 41):
        assert ready(f"EB05-{n:03d}"), n


def test_eb05_021_alvida():
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["V:8:8000:Cross Guild", "V:1:1000"], deck=["V:1:1000"] * 4),
               player(1, OPP))
    play(st, 0, "EB05-021")
    _drain(st)
    assert "V:8:8000:Cross Guild" in _cids(st, 0)
    st.player(0).don_active = 5
    assert not any(a.get("type") == "play" and a.get("card_id") == "V:1:1000" for a in legal_actions(st, 0, catalog))


def test_eb05_022_octopako():
    st = match(player(0, LEADER, characters=[ch("o", "EB05-022", rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "o")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_eb05_023_osome():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["VE:1", "VE:2", "V:1:1000"], deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "EB05-023")
    _drain(st)
    assert sorted(st.player(0).hand) == sorted(["V:1:1000"] + ["V:2:2000"] * 3)
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["VE:1", "V:1:1000"], deck=["V:2:2000"] * 5), player(1, OPP))
    play(st, 0, "EB05-023")
    _drain(st)
    assert len(st.player(0).hand) == 2 and len(st.player(0).trash) == 0


def test_eb05_024_sadi():
    st = match(player(0, "VL:5000:Impel Down", characters=[ch("s", "EB05-024")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s")
    st = match(player(0, LEADER, characters=[ch("s", "EB05-024")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "s")


def test_eb05_025_domino():
    st = match(player(0, LEADER, deck=["V:1:1000", "V:2:2000:Impel Down", "V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "EB05-025")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Impel Down"]


def test_eb05_026_and_032_vanilla():
    assert ready("EB05-026") and ready("EB05-032")


def test_eb05_032_vanilla():
    test_eb05_026_and_032_vanilla()


def test_eb05_027_hibari():
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=["V:1:1000"] * 5), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "EB05-027")
    _drain(st)
    assert len(st.player(0).hand) == 1 and _ids(st, 1) == [] and st.player(1).deck[-1] == "V:2:2000"


def test_eb05_028_hancock():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, hand=["V:1:1000"] * 9))
    play(st, 0, "EB05-028")
    _drain(st)
    assert len(st.player(1).hand) == 5
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, hand=["V:1:1000"] * 8))
    play(st, 0, "EB05-028")
    _drain(st)
    assert len(st.player(1).hand) == 8


def test_eb05_029_kimono_cage():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "EB05-029")
    _drain(st)
    assert _ids(st, 1) == [] and "V:6:6000" in st.player(1).hand
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "EB05-029")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_eb05_030_take_care():
    st = match(player(0, "VL:5000::Nami", don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB05-030")
    _drain(st)
    assert _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["EB05-030"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-030")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and len(st.player(0).hand) == 1


def test_eb05_031_reiju():
    st = match(player(0, "VL:5000:The Vinsmoke Family", don_active=5, don_given=5, deck=["V:1:1000"] * 12), player(1, OPP))
    play(st, 0, "EB05-031")
    _drain(st)
    assert len(st.player(0).trash) == 10 and _don_total(st, 0) == 4
    st = match(player(0, LEADER, don_given=0, characters=[ch("r", "EB05-031")]), player(1, OPP, characters=[ch("x", "V:8:8000")]))
    assert _activate(st, "r")
    _drain(st)
    assert st.player(0).don_active == 4
    st = match(player(0, LEADER, characters=[ch("r", "EB05-031")]), player(1, OPP, characters=[ch("x", "V:8:7000")]))
    assert not _activate(st, "r")


def test_eb05_033_robin():
    st = match(player(0, "VL:5000:Straw Hat Crew", don_active=1, don_given=1, hand=[], deck=["V:1:1000"] * 5),
               player(1, OPP, don_active=7, don_given=7))
    play(st, 0, "EB05-033")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 1 and p.don_rested == 5  # 1 paid + 4 added
    st = match(player(0, "VL:5000:Straw Hat Crew", don_active=2, don_given=2), player(1, OPP, don_active=7, don_given=7))
    play(st, 0, "EB05-033")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_eb05_034_sugar():
    for field, hit in ((9, True), (8, False)):
        st = match(player(0, LEADER, don_active=field, don_given=field), player(1, OPP, characters=[ch("x", "V:5:5000")]))
        play(st, 0, "EB05-034")
        _drain(st)
        assert (power(st, 1, "x") == 1000) is hit, field


def test_eb05_035_speed():
    deck = ["V:2:3000:SMILE", "V:3:5000:SMILE", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=6, don_given=6, deck=deck), player(1, OPP))
    play(st, 0, "EB05-035")
    _drain(st)
    act(st, 0, {"type": "select_search", "index": 0})
    act(st, 0, {"type": "select_search", "index": 1})
    act(st, 0, {"type": "confirm_search"})
    _search_pick(st)
    assert sorted(_cids(st, 0)) == sorted(["EB05-035", "V:2:3000:SMILE", "V:3:5000:SMILE"])


def test_eb05_036_tsuru():
    st = match(player(0, "VL:5000:Navy", don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "EB05-036")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).don_rested == 5


def test_eb05_037_black_maria():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["V:1:1000:Animal Kingdom Pirates", "V:1:1000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "EB05-037")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:1:1000:Animal Kingdom Pirates"]


def test_eb05_038_russian():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("p", "V:3:4000::Senor Pink"), ch("q", "V:3:4000")]), player(1, OPP))
    play(st, 0, "EB05-038")
    _drain(st)
    assert power(st, 0, "p") == 7000 and power(st, 0, "q") == 4000


def test_eb05_039_pink_hornet():
    st = match(player(0, "VL:5000:The Vinsmoke Family", don_active=2, don_given=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB05-039")
    _drain(st)
    assert power(st, 1, "x") == 1000 and _don_total(st, 0) == 1
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["EB05-039"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-039")
    _drain(st)
    assert power(st, 0, "leader") == 9000


def test_eb05_040_you_need_me():
    st = match(player(0, "VL:5000:Donquixote Pirates", don_active=1, don_given=1, deck=["V:1:1000"] * 5), player(1, OPP))
    st.player(0).don_active = 2
    st.player(0).don_given = 2
    play(st, 0, "EB05-040")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 2 and _don_total(st, 0) == 1
    st = match(player(0, LEADER, hand=["EB05-040"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-040")
    _drain(st)
    assert power(st, 0, "leader") == 7000
