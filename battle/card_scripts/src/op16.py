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


# ---- Blue 041–059 (Impel Down) ----
PRISONER = "Prisoner of Impel Down"


def play_prisoner_from_hand():
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": PRISONER, "from_zone": "hand"}


def bounce_own_cost2_cost():
    """「You may return 1 of your Characters with a cost of 2 or more to the owner's hand:」"""
    return {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character", "cost_gte": 2}


def draw_then_trash(n=2):
    return [{"op": "draw", "count": n}, {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"}]


CARDS["OP16-041"] = {"abilities": both_turns(
    once=True, require_don_attached_gte=1, on_own_trait_leave_or_ko=IMPEL, on_any_leave=True, ops=[play_prisoner_from_hand()]),
    "notes": "Fires on any way an own {Impel Down} Character leaves the field (K.O., bounce, bottom, trash)."}
CARDS["OP16-042"] = {"max_copies": 50}
CARDS["OP16-043"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [
    {"op": "rest_character", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_leader_or_stage",
     "trait_contains": "Dressrosa", "include_leader": True, "include_stage": True},
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5}]}]}
CARDS["OP16-044"] = {"keywords": ["blocker"]}
CARDS["OP16-045"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    bounce_own_cost2_cost(),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": IMPEL, "cost_lte": 2, "from_zone": "hand"}]}]}
CARDS["OP16-046"] = {}
CARDS["OP16-047"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_opp_hand_gte": 8, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "opponent_hand_to_bottom", "count": 2}]}],
    "notes": "Only offered while the opponent has 8+ cards in hand (resting without the effect does nothing)."}
CARDS["OP16-048"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": IMPEL, "ops": [{"op": "draw", "count": 1}, play_prisoner_from_hand()]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "own_leader_or_character", "count": 1, "optional": True,
         "name_contains": PRISONER, "duration": "turn"}]},
]}
CARDS["OP16-049"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True}, {"op": "draw", "count": 1}]}]}
CARDS["OP16-050"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    bounce_own_cost2_cost(), *draw_then_trash(2)]}]}
CARDS["OP16-051"] = {"abilities": [{"timing": "on_play", "require_hand_lte": 5, "ops": [{"op": "draw", "count": 2}]}]}
CARDS["OP16-052"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "attach_don", "count": 1, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character"}]}]}
CARDS["OP16-053"] = {"abilities": [{"timing": "when_attacking", "require_hand_lte": 6, "ops": [{"op": "draw", "count": 1}]}]}
CARDS["OP16-054"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 1, "require_hand_gte": 5, "ops": [{"op": "buff_self", "amount": 3000}]},
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP16-055"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1}]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
        {"op": "set_base_power", "target_kind": "self", "amount_from": "opponent_leader_power", "duration": "turn", "optional": False}]},
]}
CARDS["OP16-056"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), {"op": "draw", "count": 2},
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 9, "duration": "until_opp_turn_end"}]}]}
CARDS["OP16-057"] = {"abilities": [
    {"timing": "counter_event", "require_own_name_gte": 2, "require_own_name_contains": PRISONER,
     "require_own_name_include_leader": True, "ops": [buff_battle(4000)]},
    {"timing": "trigger", "ops": draw_then_trash(2)},
]}
CARDS["OP16-058"] = {"abilities": [
    {"timing": "on_play", "require_don_field_gte": 10, "ops": [
        {"op": "set_base_power", "all": True, "target_kind": "own_character", "name_contains": PRISONER, "include_leader": True,
         "amount": 7000, "duration": "turn", "optional": False}]},
    {"timing": "counter_event", "ops": [buff_battle(4000, name_contains="Buggy")]},
]}
CARDS["OP16-059"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(7),
        search(5, IMPEL, max_add=2, destination="play", card_type="character", power_lte=6000, reveal_adds=False)]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}


# ---- Purple 060–078 (Navy / DON!!) ----
NAVY = "Navy"


def draw_trash(draw=1, trash=1):
    return [{"op": "draw", "count": draw}, {"op": "trash_hand", "count": trash, "optional": False, "owner": "self"}]


CARDS["OP16-060"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_don", "count": 8, "as_cost": True, "owner": "self", "active_only": True},
    {"op": "play_from_hand", "count": 3, "optional": True, "card_type": "character", "trait_contains": "Admiral",
     "different_names": True, "from_zone": "hand"}]}],
    "notes": "Q&A: you may play 0–3 (different names)."}
