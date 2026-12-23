"""OP-11 card scripts. Build with: python scripts/build_card_scripts.py op11"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-11"
CARDS = {}

NAVY = "Navy"
FISH = ["Fish-Man", "Merfolk"]
SHIRAHOSHI = "Shirahoshi"


def give_rested(n=1, tk="own_leader_or_character", **kw):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": tk, **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def leader_3000():
    return {"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}


def rest_opp(**kw):
    return rest_opp_char(**kw)


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def attack_active(tk="own_leader_or_character", **kw):
    return {"op": "allow_attack_active", "count": 1, "optional": True, "target_kind": tk, **kw}


# ---------------------------------------------------------------- red 001-020
CARDS["OP11-001"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "grant_keyword", "keyword": "rush_character", "target_kind": "own_character", "trait_contains": "SWORD",
                                     "all": True, "duration": "permanent", "optional": False}]},
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "trait_contains": NAVY,
                                 "base_power_lte": 7000, "cost": "trash_to_bottom", "trash_count": 3}]),
], "notes": "Q&A: needs 3 cards in the trash; one payment of 3 covers Characters removed at the same time."}
CARDS["OP11-002"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(1000), ko_opp(power_lte=0)]}]}
CARDS["OP11-003"] = {}
CARDS["OP11-004"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, NAVY, exclude_name="Kujyaku")]},
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), buff_turn(1000, "own_character")]},
]}
CARDS["OP11-005"] = {"keywords": ["blocker"], "abilities": both_turns(require_don_attached_gte=1, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "optional": False, "source_char_lacks_attribute": "Special"}])}
CARDS["OP11-006"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [debuff_opp(5000, attr_contains="Special")]}]}
CARDS["OP11-007"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_trait": NAVY, "ops": [
    buff_turn(2000, "own_character", trait_contains=NAVY)]}]}
CARDS["OP11-008"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), debuff_opp(6000, require_leader_trait=NAVY)]}]}
CARDS["OP11-009"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [
    debuff_opp(2000, duration="until_opp_turn_end")]}]}
CARDS["OP11-010"] = {"abilities": [
    {"timing": "on_play", "ops": [debuff_opp(2000)]},
    {"timing": "when_attacking", "ops": [{"op": "buff_self", "amount": 1000, "duration": "turn"},
                                         attack_active("leader", trait_contains=NAVY)]},
], "notes": "Q&A: a rested Character that cannot be attacked still cannot be attacked."}
CARDS["OP11-011"] = {}
CARDS["OP11-012"] = {"abilities": [{"timing": "on_opp_event", "once": True, "require_your_turn": True, "ops": [
    {"op": "buff", "amount": 2000, "all": True, "target_kind": "own_character", "optional": False, "duration": "turn"}]}],
    "notes": "Q&A: not for an Event's [Trigger]; the Event resolves first."}
CARDS["OP11-013"] = {"abilities": [{"timing": "when_attacking", "ops": [
    {"op": "deny_blocker", "duration": "turn", "power_lte": 2000, "fixed_targets": True, "optional": False}]}],
    "notes": "Q&A: decided when this resolves; Characters played or weakened later can still block."}
CARDS["OP11-014"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    attack_active(trait_contains=NAVY)]}]}
CARDS["OP11-015"] = {}
CARDS["OP11-016"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested(1)]}]}
CARDS["OP11-017"] = {}
CARDS["OP11-018"] = {"abilities": [
    {"timing": "on_play", "ops": [debuff_opp(4000), ko_opp(power_lte=6000)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=6000)]},
]}
CARDS["OP11-019"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000), buff_turn(1000, require_opp_char_power_gte=6000)]},
    {"timing": "trigger", "ops": [buff_turn(1000)]},
]}
CARDS["OP11-020"] = {"abilities": [
    {"timing": "on_play", "ops": [debuff_opp(2000, count=2), buff_turn(1000, "own_character", trait_contains=NAVY)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=4000)]},
]}

# ---------------------------------------------------------------- green 021-039
CARDS["OP11-021"] = {"abilities": [{"timing": "end_of_your_turn", "require_hand_lte": 6, "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": "Fish-Man|Merfolk"},
    {"op": "active_don", "count": 1, "optional": True}]}]}
CARDS["OP11-022"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_attack", "target_kind": "leader"}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        dict(rest_don_cost(1), optional=True), {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Neptunian", "name_contains": "Megalo",
         "name_or_trait": True, "cost_lte_own_don_field": True, "from_zone": "hand"}]},
], "notes": "Q&A: a face-up top Life card cannot pay."}
CARDS["OP11-023"] = {"abilities": [
    {"timing": "hand_cost", "require_leader_trait": "Fish-Man", "require_life_lte": 3, "require_opp_rested_cards_gte": 5,
     "ops": [{"op": "hand_cost_reduce", "amount": -3}]},
    {"timing": "trigger", "ops": [rest_opp(cost_lte=4)]},
], "notes": "Q&A: the reduced cost counts for Aladine / Fisher Tiger plays."}
CARDS["OP11-024"] = {"abilities": [{"timing": "on_ko", "on_ko_by_opponent_effect": True, "optional": True, "ops": [
    trash_hand_cost(), rest_don_cost(1),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_any": FISH, "cost_lte": 6, "from_zone": "hand"}]}],
    "notes": "Q&A: both costs or neither. Not an [On K.O.]."}
CARDS["OP11-025"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    dict(rest_don_cost(1), optional=True), {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True},
    buff_battle(1000)]}]}
CARDS["OP11-026"] = {}
CARDS["OP11-027"] = {"abilities": [{"timing": "your_turn", "require_leader_name": SHIRAHOSHI, "ops": [kw_self("rush_character")]}]}
CARDS["OP11-028"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "skip_untap", "count": 1, "optional": True, "target_kind": "opponent_character_rested"}]},
    {"timing": "trigger", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=3)]},
]}
CARDS["OP11-029"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [rest_opp(cost_lte=1)]}]}
CARDS["OP11-030"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), search(5, trait_any=["Neptunian", "Fish-Man Island"])]}]}
CARDS["OP11-031"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Fish-Man|Merfolk", "ops": [rest_opp(cost_lte=5)]},
    {"timing": "activate_main", "once": True, "ops": [
        {"op": "grant_keyword", "keyword": "rush_character", "count": 1, "optional": True, "target_kind": "own_character", "trait_any": FISH,
         "duration": "turn"}]},
]}
CARDS["OP11-032"] = {}
CARDS["OP11-033"] = {}
CARDS["OP11-034"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_trait": "Fish-Man|Merfolk",
                                    "ops": [{"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 3,
                                             "duration": "until_opp_turn_end"}]}],
                     "notes": "Q&A: the Character cannot attack, use rest costs, [Blocker], or be rested by effects."}
CARDS["OP11-035"] = {"abilities": [
    {"timing": "on_ko", "on_ko_by_opponent_effect": True, "optional": True, "ops": [
        rest_don_cost(1),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_any": FISH, "cost_lte": 4, "from_zone": "hand"}]},
    {"timing": "on_play", "ops": [rest_opp()]},
]}
CARDS["OP11-036"] = {"abilities": [{"timing": "on_play", "require_leader_name": SHIRAHOSHI, "ops": [
    search(5, "Neptunian", name_contains=SHIRAHOSHI, name_or_trait=True)]}]}
CARDS["OP11-037"] = {"abilities": [
    {"timing": "on_play", "ops": [search(4, trait_any=["Neptunian", "Fish-Man Island"], card_type="character")]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP11-038"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [dict(rest_don_cost(1), optional=True), rest_opp(cost_lte=5)]},
    {"timing": "counter_event", "ops": [leader_3000()]},
]}
CARDS["OP11-039"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(3000, trait_any=FISH), rest_opp(cost_lte=3)]},
    {"timing": "trigger", "ops": [rest_opp(cost_lte=4)]},
]}


# ---------------------------------------------------------------- blue 040-061
SHC = "Straw Hat Crew"
FIRETANK = "Firetank Pirates"
BMP = "Big Mom Pirates"


def guess():
    """「Choose a cost and reveal 1 card from the top of your opponent's deck」; later ops use if_declared_cost_match."""
    return {"op": "look_opp_deck", "count": 1, "declare_cost": True}


