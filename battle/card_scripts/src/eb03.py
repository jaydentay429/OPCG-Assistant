"""EB-03 card scripts. Build with: python scripts/build_card_scripts.py eb03"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "EB-03"
CARDS = {}

ALA = "Alabasta"
TB = "Thriller Bark Pirates"
ADD_LIFE = {"op": "add_life", "count": 1, "optional": True, "position": "top"}
LEADER_3000 = {"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}


def play_vanilla(zone, power_lte=6000):
    """「play up to 1 Character card with 6000 power or less and no base effect」."""
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": power_lte, "require_no_effect": True,
            "from_zone": zone}


def trash_top_life_cost():
    return {"op": "trash_life", "count": 1, "position": "top", "owner": "self", "as_cost": True, "optional": True}


# ---------------------------------------------------------------- red 001-011
CARDS["EB03-001"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "ko", "target": "own_filtered", "base_cost_gte": 4, "cost": "trash_hand",
                                 "count": 1, "optional": True}]),
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "leader", "as_cost": True}, debuff_opp(2000),
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "count": 1, "optional": True, "duration": "turn",
         "require_no_when_attacking": True}]},
], "notes": "Q&A: a Character whose [When Attacking] is negated counts as having none."}
CARDS["EB03-002"] = {}
CARDS["EB03-003"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Uta", "ops": [
    {"op": "draw", "count": 2}, play_vanilla("hand")]}], "notes": "Q&A: without an [Uta] Leader nothing happens (the 「Then」 too)."}
CARDS["EB03-004"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "require_leader_multicolor": True,
                                                              "require_no_own_char_base_power_gte": 6000, "ops": [{"op": "buff_self", "amount": 4000}]}]}
CARDS["EB03-005"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Sugar", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Donquixote Pirates", "power_lte": 6000,
     "as_rested": True, "from_zone": "hand"}]}]}
CARDS["EB03-006"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "buff", "amount": -5000, "target_kind": "leader", "as_cost": True, "require_leader_active": True, "duration": "turn", "optional": True},
        {"op": "draw", "count": 1}]},
    {"timing": "activate_main", "once": True, "require_leader_trait": ALA, "ops": [debuff_opp(1000)]},
]}
CARDS["EB03-007"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [play_vanilla("hand")]}]}
CARDS["EB03-008"] = {"abilities": [
    *[{"timing": t, "ops": [{"op": "allow_attack_active", "count": 1, "optional": True, "target_kind": "own_leader_or_character",
                             "trait_contains": "SWORD"}]} for t in ("on_play", "when_attacking")],
    {"timing": "activate_main", "once": True, "ops": [debuff_opp(1000)]},
]}
CARDS["EB03-009"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "require_no_effect": True, "duration": "turn"}]}]}
CARDS["EB03-010"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    search(5, card_type="character", or_event=True, power_lte=1000)]}]}
CARDS["EB03-011"] = {"abilities": [
    {"timing": "counter_event", "require_leader_name": "Nefeltari Vivi", "ops": [buff_battle(4000)]},
    {"timing": "trigger", "ops": [debuff_opp(2000)]},
]}

# ---------------------------------------------------------------- green 012-020
CARDS["EB03-012"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "rest_character", "target_kind": "opponent_character", "count": 1, "optional": True, "include_don": True, "trait_any": ["Animal", "SMILE"], "cost_lte": 3}]}]}
CARDS["EB03-013"] = {"abilities": [{"timing": "activate_main", "once": True, "require_played_this_turn": True, "ops": [
    ko_opp(cost_lte=5, target_kind="opponent_character_rested"),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Zou", "from_zone": "hand"}]}],
    "notes": "Q&A: you may play [Zou] without K.O.ing anything."}
CARDS["EB03-014"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_leader_attribute": "Slash", "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "attach_don", "count": 2, "optional": True, "from_rested": True, "target_kind": "leader"}]}]}
CARDS["EB03-015"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character", "trait_contains": "Fish-Man|Merfolk"},
    {"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 2}]}]}
CARDS["EB03-016"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Kouzuki Oden", "ops": [{"op": "draw", "count": 1}]},
    {"timing": "activate_main", "optional": True, "require_leader_trait": "Land of Wano", "ops": [
        trash_self_cost(), {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "leader"}]},
]}
CARDS["EB03-017"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Supernovas", "ops": [
    {"op": "active_don", "count": 1, "optional": True},
    {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 8, "duration": "until_opp_turn_end"}]}],
    "notes": "Q&A: without a Supernovas Leader the lock does not happen either."}
CARDS["EB03-018"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [
        {"op": "cannot_be_ko", "target_kind": "self", "optional": False},
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]},
    {"timing": "end_of_your_turn", "optional": True, "ops": [
        dict(rest_don_cost(1), optional=True), trash_hand_cost(), {"op": "set_character_active", "target_kind": "self", "optional": False}]},
]}
CARDS["EB03-019"] = {"keywords": ["blocker"]}
CARDS["EB03-020"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "buff", "amount": 2000, "target_kind": "own_leader_or_character", "same_target_as_prior": True, "duration": "battle",
         "optional": False, "require_chars_trait_gte": 2, "require_chars_trait": "FILM"}]},
    {"timing": "trigger", "ops": [{"op": "set_character_active", "target_kind": "own_character", "count": 1, "optional": True}]},
], "notes": "Q&A: both +2000 go to the same card."}

# ---------------------------------------------------------------- blue 021-029
CARDS["EB03-021"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "base_power_lte": 4000},
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "base_cost_lte": 3}]}]}
CARDS["EB03-022"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 4}]}]}
CARDS["EB03-023"] = {"abilities": [{"timing": "on_play", "ops": [search(5, max_add=0, to_top_or_bottom=True, reveal_adds=False)]}],
                     "notes": "All 5 go to the top or all to the bottom, in any order (no Q&A on splitting them; not supported)."}
CARDS["EB03-024"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Alabasta|Straw Hat Crew", "cost_lte": 5,
     "from_zone": "hand"},
    {"op": "cannot_play_from_hand", "card_type": "character", "duration": "turn", "also_effects": True}]}]}
CARDS["EB03-025"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "base_power_eq": 6000}]}]}
CARDS["EB03-026"] = {"abilities": [
    {"timing": "on_play", "require_opp_hand_gte": 5, "ops": [{"op": "opponent_hand_to_bottom", "count": 1, "optional": False}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "return_to_bottom", "count": 1, "target_kind": "own_character", "as_cost": True, "optional": True},
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "leader"},
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_character"}]},
], "notes": "Q&A: it may place itself at the bottom."}
CARDS["EB03-027"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "base_power_eq": 7000}]}]}
CARDS["EB03-028"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), {"op": "draw", "count": 2, "require_hand_lte": 4}]},
]}
CARDS["EB03-029"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_leader_name": "Boa Hancock", "ops": [
        dict(rest_don_cost(4), optional=True),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Amazon Lily|Kuja Pirates", "cost_lte": 6,
         "from_zone": "hand"}]},
    {"timing": "counter_event", "ops": [buff_battle(3000, name_contains="Boa Hancock")]},
]}

# ---------------------------------------------------------------- purple 030-038
CARDS["EB03-030"] = {}
CARDS["EB03-031"] = {"abilities": [{"timing": "on_play", "require_your_turn": True, "optional": True, "require_leader_name": "Sanji", "ops": [
    don_minus(1), {"op": "activate_trash_event", "cost_lte": 7, "optional": True}]}],
    "notes": "Q&A: this does not count as activating an Event."}
CARDS["EB03-032"] = {"abilities": [{"timing": "on_play", "require_your_turn": True, "ops": [
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Charlotte Katakuri",
     "duration": "turn"}]}]}
CARDS["EB03-033"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_opponent_turn": True, "require_leader_trait": "Big Mom Pirates",
                                     "ops": [gain_don(1, rested=True)]}],
                     "notes": "Fires for any DON!! returned during your opponent's turn (in practice your own effects return them)."}
CARDS["EB03-034"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1}, {"op": "hand_to_deck", "count": 1, "position": "top", "optional": False}, gain_don(1)]},
    {"timing": "on_ko", "optional": True, "ops": [don_minus(1), ADD_LIFE]},
]}
CARDS["EB03-035"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    dict(gain_don(1, rested=True), require_don_field_deficit_gte=0)]}]}
CARDS["EB03-036"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), ko_opp(count=2, base_cost_lte=3)]}]}
CARDS["EB03-037"] = {"abilities": [{"timing": "on_play", "require_don_field_gte": 7, "ops": [
    {"op": "buff", "amount": 1000, "target_kind": "own_leader_or_character", "all": True, "optional": False, "trait_contains": "ODYSSEY",
     "duration": "until_opp_turn_end"}]}]}
CARDS["EB03-038"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_only_own_chars_trait": "GERMA", "require_chars_gte": 1, "ops": [
        dict(rest_don_cost(1), optional=True),
        dict(gain_don(2, rested=True), require_don_field_deficit_gte=0)]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
], "notes": "Q&A: with no Characters you add no DON!!."}

# ---------------------------------------------------------------- black 039-049
CARDS["EB03-039"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Animal Kingdom Pirates", "ops": [
    {"op": "draw", "count": 1}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}, play_vanilla("trash")]}]}
CARDS["EB03-040"] = {}
CARDS["EB03-041"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [{"op": "buff", "amount": 2000, "target_kind": "own_character", "all": True, "optional": False,
                                         "trait_contains": "SWORD", "cost_lte": 6}]},
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost("Navy"), {"op": "draw", "count": 2}]},
]}
CARDS["EB03-042"] = {"abilities": [
    *both_turns(require_leader_trait="Revolutionary Army", ops=[{"op": "grant_cost", "amount": 4, "target_kind": "self", "optional": False}]),
    {"timing": "on_ko", "require_opponent_turn": True, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 6, "trait_contains": "Revolutionary Army",
         "name_contains": "Nico Robin", "name_or_trait": True, "exclude_name": "Koala", "from_zone": "hand_or_trash"}]},
]}
CARDS["EB03-043"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "owner": "self", "trait_contains": "CP", "as_cost": True}, ko_opp(cost_lte=4)]}]}
CARDS["EB03-044"] = {"abilities": [
    *both_turns(require_leader_multicolor=True, ops=[{"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "on_play", "ops": [
        search(5, name_contains="Onigashima Island"),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "name_contains": "Onigashima Island", "from_zone": "hand"}]},
]}
CARDS["EB03-045"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": TB, "cost_lte": 2, "from_zone": "trash",
     "as_rested": True, "require_trash_gte": 10}]}]}
CARDS["EB03-046"] = {"abilities": [
    {"timing": "on_play", "require_field_char_cost_0_or_gte": 8, "ops": [{"op": "draw", "count": 1}]},
    {"timing": "on_ko", "ops": [{"op": "trash_deck_top", "count": 2}]},
]}
CARDS["EB03-047"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_deck_top", "count": 3}]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["EB03-048"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    search(5, "Dressrosa", card_type="stage"),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "trait_contains": "Dressrosa", "cost_eq": 1, "from_zone": "hand"}]}]}
CARDS["EB03-049"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_leader_name": "Perona", "ops": [
        dict(rest_don_cost(7), optional=True),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": TB, "cost_lte": 6, "from_zone": "hand_or_trash"},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": TB, "cost_lte": 4, "from_zone": "hand_or_trash"}]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
]}

# ---------------------------------------------------------------- yellow 050-060
CARDS["EB03-050"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "own_character", "trait_contains": "Sky Island", "count": 1, "optional": True,
     "duration": "turn"}]}]}
CARDS["EB03-051"] = {"abilities": [{"timing": "on_play", "require_life_face_up": True, "ops": [
    ko_opp(cost_lte=2), {"op": "flip_life", "all": True, "face": "down", "optional": False}]}],
    "notes": "Q&A: Life is turned face-down even when nothing is K.O.'d."}
CARDS["EB03-052"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_leader_name": "Shirahoshi", "ops": [
    trash_self_cost(), {"op": "add_life", "count": 1, "optional": False, "position": "top"},
    {"op": "buff", "amount": 1000, "target_kind": "own_character", "all": True, "optional": False, "trait_contains": "Neptunian", "duration": "turn"}]}]}
CARDS["EB03-053"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "leader"},
        {"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": True, "require_opp_life_gte": 3}]},
    {"timing": "on_ko", "optional": True, "ops": [
        {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": 6000, "from_zone": "hand"}]},
]}
CARDS["EB03-054"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_top_life_cost(), ADD_LIFE]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]},
]}
CARDS["EB03-055"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_top_life_cost(), dict(ADD_LIFE, count=2, require_leader_trait="Straw Hat Crew")]},
    {"timing": "on_ko", "require_opponent_turn": True, "optional": True, "ops": [{"op": "deal_life_damage", "count": 1, "owner": "opponent", "optional": True}]},
], "notes": "Q&A: the damage can win the game at 0 Life. The damaged Life card goes to hand (its [Trigger] is not offered)."}
CARDS["EB03-056"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True}, ko_opp(base_cost_lte=3)]}]}
CARDS["EB03-057"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Land of Wano", "ops": [
        {"op": "attach_don", "count": 3, "optional": True, "from_rested": True, "target_kind": "leader"}]},
    {"timing": "on_ko", "ops": [{"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": True}]},
]}
CARDS["EB03-058"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "require_life_lte": 2, "ops": [{"op": "draw", "count": 1}]},
    {"timing": "trigger", "require_leader_name": "Vegapunk", "ops": [self_replay_from_trash()]},
]}
CARDS["EB03-059"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Egghead", "require_life_gte": 2, "ops": [
        {"op": "hand_to_life", "count": 1, "optional": True, "face": "up", "position": "top", "card_type": "character", "require_trigger": True}]},
    {"timing": "trigger", "ops": [{"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6,
                                   "exclude_name": "Monkey.D.Luffy", "duration": "turn"}]},
]}
CARDS["EB03-060"] = {"abilities": [
    {"timing": t, "require_leader_name": "Nami", "ops": [search(4, cost_gte=2, cost_lte=8)]} for t in ("on_play", "trigger")
]}

# ---------------------------------------------------------------- 061-062
CARDS["EB03-061"] = {"abilities": [
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "active_don", "count": 1, "optional": True},
        {"op": "rest_character", "target_kind": "opponent_character", "count": 1, "optional": True, "include_don": True, "cost_lte": 4}]},
    {"timing": "end_of_your_turn", "optional": True, "ops": [
        dict(rest_don_cost(1), optional=True),
        {"op": "set_character_active", "target_kind": "own_character", "trait_contains": "FILM", "count": 1, "optional": True}]},
], "notes": "Q&A: the rest part works even when no DON!! was set active."}
CARDS["EB03-062"] = {"keywords": ["rush"], "abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_hand_cost(), trash_self_cost(), ADD_LIFE,
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Trafalgar Law", "cost_lte": 7, "from_zone": "hand"}]}]}
