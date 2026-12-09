"""OP-17 yellow cards (OP17-099 to OP17-117) and OP17-119 run in script mode."""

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

LINLIN = "OP17-099"
LEADER = "VL:5000"
BM_LEADER = "VL:5000:Big Mom Pirates"
OPP = "VL:5000"
TRIG = "OP17-107"  # Charlotte Daifuku: vanilla with [Trigger]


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


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def test_all_op17_yellow_ready():
    for n in range(99, 120):
        assert ready(f"OP17-{n:03d}"), n


def test_op17_118_xebec_hand_counter():
    from battle.engine import effective_counter

    def ctr(chars):
        st = match(player(0, LEADER, hand=["OP17-118"], characters=chars), player(1, OPP))
        return effective_counter(st, 0, "OP17-118", catalog)

    no_ctr = ch("k", "P-010")  # Kaido: no Counter
    assert ctr([no_ctr]) == 2000
    assert ctr([]) == 0  # 0 Characters: no Counter (Q&A)
    assert ctr([no_ctr, ch("v", "V:1:1000")]) == 0
    # On the field it does not give other hand cards a Counter.
    st = match(player(0, LEADER, hand=["P-010"], characters=[ch("x", "OP17-118")]), player(1, OPP))
    assert effective_counter(st, 0, "P-010", catalog) == 0


def test_op17_118_xebec_on_play():
    a1, a2 = "V:5:5000:Rocks Pirates:Alpha", "V:5:5000:Rocks Pirates:Alpha"
    st = match(player(0, LEADER, don_active=10, deck=["V:1:1000"] * 5,
                      hand=["OP17-118", a1, "V:4:4000:Rocks Pirates:Beta", a2, "V:6:6000:Rocks Pirates:Gamma", "V:2:2000"]),
               player(1, OPP))
    play(st, 0, "OP17-118")
    while st.pending_effect is not None:
        confirm(st, 0, True)
    assert "V:1:1000" in st.player(0).hand
    opts = st.pending_choice.options
    assert all("Rocks Pirates" in o for o in opts) and len(opts) == 4
    choose(st, 0, next(o for o in opts if o.endswith("Alpha")))
    # Same name and over the remaining 4 cost are gone.
    assert [o.split(":", 2)[2] for o in st.pending_choice.options] == ["V:4:4000:Rocks Pirates:Beta"]
    choose(st, 0, st.pending_choice.options[0])
    assert sorted(_cids(st, 0)) == ["OP17-118", "V:4:4000:Rocks Pirates:Beta", a1]


