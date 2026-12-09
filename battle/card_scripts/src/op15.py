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
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "cost": "self_power_minus", "amount": -2000,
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
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "cost": "rest_own", "rest_count": 2,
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
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "cost": "return_own_to_bottom", "base_power_lte": 7000,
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


# ---------------------------------------------------------------- purple 058-078
SKY = "Sky Island"
ENEL_BUFF = buff_battle(2000, name_contains="Enel")


def don_minus_draw(n=1):
    return {"timing": "on_play", "optional": True, "ops": [don_minus(n), {"op": "draw", "count": 1}]}


def six_or_less(**ab):
    return dict(ab, require_don_field_lte=6)


CARDS["OP15-058"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "rule_don_deck_size", "count": 6}]},
    {"timing": "activate_main", "once": True, "require_turn_gte": 2, "ops": [
        gain_don(1), gain_don(4, rested=True),
        {"op": "attach_don", "count": 4, "from_rested": True, "optional": True, "target_kind": "own_character"}]},
], "notes": "Q&A: only 6 DON!! needed; the DON!! deck stays 6 even if the Leader's effect is negated."}
CARDS["OP15-059"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "choose_one", "chooser": "opponent", "optional": False, "options": [
        {"id": "return_don", "label": "Return 1 active DON!! to your DON!! deck", "ops": [
            {"op": "return_don", "count": 1, "owner": "opponent", "active_only": True}]},
        {"id": "minus", "label": "Take −2000 power", "ops": [debuff_opp(2000, tk="opponent_leader_or_character")]},
    ]}]}],
    "notes": "Opponent picks. Q&A: with no active DON!! they cannot return one, so the −2000 applies."}
CARDS["OP15-060"] = {"abilities": [
    *both_turns(require_don_field_lte=6, ops=[
        {"op": "cannot_be_removed", "target_kind": "self", "optional": False}, {"op": "buff_self", "amount": 2000}]),
    {"timing": "activate_main", "optional": True, "ops": [
        don_minus(1), {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "until_opp_turn_end"},
        {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"}]},
]}
CARDS["OP15-061"] = {"abilities": [don_minus_draw(), six_or_less(timing="when_attacking", ops=[debuff_opp(1000)])]}
CARDS["OP15-062"] = {}
CARDS["OP15-063"] = {"abilities": [don_minus_draw(), six_or_less(timing="on_ko", ops=[ko_opp(power_lte=2000)])]}
CARDS["OP15-064"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_own_name_all": "Satori;Hotori", "ops": [
    don_minus(2), {"op": "rest_character", "target_kind": "self", "as_cost": True}, rest_opp_char(target_kind="opponent_character", power_lte=5000)]}],
    "notes": "Q&A: a Leader treated as having all names satisfies [Satori]/[Hotori]."}
CARDS["OP15-065"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "reveal_deck_top", "cost_lte": 2}, dict(gain_don(1, rested=True), if_revealed=True)]}]}
CARDS["OP15-066"] = {"abilities": [don_minus_draw(), six_or_less(timing="when_attacking", ops=[
    {"op": "look_deck", "count": 2, "position": "top_or_bottom"}])], "notes": "Q&A: both cards go to the same place (not 1 top and 1 bottom)."}
CARDS["OP15-067"] = {"abilities": [
    *both_turns(require_don_field_lte=6, ops=[{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]),
    don_minus_draw()]}
CARDS["OP15-068"] = {"abilities": both_turns(require_don_field_lte=6, ops=[
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}])}
CARDS["OP15-069"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "cost": "return_don", "don_count": 1, "base_power_lte": 7000,
     "optional": True}])}


def warrior_aura(kw, name):
    grant = [{"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": "permanent"},
             {"op": "grant_keyword", "keyword": kw, "target_kind": "own_character", "name_contains": name, "all": True,
              "duration": "permanent", "optional": False}]
    base = [{"op": "set_base_power", "target_kind": "self", "amount": 6000, "optional": False},
            {"op": "set_base_power", "target_kind": "own_character", "all": True, "name_contains": name, "include_leader": True,
             "amount": 6000, "optional": False}]
    return [{"timing": "your_turn", "ops": grant}, {"timing": "opponent_turn", "ops": grant + base}]


