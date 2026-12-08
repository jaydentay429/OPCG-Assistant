"""OP-04 card scripts. Build with: python scripts/build_card_scripts.py op04"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-04"
CARDS = {}

ALA = "Alabasta"
DP = "Donquixote Pirates"
AKP = "Animal Kingdom Pirates"
BW = "Baroque Works"
W7 = "Water Seven"
DR = "Dressrosa"
WANO = "Land of Wano"


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def trash_own_hand(n=1, **kw):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False, **kw}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def mill(n, **kw):
    return {"op": "trash_deck_top", "count": n, **kw}


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def to_bottom(tk="any_character", count=1, **kw):
    return {"op": "return_to_bottom", "count": count, "optional": True, "target_kind": tk, **kw}


def bounce(cost_lte, tk="any_character"):
    return {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": tk, "cost_lte": cost_lte}


def cost_down(amount, count=1):
    return {"op": "reduce_cost", "amount": -amount, "count": count, "optional": True, "target_kind": "opponent_character", "duration": "turn"}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def play_self_trigger():
    return {"timing": "trigger", "ops": [self_replay_from_trash()]}


def don_minus_trigger(n=1):
    """[Trigger] DON!! −N: Play this card. (Q&A: once paid, the play is mandatory.)"""
    return {"timing": "trigger", "optional": True, "ops": [don_minus(n), self_replay_from_trash()]}


def trash_cost_trigger():
    """[Trigger] You may trash 1 card from your hand: Play this card."""
    return {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]}


def active(n, **kw):
    return {"op": "active_don", "count": n, "optional": True, **kw}


def leader_minus_5000():
    """「You may give your 1 active Leader −5000 power during this turn:」"""
    return {"op": "buff", "amount": -5000, "target_kind": "leader", "as_cost": True, "require_leader_active": True, "duration": "turn",
            "optional": True}


def rest_leader_cost():
    return {"op": "rest_character", "target_kind": "leader", "as_cost": True}


def leader_cannot_attack():
    return both_turns(ops=[{"op": "cannot_attack", "target_kind": "leader"}])


def ko_rested(cost_lte):
    return ko_opp(target_kind="opponent_character_rested", cost_lte=cost_lte)


def set_self_active():
    return {"op": "set_character_active", "count": 1, "target_kind": "self", "optional": False}


def opp_to_life(cost_lte, position="top_or_bottom", **kw):
    return {"op": "place_on_life", "owner": "opponent", "target_kind": "opponent_character", "cost_lte": cost_lte, "position": position,
            "face": "up", "optional": True, **kw}


# ---------------------------------------------------------------- leaders
CARDS["OP04-001"] = {"abilities": [
    *leader_cannot_attack(),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        rest_don_cost(2), draw(1),
        {"op": "grant_keyword", "keyword": "rush", "count": 1, "optional": True, "target_kind": "own_character", "duration": "turn"}]},
]}
CARDS["OP04-019"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [active(2)]}],
                     "notes": "Q&A: only DON!! in the cost area (not given DON!!)."}
CARDS["OP04-020"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 1, "ops": [{"op": "static_reduce_opp_cost", "amount": -1}]},
    {"timing": "end_of_your_turn", "optional": True, "ops": [
        rest_don_cost(1), {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "cost_lte": 5}]},
], "notes": "Q&A: may rest DON!! that another end-of-turn effect set active."}
CARDS["OP04-039"] = {"abilities": [
    *leader_cannot_attack(),
    {"timing": "activate_main", "once": True, "optional": True, "require_hand_lte": 6, "ops": [
        rest_don_cost(1), search(2, DR, trash_rest=True, order_bottom=False)]},
]}
CARDS["OP04-040"] = {"abilities": [
    {"timing": "when_attacking", "require_don_attached_gte": 1, "require_life_plus_hand_lte": 4, "ops": [
        {"op": "draw", "count": 1, "require_no_own_char_cost_gte": 8},
        {"op": "choose_one", "require_own_char_cost_gte": 8, "options": [
            {"label": "Draw 1 card", "ops": [draw(1)]},
            {"label": "Add the top card of your deck to the top of your Life cards", "ops": [
                {"op": "add_life", "count": 1, "optional": False, "position": "top"}]}]}]},
], "notes": "Q&A: the Life option replaces the draw; with no cost-8 Character you just draw."}
CARDS["OP04-058"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_opponent_turn": True, "ops": [gain_don(1)]}],
                     "notes": "Q&A: DON!! returned by your own effect (including costs)."}

# ---------------------------------------------------------------- red 002-018, 118
CARDS["OP04-002"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    leader_minus_5000(), search(5, ALA)]}],
    "notes": "Q&A: payable even if the Leader is at 0 power or less."}
CARDS["OP04-003"] = {"abilities": [{"timing": "on_ko", "ops": [ko_opp(base_power_lte=5000)]}]}
CARDS["OP04-004"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    {"op": "attach_don", "count": 1, "all": True, "optional": True, "from_rested": True, "target_kind": "own_character",
     "trait_contains": ALA}]}],
    "notes": "Q&A: 1 rested DON!! to each {Alabasta} Character; with fewer rested DON!!, choose which ones get one."}
CARDS["OP04-005"] = {"abilities": both_turns(require_own_name_gte=2, require_own_name_contains="Kung Fu Jugon", ops=[kw_self("blocker")])}
CARDS["OP04-006"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    leader_minus_5000(), {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["OP04-007"] = {}
CARDS["OP04-008"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    debuff_opp(3000, require_leader_name="Nefeltari Vivi"), ko_opp(power_lte=0, require_leader_name="Nefeltari Vivi")]}],
    "notes": "Q&A: the K.O. may hit a different Character than the −3000. The Leader condition also covers the 'Then' part "
             "(by analogy with the OP04-033 Q&A; no Q&A for this card)."}
CARDS["OP04-009"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    leader_minus_5000(), {"op": "return_to_hand", "target_kind": "self", "at_end_of_turn": True, "optional": False}]}]}
CARDS["OP04-010"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(trait_contains="Animal", power_lte=3000)]}]}
CARDS["OP04-011"] = {"abilities": [{"timing": "when_attacking", "ops": [
    {"op": "reveal_deck_top", "card_type": "character", "power_gte": 6000, "then_bottom": True},
    {"op": "buff_self", "amount": 3000, "duration": "turn", "if_revealed": True}]}],
    "notes": "Q&A: the reveal is mandatory; the revealed card goes to the bottom either way."}
CARDS["OP04-012"] = {"abilities": [{"timing": "your_turn", "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": ALA, "exclude_self": True, "optional": False}]}]}
CARDS["OP04-013"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [ko_opp(power_lte=4000)]}]}
CARDS["OP04-014"] = {"keywords": ["banish"]}
CARDS["OP04-015"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(2000)]}]}
CARDS["OP04-016"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
    {"timing": "trigger", "ops": [debuff_opp(3000, tk="opponent_leader_or_character")]},
], "notes": "Q&A: no +3000 without trashing a card."}
CARDS["OP04-017"] = {"abilities": [{"timing": "counter_event", "ops": [
    debuff_opp(2000, tk="opponent_leader_or_character"),
    debuff_opp(1000, tk="opponent_leader_or_character", require_leader_active=True)]}],
    "notes": "Q&A: both parts may hit the same card."}
CARDS["OP04-018"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": ALA, "ops": [debuff_opp(2000, count=2)]},
    activate_main_trigger(),
], "notes": "Q&A: two different Characters (not −4000 on one)."}
CARDS["OP04-118"] = {"abilities": [{"timing": "your_turn", "ops": [
    {"op": "grant_keyword", "keyword": "rush", "all": True, "target_kind": "own_character", "color": "red", "cost_gte": 3, "exclude_self": True,
     "duration": "permanent", "optional": False}]}],
    "notes": "Q&A: a Character whose cost becomes 3 or more later gets [Rush] then."}

# ---------------------------------------------------------------- green 021-038, 119
CARDS["OP04-021"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    rest_don_cost(2), {"op": "rest_don", "count": 1, "owner": "opponent", "optional": True}]}]}
CARDS["OP04-022"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [rest_opp_char(cost_lte=1)]}]}
CARDS["OP04-023"] = {}
CARDS["OP04-024"] = {"abilities": [
    {"timing": "on_opponent_play", "once": True, "require_opponent_turn": True, "require_leader_trait": DP, "ops": [
        rest_opp_char(), {"op": "rest_character", "target_kind": "self", "optional": False}]},
    {"timing": "on_play", "ops": [rest_opp_char(cost_lte=4)]},
], "notes": "Q&A: must use it on the first Character played; works while Sugar is rested."}
CARDS["OP04-025"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [rest_don_cost(2), rest_opp_char(cost_lte=4)]}]}
CARDS["OP04-026"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    rest_don_cost(1), rest_opp_char(cost_lte=4, require_leader_trait=DP), active(1, at_end_of_turn=True, require_leader_trait=DP)]}],
    "notes": "Q&A: the DON!! is set active at end of turn even if this Character has left. The Leader condition covers both "
             "parts (as in the OP04-033 Q&A)."}
CARDS["OP04-027"] = {"abilities": [{"timing": "end_of_your_turn", "require_don_attached_gte": 1, "ops": [set_self_active()]}]}
CARDS["OP04-028"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "require_don_attached_gte": 1,
                                                             "require_don_active_gte": 2, "ops": [set_self_active()]}]}
CARDS["OP04-029"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [active(1)]}]}
CARDS["OP04-030"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_rested(5)]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [rest_don_cost(2), rest_opp_char(cost_lte=4)]},
]}
CARDS["OP04-031"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "skip_untap", "count": 3, "optional": True, "target_kind": "opponent_character_rested", "include_leader": True}]}]}
CARDS["OP04-032"] = {"abilities": [{"timing": "end_of_your_turn", "optional": True, "ops": [trash_self_cost(), active(2)]}]}
CARDS["OP04-033"] = {"abilities": [{"timing": "on_play", "require_leader_trait": DP, "ops": [
    rest_opp_char(cost_lte=5), active(1, at_end_of_turn=True)]}],
    "notes": "Q&A: without a {Donquixote Pirates} Leader neither part happens; the DON!! is set active at end of turn even if "
             "this Character has left."}
CARDS["OP04-034"] = {"abilities": [{"timing": "end_of_your_turn", "require_don_active_gte": 3, "ops": [ko_rested(3)]}]}
CARDS["OP04-035"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000),
                                        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character"}]},
    {"timing": "trigger", "ops": [buff_turn(2000, tk="leader")]},
], "notes": "Q&A: setting the attacked Character active does not stop the attack."}
CARDS["OP04-036"] = {"abilities": [
    {"timing": "counter_event", "ops": [search(5, DP)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "counter_event"}]},
]}
CARDS["OP04-037"] = {"abilities": [
    {"timing": "counter_event", "require_leader_trait": DP, "ops": [buff_turn(2000)]},
    {"timing": "trigger", "ops": [ko_rested(4)]},
]}
_OP04_038 = [{"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character"}, ko_rested(6)]
CARDS["OP04-038"] = {"abilities": [
    {"timing": "on_play", "ops": _OP04_038},
    {"timing": "counter_event", "ops": _OP04_038},
    {"timing": "trigger", "ops": [active(5)]},
]}
CARDS["OP04-119"] = {"abilities": [
    {"timing": "opponent_turn", "require_source_rested": True, "ops": [
        {"op": "cannot_be_ko", "target_kind": "own_character", "all": True, "base_cost_eq": 5, "active_only": True}]},
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True}, play_hand(color="green", cost_eq=5)]},
], "notes": "Q&A: base cost; also protects when K.O.'d at the same time as this Character."}

# ---------------------------------------------------------------- blue 041-057
CARDS["OP04-041"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(count=2), search(5, "East Blue")]}]}
CARDS["OP04-042"] = {"abilities": [{"timing": "on_play", "ops": [buff_turn(3000, tk="own_character", attr_contains="Slash"), mill(1)]}]}
CARDS["OP04-043"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "choose_one", "options": [
        {"label": "Return up to 1 Character with a cost of 2 or less to the owner's hand", "ops": [bounce(2)]},
        {"label": "Place up to 1 Character with a cost of 2 or less at the bottom of the owner's deck", "ops": [to_bottom(cost_lte=2)]}]}]}],
    "notes": "Q&A: you may choose your own Character; you choose hand or deck."}
CARDS["OP04-044"] = {"abilities": [{"timing": "on_play", "ops": [bounce(8), bounce(3)]}]}
CARDS["OP04-045"] = {"abilities": [{"timing": "on_play", "ops": [draw(1)]}]}
CARDS["OP04-046"] = {"abilities": [{"timing": "on_play", "require_leader_trait": AKP, "ops": [
    search(7, max_add=2, name_contains="Plague Rounds|Ice Oni")]}],
    "notes": "Q&A: both may have the same name."}
CARDS["OP04-047"] = {"abilities": [{"timing": "your_turn", "ops": [
    {"op": "battle_end_bottom_opp", "cost_lte": 5}]}],
    "notes": "Q&A: an opponent's Character K.O.'d in that battle is trashed, not placed at the bottom."}
CARDS["OP04-048"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "hand_to_deck", "all": True, "shuffle": True, "then_draw_equal": True, "optional": False}]}]}
CARDS["OP04-049"] = {"abilities": [{"timing": "on_ko", "ops": [draw(1)]}]}
CARDS["OP04-050"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [trash_hand_cost(), draw(1)]}]}
CARDS["OP04-051"] = {"abilities": [{"timing": "on_play", "ops": [search(5, AKP, exclude_name="Who's.Who")]}]}
CARDS["OP04-052"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [rest_don_cost(2), draw(1)]},
    play_self_trigger(),
]}
CARDS["OP04-053"] = {"abilities": [{"timing": "on_event", "once": True, "require_don_attached_gte": 1, "ops": [
    draw(1), {"op": "hand_to_deck", "count": 1, "position": "bottom", "optional": False}]}],
    "notes": "Q&A: an Event's [Trigger] is not activating an Event."}
CARDS["OP04-054"] = {}
_OP04_055 = [
    {"op": "trash_hand", "count": 1, "owner": "self", "as_cost": True, "optional": True, "name_contains": "Ice Oni"},
    {"op": "return_to_bottom", "count": 1, "optional": False, "target_kind": "any_character", "cost_lte": 4, "as_cost": True},
    {"op": "play_from_hand", "count": 1, "optional": False, "card_type": "character", "from_zone": "trash", "name_contains": "Ice Oni"},
]
CARDS["OP04-055"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": _OP04_055}, activate_main_trigger()],
                     "notes": "Q&A: you may place your own Character; once paid, the [Ice Oni] play is mandatory."}
CARDS["OP04-056"] = {"abilities": [
    {"timing": "on_play", "ops": [to_bottom()]},
    {"timing": "trigger", "ops": [to_bottom(cost_lte=4)]},
]}
CARDS["OP04-057"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), to_bottom(cost_lte=1)]},
    {"timing": "trigger", "ops": [bounce(6)]},
]}

# ---------------------------------------------------------------- purple 059-076
CARDS["OP04-059"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "require_leader_trait": W7, "ops": [
    don_minus(1), kw_self("blocker", "turn")]}]}
CARDS["OP04-060"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(2), {"op": "add_life", "count": 1, "optional": True, "position": "top",
                                                                   "require_leader_trait": BW}]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [don_minus(1), draw(1), trash_own_hand(1)]},
]}
CARDS["OP04-061"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), gain_don(1, rested=True) | {"require_leader_trait": W7}]}]}
CARDS["OP04-062"] = {}
CARDS["OP04-063"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    don_minus(1), buff_battle(1000, require_leader_trait=W7)]}]}
CARDS["OP04-064"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1, rested=True), draw(1, require_don_field_gte=6)]},
    don_minus_trigger(2),
]}
CARDS["OP04-065"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": BW, "ops": [
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5,
         "duration": "until_opp_turn_end"}]},
    don_minus_trigger(1),
]}
CARDS["OP04-066"] = {"abilities": [{"timing": "on_play", "ops": [search(5, BW)]}, don_minus_trigger(1)]}
CARDS["OP04-067"] = {"keywords": ["blocker"], "abilities": [don_minus_trigger(1)]}
CARDS["OP04-068"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    don_minus(1), bounce(2, tk="opponent_character")]}]}
CARDS["OP04-069"] = {"abilities": [
    {"timing": "on_opponent_attack", "optional": True, "ops": [
        don_minus(1), {"op": "set_base_power", "target_kind": "self", "amount_from": "attacker_power", "duration": "turn", "optional": False}]},
    don_minus_trigger(1),
]}
CARDS["OP04-070"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [don_minus(1), debuff_opp(1000)]}]}
CARDS["OP04-071"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    don_minus(1), kw_self("blocker", "battle"), {"op": "buff_self", "amount": 1000, "duration": "battle"}]}]}
CARDS["OP04-072"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    don_minus(2), {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True}, ko_opp(cost_lte=4)]}]}
CARDS["OP04-073"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(),
        {"op": "trash", "target_kind": "own_character", "trait_contains": BW, "exclude_self": True, "as_cost": True, "optional": False},
        gain_don(1)]},
    play_self_trigger(),
]}
CARDS["OP04-074"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [don_minus(1), buff_battle(1000), rest_opp_char(cost_lte=4)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP04-075"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(6000), gain_don(1, rested=True) | {"require_life_lte": 2}]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP04-076"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [don_minus(1), buff_turn(1000)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}

# ---------------------------------------------------------------- black 077-096
CARDS["OP04-077"] = {"keywords": ["blocker"]}
CARDS["OP04-078"] = {}
CARDS["OP04-079"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    cost_down(4), mill(2), {"op": "ko", "count": 1, "optional": False, "target_kind": "own_character", "trait_contains": DR}]}],
    "notes": "Q&A: the mill and the K.O. of your own {Dressrosa} Character are mandatory."}
CARDS["OP04-080"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "allow_attack_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": DR}]}]}
CARDS["OP04-081"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 1, "ops": [{"op": "allow_attack_active", "target_kind": "self", "optional": False}]},
    {"timing": "when_attacking", "optional": True, "ops": [rest_leader_cost(), ko_opp(cost_lte=1), mill(2)]},
]}
CARDS["OP04-082"] = {"abilities": [
    *both_turns(ops=[{"op": "replace_leave", "trigger": "ko", "target": "self", "cost": "rest_own", "rest_leader_or_stage_name": "Corrida Coliseum",
                      "optional": True}]),
    {"timing": "on_play", "require_leader_name": "Rebecca", "ops": [ko_opp(cost_lte=1), mill(1)]},
], "notes": "Q&A: the mill is mandatory. The Leader condition covers the mill too (as in the OP04-033 Q&A; not stated for this card)."}
CARDS["OP04-083"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "cannot_be_ko", "target_kind": "own_character", "all": True, "any_source": True, "duration": "until_opp_turn_end"},
    draw(2), trash_own_hand(2)]}],
    "notes": "Q&A: only Characters on the field when this resolves."}
CARDS["OP04-084"] = {"abilities": [{"timing": "on_play", "ops": [
    search(3, "CP", card_type="character", cost_lte=2, exclude_name="Stussy", destination="play", reveal_adds=False, trash_rest=True,
           order_bottom=False)]}]}
_OP04_085 = [cost_down(2), mill(1)]
CARDS["OP04-085"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": DR, "ops": _OP04_085},
    {"timing": "when_attacking", "require_leader_trait": DR, "ops": _OP04_085},
], "notes": "Q&A: the mill is mandatory."}
CARDS["OP04-086"] = {"abilities": [{"timing": "on_ko", "on_ko_caused_by_battle": True, "require_don_attached_gte": 1, "ops": [draw(2), trash_own_hand(2)]}]}
CARDS["OP04-087"] = {}
CARDS["OP04-088"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [rest_leader_cost(), cost_down(4)]}]}
CARDS["OP04-089"] = {"keywords": ["blocker"]}
CARDS["OP04-090"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "allow_attack_active", "target_kind": "self", "optional": False}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "trash_to_bottom", "count": 7, "owner": "self", "card_type": "any", "as_cost": True},
        set_self_active(), {"op": "skip_untap", "target_kind": "self", "optional": False}]},
]}
CARDS["OP04-091"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_leader_cost(), ko_opp(cost_lte=1, require_leader_trait=DR), mill(2, require_leader_trait=DR)]}],
    "notes": "Q&A: the mill is mandatory. The Leader condition covers the mill too (as in the OP04-033 Q&A; not stated for this card)."}
CARDS["OP04-092"] = {"abilities": [{"timing": "on_play", "ops": [search(3, DR, exclude_name="Rebecca", trash_rest=True, order_bottom=False)]}]}
CARDS["OP04-093"] = {"abilities": [
    {"timing": "on_play", "ops": [
        buff_turn(6000, tk="own_character", trait_contains=DR),
        {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "own_character", "same_target_as_prior": True, "duration": "turn",
         "require_trash_gte": 15, "optional": False}]},
    {"timing": "trigger", "ops": [draw(3), trash_own_hand(2)]},
], "notes": "Q&A: this Event counts in the trash."}
CARDS["OP04-094"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(cost_lte=4, require_trash_lte=14), ko_opp(cost_lte=6, require_trash_gte=15)]},
    {"timing": "trigger", "optional": True, "ops": [rest_leader_cost(), ko_opp(cost_lte=5)]},
], "notes": "Q&A: this Event counts in the trash."}
CARDS["OP04-095"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000, require_trash_lte=14), buff_battle(4000, require_trash_gte=15)]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
], "notes": "Q&A: this Event counts in the trash; the +4000 goes to one card."}
CARDS["OP04-096"] = {"abilities": [{"timing": "your_turn", "require_leader_trait": DR, "ops": [
    {"op": "grant_keyword", "keyword": "rush_character", "all": True, "target_kind": "own_character", "trait_contains": DR,
     "duration": "permanent", "optional": False}]}]}

# ---------------------------------------------------------------- yellow 097-117
CARDS["OP04-097"] = {"abilities": [{"timing": "on_play", "ops": [
    opp_to_life(3, position="top", trait_contains="Animal|SMILE")]}]}
CARDS["OP04-098"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(WANO, count=2), {"op": "add_life", "count": 1, "optional": False, "position": "top", "require_life_lte": 1}]}]}
CARDS["OP04-099"] = {"also_named": ["Charlotte Linlin"], "abilities": [
    {"timing": "trigger", "require_life_lte": 1, "ops": [self_replay_from_trash()]}],
    "notes": "Q&A: Life is counted after this card left the Life area."}
CARDS["OP04-100"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "include_leader": True, "duration": "turn"}]}]}
CARDS["OP04-101"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "ops": [draw(1)]},
    {"timing": "trigger", "ops": [self_replay_from_trash(), ko_opp(cost_lte=2)]},
]}
CARDS["OP04-102"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    rest_don_cost(1),
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
    set_self_active()]}]}
CARDS["OP04-103"] = {"abilities": [{"timing": "on_play", "ops": [buff_turn(1000, trait_contains=WANO)]}, play_self_trigger()]}
CARDS["OP04-104"] = {"keywords": ["blocker"], "abilities": [trash_cost_trigger()]}
CARDS["OP04-105"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "require_trigger": True}, rest_opp_char(cost_lte=2)]}]}
CARDS["OP04-106"] = {"abilities": [
    *both_turns(require_don_attached_gte=1, require_life_less_than_opponent=True, ops=[{"op": "buff_self", "amount": 1000}]),
    trash_cost_trigger(),
]}
CARDS["OP04-107"] = {}
CARDS["OP04-108"] = {"abilities": [
    *both_turns(require_don_attached_gte=1, ops=[kw_self("banish")]),
    trash_cost_trigger(),
]}
CARDS["OP04-109"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), buff_turn(3000, trait_contains=WANO)]}]}
CARDS["OP04-110"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [opp_to_life(3)]}]}
CARDS["OP04-111"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "trash", "target_kind": "own_character", "trait_contains": "Homies", "exclude_self": True, "as_cost": True, "optional": True},
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "name_contains": "Charlotte Linlin"}]},
    play_self_trigger(),
], "notes": "Q&A: may trash another [Hera]."}
CARDS["OP04-112"] = {"abilities": [{"timing": "on_play", "ops": [
    ko_opp(cost_lte_total_life=True), {"op": "add_life", "count": 1, "optional": True, "position": "top", "require_life_lte": 1}]}]}
CARDS["OP04-113"] = {"abilities": [play_self_trigger()]}
CARDS["OP04-114"] = {}
CARDS["OP04-115"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
        {"op": "grant_keyword", "keyword": "double_attack", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": WANO,
         "duration": "turn"}]},
    {"timing": "trigger", "ops": [buff_turn(1000)]},
]}
CARDS["OP04-116"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(6000), ko_opp(cost_lte=2, require_total_life_lte=4)]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP04-117"] = {"abilities": [
    {"timing": "on_play", "ops": [opp_to_life(3)]},
    {"timing": "trigger", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
        {"op": "hand_to_life", "count": 1, "optional": True, "position": "top"}]},
]}