def test_op17_099_linlin_leader_opponent_chooses():
    # Option 0: Linlin's player trashes 1 more and adds deck top to Life.
    st = match(player(0, LINLIN, hand=["V:1:1000", "V:2:2000"], deck=["V:7:7000"] * 3), player(1, OPP, hand=["V:3:3000"]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    if st.pending_choice is not None and st.pending_choice.seat == 0 and st.pending_choice.target_kind == "hand_card":
        choose(st, 0, st.pending_choice.options[0])
    assert st.pending_choice is not None and st.pending_choice.seat == 1
    choose(st, 1, "opt:0")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).life[0] == "V:7:7000" and len(st.player(0).life) == 5
    # Option 1: a card from the opponent's own hand is trashed face-down.
    st = match(player(0, LINLIN, hand=["V:1:1000"]), player(1, OPP, hand=["V:3:3000"]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain_until_seat1_option(st, "opt:1")
    assert st.player(1).hand == [] and st.player(1).trash == ["V:3:3000"]


def _drain_until_seat1_option(st, pick):
    for _ in range(6):
        pc = st.pending_choice
        if pc is None:
            return
        if pc.seat == 1 and pc.target_kind == "effect_option":
            choose(st, 1, pick)
        else:
            choose(st, pc.seat, pc.options[0])


def test_op17_101_caribou_life_for_debuff_and_trigger():
    st = match(player(0, LEADER, characters=[ch("c", "OP17-101")]), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    assert _activate(st, "c")
    _drain(st)
    assert power(st, 1, "a") == 3000 and len(st.player(0).life) == 3 and len(st.player(0).hand) == 1
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP, characters=[ch("a", "V:5:5000"), ch("x", "V:6:6000")]))
    take_trigger(st, 0, "OP17-101")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_op17_102_oven_on_ko_and_trigger():
    st = match(player(0, LEADER, trash=["OP17-102", "V:3:4000", "V:5:5000"], characters=[ch("o", "OP17-102", rested=True)]),
               player(1, OPP, leader_don=1), turn_seat=1)
    attack_unblocked(st, 1, "leader", "o")
    pc = st.pending_choice
    assert pc is not None and all("V:5:5000" not in str(o) for o in pc.options)
    _drain(st)
    assert _cids(st, 0) == ["V:3:4000"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP17-102")
    _drain(st)
    assert _cids(st, 0) == ["OP17-102"]


def test_op17_103_katakuri_life_and_debuff():
    st = match(player(0, BM_LEADER, don_active=6, don_given=6, deck=["V:7:7000"] * 3), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP17-103")
    _drain(st)
    assert st.player(0).life[0] == "V:7:7000" and power(st, 1, "a") == 3000
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("a", "V:5:6000")]))
    play(st, 0, "OP17-103")
    _drain(st)
    assert len(st.player(0).life) == 4 and power(st, 1, "a") == 3000


def test_op17_104_cracker_rest_two_for_life():
    st = match(player(0, BM_LEADER, don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "OP17-104")
    _drain(st)
    assert len(st.player(0).life) == 5 and st.player(0).don_active == 0


def test_op17_105_chiffon_bounces_trigger_character():
    st = match(player(0, LEADER, hand=[TRIG, "V:1:1000"], don_active=5, don_given=5),
               player(1, OPP, characters=[ch("t", TRIG), ch("v", "V:3:4000")]))
    play(st, 0, "OP17-105")
    _drain(st)
    assert st.player(0).trash == [TRIG] and _ids(st, 1) == ["v"] and st.player(1).hand == [TRIG]


def test_op17_106_smoothie_life_and_discard():
    st = match(player(0, LEADER, don_active=7, don_given=7), player(1, OPP, hand=["V:1:1000", "V:2:2000"]))
    play(st, 0, "OP17-106")
    _drain(st)
    assert len(st.player(0).life) == 5 and len(st.player(1).hand) == 1


def test_op17_107_daifuku_trigger_plays_itself():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP17-107")
    _drain(st)
    assert _cids(st, 0) == ["OP17-107"]


def test_op17_108_brulee_trigger_rests():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("a", "V:6:6000")]))
    take_trigger(st, 0, "OP17-108")
    _drain(st)
    assert st.player(1).characters[0].rested