CARDS["OP15-070"] = {"abilities": warrior_aura("blockerless", "Shura")}
CARDS["OP15-071"] = {"abilities": warrior_aura("double_attack", "Ohm")}
CARDS["OP15-072"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_own_name_all": "Kotori;Satori", "ops": [
    don_minus(2), {"op": "rest_character", "target_kind": "self", "as_cost": True}, debuff_opp(3000)]}]}
CARDS["OP15-073"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_eq": 1, "name_contains": "Heavenly Warriors",
     "trait_contains": "Vassals", "name_or_trait": True, "from_zone": "hand"}]}]}
CARDS["OP15-074"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(1), {"op": "draw", "count": 1, "require_leader_name": "Enel"},
        {"op": "grant_cost", "amount": 2, "count": 1, "optional": True, "target_kind": "own_character", "duration": "until_opp_turn_end"}]},
    {"timing": "counter_event", "ops": [ENEL_BUFF]},
]}
CARDS["OP15-075"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(1), buff_battle(1000, duration="turn", require_leader_name="Enel"), ko_opp(power_lte=3000)]},
    {"timing": "counter_event", "ops": [ENEL_BUFF]},
]}
CARDS["OP15-076"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(1), {"op": "draw", "count": 1, "require_leader_name": "Enel"}, debuff_opp(1000)]},
    {"timing": "counter_event", "ops": [ENEL_BUFF]},
]}
CARDS["OP15-077"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), {"op": "draw", "count": 1},
    {"op": "skip_untap", "count": 1, "target_kind": "opponent_character_rested", "power_lte": 6000, "optional": True}]}]}
CARDS["OP15-078"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(2), {"op": "draw", "count": 1}, rest_opp_char(target_kind="opponent_character", power_lte=5000)]},
    {"timing": "counter_event", "ops": [buff_battle(1000), {"op": "draw", "count": 1, "require_don_field_lte": 6}]},
]}

# ---------------------------------------------------------------- black 079-097
TBP = "Thriller Bark Pirates"
SHC = "Straw Hat Crew"


def mill(n, **kw):
    return {"op": "trash_deck_top", "count": n, **kw}


def play_from_trash(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash", **kw}


def add_trash(**kw):
    return {"op": "add_from_trash", "count": 1, "optional": True, **kw}


CARDS["OP15-079"] = {"abilities": [
    {"timing": "on_ko", "ops": [add_trash(trait_contains=TBP)]},
    {"timing": "trigger", "ops": [add_trash(trait_contains=TBP)]},
], "notes": "Q&A: the [On K.O.] can add this card itself; via [Trigger] it is not in the trash yet."}
CARDS["OP15-080"] = {"abilities": [
    *both_turns(require_own_char_power_gte=10000, require_own_name_contains="Gecko Moria", require_no_other_name="Oars",
                ops=[{"op": "buff_self", "amount": 7000}]),
    {"timing": "on_ko", "optional": True, "require_trash_gte": 3, "ops": [
        {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "as_cost": True}, self_replay_from_trash()]},
], "notes": "Engine picks the 3 oldest trash cards for the cost (no manual pick). Q&A: if this card is among them it cannot be played."}
CARDS["OP15-081"] = {"abilities": [{"timing": "on_play", "require_leader_trait": SHC, "ops": [mill(5)]}]}
CARDS["OP15-082"] = {"abilities": [
    {"timing": "on_play", "ops": [mill(3)]},
    {"timing": "on_ko", "ops": [add_trash(card_type="character", cost_lte=8)]},
]}
CARDS["OP15-083"] = {"abilities": [
    {"timing": "on_play", "ops": [mill(3)]},
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(),
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character", "require_trash_gte": 15}]},
], "notes": "Q&A: this Character counts toward the 15 once trashed as the cost."}
CARDS["OP15-084"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": TBP, "ops": [mill(5)]},
    {"timing": "on_ko", "require_hand_lte": 6, "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP15-085"] = {"abilities": [
    {"timing": "on_play", "ops": [mill(3)]},
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(), add_trash(card_type="character", trait_contains=SHC, exclude_name="Tony Tony.Chopper", require_leader_trait=SHC)]},
]}
CARDS["OP15-086"] = {"abilities": [{"timing": "on_play", "require_leader_trait": SHC, "ops": [
    play_from_trash(trait_contains=SHC, cost_lte=7),
    {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "duration": "turn", "optional": False, "effect_played_only": True}]}]}