CARDS["OP16-061"] = {}
CARDS["OP16-062"] = {}
CARDS["OP16-063"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(2, rested=True)]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        don_minus(1), {"op": "deny_blocker", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]},
]}
CARDS["OP16-064"] = {"abilities": [{"timing": "on_play", "ops": [search(5, NAVY, exclude_name="Koby")]}]}
CARDS["OP16-065"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), debuff_opp(6000, duration="until_opp_turn_end")]},
    {"timing": "activate_main", "once": True, "optional": True, "require_leader_trait": NAVY, "ops": [
        rest_don_cost(1), gain_don(2)]},
]}
CARDS["OP16-066"] = {"abilities": [{"timing": "on_play", "ops": [
    dict(gain_don(2, rested=True), require_leader_trait=NAVY), *draw_trash(2, 2)]}]}
CARDS["OP16-067"] = {"abilities": [{"timing": "on_play", "ops": [
    search(5, NAVY), {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"}]}]}
CARDS["OP16-068"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1)]},
    {"timing": "when_attacking", "require_leader_trait": "Donquixote Pirates", "ops": [{"op": "buff_self", "amount": 3000, "duration": "turn"}]},
]}
CARDS["OP16-069"] = {"abilities": [{"timing": t, "ops": [gain_don(1)]} for t in ("on_play", "when_attacking")]}
CARDS["OP16-070"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "require_leader_trait": NAVY, "ops": [
    rest_don_cost(2), gain_don(1, rested=True)]}]}
CARDS["OP16-071"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), gain_don(1, rested=True)]},
    {"timing": "on_ko", "ops": [gain_don(1, rested=True)]},
]}
CARDS["OP16-072"] = {"abilities": [{"timing": "on_play", "ops": [search(5, IMPEL)]}]}
CARDS["OP16-073"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1), gain_don(1, rested=True)]},
    {"timing": "end_of_your_turn", "optional": True, "ops": [
        don_minus(2),
        {"op": "set_character_active", "target_kind": "self", "optional": False},
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "until_opp_turn_end"}]},
]}
CARDS["OP16-074"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": IMPEL, "ops": [{"op": "return_don", "count": 1, "owner": "opponent"}]},
    {"timing": "on_ko", "ops": [{"op": "return_don", "count": 4, "owner": "opponent"}]},
], "notes": "Q&A: the opponent picks which of their DON!! to return."}
CARDS["OP16-075"] = {"abilities": [{"timing": "on_play", "require_leader_trait": NAVY, "ops": [gain_don(1), gain_don(1, rested=True)]}]}
CARDS["OP16-076"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(3),
        {"op": "buff", "amount": 2000, "count": 3, "optional": True, "target_kind": "own_character", "trait_contains": "Admiral", "duration": "turn"}]},
    {"timing": "counter_event", "require_chars_trait": "Admiral", "require_chars_trait_gte": 1, "ops": [buff_battle(4000)]},
]}
CARDS["OP16-077"] = {"abilities": [{"timing": "on_play", "ops": [
    search(5, NAVY, max_add=2), {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"}]}]}
CARDS["OP16-078"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, NAVY)]},
    {"timing": "activate_main", "optional": True, "ops": [
        don_minus(1), {"op": "rest_character", "target_kind": "self", "as_cost": True}, *draw_trash(1, 1)]},
]}


# ---- Black 079–101 (Land of Wano) ----
WANO = "Land of Wano"
MOMO = "Kouzuki Momonosuke"


def trash_hand_cost8_char():
    """「You may trash 1 Character card with a cost of 8 or more from your hand:」"""
    return dict(trash_hand_cost(), card_type="character", cost_gte=8)


def play_from_trash(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash", **kw}


CARDS["OP16-079"] = {"abilities": both_turns(
    on_own_play_character=True, require_played_from_trash=True, require_played_trait=WANO, ops=[
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "duration": "turn", "optional": False, "count": 1}])}
CARDS["OP16-080"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [{"op": "grant_cost", "amount": 1, "target_kind": "all_own", "all": True, "optional": False}]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
        dict(trash_hand_cost(), require_trigger=True),
        {"op": "redirect_attack", "target_kind": "own_leader_or_character", "trait_contains": "Blackbeard Pirates", "include_leader": True,
         "optional": True}]},
]}
CARDS["OP16-081"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_field_char_cost_gte": 8, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True}, debuff_opp(2000)]}],
    "notes": "Q&A: an opponent's cost 8+ Character also satisfies the condition."}