def on_match(op):
    return dict(op, if_declared_cost_match=True)


CARDS["OP11-040"] = {"abilities": [{"timing": "turn_start", "pre_draw": True, "optional": True, "require_don_field_gte": 8, "ops": [
    search(5, "Straw Hat Crew", to_top_or_bottom=True)]}],
    "notes": "Q&A: resolves in the Refresh Phase, before the draw; the 8 DON!! are counted before the DON!! Phase."}
CARDS["OP11-041"] = {"abilities": [
    {"timing": "your_turn", "once": True, "optional": True, "on_life_leave": True, "on_life_leave_from": "either", "require_hand_lte": 7, "ops": [
        {"op": "draw", "count": 1}]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "require_don_attached_gte": 1, "ops": [
        trash_hand_cost(), {"op": "buff", "amount": 2000, "target_kind": "leader", "duration": "turn", "optional": False}]},
], "notes": "Q&A: either player's Life; looking at / reordering Life is not removal."}
CARDS["OP11-042"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(FIRETANK), kw_self("rush", "turn")]}]}
CARDS["OP11-043"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "require_own_chars_all_trait": "GERMA",
                                                             "ops": [buff_battle(1000), {"op": "trash_deck_top", "count": 2, "optional": False}]}]}
CARDS["OP11-044"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(), {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": "GERMA 66", "optional": False,
                        "duration": "turn"}]}],
    "notes": "Q&A: a GERMA 66 Character played afterwards does not get +1000."}
