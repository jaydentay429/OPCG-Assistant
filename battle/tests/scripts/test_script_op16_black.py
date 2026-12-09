"""OP-16 black cards (OP16-079 to OP16-101) run in script mode."""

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



WANO_L = "VL:5000:Land of Wano"
WANO = "V:3:3000:Land of Wano"
BIG = "V:8:8000"


def _cost(st, seat, iid):
    from battle.engine import effective_character_cost

    inst = next(c for c in st.player(seat).characters if c.iid == iid)
    return effective_character_cost(st, seat, inst, catalog)


def test_all_op16_black_ready():
    for n in range(79, 102):
        assert ready(f"OP16-{n:03d}"), n


def test_op16_079_yamato_leader_rush_from_trash():
    st = match(player(0, "OP16-079", don_active=9, don_given=9, trash=[WANO]), player(1, OPP))
    play(st, 0, "OP16-085")
    _drain(st)
    played = next(c for c in st.player(0).characters if c.card_id == WANO)
    assert "rush" in keywords(st, 0, played.iid)
    momo = next(c for c in st.player(0).characters if c.card_id == "OP16-085")
    assert "rush" not in keywords(st, 0, momo.iid)  # played from hand


def test_op16_080_teach_cost_and_redirect():
    st = match(player(0, "OP16-080", characters=[ch("a", "V:2:2000")]), player(1, OPP))
    assert _cost(st, 0, "a") == 2
    st.turn_seat = 1
    assert _cost(st, 0, "a") == 3
    st = match(player(0, "OP16-080", hand=["OP16-107"], characters=[ch("b", "V:2:2000:Blackbeard Pirates"), ch("x", "V:3:3000", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st, "x")
    confirm(st, 0, True)
    for _ in range(4):
        pc = st.pending_choice
        if pc is None:
            break
        choose(st, 0, "b" if "b" in pc.options else pc.options[0])
    assert st.attack.target_iid == "b" and st.player(0).hand == []


def test_op16_081_otama_any_cost8():
    for mine, theirs, ok in (([ch("b", BIG)], [], True), ([], [ch("b", BIG)], True), ([], [], False)):
        st = match(player(0, LEADER, characters=[ch("o", "OP16-081"), *mine]), player(1, OPP, characters=[ch("a", "V:2:3000"), *theirs]))
        assert _activate(st, "o") == ok
        _drain(st)
        if ok:
            assert power(st, 1, "a") == 1000


def test_op16_082_kinemon_cost_and_search_trash_rest():
    st = match(player(0, LEADER, characters=[ch("k", "OP16-082")]), player(1, OPP))
    assert _cost(st, 0, "k") == 7
    st.turn_seat = 1
    assert _cost(st, 0, "k") == 7
    st = match(player(0, WANO_L, don_active=4, don_given=4, deck=[WANO] + ["V:1:1000"] * 8), player(1, OPP))
    play(st, 0, "OP16-082")
    _drain(st)
    _search_pick(st)
    assert WANO in st.player(0).hand and len(st.player(0).trash) == 4


def test_op16_083_oden_and_092_robin_trash_cost8():
    for cid in ("OP16-083", "OP16-092"):
        for hand, drew in (([BIG], 2), (["V:7:7000"], 0)):
            st = match(player(0, LEADER, don_active=5, don_given=5, hand=[cid, *hand]), player(1, OPP))
            play(st, 0, cid)
            _drain(st)
            assert len(st.player(0).hand) == (drew if drew else 1)


def test_op16_092_robin():
    test_op16_083_oden_and_092_robin_trash_cost8()


def test_op16_084_momonosuke_needs_cost_20():
    st = match(player(0, LEADER, don_active=9, don_given=9, trash=["OP16-085"], characters=[ch("m", "OP16-084")]), player(1, OPP))
    assert not _activate(st, "m")
    st.player(0).characters[0].cost_mod = 20
    assert _activate(st, "m")
    _drain(st)
    assert "OP16-085" in [c.card_id for c in st.player(0).characters] and "OP16-084" in st.player(0).trash


def test_op16_085_momonosuke_plays_wano_from_trash():
    st = match(player(0, LEADER, don_active=9, don_given=9, trash=["OP16-084", WANO]), player(1, OPP))
    play(st, 0, "OP16-085")
    _drain(st)
    assert sorted(_cids(st, 0)) == sorted(["OP16-085", WANO])


def test_op16_086_vanilla_and_088_blocker():
    st = match(player(0, LEADER, characters=[ch("u", "OP16-088")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "u") and ready("OP16-086")


def test_op16_088_blocker():
    test_op16_086_vanilla_and_088_blocker()


def test_op16_087_shinobu_trash_draw_momo_cost():
    st = match(player(0, WANO_L, don_active=2, don_given=2, characters=[ch("m", "OP16-084")]), player(1, OPP))
    play(st, 0, "OP16-087")
    _drain(st)
    assert _cids(st, 0) == ["OP16-084"] and len(st.player(0).hand) == 1 and _cost(st, 0, "m") == 25
    st = match(player(0, WANO_L, don_active=2, don_given=2), player(1, OPP))  # Q&A: works without Momonosuke
    play(st, 0, "OP16-087")
    _drain(st)
    assert _cids(st, 0) == [] and len(st.player(0).hand) == 1


def test_op16_089_mihawk_rush_char_and_cost_minus4():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"] * 2), player(1, OPP, characters=[ch("a", "V:5:5000")]))
    play(st, 0, "OP16-089")
    _drain(st)
    assert _cost(st, 1, "a") == 1 and len(st.player(0).hand) == 2
    assert "rush_character" in keywords(st, 0, st.player(0).characters[0].iid)


def test_op16_090_chopper_ko_cost1():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:2:2000")]))
    play(st, 0, "OP16-090")
    _drain(st)
    assert _ids(st, 1) == ["b"]


def test_op16_091_nami_search_trash_rest():
    for lead, got in ((WANO_L, True), (LEADER, False)):
        st = match(player(0, lead, don_active=1, don_given=1, deck=["OP16-091", WANO] + ["V:1:1000"] * 6), player(1, OPP))
        play(st, 0, "OP16-091")
        _drain(st)
        if got:
            acts = [a["card_id"] for a in legal_actions(st, 0, catalog) if a["type"] == "select_search"]
            assert acts == [WANO]
        _search_pick(st)
        assert (WANO in st.player(0).hand) == got


def test_op16_093_kuma_draw_trash_don():
    st = match(player(0, LEADER, don_active=3, don_rested=1, don_given=4), player(1, OPP))
    play(st, 0, "OP16-093")
    _drain(st)
    assert st.player(0).leader_don + sum(c.don_attached for c in st.player(0).characters) == 1


def test_op16_094_ace_opp_trash_and_wano_don():
    st = match(player(0, LEADER, characters=[ch("a", "OP16-094", rested=True)]),
               player(1, OPP, leader_don=1, hand=["V:1:1000"] * 3), turn_seat=1)
    attack_unblocked(st, 1, "leader", "a")
    for _ in range(4):
        if st.pending_choice is not None:
            choose(st, st.pending_choice.seat, st.pending_choice.options[0])
    _drain(st)
    assert len(st.player(1).hand) == 1
    st = match(player(0, LEADER, don_rested=1, don_given=1, characters=[ch("a", "OP16-094"), ch("x", "V:1:1000")]), player(1, OPP))
    assert _activate(st, "a")
    _drain(st)
    assert next(c for c in st.player(0).characters if c.iid == "a").don_attached == 1  # Q&A: Wano only (not x, not Leader)


def test_op16_095_luffy_unblockable_black_wano():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("w", WANO)]), player(1, OPP))
    play(st, 0, "OP16-095")
    _drain(st)
    assert "blockerless" in keywords(st, 0, "w")


def test_op16_096_yamato_unblockable_ko_replay():
    st = match(player(0, LEADER, trash=["OP16-098"], characters=[ch("y", "OP16-096", rested=True)]),
               player(1, OPP, leader_don=4), turn_seat=1)
    assert "blockerless" in keywords(st, 0, "y")
    attack_unblocked(st, 1, "leader", "y")
    _drain(st)
    assert _cids(st, 0) == ["OP16-098"]


def test_op16_097_yamato_add_then_play():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["V:2:2000"], trash=[WANO]), player(1, OPP))
    play(st, 0, "OP16-097")
    _drain(st)
    assert WANO in st.player(0).hand or WANO in _cids(st, 0)
    assert "V:2:2000" in _cids(st, 0) or WANO in _cids(st, 0)
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["V:2:2000"]), player(1, OPP))  # Q&A: play even if none added
    play(st, 0, "OP16-097")
    _drain(st)
    assert "V:2:2000" in _cids(st, 0)