def test_op17_109_pudding_draw3_and_trigger_search():
    st = match(player(0, LEADER, hand=[TRIG], don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP17-109")
    _drain(st)
    assert len(st.player(0).hand) == 3
    st = match(player(0, LEADER, deck=["V:1:1000", "V:3:4000:Big Mom Pirates"] + ["V:1:1000"] * 4), player(1, OPP))
    take_trigger(st, 0, "OP17-109")
    ids = [a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")]
    assert set(ids) == {"V:3:4000:Big Mom Pirates"}


def test_op17_110_perospero_play_and_rush():
    st = match(player(0, LEADER, hand=["V:6:6000:Big Mom Pirates"], don_active=7, don_given=7), player(1, OPP))
    play(st, 0, "OP17-110")
    _drain(st)
    pero = next(c.iid for c in st.player(0).characters if c.card_id == "OP17-110")
    assert len(st.player(0).characters) == 2 and can_attack(st, 0, pero)


def test_op17_111_mont_dor_reveal_two_triggers():
    st = match(player(0, LEADER, hand=[TRIG, "OP17-108"], don_active=3, don_given=3),
               player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:0:0"), ch("c", "V:2:2000")]))
    play(st, 0, "OP17-111")
    _drain(st)
    assert _ids(st, 1) == ["c"] and len(st.player(0).hand) == 2


def test_op17_112_linlin_base_8000_and_choice():
    st = match(player(0, LEADER, characters=[ch("l", "OP17-112"), ch("t", TRIG), ch("v", "V:3:4000")]), player(1, OPP))
    assert power(st, 0, "t") == 8000 and power(st, 0, "v") == 4000
    st.turn_seat = 1
    assert power(st, 0, "t") == 4000
    st = match(player(0, LEADER, don_active=10, don_given=10), player(1, OPP))
    play(st, 0, "OP17-112")
    choose(st, 0, "opt:1")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(1).life) == 3 and len(st.player(1).hand) == 1


def test_op17_113_streusen_search():
    st = match(player(0, LEADER, deck=["V:1:1000", "V:3:4000:Big Mom Pirates", "V:1:1000"], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-113")
    ids = [a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")]
    assert set(ids) == {"V:3:4000:Big Mom Pirates"}


def test_op17_114_sweet_generals():
    st = match(player(0, LEADER, don_active=8, don_given=8), player(1, OPP, characters=[ch("a", "V:5:6000"), ch("b", "V:4:5000")]))
    play(st, 0, "OP17-114")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).life) == 5
    assert power(st, 1, "a") == 3000 and power(st, 1, "b") == 2000


def test_op17_115_linlin_unblockable_and_counter():
    st = match(player(0, LINLIN, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-115")
    _drain(st)
    assert "blockerless" in st.player(0).leader_turn_keywords
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP17-115")
    _drain(st)
    assert "blockerless" not in st.player(0).leader_turn_keywords
    st = match(player(0, LINLIN, hand=["OP17-115"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-115")
    _drain(st)
    assert power(st, 0, "leader") == 9000


def test_op17_116_fulgora_stage_and_counter_gate():
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP, stages=[ch("s", "VS:2")]))
    play(st, 0, "OP17-116")
    _drain(st)
    assert st.player(1).stages == []
    for chars, want in (([ch("a", TRIG), ch("b", TRIG)], 9000), ([ch("a", TRIG)], 5000)):
        st = match(player(0, LEADER, hand=["OP17-116"], don_active=1, don_given=1, characters=chars), player(1, OPP, leader_don=1), turn_seat=1)
        _counter(st, "OP17-116")
        _drain(st)
        assert power(st, 0, "leader") == want


def test_op17_117_maser_saber_counter_and_trigger():
    st = match(player(0, LINLIN, hand=["OP17-117"], don_active=1, don_given=1), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP17-117")
    _drain(st)
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER), player(1, OPP, hand=["V:1:1000"] * 3, characters=[ch("a", "V:6:6000")]))
    take_trigger(st, 0, "OP17-117")
    assert st.pending_choice is not None and st.pending_choice.seat == 1
    choose(st, 1, "opt:0")
    _drain(st)
    assert st.player(1).hand == [] and _ids(st, 1) == ["a"]
    st = match(player(0, LEADER), player(1, OPP, hand=["V:1:1000"] * 2, characters=[ch("a", "V:6:6000")]))
    take_trigger(st, 0, "OP17-117")
    _drain(st)
    assert _ids(st, 1) == [] and len(st.player(1).hand) == 2


def test_op17_119_loki_cost_power_and_total_cost_ko():
    st = match(player(0, LEADER, characters=[ch("l", "OP17-119")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "l") == 11000
    st.turn_seat = 0
    assert power(st, 0, "l") == 8000
    st = match(player(0, LEADER, don_active=6, don_given=6),
               player(1, OPP, characters=[ch("a", "V:1:1000"), ch("b", "V:3:3000"), ch("c", "V:2:2000")]))
    play(st, 0, "OP17-119")
    _drain(st)
    assert _ids(st, 1) == ["c"]
