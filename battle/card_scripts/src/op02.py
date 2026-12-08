"""OP-02 card scripts. Build with: python scripts/build_card_scripts.py op02"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-02"
CARDS = {}

WB = "Whitebeard Pirates"
WANO = "Land of Wano"
FILM = "FILM"
SHC = "Straw Hat Crew"
MINKS = "Minks"
ID = "Impel Down"
NEWGATE = "Edward.Newgate"


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def draw_to(n):
    return {"op": "draw", "until_hand_size": n}


def trash_own_hand(n=1, **kw):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False, **kw}


def trash_up_to(n):
    return {"op": "trash_hand", "count": n, "any_number": True, "optional": True, "owner": "self"}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def to_bottom(tk="any_character", count=1, **kw):
    return {"op": "return_to_bottom", "count": count, "optional": True, "target_kind": tk, **kw}


def bounce(cost_lte, tk="any_character"):
    return {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": tk, "cost_lte": cost_lte}


def cost_down(amount, count=1, **kw):
    return {"op": "reduce_cost", "amount": -amount, "count": count, "optional": True, "target_kind": "opponent_character", "duration": "turn",
            **kw}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def play_self_trigger(**kw):
    return {"timing": "trigger", "ops": [self_replay_from_trash()], **kw}


def don_minus_trigger(n=1):
    return {"timing": "trigger", "optional": True, "ops": [don_minus(n), self_replay_from_trash()]}


def ko_rested(cost_lte, count=1):
    return ko_opp(count=count, target_kind="opponent_character_rested", cost_lte=cost_lte)


def active(n, **kw):
    return {"op": "active_don", "count": n, "optional": True, **kw}


def opp_returns_don(n):
    """「Your opponent returns N DON!! cards from their field」: the opponent picks (Q&A, given DON!! too)."""
    return {"op": "return_don", "count": n, "owner": "opponent"}


def opp_don_trigger():
    return {"timing": "trigger", "require_opp_don_field_gte": 6, "ops": [opp_returns_don(1)]}


def zero_cost_gate():
    """「if there is a Character with a cost of 0」 (either side)."""
    return {"require_field_char_cost_eq": 0}


def film_or_shc(cost_lte):
    return play_hand(trait_contains=f"{FILM}|{SHC}", cost_lte=cost_lte)


# ---------------------------------------------------------------- leaders
CARDS["OP02-001"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}]}],
    "notes": "Q&A: with no Life cards nothing happens (you do not lose)."}
CARDS["OP02-002"] = {"abilities": [{"timing": "your_turn", "trigger_on": "own_don_given", "ops": [cost_down(1, cost_lte=7)]}],
                     "notes": "Q&A: also when DON!! is given by an effect; the cost is checked after earlier reductions."}
CARDS["OP02-025"] = {"abilities": [{"timing": "activate_main", "once": True, "require_chars_lte": 1, "ops": [
    {"op": "hand_cost_reduce", "amount": -1, "next_only": True, "trait_contains": WANO, "cost_gte": 3, "card_type": "character"}]}],
    "notes": "Q&A: the reduction waits for the next qualifying {Land of Wano} Character played from hand this turn."}
CARDS["OP02-026"] = {"abilities": both_turns(once=True, on_own_play_character=True, require_play_no_base_effect_from_hand=True,
                                              require_chars_lte=3, ops=[active(2)]),
                     "notes": "Q&A: the Character count includes the one just played; usable in the opponent's turn."}
CARDS["OP02-049"] = {"abilities": [{"timing": "end_of_your_turn", "require_hand_lte": 0, "ops": [draw(2)]}]}
CARDS["OP02-071"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [
    {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "turn", "optional": False}]}],
    "notes": "Q&A: returning several DON!! at once gives +1000 once."}
CARDS["OP02-072"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    don_minus(4), ko_opp(cost_lte=3), {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "turn", "optional": False}]}]}
CARDS["OP02-093"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_attached_gte": 1, "ops": [
    cost_down(1), {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "turn", "optional": False, **zero_cost_gate()}]}],
    "notes": "Q&A: +1000 once, whichever Character has cost 0."}

# ---------------------------------------------------------------- red 003-024
CARDS["OP02-003"] = {}
CARDS["OP02-004"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "leader", "duration": "until_opp_turn_end"},
        {"op": "cannot_take_life"}]},
    {"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [ko_opp(power_lte=3000)]},
]}
CARDS["OP02-005"] = {"abilities": [{"timing": "on_play", "ops": [search(5, card_type="character", color="red", cost_eq=1)]}]}
CARDS["OP02-006"] = {}
CARDS["OP02-007"] = {}
CARDS["OP02-008"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_life_lte": 2, "require_leader_trait": WB,
                                    "ops": [kw_self("rush")]}]}
CARDS["OP02-009"] = {"abilities": [{"timing": "on_play", "require_leader_trait": WB, "ops": [
    debuff_opp(4000), {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}]}],
    "notes": "Q&A: adding the Life card is mandatory, even without giving −4000."}
CARDS["OP02-010"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    play_hand(color="red", cost_eq=1, exclude_name="Dogura")]}]}
CARDS["OP02-011"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(power_lte=3000)]}]}
CARDS["OP02-012"] = {"keywords": ["blocker"]}
CARDS["OP02-013"] = {"abilities": [{"timing": "on_play", "ops": [
    debuff_opp(3000, count=2), {**kw_self("rush", "turn"), "require_leader_trait": WB}]}],
    "notes": "Q&A: two different Characters; [Rush] does not depend on giving −3000."}
CARDS["OP02-014"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "allow_attack_active", "target_kind": "self", "optional": False}]}]}
CARDS["OP02-015"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    buff_turn(3000, tk="own_character", color="red", cost_eq=1)]}]}
CARDS["OP02-016"] = {"abilities": [{"timing": "on_play", "ops": [buff_turn(3000, tk="own_character", color="red", cost_eq=1)]}]}
CARDS["OP02-017"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [ko_opp(power_lte=2000)]}]}
CARDS["OP02-018"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [
    trash_hand_cost(trait=WB), self_replay_from_trash(as_rested=True, require_life_lte=2)]}],
    "notes": "Q&A: played without power changes it had before."}
CARDS["OP02-019"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": WB, "optional": False}]}]}
CARDS["OP02-020"] = {}
CARDS["OP02-021"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": WB, "ops": [ko_opp(power_lte=3000)]},
    {"timing": "trigger", "ops": [debuff_opp(3000, tk="opponent_leader_or_character")]},
]}
CARDS["OP02-022"] = {"abilities": [{"timing": "on_play", "ops": [search(5, WB, card_type="character")]}, activate_main_trigger()]}
CARDS["OP02-023"] = {"abilities": [
    {"timing": "on_play", "require_life_lte": 3, "ops": [{"op": "cannot_take_life"}]},
    {"timing": "trigger", "ops": [buff_turn(1000, tk="leader")]},
], "notes": "Q&A: with 4 or more Life cards nothing happens."}
CARDS["OP02-024"] = {"abilities": [
    {"timing": "your_turn", "require_life_lte": 1, "ops": [
        {"op": "buff", "amount": 2000, "all": True, "target_kind": "own_character", "trait_contains": WB, "optional": False},
        {"op": "buff", "amount": 2000, "target_kind": "leader", "require_leader_name": NEWGATE, "optional": False}]},
    play_self_trigger(),
], "notes": "Q&A: a [Edward.Newgate] Character (all have a {Whitebeard Pirates} type) gets +2000 once, not +4000."}

# ---------------------------------------------------------------- green 027-048
CARDS["OP02-027"] = {"abilities": both_turns(require_all_don_rested=True, ops=[
    {"op": "cannot_be_removed", "target_kind": "self", "optional": False}]),
    "notes": "Q&A: also stops return to hand or deck; DON!! given to cards do not count."}
CARDS["OP02-028"] = {}
CARDS["OP02-029"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [active(1)]}]}
CARDS["OP02-030"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        rest_don_cost(3), {"op": "set_character_active", "count": 1, "target_kind": "self", "optional": False}]},
    {"timing": "on_ko", "ops": [
        play_hand(from_zone="deck", color="green", trait_contains=WANO, cost_eq=3), {"op": "shuffle_deck"}]},
], "notes": "Q&A: cost exactly 3; the shuffle is mandatory."}
CARDS["OP02-031"] = {"abilities": both_turns(require_own_name_on_field="Kouzuki Oden", ops=[kw_self("blocker")])}
CARDS["OP02-032"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_don_cost(2), {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": MINKS,
                       "cost_lte": 5}]}]}
CARDS["OP02-033"] = {}
CARDS["OP02-034"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [rest_opp_char(cost_lte=2)]}]}
CARDS["OP02-035"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    rest_don_cost(1), {"op": "return_to_hand", "target_kind": "self", "as_cost": True, "optional": False}, play_hand(cost_eq=3)]}],
    "notes": "Q&A: cost exactly 3."}
_OP02_036 = [rest_don_cost(1), search(3, FILM, exclude_name="Nami")]
CARDS["OP02-036"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": _OP02_036},
    {"timing": "when_attacking", "optional": True, "ops": _OP02_036},
]}
CARDS["OP02-037"] = {"abilities": [{"timing": "on_play", "ops": [film_or_shc(2)]}]}
CARDS["OP02-038"] = {"keywords": ["blocker"]}
CARDS["OP02-039"] = {}
CARDS["OP02-040"] = {"abilities": [{"timing": "on_play", "ops": [film_or_shc(3)]}]}
CARDS["OP02-041"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [film_or_shc(4)]}]}
CARDS["OP02-042"] = {"also_named": ["Kouzuki Oden"], "abilities": [{"timing": "on_play", "ops": [rest_opp_char(cost_lte=6)]}]}
CARDS["OP02-043"] = {}
CARDS["OP02-044"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(trait_contains=MINKS, cost_lte=3, exclude_name="Wanda")]}]}
CARDS["OP02-045"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(6000), play_hand(cost_lte=3, require_no_effect=True)]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=5)]},
], "notes": "[Trigger]: a Leader has no cost, so only Characters with a cost of 5 or less can be chosen."}
CARDS["OP02-046"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_rested(4)]},
    {"timing": "trigger", "ops": [play_hand(cost_lte=4, require_no_effect=True)]},
]}
CARDS["OP02-047"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(cost_lte=4)]},
    {"timing": "trigger", "ops": [ko_rested(3)]},
]}
CARDS["OP02-048"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    trash_hand_cost(trait=WANO), active(1)]}]}

# ---------------------------------------------------------------- blue 050-070
CARDS["OP02-050"] = {"keywords": ["blocker"], "abilities": both_turns(require_hand_lte=1, ops=[{"op": "buff_self", "amount": 2000}])}
CARDS["OP02-051"] = {"abilities": [{"timing": "on_play", "ops": [draw_to(3), play_hand(color="blue", trait_contains=ID, cost_lte=6)]}],
                     "notes": "Q&A: with 3 or more cards you draw nothing and keep them all."}
CARDS["OP02-052"] = {"abilities": [{"timing": "on_play", "require_own_name_on_field": "Mohji", "ops": [draw(2), trash_own_hand(1)]}]}
CARDS["OP02-053"] = {}
CARDS["OP02-054"] = {}
CARDS["OP02-055"] = {}
CARDS["OP02-056"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "look_deck", "count": 3, "position": "top_or_bottom"}]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
        trash_hand_cost(), to_bottom(tk="opponent_character", cost_lte=1)]},
]}
CARDS["OP02-057"] = {"abilities": [{"timing": "on_play", "ops": [search(2, "The Seven Warlords of the Sea", to_top_or_bottom=True)]}]}
CARDS["OP02-058"] = {"abilities": [{"timing": "on_play", "ops": [search(5, ID, color="blue", exclude_name="Buggy")]}]}
CARDS["OP02-059"] = {"abilities": [{"timing": "when_attacking", "ops": [draw(1), trash_own_hand(1), trash_up_to(3)]}],
                     "notes": "Q&A: you may trash 0 cards for the last part."}
CARDS["OP02-060"] = {}
CARDS["OP02-061"] = {"abilities": [{"timing": "when_attacking", "require_hand_lte": 1, "ops": [
    {"op": "deny_blocker", "duration": "battle", "cost_lte": 5, "optional": False}]}]}
_OP02_062 = [trash_hand_cost(count=2), bounce(4), kw_self("double_attack", "turn")]
CARDS["OP02-062"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": _OP02_062},
    {"timing": "when_attacking", "optional": True, "ops": _OP02_062},
], "notes": "Q&A: you may return your own Character, or none, and still gain [Double Attack]."}
CARDS["OP02-063"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "event", "color": "blue", "cost_eq": 1}]}]}
CARDS["OP02-064"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    trash_hand_cost(), to_bottom(cost_lte=2), {"op": "battle_end_self_bottom"}]}],
    "notes": "Q&A: not placed at the bottom if it left the field during the battle."}
CARDS["OP02-065"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "optional": True, "ops": [
    trash_hand_cost(), {"op": "set_character_active", "count": 1, "target_kind": "self", "optional": False}]}]}
CARDS["OP02-066"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(count=2), draw(2, require_leader_trait=ID)]},
    {"timing": "trigger", "ops": [draw(2)]},
], "notes": "Q&A: the cost can be paid without an {Impel Down} Leader (no draw). 'Up to 2' is modelled as drawing 2."}
CARDS["OP02-067"] = {"abilities": [{"timing": "on_play", "ops": [bounce(4)]}, activate_main_trigger()]}
CARDS["OP02-068"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
    {"timing": "trigger", "ops": [bounce(2)]},
]}
CARDS["OP02-069"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(6000), draw_to(2)]},
    {"timing": "trigger", "ops": [bounce(7)]},
], "notes": "Q&A: this Event has left the hand when counting."}
_IVANKOV = {"require_leader_name": "Emporio.Ivankov"}
CARDS["OP02-070"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True,
                                    "ops": [draw(1, **_IVANKOV), {**trash_own_hand(1), **_IVANKOV}, {**trash_up_to(3), **_IVANKOV}]}],
                     "notes": "Q&A: usable without [Emporio.Ivankov] (it only rests)."}

# ---------------------------------------------------------------- purple 073-092, 120
CARDS["OP02-073"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(trait_contains="Jailer Beast")]}]}
CARDS["OP02-074"] = {"abilities": both_turns(ops=[
    {"op": "grant_keyword", "keyword": "blocker", "all": True, "target_kind": "own_character", "name_contains": "Blugori",
     "duration": "permanent", "optional": False}])}
CARDS["OP02-075"] = {"abilities": [don_minus_trigger(1)]}
CARDS["OP02-076"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), ko_opp(cost_lte=1)]}]}
CARDS["OP02-077"] = {}
CARDS["OP02-078"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(2), play_hand(trait_contains="SMILE", cost_lte=3, exclude_name="Daifugo")]}]}
CARDS["OP02-079"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), rest_opp_char(cost_lte=4)]}]}
CARDS["OP02-080"] = {}
CARDS["OP02-081"] = {"keywords": ["blocker"]}
CARDS["OP02-082"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    don_minus(8), {"op": "buff_self", "amount": 792000, "duration": "turn"}]}]}
CARDS["OP02-083"] = {"abilities": [{"timing": "on_play", "ops": [search(5, ID, color="purple", exclude_name="Hannyabal")]}]}
CARDS["OP02-084"] = {}
CARDS["OP02-085"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), opp_returns_don(1)]},
    {"timing": "on_ko", "require_opponent_turn": True, "ops": [opp_returns_don(2)]},
], "notes": "Q&A: the opponent chooses which DON!! (given DON!! too)."}
_ID_DON = [gain_don(1, rested=True)]
CARDS["OP02-086"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "require_leader_trait": ID, "ops": _ID_DON}]}
CARDS["OP02-087"] = {"keywords": ["double_attack"], "abilities": [{"timing": "on_ko", "require_leader_trait": ID, "ops": _ID_DON}]}
CARDS["OP02-088"] = {}
CARDS["OP02-089"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [don_minus(1), debuff_opp(3000, tk="opponent_leader_or_character", count=2)]},
    opp_don_trigger(),
], "notes": "Q&A: two different cards (Leader and/or Characters)."}
CARDS["OP02-090"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), debuff_opp(3000)]}, opp_don_trigger()]}
CARDS["OP02-091"] = {"abilities": [{"timing": "on_play", "ops": [gain_don(1)]}, opp_don_trigger()]}
CARDS["OP02-092"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [trash_hand_cost(), search(3, ID)]}]}
CARDS["OP02-120"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(2), {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_leader_or_character", "duration": "until_opp_turn_end",
                   "optional": False}]}],
    "notes": "Q&A: only the cards on the field when it resolves."}

# ---------------------------------------------------------------- black 094-119, 121
CARDS["OP02-094"] = {"abilities": [{"timing": "on_ko", "on_ko_caused_by_battle": True, "once": True, "require_don_attached_gte": 1,
                                    "require_your_turn": True, "ops": [{"op": "set_character_active", "count": 1, "target_kind": "self",
                                                                        "optional": False}]}]}
CARDS["OP02-095"] = {"abilities": both_turns(**zero_cost_gate(), ops=[kw_self("banish")])}
CARDS["OP02-096"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1)]},
    {"timing": "when_attacking", "ops": [cost_down(4)]},
]}
CARDS["OP02-097"] = {}
CARDS["OP02-098"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_opp(cost_lte=3)]}]}
CARDS["OP02-099"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_opp(cost_lte=5)]}]}
CARDS["OP02-100"] = {"abilities": both_turns(require_own_name_on_field="Fullbody", ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["OP02-101"] = {"abilities": [{"timing": "when_attacking", **zero_cost_gate(), "ops": [
    {"op": "deny_blocker", "duration": "battle", "cost_lte": 5, "optional": False}]}]}
CARDS["OP02-102"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_be_ko", "target_kind": "self", "any_source": True, "optional": False}]),
    {"timing": "when_attacking", **zero_cost_gate(), "ops": [{"op": "buff_self", "amount": 2000, "duration": "battle"}]},
], "notes": "Q&A: +2000 once, however many Characters have cost 0."}
CARDS["OP02-103"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [cost_down(2)]}]}
CARDS["OP02-104"] = {"abilities": [play_self_trigger()]}
CARDS["OP02-105"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [cost_down(3)]}]}
CARDS["OP02-106"] = {"abilities": [{"timing": "on_play", "ops": [cost_down(2)]}]}
CARDS["OP02-107"] = {}
CARDS["OP02-108"] = {"keywords": ["blocker"]}
CARDS["OP02-109"] = {}
CARDS["OP02-110"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "ops": [
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6, "duration": "turn"}]}],
    "notes": "Q&A: the chosen Character cannot attack this turn even if it is set active later."}
CARDS["OP02-111"] = {"abilities": [{"timing": "when_attacking", "require_own_name_on_field": "Jango", "ops": [
    {"op": "buff_self", "amount": 3000, "duration": "battle"}]}]}
CARDS["OP02-112"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [cost_down(1), buff_turn(1000)]}],
                     "notes": "Q&A: the +1000 works without an opponent's Character."}
CARDS["OP02-113"] = {"abilities": [
    {"timing": "when_attacking", "ops": [cost_down(2), {"op": "buff_self", "amount": 2000, "duration": "battle", **zero_cost_gate()}]},
    play_self_trigger(),
]}
CARDS["OP02-114"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "ops": [
    {"op": "buff_self", "amount": 1000}, {"op": "cannot_be_ko", "target_kind": "self", "any_source": True, "optional": False}]}]}
CARDS["OP02-115"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [ko_opp(cost_eq=0)]}]}
CARDS["OP02-116"] = {}
CARDS["OP02-117"] = {"abilities": [
    {"timing": "on_play", "ops": [cost_down(5)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3)]},
]}
CARDS["OP02-118"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [
        trash_hand_cost(),
        {"op": "cannot_be_ko", "optional": True, "target_kind": "own_character", "duration": "battle"}]},
    {"timing": "trigger", "ops": [ko_opp(target_kind="opponent_stage", cost_lte=3)]},
]}
CARDS["OP02-119"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(cost_lte=1)]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
]}
CARDS["OP02-121"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "static_reduce_opp_cost", "amount": -5}]},
    {"timing": "on_play", "ops": [ko_opp(cost_eq=0)]},
], "notes": "Q&A: field only; the cost returns when this Character leaves."}