CARDS["OP11-045"] = {}
CARDS["OP11-046"] = {"keywords": ["blocker"], "abilities": both_turns(require_own_chars_all_trait="GERMA", ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "optional": False}, {"op": "cannot_be_rested", "target_kind": "self", "optional": False}])}
CARDS["OP11-047"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "The Vinsmoke Family", "ops": [
    search(5, "GERMA", trash_rest=True, order_bottom=False)]}]}
CARDS["OP11-048"] = {"abilities": [{"timing": "on_play", "ops": [search(4, f"{FIRETANK}|{SHC}", cost_gte=2)]}]}
CARDS["OP11-049"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "look_deck", "count": 3, "position": "top_or_bottom"}]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [
        trash_self_cost(), {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "battle", "optional": True}]},
], "notes": "Q&A: if Carrot already left the field it cannot be trashed for this."}
CARDS["OP11-050"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    trash_hand_cost(FIRETANK),
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": "hand", "label": "Return a cost 1 or less Character to the owner's hand", "ops": [
            {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1}]},
        {"id": "bottom", "label": "Place a cost 1 or less Character at the bottom of the owner's deck", "ops": [
            {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1}]}]}]}]}
CARDS["OP11-051"] = {"abilities": [
    {"timing": "on_ko", "on_ko_by_opponent_effect": True, "ops": [
        search(5, SHC, card_type="character", cost_lte=5, destination="play", reveal_adds=False)]},
    {"timing": "on_play", "ops": [{"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "base_power_lte": 5000}]},
], "notes": "Not an [On K.O.]: only when K.O.'d by the opponent's effect."}
CARDS["OP11-052"] = {}
CARDS["OP11-053"] = {}
CARDS["OP11-054"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_multicolor": True, "ops": [
    {"op": "draw", "count": 3}, {"op": "hand_to_deck", "count": 2, "position": "top_or_bottom", "optional": False}]}]}
CARDS["OP11-055"] = {}
CARDS["OP11-056"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "base_cost_eq": 1}]}]}
CARDS["OP11-057"] = {"abilities": both_turns(require_hand_lte=4, ops=[kw_self("blocker")]),
                     "notes": "Q&A: losing [Blocker] after blocking does not change the attack target back."}
