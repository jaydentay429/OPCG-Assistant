"""One test per rule difference found when the engine was checked against the official Q&A (H/M/L list)."""

from __future__ import annotations

import random

import pytest
from harness import act, attack_unblocked, catalog, ch, choose, confirm, legal_actions, match, play, player, power
from test_script_eb03_a import _activate, _drain, _ids, _inst, _pick, _to_choice

LEADER = "VL:5000"
TRIG = "OP06-116"  # Event, [Trigger] Draw 1 card


def _don(n=10, **kw):
    return {"don_active": n, "don_given": n, **kw}


def _attack(st, seat, iid, target="leader"):
    act(st, seat, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _blocks(st, seat):
    return [a["blocker_iid"] for a in legal_actions(st, seat, catalog) if a["type"] == "block" and a["blocker_iid"]]


def _types(st, seat):
    return {a["type"] for a in legal_actions(st, seat, catalog)}


def _end_turn(st, seat):
    act(st, seat, {"type": "end_turn"})


# ------------------------------------------------------------------ high
def test_h3_one_replacement_covers_all_characters_leaving_together():
    # OP01-094 Kaido K.O.s everything; Koby pays 3 trash cards once and keeps both Navy Characters.
    me = player(0, "OP11-001", characters=[ch("a", "V:2:3000:Navy"), ch("b", "V:2:3000:Navy"), ch("c", "V:2:3000")], trash=["V:1:1000"] * 3)
    foe = player(1, "VL:5000:Animal Kingdom Pirates", **_don())
    st = match(me, foe, turn_seat=1)
    play(st, 1, "OP01-094")
    confirm(st, 1, True)
    for _ in range(12):
        if st.pending_replace is not None:
            act(st, 0, {"type": "replace_leave", "accept": True}) if "replace_leave" in _types(st, 0) else act(
                st, 0, next(a for a in legal_actions(st, 0, catalog) if a["type"] != "concede"))
        elif st.pending_choice is not None:
            choose(st, st.pending_choice.seat, st.pending_choice.options[0])
        else:
            break
    assert _ids(st, 0) == ["a", "b"]


def test_h4_negated_character_has_no_on_ko():
    st = match(player(0, LEADER, **_don()), player(1, LEADER, characters=[ch("x", "OP15-012")]))
    _inst(st, 1, "x").effects_negated = True
    attack_target = _inst(st, 1, "x")
    attack_target.rested = True
    st.player(0).characters.append(ch("big", "V:9:9000"))
    attack_unblocked(st, 0, "big", "x")
    _drain(st)
    assert not _ids(st, 1) and st.player(1).hand == []


def test_h5_conditional_double_attack_deals_two():
    me = player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("a", "OP03-108", don_attached=1)])
    st = match(me, player(1, LEADER, life=["V:1:1000"] * 3))
    attack_unblocked(st, 0, "a", "leader")
    assert len(st.player(1).life) == 1  # Q382: still 2 damage although Life is equal after the first


def test_h6_on_ko_waits_for_the_effect_that_caused_it():
    # EB04-048-like cost 「K.O. 1 of your Characters: draw 1」 (ST38-001, Q1566): draw first, then [On K.O.].
    me = player(0, "ST38-001", hand=[], deck=["V:9:1", "V:9:2", "V:9:3"], characters=[ch("k", "V:3:3000:Baroque Works")])
    st = match(me, player(1, LEADER))
    assert _activate(st, "leader")
    _drain(st)
    assert not _ids(st, 0) and st.player(0).hand[:1] == ["V:9:1"]


