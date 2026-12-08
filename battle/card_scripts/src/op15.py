"""OP-15 card scripts. Build with: python scripts/build_card_scripts.py op15"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-15"
CARDS = {}

# ---------------------------------------------------------------- red 001-021
EB = "East Blue"


def give_opp_don_cost():
    """「You may give 1 of your opponent's rested DON!! cards to 1 of your opponent's Characters:」"""
    return {"op": "attach_don", "count": 1, "as_cost": True, "optional": True, "from_rested": True, "from_owner": "opponent",
            "target_kind": "opponent_character"}


def give_rested_don_any(**kw):
    """「Give up to 1 rested DON!! card to its owner's Leader or 1 of their Characters」(either player's DON!!)."""
    return {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "any_leader_or_character", **kw}


def replace_ko_with_trash(**kw):
    return both_turns(ops=[{"op": "replace_leave", "trigger": "ko", "target": "self", "cost": "trash_hand", "count": 1, "optional": True, **kw}])


CARDS["OP15-001"] = {"abilities": [
    {"timing": "opponent_turn", "require_don_attached_gte": 1, "require_only_own_chars_trait": EB, "ops": [
        {"op": "buff", "amount": -2000, "target_kind": "opponent_character", "all": True, "optional": False}]},
    {"timing": "activate_main", "once": True, "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "don_attached_gte": 2}]},
]}
CARDS["OP15-002"] = {"abilities": [
    *[{"timing": t, "optional": True, "ops": [
        {"op": "trash_hand", "count": 20, "any_number": True, "optional": True, "as_cost": True, "card_type": "event_or_stage", "owner": "self"},
        {"op": "buff", "amount": 1000, "target_kind": "leader", "optional": False, "duration": "battle", "per_trash_cards": 1}]}
      for t in ("when_attacking", "on_opponent_attack")],
    {"timing": "activate_main", "once": True, "ops": [{"op": "draw", "count": 1, "require_event_activated_cost_gte": 3}]},
], "notes": "Q&A: Events used via [Trigger] do not count for the draw."}
CARDS["OP15-003"] = {"abilities": [
    *replace_ko_with_trash(hand_card_type="character", power_lte=6000),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [give_opp_don_cost(), give_rested_don_any()]},
]}
CARDS["OP15-004"] = {"abilities": [{"timing": "on_play", "require_leader_power_lte": 0, "ops": [debuff_opp(3000)]}]}
CARDS["OP15-005"] = {"abilities": [{"timing": "when_attacking", "require_opp_given_don_gte": 1, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "turn"}]}]}
CARDS["OP15-006"] = {"abilities": both_turns(require_trash_events_gte=4, ops=[{"op": "buff_self", "amount": 2000}])}
CARDS["OP15-007"] = {"abilities": [{"timing": "on_play", "require_leader_trait": EB, "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 5, "from_zone": "hand"}]}]}
CARDS["OP15-008"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "attach_don", "count": 3, "optional": True, "from_rested": True, "from_owner": "opponent", "target_kind": "opponent_character"},
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"}]},
    {"timing": "activate_main", "once": True, "require_played_this_turn": True, "ops": [
        {"op": "buff", "amount": -1000, "target_kind": "opponent_character", "all": True, "optional": False, "duration": "turn",
         "per_target_don_attached": True}]},
], "notes": "Each opponent Character gets −1000 per DON!! given to it."}
CARDS["OP15-009"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_remove", "target": "own_filtered", "cost": "self_power_minus", "amount": -2000,
     "apply_to": "leader", "base_power_lte": 7000, "optional": True}])}
CARDS["OP15-010"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested_don_any()]}]}
CARDS["OP15-011"] = {"abilities": [
    {"timing": "opponent_turn", "require_leader_trait": EB, "ops": [
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}, {"op": "buff_self", "amount": 2000}]},
    {"timing": "on_ko", "require_leader_trait": EB, "ops": [ko_opp(base_power_lte=6000)]},
]}
CARDS["OP15-012"] = {"abilities": [
    {"timing": "when_attacking", "ops": [give_rested_don_any()]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP15-013"] = {"keywords": ["blocker"], "abilities": [{"timing": "hand_cost", "require_leader_power_lte": 0, "ops": [
    {"op": "hand_cost_reduce", "amount": -2}]}]}
CARDS["OP15-014"] = {"abilities": [
    *replace_ko_with_trash(hand_card_type="event"),
    {"timing": "on_play", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "event", "cost_lte": 3, "trait_contains": "Dressrosa", "from_zone": "hand"}]},
]}
CARDS["OP15-015"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "from_owner": "opponent", "target_kind": "opponent_character"},
    debuff_opp(1000, don_attached_gte=1)]}]}
CARDS["OP15-016"] = {}
CARDS["OP15-017"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [give_opp_don_cost(), give_rested_don_any()]}]}
CARDS["OP15-018"] = {"abilities": [{"timing": "when_attacking", "ops": [ko_opp(power_lte=3000, don_attached_gte=1)]}]}
CARDS["OP15-019"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1},
                                  {"op": "buff", "amount": 1000, "target_kind": "leader", "optional": False, "duration": "until_opp_turn_end"}]},
    {"timing": "trigger", "ops": [debuff_opp(4000)]},
]}
CARDS["OP15-020"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "buff", "amount": 3000, "target_kind": "leader", "optional": False, "duration": "turn"},
    debuff_opp(8000, duration="until_opp_turn_end"),
    dict(trash_hand_cost(count=2)),
    ko_opp(power_lte=0)]}],
    "notes": "Q&A: with 1 card in hand you may trash it, but the K.O. does not happen."}
CARDS["OP15-021"] = {"abilities": [
    {"timing": "hand_cost", "require_trash_events_gte": 4, "ops": [{"op": "hand_cost_reduce", "amount": -3}]},
    {"timing": "on_play", "ops": [debuff_opp(3000)]},
    {"timing": "counter_event", "ops": [debuff_opp(3000)]},
]}


# ---------------------------------------------------------------- green 022-038
SHC = "Straw Hat Crew"


def give_opp_don_to_opp_char(count=1, from_cost_area=False):
    op = {"op": "attach_don", "count": count, "optional": True, "from_owner": "opponent", "target_kind": "opponent_character"}
    op["from_cost_area" if from_cost_area else "from_rested"] = True
    return op


CARDS["OP15-022"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "rule_deckout_end_of_turn"}]},
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "trash_deck_top", "count": 4},
        {"op": "set_character_active", "count": 1, "target_kind": "own_character", "optional": True, "require_deck_lte": 0}]},
]}
CARDS["OP15-023"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "skip_untap", "count": 2, "target_kind": "opponent_character_rested", "optional": True,
                                 "include_leader": True, "include_don": True, "include_stage": True}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        give_opp_don_cost(), give_rested_don_any(from_cost_area=True, from_rested=False)]},
], "notes": "Errata (2026-03-13): the DON!! given may be active or rested."}
CARDS["OP15-024"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [
        {"op": "cannot_be_rested", "target_kind": "self", "optional": False},
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]},
    {"timing": "on_ko", "ops": [rest_opp_char(cost_lte=7, target_kind="opponent_leader_or_character", include_leader=True)]},
], "notes": "Engine: rest-immunity also covers opponent Events (printed: only Leader/Character effects)."}
CARDS["OP15-025"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    give_opp_don_to_opp_char(2, from_cost_area=True),
    {"op": "skip_untap", "count": 1, "target_kind": "opponent_character_rested", "don_attached_gte": 3, "optional": True, "at_end_of_turn": True}]}]}
CARDS["OP15-026"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, EB)]},
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), give_opp_don_to_opp_char()]},
]}
CARDS["OP15-027"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "rest_opponent_character", "count": 1, "optional": True, "don_attached_gte": 1}]}]}
CARDS["OP15-028"] = {"abilities": [{"timing": "on_play", "require_leader_trait": EB, "ops": [give_opp_don_to_opp_char(1, from_cost_area=True)]}]}
CARDS["OP15-029"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5, "duration": "until_opp_turn_end"}]}]}
CARDS["OP15-030"] = {}
CARDS["OP15-031"] = {"abilities": [{"timing": "on_play", "ops": [
    ko_opp(target_kind="opponent_character_rested", cost_eq_don_attached=True)]}]}
CARDS["OP15-032"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(target_kind="opponent_character_active", include_leader=True, include_don=True, include_stage=True)]},
    {"timing": "activate_main", "optional": True, "require_leader_trait": SHC, "ops": [
        trash_self_cost(), {"op": "set_character_active", "count": 1, "target_kind": "own_character", "optional": True, "base_cost_lte": 8}]},
]}
CARDS["OP15-033"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "set_character_active", "target_kind": "leader", "optional": False, "require_leader_trait": "Fish-Man"},
    {"op": "life_to_hand", "count": 1, "position": "top", "optional": False, "owner": "self"}]}]}
CARDS["OP15-034"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Brook", "duration": "turn"}]}]}
CARDS["OP15-035"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_remove", "target": "own_filtered", "cost": "rest_own", "rest_count": 2,
     "base_power_lte": 7000, "optional": True}])}
CARDS["OP15-036"] = {"abilities": [{"timing": t, "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=4)]}
                                   for t in ("on_play", "when_attacking")]}
CARDS["OP15-037"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, EB, exclude_name="The Outcome Will Tell Us Who's Strong and Who's Weak")]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP15-038"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "skip_untap", "count": 1, "target_kind": "opponent_character_rested", "cost_lte": 8,
                                   "don_attached_gte": 2, "optional": True}]},
    {"timing": "counter_event", "ops": [buff_battle(4000, name_contains="Krieg")]},
]}


# ---------------------------------------------------------------- blue 039-057
DR = "Dressrosa"


def trash_event_cost():
    return dict(trash_hand_cost(), card_type="event")


def activate_event_from_hand(**kw):
    """「activate up to 1 … Event from your hand」: resolve its [Main] without paying its cost."""
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "event", "from_zone": "hand", **kw}


CARDS["OP15-039"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_attack", "target_kind": "leader"}]),
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "leader", "as_cost": True, "optional": False},
        {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": False, "target_kind": "own_character", "trait_contains": DR},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_eq": 3, "trait_contains": DR, "from_zone": "hand"}]},
], "notes": "Q&A: the returned cost-3 Dressrosa Character may be played again."}
CARDS["OP15-040"] = {"abilities": [{"timing": "on_play", "ops": [search(3, DR)]}]}
CARDS["OP15-041"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "return_to_bottom", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character"},
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"}]},
]}
CARDS["OP15-042"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_leader_name": "Rebecca", "ops": [
        trash_hand_cost(), {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"}]},
    {"timing": "on_ko", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "self_card": True, "destination": "hand"}]},
]}
CARDS["OP15-043"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Bobby Funk", "from_zone": "hand"}]}]}
CARDS["OP15-044"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [search(3, DR, card_type="event")]}]}
CARDS["OP15-045"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_event_cost(), {"op": "draw", "count": 2}]}]}
CARDS["OP15-046"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_trait": DR, "ops": [
    activate_event_from_hand(trait_contains=DR)]}]}
CARDS["OP15-047"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "own_character", "count": 1, "optional": True, "duration": "turn"}]}]}
CARDS["OP15-048"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_event_cost(), {"op": "draw", "count": 2}]},
    {"timing": "on_ko", "require_opponent_turn": True, "ops": [{"op": "opponent_hand_to_bottom", "count": 1}]},
]}
CARDS["OP15-049"] = {}
CARDS["OP15-050"] = {"abilities": both_turns(require_own_name_on_field="Kelly Funk", ops=[{"op": "buff_self", "amount": 3000}])}
CARDS["OP15-051"] = {"abilities": [{"timing": "opponent_turn", "require_leader_trait": DR, "ops": [{"op": "buff_self", "amount": 3000}]}]}
CARDS["OP15-052"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_remove", "target": "own_filtered", "cost": "return_own_to_bottom", "base_power_lte": 7000,
     "optional": True}])}
CARDS["OP15-053"] = {"abilities": [
    *both_turns(require_don_attached_gte=1, ops=[{"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "on_play", "ops": [search(3, DR)]},
]}
CARDS["OP15-054"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Lucy", "ops": [
    {"op": "choose_one", "optional": True, "options": [
        {"id": "draw", "label": "Draw 2, trash 1, then play a cost 4 or less Dressrosa Character", "ops": [
            {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"},
            {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 4, "trait_contains": DR, "from_zone": "hand"}]},
        {"id": "stage", "label": "Return up to 1 Stage to its owner's hand", "ops": [
            {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_stage", "card_type": "stage"}]},
    ]}]}]}
CARDS["OP15-055"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "choose_one", "optional": True, "options": [
        {"id": "draw", "label": "Draw 2 cards", "ops": [{"op": "draw", "count": 2}]},
        {"id": "blocker", "label": "A Dressrosa Character gains Blocker", "ops": [
            {"op": "grant_keyword", "keyword": "blocker", "target_kind": "own_character", "trait_contains": DR, "count": 1, "optional": True,
             "duration": "until_opp_turn_end"}]},
    ]}]}]}
CARDS["OP15-056"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "draw", "count": 2},
        {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "leader", "require_leader_name": "Lucy", "duration": "turn",
         "optional": False},
        {"op": "buff", "amount": 3000, "target_kind": "leader", "require_leader_name": "Lucy", "duration": "turn", "optional": False}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}]},
]}
CARDS["OP15-057"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": DR, "ops": [{"op": "draw", "count": 1}]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True},
        dict(trash_hand_cost(), card_type="event_or_stage"),
        buff_battle(2000)]},
]}
