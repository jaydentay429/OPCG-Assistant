"""The heuristic AI uses its cards the way players do (mistakes seen in games with tournament decks)."""

from __future__ import annotations

import random

from harness import act, catalog, ch, match, player

from battle.ai import _activate_spec_value, _score_choice, pick_ai_action
from battle.engine import legal_actions, start_match

FOE = "OP14-020"


def _pick(st, seat=0):
    return pick_ai_action(st, seat, catalog)


def _activate_score(st, iid):
    return _activate_spec_value(st, 0, iid, catalog)


def test_imu_plays_a_stage_at_the_start():
    deck = {"OP13-099": 1, "OP13-083": 4, "V:1:1000": 45}
    st = start_match(
        "T", {"leader_card_id": "OP13-079", "cards": deck, "user_id": "a"},
        {"leader_card_id": FOE, "cards": {"V:1:1000": 50}, "user_id": "b"}, catalog, rng=random.Random(5),
    )
    assert _pick(st)["type"] == "select_choice"


def test_buggy_leader_brings_the_big_body():
    # 5 DON!!: the Leader puts the cost 9 Alvida down, instead of paying 4 for the small Buggy.
    st = match(player(0, "OP09-042", don_active=5, don_given=5, hand=["EB05-021", "ST25-004", "ST33-003"]), player(1, FOE))
    first = _pick(st)
    assert (first["type"], first["source_iid"]) == ("activate_main", "leader")
    for _ in range(4):
        act(st, 0, _pick(st))
    assert "EB05-021" in [c.card_id for c in st.player(0).characters]


def test_gunko_leader_keeps_the_hand_without_an_8000_body():
    kw = {"don_active": 3, "don_given": 3, "hand": ["V:9:9000", "V:9:9000"]}
    assert _activate_score(match(player(0, "OP18-060", **kw), player(1, FOE)), "leader") < 0
    big = [ch("big", "V:8:9000")]
    assert _activate_score(match(player(0, "OP18-060", characters=big, **kw), player(1, FOE)), "leader") > 0


def test_thousand_sunny_does_not_return_don_for_nothing():
    kw = {"don_active": 3, "don_given": 3, "stages": [ch("s", "OP18-075")]}
    st = match(player(0, "OP18-021", characters=[ch("a", "OP18-031")], **kw), player(1, FOE))
    assert _activate_score(st, "s") < 0


def test_imu_pays_with_the_hand_not_with_a_good_character():
    st = match(player(0, "OP13-079", hand=["V:1:1000"], characters=[ch("a", "OP13-083")]), player(1, FOE))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    score = {a["target_iid"]: _score_choice(st, 0, a, catalog) for a in legal_actions(st, 0, catalog) if a["type"] == "select_choice"}
    assert score["opt:1"] > score["opt:0"]
