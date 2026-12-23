"""EB-01 card scripts. Build with: python scripts/build_card_scripts.py eb01"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "EB-01"
CARDS = {}

WANO = "Land of Wano"
WB = "Whitebeard Pirates"
SN = "Supernovas"
ANIMAL = "Animal"
DQ = "Donquixote Pirates"
ID = "Impel Down"
BW = "Baroque Works"
W7 = "Water Seven"
DR = "Dressrosa"


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def trash_own_hand(n=1):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def give_rested_don():
    return {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}


def bounce(cost_lte, tk="any_character", **kw):
    return {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": tk, "cost_lte": cost_lte, **kw}


def cost_down(amount):
    return {"op": "reduce_cost", "amount": -amount, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}


def active(n):
    return {"op": "active_don", "count": n, "optional": True}


def rest_self_cost():
    return {"op": "rest_character", "target_kind": "self", "as_cost": True}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def life_down_to_1():
    return {"op": "trash_life", "until_life_eq": 1, "owner": "self", "position": "top", "optional": False}


# ---------------------------------------------------------------- leaders
CARDS["EB01-001"] = {"abilities": [
    {"timing": "hand_cost", "ops": [{"op": "hand_counter", "amount": 1000, "card_type": "character", "all": True,
                                     "require_no_counter": True, "trait_contains": WANO}]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "require_own_char_cost_gte": 5, "require_chars_trait": WANO, "ops": [
        {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "until_opp_turn_end", "optional": False}]},
], "notes": "Q&A: the +1000 stays even if the condition is lost. 'Until the start of your next turn' is kept through the opponent's turn."}
CARDS["EB01-021"] = {"abilities": [{"timing": "end_of_your_turn", "optional": True, "ops": [
    {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character", "trait_contains": ID, "cost_gte": 2},
    gain_don(1)]}],
    "notes": "Q&A: the cost can be paid with an empty DON!! deck."}
CARDS["EB01-040"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True}, ko_opp(cost_eq=0)]}],
    "notes": "Q&A: a face-up top Life card cannot pay the cost."}

# ---------------------------------------------------------------- red 002-011
CARDS["EB01-002"] = {"abilities": [
    {"timing": "on_play", "ops": [give_rested_don()]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
        trash_hand_cost(), debuff_opp(2000, tk="opponent_leader_or_character", require_leader_trait=f"{WANO}|{WB}")]},
]}
CARDS["EB01-003"] = {"keywords": ["rush"], "abilities": [{"timing": "when_attacking", "require_opp_life_lte": 2, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "turn"}]}],
    "notes": "Q&A: the +2000 stays if the Life count changes later."}
CARDS["EB01-004"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "buff", "amount": -5000, "target_kind": "leader", "as_cost": True, "require_leader_active": True, "duration": "turn",
     "optional": True},
    debuff_opp(3000)]}]}
CARDS["EB01-005"] = {}
CARDS["EB01-006"] = {"keywords": ["blocker"], "abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [
    debuff_opp(3000)]}]}
CARDS["EB01-007"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested_don()]}]}
CARDS["EB01-008"] = {"abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "effect_ko", "target": "self", "cost": "trash_hand", "count": 1, "optional": True,
     "hand_card_type": "event_or_stage"}]),
    "notes": "Q&A: needs an Event or Stage in hand."}
CARDS["EB01-009"] = {"abilities": [{"timing": "counter_event", "ops": [
    search(5, ANIMAL, destination="play", card_type="character", cost_lte=3, reveal_adds=False)]}]}
CARDS["EB01-010"] = {"abilities": [
    {"timing": "counter_event", "ops": [ko_opp(base_power_lte=6000)]},
    {"timing": "trigger", "ops": [ko_opp(base_power_lte=5000)]},
]}
CARDS["EB01-011"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    rest_self_cost(),
    {"op": "return_to_bottom", "count": 1, "target_kind": "own_character", "base_power_eq": 1000, "as_cost": True, "optional": True},
    draw(1)]}],
    "notes": "Q&A: base power 1000; DON!! given do not matter."}

# ---------------------------------------------------------------- green 012-020
_EB01_012 = {"require_leader_trait": SN, "require_no_other_name": "Cavendish", "ops": [active(2)]}
CARDS["EB01-012"] = {"abilities": [dict(_EB01_012, timing="on_play"), dict(_EB01_012, timing="when_attacking")],
                     "notes": "Q&A: any other [Cavendish] Character stops it."}
CARDS["EB01-013"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), play_hand(trait_contains=WANO, cost_lte=5, exclude_name="Kouzuki Hiyori"), draw(1)]}]}
CARDS["EB01-014"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "buff_self", "amount": 1000, "per_rested_don": 3}]}]}
CARDS["EB01-015"] = {"abilities": [{"timing": "on_play", "ops": [rest_opp_char(cost_lte=2)]}]}
CARDS["EB01-016"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    ko_opp(target_kind="opponent_character_rested", cost_lte=1)]}]}
CARDS["EB01-017"] = {"keywords": ["blocker"]}
CARDS["EB01-018"] = {}
CARDS["EB01-019"] = {"abilities": [{"timing": "counter_event", "ops": [buff_battle(4000), search(3, DQ, card_type="character")]}]}
CARDS["EB01-020"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": SN, "ops": [
        {"op": "return_to_hand", "count": 1, "optional": False, "target_kind": "own_character"},
        play_hand(cost_lte=2, exclude_returned_colors=True)]},
    activate_main_trigger(),
], "notes": "Q&A: with no Character to return nothing is played."}

# ---------------------------------------------------------------- blue 022-030
CARDS["EB01-022"] = {"abilities": [{"timing": "end_of_your_turn", "require_hand_lte": 2, "ops": [draw(2)]}]}
CARDS["EB01-023"] = {"abilities": [{"timing": "on_play", "ops": [draw(1)]}]}
CARDS["EB01-024"] = {"abilities": both_turns(require_hand_lte=4, ops=[
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": "SMILE", "optional": False}])}
CARDS["EB01-025"] = {}
CARDS["EB01-026"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_hand_lte": 1, "ops": [bounce(3)]}]}
CARDS["EB01-027"] = {"abilities": [
    *both_turns(require_leader_trait=f"~{BW}", ops=[{"op": "buff_self", "amount": 1000, "per_trash_events": 2}]),
    {"timing": "on_play", "ops": [draw(2), trash_own_hand(1)]},
]}
CARDS["EB01-028"] = {"abilities": [
    {"timing": "counter_event", "require_leader_trait": ID, "ops": [
        buff_battle(2000),
        {"op": "return_to_hand", "count": 1, "optional": False, "target_kind": "opponent_character", "active_only": True,
         "chooser": "opponent"}]},
    {"timing": "trigger", "ops": [{"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 3}]},
], "notes": "Q&A: the opponent chooses the Character."}
CARDS["EB01-029"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        {"op": "reveal_deck_top", "cost_gte": 4, "then_bottom_if_match": True},
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character", "if_revealed": True}]},
    {"timing": "trigger", "ops": [bounce(8)]},
], "notes": "Q&A: a revealed card with cost 3 or less goes back on top face-down."}
CARDS["EB01-030"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "return_to_bottom", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "hand_to_deck", "count": 1, "position": "bottom", "as_cost": True, "optional": True},
        draw(2)]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}

# ---------------------------------------------------------------- purple 031-039, 061
CARDS["EB01-031"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1),
    {"op": "add_from_trash", "count": 2, "optional": True, "destination": "hand", "card_type": "character", "cost_lte": 4,
     "require_leader_trait": W7}]}]}
CARDS["EB01-032"] = {}
CARDS["EB01-033"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), play_hand(from_zone="hand_or_trash", trait_contains=W7, cost_eq=5, exclude_name="Blueno", require_leader_trait=W7)]}]}
CARDS["EB01-034"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    don_minus(1), {**gain_don(1), "require_leader_trait": f"~{BW}"}]}]}
CARDS["EB01-035"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": f"~{BW}", "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
    {"timing": "trigger", "optional": True, "ops": [don_minus(1), self_replay_from_trash()]},
]}
CARDS["EB01-036"] = {"keywords": ["rush"], "abilities": [{"timing": "on_ko", "require_leader_trait": ID, "ops": [gain_don(1, rested=True)]}]}
CARDS["EB01-037"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    don_minus(1), ko_opp(cost_lte=2)]}]}
CARDS["EB01-038"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [
        don_minus(1), {"op": "redirect_attack", "target_kind": "own_character", "require_leader_trait": f"~{BW}", "optional": False}]},
    {"timing": "trigger", "optional": True, "ops": [don_minus(1), draw(2)]},
], "notes": "Q&A: an active Character can be chosen; it cannot use [Blocker] then."}
CARDS["EB01-039"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), ko_opp(cost_lte=8)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["EB01-061"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1)]},
    {"timing": "when_attacking", "ops": [{"op": "set_base_power_from_character", "target_kind": "opponent_character", "optional": True}]},
], "notes": "Q&A: DON!! given still add on top of the copied power."}

# ---------------------------------------------------------------- black 041-051
CARDS["EB01-041"] = {}
CARDS["EB01-042"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), play_hand(trait_contains=DR, cost_lte=3, exclude_name="Scarlet", as_rested=True), cost_down(2)]}]}
CARDS["EB01-043"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "trait_contains": "~CP", "as_cost": True},
    play_hand(from_zone="trash", trait_contains="~CP", cost_lte=4, exclude_name="Spandine", as_rested=True)]}]}
CARDS["EB01-044"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_character", "name_contains": "Spandam", "duration": "turn"}]}]}
CARDS["EB01-045"] = {"abilities": [{"timing": "on_play", "require_opp_char_cost_eq": 0, "ops": [kw_self("rush", "turn")]}],
                     "notes": "Q&A: [Rush] stays if the cost-0 Character is gone later."}
_EB01_046 = [cost_down(1), ko_opp(cost_eq=0)]
CARDS["EB01-046"] = {"abilities": [{"timing": "on_play", "ops": _EB01_046}, {"timing": "when_attacking", "ops": _EB01_046}]}
CARDS["EB01-047"] = {"abilities": [
    *both_turns(once=True, once_tag="laboon_ko", on_opp_ko=True, ops=[draw(1), trash_own_hand(1)]),
    *both_turns(once=True, once_tag="laboon_ko", on_own_char_ko=True, ops=[draw(1), trash_own_hand(1)]),
], "notes": "Q&A: also when this Laboon itself is K.O.'d."}
CARDS["EB01-048"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [cost_down(4)]}]}
CARDS["EB01-049"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(cost_lte=2)]}]}
CARDS["EB01-050"] = {"abilities": [{"timing": "counter_event", "require_trash_gte": 30, "ops": [
    {"op": "add_life", "count": 1, "optional": True, "position": "top"}]}]}
CARDS["EB01-051"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [{"op": "trash_deck_top", "count": 2, "as_cost": True}, ko_opp(cost_lte=5)]},
    activate_main_trigger(),
], "notes": "Q&A: with 1 or fewer cards in the deck the cost cannot be paid."}

# ---------------------------------------------------------------- yellow 052-060
CARDS["EB01-052"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "look", "label": "Look at all of your opponent's Life cards and put them back in any order",
     "ops": [{"op": "reorder_life", "owner": "opponent", "look_top": True, "count": 5, "optional": True}]},
    {"id": "down", "label": "Turn all of your Life cards face-down",
     "ops": [{"op": "flip_life", "all": True, "face": "down", "optional": False}]},
]}]}], "notes": "Q&A: face-up and face-down cards keep their face; your own Life is not reordered."}
CARDS["EB01-053"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "place_on_life", "count": 1, "owner": "opponent", "position": "top_or_bottom", "face": "up", "target_kind": "opponent_character",
         "cost_lte": 3, "optional": True}]},
    {"timing": "trigger", "ops": [debuff_opp(3000, tk="opponent_leader_or_character", count=2)]},
]}
CARDS["EB01-054"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_opp_life_lte": 1, "ops": [ko_opp(cost_lte=3)]}]}
CARDS["EB01-055"] = {}
CARDS["EB01-056"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True}, draw(1)]}]}
CARDS["EB01-057"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "on_ko_by_opponent_effect": True, "ops": [
    {"op": "add_life", "count": 1, "optional": True, "position": "top"}]}]}
CARDS["EB01-058"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_life_lte": 2, "ops": [
    {"op": "buff_self", "amount": 2000}]}]}
CARDS["EB01-059"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(), life_down_to_1()]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte_total_life=True)]},
], "notes": "Q&A: with 1 or fewer Life cards the Life count does not change."}
CARDS["EB01-060"] = {"abilities": [
    {"timing": "on_play", "ops": [play_hand(from_zone="hand_or_trash", name_contains="Enel", cost_lte=7), life_down_to_1()]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
]}