def test_h7_all_characters_cannot_block_is_decided_at_once():
    me = player(0, LEADER, characters=[ch("g", "OP11-013"), ch("h", "V:5:7000")])
    foe = player(1, LEADER, characters=[ch("low", "PRB02-006"), ch("high", "PRB02-006")])
    st = match(me, foe)
    _inst(st, 1, "low").power_mod = 2000 - power(st, 1, "low")
    _inst(st, 1, "high").power_mod = 3000 - power(st, 1, "high")
    _attack(st, 0, "g")
    assert _blocks(st, 1) == ["high"]
    act(st, 1, {"type": "block", "blocker_iid": None})
    act(st, 1, {"type": "pass_counter"})
    _drain(st)
    _inst(st, 1, "low").power_mod += 5000  # Q891: still cannot block
    _inst(st, 1, "high").power_mod -= 2000  # Q890: may still block
    st.player(1).characters.append(ch("new", "PRB02-006", power_mod=-2000))  # Q889
    _attack(st, 0, "h")
    assert set(_blocks(st, 1)) == {"high", "new"}


def test_h7_opponent_cannot_block_wording_is_checked_when_blocking():
    # ST01-002 「Your opponent cannot activate a [Blocker] Character that has 5000 or more power」.
    st = match(player(0, LEADER, characters=[ch("u", "ST01-002", don_attached=2)]), player(1, LEADER, characters=[ch("b", "OP13-089")]))
    _inst(st, 1, "b").power_mod = 5000 - power(st, 1, "b")
    _attack(st, 0, "u")
    assert _blocks(st, 1) == []


def test_h8_opponent_trigger_watcher_waits_for_second_damage():
    # Q1027: Camie, Double Attack, opponent at 3 Life: after both damage only 1 is left, so nothing is trashed.
    me = player(0, LEADER, life=["V:1:1000"] * 3, characters=[ch("c", "OP11-102"), ch("a", "P-028")])
    st = match(me, player(1, LEADER, life=[TRIG, "V:1:1000", "V:1:1000"]))
    attack_unblocked(st, 0, "a", "leader")
    if st.phase == "trigger":
        act(st, 1, {"type": "trigger", "accept": True})
    _drain(st)
    assert len(st.player(1).life) == 1 and len(st.player(0).life) == 3


# ------------------------------------------------------------------ middle
def test_m3_hand_cost_reduction_counts_for_play_effects():
    # Q1014: ST26-001 costs 2 with a 7000+ [Sanji] in play, so 「cost of 3 or less」 effects may play it.
    from battle.effects import _hand_cost

    st = match(player(0, LEADER, characters=[ch("s", "V:7:7000::Sanji")], hand=["ST26-001"]), player(1, LEADER))
    assert _hand_cost(st, 0, "ST26-001", catalog) == int(catalog("ST26-001")["cost"]) - 5


def test_m4_highest_base_power_applies():
    st = match(player(0, LEADER, hand=["V:1:1000"], **_don()), player(1, LEADER, characters=[ch("x", "V:5:5000", power_override=6000)]))
    play(st, 0, "ST34-004")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 6000  # Q1404


@pytest.mark.parametrize("card", ["OP17-085", "OP14-024"])
def test_m5_no_characters_this_turn_stops_effects_too(card):
    st = match(player(0, "VL:5000:Elbaph", hand=[card], **_don()), player(1, LEADER))
    play(st, 0, card)
    _drain(st)
    st.player(0).hand = ["V:3:3000:Straw Hat Crew"]
    from battle.engine import _blocked_by_cannot_play

    assert _blocked_by_cannot_play(st.player(0), catalog("V:3:3000"), "character", effects_only=True)
    assert "play_card" not in _types(st, 0)


def test_m5_cannot_use_hand_cards_leaves_effects_alone():
    from battle.engine import _blocked_by_cannot_play

    st = match(player(0, LEADER, hand=["OP13-028"], **_don()), player(1, LEADER))
    play(st, 0, "OP13-028")
    _drain(st)
    info = catalog("V:3:3000")
    assert _blocked_by_cannot_play(st.player(0), info, "character")
    assert not _blocked_by_cannot_play(st.player(0), info, "character", effects_only=True)  # Q1049


