"""EB-04 card scripts. Build with: python scripts/build_card_scripts.py eb04"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "EB-04"
CARDS = {}

LEADER_BASE_7000 = {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "optional": False}


def rest_any_own_card_cost():
    """「You may rest 1 of your cards:」(Leader, Character, Stage or DON!!)."""
    return {"op": "rest_character", "target_kind": "own_character", "include_leader": True, "include_don": True, "include_stage": True,
            "as_cost": True, "optional": True}


# ---------------------------------------------------------------- red 001-010
CARDS["EB04-001"] = {"abilities": [
    {"timing": "opponent_turn", "require_life_lte": 1, "ops": [{"op": "buff_self", "amount": 2000}]},
    {"timing": "activate_main", "once": True, "ops": [
        debuff_opp(1000), {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": True, "require_life_gte": 2}]},
]}
CARDS["EB04-002"] = {"abilities": [{"timing": "on_play", "ops": [
    search(4, trait_any=["Egghead", "Straw Hat Crew"], exclude_name="Jewelry Bonney")]}]}
CARDS["EB04-003"] = {"keywords": ["rush"], "abilities": [{"timing": "opponent_turn", "require_leader_trait": "Navy", "ops": [LEADER_BASE_7000]}]}
CARDS["EB04-004"] = {"abilities": [{"timing": "when_attacking", "ops": [dict(LEADER_BASE_7000, duration="until_opp_turn_end")]}]}
CARDS["EB04-005"] = {"abilities": [{"timing": "your_turn", "require_opp_chars_count_gte": 2, "require_opp_chars_base_power_gte": 5000, "ops": [
    {"op": "cannot_attack", "target_kind": "self"}]}]}
CARDS["EB04-006"] = {"abilities": [{"timing": "on_play", "ops": [search(7, name_contains="Lulucia Kingdom")]}]}
CARDS["EB04-007"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "buff", "amount": 2000, "target_kind": "leader", "duration": "until_opp_turn_end", "optional": False}]},
    {"timing": "activate_main", "once": True, "require_opp_char_power_gte": 8000, "ops": [
        {"op": "grant_keyword", "keyword": "rush_character", "target_kind": "self", "duration": "turn"}]},
]}
CARDS["EB04-008"] = {"abilities": [
    {"timing": "on_play", "require_life_lte": 2, "ops": [debuff_opp(3000)]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["EB04-009"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "attach_don", "count": 1, "from_active": True, "as_cost": True, "optional": True, "target_kind": "own_leader_or_character",
         "name_contains": "Silvers Rayleigh"},
        debuff_opp(2000)]},
    {"timing": "counter_event", "ops": [buff_battle(2000, tk="own_character", include_leader_if_name="Silvers Rayleigh")]},
]}
CARDS["EB04-010"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [
        {"op": "buff", "amount": 5000, "target_kind": "own_character", "all": True, "base_cost_eq": 1, "optional": False, "duration": "permanent"}]},
    {"timing": "on_play", "ops": [debuff_opp(0, set_to_zero=True)]},
]}

# ---------------------------------------------------------------- green 011-020
NEP = "Neptunian"
MINKS = "Minks"
FISH = "Fish-Man|Merfolk"
CARDS["EB04-011"] = {"keywords": ["rush_character"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "draw", "count": 1, "per_own_trait": NEP, "then_trash_equal": True}]}],
    "notes": "Q&A: counts this Character too (alone: draw 1, trash 1)."}
CARDS["EB04-012"] = {"abilities": [{"timing": "activate_main", "once": True, "require_played_this_turn": True, "require_leader_trait": "Land of Wano",
                                     "ops": [{"op": "set_character_active", "target_kind": "leader", "optional": False}]}]}
CARDS["EB04-013"] = {"abilities": [{"timing": "on_play", "require_leader_trait": MINKS, "ops": [
    {"op": "set_character_active", "count": 2, "optional": True, "target_kind": "own_character", "trait_contains": MINKS},
    {"op": "set_character_active", "target_kind": "leader", "optional": False}]}]}
CARDS["EB04-014"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "require_leader_trait": "Land of Wano", "ops": [
    {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "leader"}]}]}
CARDS["EB04-015"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [
    rest_any_own_card_cost(),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "green", "cost_lte": 6, "from_zone": "hand",
     "require_leader_trait": FISH}]}],
    "notes": "Q&A: cannot rest this Character itself for the cost."}
CARDS["EB04-016"] = {"abilities": [
    {"timing": "activate_main", "ops": [
        {"op": "active_don", "count": 1, "optional": True}, {"op": "cannot_active_don_by_character", "duration": "turn"}]},
    {"timing": "when_attacking", "require_chars_trait_gte": 3, "require_chars_trait": NEP, "ops": [
        {"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 8}]},
]}
CARDS["EB04-017"] = {"abilities": [
    {"timing": "your_turn", "require_chars_trait_gte": 3, "require_chars_trait": MINKS, "ops": [{"op": "static_reduce_opp_cost", "amount": -1}]},
    {"timing": "on_play", "require_leader_trait": MINKS, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": MINKS, "cost_lte": 5, "from_zone": "hand"}]},
]}
CARDS["EB04-018"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True}, ko_opp(target_kind="opponent_character_rested", power_lte=8000)]}],
    "notes": "Q&A: if played rested, the cost cannot be paid."}
CARDS["EB04-019"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_any_own_card_cost(),
        {"op": "reduce_cost", "amount": -3, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn",
         "require_leader_trait": MINKS}]},
    {"timing": "counter_event", "ops": [buff_battle(3000, trait_contains=MINKS)]},
]}
CARDS["EB04-020"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(3000, trait_contains="Fish-Man"),
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": "Fish-Man"}]},
    {"timing": "trigger", "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 4}]},
]}

# ---------------------------------------------------------------- blue 021-029
ALA = "Alabasta"
CARDS["EB04-021"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Nefeltari Vivi", "ops": [
        {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        trash_hand_cost(), {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}]},
]}
CARDS["EB04-022"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(count=2), {"op": "opponent_hand_to_bottom", "count": 2, "optional": False, "require_opp_hand_gte": 6}]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [trash_hand_cost(), debuff_opp(2000)]},
], "notes": "Q&A: the cost may be paid with 5 or fewer cards in the opponent's hand (then nothing happens)."}
CARDS["EB04-023"] = {"keywords": ["double_attack"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "buff", "amount": -5000, "target_kind": "leader", "as_cost": True, "require_leader_active": True, "duration": "turn", "optional": True},
    {"op": "draw", "count": 2}]}]}
CARDS["EB04-024"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True}, trash_hand_cost(),
    {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "own_character", "trait_contains": ALA, "count": 1, "optional": True,
     "duration": "turn"}]}]}
CARDS["EB04-025"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": ALA, "cost_lte": 8,
     "exclude_name": "Nefeltari Vivi", "from_zone": "hand"},
    {"op": "opponent_hand_to_bottom", "count": 1, "optional": False}]}]}
CARDS["EB04-026"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 1}]},
    {"timing": "when_attacking", "ops": [{"op": "draw", "count": 1}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["EB04-027"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
    {"timing": "trigger", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": 5000, "require_trigger": True, "from_zone": "hand"}]},
]}
CARDS["EB04-028"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(),
        {"op": "deny_attack", "count": 2, "optional": True, "target_kind": "opponent_character", "power_lte": 10000, "duration": "until_opp_turn_end",
         "require_leader_trait": "Navy"}]},
    {"timing": "trigger", "ops": [{"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 5}]},
]}
CARDS["EB04-029"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Sanji", "ops": [
        search(3, name_contains="Sanji", or_event=True, trash_rest=True, order_bottom=False)]},
    {"timing": "counter_event", "optional": True, "ops": [
        trash_hand_cost(), buff_battle(4000, name_contains="Sanji")]},
]}

# ---------------------------------------------------------------- purple 030-041
AKP = "Animal Kingdom Pirates"
FOXY = "Foxy Pirates"
KID = "Kid Pirates"


def don_back_instead_of_ko():
    return both_turns(ops=[{"op": "replace_leave", "trigger": "ko", "target": "self", "cost": "return_don", "don_count": 1, "optional": True}])


CARDS["EB04-030"] = {"abilities": [
    *don_back_instead_of_ko(),
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(2), *when({"require_leader_trait": AKP},
                            {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"},
                            {"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 7})]},
]}
CARDS["EB04-031"] = {"abilities": [
    *don_back_instead_of_ko(),
    {"timing": "activate_main", "once": True, "require_leader_trait": AKP, "require_no_other_name": "King", "ops": [
        gain_don(1), gain_don(1, rested=True)]},
]}
CARDS["EB04-032"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(AKP), {"op": "draw", "count": 2}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        dict(rest_don_cost(2), optional=True), dict(gain_don(1, rested=True), require_leader_trait=AKP)]},
]}
CARDS["EB04-033"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), ko_opp(base_power_lte=6000, require_chars_trait_gte=3, require_chars_trait=FOXY)]}]}
CARDS["EB04-034"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    trash_hand_cost(), buff_battle(2000, require_trash_events_gte=4)]}],
    "notes": "Q&A: an Event trashed for the cost counts toward the 4."}
CARDS["EB04-035"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True,
                                                              "require_leader_trait": KID, "ops": [gain_don(1, rested=True)]}]}
CARDS["EB04-036"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(1), {"op": "draw", "count": 2, "require_leader_trait": FOXY},
        {"op": "trash_hand", "count": 1, "owner": "self", "optional": False, "require_leader_trait": FOXY},
        {"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 9, "require_leader_trait": FOXY}]},
    {"timing": "activate_main", "once": True, "ops": [gain_don(1, rested=True)]},
]}
CARDS["EB04-037"] = {"abilities": [{"timing": "on_play", "require_leader_trait": FOXY, "ops": [search(5, FOXY)]}]}
CARDS["EB04-038"] = {"also_named": ["Trafalgar Law", "Donquixote Rosinante"], "keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": when(
    {"require_don_field_deficit_gte": 0}, {"op": "draw", "count": 1}, gain_don(1))}],
    "notes": "The DON!! comparison covers both parts."}
CARDS["EB04-039"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1)]},
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": KID, "cost_lte": 5, "from_zone": "hand"}]},
]}
CARDS["EB04-040"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(6), optional=True), buff_battle(3000, duration="turn", name_contains="Kaido"),
        {"op": "rest_opponent_character", "count": 1, "optional": True}]},
    {"timing": "counter_event", "optional": True, "ops": [don_minus(1), {"op": "buff", "amount": 4000, "target_kind": "leader", "duration": "battle", "optional": False}]},
], "notes": "Q&A: usable with no [Kaido] (the rest still happens)."}
CARDS["EB04-041"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Sanji", "require_don_field_gte": 4, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Sanji", "power_lte": 6000,
         "from_zone": "hand_or_trash"}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}

# ---------------------------------------------------------------- black 042-050
CARDS["EB04-042"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_deck_top", "count": 3, "as_cost": True},
    {"op": "reduce_cost", "amount": -1, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}
CARDS["EB04-043"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect_ko", "target": "own_filtered", "cost": "trash_to_bottom",
                                 "trash_count": 3, "color": "black", "base_cost_lte": 5, "optional": True}]),
    {"timing": "on_play", "ops": [{"op": "trash_deck_top", "count": 2}]},
]}
CARDS["EB04-044"] = {"abilities": [
    *both_turns(once=True, require_leader_trait="Navy", ops=[
        {"op": "replace_leave", "trigger": "leave", "target": "self", "cost": "trash_hand", "count": 1, "optional": True}]),
    {"timing": "your_turn", "once": True, "on_opp_ko": True, "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["EB04-045"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_field_chars_cost_gte": 8,
                                     "require_field_chars_cost_count_gte": 2, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    buff_battle(1000, duration="turn", trait_contains="Revolutionary Army")]}]}
CARDS["EB04-046"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "ops": [
    {"op": "grant_cost", "amount": 2, "target_kind": "all_own", "trait_contains": "Navy", "all": True, "optional": False}]}]}
CARDS["EB04-047"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "SWORD", "cost_lte": 3,
     "exclude_name": "Helmeppo", "from_zone": "hand_or_trash"}]}]}
CARDS["EB04-048"] = {"abilities": [
    *both_turns(require_leader_trait="CP", ops=[
        {"op": "buff_self", "amount": 1000, "per_trash_cards": 5},
        {"op": "grant_cost", "amount": 2, "target_kind": "self", "per_trash_cards": 5, "optional": False}]),
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "trash", "target_kind": "own_character", "as_cost": True, "optional": True}, {"op": "draw", "count": 1}]},
]}
CARDS["EB04-049"] = {"abilities": [
    {"timing": t, "optional": True, "ops": [{"op": "trash_deck_top", "count": 2, "as_cost": True}, ko_opp(base_cost_lte=5)]}
    for t in ("on_play", "trigger")
]}
CARDS["EB04-050"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "allow_attack_active", "count": 1, "optional": True, "target_kind": "own_leader_or_character",
                                   "trait_contains": "SWORD"}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}

# ---------------------------------------------------------------- yellow 051-061
ADD_LIFE = {"op": "add_life", "count": 1, "optional": True, "position": "top"}
CARDS["EB04-051"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "cannot_attack", "target_kind": "self", "unless_field_char_base_power_gte": 12000}]},
    {"timing": "trigger", "ops": [
        {"op": "buff", "amount": -3000, "target_kind": "opponent_character", "all": True, "optional": False, "duration": "turn"},
        self_replay_from_trash(require_life_lte=0)]},
]}
CARDS["EB04-052"] = {"abilities": [
    {"timing": "when_attacking", "ops": [{"op": "set_base_power_from_opponent_leader"}]},
    {"timing": "on_ko", "require_life_lte": 2, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "yellow", "power_lte": 6000, "from_zone": "hand"}]},
]}
CARDS["EB04-053"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "require_life_lte": 2, "ops": [{"op": "draw", "count": 1}]}]}
CARDS["EB04-054"] = {"abilities": [
    {"timing": "on_play", "require_life_lte": 2, "ops": [ADD_LIFE]},
    {"timing": "on_ko", "ops": [{"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": True}]},
]}
CARDS["EB04-055"] = {"abilities": [
    {"timing": "on_ko", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Revolutionary Army", "cost_lte": 4,
         "from_zone": "hand"}]},
    {"timing": "trigger", "require_leader_trait": "Revolutionary Army", "require_total_life_lte": 5, "ops": [self_replay_from_trash()]},
]}
CARDS["EB04-056"] = {"abilities": both_turns(require_life_lte=0, require_own_name_on_field="Jewelry Bonney", ops=[
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}])}
CARDS["EB04-057"] = {"abilities": [
    *both_turns(require_life_lte=2, ops=[
        {"op": "cannot_be_removed", "target_kind": "own_character", "all": True, "trait_any": ["Scientist"], "color": "yellow", "optional": False}]),
    *both_turns(require_don_attached_gte=1, ops=[{"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]),
]}
CARDS["EB04-058"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_life_lte": 2, "ops": [ADD_LIFE]}]}
CARDS["EB04-059"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
        ko_opp(cost_lte=6, require_chars_deficit_gte=1), ko_opp(cost_lte=5, require_chars_deficit_gte=1)]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["EB04-060"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
        {"op": "hand_to_life", "count": 1, "optional": True, "face": "up", "position": "top", "card_type": "character", "trait_contains": "Egghead"},
        debuff_opp(1000)]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["EB04-061"] = {"abilities": [
    {"timing": "hand_cost", "require_life_lte": 1, "ops": [{"op": "hand_cost_reduce", "amount": -1}]},
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(), {"op": "buff", "amount": 2000, "target_kind": "leader", "duration": "until_opp_turn_end", "optional": False},
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "until_opp_turn_end"}]},
]}
