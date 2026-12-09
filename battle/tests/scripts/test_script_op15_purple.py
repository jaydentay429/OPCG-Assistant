"""OP-15 purple cards (OP15-058 to OP15-078) run in script mode."""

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



ENEL_L = "VL:5000::Enel"


def _don_total(st, seat):
    p = st.player(seat)
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def test_all_op15_purple_ready():
    for n in range(58, 79):
        assert ready(f"OP15-{n:03d}"), n


def test_op15_058_enel_leader():
    st = match(player(0, "OP15-058", don_given=0, characters=[ch("c", "V:1:1000")]), player(1, OPP))
    st.player(0).turns_completed = 1
    assert _activate(st, "leader")
    _drain(st)
    p = st.player(0)
    assert p.don_given == 5 and p.characters[0].don_attached == 4 and p.don_active == 1
    st = match(player(0, "OP15-058", don_given=0), player(1, OPP))
    st.player(0).turns_completed = 0  # first turn: Q&A says nothing happens
    assert not _activate(st, "leader")


def test_op15_059_amazon_opponent_chooses():
    st = match(player(0, LEADER, characters=[ch("a", "OP15-059")]), player(1, OPP, leader_don=1, don_active=2, don_given=3), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    pc = st.pending_choice
    assert pc is not None and pc.seat == 1
    choose(st, 1, pc.options[0])
    _drain(st)
    assert st.player(1).don_given == 2


def test_op15_060_enel():
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("e", "OP15-060")]), player(1, OPP))
    assert power(st, 0, "e") == 10000
    st.player(0).don_active = 7
    st.player(0).don_given = 7
    assert power(st, 0, "e") == 8000
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("e", "OP15-060")]), player(1, OPP))
    assert _activate(st, "e")
    _drain(st)
    assert "blocker" in keywords(st, 0, "e") and _don_total(st, 0) == 0  # Q&A: works with an empty hand


def test_op15_061_ohm_and_063_066_067_don_minus_draw():
    for cid in ("OP15-061", "OP15-063", "OP15-066", "OP15-067"):
        st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP))
        play(st, 0, cid)
        _drain(st)
        assert len(st.player(0).hand) == 1 and _don_total(st, 0) == 1, cid


def test_op15_063_gedatsu():
    test_op15_061_ohm_and_063_066_067_don_minus_draw()
    st = match(player(0, LEADER, characters=[ch("g", "OP15-063", rested=True)]),
               player(1, OPP, leader_don=1, characters=[ch("a", "V:1:2000"), ch("b", "V:1:3000")]), turn_seat=1)
    attack_unblocked(st, 1, "leader", "g")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op15_066_satori():
    test_op15_061_ohm_and_063_066_067_don_minus_draw()


def test_op15_067_shura_rush():
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("s", "OP15-067")]), player(1, OPP))
    assert "rush" in keywords(st, 0, "s")


def test_op15_062_vanilla():
    assert ready("OP15-062")


def test_op15_064_kotori_and_072_hotori():
    trio = [ch("k", "OP15-064"), ch("s", "OP15-066"), ch("h", "OP15-072")]
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=trio), player(1, OPP, characters=[ch("a", "V:5:5000")]))
    assert _activate(st, "k")
    _drain(st)
    assert _rested(st, 1) == ["a"]
    assert _activate(st, "h")
    _drain(st)
    assert power(st, 1, "a") == 2000
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("k", "OP15-064")]), player(1, OPP, characters=[ch("a", "V:5:5000")]))
    assert not _activate(st, "k")


def test_op15_072_hotori():
    test_op15_064_kotori_and_072_hotori()


def test_op15_065_goro_reveal():
    for top, gain in (("V:2:2000", 1), ("V:3:3000", 0)):
        st = match(player(0, LEADER, don_active=3, don_given=3, deck=[top] + ["V:1:1000"] * 5), player(1, OPP))
        play(st, 0, "OP15-065")
        _drain(st)
        assert _don_total(st, 0) == 3 + gain


def test_op15_068_heavenly_warriors():
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("h", "OP15-068")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "h")
    st.player(0).don_active = 7
    assert "blocker" not in keywords(st, 0, "h")


def test_op15_069_nola_return_don_instead():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("n", "OP15-069"), ch("x", "V:5:6000")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    play(st, 1, "OP16-090")
    _drain(st)
    assert len(st.player(0).characters) == 2 and _don_total(st, 0) == 1


def test_op15_070_fuza_and_071_holly():
    st = match(player(0, LEADER, characters=[ch("f", "OP15-070"), ch("s", "OP15-067"), ch("h", "OP15-071"), ch("o", "OP15-061")]), player(1, OPP))
    assert "blockerless" in keywords(st, 0, "f") and "blockerless" in keywords(st, 0, "s")
    assert "double_attack" in keywords(st, 0, "h") and "double_attack" in keywords(st, 0, "o")
    st.turn_seat = 1
    assert power(st, 0, "f") == 6000 and power(st, 0, "s") == 6000 and power(st, 0, "o") == 6000


def test_op15_071_holly():
    test_op15_070_fuza_and_071_holly()


def test_op15_073_yama():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000:Vassals", "V:2:2000:Vassals"]), player(1, OPP))
    play(st, 0, "OP15-073")
    _drain(st)
    assert "V:1:1000:Vassals" in _cids(st, 0) and "V:2:2000:Vassals" in st.player(0).hand


def test_op15_074_varie():
    st = match(player(0, ENEL_L, don_active=1, don_given=1, characters=[ch("c", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP15-074")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).characters[0].cost_until_end == [{"amount": 2, "expire_seat": 1}]


def test_op15_075_el_thor():
    st = match(player(0, ENEL_L, don_active=1, don_given=1), player(1, OPP, characters=[ch("a", "V:2:3000")]))
    play(st, 0, "OP15-075")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and _ids(st, 1) == []


def test_op15_076_kiten():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("a", "V:2:3000")]))
    play(st, 0, "OP15-076")
    _drain(st)
    assert st.player(0).hand == [] and power(st, 1, "a") == 2000  # not Enel: no draw, −1000 still applies


def test_op15_077_lightning_dragon():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("a", "V:5:6000", rested=True)]))
    play(st, 0, "OP15-077")
    _drain(st)
    assert len(st.player(0).hand) == 1 and "a" in st.player(1).skip_untap_iids


def test_op15_078_mamaragan():
    st = match(player(0, LEADER, don_active=2, don_given=2), player(1, OPP, characters=[ch("a", "V:5:5000")]))
    play(st, 0, "OP15-078")
    _drain(st)
    assert _rested(st, 1) == ["a"] and len(st.player(0).hand) == 1
    st = match(player(0, LEADER, hand=["OP15-078"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP15-078")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and len(st.player(0).hand) == 1