def test_m6_part_of_a_cost_is_never_paid():
    st = match(player(0, LEADER, hand=["ST34-004"], **_don()), player(1, LEADER, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST34-004")
    _drain(st)
    assert st.player(0).don_given == 10 and power(st, 1, "x") == 5000  # Q1405: no card to trash
    st = match(player(0, LEADER, hand=["OP04-055", "V:1:1000::Ice Oni"], trash=["V:1:1000::Ice Oni"], **_don()),
               player(1, LEADER, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "OP04-055")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000::Ice Oni"] and not _ids(st, 0)  # Q445


def test_m6_event_with_unpayable_cost_can_still_be_played():
    st = match(player(0, LEADER, hand=["OP18-117"], life=[], **_don()), player(1, LEADER))
    play(st, 0, "OP18-117")  # Q1539
    assert st.player(0).trash == ["OP18-117"] and st.pending_effect is None


def test_m6_cannot_be_rested_cannot_pay_rest_self():
    me = player(0, LEADER, characters=[ch("m", "OP13-080")])
    st = match(me, player(1, LEADER))
    from battle.costs import costs_payable

    ops = [{"op": "rest_character", "target_kind": "self", "as_cost": True, "source_iid": "m", "card_id": "OP13-080"}]
    assert costs_payable(st, 0, ops, catalog)
    st.player(0).deny_rest_until_opp_end_iids.append("m")
    assert not costs_payable(st, 0, ops, catalog)  # Q1052


@pytest.mark.parametrize(("faces", "ok"), [([True, False, True], False), ([False, True, True], True)])
def test_m6_flip_cost_needs_a_card_on_the_other_side(faces, ok):
    from battle.costs import costs_payable

    st = match(player(0, LEADER, life=["V:1:1000"] * 3, life_face=faces), player(1, LEADER))
    up = [{"op": "flip_life", "face": "up", "position": "top_or_bottom", "as_cost": True}]
    assert costs_payable(st, 0, up, catalog) is ok  # Q1413


def test_m8_face_up_life_goes_to_deck_bottom():
    luffy = "ST13-003"
    st = match(player(0, luffy, life=["V:7:7000", "V:1:1000"], life_face=[True, False], hand=["ST13-012"], **_don()), player(1, LEADER))
    play(st, 0, "ST13-012")
    _pick(st, ["life:top"])
    p = st.player(0)
    assert p.deck[-1] == "V:7:7000" and p.hand == [] and p.life == ["V:1:1000"] and st.pending_choice is None  # Q609
    st = match(player(0, luffy, life=[TRIG], life_face=[True]), player(1, LEADER, characters=[ch("a", "V:5:9000")]), turn_seat=1)
    attack_unblocked(st, 1, "a", "leader")
    assert st.phase != "trigger" and st.player(0).deck[-1] == TRIG  # Q608


def test_m9_effects_activate_main_events_only():
    st = match(player(0, "VL:5000:Dressrosa", hand=["OP15-046", "OP04-095", "OP04-093"], **_don()), player(1, LEADER))
    play(st, 0, "OP15-046")
    _to_choice(st)
    assert [o.split(":")[-1] for o in st.pending_choice.options] == ["OP04-093"]  # Q1244: OP04-095 is [Counter] only


def test_m10_up_to_two_means_two_different_characters():
    foe = player(1, LEADER, characters=[ch("x", "V:5:5000"), ch("y", "V:5:5000")])
    st = match(player(0, LEADER, hand=["OP03-095"], **_don()), foe)
    play(st, 0, "OP03-095")
    choose(st, 0, "x")
    assert st.pending_choice.options == ["y"]  # Q388


def test_m11_two_don_given_together_trigger_twice():
    foe = player(1, LEADER, characters=[ch("x", "V:5:5000")])
    st = match(player(0, "OP02-002", hand=["ST01-011"], don_active=2, don_rested=2, don_given=4), foe)
    play(st, 0, "ST01-011")
    _pick(st, ["leader", "x", "x"])
    assert st.player(0).leader_don == 2 and _inst(st, 1, "x").cost_mod == -2  # Q219


def test_m12_given_don_cannot_be_taken_back():
    st = match(player(0, LEADER, characters=[ch("a", "V:1:1000")], **_don(2)), player(1, LEADER))
    act(st, 0, {"type": "attach_don", "target_iid": "a", "amount": 1})
    assert "remove_don" not in _types(st, 0)


def test_m14_roger_gives_nothing_without_don_on_the_field():
    for given, want in ((0, 0), (2, 1)):
        st = match(player(0, LEADER), player(1, "OP13-003", don_active=given, don_given=given))
        _end_turn(st, 0)
        _drain(st)
        assert st.player(1).leader_don == want  # Q1044


def test_m15_given_don_is_not_rested():
    me = player(0, LEADER, don_rested=2, don_given=3, leader_don=1, characters=[ch("i", "OP02-027")])
    st = match(me, player(1, LEADER, **_don()), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["i"])
    assert _ids(st, 0) == []  # Q242
    st = match(player(0, LEADER, don_rested=3, don_given=3, characters=[ch("i", "OP02-027")]), player(1, LEADER, **_don()), turn_seat=1)
    play(st, 1, "OP15-100")
    _drain(st)
    assert _ids(st, 0) == ["i"]


def test_m16_hancock_may_keep_her_draw_for_later():
    # Q658: not drawing for the first Character removed keeps the once-per-turn effect.
    foe = player(1, LEADER, characters=[ch("x", "V:2:2000"), ch("y", "V:2:2000")])
    st = match(player(0, "OP07-038", hand=["OP07-040", "OP07-040"], **_don()), foe)
    for target, draw in (("x", False), ("y", True)):
        play(st, 0, "OP07-040")
        for _ in range(6):
            if st.pending_effect is not None and st.pending_effect.card_id == "OP07-038":
                confirm(st, 0, draw)
            elif st.pending_effect is not None:
                confirm(st, 0, True)
            elif st.pending_choice is not None:
                choose(st, 0, target if target in st.pending_choice.options else st.pending_choice.options[0])
        assert len(st.player(0).hand) == 1  # first: the other copy of the card; second: the drawn card


# ------------------------------------------------------------------ low
def test_l1_counter_value_may_go_to_any_own_card():
    st = match(player(0, LEADER, hand=["ST01-002"], characters=[ch("a", "V:1:1000")]), player(1, LEADER), turn_seat=1)
    _attack(st, 1, "leader")
    act(st, 0, {"type": "block", "blocker_iid": None})
    targets = {a["buff_target"] for a in legal_actions(st, 0, catalog) if a["type"] == "counter"}
    assert targets == {"leader", "a"}


def test_l2_cannot_be_rested_cannot_pay_a_replacement():
    from battle.leave_replace import _rest_other_choice_options

    foe = player(1, LEADER, characters=[ch("x", "V:5:5000"), ch("y", "V:5:5000")], deny_rest_iids=["x"])
    st = match(player(0, LEADER), foe)
    op = {"cost": "rest_other_character", "rest_owner": "opponent"}
    assert _rest_other_choice_options(st.player(0), foe, None, catalog, op) == ["y"]  # Q928


def test_l3_usopp_cost_order():
    from battle.engine import effective_character_cost

    st = match(player(0, "OP10-042", characters=[ch("b", "V:3:3000:Dressrosa")]), player(1, LEADER))
    b = _inst(st, 0, "b")
    assert effective_character_cost(st, 0, b, catalog) == 4
    b.cost_mod = -3
    assert effective_character_cost(st, 0, b, catalog) == 0  # Q850


def test_l4_condition_of_opponents_attack_effect_is_read_at_the_attack():
    # Q1217: the DON!! given by OP15-012 on attack comes too late for [DON!! x1] [On Your Opponent's Attack].
    me = player(0, "OP11-041", hand=["V:1:1000"], don_rested=1, don_given=1)
    st = match(me, player(1, LEADER, characters=[ch("b", "OP15-012")]), turn_seat=1)
    _attack(st, 1, "b")
    _pick(st, ["leader-0"])
    assert st.player(0).leader_don == 1 and st.player(0).hand == ["V:1:1000"]


def test_l6_brook_both_out_of_cards_is_a_draw():
    me = player(0, "OP15-022", deck=[], deck_zero_this_turn=True)
    st = match(me, player(1, "OP15-022", deck=[], deck_zero_this_turn=True))
    _end_turn(st, 0)
    assert st.status == "finished" and st.winner_seat is None  # Q1324


def test_l6_brook_negated_loses_at_once():
    from battle.engine import rule_process

    st = match(player(0, "OP15-022", deck=[]), player(1, LEADER))
    rule_process(st)
    assert st.status == "playing"
    st.player(0).leader_effects_negated = True
    rule_process(st)
    assert st.winner_seat == 1  # Q1304


def test_l7_end_of_turn_effects_in_the_order_you_like():
    me = player(0, "OP02-049", hand=["V:1:1000"], characters=[ch("g", "OP02-065", rested=True)])
    st = match(me, player(1, LEADER))
    _end_turn(st, 0)
    for _ in range(8):
        if st.pending_effect is not None:
            confirm(st, 0, True)
        elif st.pending_choice is not None:
            opts, labels = st.pending_choice.options, st.pending_choice.option_labels or {}
            choose(st, 0, next((o for o in opts if labels.get(o, "").startswith("OP02-065")), opts[0]))
        else:
            break
    assert len(st.player(0).hand) == 2 and not _inst(st, 0, "g").rested  # Q247


def test_l8_zero_to_two_don_for_each():
    me = player(0, LEADER, hand=["OP18-046"], characters=[ch("a", "V:1:1000")], don_active=9, don_rested=1, don_given=10)
    st = match(me, player(1, LEADER))
    play(st, 0, "OP18-046")
    choose(st, 0, "a")
    choose(st, 0, "a")
    assert "a" not in st.pending_choice.options
    choose(st, 0, None)
    assert _inst(st, 0, "a").don_attached == 2 and st.player(0).leader_don == 0  # Q1525


def test_l9_bonney_must_activate_on_the_first_attack():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("b", "PRB02-004")]), player(1, LEADER), turn_seat=1)
    _attack(st, 1, "leader")
    assert st.pending_effect is None and _inst(st, 0, "b").once_used  # Q1035