CARDS["OP16-082"] = {"abilities": [
    *both_turns(ops=[{"op": "grant_cost", "amount": 3, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "require_leader_trait": WANO, "ops": [search(5, WANO, trash_rest=True, order_bottom=False)]},
]}
CARDS["OP16-083"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost8_char(), {"op": "draw", "count": 2}]}]}
CARDS["OP16-084"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_source_cost_gte": 20, "require_don_field_gte": 9, "ops": [
    trash_self_cost(), play_from_trash(name_contains=MOMO, cost_eq=9)]}],
    "notes": "Q&A: cannot be used at all while this Character's cost is 19 or less."}
CARDS["OP16-085"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    play_from_trash(trait_contains=WANO, cost_lte=6, exclude_name=MOMO)]}]}
CARDS["OP16-086"] = {}
CARDS["OP16-087"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_trait": WANO, "ops": [
    trash_self_cost(), {"op": "draw", "count": 1},
    {"op": "grant_cost", "amount": 20, "target_kind": "own_character", "name_contains": MOMO, "optional": True, "count": 1}]}]}
CARDS["OP16-088"] = {"keywords": ["blocker"]}
CARDS["OP16-089"] = {"keywords": ["rush_character"], "abilities": [{"timing": "on_play", "ops": [
    *draw_trash(2, 2), {"op": "reduce_cost", "amount": -4, "count": 1, "optional": True, "target_kind": "opponent_character"}]}]}
CARDS["OP16-090"] = {"abilities": [{"timing": "on_play", "ops": [*draw_trash(2, 2), ko_opp(cost_lte=1)]}]}
CARDS["OP16-091"] = {"abilities": [{"timing": "on_play", "require_leader_trait": WANO, "ops": [
    search(4, WANO, exclude_name="Nami", trash_rest=True, order_bottom=False)]}]}
CARDS["OP16-092"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost8_char(), {"op": "draw", "count": 2}]}]}
CARDS["OP16-093"] = {"abilities": [{"timing": "on_play", "ops": [
    *draw_trash(2, 2), {"op": "attach_don", "count": 1, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character"}]}]}
CARDS["OP16-094"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False}]},
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "attach_don", "count": 1, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": WANO}]},
]}
CARDS["OP16-095"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "own_character", "count": 1, "optional": True, "trait_contains": WANO,
     "color": "black", "duration": "turn"}]}]}
CARDS["OP16-096"] = {"keywords": ["blockerless"], "abilities": [{"timing": "on_ko", "ops": [play_from_trash(name_contains="Yamato", cost_lte=6)]}]}
CARDS["OP16-097"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "trait_contains": WANO, "cost_lte": 6},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 2, "from_zone": "hand"}]}]}
CARDS["OP16-098"] = {"abilities": [
    {"timing": "on_play", "ops": draw_trash(1, 1)},
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), play_from_trash(name_contains="Yamato", color="black", cost_eq=8)]},
]}
CARDS["OP16-099"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(6), {"op": "trash_deck_top", "count": 5}, play_from_trash(trait_contains=WANO, cost_lte=6)]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP16-100"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_opp_char_koed_this_turn": True, "require_leader_name": "Yamato", "ops": [
        rest_don_cost(2), {"op": "set_character_active", "target_kind": "leader", "optional": False}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP16-101"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"},
        ko_opp(cost_lte=2, require_trash_gte=10)]},
    {"timing": "trigger", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "name_contains": "Yamato"}]},
]}


# ---- Yellow 102–119 (Blackbeard Pirates) + OP16-118 ----
BB = "Blackbeard Pirates"


def ko_and_trigger(ops, **gate):
    """「[On K.O.] …」plus「[Trigger] Activate this card's [On K.O.] effect.」"""
    return [{"timing": "on_ko", **gate, "ops": ops}, {"timing": "trigger", **gate, "ops": [dict(o) for o in ops]}]


def bb_search_or_luffy():
    return {"op": "search_deck", "top_n": 5, "max_add": 1, "order_bottom": True, "destination": "hand", "reveal_adds": True,
            "name_contains": "Monkey.D.Luffy", "trait_contains": "Whitebeard Pirates", "name_or_trait": True}


