"""ST-01 to ST-10 starter deck card scripts. Build with: python scripts/build_card_scripts.py st01_10"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "ST-01..ST-10"
CARDS = {}

SHC = "Straw Hat Crew"
SN = "Supernovas"
FILM = "FILM"
AKP = "Animal Kingdom Pirates"
LINLIN = "Charlotte Linlin"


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


def active(n=1, **kw):
    return {"op": "active_don", "count": n, "optional": True, **kw}


def leader_buff(amount, duration="turn", **kw):
    return {"op": "buff", "amount": amount, "target_kind": "leader", "duration": duration, "optional": False, **kw}


def cost_down(amount, **kw):
    return {"op": "reduce_cost", "amount": -amount, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn", **kw}


def life_cost(position="top_or_bottom"):
    return {"op": "life_to_hand", "count": 1, "position": position, "owner": "self", "as_cost": True, "optional": True}


def add_life_top():
    return {"op": "add_life", "count": 1, "optional": True, "position": "top"}


def look_life():
    return {"op": "reorder_life", "owner": "self_or_opponent", "look_top": True, "count": 1, "optional": True}


def rest_self_cost():
    return {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True}


def activate(timing="on_play"):
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": timing}]}


def play_self_trigger(**kw):
    return {"timing": "trigger", "ops": [self_replay_from_trash()], **kw}


def look_top_or_bottom(n=3):
    return {"op": "look_deck", "count": n, "position": "top_or_bottom"}


def static_kw(kw, **gates):
    return both_turns(**gates, ops=[kw_self(kw)])


# Opponent picks (ST07-010 / ST07-015): the options run as the card owner, so "opponent" is the player who picks.
_LINLIN_CHOICE = {"op": "choose_one", "chooser": "opponent", "optional": False, "options": [
    {"id": "life", "label": "Trash 1 card from the top of your Life cards",
     "ops": [{"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": False}]},
    {"id": "add", "label": "Your opponent adds 1 card from the top of their deck to the top of their Life cards",
     "ops": [{"op": "add_life", "count": 1, "optional": False, "position": "top"}]}]}

# ================================================================ ST-01 Straw Hat Crew (red)
CARDS["ST01-001"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested(1)]}]}
CARDS["ST01-002"] = {"abilities": [
    {"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [
        {"op": "deny_blocker", "duration": "battle", "power_gte": 5000, "optional": False}]},
    play_self_trigger(),
]}
CARDS["ST01-003"] = {}
CARDS["ST01-004"] = {"abilities": static_kw("rush", require_don_attached_gte=2)}
CARDS["ST01-005"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "exclude_self": True,
     "duration": "turn"}]}]}
CARDS["ST01-006"] = {"keywords": ["blocker"]}
CARDS["ST01-007"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested(1)]}]}
CARDS["ST01-008"] = {}
CARDS["ST01-009"] = {}
CARDS["ST01-010"] = {}
CARDS["ST01-011"] = {"abilities": [{"timing": "on_play", "ops": [give_rested(2)]}],
                     "notes": "Both DON!! cards go to the same card."}
CARDS["ST01-012"] = {"keywords": ["rush"], "abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [
    {"op": "deny_blocker", "duration": "battle", "optional": False}]}]}
CARDS["ST01-013"] = {"abilities": don_x_buff(1, 1000)}
CARDS["ST01-014"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(3000)]},
    {"timing": "trigger", "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": False, "target_kind": "own_leader_or_character", "duration": "turn"}]},
]}
CARDS["ST01-015"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(power_lte=6000)]},
    activate(),
]}
CARDS["ST01-016"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 0, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": SHC,
         "duration": "turn"},
        {"op": "deny_blocker", "duration": "turn", "when_buffed_card_attacks": True, "optional": False}]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3, require_blocker=True)]},
], "notes": "The selection is a +0 buff so the Blocker lock follows that card. The [Trigger] K.O. is not 'up to', but a K.O. with no legal target does nothing."}
CARDS["ST01-017"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": SHC,
     "duration": "turn"}]}]}

# ================================================================ ST-02 Worst Generation (green)
CARDS["ST02-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    rest_don_cost(3), trash_hand_cost(),
    {"op": "set_character_active", "target_kind": "leader", "optional": False}]}]}
CARDS["ST02-002"] = {}
CARDS["ST02-003"] = {"abilities": both_turns(require_don_attached_gte=1, require_chars_gte=3, ops=[{"op": "buff_self", "amount": 2000}]),
                     "notes": "This Character counts toward the 3."}
CARDS["ST02-004"] = {"keywords": ["blocker"]}
CARDS["ST02-005"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=3)]},
    play_self_trigger(),
]}
CARDS["ST02-006"] = {}
CARDS["ST02-007"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_don_cost(1), search(5, SN)]}]}
CARDS["ST02-008"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "rest_don", "count": 1, "owner": "opponent", "optional": True}]}]}
CARDS["ST02-009"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": f"{SN}|Heart Pirates",
     "cost_lte": 5}]}]}
CARDS["ST02-010"] = {"abilities": [{"timing": "your_turn", "on_battle_end_vs_char": True, "once": True, "require_don_attached_gte": 1, "ops": [
    {"op": "set_character_active", "target_kind": "self", "optional": False}]}],
    "notes": "Set active at the end of that battle (not mid-battle); the result is the same unless it leaves the field."}
CARDS["ST02-011"] = {}
CARDS["ST02-012"] = {}
CARDS["ST02-013"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "set_character_active", "target_kind": "self", "optional": False}]}]}
CARDS["ST02-014"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_source_rested": True, "ops": [
    {"op": "buff_all_own", "amount": 1000, "trait_contains": f"{SN}|Navy", "include_leader": True}]}]}
CARDS["ST02-015"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000), active(1)]},
    {"timing": "trigger", "ops": [active(2)]},
]}
CARDS["ST02-016"] = {"abilities": [{"timing": "counter_event", "ops": [buff_battle(4000), active(1)]}]}
CARDS["ST02-017"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(target_kind="opponent_character")]},
    {"timing": "trigger", "ops": [play_hand(trait_contains=SN, cost_lte=2)]},
], "notes": "[Trigger] plays a Supernovas Character; a card that cannot be played does nothing."}

# ================================================================ ST-03 The Seven Warlords of the Sea (blue)
CARDS["ST03-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [don_minus(4), bounce(5)]}]}
CARDS["ST03-002"] = {}
CARDS["ST03-003"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "require_don_attached_gte": 1, "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 2}]}]}
CARDS["ST03-004"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character",
     "trait_contains": "The Seven Warlords of the Sea|Thriller Bark Pirates", "cost_lte": 4, "exclude_name": "Gecko Moria"}]}]}
CARDS["ST03-005"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [draw(2), trash_own_hand(2)]}]}
CARDS["ST03-006"] = {}
CARDS["ST03-007"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_attached_gte": 1, "optional": True, "ops": [
    rest_don_cost(2),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "deck", "name_contains": "Pacifista",
     "cost_lte": 4},
    {"op": "shuffle_deck"}]}]}
CARDS["ST03-008"] = {"keywords": ["blocker"]}
CARDS["ST03-009"] = {"abilities": [{"timing": "on_play", "ops": [bounce(7)]}]}
CARDS["ST03-010"] = {"abilities": [{"timing": "on_play", "ops": [look_top_or_bottom(3)]}, play_self_trigger()]}
CARDS["ST03-011"] = {}
CARDS["ST03-012"] = {}
CARDS["ST03-013"] = {"keywords": ["blocker"], "abilities": [play_self_trigger()]}
CARDS["ST03-014"] = {"abilities": [{"timing": "on_play", "ops": [bounce(3)]}]}
CARDS["ST03-015"] = {"abilities": [{"timing": "on_play", "ops": [bounce(7)]}, activate()]}
CARDS["ST03-016"] = {"abilities": [{"timing": "counter_event", "ops": [bounce(3)]}, activate("counter_event")]}
CARDS["ST03-017"] = {"abilities": [{"timing": "counter_event", "ops": [buff_battle(4000), draw(1, require_hand_lte=3)]}]}

# ================================================================ ST-04 Animal Kingdom Pirates (purple)
CARDS["ST04-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(7), {"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": True}]}],
    "notes": "The opponent's top Life card is trashed."}
CARDS["ST04-002"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), play_hand(name_contains="Page One", cost_lte=4)]}]}
CARDS["ST04-003"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(5), ko_opp(cost_lte=6), kw_self("rush", "turn")]}]}
CARDS["ST04-004"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), ko_opp(cost_lte=4)]}]}
CARDS["ST04-005"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), draw(2), trash_own_hand(1)]}]}
CARDS["ST04-006"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), draw(1)]}]}
CARDS["ST04-007"] = {}
CARDS["ST04-008"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), gain_don(1)]}]}
CARDS["ST04-009"] = {}
CARDS["ST04-010"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), ko_opp(cost_lte=3)]}, play_self_trigger()]}
CARDS["ST04-011"] = {"keywords": ["blocker"]}
CARDS["ST04-012"] = {}
CARDS["ST04-013"] = {}
CARDS["ST04-014"] = {"abilities": [{"timing": "on_play", "ops": [draw(1), gain_don(1)]}, activate()]}
CARDS["ST04-015"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(cost_lte=6), gain_don(1)]},
    {"timing": "trigger", "ops": [gain_don(1, optional=False)]},
]}
CARDS["ST04-016"] = {"abilities": [{"timing": "counter_event", "optional": True, "ops": [don_minus(1), buff_battle(4000)]}]}
CARDS["ST04-017"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    gain_don(1, rested=True) | {"require_leader_trait": AKP}]}],
    "notes": "The Stage can be rested without the Leader condition; nothing happens then."}

# ================================================================ ST-05 FILM (purple)
CARDS["ST05-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(3),
    {"op": "buff", "amount": 2000, "all": True, "target_kind": "own_character", "trait_contains": FILM, "duration": "turn", "optional": False}]}]}
CARDS["ST05-002"] = {"abilities": [{"timing": "on_play", "ops": [gain_don(1, rested=True)]}]}
CARDS["ST05-003"] = {"keywords": ["blocker"]}
CARDS["ST05-004"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "optional": True, "ops": [
    don_minus(1), rest_opp_char(target_kind="opponent_character", cost_lte=5)]}]}
CARDS["ST05-005"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    rest_self_cost(), trash_hand_cost(FILM),
    {"op": "gain_don", "count": 2, "optional": False, "as_rested": True, "require_don_field_deficit_gte": 1}]}],
    "notes": "The cost can be paid without the DON!! condition; nothing happens then."}
CARDS["ST05-006"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [don_minus(2), draw(2)]}]}
CARDS["ST05-007"] = {}
CARDS["ST05-008"] = {"abilities": both_turns(require_don_field_gte=8, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["ST05-009"] = {"abilities": [play_self_trigger()]}
CARDS["ST05-010"] = {"abilities": [
    *both_turns(require_battling_char_attribute="Strike", ops=[{"op": "buff_self", "amount": 3000}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [don_minus(1), {"op": "buff_self", "amount": 2000, "duration": "turn"}]},
], "notes": "The +3000 is modelled for the battle against the <Strike> Character; the card says it lasts the rest of the turn."}
CARDS["ST05-011"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(4), rest_opp_char(2, target_kind="opponent_character", cost_lte=6), kw_self("double_attack", "turn")]}]}
CARDS["ST05-012"] = {}
CARDS["ST05-013"] = {}
CARDS["ST05-014"] = {"abilities": [{"timing": "on_play", "ops": [search(5, FILM, exclude_name="Buena Festa")]}]}
CARDS["ST05-015"] = {}
CARDS["ST05-016"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(2), ko_opp(cost_lte=5)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["ST05-017"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(4000, trait_contains=FILM),
        {"op": "cannot_be_ko", "target_kind": "own_character", "battle_only": True, "duration": "turn", "same_target_as_buffed": True,
         "optional": False},
        {"op": "cannot_be_ko", "target_kind": "own_character", "same_target_as_buffed": True, "optional": False}]},
    {"timing": "trigger", "ops": [gain_don(1)]},
], "notes": "Protection covers battle and the opponent's effects for the rest of the turn."}

# ================================================================ ST-06 Navy (black)
CARDS["ST06-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    rest_don_cost(3), trash_hand_cost(), ko_opp(cost_eq=0)]}]}
CARDS["ST06-002"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_opp(cost_eq=0)]}]}
CARDS["ST06-003"] = {}
CARDS["ST06-004"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_be_ko", "target_kind": "self", "any_source": True, "optional": False}]),
    *static_kw("double_attack", require_don_attached_gte=1, require_field_char_cost_eq=0),
], "notes": "Effects of your own cards cannot K.O. it either."}
CARDS["ST06-005"] = {"abilities": [{"timing": "when_attacking", "ops": [cost_down(4)]}]}
CARDS["ST06-006"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [cost_down(2)]}]}
CARDS["ST06-007"] = {"keywords": ["blocker"]}
CARDS["ST06-008"] = {"abilities": [{"timing": "on_play", "ops": [cost_down(4)]}]}
CARDS["ST06-009"] = {}
CARDS["ST06-010"] = {"abilities": [{"timing": "on_play", "ops": [cost_down(3)]}]}
CARDS["ST06-011"] = {}
CARDS["ST06-012"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_hand_cost(), rest_self_cost(), ko_opp(cost_lte=4)]}]}
CARDS["ST06-013"] = {}
CARDS["ST06-014"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), ko_opp(target_kind="opponent_character_active", cost_lte=3)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=4)]},
]}
CARDS["ST06-015"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), cost_down(2)]},
    {"timing": "trigger", "ops": [{"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}]},
]}
CARDS["ST06-016"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000)]},
    {"timing": "trigger", "ops": [
        draw(1),
        {"op": "cannot_be_ko", "target_kind": "own_character", "all": True, "battle_only": True, "duration": "turn", "optional": False},
        {"op": "cannot_be_ko", "target_kind": "own_character", "all": True, "optional": False}]},
], "notes": "Covers the Characters on the field when it resolves, against battle and the opponent's effects."}
CARDS["ST06-017"] = {"abilities": [
    {"timing": "on_play", "ops": [cost_down(1)]},
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [cost_down(1, require_leader_trait="Navy")]},
]}

# ================================================================ ST-07 Big Mom Pirates (yellow)
CARDS["ST07-001"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "optional": True, "ops": [
    life_cost(), {"op": "hand_to_life", "count": 1, "optional": True, "position": "top", "require_life_lte": 2}]}]}
CARDS["ST07-002"] = {}
CARDS["ST07-003"] = {"abilities": [{"timing": "on_play", "ops": [
    look_life(), kw_self("rush", "turn") | {"require_life_less_than_opponent": True}]}]}
CARDS["ST07-004"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    life_cost(), kw_self("banish", "battle"), {"op": "buff_self", "amount": 1000, "duration": "battle"}]}]}
CARDS["ST07-005"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    life_cost(), add_life_top()]}]}
CARDS["ST07-006"] = {}
CARDS["ST07-007"] = {"keywords": ["blocker"], "abilities": [play_self_trigger()]}
CARDS["ST07-008"] = {"abilities": [{"timing": "on_play", "ops": [look_life()]}]}
CARDS["ST07-009"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "ops": [rest_self_cost(), life_cost(), ko_opp(cost_lte=3)]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]},
]}
CARDS["ST07-010"] = {"abilities": [{"timing": "on_play", "ops": [dict(_LINLIN_CHOICE)]}]}
CARDS["ST07-011"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "grant_keyword", "keyword": "banish", "count": 1, "optional": True, "target_kind": "own_leader_or_character",
         "name_contains": LINLIN, "duration": "turn"}]},
    play_self_trigger(),
]}
CARDS["ST07-012"] = {}
CARDS["ST07-013"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "grant_keyword", "keyword": "double_attack", "count": 1, "optional": True, "target_kind": "own_leader_or_character",
         "name_contains": LINLIN, "duration": "turn"}]},
    play_self_trigger(),
]}
CARDS["ST07-014"] = {}
CARDS["ST07-015"] = {"abilities": [{"timing": "on_play", "ops": [dict(_LINLIN_CHOICE)]}, activate()]}
CARDS["ST07-016"] = {"abilities": [
    {"timing": "counter_event", "ops": [look_life(), buff_battle(2000)]},
    {"timing": "trigger", "ops": [draw(1), look_life()]},
]}
CARDS["ST07-017"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        life_cost(),
        {"op": "place_on_life", "count": 1, "optional": True, "target_kind": "own_character", "cost_eq": 3, "owner": "card_owner",
         "position": "top", "face": "up"}]},
    play_self_trigger(),
]}

# ================================================================ ST-08 Monkey.D.Luffy (black)
CARDS["ST08-001"] = {"abilities": [{"timing": "your_turn", "on_any_ko": True, "ops": [give_rested(1, tk="leader")]}],
                     "notes": "Either player's Character."}
CARDS["ST08-002"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "vs_leader_only": True, "optional": False}]),
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [cost_down(2)]},
]}
CARDS["ST08-003"] = {}
CARDS["ST08-004"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [ko_opp(cost_lte=2)]}]}
CARDS["ST08-005"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), {"op": "ko", "all": True, "target_kind": "any_character", "cost_lte": 1, "optional": False}]}],
    "notes": "Both players' Characters."}
CARDS["ST08-006"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [cost_down(4)]}]}
CARDS["ST08-007"] = {"keywords": ["blocker"], "abilities": [play_self_trigger()]}
CARDS["ST08-008"] = {"abilities": [{"timing": "on_play", "ops": [cost_down(2)]}]}
CARDS["ST08-009"] = {"abilities": [{"timing": "on_play", "require_field_char_cost_eq": 0, "ops": [draw(1)]}],
                     "notes": "Either player's Character."}
CARDS["ST08-010"] = {}
CARDS["ST08-011"] = {}
CARDS["ST08-012"] = {}
CARDS["ST08-013"] = {"abilities": [*both_turns(on_battle_end_vs_char=True, require_don_attached_gte=1, ops=[
    {"op": "choose_one", "chooser": "self", "optional": False, "options": [
        {"id": "ko", "label": "K.O. the Character this Character battled, then K.O. this Character", "ops": [
            {"op": "ko", "count": 1, "optional": False, "target": "battled_opponent"},
            {"op": "ko", "count": 1, "optional": False, "target": "battled_self"}]},
        {"id": "skip", "label": "Do not K.O.", "ops": []}]}])],
    "notes": "Works whether it attacked or was attacked. If that Character cannot be K.O.'d, this Character is still K.O.'d (simplified)."}
CARDS["ST08-014"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [life_cost("top"), cost_down(7)]},
    {"timing": "trigger", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "color": "black", "cost_lte": 2}]},
]}
CARDS["ST08-015"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(cost_lte=2)]}, {"timing": "trigger", "ops": [draw(1)]}]}

# ================================================================ ST-09 Yamato (yellow)
CARDS["ST09-001"] = {"abilities": [{"timing": "opponent_turn", "require_don_attached_gte": 1, "require_life_lte": 2, "ops": [
    {"op": "buff_self", "amount": 1000}]}]}
CARDS["ST09-002"] = {"abilities": [{"timing": "trigger", "ops": [
    rest_opp_char(target_kind="opponent_character", cost_lte=2), {"op": "trigger_card_to_hand"}]}]}
CARDS["ST09-003"] = {}
CARDS["ST09-004"] = {"abilities": both_turns(require_don_attached_gte=1, require_life_lte=2, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["ST09-005"] = {"abilities": [
    *static_kw("double_attack", require_don_attached_gte=1),
    {"timing": "on_ko", "optional": True, "ops": [trash_hand_cost(count=2), add_life_top()]},
]}
CARDS["ST09-006"] = {}
CARDS["ST09-007"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "optional": True, "ops": [
    life_cost(), {"op": "buff_self", "amount": 4000, "duration": "battle"}]}]}
CARDS["ST09-008"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    life_cost(), play_hand(color="yellow", trait_contains="Land of Wano", cost_lte=4)]}]}
CARDS["ST09-009"] = {"abilities": [{"timing": "trigger", "ops": [ko_opp(cost_lte=1), {"op": "trigger_card_to_hand"}]}]}
CARDS["ST09-010"] = {"abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "ko", "target": "self", "cost": "trash_life", "life_position": "top_or_bottom", "optional": True}])}
CARDS["ST09-011"] = {}
CARDS["ST09-012"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    life_cost(), {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["ST09-013"] = {}
CARDS["ST09-014"] = {"abilities": [
    {"timing": "counter_event", "require_life_lte": 2, "ops": [debuff_opp(3000, tk="opponent_leader_or_character")]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(count=2), add_life_top()]},
]}
CARDS["ST09-015"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(4000),
        {"op": "place_on_life", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 3, "owner": "card_owner",
         "position": "top_or_bottom", "face": "up", "require_life_lte": 2}]},
    {"timing": "trigger", "ops": [draw(1)]},
]}

# ================================================================ ST-10 The Three Captains (red/purple)
CARDS["ST10-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(3),
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "power_lte": 3000},
    play_hand(cost_lte=4)]}]}
CARDS["ST10-002"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_field_0_or_gte": 8, "ops": [gain_don(1)]}]}
CARDS["ST10-003"] = {"abilities": [
    {"timing": "your_turn", "require_life_gte": 4, "ops": [{"op": "buff_self", "amount": -1000}]},
    {"timing": "when_attacking", "optional": True, "ops": [don_minus(1), {"op": "buff_self", "amount": 2000, "duration": "turn"}]},
]}
CARDS["ST10-004"] = {"abilities": [{"timing": "on_play", "require_opp_char_power_gte": 5000, "ops": [kw_self("rush", "turn")]}]}
CARDS["ST10-005"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [debuff_opp(2000)]}]}
CARDS["ST10-006"] = {"keywords": ["rush"], "abilities": [{"timing": "your_turn", "on_opp_blocker": True, "once": True, "ops": [
    ko_opp(power_lte=8000)]}]}
CARDS["ST10-007"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [
    ko_opp(target_kind="opponent_character_rested", cost_lte=3)]}]}
CARDS["ST10-008"] = {"abilities": [{"timing": "on_play", "require_don_field_lte": 3, "ops": [gain_don(2, rested=True)]}]}
CARDS["ST10-009"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_don_cost(1), gain_don(1)]}]}
CARDS["ST10-010"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), {"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False, "chooser": "random", "require_opp_hand_gte": 7}]}],
    "notes": "You choose from the opponent's face-down hand (modelled as random), as in the OP03-078 Q&A."}
CARDS["ST10-011"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["ST10-012"] = {"abilities": [{"timing": t, "require_don_field_deficit_gte": 1, "ops": [gain_don(1, rested=True)]}
                                   for t in ("on_play", "when_attacking")]}
CARDS["ST10-013"] = {"abilities": [{"timing": t, "optional": True, "ops": [
    don_minus(1), leader_buff(1000, "until_opp_turn_end")]} for t in ("on_play", "when_attacking")]}
CARDS["ST10-014"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_don_returned", "once": True, "ops": [draw(1), trash_own_hand(1)]}]}
CARDS["ST10-015"] = {"abilities": [{"timing": "counter_event", "ops": [buff_battle(2000), ko_opp(power_lte=2000)]}]}
CARDS["ST10-016"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(power_lte=7000)]},
    {"timing": "trigger", "ops": [leader_buff(1000, "until_own_next_turn_end")]},
]}
CARDS["ST10-017"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=2), gain_don(1, rested=True)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