CARDS["OP11-058"] = {"keywords": ["blocker"], "abilities": [{"timing": "your_turn", "require_hand_gte": 5, "ops": [
    {"op": "cannot_attack", "target_kind": "self"}]}]}
CARDS["OP11-059"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "buff", "amount": 2000, "optional": False, "same_target_as_prior": True, "duration": "battle", "require_hand_lte": 4}]},
    {"timing": "trigger", "ops": [{"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 2}]},
], "notes": "Q&A: this Event is not in the hand when the hand size is checked."}
CARDS["OP11-060"] = {"abilities": [
    {"timing": "on_play", "require_leader_multicolor": True, "ops": [search(5, SHC, exclude_name="Let's Crash This Wedding!!!")]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP11-061"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 4}]},
    {"timing": "trigger", "ops": [{"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1}]},
]}

# ---------------------------------------------------------------- purple 062-081
CARDS["OP11-062"] = {"abilities": [
    {"timing": t, "once": True, "once_tag": "peek", "optional": True, "ops": [
        don_minus(1), {"op": "look_opp_deck", "count": 1},
        {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "battle", "optional": False}]}
    for t in ("when_attacking", "on_opponent_attack")
], "notes": "One use per turn across both timings."}
CARDS["OP11-063"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), dict(rest_opp(cost_lte=3), require_leader_trait="Impel Down")]}]}
CARDS["OP11-064"] = {}
CARDS["OP11-065"] = {"abilities": both_turns(require_other_chars_trait=BMP, require_chars_color="purple",
                                             require_other_exclude_name="Charlotte Anana", ops=[kw_self("blocker")])}
CARDS["OP11-066"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    guess(), on_match(ko_opp(base_cost_lte=3)), on_match(gain_don(1, rested=True))]}],
    "notes": "Q&A: if the cost does not match, the DON!! is not added either."}
CARDS["OP11-067"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "ops": [
    {"op": "set_character_active", "count": 2, "optional": True, "target_kind": "own_character", "trait_contains": BMP, "cost_gte": 3},
    gain_don(1, rested=True)]}]}
CARDS["OP11-068"] = {}
CARDS["OP11-069"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top", "optional": True, "as_cost": True, "owner": "self"},
    dict(gain_don(1), require_leader_trait=BMP)]}]}
CARDS["OP11-070"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, BMP, cost_gte=2)]},
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [don_minus(1), {"op": "look_opp_deck", "count": 1}]},
]}
CARDS["OP11-071"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(), guess(), on_match({"op": "draw", "count": 1}), on_match(gain_don(1))]}]}
CARDS["OP11-072"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "rest_self": True, "ops": [
    don_minus(1), {"op": "trash_to_bottom", "count": 2, "owner": "opponent", "card_type": "any", "optional": False},
    {"op": "life_to_hand", "count": 1, "position": "top", "optional": False, "owner": "self"}]}],
    "notes": "Q&A: with 1 card in the opponent's trash, that card is placed."}
CARDS["OP11-073"] = {"abilities": [
    {"timing": "your_turn", "require_leader_trait": BMP, "ops": [kw_self("rush")]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
        don_minus(5), guess(), on_match({"op": "buff", "amount": 2000, "target_kind": "leader", "duration": "turn", "optional": False})]},
]}
CARDS["OP11-074"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "rest_self": True, "ops": [
    don_minus(1), guess(), on_match(rest_opp(cost_lte=4))]}]}
CARDS["OP11-075"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Nico Robin", "require_don_field_gte": 7, "ops": [{"op": "draw", "count": 2}]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP11-076"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_trait": "Impel Down", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Impel Down", "cost_lte": 3,
     "from_zone": "hand"}]}]}
CARDS["OP11-077"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [
    {"op": "grant_cost", "amount": 2, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": BMP,
     "duration": "until_opp_turn_end"}]}]}
