"""PRB-02 (ONE PIECE CARD THE BEST vol.2) new cards. Build with: python scripts/build_card_scripts.py prb02

Reprints in PRB-02 keep their original card numbers and are scripted with their own sets.
"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "PRB-02"
CARDS = {}

SWW = "The Seven Warlords of the Sea"


def give_rested(n=1, tk="own_leader_or_character", **kw):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": tk, **kw}


# ---------------------------------------------------------------- red 001-003
CARDS["PRB02-001"] = {"abilities": [
    {"timing": "opponent_turn", "require_leader_trait": "Navy", "ops": [{"op": "buff_self", "amount": 1000}]},
    {"timing": "when_attacking", "ops": [ko_opp(base_power_lte=3000), {"op": "draw", "count": 1, "require_hand_lte": 6}]},
], "notes": "「Then, if you have 6 or less cards in your hand」is checked after the K.O."}
CARDS["PRB02-002"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "self",
                                 "cost": "self_power_minus", "amount": -2000}]),
    {"timing": "when_attacking", "ops": [debuff_opp(2000)]},
]}
CARDS["PRB02-003"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    {**trash_hand_cost(), "card_type": "character", "power_gte": 6000}, {"op": "draw", "count": 2}]}]}

# ---------------------------------------------------------------- green 004-006
CARDS["PRB02-004"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    {"op": "active_don", "count": 1, "optional": True}]}]}
CARDS["PRB02-005"] = {"abilities": [{"timing": "on_play", "require_your_turn": True, "require_leader_multicolor": True,
                                     "require_opp_don_field_lte": 7, "ops": [{"op": "opp_rest_don_at_main_start", "count": 1}]}],
                      "notes": "[Your Turn] [On Play]: played during your opponent's turn (e.g. by a [Trigger]) it does nothing."}
CARDS["PRB02-006"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "ops": [
    {"op": "replace_rest", "target": "self", "cost": "rest_other_character", "optional": True}]}],
    "notes": "Only a rest by your opponent's Character's effect can be replaced (engine replace_rest)."}

# ---------------------------------------------------------------- blue 007-009
CARDS["PRB02-007"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, SWW, exclude_name="Jinbe")]},
    {"timing": "when_attacking", "ops": [{"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1}]},
]}
CARDS["PRB02-008"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [{"op": "draw", "count": 2}]}]}
CARDS["PRB02-009"] = {"keywords": ["blocker"], "abilities": both_turns(trigger_on="rested_by_opp_effect", optional=True, ops=[
    trash_self_cost(), {"op": "draw", "count": 2}])}

# ---------------------------------------------------------------- purple 010-012
CARDS["PRB02-010"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_trait": "Big Mom Pirates",
                                     "require_opp_don_field_gte": 6, "ops": [
    don_minus(2), {"op": "draw", "count": 2},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Big Mom Pirates",
     "power_gte": 6000, "power_lte": 8000, "from_zone": "hand"}]}]}
CARDS["PRB02-011"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_multicolor": True, "ops": [
    gain_don(1, rested=True)]}]}
CARDS["PRB02-012"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, "Straw Hat Crew", exclude_name="Nami")]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}

# ---------------------------------------------------------------- black 013-015
CARDS["PRB02-013"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Thriller Bark Pirates", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 4, "from_zone": "trash", "as_rested": True},
    give_rested(1)]}]}
CARDS["PRB02-014"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "hand_cost", "require_trash_gte": 15, "ops": [{"op": "hand_cost_reduce", "amount": -3}]}]}
CARDS["PRB02-015"] = {"abilities": [
    *both_turns(require_leader_trait="Blackbeard Pirates", ops=[
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"},
        {"op": "grant_cost", "amount": 4, "target_kind": "self", "optional": False}]),
    {"timing": "on_ko", "require_leader_trait": "Blackbeard Pirates", "ops": [ko_opp(base_cost_lte=4)]},
]}

# ---------------------------------------------------------------- yellow 016-018
CARDS["PRB02-016"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
        {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}
CARDS["PRB02-017"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {**trash_hand_cost(), "require_trigger": True},
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "exclude_name": "Monkey.D.Luffy",
         "include_leader": True, "rested_only": True, "duration": "until_opp_turn_end"}]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=4)]},
], "notes": "Leader option only when the Leader is rested; Characters may be active or rested."}
CARDS["PRB02-018"] = {"abilities": [{"timing": "on_play", "require_life_face_up": True, "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Sabo|Portgas.D.Ace|Monkey.D.Luffy",
     "cost_eq": 2, "from_zone": "hand_or_trash"}]}]}
