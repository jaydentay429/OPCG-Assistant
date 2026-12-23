"""OP-16 purple cards (OP16-060 to OP16-078) run in script mode."""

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
IMPEL_LEADER = "VL:5000:Impel Down"
OPP = "VL:5000"
IMP = "V:2:2000:Impel Down"
CP = "OP03-099"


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
NAVY_L = "VL:5000:Navy"
ADM = "V:3:3000:Admiral|Navy:AdmA"
ADM2 = "V:3:3000:Admiral|Navy:AdmB"
NAVY_C = "V:1:1000:Navy"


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


def test_all_op16_purple_ready():
    for n in range(60, 79):
        assert ready(f"OP16-{n:03d}"), n


def test_op16_060_sengoku_return_8_play_admirals():
    st = match(player(0, "OP16-060", don_active=8, don_given=8, hand=[ADM, ADM2, ADM, "V:1:1000"]), player(1, OPP))
    assert _activate(st, "leader")
    _drain(st)
    assert sorted(_cids(st, 0)) == sorted([ADM, ADM2]) and st.player(0).don_active == 0 and st.player(0).don_given == 0
    st = match(player(0, "OP16-060", don_active=7, don_rested=1, don_given=8, hand=[ADM]), player(1, OPP))
    assert not _activate(st, "leader") or _cids(st, 0) == []


def test_op16_061_and_062_vanilla():
    assert ready("OP16-061") and ready("OP16-062")


def test_op16_062_vanilla():
    test_op16_061_and_062_vanilla()


def test_op16_063_kuzan_don_and_no_blocker():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP))
    play(st, 0, "OP16-063")
    _drain(st)
    assert st.player(0).don_rested == 9
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("k", "OP16-063")]),
               player(1, OPP, characters=[ch("a", "V:2:2000"), ch("b", "OP16-044")]))
    assert _activate(st, "k")
    _drain(st)
    assert _don_total(st, 0) == 0
    # Q&A: may target a Character without [Blocker]; first option is fine here.
    assert not _activate(st, "k")


def test_op16_064_koby_search_not_koby():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=["OP16-064", NAVY_C] + ["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "OP16-064")
    _drain(st)
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "select_search"]
    assert [a["card_id"] for a in acts] == [NAVY_C]
    _search_pick(st)
    assert NAVY_C in st.player(0).hand


def test_op16_065_akainu_minus_6000_and_don():
    st = match(player(0, LEADER, don_active=7, don_rested=1, don_given=8), player(1, OPP, characters=[ch("a", "V:5:7000")]))
    play(st, 0, "OP16-065")
    _drain(st)
    assert power(st, 1, "a") == 1000 and _don_total(st, 0) == 7
    for lead, gained in ((NAVY_L, 2), (LEADER, 0)):
        st = match(player(0, lead, don_active=1, don_given=1, characters=[ch("s", "OP16-065")]), player(1, OPP))
        ok = _activate(st, "s")
        _drain(st)
        assert ok == bool(gained)
        assert st.player(0).don_active == (gained or 1)


def test_op16_066_sengoku_don_draw_trash():
    for lead, don, trashed in ((NAVY_L, 2, 2), (LEADER, 0, 0)):
        st = match(player(0, lead, don_active=5, don_given=5, hand=["V:1:1000"] * 2), player(1, OPP))
        play(st, 0, "OP16-066")
        _drain(st)
        assert st.player(0).don_rested == 5 + don and len(st.player(0).hand) == 2 and len(st.player(0).trash) == trashed


def test_op16_067_tsuru_search_then_trash_even_if_none():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:2:2000"], deck=["V:1:1000"] * 10), player(1, OPP))
    play(st, 0, "OP16-067")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == [] and "V:2:2000" in st.player(0).trash


def test_op16_068_law_don_and_attack_buff():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP16-068")
    _drain(st)
    assert st.player(0).don_active == 1
    for lead, want in (("VL:5000:Donquixote Pirates", 6000), (LEADER, 3000)):
        st = match(player(0, lead, characters=[ch("l", "OP16-068")]), player(1, OPP))
        act(st, 0, {"type": "attack", "attacker_iid": "l", "target_iid": "leader"})
        _drain(st)
        assert power(st, 0, "l") == want