def test_l10_zoro_rests_another_for_hody():
    me = player(0, LEADER, characters=[ch("z", "PRB02-006"), ch("a", "V:1:1000")])
    st = match(me, player(1, LEADER, hand=["OP06-035"], **_don()), turn_seat=1)
    play(st, 1, "OP06-035")
    choose(st, 1, "z")
    choose(st, 0, "a")
    assert not _inst(st, 0, "z").rested and _inst(st, 0, "a").rested  # Q1330


def test_l11_set_fewer_don_active():
    # OP12-026 uses rested DON!!, so keeping some rested can matter.
    st = match(player(0, "OP14-020", characters=[ch("u", "OP12-026")], hand=["OP14-031"], don_active=4, don_rested=2, don_given=6), player(1, LEADER))
    play(st, 0, "OP14-031")
    _drain(st)
    _end_turn(st, 0)
    choose(st, 0, "count:4")
    assert st.player(0).don_active == 4 and st.player(0).don_rested == 2  # Q1126


def test_l12_enel_after_trigger_that_adds_life():
    me = player(0, "OP05-098", life=["OP03-118"], hand=["V:1:1000", "V:1:1000", "V:1:1000"])
    st = match(me, player(1, LEADER, characters=[ch("a", "V:5:9000")]), turn_seat=1)
    attack_unblocked(st, 1, "a", "leader")
    act(st, 0, {"type": "trigger", "accept": True})
    _drain(st)
    assert len(st.player(0).life) == 2  # Q526: the Trigger's card and Enel's