def test_op16_098_yamato_draw_and_swap():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP16-098")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, trash=["OP16-096"], characters=[ch("y", "OP16-098")]), player(1, OPP))
    assert _activate(st, "y")
    _drain(st)
    assert _cids(st, 0) == ["OP16-096"]
    st = match(player(0, LEADER, trash=["OP16-097"], characters=[ch("y", "OP16-098")]), player(1, OPP))
    assert _activate(st, "y")  # OP16-097 is cost 8 black Yamato too
    _drain(st)
    assert _cids(st, 0) == ["OP16-097"]


def test_op16_099_cut_chains():
    st = match(player(0, LEADER, don_active=7, don_given=7, deck=[WANO] + ["V:1:1000"] * 9), player(1, OPP))
    play(st, 0, "OP16-099")
    _drain(st)
    assert _cids(st, 0) == [WANO] and len(st.player(0).deck) == 5
    st = match(player(0, LEADER, hand=["OP16-099"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP16-099")
    assert power(st, 0, "leader") == 8000


def test_op16_100_glacier_slash_needs_ko_this_turn():
    for koed, active in ((True, True), (False, False)):
        st = match(player(0, "VL:5000::Yamato", hand=["OP16-100"], don_active=3, don_given=3), player(1, OPP))
        st.player(0).leader_rested = True
        st.player(0).opp_char_koed_this_turn = koed
        play(st, 0, "OP16-100")
        _drain(st)
        assert (not st.player(0).leader_rested) == active
    st = match(player(0, LEADER, hand=["OP16-090"], don_active=3, don_given=3), player(1, OPP, characters=[ch("a", "V:1:1000")]))
    play(st, 0, "OP16-090")
    _drain(st)
    assert st.player(0).opp_char_koed_this_turn


def test_op16_101_mahoroba_counts_itself_in_trash():
    for trash, kod in ((9, True), (8, False)):
        st = match(player(0, LEADER, don_active=2, don_given=2, trash=["V:1:1000"] * trash),
                   player(1, OPP, characters=[ch("a", "V:2:2000")]))
        play(st, 0, "OP16-101")
        _drain(st)
        assert (_ids(st, 1) == []) == kod, trash
    st = match(player(0, LEADER, trash=["OP16-098"]), player(1, OPP))
    take_trigger(st, 0, "OP16-101")
    _drain(st)
    assert "OP16-098" in st.player(0).hand