CARDS["OP16-102"] = {"abilities": ko_and_trigger([
    {"op": "draw", "count": 1},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "name_contains": "Fullalead", "from_zone": "hand_or_trash"}])}
CARDS["OP16-103"] = {"abilities": ko_and_trigger([
    {"op": "draw", "count": 1}, debuff_opp(3000, tk="opponent_leader_or_character")],
    require_opponent_turn=True, require_leader_trait=BB),
    "notes": "Q&A: a [Trigger] on your own turn does nothing (the [On K.O.] is [Opponent's Turn] only)."}
CARDS["OP16-104"] = {"abilities": [
    {"timing": "when_attacking", "ops": [{"op": "set_base_power_from_character", "target_kind": "opponent_character", "optional": True}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}, play_from_trash(trait_contains=BB, cost_eq=1)]},
]}
CARDS["OP16-105"] = {"abilities": [{"timing": "trigger", "require_life_lte": 1, "ops": [
    play_from_trash(name_contains=n, cost_lte=4) for n in ("Absalom", "Dr. Hogback", "Perona")]}]}
CARDS["OP16-106"] = {"abilities": ko_and_trigger([
    {"op": "draw", "count": 1},
    {"op": "set_base_power", "target_kind": "own_leader_or_character", "amount": 7000, "duration": "turn", "optional": True}],
    require_leader_trait=BB)}
CARDS["OP16-107"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": True}]},
    {"timing": "trigger", "optional": True, "require_hand_gte": 1, "ops": [trash_hand_cost(), self_replay_from_trash()]},
]}
CARDS["OP16-108"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(),
        {"op": "add_from_trash", "count": 1, "optional": True, "trait_contains": BB, "cost_lte": 6, "destination": "life", "face": "up", "position": "top"}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 2}]},
]}
CARDS["OP16-109"] = {"abilities": ko_and_trigger([{"op": "draw", "count": 1}, ko_opp(2, cost_lte=1)], require_leader_trait=BB)}
CARDS["OP16-110"] = {"abilities": ko_and_trigger([{"op": "draw", "count": 1}, rest_opp_char(cost_lte=6)])}
CARDS["OP16-111"] = {"keywords": ["blocker"], "abilities": [{"timing": "trigger", "require_life_lte": 2, "ops": [self_replay_from_trash()]}]}
CARDS["OP16-112"] = {}
CARDS["OP16-113"] = {"abilities": [
    *both_turns(require_life_lte=2, ops=[{"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "trigger", "require_leader_trait": "Kuja Pirates", "ops": [self_replay_from_trash()]},
]}
CARDS["OP16-114"] = {"abilities": ko_and_trigger([ko_opp(cost_lte=4)])}
CARDS["OP16-115"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": BB, "ops": [
        {"op": "add_from_trash", "count": 1, "optional": True, "require_trigger": True, "exclude_name": "Black Vortex"}]},
    {"timing": "trigger", "ops": [{"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character",
                                   "include_leader": True, "include_characters": True, "duration": "turn"}]},
]}
CARDS["OP16-116"] = {"abilities": [
    {"timing": "on_play", "require_don_field_gte": 10, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Marshall.D.Teach", "from_zone": "hand"},
        {"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": True}]},
    {"timing": "trigger", "ops": draw_trash(2, 1)},
], "notes": "Uncertain: whether the 「Then」 Life part also needs 10 DON!!; scripted as needing it."}
CARDS["OP16-117"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(trash_hand_cost(), require_trigger=True),
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 8, "duration": "turn"}]},
    {"timing": "trigger", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "trait_contains": BB}]},
]}
CARDS["OP16-118"] = {"abilities": [
    {"timing": "hand_cost", "ops": [{"op": "hand_counter", "amount": 2000, "power_eq": 8000, "card_type": "character", "all": True}]},
    {"timing": "on_play", "ops": [bb_search_or_luffy()]},
    {"timing": "on_ko", "ops": [bb_search_or_luffy()]},
]}
CARDS["OP16-119"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "search_deck", "top_n": 3, "max_add": 1, "order_bottom": True, "destination": "life", "reveal_adds": False}]},
    {"timing": "trigger", "ops": [
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "include_characters": True, "duration": "turn"},
        ko_opp(cost_lte=5)]},
]}