def test_l12_laboon_sees_its_own_ko():
    st = match(player(0, LEADER, characters=[ch("l", "EB01-047", rested=True)]), player(1, LEADER, characters=[ch("a", "V:5:9000")]), turn_seat=1)
    attack_unblocked(st, 1, "a", "l")
    _drain(st)
    assert len(st.player(0).trash) == 2 and len(st.player(0).deck) == 19  # Q637


def test_l12_z_gains_power_for_the_turn_after_each_battle():
    foe = player(1, LEADER, characters=[ch(i, "V:3:3000:::Strike") for i in ("s", "t")])
    st = match(player(0, LEADER, characters=[ch("z", "ST05-010", rested=True)]), foe, turn_seat=1)
    base = power(st, 0, "z")
    attack_unblocked(st, 1, "s", "z")
    assert power(st, 0, "z") == base + 3000
    attack_unblocked(st, 1, "t", "z")
    assert power(st, 0, "z") == base + 6000  # Q206


def test_l12_imu_may_play_no_stage():
    from battle.engine import start_match

    deck = {"OP13-099": 1, "V:1:1000": 49}
    p0 = {"leader_card_id": "OP13-079", "cards": deck, "user_id": "a"}
    st = start_match("T", p0, {"leader_card_id": LEADER, "cards": {"V:1:1000": 50}, "user_id": "b"}, catalog, rng=random.Random(5))
    assert "mulligan" not in _types(st, 0) | _types(st, 1)
    choose(st, 0, None)
    assert not st.player(0).stages and len(st.player(0).deck) == 45 and "mulligan" in _types(st, st.first_seat)


