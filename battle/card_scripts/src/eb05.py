"""EB-05 card scripts. Build with: python scripts/build_card_scripts.py eb05"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "EB-05"
CARDS = {}


def reveal_cost(n, **kw):
    """「You may reveal N … cards from your hand:」"""
    return {"op": "reveal_hand", "count": n, "as_cost": True, "optional": True, "owner": "self", **kw}


# ---------------------------------------------------------------- red 001-009 (+ EB05-061)
CARDS["EB05-001"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Supernovas", "ops": [
        {"op": "draw", "count": 2},
        {"op": "play_from_hand", "count": 2, "optional": True, "card_type": "character", "power_lte": 2000, "from_zone": "hand"}]},
    {"timing": "activate_main", "once": True, "ops": [
        debuff_opp(1000, tk="opponent_leader_or_character", duration="until_opp_turn_end", power_gte=6000)]},
]}
CARDS["EB05-002"] = {"abilities": [{"timing": "on_play", "ops": [
    search(5, "Navy", max_add=2, cost_gte=2), {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]}]}
CARDS["EB05-003"] = {}
CARDS["EB05-004"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [reveal_cost(2, card_type="event"), {"op": "draw", "count": 2}]},
    {"timing": "on_ko", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": 6000, "as_rested": True, "from_zone": "hand"}]},
]}
CARDS["EB05-005"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 2000, "count": 3, "optional": True, "target_kind": "own_character", "trait_contains": "Revolutionary Army",
         "require_trigger": True, "duration": "turn"}]},
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), debuff_opp(2000)]},
]}
CARDS["EB05-006"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True},
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": "plus", "label": "Up to 1 Character +3000 this turn",
         "ops": [{"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "any_character", "duration": "turn"}]},
        {"id": "minus", "label": "Up to 1 Character −4000 this turn",
         "ops": [{"op": "buff", "amount": -4000, "count": 1, "optional": True, "target_kind": "any_character", "duration": "turn"}]},
    ]}]}],
    "notes": "Q&A: either option may target your own or your opponent's Character."}
CARDS["EB05-007"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        reveal_cost(3, card_type="event", trait_contains="Punk Hazard", type_or_trait=True), {"op": "draw", "count": 1}]},
    {"timing": "end_of_your_turn", "ops": [{"op": "buff_self", "amount": 5000, "duration": "until_opp_turn_end"}]},
]}
CARDS["EB05-008"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "attach_don", "count": 1, "from_active": True, "target_kind": "leader", "as_cost": True, "optional": True},
        reveal_cost(2, card_type="event", color="red"),
        debuff_opp(7000, tk="opponent_character_rested")]},
    {"timing": "counter_event", "require_no_own_char_cost_gte": 5, "ops": [buff_battle(4000)]},
], "notes": "Q&A: the [Counter] works with no Characters."}
CARDS["EB05-009"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 1000, "target_kind": "own_character", "all": True, "optional": False, "base_power_lte": 4000,
         "duration": "until_opp_turn_end"}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["EB05-061"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_remove", "target": "own_filtered", "cost": "life_to_hand",
                                 "life_position": "top", "base_power_lte": 6000, "optional": True}]),
    {"timing": "on_play", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "red", "cost_lte": 2, "from_zone": "hand"}]},
], "notes": "「by your opponent」 covers battle too. Q&A: protects this Character too; needs 1+ Life."}

# ---------------------------------------------------------------- green 010-020
FISH = "Fish-Man|Merfolk"
CARDS["EB05-010"] = {"abilities": [
    *both_turns(once=True, on_own_char_ko=True, require_victim_attr="Wisdom", require_victim_without_keyword="blocker",
                ops=[{"op": "add_life", "count": 1, "optional": True, "position": "top"}]),
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "attribute": "Wisdom", "power_lte": 6000}]},
], "notes": "Q&A: a Character whose printed [Blocker] is negated counts; one given [Blocker] by OP07-103's [Trigger] does not."}
CARDS["EB05-011"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_name": "Shirahoshi", "ops": [
    {"op": "flip_life", "face": "down", "position": "top", "as_cost": True, "optional": True},
    {"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 5}]}],
    "notes": "Q&A: a top Life card already face-down cannot pay the cost."}
CARDS["EB05-012"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 6}]}]}
CARDS["EB05-013"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "require_leader_trait": FISH, "ops": [
    rest_don_cost(1), {"op": "buff", "amount": 2000, "target_kind": "leader", "duration": "battle", "optional": False}]}]}
CARDS["EB05-014"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, "Neptunian", max_add=2, name_contains="Megalo", name_or_trait=True, trash_rest=True, order_bottom=False)]},
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True},
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "trait_contains": "Neptunian", "power_lte": 6000, "count": 1,
         "optional": True, "duration": "turn"}]},
]}
CARDS["EB05-015"] = {}
CARDS["EB05-016"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 5, "attribute": "Wisdom", "from_zone": "hand"}]},
    {"timing": "trigger", "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte": 6}]},
]}
CARDS["EB05-017"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "require_leader_trait": FISH, "ops": [
    rest_don_cost(1), {"op": "trash", "target_kind": "self", "as_cost": True, "optional": False},
    {"op": "buff", "amount": 4000, "target_kind": "leader", "duration": "battle", "optional": False}]}]}
CARDS["EB05-018"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "skip_untap", "count": 1, "target_kind": "opponent_character_rested", "cost_lte": 6, "optional": True}]}]}
CARDS["EB05-019"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "own_character", "include_leader": True, "include_don": True, "include_stage": True, "as_cost": True,
         "optional": True},
        buff_battle(4000, trait_contains="Land of Wano")]},
    {"timing": "trigger", "require_opp_life_lte": 3, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Land of Wano", "power_lte": 6000,
         "from_zone": "hand"}]},
]}
CARDS["EB05-020"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_name": "Shirahoshi", "ops": [
    {"op": "rest_character", "target_kind": "leader", "as_cost": True}, {"op": "draw", "count": 2}]}],
    "notes": "Q&A: usable on your first turn."}

# ---------------------------------------------------------------- blue 021-030
CARDS["EB05-021"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "draw", "count": 2},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Cross Guild", "cost_lte": 8, "from_zone": "hand"},
        {"op": "cannot_play_from_hand", "card_type": "character", "duration": "turn", "also_effects": True}]},
    {"timing": "when_attacking", "ops": [
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]},
]}
CARDS["EB05-022"] = {"abilities": [{"timing": "on_ko", "ops": [{"op": "draw", "count": 2}]}]}
CARDS["EB05-023"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    dict(trash_hand_cost(count=2), card_type="event"), {"op": "draw", "count": 3}]}]}
CARDS["EB05-024"] = {"abilities": both_turns(require_leader_trait="Impel Down", ops=[
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"},
    {"op": "grant_cost", "amount": 2, "target_kind": "self", "optional": False}])}
CARDS["EB05-025"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, "Impel Down")]},
    {"timing": "trigger", "ops": [search(3, "Impel Down")]},
]}
CARDS["EB05-026"] = {}
CARDS["EB05-027"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "draw", "count": 3}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False},
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 2}]}]}
CARDS["EB05-028"] = {"abilities": [{"timing": "on_play", "require_opp_hand_gte": 9, "ops": [
    {"op": "trash_hand", "count": 4, "owner": "opponent", "optional": False}]}],
    "notes": "Q&A: the opponent chooses the 4 cards."}
CARDS["EB05-029"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(),
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6, "negate_this_turn": True}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["EB05-030"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Nami", "ops": [
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 5}]},
    {"timing": "counter_event", "ops": [{"op": "draw", "count": 1}, buff_battle(1000, duration="turn")]},
]}

# ---------------------------------------------------------------- purple 031-040
VIN = "The Vinsmoke Family"
CARDS["EB05-031"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), {"op": "trash_deck_top", "count": 10, "require_leader_trait": VIN}]},
    {"timing": "activate_main", "optional": True, "require_opp_char_base_power_gte": 8000, "ops": [
        trash_self_cost(), gain_don(4)]},
]}
CARDS["EB05-032"] = {}
CARDS["EB05-033"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Straw Hat Crew", "require_don_field_deficit_gte": 6, "ops": [
    {"op": "draw", "count": 3}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}, gain_don(4, rested=True)]}],
    "notes": "Q&A: the DON!! part also needs both conditions."}
CARDS["EB05-034"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(2), debuff_opp(4000, require_don_field_gte=7)]}],
    "notes": "Q&A: the 7 DON!! are counted after paying DON!! −2."}
CARDS["EB05-035"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), search(5, "SMILE", max_add=2),
    {"op": "play_from_hand", "count": 2, "optional": True, "card_type": "character", "trait_contains": "SMILE", "power_lte": 5000, "from_zone": "hand"}]}]}
CARDS["EB05-036"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Navy", "ops": [{"op": "draw", "count": 1}, gain_don(1, rested=True)]}]}
CARDS["EB05-037"] = {"abilities": [{"timing": "on_play", "ops": [search(3, "Animal Kingdom Pirates")]}]}
CARDS["EB05-038"] = {"abilities": [{"timing": "on_play", "ops": [buff_battle(3000, duration="turn", name_contains="Senor Pink")]}]}
CARDS["EB05-039"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), debuff_opp(4000, require_leader_trait=VIN)]},
    {"timing": "counter_event", "optional": True, "ops": [don_minus(1), {"op": "buff", "amount": 4000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["EB05-040"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(don_minus(1), active_only=True), {"op": "draw", "count": 3, "require_leader_trait": "Donquixote Pirates"},
        {"op": "trash_hand", "count": 1, "owner": "self", "optional": False, "require_leader_trait": "Donquixote Pirates"}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 2000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}

# ---------------------------------------------------------------- black 041-049
BW = "Baroque Works"
TBP = "Thriller Bark Pirates"
CARDS["EB05-041"] = {}
CARDS["EB05-042"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]}]}
CARDS["EB05-043"] = {"abilities": [{"timing": "on_ko", "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "ko", "label": "K.O. up to 1 opponent Character with cost 6 or less", "ops": [ko_opp(cost_lte=6)]},
    {"id": "rest", "label": "Rest up to 1 opponent Character with cost 6 or less", "ops": [
        {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6}]},
]}]}]}
CARDS["EB05-044"] = {"abilities": [{"timing": "on_play", "require_leader_trait": BW, "require_opp_char_cost_eq": 0, "ops": [
    {"op": "buff", "amount": -1000, "target_kind": "opponent_leader", "optional": False, "duration": "turn"}]}]}
CARDS["EB05-045"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "ko", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": BW}]},
    {"timing": "on_ko", "ops": [search(3, BW, trash_rest=True, order_bottom=False)]},
], "notes": "Q&A: may K.O. itself, or nothing."}
CARDS["EB05-046"] = {"abilities": [
    *both_turns(require_opp_char_base_power_gte=8000, ops=[
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}, {"op": "buff_self", "amount": 3000}]),
    {"timing": "on_opponent_attack", "optional": True, "ops": [
        trash_hand_cost(), {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "duration": "turn", "optional": False, "require_trash_gte": 10}]},
], "notes": "Q&A: the trashed card counts toward the 10."}
CARDS["EB05-047"] = {"abilities": [
    *both_turns(ops=[{"op": "grant_cost", "amount": 12, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(), {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 2, "from_zone": "trash"}]},
]}
CARDS["EB05-048"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(1), {"op": "ko", "count": 1, "target_kind": "own_character", "trait_contains": BW, "as_cost": True, "optional": False},
        {"op": "deny_blocker", "duration": "turn", "cost_eq": 0, "fixed_targets": True, "optional": False}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["EB05-049"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "ko", "count": 1, "target_kind": "own_character", "trait_contains": TBP, "as_cost": True, "optional": False},
        {"op": "reduce_cost", "amount": -3, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]},
    {"timing": "counter_event", "optional": True, "ops": [
        {"op": "ko", "count": 1, "target_kind": "own_character", "trait_contains": TBP, "as_cost": True, "optional": False}, buff_battle(4000)]},
]}

# ---------------------------------------------------------------- yellow 050-060
BMP = "Big Mom Pirates"
CARDS["EB05-050"] = {"abilities": [
    {"timing": "on_play", "ops": [search(4, attr_contains="Wisdom")]},
    {"timing": "trigger", "ops": [search(4, attr_contains="Wisdom")]},
]}
CARDS["EB05-051"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte_total_life": True}]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}
CARDS["EB05-052"] = {"abilities": [
    *both_turns(ops=[{"op": "replace_life_damage", "optional": True, "cost": "trash_self"}]),
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
], "notes": "Q&A: also stops the losing hit at 0 Life, both hits of [Double Attack], and effect damage."}
CARDS["EB05-053"] = {"abilities": [
    {"timing": "when_attacking", "once": True, "require_opp_hand_gte": 9, "ops": [
        {"op": "hand_to_life", "count": 1, "optional": True, "position": "top"}]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash(require_life_lte=2)]},
]}
CARDS["EB05-054"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "play_from_hand", "count": 2, "optional": True, "card_type": "character", "trait_contains": BMP, "power_eq": 4000, "from_zone": "hand"}]}]}
CARDS["EB05-055"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "require_leader_attribute": "Wisdom", "ops": [
        {"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash(require_life_lte=2)]},
]}
CARDS["EB05-056"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(trash_hand_cost(), require_trigger=True), {"op": "draw", "count": 2, "require_leader_name": "Nico Robin"}]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}
CARDS["EB05-057"] = {"abilities": [
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character", "attr_contains": "Special|Wisdom"}]},
    {"timing": "trigger", "require_life_lte": 2, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": 6000, "require_trigger": True, "from_zone": "hand"}]},
], "notes": "Q&A: a card with several attributes counts if one is <Special> or <Wisdom>."}
CARDS["EB05-058"] = {}
CARDS["EB05-059"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "draw", "count": 1},
        {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "trait_any": [BMP], "base_power_eq": 4000, "battle_only": True,
         "duration": "until_opp_turn_end", "optional": False}]},
    {"timing": "trigger", "ops": [
        {"op": "draw", "count": 1},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_eq": 4000, "require_trigger": True, "from_zone": "hand"}]},
], "notes": "Applies to Characters on the field when it resolves (Q&A: an OP17-107 played afterwards is not protected)."}
CARDS["EB05-060"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "trash", "target_kind": "own_character", "as_cost": True, "optional": True, "cost_gte": 5, "trait_contains": "Egghead"},
        {"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
    {"timing": "counter_event", "optional": True, "ops": [
        {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True}, buff_battle(4000)]},
]}
