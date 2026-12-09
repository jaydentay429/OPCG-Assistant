"""EB-05 black and yellow cards (EB05-041 to EB05-060) run in script mode."""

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


def test_all_eb05_black_yellow_ready():
    for n in range(41, 61):
        assert ready(f"EB05-{n:03d}"), n


def test_eb05_041_and_058_vanilla():
    assert ready("EB05-041") and ready("EB05-058")


def test_eb05_058_vanilla():
    test_eb05_041_and_058_vanilla()


def test_eb05_042_shinobu():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "EB05-042")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2


def _ko_mine(st, iid, don=1):
    st.turn_seat = 1
    st.player(1).leader_don = max(st.player(1).leader_don, don)
    attack_unblocked(st, 1, "leader", iid)


def test_eb05_043_perona():
    st = match(player(0, LEADER, characters=[ch("p", "EB05-043", rested=True)]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    _ko_mine(st, "p", 1)
    for _ in range(6):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif pc is not None:
            choose(st, pc.seat, "opt:1" if "opt:1" in pc.options else pc.options[0])
        else:
            break
    assert _rested(st, 1) == ["x"]


def test_eb05_044_ms_fathers_day():
    for opp_cost, hit in ((0, True), (1, False)):
        st = match(player(0, "VL:5000:Baroque Works", don_active=2, don_given=2),
                   player(1, OPP, characters=[ch("x", f"V:{opp_cost}:1000")]))
        play(st, 0, "EB05-044")
        _drain(st)
        assert (power(st, 1, "leader") == 4000) is hit


def test_eb05_045_ms_monday():
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=["V:1:1000:Baroque Works", "V:1:1000", "V:1:1000", "V:9:9000"]), player(1, OPP))
    play(st, 0, "EB05-045")
    _drain(st)
    _search_pick(st)
    p = st.player(0)
    assert p.characters == [] and p.hand == ["V:1:1000:Baroque Works"] and len(p.trash) == 3


def test_eb05_046_yamato():
    st = match(player(0, LEADER, characters=[ch("y", "EB05-046")]), player(1, OPP, characters=[ch("x", "V:7:8000")]))
    assert "blocker" in keywords(st, 0, "y") and power(st, 0, "y") == 8000
    st = match(player(0, LEADER, characters=[ch("y", "EB05-046")]), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    assert "blocker" not in keywords(st, 0, "y") and power(st, 0, "y") == 5000
    st = match(player(0, LEADER, hand=["V:1:1000"], trash=["V:1:1000"] * 9, characters=[ch("y", "EB05-046")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_eb05_047_ripley():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:1:1000"], trash=["V:2:2000"]), player(1, OPP))
    play(st, 0, "EB05-047")
    _drain(st)
    assert "V:2:2000" in _cids(st, 0)
    r = next(c for c in st.player(0).characters if c.card_id == "EB05-047")
    from battle.engine import effective_character_cost
    assert effective_character_cost(st, 0, r, catalog) == 16


def test_eb05_048_hedgehog_stinger():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("b", "V:1:1000:Baroque Works"), ch("a", "V:5:5000")]),
               player(1, OPP, characters=[ch("x", "OP15-112")]))
    st.player(1).characters[0].cost_mod = -4
    play(st, 0, "EB05-048")
    _drain(st)
    assert _ids(st, 0) == ["a"]
    act(st, 0, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    blocks = [a for a in legal_actions(st, 1, catalog) if a.get("type") == "block" and a.get("blocker_iid")]
    assert blocks == []
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB05-048"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-048")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_eb05_049_special_hollow():
    tb = "V:1:1000:Thriller Bark Pirates"
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("t", tb)]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB05-049")
    _drain(st)
    assert _ids(st, 0) == [] and st.player(1).characters[0].cost_mod == -3
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB05-049"], characters=[ch("t", tb)]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-049")
    _drain(st)
    assert power(st, 0, "leader") == 9000 and _ids(st, 0) == []


def test_eb05_050_atlas():
    st = match(player(0, LEADER, deck=["V:1:1000", "OP15-104", "V:1:1000", "V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "EB05-050")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["OP15-104"]


def test_eb05_051_ahiru():
    st = match(player(0, LEADER, don_active=3, don_given=3, life=["V:1:1000"] * 2),
               player(1, OPP, life=["V:1:1000"] * 2, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    play(st, 0, "EB05-051")
    _drain(st)
    assert _rested(st, 1) == ["x"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "EB05-051")
    _drain(st)
    assert "EB05-051" in _cids(st, 0)


def test_eb05_052_gloriosa():
    st = match(player(0, LEADER, characters=[ch("g", "EB05-052")]), player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "leader")
    _drain(st)
    assert len(st.player(0).life) == 4 and st.player(0).characters == []


def test_eb05_053_praline():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("p", "EB05-053")]), player(1, OPP, hand=["V:1:1000"] * 9))
    act(st, 0, {"type": "attack", "attacker_iid": "p", "target_iid": "leader"})
    _drain(st)
    assert len(st.player(0).life) == 5 and st.player(0).hand == []
    st = match(player(0, LEADER, hand=["V:1:1000"], life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "EB05-053")
    _drain(st)
    assert "EB05-053" in _cids(st, 0)


def test_eb05_054_brulee():
    st = match(player(0, LEADER, hand=["V:3:4000:Big Mom Pirates", "V:2:4000:Big Mom Pirates", "V:2:3000:Big Mom Pirates"]), player(1, OPP))
    take_trigger(st, 0, "EB05-054")
    _drain(st)
    assert sorted(_cids(st, 0)) == ["V:2:4000:Big Mom Pirates", "V:3:4000:Big Mom Pirates"]


def test_eb05_055_nami():
    st = match(player(0, "EB05-010", don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "EB05-055")
    _drain(st)
    assert len(st.player(0).life) == 5
    st = match(player(0, LEADER, hand=["V:1:1000"], life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "EB05-055")
    _drain(st)
    assert "EB05-055" in _cids(st, 0)


def test_eb05_056_olvia():
    st = match(player(0, "VL:5000::Nico Robin", don_active=1, don_given=1, hand=["EB05-055"]), player(1, OPP))
    play(st, 0, "EB05-056")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "EB05-056")
    _drain(st)
    assert "EB05-056" in _cids(st, 0)


def test_eb05_057_nojiko():
    st = match(player(0, "EB05-010", don_rested=1, don_given=1, characters=[ch("n", "EB05-057")]), player(1, OPP))
    assert _activate(st, "n")
    _drain(st)
    assert st.player(0).leader_don == 1
    st = match(player(0, LEADER, hand=["EB05-055"], life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "EB05-057")
    _drain(st)
    assert "EB05-055" in _cids(st, 0)


def test_eb05_059_pudding():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", "V:3:4000:Big Mom Pirates", rested=True)]),
               player(1, OPP))
    play(st, 0, "EB05-059")
    _drain(st)
    _ko_mine(st, "b", 2)
    _drain(st)
    assert _ids(st, 0) == ["b"]


def test_eb05_060_lilith():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("e", "V:5:6000:Egghead")]), player(1, OPP))
    play(st, 0, "EB05-060")
    _drain(st)
    assert len(st.player(0).life) == 5 and _ids(st, 0) == []
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB05-060"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB05-060")
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).life_face[0] is True