def test_l13_select_one_of_your_characters_excludes_leader():
    me = player(0, "VL:5000:Baroque Works", hand=["EB01-038"], characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000")], **_don(3))
    st = match(me, player(1, LEADER), turn_seat=1)
    _attack(st, 1, "leader")
    act(st, 0, {"type": "block", "blocker_iid": None})
    act(st, 0, next(a for a in legal_actions(st, 0, catalog) if a.get("card_id") == "EB01-038"))
    for _ in range(4):
        if st.pending_effect is not None:
            confirm(st, 0, True)
        elif st.pending_choice is not None and st.pending_choice.options[0].startswith("don"):
            choose(st, 0, st.pending_choice.options[0])
    assert set(st.pending_choice.options) == {"a", "b"}


# ------------------------------------------------------------------ found while checking further
def test_search_play_with_five_characters_trashes_one():
    # 3-7-6-1: a sixth Character makes room by trashing one of the five.
    me = player(0, LEADER, hand=["OP08-007"], deck=["V:1:1000:Animal"] * 8, characters=[ch(f"c{i}", "V:1:1000") for i in range(4)], **_don())
    st = match(me, player(1, LEADER))
    play(st, 0, "OP08-007")
    act(st, 0, {"type": "select_search", "index": 0})
    for _ in range(4):
        act(st, 0, {"type": "order_search_bottom", "index": 0})
    choose(st, 0, "c1")
    p = st.player(0)
    assert len(p.characters) == 5 and "c1" not in _ids(st, 0) and p.hand == [] and p.trash == ["V:1:1000"]
    assert sum(c.card_id == "V:1:1000:Animal" and c.rested for c in p.characters) == 1


def test_rest_all_respects_cannot_be_rested():
    # OP17-022 is a Character effect: OP15-024 stays active; Zoro may have another one rested instead.
    foe = player(1, LEADER, characters=[ch("u", "OP15-024"), ch("a", "V:1:1000"), ch("z", "PRB02-006")])
    st = match(player(0, LEADER, hand=["OP17-022"], **_don()), foe)
    play(st, 0, "OP17-022")
    for _ in range(4):
        if st.pending_choice is not None:
            choose(st, st.pending_choice.seat, "a" if "a" in st.pending_choice.options else st.pending_choice.options[0])
    assert {c.iid: c.rested for c in foe.characters} == {"u": False, "a": True, "z": False}


def test_op15_024_can_be_rested_by_an_event():
    st = match(player(0, LEADER, hand=["OP17-038"], **_don()), player(1, LEADER, characters=[ch("u", "OP15-024")]))
    play(st, 0, "OP17-038")
    _pick(st, ["u"])
    assert _inst(st, 1, "u").rested


def test_m5_search_cannot_play_a_banned_character():
    me = player(0, LEADER, characters=[ch("t", "OP08-007")], deck=["V:1:1000:Animal"] * 8)
    st = match(me, player(1, LEADER))
    me.cannot_play_rules = [{"card_type": "character", "also_effects": True}]
    _attack(st, 0, "t")
    assert st.pending_search is None or st.pending_search.eligible == []


# ------------------------------------------------------------------ the player picks trash cards
def test_trash_to_bottom_cost_is_picked_in_order():
    trash = ["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]
    me = player(0, LEADER, characters=[ch("s", "OP05-082")], trash=list(trash), deck=["V:9:9000"])
    st = match(me, player(1, LEADER, hand=["V:1:1000"] * 6))
    _activate(st, "s")
    _to_choice(st)
    choose(st, 0, "otrash:2:V:3:3000")
    choose(st, 0, "otrash:0:V:1:1000")
    assert st.player(0).trash == ["V:2:2000", "V:4:4000"]
    assert st.player(0).deck == ["V:9:9000", "V:3:3000", "V:1:1000"]


def test_opponent_picks_their_own_trash_cards():
    # OP05-079 Q&A: the opponent chooses; with 2 or fewer cards all of them go.
    st = match(player(0, LEADER, **_don()), player(1, LEADER, trash=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]))
    play(st, 0, "OP05-079")
    _to_choice(st)
    assert st.pending_choice.seat == 1
    for tok in ("otrash:3:V:4:4000", "otrash:0:V:1:1000", "otrash:1:V:2:2000"):
        choose(st, 1, tok)
    assert st.player(1).trash == ["V:3:3000"] and st.player(1).deck[-3:] == ["V:4:4000", "V:1:1000", "V:2:2000"]


def test_twenty_trash_cards_choose_which_stay():
    trash = [f"V:{i % 9 + 1}:{i}000" for i in range(21)]
    st = match(player(0, LEADER, characters=[ch("k", "OP05-080")], trash=list(trash)), player(1, LEADER))
    _attack(st, 0, "k")
    _to_choice(st)
    choose(st, 0, f"otrash:7:{trash[7]}")
    assert st.player(0).trash == [trash[7]]


def test_replacement_paid_with_trash_cards_is_picked():
    trash = ["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]
    st = match(player(0, LEADER, characters=[ch("z", "OP17-095")], trash=list(trash)), player(1, LEADER, **_don()), turn_seat=1)
    play(st, 1, "OP15-100")
    seen = []
    for _ in range(12):
        if st.pending_choice is None and st.pending_replace is None and st.pending_effect is None:
            break
        pc = st.pending_choice
        if pc is not None and pc.options[0].startswith("otrash:"):
            seen.append(len(pc.options))
            choose(st, 0, pc.options[-1])
        elif pc is not None:
            choose(st, pc.seat, "z" if "z" in pc.options else pc.options[0])
        else:
            confirm(st, st.pending_effect.seat, True)
    assert _ids(st, 0) == ["z"] and seen == [4, 3, 2] and st.player(0).trash == ["V:1:1000"]


def test_q1129_the_character_being_koed_may_be_rested_instead():
    st = match(player(0, LEADER, characters=[ch("l", "OP14-034"), ch("s", "V:4:5000:Straw Hat Crew")]), player(1, LEADER, **_don()), turn_seat=1)
    play(st, 1, "OP15-100")
    for _ in range(12):
        pc = st.pending_choice
        if pc is not None and pc.seat == 0:
            assert "s" in pc.options
            choose(st, 0, "s")
        elif pc is not None:
            choose(st, 1, "s" if "s" in pc.options else pc.options[0])
        elif st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        else:
            break
    assert _ids(st, 0) == ["l", "s"] and _inst(st, 0, "s").rested