CARDS["OP15-087"] = {"abilities": [
    *both_turns(require_trash_gte=10, ops=[{"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "on_play", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]},
]}
CARDS["OP15-088"] = {"abilities": [
    *both_turns(ops=[{"op": "grant_cost", "amount": 6, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "optional": True, "ops": [mill(3, as_cost=True), play_from_trash(trait_contains=SHC, cost_lte=2)]},
], "notes": "Q&A: a card trashed by the cost can be the one played."}
CARDS["OP15-089"] = {}
CARDS["OP15-090"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "cost": "trash_hand", "count": 1, "base_power_lte": 7000,
     "optional": True}]),
    "notes": "Q&A: protects this Character too; one payment saves every Character removed at the same time."}
CARDS["OP15-091"] = {"abilities": [{"timing": "on_play", "ops": [add_trash(owner="opponent", destination="deck_bottom")]}]}
CARDS["OP15-092"] = {"abilities": [
    *both_turns(require_trash_gte=10, ops=[
        {"op": "set_base_power", "target_kind": "self", "amount": 9000, "optional": False},
        {"op": "grant_cost", "amount": 10, "target_kind": "self", "optional": False}]),
    {"timing": "opponent_turn", "require_trash_gte": 20, "ops": [{"op": "set_base_power", "target_kind": "leader", "amount": 7000, "optional": False}]},
    *both_turns(require_trash_gte=30, ops=[{"op": "buff_self", "amount": 1000}]),
]}
CARDS["OP15-093"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(),
    {"op": "grant_keyword", "keyword": "rush_character", "target_kind": "own_character", "name_contains": "Monkey.D.Luffy", "count": 1,
     "optional": True, "duration": "turn", "require_trash_gte": 15},
    {"op": "grant_attribute", "attribute": "Slash", "target_kind": "own_character", "same_target_as_prior": True, "duration": "turn",
     "optional": False}]}],
    "notes": "Q&A: this Character counts toward the 15 once trashed as the cost."}
CARDS["OP15-094"] = {"keywords": ["blocker"], "abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "cost": "trash_self", "trait_contains": SHC, "exclude_self": True,
     "optional": True}]),
    "notes": "Q&A: one trash saves every protected Character removed at the same time."}
CARDS["OP15-095"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(1), buff_battle(3000, duration="turn", trait_contains=SHC, require_trash_gte=15)]},
    {"timing": "counter_event", "require_trash_gte": 15, "ops": [buff_battle(4000)]},
], "notes": "Q&A: this Event counts as being in the trash while it resolves (14 + itself = 15)."}
CARDS["OP15-096"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(1), mill(5, require_leader_trait=SHC)]},
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
]}
CARDS["OP15-097"] = {"abilities": [
    {"timing": "on_play", "require_trash_gte": 10, "ops": [
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 5, "duration": "until_opp_turn_end"}]},
    {"timing": "trigger", "require_trash_gte": 10, "ops": [
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 5, "duration": "until_opp_turn_end"}]},
], "notes": "Q&A: from hand this Event counts itself (9 + itself); via [Trigger] it does not."}

# ---------------------------------------------------------------- yellow 098-119 (+ purple OP15-118)
SKY = "Sky Island"
SW = "Shandian Warrior"
LIFE_TOP_TO_HAND_COST = {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True}
ADD_LIFE = {"op": "add_life", "count": 1, "optional": True, "position": "top"}


def life_replace(**kw):
    return both_turns(ops=[{"op": "replace_leave", "target": "own_filtered", "cost": "life_to_hand", "life_position": "top", "optional": True, **kw}])


def reveal_life_buff():
    return {"op": "buff_self", "amount": 1000, "per_revealed_cost": True, "duration": "turn"}


CARDS["OP15-098"] = {"abilities": life_replace(trigger="opp_remove", trait_contains=SKY, base_power_gte=6000),
                     "notes": "「by your opponent」 covers battle too. Q&A: one Life card saves every Character removed at the same time."}
CARDS["OP15-099"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost("Supernovas"), {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"}]},
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "flip_life", "face": "down", "position": "top", "as_cost": True, "optional": True},
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}]},
], "notes": "Q&A: cannot pay with a top Life card that is already face-down, or with 0 Life."}
CARDS["OP15-100"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    LIFE_TOP_TO_HAND_COST, trash_self_cost(), ko_opp(cost_lte=6)]}],
    "notes": "Q&A: with 0 Life the cost cannot be paid, so nothing is K.O.'d."}
