"""OP-18 yellow cards (OP18-098 to OP18-117) and OP18-118/119 run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
    iid_of,
    keywords,
    legal_actions,
    match,
    play,
    player,
    power,
    ready,
    take_trigger,
)

CP_LEADER = "OP18-079"  # Spandam, CP9, Black/Yellow
PLAIN = "OP03-099"  # yellow, not CP
OPP = "OP01-001"
CPC = "V:2:2000:CP9"


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _kws(cid):
    st = match(player(0, CP_LEADER, characters=[ch("x", cid)]), player(1, OPP))
    return keywords(st, 0, "x")


def test_all_yellow_scripts_ready():
    for cid in ["OP18-098", "OP18-099", "OP18-100", "OP18-101", "OP18-103", "OP18-104", "OP18-106", "OP18-107",
                "OP18-108", "OP18-109", "OP18-110", "OP18-111", "OP18-112", "OP18-113", "OP18-115", "OP18-116",
                "OP18-118", "OP18-119"]:
        assert ready(cid), cid
    assert ready("OP18-102")  # vanilla


def test_op18_098_104_106_107_109_111_112_keywords():
    assert "blockerless" in _kws("OP18-098")
    assert "banish" in _kws("OP18-104")
    assert "double_attack" in _kws("OP18-106")
    assert "blocker" in _kws("OP18-107")
    assert "blocker" in _kws("OP18-109")
    assert "rush" in _kws("OP18-111")
    assert "blocker" in _kws("OP18-112")


def test_op18_098_onigumo_unblockable():
    assert "blockerless" in _kws("OP18-098")


def test_op18_104_strawberry_banish():
    assert "banish" in _kws("OP18-104")


def test_op18_105_spandam_activates_hand_trigger():
    st = match(player(0, CP_LEADER, hand=["OP03-096", "OP18-105", "V:1:1000"], deck=["V:3:3000"] * 5), player(1, OPP))
    take_trigger(st, 0, "OP18-105")
    # Another [Spandam] and a card without a [Trigger] cannot be revealed.
    assert st.pending_choice is not None and st.pending_choice.options == ["hand:0:OP03-096"]
    choose(st, 0, "hand:0:OP03-096")
    p = st.player(0)
    # Draw 2 from Tempest Kick Sky Slicer's [Trigger]; it goes back to the hand and Spandam is trashed (Q&A).
    assert p.hand.count("V:3:3000") == 2 and "OP03-096" in p.hand and "OP18-105" in p.trash


def test_op18_105_spandam_needs_cp_leader():
    st = match(player(0, PLAIN, hand=["OP03-096"], deck=["V:3:3000"] * 5), player(1, OPP))
    take_trigger(st, 0, "OP18-105")
    assert st.pending_choice is None and st.player(0).hand == ["OP03-096"]


VA_ONI = "V:3:5000:Vice Admiral:Onigumo"
VA_MOMO = "V:4:6000:Vice Admiral:Momonga"


def _buster_call(leader="VL:5000::Spandam", life=3):
    st = match(player(0, leader, don_active=10, life=["V:1:1000"] * life, hand=["OP18-117"],
                      deck=[VA_ONI, "V:1:1000", VA_MOMO, *(["V:2:2000"] * 5)], trash=[VA_MOMO], characters=[ch("a", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP18-117")
    if st.pending_effect is not None:
        confirm(st, 0, True)
    return st


def test_op18_117_buster_call():
    st = _buster_call()
    p = st.player(0)
    assert p.life == [] and not st.player(1).characters
    assert sorted(st.pending_choice.options) == sorted(["deck:0:" + VA_ONI, "deck:2:" + VA_MOMO, "trash:0:" + VA_MOMO])
    choose(st, 0, "trash:0:" + VA_MOMO)
    # A second [Momonga] is not offered: the names must differ.
    assert st.pending_choice.options == ["deck:0:" + VA_ONI]
    choose(st, 0, "deck:0:" + VA_ONI)
    assert st.pending_choice is None
    assert sorted(c.card_id for c in p.characters) == sorted([VA_ONI, VA_MOMO]) and "V:1:1000" in p.trash


def test_op18_117_buster_call_no_life_or_not_spandam():
    st = _buster_call(life=0)
    assert [c.iid for c in st.player(0).characters] == ["a"] and st.player(1).characters and st.pending_choice is None
    st = _buster_call(leader="VL:5000::Lucci")
    assert st.player(0).life == [] and [c.iid for c in st.player(0).characters] == ["a"] and st.player(1).characters


def test_op18_106_doberman_double_attack():
    assert "double_attack" in _kws("OP18-106")


def test_op18_111_momonga_rush():
    st = match(player(0, CP_LEADER, don_active=7, don_given=7), player(1, OPP))
    play(st, 0, "OP18-111")
    assert can_attack(st, 0, iid_of(st, 0, "OP18-111"))


def test_op18_112_yamakaji_blocker():
    assert "blocker" in _kws("OP18-112")


def test_op18_099_kaku_cp_card_to_life_face_up():
    st = match(player(0, CP_LEADER, hand=[CPC, "V:1:1000"], don_active=7, don_given=7), player(1, OPP))
    life0 = len(st.player(0).life)
    play(st, 0, "OP18-099")
    assert st.pending_choice.options == [f"hand:0:{CPC}"]
    _drain(st)
    p = st.player(0)
    assert len(p.life) == life0 + 1 and CPC in p.life and p.hand == ["V:1:1000"]
    assert p.life_face[p.life.index(CPC)] is True


def test_op18_099_kaku_trigger_needs_cp_leader():
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:8:9000"), ch("x", "V:9:10000")]))
    hand0 = len(st.player(0).hand)
    take_trigger(st, 0, "OP18-099")
    assert "x" not in st.pending_choice.options
    choose(st, 0, "t")
    assert len(st.player(0).hand) == hand0 + 1 and st.player(1).deck[-1] == "V:8:9000"
    st = match(player(0, PLAIN), player(1, OPP, characters=[ch("t", "V:8:9000")]))
    hand0 = len(st.player(0).hand)
    take_trigger(st, 0, "OP18-099")
    assert len(st.player(0).hand) == hand0 and st.pending_choice is None


def test_op18_100_kalifa_draw_then_life_and_trigger_rest():
    st = match(player(0, CP_LEADER, hand=[CPC], don_active=6, don_given=6), player(1, OPP))
    play(st, 0, "OP18-100")
    _drain(st)
    assert CPC in st.player(0).life and len(st.player(0).hand) == 1
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:3:3000")]))
    take_trigger(st, 0, "OP18-100")
    assert set(st.pending_choice.options) >= {"leader", "t"} or "t" in st.pending_choice.options
    choose(st, 0, "t")
    assert next(c for c in st.player(1).characters if c.iid == "t").rested


def test_op18_101_kumadori_on_ko_and_trigger_choice():
    st = match(player(0, CP_LEADER, hand=[CPC], characters=[ch("k", "OP18-101", rested=True)]),
               player(1, OPP, leader_don=2), turn_seat=1)
    attack_unblocked(st, 1, "leader", "k")
    _drain(st)
    assert CPC in st.player(0).life
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:6:7000"), ch("x", "V:7:8000")]))
    take_trigger(st, 0, "OP18-101")
    pc = st.pending_choice
    assert pc.purpose == "choose_effect" and sorted(pc.option_labels.values()) == ["K.O.", "Rest"]
    ko = next(t for t, lab in pc.option_labels.items() if lab == "K.O.")
    choose(st, 0, ko)
    assert st.pending_choice is None or st.pending_choice.options == ["t"]
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["x"]


def test_op18_103_jabra_on_ko_life_swing():
    st = match(player(0, CP_LEADER, deck=["V:5:5000"] + ["V:1:1000"] * 5, characters=[ch("j", "OP18-103", rested=True)]),
               player(1, OPP, leader_don=3), turn_seat=1)
    my_life, opp_life = len(st.player(0).life), len(st.player(1).life)
    attack_unblocked(st, 1, "leader", "j")
    _drain(st)
    assert len(st.player(0).life) == my_life + 1 and len(st.player(1).life) == opp_life - 1


def test_op18_103_jabra_trigger():
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:8:9000")]))
    take_trigger(st, 0, "OP18-103")
    _drain(st)
    assert st.player(1).characters == []


def test_op18_107_nero_trigger_bottoms_cost5():
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:5:6000"), ch("x", "V:6:7000")]))
    take_trigger(st, 0, "OP18-107")
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["x"]


def test_op18_108_funkfreed_draw_and_buff_spandam_leader():
    st = match(player(0, CP_LEADER, hand=[CPC, "V:1:1000"], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP18-108")
    confirm(st, 0, True)
    assert st.pending_choice.options == [f"hand:0:{CPC}"]
    _drain(st)
    assert len(st.player(0).hand) == 3
    st = match(player(0, CP_LEADER, characters=[ch("f", "OP18-108"), ch("o", "V:1:1000")]), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "f"})
    if st.pending_effect is not None:
        confirm(st, 0, True)
    if st.pending_choice is not None:
        assert "o" not in st.pending_choice.options
        _drain(st)
    assert power(st, 0, "leader") == 6000 and next(c for c in st.player(0).characters if c.iid == "f").rested


def test_op18_109_fukurou_trigger_rest_option():
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:6:7000")]))
    take_trigger(st, 0, "OP18-109")
    rest = next(t for t, lab in st.pending_choice.option_labels.items() if lab == "Rest")
    choose(st, 0, rest)
    _drain(st)
    assert st.player(1).characters[0].rested


def test_op18_110_blueno_search_excludes_blueno_and_trigger():
    deck = ["OP18-110", CPC, "V:1:1000", "V:2:2000", "V:9:9000"]
    st = match(player(0, CP_LEADER, deck=deck, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP18-110")
    ids = {a.get("card_id") for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")}
    assert ids == {CPC}
    st = match(player(0, PLAIN), player(1, OPP, characters=[ch("t", "V:2:3000"), ch("x", "V:3:4000")]))
    hand0 = len(st.player(0).hand)
    take_trigger(st, 0, "OP18-110")  # no Leader condition
    _drain(st)
    assert len(st.player(0).hand) == hand0 + 1 and [c.iid for c in st.player(1).characters] == ["x"]


def test_op18_113_lucci_on_play_trashes_opponent_life():
    st = match(player(0, CP_LEADER, don_active=8, don_given=8), player(1, OPP))
    life = len(st.player(1).life)
    play(st, 0, "OP18-113")
    _drain(st)
    assert len(st.player(1).life) == life - 1


def test_op18_113_lucci_on_ko_too():
    st = match(player(0, CP_LEADER, characters=[ch("l", "OP18-113", rested=True)]), player(1, OPP, leader_don=6), turn_seat=1)
    life = len(st.player(1).life)
    attack_unblocked(st, 1, "leader", "l")
    _drain(st)
    assert len(st.player(1).life) == life - 1


def test_op18_115_ten_finger_pistol():
    st = match(player(0, PLAIN, don_active=4, don_given=4), player(1, OPP, characters=[ch("t", "V:5:6000"), ch("x", "V:6:7000")]))
    play(st, 0, "OP18-115")
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["x"]
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:7:8000")]))
    take_trigger(st, 0, "OP18-115")
    _drain(st)
    assert st.player(1).characters == []


def test_op18_116_iron_body_counter_and_trigger():
    st = match(player(0, CP_LEADER, hand=["OP18-116", "V:1:1000"]), player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "OP18-116"]
    act(st, 0, ev[0])
    _drain(st)
    assert power(st, 0, "leader") == 8000 and st.player(0).hand == []
    st = match(player(0, CP_LEADER), player(1, OPP, characters=[ch("t", "V:9:10000")]))
    take_trigger(st, 0, "OP18-116")
    _drain(st)
    assert st.player(1).characters[0].rested


def test_op18_118_luffy_actives_don_and_end_of_turn():
    st = match(player(0, "OP03-021", don_active=9, don_given=10, don_rested=1, leader_rested=True,
                      characters=[ch("w", "V:3:3000:Water Seven", rested=True)]),
               player(1, OPP, characters=[ch("t", "V:3:3000")]))
    play(st, 0, "OP18-118")
    _drain(st)
    assert st.player(0).don_active == 3  # 9 paid, 3 of the 10 rested set active
    assert "t" in st.player(1).deny_rest_until_opp_end_iids
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not next(c for c in st.player(0).characters if c.iid == "w").rested


def test_op18_119_shamrock_on_ko_and_played_turn_activate():
    hk = "V:5:5000:Holy Knights of God"
    st = match(player(0, CP_LEADER, hand=["V:1:1000"], characters=[ch("s", "OP18-119", rested=True)]),
               player(1, OPP, leader_don=5), turn_seat=1)
    attack_unblocked(st, 1, "leader", "s")
    confirm(st, 0, True)
    _drain(st)
    assert any(c.card_id == "OP18-119" for c in st.player(0).characters)
    st = match(player(0, "OP18-060", trash=[hk], don_active=8, don_given=8), player(1, OPP))
    play(st, 0, "OP18-119")
    s = iid_of(st, 0, "OP18-119")
    act(st, 0, {"type": "activate_main", "source_iid": s})
    _drain(st)
    assert any(c.card_id == hk for c in st.player(0).characters)
    st = match(player(0, "OP18-060", trash=[hk], characters=[ch("s", "OP18-119")]), player(1, OPP))
    assert not any(a["type"] == "activate_main" and a.get("source_iid") == "s" for a in legal_actions(st, 0, catalog))