def test_op16_069_doflamingo_don_on_play_and_attack():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP))
    play(st, 0, "OP16-069")
    _drain(st)
    assert st.player(0).don_active == 1
    act(st, 0, {"type": "end_turn"})
    st.turn_seat = 0
    st.phase = "main"
    for c in st.player(0).characters:
        c.summoning_sick = False
        c.rested = False
    before = _don_total(st, 0)
    act(st, 0, {"type": "attack", "attacker_iid": st.player(0).characters[0].iid, "target_iid": "leader"})
    _drain(st)
    assert _don_total(st, 0) == before + 1


def test_op16_070_rosinante_rest_2_for_don():
    for lead, gained in ((NAVY_L, 1), (LEADER, 0)):
        st = match(player(0, lead, don_active=4, don_given=4), player(1, OPP))
        play(st, 0, "OP16-070")
        _drain(st)
        assert _don_total(st, 0) == 4 + gained
        assert st.player(0).don_active == (0 if gained else 2)


def test_op16_071_benevolent_king():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP16-071")
    _drain(st)
    assert _don_total(st, 0) == 4 and st.player(0).hand == []
    st = match(player(0, LEADER, characters=[ch("k", "OP16-071", rested=True)]), player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "k")
    _drain(st)
    assert st.player(0).don_rested == 1


def test_op16_072_hannyabal_search_impel():
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=["V:1:1000:Impel Down"] + ["V:1:1000"] * 6), player(1, OPP))
    play(st, 0, "OP16-072")
    _drain(st)
    _search_pick(st)
    assert "V:1:1000:Impel Down" in st.player(0).hand


def test_op16_073_kizaru_don_and_end_of_turn():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP))
    play(st, 0, "OP16-073")
    _drain(st)
    assert st.player(0).don_active == 1 and st.player(0).don_rested == 8
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("k", "OP16-073", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    k = st.player(0).characters[0]
    assert not k.rested and "blocker" in keywords(st, 0, "k") and _don_total(st, 0) == 0


def test_op16_074_magellan_opponent_returns_don():
    st = match(player(0, IMPEL_LEADER, don_active=8, don_given=8), player(1, OPP, don_active=5, don_given=5))
    play(st, 0, "OP16-074")
    _drain(st)
    assert _don_total(st, 1) == 4
    st = match(player(0, LEADER, characters=[ch("m", "OP16-074", rested=True)]),
               player(1, OPP, don_given=6, leader_don=6), turn_seat=1)
    attack_unblocked(st, 1, "leader", "m")
    _drain(st)
    assert _don_total(st, 1) == 2


def test_op16_075_garp_navy_leader_don():
    for lead, add in ((NAVY_L, 2), (LEADER, 0)):
        st = match(player(0, lead, don_active=5, don_given=5), player(1, OPP))
        play(st, 0, "OP16-075")
        _drain(st)
        assert _don_total(st, 0) == 5 + add


def test_op16_076_three_admirals():
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("a", ADM), ch("b", ADM2), ch("x", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP16-076")
    _drain(st)
    _drain(st)
    assert power(st, 0, "a") == 5000 and power(st, 0, "x") == 1000
    for chars, want in (([ch("a", ADM)], 9000), ([], 5000)):
        st = match(player(0, LEADER, hand=["OP16-076"], don_active=1, don_given=1, characters=chars),
                   player(1, OPP, leader_don=1), turn_seat=1)
        _attack_me(st)
        act(st, 0, {"type": "block", "blocker_iid": None})
        ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP16-076"]
        if ev:
            act(st, 0, ev[0])
            pc = st.pending_choice
            if pc is not None:
                choose(st, 0, "leader")
            _drain(st)
        assert power(st, 0, "leader") == want


def test_op16_077_buddha_two_navy_then_trash():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=[NAVY_C, NAVY_C] + ["V:1:1000"] * 6), player(1, OPP))
    play(st, 0, "OP16-077")
    _drain(st)
    _search_pick(st)
    assert len(st.player(0).hand) == 1 and len([c for c in st.player(0).trash if c == NAVY_C]) == 1


def test_op16_078_marineford_search_and_activate():
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=[NAVY_C] + ["V:1:1000"] * 6), player(1, OPP))
    play(st, 0, "OP16-078")
    _drain(st)
    _search_pick(st)
    assert NAVY_C in st.player(0).hand
    st = match(player(0, LEADER, don_active=1, don_given=1, stages=[ch("s", "OP16-078")]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).stages[0].rested and _don_total(st, 0) == 0 and len(st.player(0).trash) == 1