CARDS["OP11-078"] = {}
CARDS["OP11-079"] = {"abilities": [
    {"timing": "counter_event", "ops": [guess(), on_match(buff_battle(5000))]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP11-080"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_leader_color": "blue", "ops": [dict(rest_don_cost(2), optional=True), gain_don(1, rested=True)]},
    {"timing": "counter_event", "ops": [leader_3000()]},
]}
CARDS["OP11-081"] = {"abilities": [
    {"timing": "on_play", "ops": [guess(), on_match(ko_opp(base_cost_lte=8))]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}


# ---------------------------------------------------------------- black 082-099
CARDS["OP11-082"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), *when({"require_leader_trait": NAVY}, attack_active("own_character", trait_contains=NAVY),
                             {"op": "trash_deck_top", "count": 2, "optional": False})]}],
    "notes": "Q&A: a Character played this turn still cannot attack."}
CARDS["OP11-083"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]}],
    "notes": "Q&A: with 1 card in hand, that card is trashed."}
CARDS["OP11-084"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_deck_top", "count": 3, "optional": False}]},
    {"timing": "when_attacking", "ops": [attack_active(trait_contains=NAVY)]},
]}
CARDS["OP11-085"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "trait_contains": "SMILE", "cost_lte": 5, "card_type": "any", "destination": "hand"}]}]}
CARDS["OP11-086"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), {
        "op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Caribou", "exclude_name": "Coribou",
        "cost_lte": 4, "from_zone": "trash"}]},
], "notes": "Q&A: playable with 0 cards in hand."}
CARDS["OP11-087"] = {}
CARDS["OP11-088"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "require_opp_attacker_attribute": "Slash",
                                                             "ops": [{"op": "buff_self", "amount": 5000, "duration": "battle"}]}]}
CARDS["OP11-089"] = {}
CARDS["OP11-090"] = {"keywords": ["blocker"]}
CARDS["OP11-091"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "opponent", "card_type": "event", "optional": False}]}],
    "notes": "Q&A: with 2 or fewer Events, all of them are placed."}
CARDS["OP11-092"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), {"op": "draw", "count": 1},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "SWORD", "cost_lte": 8,
     "exclude_name": "Helmeppo", "from_zone": "trash"},
    {"op": "return_to_bottom", "count": 1, "optional": False, "at_end_of_turn": True, "effect_played_only": True}]}],
    "notes": "Q&A: the SWORD Character trashed as the cost may be the one played."}
CARDS["OP11-093"] = {}
CARDS["OP11-094"] = {}
CARDS["OP11-095"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "trait_contains": NAVY, "as_cost": True},
    give_rested(1, "leader"), ko_opp(cost_lte=7, require_field_char_cost_gte=9)]}]}
CARDS["OP11-096"] = {"abilities": both_turns(require_other_chars_trait=NAVY, require_chars_color="black", require_other_exclude_name="Ripper",
                                             ops=[kw_self("blocker")])}
CARDS["OP11-097"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(1000),
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "color": "black", "cost_lte": 3, "destination": "hand",
     "require_trash_gte": 10}]}],
    "notes": "Q&A: a black Character just trashed as a counter may be added."}
CARDS["OP11-098"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [{"op": "trash_deck_top", "count": 3, "as_cost": True}, ko_opp(cost_lte=2)]},
    {"timing": "trigger", "ops": [buff_turn(1000)]},
]}
CARDS["OP11-099"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, NAVY, exclude_name="I'm Gonna Be a Navy Officer!!!", trash_rest=True, order_bottom=False)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}

# ---------------------------------------------------------------- yellow 100-117, 118-119
FLIP_DOWN = {"op": "flip_life", "face": "down", "position": "top", "as_cost": True, "optional": True}
CARDS["OP11-100"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_name": SHIRAHOSHI, "ops": [
    FLIP_DOWN, {"op": "draw", "count": 1}]}]}