CARDS["OP15-101"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), search(5, SW, max_add=2, name_contains="Mont Blanc Noland", name_or_trait=True)]}]}
CARDS["OP15-102"] = {"abilities": [
    {"timing": "hand_cost", "require_own_char_power_gte": 7000, "require_chars_trait": SKY, "ops": [{"op": "hand_cost_reduce", "amount": -3}]},
    {"timing": "on_play", "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte_opp_life": True}]},
]}
CARDS["OP15-103"] = {"abilities": [{"timing": "trigger", "ops": [{"op": "draw", "count": 1}, self_replay_from_trash(require_life_lte=2)]}],
                     "notes": "Q&A: with 3 Life including this card it can be played (it has left the Life area)."}
CARDS["OP15-104"] = {"abilities": [
    {"timing": "on_play", "require_life_less_than_opponent": True, "ops": [
        {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["OP15-105"] = {"abilities": life_replace(trigger="opp_effect", base_power_lte=7000),
                     "notes": "Q&A: protects this Character too; one Life card saves every Character removed at the same time."}
CARDS["OP15-106"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "draw", "count": 1},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character_or_stage", "color": "yellow", "cost_lte": 2, "from_zone": "hand"}]}]}
CARDS["OP15-107"] = {}
CARDS["OP15-108"] = {"abilities": [{"timing": "on_play", "ops": [search(3, SKY)]}]}
CARDS["OP15-109"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    LIFE_TOP_TO_HAND_COST, dict(ADD_LIFE, require_leader_trait=SHC),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": SKY, "cost_lte": 5, "from_zone": "hand"}]}],
    "notes": "Q&A: with 0 Life the cost cannot be paid, so neither part happens."}
CARDS["OP15-110"] = {"abilities": [{"timing": "on_ko", "require_leader_trait": SW, "ops": [ADD_LIFE]}]}
CARDS["OP15-111"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "name_contains": "Kalgara", "count": 1, "optional": True,
     "duration": "turn"}]}]}
CARDS["OP15-112"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": SW, "cost_lte": 3, "from_zone": "hand"}]}]}
CARDS["OP15-113"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ADD_LIFE]}],
                     "notes": "Q&A: with an empty hand the cost cannot be paid."}
CARDS["OP15-114"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
        {"op": "buff", "amount": -2000, "target_kind": "opponent_character", "all": True, "optional": False, "duration": "turn"},
        {"op": "ko", "target_kind": "opponent_character", "all": True, "optional": False, "power_lte": 0}]},
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character", "trait_contains": SKY}]},
], "notes": "Q&A: cannot pay with a top Life card that is already face-up, or with 0 Life."}
CARDS["OP15-115"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(cost_lte=4), {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=4)]},
]}
CARDS["OP15-116"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": SHC, "ops": [
        {"op": "trash_life", "count": 1, "position": "top", "owner": "self", "optional": False}, ADD_LIFE,
        {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 4000, "target_kind": "leader", "duration": "battle", "optional": False}]},
], "notes": "Q&A: without a {Straw Hat Crew} Leader the whole [Main] does nothing; with one it works even at 0 Life / 0 hand."}
CARDS["OP15-117"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "draw", "count": 1},
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character", "trait_contains": SKY}]},
    {"timing": "trigger", "require_leader_trait": SKY, "ops": [{"op": "draw", "count": 2}]},
]}
CARDS["OP15-118"] = {"abilities": [
    *both_turns(require_don_field_lte=6, ops=[
        {"op": "cannot_be_removed", "target_kind": "self", "optional": False}, {"op": "buff_self", "amount": 2000}]),
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(1), search(5, reveal_adds=False), {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["OP15-119"] = {"abilities": [
    *both_turns(require_don_field_gte=6, ops=[{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "on_opp_event", "ops": [reveal_life_buff()]},
    {"timing": "your_turn", "on_opp_blocker": True, "ops": [reveal_life_buff()]},
], "notes": "Q&A: counts Events activated from hand or by an [On Play]; not [Trigger]s, nor a [Main] used through another card. 0 Life: nothing."}
