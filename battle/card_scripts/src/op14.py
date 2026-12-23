"""OP-14 card scripts. Build with: python scripts/build_card_scripts.py op14"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-14"
CARDS = {}

SN = "Supernovas"
HEART = "Heart Pirates"


def rest_any_own_card_cost(count=1):
    """「You may rest N of your cards:」(Leader, Character, Stage or DON!!)."""
    return {"op": "rest_character", "target_kind": "own_character", "count": count, "include_leader": True, "include_don": True,
            "include_stage": True, "as_cost": True, "optional": True}


def when_rested(**ab):
    """「[Your Turn] When this Character becomes rested」— attacking counts (Q&A)."""
    return {"timing": "your_turn", "trigger_on": "self_rested", **ab}


def power_5000(timing, ops):
    return {"timing": timing, "require_source_power_gte": 5000, "ops": ops}


# ---------------------------------------------------------------- red 001-019
CARDS["OP14-001"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "swap_base_power", "target_kind": "own_character", "trait_any": [SN, HEART], "duration": "turn", "optional": False}]}],
    "notes": "Q&A: own Characters only; the swap stays for the turn even if one of them leaves."}
CARDS["OP14-002"] = {"abilities": [power_5000("when_attacking", [{"op": "draw", "count": 1}, ko_opp(base_power_lte=3000)])]}
CARDS["OP14-003"] = {"abilities": both_turns(ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "opp_effect_base_power_lte": 5000, "optional": False}])}
CARDS["OP14-004"] = {"abilities": [{"timing": "your_turn", "require_source_power_gte": 5000, "ops": [
    {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]}]}
CARDS["OP14-005"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}]}]}
CARDS["OP14-006"] = {"abilities": [power_5000("when_attacking", [debuff_opp(2000)])]}
CARDS["OP14-007"] = {}
CARDS["OP14-008"] = {}
CARDS["OP14-009"] = {"keywords": ["rush"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    trash_hand_cost(count=2),
    {"op": "swap_base_power", "target_kind": "own_character", "with_leader": True, "duration": "battle", "optional": False}]}]}
CARDS["OP14-010"] = {"abilities": [{"timing": "on_ko", "ops": [
    search(5, SN, destination="play", card_type="character", power_lte=2000, exclude_name="Basil Hawkins", reveal_adds=False)]}]}
CARDS["OP14-011"] = {"abilities": both_turns(require_don_attached_gte=2, ops=[
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}])}
CARDS["OP14-012"] = {"abilities": [power_5000("when_attacking", [
    {"op": "attach_don", "count": 2, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}])]}
CARDS["OP14-013"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, SN, exclude_name="Monkey.D.Luffy")]},
    {"timing": "when_attacking", "ops": [debuff_opp(1000)]},
]}
CARDS["OP14-014"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_trait": SN, "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "red", "power_lte": 2000, "from_zone": "hand"}]}]}
CARDS["OP14-015"] = {"keywords": ["rush"], "abilities": [{"timing": "when_attacking", "ops": [debuff_opp(1000)]}]}
CARDS["OP14-016"] = {"abilities": [
    {"timing": "opponent_turn", "once": True, "ops": [
        {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "trait_contains": SN, "cost": "self_power_minus",
         "amount": -2000, "apply_to": "leader", "optional": True}]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [debuff_opp(2000)]},
]}
CARDS["OP14-017"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "swap_base_power", "target_kind": "opponent_character", "base_power_lte": 9000, "duration": "turn", "optional": False}]}]}
CARDS["OP14-018"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000, require_field_char_power_gte=8000)]},
    {"timing": "trigger", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "red", "power_lte": 2000, "from_zone": "hand"}]},
]}
CARDS["OP14-019"] = {"abilities": [
    {"timing": "on_play", "ops": [search(4, trait_any=[SN, "Straw Hat Crew"], card_type="character")]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}

# ---------------------------------------------------------------- green 020-039
CARDS["OP14-020"] = {"abilities": [
    *both_turns(require_opp_leader_attribute="Slash", ops=[{"op": "buff_self", "amount": 1000}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        rest_any_own_card_cost(), {"op": "active_don", "count": 3, "optional": True, "require_field_char_cost_gte": 5},
        {"op": "cannot_play_from_hand", "card_type": "character", "duration": "turn", "also_effects": True, "require_field_char_cost_gte": 5}]},
], "notes": "Like EB03-003 Q&A, the 「If」 covers the 「Then」 part too, so the ban needs a cost 5+ Character."}
CARDS["OP14-021"] = {"abilities": [when_rested(optional=True, ops=[
    {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True},
    {"op": "skip_untap", "count": 1, "target_kind": "opponent_character_rested", "include_stage": True, "optional": True}])]}
CARDS["OP14-022"] = {"abilities": [{"timing": "end_of_your_turn", "require_leader_trait": "FILM|Straw Hat Crew", "ops": [
    {"op": "active_don", "count": 2, "optional": True}]}]}
CARDS["OP14-023"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [{"op": "set_character_active", "target_kind": "self", "optional": False}]}]}
CARDS["OP14-024"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "active_don", "count": 3, "optional": True},
                                  {"op": "cannot_play_from_hand", "card_type": "character", "duration": "turn", "also_effects": True}]},
    {"timing": "on_ko", "ops": [{"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character_active",
                                 "include_leader": True, "include_don": True, "include_stage": True}]},
]}
CARDS["OP14-025"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Kuro", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "East Blue", "cost_lte": 6,
     "from_zone": "hand"}]}]}
CARDS["OP14-026"] = {"abilities": [{"timing": "opponent_turn", "require_source_rested": True, "ops": [{"op": "buff_self", "amount": 2000}]}]}
CARDS["OP14-027"] = {"abilities": [
    when_rested(ops=[{"op": "rest_opponent_character", "count": 1, "optional": True, "base_power_lte": 7000}]),
    {"timing": "opponent_turn", "require_source_rested": True, "ops": [
        {"op": "buff", "amount": -1000, "target_kind": "opponent_character", "all": True, "optional": False}]},
]}
CARDS["OP14-028"] = {"abilities": [when_rested(ops=[ko_opp(cost_lte=2, target_kind="opponent_character_rested")])]}
CARDS["OP14-029"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [
        {"op": "replace_leave", "trigger": "opp_effect", "target": "self", "cost": "rest_own", "rest_count": 1, "optional": True}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        rest_any_own_card_cost(2), {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]},
]}
CARDS["OP14-030"] = {}
CARDS["OP14-031"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    rest_opp_char(2, cost_lte=8),
    {"op": "active_don", "count": 5, "optional": True, "at_end_of_turn": True}]}]}
CARDS["OP14-032"] = {"abilities": [when_rested(ops=[{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 4}])]}
CARDS["OP14-033"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "deny_rest", "count": 2, "optional": True, "target_kind": "opponent_character", "cost_lte": 5, "duration": "until_opp_turn_end"}]},
    {"timing": "on_ko", "optional": True, "ops": [
        rest_any_own_card_cost(),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "green", "cost_lte": 5, "from_zone": "hand"}]},
]}
CARDS["OP14-034"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "buff", "amount": 1000, "target_kind": "own_character", "all": True, "optional": False,
                                     "trait_contains": "Straw Hat Crew", "color": "green", "base_cost_gte": 4}]},
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect_ko", "target": "own_filtered", "trait_contains": "Straw Hat Crew",
                                 "cost": "rest_other_character", "optional": True}]),
], "notes": "「rest 1 of your Characters」: any of your Characters, also the one about to be K.O.'d (Q1129)."}
CARDS["OP14-035"] = {"abilities": [when_rested(ops=[
    {"op": "skip_untap", "count": 1, "target_kind": "opponent_character_rested", "cost_lte": 4, "optional": True}])]}
CARDS["OP14-036"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [rest_any_own_card_cost(), buff_battle(4000)]},
    {"timing": "trigger", "optional": True, "ops": [
        rest_any_own_card_cost(), {"op": "rest_opponent_character", "count": 1, "optional": True, "base_power_lte": 7000}]},
]}
CARDS["OP14-037"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_any_own_card_cost(3), ko_opp(base_power_lte=7000, target_kind="opponent_character_rested")]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP14-038"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_any_own_card_cost(2), {"op": "draw", "count": 1},
        {"op": "rest_opponent_character", "count": 1, "optional": True, "base_power_lte": 7000}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP14-039"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Dracule Mihawk", "ops": [{"op": "draw", "count": 1}]},
    {"timing": "end_of_your_turn", "require_leader_name": "Dracule Mihawk", "ops": [{"op": "active_don", "count": 1, "optional": True}]},
]}

# ---------------------------------------------------------------- blue 040-059
FM = "Fish-Man|Merfolk"
CARDS["OP14-040"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_hand_cost(), {"op": "attach_don", "count": 2, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character",
                        "trait_contains": FM}]}]}
CARDS["OP14-041"] = {"abilities": [
    {"timing": "opponent_turn", "on_own_play_character": True, "ops": [{"op": "draw", "count": 1}]},
    *both_turns(once=True, require_don_attached_gte=1, on_own_char_ko=True, on_own_trait_ko="Amazon Lily|Kuja Pirates",
                require_victim_base_power_gte=5000, ops=[
                    {"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": True}]),
], "notes": "Q&A: draws once for each Character played during your opponent's turn."}
CARDS["OP14-042"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Fish-Man", "ops": [search(4, cost_gte=2)]}]}
CARDS["OP14-043"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": FM, "cost_lte": 3, "from_zone": "hand"}]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP14-044"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "reveal_deck_top", "trait_contains": "Whitebeard Pirates"},
    {"op": "draw", "count": 2, "if_revealed": True},
    {"op": "trash_hand", "count": 1, "owner": "self", "optional": False, "if_revealed": True}]}]}
CARDS["OP14-045"] = {"abilities": [
    {"timing": "your_turn", "require_hand_trashed_by_effect_this_turn": True, "ops": [
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
], "notes": "Q&A: also when your opponent's [Trigger] trashes a card from your hand."}
CARDS["OP14-046"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character",
                        "trait_contains": FM, "duration": "turn"}]}]}
CARDS["OP14-047"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "draw", "count": 1},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": FM, "cost_lte": 3, "from_zone": "hand"}]}]}
CARDS["OP14-048"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character"},
    {"op": "trash_hand", "count": 10, "all": True, "owner": "self", "optional": False}]}]}
CARDS["OP14-049"] = {"abilities": [
    {"timing": "your_turn", "require_hand_trashed_by_effect_this_turn": True, "ops": [
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]},
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(2), optional=True), {"op": "draw", "count": 2},
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 7}]},
]}
CARDS["OP14-050"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Fish-Man", "ops": [{"op": "draw", "count": 1}]}]}
CARDS["OP14-051"] = {"abilities": [{"timing": "on_ko", "require_don_attached_gte": 2, "ops": [{"op": "draw", "count": 1}]}]}
CARDS["OP14-052"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(count=3),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Impel Down", "cost_lte": 6, "from_zone": "hand"}]}]}
CARDS["OP14-053"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "require_hand_lte": 7, "ops": [
    {"op": "continuous_base_from_own_leader_printed"}]}]}
CARDS["OP14-054"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Fish-Man", "ops": [{"op": "draw", "count": 3}]},
    {"timing": "end_of_your_turn", "ops": [{"op": "trash_hand", "until_hand_size": 5, "owner": "self", "optional": False}]},
]}
CARDS["OP14-055"] = {}
CARDS["OP14-056"] = {"abilities": both_turns(negated_when_hand_trashed=True, ops=[{"op": "cannot_attack", "target_kind": "self"}]),
                     "notes": "Q&A: effects it gained from other cards are not negated."}
CARDS["OP14-057"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "buff", "amount": 1000, "target_kind": "own_leader_or_character", "all": True, "optional": False,
                                   "trait_contains": FM, "duration": "turn"}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}]},
]}
CARDS["OP14-058"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(3), optional=True),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Fish-Man", "cost_lte": 3, "from_zone": "hand"},
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "base_power_eq": 6000}]},
    {"timing": "counter_event", "ops": [{"op": "draw", "count": 1},
                                        {"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP14-059"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Jinbe", "require_hand_lte": 2, "ops": [{"op": "draw", "count": 2}]},
    {"timing": "trigger", "ops": [{"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 4}]},
]}

# ---------------------------------------------------------------- purple 060-078
DQ = "Donquixote Pirates"
CARDS["OP14-060"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    don_minus(1), {"op": "redirect_attack", "target_kind": "own_leader_or_character", "trait_contains": DQ, "include_leader": True}]}],
    "notes": "Q&A: only your own cards can be selected."}
CARDS["OP14-061"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "trait_contains": DQ,
                                 "cost": "return_don", "don_count": 1, "optional": True}]),
    {"timing": "when_attacking", "optional": True, "ops": [don_minus(1), debuff_opp(2000)]},
]}
CARDS["OP14-062"] = {"abilities": [{"timing": "on_ko", "optional": True, "ops": [
    don_minus(1),
    {"op": "choose_one", "optional": True, "options": [
        {"id": "ko", "label": "K.O. a Character with 6000 base power or less", "ops": [ko_opp(base_power_lte=6000)]},
        {"id": "rest", "label": "Rest a Character with 6000 base power or less", "ops": [
            {"op": "rest_opponent_character", "count": 1, "optional": True, "base_power_lte": 6000}]}]}]}]}
CARDS["OP14-063"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1)]},
    {"timing": "on_ko", "require_opp_don_field_gte": 6, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": DQ, "cost_lte": 5, "from_zone": "hand"}]},
]}
CARDS["OP14-064"] = {"abilities": [{"timing": "on_ko", "ops": [gain_don(1, rested=True), ko_opp(base_power_lte=0)]}]}
CARDS["OP14-065"] = {"abilities": [{"timing": "on_ko", "ops": [{"op": "return_don", "count": 1, "owner": "opponent", "optional": False}]}]}
CARDS["OP14-066"] = {}
CARDS["OP14-067"] = {"abilities": [{"timing": "on_ko", "ops": [gain_don(1, rested=True), search(5, DQ)]}]}
CARDS["OP14-068"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_opponent_turn": True, "require_leader_trait": DQ,
                                     "ops": [gain_don(1, rested=True)]}]}
CARDS["OP14-069"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(3),
    {"op": "choose_one", "optional": True, "options": [
        {"id": "ko", "label": "K.O. a cost 8 or less Character (Donquixote Pirates Leader)", "ops": [
            ko_opp(cost_lte=8, require_leader_trait=DQ)]},
        {"id": "lock", "label": "Up to 3 cost 7 or less Characters cannot be rested", "ops": [
            {"op": "deny_rest", "count": 3, "optional": True, "target_kind": "opponent_character", "cost_lte": 7, "duration": "until_opp_turn_end"}]}]}]}]}
CARDS["OP14-070"] = {"keywords": ["blocker"], "abilities": both_turns(trigger_on="rested_by_opp_char", optional=True, ops=[
    don_minus(1), {"op": "set_character_active", "target_kind": "self", "optional": False}]),
    "notes": "Q&A: resting it to block does not count (only your opponent's Character's effect)."}
CARDS["OP14-071"] = {"abilities": [{"timing": "end_of_your_turn", "require_leader_trait": DQ, "ops": [gain_don(1)]}]}
CARDS["OP14-072"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1)]},
    {"timing": "on_ko", "optional": True, "ops": [don_minus(1), {"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
]}
CARDS["OP14-073"] = {}
CARDS["OP14-074"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": DQ, "ops": [gain_don(1)]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False},
                                gain_don(2, rested=True)]},
]}
CARDS["OP14-075"] = {"abilities": [{"timing": "on_ko", "ops": [gain_don(1, rested=True), debuff_opp(2000)]}]}
CARDS["OP14-076"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [dict(rest_don_cost(2), optional=True), dict(gain_don(1, rested=True), require_leader_trait=DQ)]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP14-077"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(4000), dict(gain_don(1, rested=True), require_opp_char_power_gte=6000)]}]}
CARDS["OP14-078"] = {"abilities": [{"timing": "counter_event", "optional": True, "ops": [
    don_minus(1), buff_battle(2000, require_leader_trait=DQ),
    {"op": "buff", "amount": 2000, "target_kind": "own_leader_or_character", "same_target_as_prior": True, "duration": "turn",
     "optional": False, "require_leader_trait": DQ}]}]}

# ---------------------------------------------------------------- black 079-099
BW = "Baroque Works"
TB = "Thriller Bark Pirates"


def tb_from_trash_rested():
    return {"timing": "trigger", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": TB, "cost_lte": 4,
         "from_zone": "trash", "as_rested": True}]}


def ko_own_cost(trait):
    return {"op": "ko", "count": 1, "target_kind": "own_character", "trait_contains": trait, "as_cost": True, "optional": True}


CARDS["OP14-079"] = {"abilities": [
    *both_turns(ops=[{"op": "opp_chars_cannot_be_removed", "optional": False}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        ko_own_cost(BW),
        {"op": "reduce_cost", "amount": -10, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"},
        {"op": "trash_deck_top", "count": 2, "optional": True}]},
], "notes": "Q&A: your effects cannot K.O. your opponent's Characters even if you select them; the K.O.'d own Character's [On K.O.] still works."}
CARDS["OP14-080"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        ko_own_cost(TB), {"op": "buff", "amount": 1000, "target_kind": "own_leader_or_character", "all": True, "optional": False, "duration": "turn"}]},
    {"timing": "when_attacking", "optional": True, "ops": [trash_hand_cost(count=3), {"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
], "notes": "Q&A: Characters played after the effect do not get +1000."}
CARDS["OP14-081"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_deck_top", "count": 3}]},
    {"timing": "on_ko", "ops": [ko_opp(base_cost_lte=1)]},
], "notes": "No Character is printed with cost 0, so base cost 1 or less is base cost 1."}
CARDS["OP14-082"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "grant_cost", "amount": 4, "target_kind": "all_own", "trait_contains": TB, "all": True, "optional": False,
                                 "duration": "until_opp_turn_end"}]},
    {"timing": "trigger", "ops": [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": TB,
                                   "cost_lte": 2, "from_zone": "trash", "as_rested": True}]},
]}
CARDS["OP14-083"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), debuff_opp(3000, cost_eq=0)]}]}
CARDS["OP14-084"] = {"abilities": [{"timing": "on_play", "require_leader_trait": BW, "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": BW, "cost_lte": 4, "from_zone": "trash"},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": BW, "cost_eq": 1, "from_zone": "trash"}]}]}
CARDS["OP14-085"] = {"abilities": [{"timing": "on_ko", "ops": [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]}]}
CARDS["OP14-086"] = {"abilities": both_turns(require_trash_gte=7, ops=[
    {"op": "buff_self", "amount": 1000},
    {"op": "grant_cost", "amount": 2, "target_kind": "all_own", "trait_contains": BW, "all": True, "optional": False}])}
CARDS["OP14-087"] = {"abilities": [{"timing": "on_play", "require_leader_trait": BW, "ops": [
    search(4, BW, exclude_name="Miss.Valentine(Mikita)", trash_rest=True, order_bottom=False)]}]}
CARDS["OP14-088"] = {"abilities": [{"timing": "on_ko", "require_leader_trait": BW, "ops": [
    {"op": "draw", "count": 1}, {"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_stage", "cost_eq": 1}]}]}
CARDS["OP14-089"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]},
    tb_from_trash_rested(),
]}
CARDS["OP14-090"] = {"abilities": [
    *both_turns(require_field_char_cost_0_or_gte=8, ops=[
        {"op": "grant_keyword", "keyword": "rush_character", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "on_play", "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_eq": 0}]},
]}
CARDS["OP14-091"] = {"abilities": [{"timing": "on_ko", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": BW, "cost_lte": 5,
     "exclude_name": "Mr.2.Bon.Kurei(Bentham)", "from_zone": "hand_or_trash"}]}]}
CARDS["OP14-092"] = {"abilities": [{"timing": "opponent_turn", "once": True, "ops": [
    {"op": "replace_leave", "trigger": "ko", "target": "self", "cost": "trash_to_bottom", "trash_count": 3, "optional": True}]}]}
CARDS["OP14-093"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "trait_contains": BW, "cost_lte": 8}]}]}
CARDS["OP14-094"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_field_char_cost_0_or_gte": 8, "ops": [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]}]}
CARDS["OP14-095"] = {}
CARDS["OP14-096"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(2), optional=True),
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5, "duration": "turn"}]},
    {"timing": "counter_event", "require_trash_gte": 10, "ops": [buff_battle(4000)]},
]}
CARDS["OP14-097"] = {"abilities": [
    {"timing": t, "ops": [search(3, TB, exclude_name="Hurry Up and Make Me the Pirate King!", trash_rest=True, order_bottom=False)]}
    for t in ("on_play", "trigger")
]}
CARDS["OP14-098"] = {"abilities": [
    {"timing": "on_play", "require_field_char_cost_0_or_gte": 8, "ops": [
        {"op": "grant_cost", "amount": 3, "target_kind": "all_own", "trait_contains": BW, "all": True, "optional": False,
         "duration": "until_opp_turn_end"}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP14-099"] = {"abilities": [
    {"timing": t, "ops": [search(3, BW, exclude_name="Disappointed?", trash_rest=True, order_bottom=False)]}
    for t in ("on_play", "trigger")
]}

# ---------------------------------------------------------------- yellow 100-118
AK = "Amazon Lily|Kuja Pirates"


def kuja_self_trigger():
    return {"timing": "trigger", "require_leader_trait": "Kuja Pirates", "ops": [self_replay_from_trash()]}


CARDS["OP14-100"] = {"abilities": [{"timing": "on_ko", "ops": [search(3, TB)]}, tb_from_trash_rested()]}
CARDS["OP14-101"] = {}
CARDS["OP14-102"] = {"abilities": [tb_from_trash_rested()]}
CARDS["OP14-103"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
        {"op": "hand_to_life", "count": 1, "optional": True, "position": "top"}]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}
CARDS["OP14-104"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "choose_one", "optional": True, "options": [
        {"id": "play", "label": "Play a cost 4 or less Thriller Bark Pirates Character from your trash", "ops": [
            {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": TB, "cost_lte": 4, "from_zone": "trash"}]},
        {"id": "life", "label": "Add it to the top of your Life face-up", "ops": [
            {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "trait_contains": TB, "cost_lte": 4,
             "destination": "life", "face": "up"}]}]}]},
    {"timing": "trigger", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 4, "from_zone": "trash"}]},
]}
CARDS["OP14-105"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "reveal_hand", "count": 3, "trait_contains": AK, "as_cost": True, "optional": True, "owner": "self"},
        {"op": "attach_don", "count": 1, "each": True, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character"}]},
    kuja_self_trigger(),
], "notes": "Gives 1 rested DON!! to the Leader first, then each Character, while rested DON!! remain."}
CARDS["OP14-106"] = {"keywords": ["blocker"], "abilities": [{"timing": "trigger", "ops": [self_replay_from_trash()]}]}
CARDS["OP14-107"] = {"abilities": [
    {"timing": "on_play", "require_opp_life_lte": 3, "ops": [
        {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]},
    kuja_self_trigger(),
]}
CARDS["OP14-108"] = {"abilities": [
    {"timing": t, "require_leader_multicolor": True, "require_opp_life_lte": 3, "ops": [ko_opp(base_power_lte=7000)]}
    for t in ("on_play", "trigger")
]}
CARDS["OP14-109"] = {"keywords": ["blocker"], "abilities": [tb_from_trash_rested()]}
CARDS["OP14-110"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 4,
                                 "require_trigger": True, "exclude_name": "Dr. Hogback", "from_zone": "trash"}]},
    tb_from_trash_rested(),
]}
CARDS["OP14-111"] = {"abilities": [
    *[{"timing": t, "ops": [{"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6,
                             "duration": "until_opp_turn_end"}]} for t in ("on_play", "on_ko")],
    tb_from_trash_rested(),
]}
CARDS["OP14-112"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "add_life", "count": 1, "optional": True, "position": "top"},
        {"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": True}],
     "require_leader_trait": "The Seven Warlords of the Sea"},
    {"timing": "trigger", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": 6000, "require_trigger": True, "from_zone": "hand"}]},
], "notes": "Like EB03-003 Q&A, the Leader condition covers the 「Then」 part too."}
CARDS["OP14-113"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, AK), {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
    kuja_self_trigger(),
]}
CARDS["OP14-114"] = {"abilities": [
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character", "trait_contains": "Kuja Pirates"}]},
    kuja_self_trigger(),
]}
CARDS["OP14-115"] = {"abilities": [
    {"timing": "on_ko", "require_opponent_turn": True, "ops": [
        {"op": "add_life", "count": 1, "optional": True, "position": "top"},
        {"op": "deal_life_damage", "count": 1, "owner": "self", "optional": False}]},
    kuja_self_trigger(),
], "notes": "Q&A: you take the damage even if you add no Life. The damage moves your top Life card to your hand (its [Trigger] is not offered)."}
CARDS["OP14-116"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": AK, "cost_lte": 4, "from_zone": "hand"}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP14-117"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(3000, trait_contains=TB)]},
    tb_from_trash_rested(),
]}
CARDS["OP14-118"] = {"abilities": [
    {"timing": "counter_event", "require_life_lte": 2, "ops": [
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character_active", "duration": "turn"}]},
    {"timing": "trigger", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": 6000, "require_trigger": True, "from_zone": "hand"}]},
]}

# ---------------------------------------------------------------- 119-120
CARDS["OP14-119"] = {"abilities": [
    when_rested(ops=[{"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 9,
                      "duration": "until_opp_turn_end"}]),
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [trash_hand_cost(), buff_battle(2000)]},
]}
CARDS["OP14-120"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 9, "duration": "until_opp_turn_end"},
        {"op": "draw", "count": 1, "require_opp_char_cost_0_or_gte": 8}]},
    {"timing": "on_ko", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]},
]}
