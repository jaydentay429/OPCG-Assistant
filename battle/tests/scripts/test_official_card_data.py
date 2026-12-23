"""Cards whose data or script was corrected against the official card list, plus the ten P cards that had no text."""

from __future__ import annotations

import json
from pathlib import Path

from harness import act, attack_unblocked, ch, match, play, player, power, take_trigger
from test_script_eb03_a import _activate, _counter, _drain, _options, _pick, _to_choice
from test_script_op01_red_green import _search_options
from test_script_st01_10 import _cids

LEADER = OPP = "VL:5000"
SHC = "Straw Hat Crew"
CARDS = json.loads((Path(__file__).resolve().parents[3] / "index" / "cards_by_id.json").read_text(encoding="utf-8"))


def _hand_pick(st, seat, cid):
    return f"hand:{st.player(seat).hand.index(cid)}:{cid}"


def test_colors_and_types_match_the_official_list():
    assert all(CARDS[c]["colors_en"] == ["Black"] for c in CARDS if c.startswith("OP17-119"))
    assert CARDS["P-042"]["traits_en"] == ["Land of Wano", SHC]
    assert CARDS["ST11-002"]["traits_en"] == ["Music", "FILM"]


def test_every_playable_card_has_a_color_and_a_cost():
    for cid, row in CARDS.items():
        kind = row.get("card_type_en")
        if kind in {"Character", "Event", "Stage"} and not cid.startswith("DON"):
            assert row.get("colors_en") and row.get("cost") is not None, cid


