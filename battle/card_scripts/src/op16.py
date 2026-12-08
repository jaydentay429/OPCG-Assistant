"""OP-16 card scripts. Build with: python scripts/build_card_scripts.py op16"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-16"
CARDS = {}

# ---------------------------------------------------------------- red 001-021
WB = "Whitebeard Pirates"
RHP = "Red-Haired Pirates"


def reveal_8000(n=1):
    """"You may reveal N Character cards with 8000 power from your hand" (exactly 8000, Q&A)."""
    return {"op": "reveal_hand", "count": n, "card_type": "character", "power_eq": 8000, "as_cost": True, "optional": True}


def trash_8000():
    return {"op": "trash_hand", "count": 1, "card_type": "character", "power_eq": 8000, "as_cost": True, "optional": True, "owner": "self"}


CARDS["OP16-001"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "count": 1, "optional": True, "duration": "turn",
     "name_or_trait": True, "name_contains": "Monkey.D.Luffy", "trait_contains": WB, "power_gte": 8000}]}]}
CARDS["OP16-002"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [reveal_8000(), {"op": "draw", "count": 1}]}]}
CARDS["OP16-003"] = {"abilities": [
    {"timing": "your_turn", "ops": [
        {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "leader", "duration": "permanent", "optional": False},
        {"op": "buff", "amount": 2000, "target_kind": "leader", "optional": False}]},
    {"timing": "on_play", "optional": True, "ops": [reveal_8000(2), debuff_opp(6000)]},
]}
CARDS["OP16-005"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "hand_cost", "require_own_char_power_gte": 8000, "require_chars_trait": WB, "ops": [{"op": "hand_cost_reduce", "amount": -3}]}]}
CARDS["OP16-006"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_don_cost(2), ko_opp(power_lte=4000)]}]}
CARDS["OP16-007"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [reveal_8000(), debuff_opp(1000)]}]}
CARDS["OP16-008"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash", "target_kind": "own_character", "base_power_eq": 10000, "as_cost": True, "optional": True},
    ko_opp(power_lte=8000)]}]}
CARDS["OP16-009"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_8000(),
    {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "until_opp_turn_end"},
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["OP16-010"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [reveal_8000(), ko_opp(base_power_lte=2000)]}]}
CARDS["OP16-011"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [reveal_8000(), {"op": "draw", "count": 1}]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [ko_opp(base_power_lte=2000), ko_opp(base_power_lte=2000)]},
]}
CARDS["OP16-012"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True,
    "require_leader_trait": RHP, "require_don_field_gte": 10, "ops": [
        rest_don_cost(1),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Shanks", "from_zone": "hand"}]}]}
CARDS["OP16-013"] = {"abilities": [{"timing": "on_ko", "ops": [ko_opp(base_power_lte=8000)]}]}
CARDS["OP16-014"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "cost": "ko_self"}]},
    {"timing": "on_ko", "optional": True, "ops": [trash_8000(), self_replay_from_trash()]},
]}
CARDS["OP16-015"] = {"abilities": [
    {"timing": "hand_cost", "require_leader_name_includes": "Ace", "require_don_field_gte": 6, "ops": [{"op": "hand_cost_reduce", "amount": -2}]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [
        trash_8000(),
        {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "duration": "turn", "optional": False},
        {"op": "set_base_power", "target_kind": "self", "amount": 7000, "duration": "turn", "optional": False}]},
]}
CARDS["OP16-017"] = {"keywords": ["blocker"], "abilities": both_turns(
    require_no_own_char_cost_gte=8, require_chars_trait=WB, ops=[{"op": "buff_self", "amount": -4000}])}
CARDS["OP16-018"] = {"abilities": [{"timing": "your_turn", "once": True, "ops": [
    {"op": "replace_leave", "trigger": "ko", "optional": True, "target": "own_filtered", "trait_contains": RHP,
     "cost": "trash_hand", "hand_card_type": "character", "hand_power_gte": 6000}]}]}
CARDS["OP16-019"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": WB, "power_eq": 8000, "from_zone": "hand"},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": WB, "power_eq": 8000, "from_zone": "hand"}]},
    {"timing": "trigger", "ops": [{"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "turn", "optional": False}]},
]}
CARDS["OP16-020"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_don_active_gte": 1, "ops": [rest_don_cost(1), reveal_8000(), {"op": "draw", "count": 1}]},
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
]}
CARDS["OP16-021"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": WB, "ops": [search(3)]},
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "attach_don", "count": 1, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character"}]},
]}

# ---------------------------------------------------------------- green 022-040
IMPEL = "Impel Down"


def play_cost2_from_hand():
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 2, "from_zone": "hand"}


CARDS["OP16-022"] = {"abilities": [{"timing": "activate_main", "once": True, "require_only_own_chars_trait": IMPEL, "ops": [
    {"op": "active_don", "count": 2}]}]}
CARDS["OP16-024"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "on_ko_by_opponent_effect": True, "ops": [rest_opp_char()]}],
                     "notes": "Not an [On K.O.]: only when K.O.'d by the opponent's effect, never in battle."}
CARDS["OP16-025"] = {"abilities": [{"timing": "when_attacking", "require_own_name_on_field": "Antlerkov", "ops": [play_cost2_from_hand()]}]}
CARDS["OP16-026"] = {"abilities": [{"timing": "on_play", "ops": [search(3, IMPEL), play_cost2_from_hand()]}]}
CARDS["OP16-027"] = {"abilities": don_x_buff(1, 2000)}
CARDS["OP16-029"] = {"abilities": [{"timing": "when_attacking", "require_own_name_on_field": "Bunkov", "ops": [play_cost2_from_hand()]}]}
CARDS["OP16-030"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "skip_untap", "target_kind": "opponent_character_rested", "count": 1, "optional": True}]},
    {"timing": "end_of_your_turn", "ops": [
        {"op": "set_character_active", "target_kind": "own_character", "all": True, "color": "green", "cost_lte": 5, "optional": False}]},
]}
CARDS["OP16-031"] = {"abilities": [{"timing": "on_ko", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Prisoner of Impel Down", "from_zone": "hand"}]}]}
CARDS["OP16-032"] = {"keywords": ["blockerless"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "exclude_name": "Monkey.D.Luffy", "duration": "until_opp_turn_end"}]}]}
CARDS["OP16-033"] = {"keywords": ["blockerless"], "abilities": [{"timing": "your_turn", "ops": [
    {"op": "replace_leave", "trigger": "ko", "optional": True, "target": "self", "cost": "rest_own", "rest_count": 2}]}]}
CARDS["OP16-034"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 1, "ops": [{"op": "buff_self", "amount": 1000, "per_distinct_own_char_names": 1}]},
    {"timing": "on_play", "ops": [search(3, IMPEL)]},
]}
CARDS["OP16-035"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character_active", "include_leader": True, "include_stage": True, "include_don": True},
    # "Then, you may trash 1 card from your hand. If you do, …": skipping the trash ends the effect.
    trash_hand_cost(),
    {"op": "attach_don", "count": 3, "from_rested": True, "optional": True, "target_kind": "leader"}]}]}
CARDS["OP16-036"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(cost_lte=4)]},
    {"timing": "when_attacking", "ops": [
        {"op": "set_base_power", "target_kind": "self", "amount_from": "opponent_leader_power", "duration": "turn", "optional": False}]},
]}
CARDS["OP16-037"] = {"abilities": [{"timing": "on_play", "require_leader_trait": IMPEL, "ops": [rest_opp_char(cost_lte=5)]}]}
CARDS["OP16-038"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_own_distinct_names_gte": 5, "require_chars_trait": IMPEL, "ops": [
        rest_don_cost(6),
        {"op": "set_character_active", "target_kind": "leader", "optional": False},
        {"op": "set_character_active", "target_kind": "own_character", "all": True, "optional": False}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP16-039"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "own_leader_or_character", "count": 1, "optional": True,
         "name_contains": "Monkey.D.Luffy", "duration": "turn"},
        rest_opp_char(cost_lte=3, require_leader_trait=IMPEL), rest_opp_char(cost_lte=3, require_leader_trait=IMPEL)]},
    {"timing": "trigger", "ops": [{"op": "rest_character", "target_kind": "opponent_leader", "target_iid": "leader", "optional": False}]},
]}
CARDS["OP16-040"] = {"abilities": [
    {"timing": "on_play", "require_own_name_all": "Monkey.D.Luffy;Mr.3(Galdino)", "ops": [
        {"op": "skip_untap", "target_kind": "opponent_character_rested", "count": 1, "optional": True, "cost_lte": 6}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
