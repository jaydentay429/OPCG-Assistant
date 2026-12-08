"""OP-16 yellow cards (OP16-102 to OP16-119) run in script mode."""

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



BB_L = "VL:5000:Blackbeard Pirates"
BB_C = "V:1:1000:Blackbeard Pirates"
FULLALEAD = next(k for k, v in catalog.__globals__["_CARDS"].items()
                 if isinstance(v, dict) and v.get("name_en") == "Fullalead" and str(v.get("card_type_en") or "").lower() == "stage")


def _ko_mine(st, iid, *, opp_don=4):
    st.player(1).leader_don = opp_don
    attack_unblocked(st, 1, "leader", iid)
    _drain(st)


def test_all_op16_yellow_ready():
    for n in [*range(102, 118), 118, 119]:
        assert ready(f"OP16-{n:03d}"), n


def test_op16_102_pizarro_plays_fullalead():
    for zone in ("hand", "trash"):
        st = match(player(0, LEADER, characters=[ch("p", "OP16-102", rested=True)], **{zone: [FULLALEAD]}), player(1, OPP), turn_seat=1)
        _ko_mine(st, "p")
        assert [s.card_id for s in st.player(0).stages] == [FULLALEAD], zone
    st = match(player(0, LEADER, trash=[FULLALEAD]), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP16-102")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == [FULLALEAD] and len(st.player(0).hand) == 1


def test_op16_103_van_augur_only_on_opponent_turn():
    st = match(player(0, BB_L, characters=[ch("v", "OP16-103", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_mine(st, "v")
    assert len(st.player(0).hand) == 1 and power(st, 1, "leader") == 6000  # 5000 + 4 DON − 3000
    st = match(player(0, BB_L), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP16-103")
    _drain(st)
    assert len(st.player(0).hand) == 1
    # Q&A: a [Trigger] revealed on your own turn does nothing.
    from battle.effect_library import get_abilities
    from battle.engine import _ability_board_conditions_ok

    trig = get_abilities("OP16-103", "trigger")[0]
    st = match(player(0, BB_L), player(1, OPP), turn_seat=0)
    assert not _ability_board_conditions_ok(st, 0, trig, catalog)
    st.turn_seat = 1
    assert _ability_board_conditions_ok(st, 0, trig, catalog)


def test_op16_104_devon_copy_power_and_trigger():
    st = match(player(0, LEADER, characters=[ch("d", "OP16-104")]), player(1, OPP, characters=[ch("a", "V:5:7000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "d") == 7000
    st = match(player(0, LEADER, trash=[BB_C]), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP16-104")
    _drain(st)
    assert _cids(st, 0) == [BB_C]


def test_op16_105_moria_trigger_three_from_trash():
    names = ["V:4:4000::Absalom", "V:3:3000::Dr. Hogback", "V:4:4000::Perona", "V:5:5000::Perona"]
    for life, n in ((1, 3), (2, 0)):
        st = match(player(0, LEADER, life=["V:1:1000"] * life, trash=names), player(1, OPP), turn_seat=1)
        take_trigger(st, 0, "OP16-105")
        _drain(st)
        assert len(st.player(0).characters) == n, life


def test_op16_106_wolf_base_7000():
    st = match(player(0, BB_L, characters=[ch("w", "OP16-106", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_mine(st, "w")
    assert len(st.player(0).hand) == 1 and power(st, 0, "leader") == 7000


def test_op16_107_burgess_life_and_trigger():
    st = match(player(0, LEADER, characters=[ch("b", "OP16-107", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_mine(st, "b")
    assert len(st.player(1).life) == 3 and len(st.player(1).hand) == 1
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP16-107")
    _drain(st)
    assert _cids(st, 0) == ["OP16-107"] and st.player(0).hand == []
    st = match(player(0, LEADER), player(1, OPP), turn_seat=1)  # Q&A: empty hand cannot play it
    take_trigger(st, 0, "OP16-107")
    _drain(st)
    assert _cids(st, 0) == []


def test_op16_108_shiryu_life_from_trash():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000"], trash=[BB_C]), player(1, OPP))
    play(st, 0, "OP16-108")
    _drain(st)
    assert len(st.player(0).life) == 5 and st.player(0).life[-1] == BB_C or st.player(0).life[0] == BB_C
    st = match(player(0, LEADER), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP16-108")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op16_109_doc_q_ko_two():
    st = match(player(0, BB_L, characters=[ch("q", "OP16-109", rested=True)]),
               player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000"), ch("c", "V:2:2000")]), turn_seat=1)
    _ko_mine(st, "q")
    assert _ids(st, 1) == ["c"] and len(st.player(0).hand) == 1


def test_op16_110_vasco_rest():
    st = match(player(0, LEADER, characters=[ch("v", "OP16-110", rested=True)]),
               player(1, OPP, characters=[ch("a", "V:6:6000")]), turn_seat=1)
    _ko_mine(st, "v")
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("a", "V:6:6000")]), turn_seat=1)
    take_trigger(st, 0, "OP16-110")
    _drain(st)
    assert next(c for c in st.player(1).characters if c.iid == "a").rested


def test_op16_111_sandersonia_trigger_life_2():
    for life, played in ((2, True), (3, False)):
        st = match(player(0, LEADER, life=["V:1:1000"] * life), player(1, OPP), turn_seat=1)
        take_trigger(st, 0, "OP16-111")
        _drain(st)
        assert (_cids(st, 0) == ["OP16-111"]) == played
    st = match(player(0, LEADER, characters=[ch("s", "OP16-111")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s")


def test_op16_112_vanilla():
    assert ready("OP16-112")


def test_op16_113_marigold_blocker_at_2_life():
    for life, has in ((2, True), (3, False)):
        st = match(player(0, LEADER, life=["V:1:1000"] * life, characters=[ch("m", "OP16-113")]), player(1, OPP))
        assert ("blocker" in keywords(st, 0, "m")) == has
    for lead, played in (("VL:5000:Kuja Pirates", True), (LEADER, False)):
        st = match(player(0, lead), player(1, OPP), turn_seat=1)
        take_trigger(st, 0, "OP16-113")
        _drain(st)
        assert (_cids(st, 0) == ["OP16-113"]) == played


def test_op16_114_laffitte_ko_cost4():
    st = match(player(0, LEADER, characters=[ch("l", "OP16-114", rested=True)]),
               player(1, OPP, characters=[ch("a", "V:4:4000"), ch("b", "V:5:5000")]), turn_seat=1)
    _ko_mine(st, "l")
    assert _ids(st, 1) == ["b"]


def test_op16_115_black_vortex():
    st = match(player(0, BB_L, don_active=1, don_given=1, trash=["OP09-097", "OP16-114"]), player(1, OPP))
    play(st, 0, "OP16-115")
    _drain(st)
    assert st.player(0).hand == ["OP16-114"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("a", "V:4:4000")]), turn_seat=1)
    take_trigger(st, 0, "OP16-115")
    _drain(st)
    assert st.player(1).characters[0].effects_negated or st.player(1).leader_effects_negated


def test_op16_116_zehahaha():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP16-119"]), player(1, OPP, life=[]))
    play(st, 0, "OP16-116")
    _drain(st)
    assert "OP16-119" in _cids(st, 0) or st.pending_search is not None  # Q&A: works at 0 opponent Life
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP16-119"]), player(1, OPP))
    play(st, 0, "OP16-116")
    _drain(st)
    assert _cids(st, 0) == [] and len(st.player(1).life) == 3  # no Teach, but the Life part still happens
    st = match(player(0, LEADER), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP16-116")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op16_117_black_hole():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP16-114"]), player(1, OPP, characters=[ch("a", "V:8:8000")]))
    play(st, 0, "OP16-117")
    _drain(st)
    assert st.player(1).characters[0].effects_negated and st.player(0).hand == []
    st = match(player(0, LEADER, trash=[BB_C]), player(1, OPP), turn_seat=1)
    take_trigger(st, 0, "OP16-117")
    _drain(st)
    assert st.player(0).hand == [BB_C]


def test_op16_118_ace_counter_2000_for_8000s():
    from battle.engine import effective_counter

    st = match(player(0, LEADER, hand=["V:5:8000", "V:5:7000"], characters=[ch("a", "OP16-118")]), player(1, OPP))
    assert effective_counter(st, 0, "V:5:8000", catalog) == 2000
    assert effective_counter(st, 0, "V:5:7000", catalog) == 1000
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=["V:1:1000:Whitebeard Pirates"] + ["V:1:1000"] * 6), player(1, OPP))
    play(st, 0, "OP16-118")
    _drain(st)
    _search_pick(st)
    assert "V:1:1000:Whitebeard Pirates" in st.player(0).hand


def test_op16_119_teach_life_and_trigger():
    st = match(player(0, LEADER, don_active=8, don_given=8, deck=["V:2:2000"] * 6), player(1, OPP))
    play(st, 0, "OP16-119")
    _drain(st)
    _search_pick(st)
    assert len(st.player(0).life) == 5
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("a", "V:5:5000"), ch("b", "V:6:6000")]), turn_seat=1)
    take_trigger(st, 0, "OP16-119")
    _drain(st)
    assert _ids(st, 1) == ["b"] or _ids(st, 1) == ["a"]