CARDS["OP11-101"] = {"keywords": ["blocker"], "abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "trait_contains": "Supernovas",
     "exclude_name": 'Capone"Gang"Bege', "cost": "to_life", "life_position": "top"}])}
CARDS["OP11-102"] = {"abilities": [{"timing": "on_opp_event", "once": True, "optional": True, "also_on_opp_trigger": True, "require_your_turn": True,
                                    "require_opp_life_gte": 2, "ops": [
                                        {"op": "trash_life", "count": 1, "position": "top", "optional": False, "owner": "self"},
                                        {"op": "trash_life", "count": 1, "position": "top", "optional": False, "owner": "opponent"}]}],
                     "notes": "Q&A: the opponent's Life count is checked when this resolves (after their Trigger)."}
CARDS["OP11-103"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_name": SHIRAHOSHI, "ops": [
    FLIP_DOWN, ko_opp(cost_lte=3)]}]}
CARDS["OP11-104"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    FLIP_DOWN, search(3, "Fish-Man Island", to_top_or_bottom=True)]}]}
CARDS["OP11-105"] = {}
CARDS["OP11-106"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "optional": True, "as_cost": True, "owner": "self"}, ko_opp(cost_lte=5)]}]}
CARDS["OP11-107"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "optional": True,
                                                             "require_leader_name": SHIRAHOSHI, "ops": [
    FLIP_DOWN, {"op": "set_character_active", "target_kind": "self", "optional": False, "at_end_of_turn": True}]}]}
CARDS["OP11-108"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_name": SHIRAHOSHI, "ops": [
    FLIP_DOWN, {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]}]}
CARDS["OP11-109"] = {"abilities": [{"timing": "on_play", "require_own_name_on_field": "Camie", "ops": [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]}]}
CARDS["OP11-110"] = {"abilities": [
    *both_turns(ops=[{"op": "replace_leave", "trigger": "ko", "optional": True, "target": "self", "cost": "rest_own", "rest_count": 1,
                      "rest_name_contains": "Fish-Man Island|Shirahoshi"}]),
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "optional": True, "as_cost": True, "owner": "self"}, ko_opp(cost_lte=1)]},
], "notes": "Rest cost: your [Fish-Man Island] Stage or your [Shirahoshi] Leader."}
CARDS["OP11-111"] = {}
CARDS["OP11-112"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "require_leader_name": SHIRAHOSHI, "ops": [
    {"op": "buff_self", "amount": 4000}]}]}
CARDS["OP11-113"] = {}
CARDS["OP11-114"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_total_life_gte": 5, "ops": [dict(rest_don_cost(3), optional=True), ko_opp(base_cost_lte=5)]},
    {"timing": "counter_event", "ops": [leader_3000()]},
], "notes": "Q&A: an opponent's [Red Hawk] on your turn resolves before Franky / Camie."}
CARDS["OP11-115"] = {"abilities": [
    {"timing": "counter_event", "require_leader_name": SHIRAHOSHI, "ops": [buff_battle(4000)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=2)]},
]}
CARDS["OP11-116"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "place_on_life", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 6,
                                   "owner": "card_owner", "position": "top_or_bottom", "face": "up"}]},
    {"timing": "trigger", "ops": [{"op": "place_on_life", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4,
                                   "owner": "card_owner", "position": "top_or_bottom", "face": "up"}]},
]}
CARDS["OP11-117"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "require_leader_name": SHIRAHOSHI, "ops": [
    {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
    buff_turn(1000, "own_character", trait_contains="Neptunian|Fish-Man|Merfolk")]}]}
CARDS["OP11-118"] = {"keywords": ["rush"], "abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    trash_hand_cost(), {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 4}, give_rested(1)]}]}
CARDS["OP11-119"] = {"abilities": [
    {"timing": "on_play", "ops": [attack_active("own_character")]},
    {"timing": "when_attacking", "optional": True, "ops": [
        {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "as_cost": True},
        buff_turn(1000, duration="until_opp_turn_end")]},
], "notes": "Q&A: a Character played this turn still cannot attack."}