def test_op01_016_finds_any_card_of_the_type():
    event = f"VE:1:{SHC}"
    st = match(player(0, LEADER, don_active=1, deck=[event, "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP01-016")
    _to_choice(st)
    assert _search_options(st) == [event]


def test_op13_077_counter_lasts_for_the_battle_only():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP13-077"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP13-077")
    _drain(st)
    assert power(st, 0, "leader") == 8000
    act(st, 0, {"type": "pass_counter"})
    _drain(st)
    assert st.attack is None and power(st, 0, "leader") == 5000


def test_op01_026_trigger_may_pick_nothing():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP01-026")
    _to_choice(st)
    assert st.pending_choice.optional


def test_op18_118_can_set_a_water_seven_stage_active():
    st = match(player(0, "OP03-021", characters=[ch("l", "OP18-118")], stages=[ch("g", "OP03-075", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not st.player(0).stages[0].rested


def test_p_096_girl():
    st = match(player(0, "VL:5000::Nami", don_active=3, don_rested=1, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "P-096")
    _pick(st, [_hand_pick(st, 0, "V:1:1000")])
    _drain(st)
    girl = next(c.iid for c in st.player(0).characters)
    assert len(st.player(0).hand) == 1
    assert _activate(st, girl)
    _to_choice(st)
    _drain(st)
    assert st.player(0).leader_don == 1


def test_p_110_vanilla():
    assert CARDS["P-110"]["power"] == 9000 and CARDS["P-110"]["effect_en"] == "-"


def test_p_150_kuzan():
    st = match(player(0, LEADER, don_active=5, trash=["OP17-103", "V:1:1000"]), player(1, OPP))
    trigger_cost_1 = next(c for c, r in CARDS.items() if r.get("cost") == 1 and r.get("card_type_en") == "Character"
                          and r.get("trigger_en") and "-P" not in c)
    st.player(0).trash[0] = trigger_cost_1
    play(st, 0, "P-150")
    _to_choice(st)
    assert len(_options(st)) == 1 and trigger_cost_1 in _options(st)[0]
    _pick(st, [_options(st)[0]])
    _drain(st)
    assert trigger_cost_1 in _cids(st, 0)
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("a", "V:6:6000"), ch("b", "V:7:7000")]))
    take_trigger(st, 0, "P-150")
    _drain(st)
    assert st.player(1).deny_attack_iids == ["a"]


def test_p_151_smoker():
    deck = ["V:3:3000:Navy", *["V:1:1000"] * 6]
    st = match(player(0, "VL:5000:Navy", don_active=5, don_given=5, hand=["V:2:1000"], deck=deck), player(1, OPP))
    play(st, 0, "P-151")
    _pick(st, [_hand_pick(st, 0, "V:2:1000")])
    _to_choice(st)
    assert _search_options(st) == ["V:3:3000:Navy"] and st.player(0).don_rested == 6
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:2:1000"], deck=deck), player(1, OPP))
    play(st, 0, "P-151")
    _pick(st, [_hand_pick(st, 0, "V:2:1000")])
    _drain(st)
    assert st.pending_search is None and st.player(0).don_rested == 5


def test_p_152_newgate():
    st = match(player(0, LEADER, don_active=10, characters=[ch("m", "V:3:3000")]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "P-152")
    _to_choice(st)
    assert _options(st) == ["x"]
    assert power(st, 0, "leader") == 7000 and power(st, 0, "m") == 5000


def test_p_153_ace():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:3:5000"), ch("y", "V:4:6000")]))
    play(st, 0, "P-153")
    _pick(st, ["x", "y"])
    _drain(st)
    assert power(st, 1, "x") == 2000 and power(st, 1, "y") == 3000


def test_p_154_luffy():
    ace = "V:7:8000::Portgas.D.Ace"
    st = match(player(0, "VL:5000::Portgas.D.Ace", don_active=9, hand=[ace, "V:7:9000::Portgas.D.Ace"]), player(1, OPP))
    play(st, 0, "P-154")
    _to_choice(st)
    _pick(st, _options(st)[:1])
    _drain(st)
    assert ace in _cids(st, 0) and st.player(0).don_rested == 9 and len(st.player(0).hand) == 1


def test_p_157_luffy():
    elb = "V:4:5000:Elbaph"
    st = match(player(0, LEADER, don_active=7, hand=["V:1:1000"], trash=[elb, "V:5:5000:Elbaph"]), player(1, OPP))
    play(st, 0, "P-157")
    _pick(st, [_hand_pick(st, 0, "V:1:1000")])
    _drain(st)
    assert elb in _cids(st, 0) and "V:5:5000:Elbaph" not in _cids(st, 0)


def test_p_159_luffy():
    shc = f"V:4:6000:{SHC}"
    for don, played in ((1, True), (0, False)):
        st = match(player(0, LEADER, leader_don=don, characters=[ch("l", "P-159", rested=True)], hand=[shc]),
                   player(1, OPP, leader_don=5), turn_seat=1)
        attack_unblocked(st, 1, "leader", "l")
        if played:
            _to_choice(st)
            _pick(st, [f"hand:0:{shc}"])
        _drain(st)
        assert (shc in _cids(st, 0)) is played




def test_alternate_art_keeps_the_printed_name():
    from battle.effects import _card_has_name

    arts = [(c, r) for c, r in CARDS.items() if "(Parallel)" in str(r.get("name_en"))]
    assert arts
    for cid, row in arts:
        base = CARDS.get(cid.rsplit("-", 1)[0])
        if base and base.get("name_en"):
            assert _card_has_name(row, base["name_en"]), cid


def _opp_order(st, *cids):
    """The owner of the cards arranges them: the first pick lies on top of the next ones."""
    for cid in cids:
        assert st.pending_choice.seat == 1
        tok = next(o for o in st.pending_choice.options if o.endswith(f":{cid}"))
        act(st, 1, {"type": "select_choice", "target_iid": tok})


def test_owner_orders_their_cards_on_the_bottom_of_the_deck():
    foes = [ch("x", "V:2:2000"), ch("y", "V:1:1000")]
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-056"]), player(1, OPP, characters=foes))
    play(st, 0, "OP06-056")
    for iid in ("x", "y"):
        act(st, 0, {"type": "select_choice", "target_iid": iid})
    _opp_order(st, "V:1:1000")
    assert st.pending_choice is None and st.player(1).deck[-2:] == ["V:1:1000", "V:2:2000"]


def test_owner_orders_three_characters_and_one_character_needs_no_order():
    foes = [ch("a", "V:1:1000"), ch("b", "V:1:2000"), ch("c", "V:1:3000"), ch("d", "V:4:4000")]
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP17-041", "V:1:1000"]), player(1, OPP, characters=foes))
    play(st, 0, "OP17-041")
    _to_choice(st)
    while st.pending_choice and st.pending_choice.seat == 0:
        act(st, 0, {"type": "select_choice", "target_iid": st.pending_choice.options[0]})
    _opp_order(st, "V:1:3000", "V:1:1000")
    assert st.pending_choice is None and st.player(1).deck[-3:] == ["V:1:3000", "V:1:1000", "V:1:2000"]
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-056"]), player(1, OPP, characters=foes[:1]))
    play(st, 0, "OP06-056")
    _drain(st)
    assert st.pending_choice is None


def test_op05_058_each_player_orders_their_own_cards():
    mine = [ch("a", "V:1:1000"), ch("b", "V:1:2000")]
    foes = [ch("x", "V:2:3000"), ch("y", "V:2:4000")]
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP05-058"], characters=mine), player(1, OPP, characters=foes))
    play(st, 0, "OP05-058")
    assert st.pending_choice.seat == 0
    act(st, 0, {"type": "select_choice", "target_iid": "order:1:V:1:2000"})
    _opp_order(st, "V:2:4000")
    assert st.player(0).deck[-2:] == ["V:1:2000", "V:1:1000"] and st.player(1).deck[-2:] == ["V:2:4000", "V:2:3000"]


def test_op16_074_opponent_returns_what_they_have():
    st = match(player(0, LEADER, characters=[ch("m", "OP16-074", rested=True)]),
               player(1, OPP, don_given=3, leader_don=3, characters=[ch("big", "V:9:20000")]), turn_seat=1)
    attack_unblocked(st, 1, "big", "m")
    _drain(st)
    assert st.player(1).don_given == 0 and st.player(1).leader_don == 0


def test_st02_010_active_after_a_blocker_with_an_on_ko_choice():
    # EB03-007: [Blocker], [On K.O.] play a Character without base effects from the hand (a choice for its owner).
    st = match(player(0, LEADER, characters=[ch("h", "ST02-010", don_attached=1)]),
               player(1, OPP, characters=[ch("b", "EB03-007")], hand=["V:1:1000", "V:1:2000"]))
    st.player(0).characters[0].power_until_end = [{"amount": 9000, "expire_seat": 1}]
    act(st, 0, {"type": "attack", "attacker_iid": "h", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": "b"})
    act(st, 1, {"type": "pass_counter"})
    assert st.pending_choice.seat == 1
    act(st, 1, {"type": "select_choice", "target_iid": st.pending_choice.options[0]})
    _drain(st)
    assert len(st.player(1).characters) == 1 and not st.player(0).characters[0].rested


def test_op12_021_can_still_attack_and_block():
    st = match(player(0, "VL:5000:X:Y:Slash", don_given=6, characters=[ch("c", "OP12-021")]), player(1, OPP))
    st.player(0).don_rested = 6
    act(st, 0, {"type": "attack", "attacker_iid": "c", "target_iid": "leader"})
    assert st.player(0).characters[0].rested


def test_op18_105_declining_to_reveal_ends_the_trigger():
    # OP18-079 is a CP Leader. Declining used to ask again without end.
    st = match(player(0, "OP18-079", hand=["OP18-100", "OP18-103"]), player(1, OPP))
    take_trigger(st, 0, "OP18-105")
    assert st.pending_choice and st.pending_choice.card_id == "OP18-105"
    act(st, st.pending_choice.seat, {"type": "skip_choice"})
    assert st.pending_choice is None and len(st.player(0).hand) == 2


def test_a_declined_replacement_is_not_offered_twice():
    # OP15-003 is scripted under both turns; declining used to ask a second time.
    st = match(player(0, LEADER, characters=[ch("k", "OP15-003", rested=True)], hand=["V:1:1000"]),
               player(1, OPP, characters=[ch("big", "V:9:20000")]), turn_seat=1)
    attack_unblocked(st, 1, "big", "k")
    assert st.pending_choice and st.pending_choice.card_id == "OP15-003"
    act(st, 0, {"type": "skip_choice"})
    assert st.pending_choice is None and st.player(0).characters == []


def test_op18_031_replacement_only_on_the_opponents_turn():
    from battle.leave_group import _replacements
    from battle.effect_library import get_abilities

    for turn, offered in ((0, 0), (1, 1)):
        st = match(player(0, LEADER, characters=[ch("f", "OP18-031"), ch("x", "V:1:1000")]), player(1, OPP), turn_seat=turn)
        assert len(list(_replacements(st, 0, st.player(0).characters, "ko", get_abilities))) == offered
