"""OP-05 card scripts. Build with: python scripts/build_card_scripts.py op05"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-05"
CARDS = {}

RA = "Revolutionary Army"
DP = "Donquixote Pirates"
CD = "Celestial Dragons"
SI = "Sky Island"
BW = "Baroque Works"
KP = "Kid Pirates"
HP = "Heart Pirates"
SHC = "Straw Hat Crew"
DR = "Dressrosa"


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


def multicolor_trigger(cost=False):
    """[Trigger] (You may trash 1 card from your hand:) If your Leader is multicolored, play this card."""
    ops = [trash_hand_cost()] if cost else []
    ab = {"timing": "trigger", "require_leader_multicolor": True, "ops": [*ops, self_replay_from_trash()]}
    if cost:
        ab["optional"] = True
    return ab


def trash_to_own_bottom(n):
    return {"op": "trash_to_bottom", "count": n, "owner": "self", "card_type": "any", "as_cost": True}


def ko_opp_life():
    return ko_opp(cost_lte_opp_life=True)


def celestial_aura(amount):
    return {"abilities": [{"timing": "your_turn", "require_only_own_chars_trait": CD, "ops": [
        {"op": "static_reduce_opp_cost", "amount": -amount}]}],
        "notes": "Q&A: turns off at once when you have a non-{Celestial Dragons} Character (its [On Play] sees normal costs)."}


# ---------------------------------------------------------------- leaders
CARDS["OP05-001"] = {"abilities": [{"timing": "opponent_turn", "once": True, "require_don_attached_gte": 1, "ops": [
    {"op": "replace_leave", "trigger": "ko", "target": "own_filtered", "power_gte": 5000, "cost": "self_power_minus", "amount": -1000,
     "apply_to": "target", "optional": True}]}],
    "notes": "Power is checked when the K.O. would happen (Counter boosts count)."}
CARDS["OP05-002"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(RA),
    {"op": "buff", "amount": 3000, "count": 3, "optional": True, "target_kind": "own_character", "trait_contains": RA,
     "trait_or_trigger": True, "duration": "turn"}]}],
    "notes": "Q&A: cannot target the Leader; a negated Character has no [Trigger]."}
CARDS["OP05-022"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "require_hand_lte": 6, "ops": [
    {"op": "set_character_active", "count": 1, "target_kind": "leader", "optional": False}]}]}
CARDS["OP05-041"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [trash_hand_cost(), draw(1)]},
    {"timing": "when_attacking", "ops": [cost_down(1)]},
]}
CARDS["OP05-060"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "require_don_field_0_or_gte": 3, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": True, "as_cost": True}, gain_don(1)]}]}
CARDS["OP05-098"] = {"abilities": [{"timing": "opponent_turn", "once": True, "require_life_lte": 0, "on_life_leave": True,
                                    "on_life_leave_from": "self", "ops": [
    {"op": "add_life", "count": 1, "optional": False, "position": "top"}, trash_own_hand(1)]}],
    "notes": "Q&A: resolves after a [Trigger] from that Life card."}

# ---------------------------------------------------------------- red 003-021
CARDS["OP05-003"] = {"abilities": [{"timing": "your_turn", "require_other_own_char_power_gte": 7000, "ops": [kw_self("rush")]}],
                     "notes": "Q&A: checked continuously; losing it mid-battle does not stop the attack."}
CARDS["OP05-004"] = {"abilities": [{"timing": "activate_main", "once": True, "require_source_power_gte": 7000, "ops": [
    play_hand(trait_contains=RA, power_lte=5000, exclude_name="Emporio.Ivankov")]}]}
CARDS["OP05-005"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": RA, "ops": [debuff_opp(1000, tk="opponent_leader_or_character")]},
    {"timing": "when_attacking", "require_source_power_gte": 7000, "ops": [debuff_opp(1000, tk="opponent_leader_or_character")]},
]}
CARDS["OP05-006"] = {"abilities": [{"timing": "on_play", "require_leader_trait": RA, "ops": [debuff_opp(3000)]}]}
CARDS["OP05-007"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(count=2, total_power_lte=4000)]}]}
CARDS["OP05-008"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_attached_gte": 1, "ops": [
    {"op": "attach_don", "count": 2, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}]}],
    "notes": "Q&A: both DON!! go to the same card."}
CARDS["OP05-009"] = {"abilities": [{"timing": "on_play", "require_leader_power_lte": 0, "ops": [draw(1)]}]}
CARDS["OP05-010"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(power_lte=1000)]}]}
CARDS["OP05-011"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(power_lte=2000)]}, multicolor_trigger()]}
CARDS["OP05-012"] = {}
CARDS["OP05-013"] = {"keywords": ["blocker"]}
CARDS["OP05-014"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [debuff_opp(2000)]}]}
CARDS["OP05-015"] = {"abilities": [{"timing": "on_play", "ops": [search(5, RA, exclude_name="Belo Betty")]}]}
CARDS["OP05-016"] = {"abilities": [
    {"timing": "when_attacking", "require_source_power_gte": 7000, "ops": [{"op": "deny_blocker", "duration": "battle", "optional": False}]},
    multicolor_trigger(cost=True),
]}
CARDS["OP05-017"] = {"abilities": [
    {"timing": "when_attacking", "require_source_power_gte": 7000, "ops": [ko_opp(power_lte=3000)]},
    multicolor_trigger(cost=True),
]}
CARDS["OP05-018"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(3000), play_hand(trait_contains=RA, power_lte=5000)]},
    {"timing": "trigger", "ops": [play_hand(trait_contains=RA, power_lte=5000)]},
]}
CARDS["OP05-019"] = {"abilities": [
    {"timing": "on_play", "ops": [debuff_opp(4000), ko_opp(power_lte=0, require_life_lte=2)]},
    activate_main_trigger(),
], "notes": "Q&A: the K.O. may pick a different Character than the −4000."}
CARDS["OP05-020"] = {"abilities": [
    {"timing": "on_play", "ops": [buff_turn(2000), ko_opp(power_lte=2000)]},
    {"timing": "trigger", "ops": [buff_turn(1000)]},
]}
CARDS["OP05-021"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [trash_hand_cost(), search(3, RA)]}]}

# ---------------------------------------------------------------- green 023-040
CARDS["OP05-023"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    ko_opp(target_kind="opponent_character_rested", cost_lte=3)]}]}
CARDS["OP05-024"] = {"keywords": ["blocker"]}
CARDS["OP05-025"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [rest_opp_char(cost_lte=3)]}]}
CARDS["OP05-026"] = {"abilities": [{"timing": "when_attacking", "once": True, "optional": True, "require_don_attached_gte": 1, "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "own_character", "cost_gte": 3, "as_cost": True},
    {"op": "set_character_active", "target_kind": "self", "optional": False}]}]}
CARDS["OP05-027"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), rest_opp_char(cost_lte=3)]}]}
CARDS["OP05-028"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), ko_opp(target_kind="opponent_character_rested", cost_lte=2)]}]}
CARDS["OP05-029"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    dict(rest_don_cost(1), optional=True), rest_opp_char(cost_lte=6)]}]}
CARDS["OP05-030"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "ops": [
    {"op": "replace_leave", "trigger": "ko", "target": "own_filtered", "rested_only": True, "exclude_self": True, "cost": "trash_self",
     "optional": True}]}],
    "notes": "Q&A: trashing this is not a K.O."}
CARDS["OP05-031"] = {"abilities": [{"timing": "when_attacking", "once": True, "require_rested_own_chars_gte": 2, "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "cost_eq": 1, "rested_only": True}]}]}
CARDS["OP05-032"] = {"abilities": [
    {"timing": "end_of_your_turn", "optional": True, "ops": [dict(rest_don_cost(1), optional=True),
                                                             {"op": "set_character_active", "target_kind": "self", "optional": False}]},
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "ko", "target": "self", "cost": "rest_other_character",
                                 "rest_cost_gte": 3, "rest_exclude_name": "Pica", "optional": True}]),
], "notes": "Q&A: a cost-3+ Character being K.O.'d at the same time can be rested."}
CARDS["OP05-033"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), play_hand(trait_contains=DP, cost_lte=2)]}]}
CARDS["OP05-034"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), search(5, DP)]}]}
CARDS["OP05-035"] = {}
CARDS["OP05-036"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "ops": [rest_opp_char(cost_lte=4)]}]}
CARDS["OP05-037"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}
CARDS["OP05-038"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(4000),
        {"op": "trash_hand", "count": 1, "owner": "self", "optional": True},
        {"op": "active_don", "count": 3, "optional": True, "if_trashed": True}]},
    {"timing": "trigger", "ops": [{"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character",
                                   "cost_lte": 3}]},
], "notes": "Leaders have no cost; the [Trigger] treats the Leader as a valid target (no Q&A)."}
CARDS["OP05-039"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), ko_opp(target_kind="opponent_character_rested", cost_lte=3)]},
    {"timing": "trigger", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=5)]},
], "notes": "Q&A: K.O.ing the attacker ends the battle."}
CARDS["OP05-040"] = {"abilities": [
    *both_turns(require_leader_name="Donquixote Doflamingo", ops=[{"op": "prevent_refresh", "target_kind": "any_character", "cost_lte": 5}]),
    {"timing": "end_of_your_turn", "require_don_field_gte": 10, "ops": [
        {"op": "ko", "all": True, "target_kind": "any_character", "cost_lte": 5, "rested_only": True, "optional": False},
        {"op": "trash", "target_kind": "self", "optional": False}]},
], "notes": "Q&A: the End of Your Turn part works with any Leader."}

# ---------------------------------------------------------------- blue 042-059, 118
CARDS["OP05-042"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 7,
     "duration": "until_opp_turn_end"}]}]}
CARDS["OP05-043"] = {"abilities": [{"timing": "on_play", "require_leader_multicolor": True, "ops": [
    search(3, card_type="any", reveal_adds=False, order_bottom=False, to_top_or_bottom=True)]}]}
CARDS["OP05-044"] = {}
CARDS["OP05-045"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    trash_hand_cost(), to_bottom(cost_lte=2)]}]}
CARDS["OP05-046"] = {"abilities": [{"timing": "on_ko", "ops": [
    draw(1), {"op": "hand_to_deck", "count": 1, "position": "bottom", "optional": False, "owner": "self"}]}]}
CARDS["OP05-047"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "require_hand_lte": 3, "ops": [
    draw(1), {"op": "buff_self", "amount": 1000, "duration": "battle"}]}],
    "notes": "Q&A: with 4+ cards in hand neither part happens."}
CARDS["OP05-048"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [to_bottom(cost_lte=2)]}]}
CARDS["OP05-049"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [bounce(3)]}]}
CARDS["OP05-050"] = {"abilities": [{"timing": "on_play", "require_hand_lte": 5, "ops": [draw(1)]}]}
CARDS["OP05-051"] = {"abilities": [{"timing": "on_play", "ops": [to_bottom(cost_lte=4)]}]}
CARDS["OP05-052"] = {"keywords": ["blocker"]}
CARDS["OP05-053"] = {"abilities": [{"timing": "your_turn", "once": True, "trigger_on": "drew_by_effect", "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "turn"}]}]}
CARDS["OP05-054"] = {"abilities": [{"timing": "on_play", "ops": [
    draw(2), {"op": "hand_to_deck", "count": 2, "position": "bottom", "optional": False, "owner": "self"}]}]}
CARDS["OP05-055"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    search(5, max_add=0, to_top_or_bottom=True, reveal_adds=False, order_bottom=False)]}],
    "notes": "All 5 go to the top or all to the bottom, in any order (OP01-073 Q&A: they cannot be split)."}
CARDS["OP05-056"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "own_character", "exclude_self": True, "as_cost": True},
    draw(1)]}]}
CARDS["OP05-057"] = {"abilities": [
    {"timing": "on_play", "ops": [buff_turn(3000), to_bottom(cost_lte=2)]},
    {"timing": "trigger", "ops": [bounce(3)]},
]}
CARDS["OP05-058"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "owner_orders_bottom", "start": True}, {"op": "return_to_bottom", "all": True, "target_kind": "any_character", "cost_lte": 3, "optional": False}, {"op": "owner_orders_bottom"},
        {"op": "trash_hand_down_to", "hand_size": 5, "side": "both"}]},
    {"timing": "trigger", "ops": [{"op": "owner_orders_bottom", "start": True}, {"op": "return_to_bottom", "all": True, "target_kind": "any_character", "cost_lte": 2, "optional": False}, {"op": "owner_orders_bottom"}]},
], "notes": "Q&A: you trash first, then your opponent; each orders their own bottom cards."}
CARDS["OP05-059"] = {"abilities": [
    {"timing": "on_play", "require_leader_multicolor": True, "ops": [draw(1), bounce(5)]},
    {"timing": "trigger", "require_leader_multicolor": True, "ops": [draw(2)]},
]}
CARDS["OP05-118"] = {"abilities": [{"timing": "on_play", "require_opp_life_lte": 3, "ops": [draw(4)]}]}

# ---------------------------------------------------------------- purple 061-078, 119
CARDS["OP05-061"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_don_field_gte": 8, "ops": [
    rest_opp_char(cost_lte=4)]}]}
CARDS["OP05-062"] = {"abilities": both_turns(require_don_field_gte=10, ops=[kw_self("blocker")]),
                     "notes": "Q&A: checked continuously; this is not a card named [Nami]."}
CARDS["OP05-063"] = {"abilities": [{"timing": "on_play", "require_don_field_gte": 8, "ops": [ko_opp(cost_lte=3)]}]}
CARDS["OP05-064"] = {"abilities": [{"timing": "on_play", "ops": [search(5, KP, exclude_name="Killer")]}]}
CARDS["OP05-065"] = {}
CARDS["OP05-066"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "require_don_field_gte": 10, "ops": [
    {"op": "buff_self", "amount": 1000}]}]}
CARDS["OP05-067"] = {"abilities": [{"timing": "when_attacking", "require_life_lte": 3, "ops": [gain_don(1)]}]}
CARDS["OP05-068"] = {"abilities": [{"timing": "on_play", "require_don_field_gte": 8, "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SHC, "color": "purple",
     "power_lte": 6000}]}]}
CARDS["OP05-069"] = {"abilities": [{"timing": "when_attacking", "require_don_field_deficit_gte": 1, "ops": [search(5, HP)]}]}
CARDS["OP05-070"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_don_field_gte": 8, "ops": [
    kw_self("rush")]}]}
CARDS["OP05-071"] = {"abilities": [{"timing": "when_attacking", "require_don_field_deficit_gte": 1, "ops": [debuff_opp(2000)]}]}
CARDS["OP05-072"] = {"abilities": [{"timing": "on_play", "require_don_field_gte": 8, "ops": [debuff_opp(2000, count=2)]}]}
CARDS["OP05-073"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), gain_don(1, rested=True)]},
    {"timing": "trigger", "optional": True, "ops": [don_minus(1), self_replay_from_trash()]},
]}
CARDS["OP05-074"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [
    gain_don(1)]}]}
CARDS["OP05-075"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    don_minus(1), play_hand(trait_contains=BW, cost_lte=3)]}],
    "notes": "Q&A: a copy played this way cannot use its effect during the same attack."}
CARDS["OP05-076"] = {"abilities": [{"timing": "on_play", "ops": [search(3, trait_any=[SHC, KP, HP])]}, activate_main_trigger()]}
CARDS["OP05-077"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), debuff_opp(5000)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP05-078"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), buff_turn(5000, trait_contains=KP)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP05-119"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(10),
        {"op": "owner_orders_bottom", "start": True}, {"op": "return_to_bottom", "all": True, "target_kind": "own_character", "exclude_self": True, "optional": False}, {"op": "owner_orders_bottom"},
        {"op": "extra_turn"}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [dict(rest_don_cost(1), optional=True), gain_don(1)]},
]}

# ---------------------------------------------------------------- black 079-097
CARDS["OP05-079"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "opponent", "card_type": "any", "optional": False}]}],
    "notes": "Q&A: your opponent chooses the cards; with 2 or fewer, all are placed."}
CARDS["OP05-080"] = {"abilities": [{"timing": "when_attacking", "once": True, "optional": True, "ops": [
    {"op": "trash_to_deck_shuffle", "count": 20, "as_cost": True},
    {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "self", "duration": "battle"},
    {"op": "buff_self", "amount": 10000, "duration": "battle"}]}],
    "notes": "With more than 20 cards you choose which stay (or which go, whichever is fewer)."}
CARDS["OP05-081"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), cost_down(3)]}]}
CARDS["OP05-082"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    trash_to_own_bottom(2), {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "require_opp_hand_gte": 6}]}],
    "notes": "Q&A: you can pay the cost even if your opponent has 5 or fewer cards."}
CARDS["OP05-083"] = {}
CARDS["OP05-084"] = celestial_aura(4)
CARDS["OP05-085"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [mill(1)]}]}
CARDS["OP05-086"] = {"abilities": both_turns(require_trash_gte=10, ops=[kw_self("blocker")])}
CARDS["OP05-087"] = {"abilities": [{"timing": "when_attacking", "optional": True, "require_don_attached_gte": 1, "ops": [
    {"op": "ko", "count": 1, "optional": True, "target_kind": "own_character", "exclude_self": True, "as_cost": True},
    cost_down(5)]}],
    "notes": "Q&A: if that K.O. is prevented or replaced, no −5 cost."}
CARDS["OP05-088"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), trash_to_own_bottom(2),
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "color": "black", "cost_gte": 3, "cost_lte": 5}]}]}
CARDS["OP05-089"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True),
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "own_character", "exclude_self": True, "as_cost": True},
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "color": "black", "cost_eq": 1}]}]}
CARDS["OP05-090"] = {"keywords": ["blocker"], "abilities": [
    {"timing": t, "ops": [buff_turn(2000, tk="own_character", trait_contains=DR)]} for t in ("on_play", "on_ko")]}
CARDS["OP05-091"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "color": "black", "cost_gte": 3, "cost_lte": 7,
     "exclude_name": "Rebecca"},
    play_hand(color="black", cost_lte=3, as_rested=True)]}],
    "notes": "Q&A: the card just added can be played."}
CARDS["OP05-092"] = celestial_aura(6)
CARDS["OP05-093"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_to_own_bottom(3), ko_opp(cost_lte=2), ko_opp(cost_lte=1, exclude_prior_target=True)]}]}
CARDS["OP05-094"] = {"abilities": [
    {"timing": "on_play", "ops": [cost_down(3),
                                  {"op": "skip_untap", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_eq": 0}]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
]}
CARDS["OP05-095"] = {"abilities": [{"timing": "counter_event", "ops": [buff_battle(4000), ko_opp(cost_lte=4, require_trash_gte=15)]}]}
CARDS["OP05-096"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "choose_one", "chooser": "self", "options": [
            {"id": "ko", "label": "K.O. up to 1 of your opponent's Characters with a cost of 1 or less", "ops": [ko_opp(cost_lte=1)]},
            {"id": "hand", "label": "Return up to 1 of your opponent's Characters with a cost of 1 or less to the owner's hand",
             "ops": [bounce(1, tk="opponent_character")]},
            {"id": "life", "label": "Place up to 1 of your opponent's Characters with a cost of 1 or less on top or bottom of their Life face-up",
             "ops": [{"op": "place_on_life", "owner": "opponent", "target_kind": "opponent_character", "cost_lte": 1,
                      "position": "top_or_bottom", "face": "up", "optional": True}]}]},
        draw(1, require_chars_trait=CD, require_chars_trait_gte=1)]},
    {"timing": "trigger", "ops": [{"op": "choose_one", "chooser": "self", "options": [
        {"id": "ko", "label": "K.O. up to 1 of your opponent's Characters with a cost of 6 or less", "ops": [ko_opp(cost_lte=6)]},
        {"id": "hand", "label": "Return up to 1 of your opponent's Characters with a cost of 6 or less to the owner's hand",
         "ops": [bounce(6, tk="opponent_character")]}]}]},
]}
CARDS["OP05-097"] = {"abilities": [{"timing": "hand_cost", "require_your_turn": True, "ops": [
    {"op": "hand_cost_reduce", "amount": -1, "trait_contains": CD, "cost_gte": 2}]}]}

# ---------------------------------------------------------------- yellow 099-117
CARDS["OP05-099"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "choose_one", "chooser": "opponent", "options": [
        {"id": "life", "label": "Trash 1 card from the top of your Life cards", "require_opp_life_gte": 1, "ops": [
            {"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": False}]},
        {"id": "power", "label": "Your opponent gives up to 1 of your Leader or Character cards −2000 power", "ops": [
            debuff_opp(2000, tk="opponent_leader_or_character")]}]}]}]}
CARDS["OP05-100"] = {"keywords": ["rush"], "abilities": both_turns(once=True, require_no_name_on_field="Monkey.D.Luffy", ops=[
    {"op": "replace_leave", "trigger": "leave", "target": "self", "cost": "trash_life", "life_position": "top", "optional": True}]),
    "notes": "Q&A: also works against your own effects; [Rush] stays even with a [Monkey.D.Luffy] Character."}
CARDS["OP05-101"] = {"abilities": [
    *both_turns(require_life_lte=2, ops=[{"op": "buff_self", "amount": 1000}]),
    {"timing": "on_play", "ops": [search(5, name_contains="Holly"), play_hand(name_contains="Holly")]},
], "notes": "Q&A: a [Holly] already in hand can be played even if none was revealed."}
CARDS["OP05-102"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp_life()]}]}
CARDS["OP05-103"] = {"abilities": [{"timing": "on_play", "require_own_name_contains": "Hotori", "require_own_name_gte": 1, "ops": [ko_opp_life()]}]}
CARDS["OP05-104"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "own_stage", "as_cost": True}, draw(1), trash_own_hand(1)]}]}
CARDS["OP05-105"] = {"abilities": [{"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]}]}
CARDS["OP05-106"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, SI, exclude_name="Shura")]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}
CARDS["OP05-107"] = {"abilities": [{"timing": "your_turn", "once": True, "trigger_on": "life_to_own_hand", "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "turn"}]}],
    "notes": "Q&A: a [Trigger] card added to hand does not count."}
CARDS["OP05-108"] = {}
CARDS["OP05-109"] = {"abilities": [{"timing": "on_trigger", "once": True, "ops": [draw(2), trash_own_hand(2)]}],
                     "notes": "Q&A: your opponent's [Trigger] also counts."}
CARDS["OP05-110"] = {}
CARDS["OP05-111"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    dict(play_hand(name_contains="Kotori"), as_cost=True),
    {"op": "place_on_life", "owner": "opponent", "target_kind": "opponent_character", "cost_lte": 3, "position": "top_or_bottom",
     "face": "up", "optional": True}]}]}
CARDS["OP05-112"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [play_hand(trait_contains=SI, cost_eq=1)]}]}
CARDS["OP05-113"] = {"keywords": ["blocker"]}
CARDS["OP05-114"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "buff", "amount": 2000, "optional": False, "same_target_as_prior": True, "require_opp_life_lte": 2, "duration": "battle"}]},
    {"timing": "trigger", "ops": [ko_opp_life()]},
]}
CARDS["OP05-115"] = {"abilities": [
    {"timing": "on_play", "ops": [buff_turn(3000), rest_opp_char(cost_lte=4, require_life_lte=1)]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(count=2), {"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
]}
CARDS["OP05-116"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp_life()]}, activate_main_trigger()]}
CARDS["OP05-117"] = {"abilities": [{"timing": "on_play", "ops": [search(5, SI)]}]}
