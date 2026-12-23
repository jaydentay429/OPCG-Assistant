"""Promotion (P-) cards and PRB01-001. Build with: python scripts/build_card_scripts.py p"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "P / PRB01"
CARDS = {}

SHC = "Straw Hat Crew"
FILM = "FILM"
BW = "~Baroque Works"


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def trash_own_hand(n=1, **kw):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False, **kw}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def give_rested(n=1, tk="own_leader_or_character", **kw):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": tk, **kw}


def bounce(cost_lte, tk="any_character", **kw):
    return {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": tk, "cost_lte": cost_lte, **kw}


def bottom(tk="any_character", **kw):
    return {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": tk, **kw}


def active(n=1, **kw):
    return {"op": "active_don", "count": n, "optional": True, **kw}


def leader_buff(amount, duration="turn", **kw):
    return {"op": "buff", "amount": amount, "target_kind": "leader", "duration": duration, "optional": False, **kw}


def cost_down(amount, **kw):
    return {"op": "reduce_cost", "amount": -amount, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn", **kw}


def life_cost(position="top_or_bottom"):
    return {"op": "life_to_hand", "count": 1, "position": position, "owner": "self", "as_cost": True, "optional": True}


def rest_active(cost_lte, **kw):
    return {"op": "rest_character", "count": 1, "optional": True, "cost_lte": cost_lte, "target_kind": "opponent_character_active", **kw}


def look_top_or_bottom(n=3):
    return {"op": "look_deck", "count": n, "position": "top_or_bottom"}


def activate(timing="on_play"):
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": timing}]}


def play_self_trigger(**kw):
    return {"timing": "trigger", "ops": [self_replay_from_trash()], **kw}


def static_kw(kw, **gates):
    return both_turns(**gates, ops=[kw_self(kw)])


def battle_shield(**kw):
    return {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False, **kw}


CARDS["P-001"] = {"abilities": static_kw("rush", require_don_attached_gte=2)}
CARDS["P-002"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "hand_to_deck", "all": True, "shuffle": True, "then_draw_equal": True, "optional": False}]},
    activate(),
]}
CARDS["P-003"] = {"abilities": static_kw("double_attack", require_don_attached_gte=2)}
CARDS["P-004"] = {"abilities": static_kw("blocker", require_don_attached_gte=1)}
CARDS["P-005"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [don_minus(2), kw_self("banish", "turn")]}]}
CARDS["P-006"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 2, "ops": [{"op": "buff_self", "amount": 2000}]}]}
CARDS["P-007"] = {"abilities": both_turns(require_don_attached_gte=1, ops=[battle_shield(attacker_attribute="Strike")])}
CARDS["P-008"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_active(2, optional=False)]}],
    "notes": "Not 'up to': if there is a legal target it must be rested."}
CARDS["P-009"] = {"abilities": [{"timing": "on_play", "require_opp_hand_gte": 6, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top", "owner": "opponent", "hand_owner": "life_owner", "optional": False}]}],
    "notes": "The opponent's top Life card."}
CARDS["P-010"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [gain_don(1)]}]}
CARDS["P-011"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    rest_don_cost(1),
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "require_no_effect": True, "duration": "turn"}]}]}
CARDS["P-013"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_bottom", "target_kind": "self", "as_cost": True, "optional": True}, debuff_opp(3000)]}]}
CARDS["P-014"] = {"keywords": ["blocker"], "abilities": [play_self_trigger()]}
CARDS["P-017"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(2000)]}]}
CARDS["P-018"] = {"keywords": ["blocker"]}
CARDS["P-019"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [ko_opp(power_lte=3000)]}]}
CARDS["P-020"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]}]}
CARDS["P-024"] = {"abilities": [
    {"timing": "on_play", "ops": [leader_buff(1000, per_own_chars=1)]},
    {"timing": "trigger", "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
], "notes": "Counted when it resolves."}
CARDS["P-025"] = {"abilities": both_turns(require_don_attached_gte=1, ops=[battle_shield(attacker_lacks_attribute="Special")])}
CARDS["P-026"] = {"abilities": [{"timing": "when_attacking", "ops": [cost_down(3)]}]}
CARDS["P-027"] = {"also_named": ["Franky"], "abilities": [{"timing": "opponent_turn", "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "base_power_lte": 3000, "optional": False}]}]}
CARDS["P-028"] = {"keywords": ["double_attack"]}
CARDS["P-029"] = {"abilities": [{"timing": "end_of_your_turn", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True},
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": FILM,
     "exclude_name": "Bartolomeo"}]}]}
CARDS["P-030"] = {"abilities": [{"timing": "on_ko", "ops": [bottom(cost_lte=3)]}]}
CARDS["P-031"] = {"abilities": [{"timing": "on_play", "ops": [gain_don(1, rested=True)]}]}
CARDS["P-032"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [{"op": "static_reduce_opp_cost", "amount": -2}]}]}
CARDS["P-033"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_bottom", "target_kind": "self", "as_cost": True, "optional": True}, draw(1)]}]}
CARDS["P-034"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_life_lte": 2, "ops": [
    {"op": "buff_self", "amount": 2000}]}]}
CARDS["P-035"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    trash_hand_cost(), ko_opp(cost_eq=0)]}]}
CARDS["P-036"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    life_cost(), {"op": "buff_self", "amount": 1000, "duration": "turn"},
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "leader", "duration": "turn"}]}]}
CARDS["P-037"] = {"abilities": [{"timing": "when_attacking", "require_rested_own_chars_gte": 2, "ops": [
    {"op": "buff_self", "amount": 1000, "duration": "turn"}]}],
    "notes": "This Character, rested by its attack, counts."}
CARDS["P-038"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "leader", "as_cost": True}, ko_opp(cost_lte=1)]}]}
CARDS["P-039"] = {"keywords": ["banish"], "abilities": both_turns(require_don_attached_gte=2, require_life_lte=0, ops=[
    {"op": "buff_self", "amount": 2000}])}
CARDS["P-040"] = {"abilities": both_turns(require_opp_don_field_gte=10, ops=[
    battle_shield(), {"op": "cannot_be_ko", "target_kind": "self", "any_source": True, "optional": False}])}
CARDS["P-042"] = {"abilities": [{"timing": "trigger", "ops": [ko_opp(cost_lte=4)]}]}
CARDS["P-043"] = {"abilities": [{"timing": "on_play", "ops": [bounce(3)]}]}
CARDS["P-044"] = {"abilities": both_turns(require_don_attached_gte=1, require_hand_lte=4, ops=[{"op": "buff_self", "amount": 2000}])}
CARDS["P-045"] = {"keywords": ["banish"]}
CARDS["P-046"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "hand_to_deck", "all": True, "position": "bottom", "then_draw_equal": True, "optional": False}]}]}
CARDS["P-047"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_hand_lte": 3, "ops": [draw(1)]}]}
CARDS["P-048"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_life_gte": 4, "ops": [
    {"op": "opponent_hand_to_bottom", "count": 1}]}]}
CARDS["P-049"] = {"abilities": [{"timing": "on_play", "ops": [look_top_or_bottom(5)]}],
                  "notes": "All 5 go to the top or all to the bottom, in any order (OP01-073 Q&A)."}
CARDS["P-050"] = {"keywords": ["blocker"], "abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_hand_lte": 3, "ops": [
    {"op": "buff_self", "amount": 4000}]}]}
CARDS["P-051"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "trash_hand", "count": 20, "any_number": True, "optional": True, "as_cost": True, "owner": "self"},
    {"op": "buff_self", "amount": 1000, "duration": "battle", "per_last_trashed": True}]}]}
CARDS["P-052"] = {"abilities": both_turns(require_don_attached_gte=1, ops=[battle_shield(attacker_attribute="Slash")])}
CARDS["P-053"] = {"abilities": [{"timing": "on_play", "require_hand_lte": 3, "ops": [bounce(3, tk="opponent_character")]}]}
CARDS["P-054"] = {"abilities": both_turns(require_don_attached_gte=1, ops=[battle_shield(attacker_attribute="Strike")])}
CARDS["P-055"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(count=2),
    {"op": "return_to_bottom", "count": 1, "optional": False, "target_kind": "opponent_character", "chooser": "opponent"}]}],
    "notes": "The opponent chooses the Character, as in the OP06-051 Q&A."}
CARDS["P-056"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_don_cost(2), bounce(5)]}]}
CARDS["P-057"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "skip_untap", "count": 2, "optional": True, "target_kind": "opponent_character_rested", "cost_lte": 4,
                                   "require_leader_name": "Uta"}]},
    activate(),
]}
CARDS["P-058"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "set_character_active", "all": True, "target_kind": "own_character", "trait_contains": FILM,
                                   "optional": False, "at_end_of_turn": True, "require_leader_name": "Uta"}]},
    {"timing": "trigger", "ops": [{"op": "set_character_active", "all": True, "target_kind": "own_character", "trait_contains": FILM,
                                   "optional": False}]},
]}
CARDS["P-060"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "own_leader_or_character", "name_contains": "Uta", "as_cost": True, "optional": True},
    {"op": "rest_don", "count": 2, "owner": "opponent", "optional": True}]}]}
CARDS["P-062"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    rest_active(4), {"op": "buff_self", "amount": 1000, "duration": "turn"},
    {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}]}]}
CARDS["P-063"] = {"abilities": [{"timing": "on_play", "ops": [rest_active(1)]}]}
CARDS["P-065"] = {"abilities": [{"timing": "when_attacking", "require_opp_char_cost_eq": 0, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["P-066"] = {"abilities": [{"timing": "your_turn", "require_hand_lte": 5, "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": "Kuja Pirates", "optional": False}]}]}
CARDS["P-067"] = {"abilities": [{"timing": "opponent_turn", "while_rested": True, "ops": [{"op": "taunt"}]}],
                  "notes": "Any [Eustass\"Captain\"Kid] may be attacked (OP01-051 Q&A)."}
CARDS["P-068"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), look_top_or_bottom(5)]}]}
CARDS["P-069"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested(1)]}]}
CARDS["P-070"] = {"keywords": ["blocker"]}
CARDS["P-071"] = {"abilities": [{"timing": "on_ko", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "self_card": True}]}]}
CARDS["P-072"] = {"abilities": [{"timing": t, "ops": [rest_active(4)]} for t in ("on_play", "on_ko")]}
CARDS["P-073"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    life_cost(), {"op": "buff_self", "amount": 1000, "duration": "turn"}]}]}
CARDS["P-074"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_hand", "target_kind": "self", "as_cost": True, "optional": True}, look_top_or_bottom(5)]}]}
CARDS["P-075"] = {"abilities": [
    {"timing": "on_play", "ops": [give_rested(1)]},
    {"timing": "when_attacking", "require_own_char_cost_gte": 8, "ops": [draw(1), trash_own_hand(1)]},
]}
CARDS["P-076"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [trash_hand_cost("Navy"), cost_down(1)]}]}
CARDS["P-077"] = {"abilities": [{"timing": "on_don_returned", "once": True, "on_return_don_gte": 2, "ops": [
    gain_don(1, rested=True),
    {"op": "set_character_active", "target_kind": "own_stage", "color": "purple", "count": 1, "optional": True}]}]}
CARDS["P-078"] = {"abilities": both_turns(require_rested_own_chars_gte=2, require_rested_own_chars_trait="ODYSSEY", ops=[
    {"op": "buff_self", "amount": 1000}])}
CARDS["P-079"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "end_of_your_turn", "require_rested_own_chars_gte": 2, "require_rested_own_chars_trait": "ODYSSEY", "ops": [
        {"op": "set_character_active", "count": 1, "target_kind": "self", "optional": False}]}]}
CARDS["P-081"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_hand", "target_kind": "self", "as_cost": True, "optional": True},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", "trait_contains": "Cross Guild",
     "cost_eq": 5, "require_chars_trait": "Cross Guild", "require_chars_trait_gte": 3, "require_chars_color": "blue"}]}]}
CARDS["P-082"] = {"abilities": [{"timing": "on_play", "require_your_turn": True, "require_leader_trait": f"Cross Guild|{BW}", "ops": [
    bottom("opponent_character", power_lte=2000)]}]}
CARDS["P-083"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    {**trash_hand_cost(), "card_type": "character"}, debuff_opp(1000), draw(1)]}]}
CARDS["P-085"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Supernovas", "require_life_lte_opponent": True, "ops": [
    {"op": "place_on_life", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4, "owner": "card_owner",
     "position": "top_or_bottom", "face": "up"}]}]}
CARDS["P-086"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(3),
    {"op": "return_to_bottom", "count": 1, "target_kind": "own_character", "power_gte": 3000, "as_cost": True, "optional": True},
    play_hand(trait_contains="Heart Pirates", cost_lte=4)]}]}
CARDS["P-088"] = {"abilities": [play_self_trigger(require_leader_trait="Supernovas", require_total_life_lte=5)],
                  "notes": "The Life total does not include this card (OP09-108 Q&A)."}
CARDS["P-090"] = {"abilities": [{"timing": "on_ko", "require_opponent_turn": True, "optional": True, "ops": [
    don_minus(1), play_hand(trait_contains="Big Mom Pirates", cost_lte_opp_don_field=True, exclude_name="Charlotte Smoothie")]}]}
CARDS["P-091"] = {"abilities": [
    {"timing": "on_play", "ops": [play_hand(trait_contains="Neptunian|Fish-Man Island", cost_lte=5)]},
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "grant_keyword", "keyword": "rush_character", "count": 1, "optional": True, "target_kind": "own_character",
         "trait_contains": "Neptunian", "duration": "turn"}]},
]}
CARDS["P-092"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": -3000}]},
    {"timing": "when_attacking", "require_leader_trait": "Navy", "ops": [
        {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "optional": False, "duration": "until_opp_turn_end"}]},
]}
CARDS["P-093"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_don_field_deficit_gte": 0, "ops": [gain_don(1, rested=True)]}]}
CARDS["P-094"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=2)]}]}
CARDS["P-095"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    {**trash_hand_cost(), "card_type": "event"}, buff_battle(2000)]}]}
CARDS["P-097"] = {"abilities": [{"timing": t, "ops": [{"op": "deny_blocker", "duration": "turn", "optional": False}]}
                                for t in ("on_play", "when_attacking")]}
CARDS["P-098"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_own_char_cost_gte": 5,
                                                         "require_own_char_cost_count_lte": 4, "ops": [
    {"op": "return_to_bottom", "target_kind": "self", "optional": False}]}],
    "notes": "This Character counts toward the 5."}
CARDS["P-099"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    don_minus(10), {"op": "set_character_active", "target_kind": "self", "optional": False}]}]}
CARDS["P-100"] = {"abilities": [{"timing": "when_attacking", "ops": [
    {"op": "negate_effects", "all": True, "target_kind": "opponent_character", "include_leader": True, "optional": False, "duration": "turn"}]}]}
CARDS["P-101"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [give_rested(1, tk="leader")]}]}
CARDS["P-102"] = {"abilities": [{"timing": "on_play", "require_leader_trait": SHC, "ops": [active(2)]}]}
CARDS["P-103"] = {"abilities": [{"timing": "on_play", "ops": [
    draw(2), {"op": "hand_to_deck", "count": 2, "position": "top_or_bottom", "optional": False}, give_rested(1, tk="leader")]}]}
CARDS["P-104"] = {"abilities": both_turns(require_either_don_field_gte=10, ops=[
    {"op": "cannot_be_removed", "target_kind": "self", "optional": False}])}
CARDS["P-105"] = {"abilities": [
    *both_turns(require_leader_trait="Revolutionary Army", ops=[
        kw_self("blocker"), {"op": "grant_cost", "amount": 4, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "optional": True, "ops": [life_cost(), give_rested(1)]},
]}
CARDS["P-106"] = {"abilities": [
    {"timing": "end_of_your_turn", "optional": True, "ops": [
        {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": "Egghead"}]},
    {"timing": "trigger", "ops": [draw(1), ko_opp(cost_lte=2)]},
]}
CARDS["P-107"] = {"abilities": [{"timing": "on_play", "require_either_don_field_gte": 10, "ops": [leader_buff(2000, "until_opp_turn_end")]}]}
CARDS["P-108"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [active(2)]}]}
CARDS["P-109"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [look_top_or_bottom(3), give_rested(1)]}]}
CARDS["P-111"] = {"abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "trait_contains": SHC, "cost": "rest_don",
     "rest_count": 1}])}
CARDS["P-112"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Nami", "ops": [
    give_rested(1, tk="leader"), play_hand(cost_lte=2)]}],
    "notes": "No Q&A: the Leader condition is read as covering the 'Then' part too, as in the OP04 Machvise Q&A."}
CARDS["P-113"] = {"abilities": [
    {"timing": "opponent_turn", "require_don_attached_gte": 2, "ops": [kw_self("blocker"), {"op": "buff_self", "amount": 2000}]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3)]},
]}
CARDS["P-114"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "require_don_active_gte": 1, "ops": [
    {"op": "set_character_active", "target_kind": "self", "optional": False}]}]}
CARDS["P-115"] = {"abilities": [
    {"timing": "on_play", "ops": [give_rested(1)]},
    {"timing": "trigger", "ops": [play_hand(color="yellow", power_lte=5000, require_trigger=True)]},
]}
CARDS["P-116"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "require_trash_gte": 7, "ops": [draw(1), trash_own_hand(1)]}]}
CARDS["P-118"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Egghead", "ops": [
    play_hand(trait_contains="Egghead", trait_or_trigger=True, cost_lte=5)]}]}
CARDS["P-120"] = {"abilities": [{"timing": "hand_cost", "require_opp_life_left_this_turn": True, "ops": [
    {"op": "hand_cost_reduce", "amount": -2}]}]}
CARDS["P-121"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_deck_top", "count": 3}]},
    {"timing": "on_ko", "ops": [{"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False}]},
]}
CARDS["P-135"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [rest_active(5)]}]}
CARDS["P-136"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [give_rested(1, trait_contains=SHC)]}]}
CARDS["P-137"] = {"keywords": ["double_attack"], "abilities": [{"timing": "when_attacking", "ops": [give_rested(1)]}]}
CARDS["P-138"] = {"abilities": [{"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": 2000}]}]}
CARDS["P-139"] = {"abilities": [
    {"timing": "on_play", "ops": [give_rested(1)]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [draw(1)]},
]}
CARDS["P-140"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [give_rested(2)]}],
                  "notes": "Both DON!! cards go to the same card."}
CARDS["P-141"] = {"keywords": ["rush"], "abilities": [{"timing": "on_play", "ops": [debuff_opp(1000, tk="opponent_leader_or_character")]}]}
CARDS["P-142"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "ko", "optional": True, "target": "own_filtered", "trait_contains": SHC, "base_power_lte": 8000,
     "cost": "trash_self"}])}
CARDS["P-143"] = {"abilities": [{"timing": "on_play", "require_field_char_cost_eq": 0, "ops": [kw_self("rush", "turn")]}]}
CARDS["P-144"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "ko", "count": 1, "target_kind": "own_character", "trait_contains": BW, "as_cost": True, "optional": True}, draw(1)]}],
    "notes": "This Character itself may be K.O.'d for the cost."}
CARDS["P-145"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), trash_own_hand(1)]},
    {"timing": "on_ko", "require_opp_hand_gte": 6, "ops": [{"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False}]},
]}
CARDS["P-146"] = {"abilities": [{"timing": "on_ko", "ops": [draw(1), {"op": "rest_character", "count": 1, "optional": True, "cost_eq": 0, "target_kind": "opponent_character_active"}]}]}
CARDS["P-147"] = {"abilities": [
    *both_turns(require_field_char_cost_0_or_gte=8, ops=[{"op": "buff_self", "amount": 2000}]),
    {"timing": "on_ko", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "trait_contains": BW}]},
]}
CARDS["P-148"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "require_field_char_cost_0_or_gte": 8, "ops": [
    give_rested(1)]}]}
CARDS["P-149"] = {"keywords": ["rush_character"], "abilities": [{"timing": "on_play", "require_field_char_cost_0_or_gte": 8, "ops": [
    draw(2), trash_own_hand(1)]}]}
CARDS["P-155"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "ops": [{**trash_hand_cost(), "require_trigger": True}, debuff_opp(2000)]},
    play_self_trigger(require_opp_life_lte=3),
]}
CARDS["P-160"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, attr_contains="Wisdom"), trash_own_hand(1)]},
    play_self_trigger(require_life_lte=2),
]}
CARDS["P-162"] = {"also_named": ["Sanji"], "abilities": [{"timing": "on_play", "ops": [search(5, "Alabasta"), trash_own_hand(1)]}]}
CARDS["PRB01-001"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "grant_keyword", "keyword": "rush", "count": 1, "optional": True, "target_kind": "own_character", "cost_lte": 8,
     "require_no_on_play": True, "duration": "turn"}]}]}

CARDS["P-059"] = {"abilities": [{"timing": "counter_event", "require_leader_name": "Uta", "ops": [
    {"op": "return_to_hand", "count": 5, "optional": True, "target_kind": "own_character"},
    buff_battle(2000, per_last_returned=True)]}],
    "notes": "No returned Character means no power gain."}
CARDS["P-084"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_attack", "target_kind": "self"}]),
    *both_turns(require_leader_name="Buggy", ops=[{"op": "cannot_attack_all", "cost_gte": 3, "cost_lte": 4}]),
    {"timing": "on_play", "ops": [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand",
                                   "trait_contains": "Cross Guild", "cost_lte": 6}]}],
    "notes": "The cost 3 or 4 ban covers both players' Characters and uses their current cost."}
CARDS["P-117"] = {"deck_only_trait": "East Blue", "abilities": [
    {"timing": "your_turn", "ops": [{"op": "rule_deckout_win"}]},
    {"timing": "your_turn", "trigger_on": "own_attack_dealt_damage", "require_don_attached_gte": 1, "optional": True,
     "ops": [{"op": "trash_deck_top", "count": 1}]}],
    "notes": "Same as OP03-040 plus the {East Blue}-only deck rule; the damage effect resolves after the Life card's [Trigger] (OP03-040 Q&A)."}

CARDS["P-096"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), trash_own_hand(1)]},
    {"timing": "activate_main", "once": True, "ops": [give_rested(1, name_contains="Nami")]},
]}
CARDS["P-110"] = {}
CARDS["P-150"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "ops": [play_hand(cost_eq=1, require_trigger=True, from_zone="trash")]},
    {"timing": "trigger", "ops": [draw(1), {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character",
                                            "cost_lte": 6, "duration": "turn"}]},
]}
CARDS["P-151"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), *when({"require_leader_trait": "Navy"}, gain_don(1, rested=True), search(5, "Navy"))]}],
    "notes": "The card in hand may be trashed without a {Navy} Leader; nothing happens then."}
CARDS["P-152"] = {"abilities": [{"timing": "on_play", "ops": [
    leader_buff(2000), {"op": "buff", "amount": 2000, "all": True, "target_kind": "own_character", "duration": "turn", "optional": False},
    ko_opp(power_lte=3000)]}]}
CARDS["P-153"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(3000, count=2)]}]}
CARDS["P-154"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {**rest_don_cost(3), "optional": True},
    play_hand(name_contains="Portgas.D.Ace", power_lte=8000, require_leader_name="Portgas.D.Ace")]}]}
CARDS["P-157"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), play_hand(trait_contains="Elbaph", cost_lte=4, from_zone="trash")]}]}
CARDS["P-159"] = {"abilities": [{"timing": "on_ko", "require_leader_don_gte": 1, "ops": [play_hand(trait_contains=SHC, power_lte=6000)]}]}

# P-122 to P-134 (Weekly Shonen Jump 2026 No. 4-5 gift). Scripts follow the official Japanese card list; the English text is ours.
SABO, ACE, LUFFY = "Sabo", "Portgas.D.Ace", "Monkey.D.Luffy"
for _cid in ("P-123", "P-124", "P-125", "P-127", "P-131"):
    CARDS[_cid] = {}
CARDS["P-122"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": n, "duration": "turn"}
    for n in (SABO, ACE, LUFFY)]}],
    "notes": "The Leader's own name is one whole name, so it is not [Sabo], [Portgas.D.Ace] or [Monkey.D.Luffy]."}
CARDS["P-126"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_don_cost(1), kw_self("rush", "turn"),
    *[{"op": "grant_keyword", "keyword": "rush", "count": 1, "optional": True, "target_kind": "own_character", "name_contains": n,
       "base_power_eq": 6000, "duration": "turn"} for n in (ACE, LUFFY)]]}]}
CARDS["P-128"] = {"abilities": [{"timing": "on_play", "require_own_name_gte": 1, "require_own_name_contains": f"{SABO}|{LUFFY}",
                                 "ops": [debuff_opp(3000)]}]}
CARDS["P-129"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "base_power_eq": 6000, "duration": "turn"}]}]}
_P130 = [search(5, "Navy"), trash_own_hand(1)]
CARDS["P-130"] = {"abilities": [{"timing": "on_play", "ops": _P130}, {"timing": "trigger", "ops": _P130}]}
CARDS["P-132"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_don_cost(4),
    play_hand(count=2, name_contains=f"{SABO}|{ACE}", power_eq=6000, different_names=True)]}]}
CARDS["P-133"] = {"abilities": both_turns(require_own_char_no_base_effect=True, ops=[{"op": "buff_self", "amount": 2000}])}
_P134 = [search(3, name_contains=f"{SABO}|{ACE}|{LUFFY}"), draw(1, if_none_added=True)]
CARDS["P-134"] = {"abilities": [{"timing": "on_play", "ops": _P134}, {"timing": "trigger", "ops": _P134}],
                  "notes": "Taking no card on purpose also counts as not adding one, so the draw follows."}
