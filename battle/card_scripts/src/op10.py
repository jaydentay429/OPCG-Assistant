"""OP-10 card scripts. Build with: python scripts/build_card_scripts.py op10"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-10"
CARDS = {}

PH = "Punk Hazard"
NAVY = "Navy"
DQ = "Donquixote Pirates"
ODY = "ODYSSEY"
DR = "Dressrosa"
SN = "Supernovas"
RA = "Revolutionary Army"
BB = "Blackbeard Pirates"


def give_rested(n=1, tk="own_leader_or_character", **kw):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": tk, **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def play_trash(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash", **kw}


def rest_dr_cost(trait=DR):
    """「You may rest 1 of your {Dressrosa} type Leader or Stage cards」 (no trait: 「your Leader or 1 of your Stage cards」)."""
    op = {"op": "rest_character", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_leader_or_stage",
          "include_leader": True, "include_stage": True}
    if trait:
        op["trait_contains"] = trait
    return op


def return_own_cost(**kw):
    return {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character", **kw}


def bounce_opp(cost_lte, tk="opponent_character"):
    return {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": tk, "cost_lte": cost_lte}


def mill(n=2):
    return {"op": "trash_deck_top", "count": n}


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def trash_own_hand(n=1, **kw):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False, **kw}


def opp_trash_hand(**kw):
    return {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "require_opp_hand_gte": 5, **kw}


def kinemon(power):
    return {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
        {"op": "trash_to_bottom", "count": 1, "owner": "self", "card_type": "character", "name_contains": "Kin'emon", "power_eq": power,
         "as_cost": True},
        {"op": "return_to_bottom", "target_kind": "self", "as_cost": True},
        play_hand(name_contains="Kin'emon", cost_eq=6)]}],
        "notes": "Q&A: needs this Character plus a Kin'emon of that power from the trash."}


def music_main(search_op):
    return [{"timing": "on_play", "ops": [search_op]}, {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}]


def life_to_hand_cost(position="top_or_bottom"):
    return {"op": "life_to_hand", "count": 1, "position": position, "as_cost": True, "owner": "self", "optional": True}


def supernova_to_life(**kw):
    return {"op": "hand_to_life", "count": 1, "optional": True, "face": "up", "position": "top", "card_type": "character",
            "trait_contains": SN, **kw}


# ---------------------------------------------------------------- leaders
CARDS["OP10-001"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [{"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character",
                                         "trait_contains": "Navy|Punk Hazard", "optional": False}]},
    {"timing": "activate_main", "once": True, "require_own_char_power_gte": 7000, "ops": [{"op": "active_don", "count": 2, "optional": True}]},
]}
CARDS["OP10-002"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "optional": True, "ops": [
    return_own_cost(trait_contains=PH, cost_gte=2), ko_opp(power_lte=4000)]}]}
CARDS["OP10-003"] = {"abilities": [
    {"timing": "end_of_your_turn", "require_own_char_power_gte": 6000, "require_chars_trait": DQ, "ops": [
        {"op": "active_don", "count": 1, "optional": True}]},
    {"timing": "on_event", "once": True, "require_opponent_turn": True, "ops": [gain_don(1)]},
], "notes": "Q&A: an Event's [Trigger] does not count; the end-of-turn check sees this turn's power boosts."}
CARDS["OP10-022"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "require_don_attached_gte": 1,
                                    "require_chars_cost_sum_gte": 5, "ops": [
                                        return_own_cost(),
                                        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": SN,
                                         "cost_lte": 5, "from_zone": "life_top"}]}],
                     "notes": "Q&A: a card that is not played stays on top of the Life face-down."}
CARDS["OP10-042"] = {"abilities": [
    *both_turns(ops=[{"op": "grant_cost", "amount": 1, "all": True, "target_kind": "all_own", "trait_contains": DR, "cost_gte": 2,
                      "optional": False}]),
    {"timing": "opponent_turn", "once": True, "optional": True, "on_own_trait_leave_or_ko": DR, "require_hand_lte": 5, "ops": [draw(1)]},
], "notes": "Q&A: a one-time cost change, and a continuous one of the turn player, count before the 「cost of 2 or more」 check."}
CARDS["OP10-099"] = {"abilities": [{"timing": "end_of_your_turn", "optional": True, "ops": [
    {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SN, "cost_gte": 3,
     "cost_lte": 8, "include_active": True},
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "own_character", "same_target_as_prior": True, "prior_set_active": True,
     "duration": "until_opp_turn_end", "optional": False}]}],
    "notes": "Q&A: an active Character can be chosen and still gains [Blocker]."}

# ---------------------------------------------------------------- red 004-021
CARDS["OP10-004"] = {"abilities": [{"timing": "on_play", "ops": [search(5, PH, exclude_name="Vergo")]}]}
CARDS["OP10-005"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "buff_self", "amount": 3000}]},
    {"timing": "on_ko", "ops": [draw(1)]},
]}
CARDS["OP10-006"] = {"abilities": [{"timing": "on_play", "ops": [search(5, name_contains="Smiley"), play_hand(name_contains="Smiley")]}]}
CARDS["OP10-007"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(trait_contains=PH, cost_lte=2)]}]}
CARDS["OP10-008"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_no_own_name": "Rock", "ops": [
    play_hand(name_contains="Rock")]}]}
CARDS["OP10-009"] = {"abilities": [{"timing": "on_play", "require_leader_trait": PH, "ops": [debuff_opp(3000)]}]}
CARDS["OP10-010"] = {"abilities": [{"timing": "when_attacking", "require_chars_power_count_lte": 1, "require_chars_power_count_threshold": 6000,
                                    "ops": [{"op": "buff_self", "amount": 1000, "duration": "turn"}]}],
                     "notes": "Q&A: counts this Character, power from DON!! included."}
CARDS["OP10-011"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": 2000}]}]}
CARDS["OP10-012"] = {"keywords": ["blocker"]}
CARDS["OP10-013"] = {}
CARDS["OP10-014"] = {}
CARDS["OP10-015"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(1000)]}]}
CARDS["OP10-016"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [give_rested(2), debuff_opp(1000)]}]}
CARDS["OP10-017"] = {"abilities": [{"timing": "on_play", "require_no_own_name": "Scotch", "ops": [play_hand(name_contains="Scotch")]}]}
CARDS["OP10-018"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(3000), debuff_opp(2000, tk="opponent_leader_or_character")]},
    {"timing": "trigger", "ops": [buff_turn(1000)]},
]}
CARDS["OP10-019"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [dict(rest_don_cost(5), optional=True), ko_opp(power_lte=8000)]},
    {"timing": "counter_event", "ops": [buff_battle(3000, "leader")]},
]}
CARDS["OP10-020"] = {"abilities": [
    {"timing": "on_play", "ops": [debuff_opp(4000), buff_turn(1000, require_life_lte=2)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=3000)]},
]}
CARDS["OP10-021"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_name": "Caesar Clown",
                                    "ops": [give_rested(1)]}]}

# ---------------------------------------------------------------- green 023-041
CARDS["OP10-023"] = {"abilities": [{"timing": "on_play", "require_leader_trait": NAVY, "ops": [rest_opp_char(count=2, cost_lte=5)]}]}
CARDS["OP10-024"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [
    rest_opp_char(cost_lte=5), ko_opp(target_kind="opponent_character_rested", cost_lte=3)]}]}
CARDS["OP10-025"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [draw(3), trash_own_hand(2)]}]}
CARDS["OP10-026"] = kinemon(0)
CARDS["OP10-027"] = kinemon(1000)
CARDS["OP10-028"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    dict(rest_don_cost(2), optional=True), trash_self_cost(), search(5, "The Akazaya Nine", max_add=2)]}]}
CARDS["OP10-029"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": ODY, "cost_lte": 5}]}]}
CARDS["OP10-030"] = {"keywords": ["banish"], "abilities": [{"timing": "activate_main", "ops": [
    {"op": "active_don", "count": 1, "optional": True}, {"op": "cannot_active_don_by_character", "duration": "turn"}]}],
    "notes": "Q&A: Leader effects can still set DON!! active afterwards."}
CARDS["OP10-031"] = {}
CARDS["OP10-032"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "color": "green", "exclude_name": "Tashigi", "exclude_self": True,
     "cost": "rest_self", "optional": True}]),
    "notes": "Q&A: Tashigi must be active to rest."}
CARDS["OP10-033"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "require_rested_own_chars_trait": ODY, "ops": [
    {"op": "skip_untap", "count": 1, "optional": True, "target_kind": "opponent_don_rested"}]}]}
CARDS["OP10-034"] = {"abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "battle_ko", "target": "self", "cost": "life_to_hand", "life_position": "top", "optional": True}])}
CARDS["OP10-035"] = {"abilities": [{"timing": "on_ko", "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character", "cost_lte": 5}]}]}
CARDS["OP10-036"] = {"abilities": [{"timing": "your_turn", "once": True, "trigger_on": "char_rested_by_own_effect", "ops": [
    {"op": "active_don", "count": 1, "optional": True}]}]}
CARDS["OP10-037"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect", "target": "self", "cost": "rest_own", "rest_count": 1,
                                 "rest_trait_contains": ODY, "optional": True}]),
    {"timing": "end_of_your_turn", "ops": [
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": ODY}]},
]}
CARDS["OP10-038"] = {"abilities": [{"timing": "opponent_turn", "require_rested_own_chars_gte": 2, "ops": [{"op": "buff_self", "amount": 2000}]}]}
CARDS["OP10-039"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": ODY, "ops": [search(5, ODY, max_add=2, card_type="character")]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=5)]},
]}
CARDS["OP10-040"] = {"abilities": [
    {"timing": t, "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=7)]} for t in ("on_play", "counter_event")
]}
CARDS["OP10-041"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(cost_lte=6), ko_opp(target_kind="opponent_character_rested", cost_lte=5)]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}

# ---------------------------------------------------------------- blue 043-061
CARDS["OP10-043"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_dr_cost(),
    {"op": "grant_keyword", "keyword": "banish", "count": 1, "optional": True, "target_kind": "own_character", "name_contains": "Monkey.D.Luffy",
     "duration": "turn"}]}]}
CARDS["OP10-044"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_dr_cost(), bounce_opp(1)]}]}
CARDS["OP10-045"] = {"abilities": [{"timing": "when_attacking", "once": True, "ops": [draw(2), trash_own_hand(1)]}]}
CARDS["OP10-046"] = {"abilities": [{"timing": "on_play", "ops": [bounce_opp(5, "any_character")]}]}
CARDS["OP10-047"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    return_own_cost(trait_contains=RA, cost_gte=3), {"op": "buff_self", "amount": 3000, "duration": "turn"}]}]}
CARDS["OP10-048"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_dr_cost(), bounce_opp(1)]}]}
CARDS["OP10-049"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "base_cost_lte": 7, "exclude_name": "Sabo", "exclude_self": True,
     "cost": "return_self_to_hand", "optional": True}]),
    "notes": "Q&A: when Sabo and the other Character leave together, Sabo can still return to save it."}
CARDS["OP10-050"] = {}
CARDS["OP10-051"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [search(3, RA, card_type="character")]}]}
CARDS["OP10-052"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1}]}]}
CARDS["OP10-053"] = {"abilities": both_turns(require_other_chars_trait="The Tontattas", require_other_exclude_name="Bian", ops=[kw_self("blocker")])}
CARDS["OP10-054"] = {}
CARDS["OP10-055"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [bounce_opp(4)]}]}
CARDS["OP10-056"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_dr_cost(), return_own_cost(trait_contains=DR, cost_gte=4), bounce_opp(4)]}]}
CARDS["OP10-057"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_name": "Usopp", "ops": [
    rest_dr_cost(trait=None), search(5, DR, max_add=2, exclude_name="Leo"), trash_own_hand(1)]}],
    "notes": "Q&A: the hand trash happens even if nothing is added."}
CARDS["OP10-058"] = {"abilities": [{"timing": "on_play", "require_field_char_cost_gte": 8, "ops": [
    draw(1),
    play_hand(trait_contains=DR, cost_lte=7, exclude_name="Rebecca"),
    play_hand(trait_contains=DR, cost_lte=4, exclude_name="Rebecca", as_rested=True, if_played=True)]}],
    "notes": "Revealing 2 then playing one active and the other rested (cost 4 or less) is modelled as two plays in that order. "
             "Q&A: a single revealed card is played active."}
CARDS["OP10-059"] = {"abilities": music_main(search(5, DR, card_type="character"))}
CARDS["OP10-060"] = {"abilities": music_main(
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "power_lte": 6000})}
CARDS["OP10-061"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), bounce_opp(2)]},
    {"timing": "trigger", "ops": [bounce_opp(2, "any_character")]},
]}

# ---------------------------------------------------------------- purple 062-080
CARDS["OP10-062"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [
    don_minus(1), {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "event", "color": "purple", "destination": "hand",
                   "require_leader_trait": DQ}]}]}
CARDS["OP10-063"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "GERMA", "ops": [search(5, "GERMA")]}]}
CARDS["OP10-064"] = {"keywords": ["blocker"]}
CARDS["OP10-065"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), search(5, DQ)]}]}
CARDS["OP10-066"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    dict(rest_don_cost(2), optional=True), rest_opp_char(cost_lte=4)]}]}
CARDS["OP10-067"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "event", "color": "purple", "cost_lte": 5,
                   "destination": "hand"},
    {"op": "active_don", "count": 1, "optional": True}]}]}
CARDS["OP10-068"] = {}
CARDS["OP10-069"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    don_minus(1), ko_opp(cost_lte=1, require_source_don_gte=1)]}],
    "notes": "Q&A: if the DON!! given to this Character is the one returned, no K.O."}
CARDS["OP10-070"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "base_power_lte": 1000, "duration": "until_opp_turn_end",
     "optional": False}]}]}
CARDS["OP10-071"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), play_hand(trait_contains=DQ, cost_lte=5)]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [dict(rest_don_cost(1), optional=True), gain_don(1)]},
]}
CARDS["OP10-072"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), draw(2)]},
    {"timing": "end_of_your_turn", "require_don_field_gte": 7, "ops": [{"op": "active_don", "count": 2, "optional": True}]},
]}
CARDS["OP10-072"]["abilities"][0]["ops"][0]["card_type"] = "event"
CARDS["OP10-073"] = {}
CARDS["OP10-074"] = {"abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "opp_effect_ko", "target": "self", "cost": "rest_don", "rest_count": 2, "optional": True}])}
CARDS["OP10-075"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), draw(1, require_don_field_deficit_gte=0)]}]}
CARDS["OP10-076"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), gain_don(1, optional=True) | {"require_leader_trait": DQ}]}]}
CARDS["OP10-077"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "optional": True, "ops": [
    dict(rest_don_cost(2), optional=True), gain_don(1)]}]}
CARDS["OP10-078"] = {"abilities": [
    {"timing": t, "ops": [search(3, DQ, exclude_name="I Do Not Forgive Those Who Laugh at My Family!!!")]} for t in ("on_play", "counter_event")
]}
CARDS["OP10-079"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(cost_lte=5), gain_don(1)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP10-080"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), draw(1, require_don_field_gte=7, require_hand_lte=5)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}

# ---------------------------------------------------------------- black 081-098, 118
CARDS["OP10-081"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_dr_cost(), ko_opp(cost_lte=2), mill()]}]}
CARDS["OP10-082"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_be_removed", "target_kind": "self", "optional": False}]),
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), draw(1), play_trash(trait_contains=BB, cost_lte=5, exclude_name="Kuzan")]},
]}
CARDS["OP10-083"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_dr_cost(), {"op": "reduce_cost", "amount": -2, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}
CARDS["OP10-084"] = {}
CARDS["OP10-085"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_trash_gte": 8, "ops": [kw_self("rush")]}]}
CARDS["OP10-086"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": 2000}]},
    {"timing": "activate_main", "once": True, "require_leader_trait": BB, "require_played_this_turn": True, "ops": [ko_opp(base_cost_lte=3)]},
]}
CARDS["OP10-087"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_dr_cost(), dict(mill(), require_opp_hand_gte=5), opp_trash_hand()]}],
    "notes": "Q&A: with 4 or fewer cards in the opponent's hand the deck trash does not happen either. The deck trash is listed first so both parts check the hand size before it changes (the two parts touch different zones)."}
CARDS["OP10-088"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [rest_dr_cost(), draw(1), mill()]}]}
CARDS["OP10-089"] = {}
CARDS["OP10-090"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [play_trash(trait_contains=DR, cost_lte=3, as_rested=True)]}]}
CARDS["OP10-091"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [rest_dr_cost(), ko_opp(cost_lte=1), mill()]}]}
CARDS["OP10-092"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "trait_contains": "Thriller Bark Pirates", "as_cost": True},
    buff_turn(2000, "own_character", exclude_name="Perona")]}]}
CARDS["OP10-093"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(),
    {"op": "grant_cost", "amount": 3, "count": 1, "optional": True, "target_kind": "own_character", "color": "black", "duration": "until_opp_turn_end"}]}]}
CARDS["OP10-094"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [kw_self("double_attack")]}]}
CARDS["OP10-095"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_dr_cost(), ko_opp(cost_lte=4), mill()]}]}
CARDS["OP10-096"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(trait_contains="The Seven Warlords of the Sea", cost_lte=8)]},
    {"timing": "trigger", "ops": [ko_opp(trait_contains="The Seven Warlords of the Sea", cost_lte=4)]},
]}
CARDS["OP10-097"] = {"abilities": [
    {"timing": "on_play", "ops": [
        buff_turn(2000, "own_character", trait_contains=DR),
        {"op": "grant_keyword", "keyword": "banish", "target_kind": "own_character", "same_target_as_prior": True, "duration": "turn",
         "optional": False, "require_trash_gte": 10}]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
], "notes": "Q&A: this Event is already in the trash when the count is checked."}
CARDS["OP10-098"] = {"abilities": [
    {"timing": "on_play", "require_chars_deficit_gte": 2, "ops": [ko_opp(base_cost_lte=6), ko_opp(base_cost_lte=4)]},
    {"timing": "trigger", "ops": [
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_leader", "duration": "turn"},
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]},
], "notes": "Q&A: base cost, so a lowered cost does not help."}
CARDS["OP10-118"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect_ko", "target": "self", "cost": "none", "optional": False}]),
    {"timing": "when_attacking", "optional": True, "ops": [
        {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "as_cost": True}, opp_trash_hand()]},
], "notes": "Q&A: the protection is not optional; the trash cost can be paid even if the opponent has 4 or fewer cards."}

# ---------------------------------------------------------------- yellow 100-117, 119
CARDS["OP10-100"] = {"abilities": [
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
        {"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte_total_life": True}]},
    {"timing": "trigger", "require_leader_trait": RA, "require_total_life_lte": 5, "ops": [self_replay_from_trash(from_zone="hand")]},
], "notes": "Q&A: the trigger's Life total does not include this card."}
CARDS["OP10-101"] = {}
CARDS["OP10-102"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    buff_turn(1000, "own_character", trait_contains=RA, count=3),
    {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}]}]}
CARDS["OP10-103"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [life_to_hand_cost(), supernova_to_life()]}]}
CARDS["OP10-104"] = {"abilities": both_turns(require_don_attached_gte=1, require_leader_trait=SN, require_opp_life_gte=3, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["OP10-105"] = {}
CARDS["OP10-106"] = {"abilities": [{"timing": "on_ko", "require_leader_trait": SN, "ops": [search(3, trait_any=[SN, "Kid Pirates"])]}]}
CARDS["OP10-107"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    life_to_hand_cost(), supernova_to_life(cost_eq=5)]}]}
CARDS["OP10-108"] = {"abilities": both_turns(require_other_chars_trait=SN, require_chars_color="yellow", require_other_exclude_name="Scratchmen Apoo", ops=[kw_self("blocker")])}
CARDS["OP10-109"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "trash_life", "count": 1, "owner": "opponent", "position": "top", "optional": True}]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
]}
CARDS["OP10-110"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "rest_opponent_character", "count": 1, "optional": True, "cost_lte_opp_life": True}]},
    {"timing": "trigger", "require_life_lte": 2, "ops": [self_replay_from_trash(from_zone="hand")]},
], "notes": "Q&A: the trigger's Life count does not include this card."}
CARDS["OP10-111"] = {"abilities": [{"timing": "on_play", "ops": [search(5, SN, exclude_name="Monkey.D.Luffy")]}]}
CARDS["OP10-112"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "trash_life", "count": 1, "owner": "opponent", "position": "top", "optional": True}]},
    {"timing": "end_of_your_turn", "require_opp_life_lte": 2, "ops": [draw(1), trash_own_hand(1)]},
]}
CARDS["OP10-113"] = {"abilities": [
    {"timing": "your_turn", "require_life_less_than_opponent": True, "ops": [kw_self("rush")]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash(from_zone="hand", require_leader_trait=SN)]},
]}
CARDS["OP10-114"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_life_lte_opponent": True, "ops": [
    rest_opp_char(cost_lte=4)]}]}
CARDS["OP10-115"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), draw(1, require_life_lte=0)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte_opp_life=True)]},
]}
CARDS["OP10-116"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "reorder_life", "owner": "self_or_opponent", "look_top": True, "count": 1, "optional": True},
                                  ko_opp(cost_lte=5)]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
], "notes": "Q&A: the K.O. happens even with no Life to look at; a face-up card stays face-up."}
CARDS["OP10-117"] = {"abilities": [
    {"timing": "counter_event", "require_life_lte": 1, "ops": [
        buff_battle(3000), {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "cost_lte": 5}]},
    {"timing": "trigger", "ops": [draw(1)]},
], "notes": "The Life condition is read as covering both the +3000 and the set-active part (no official Q&A)."}
CARDS["OP10-119"] = {"abilities": [{"timing": "on_play", "ops": [
    supernova_to_life(face="down"), give_rested(1, "leader", require_leader_trait=SN)]}],
    "notes": "Q&A: the Life part works even if the Leader is not {Supernovas}."}
