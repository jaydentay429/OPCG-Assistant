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
