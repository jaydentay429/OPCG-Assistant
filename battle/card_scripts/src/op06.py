"""OP-06 card scripts. Build with: python scripts/build_card_scripts.py op06"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-06"
CARDS = {}

FILM = "FILM"
RA = "Revolutionary Army"
FM = "Fish-Man"
NFP = "New Fish-Man Pirates"
NAVY = "Navy"
G66 = "GERMA 66"
VF = "The Vinsmoke Family"
TBP = "Thriller Bark Pirates"
WANO = "Land of Wano"
SHW = "Shandian Warrior"


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def trash_own_hand(n=1, **kw):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False, **kw}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def play_trash(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash", **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def mill(n, **kw):
    return {"op": "trash_deck_top", "count": n, **kw}


def life_to_hand(**kw):
    return {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False, **kw}


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def to_bottom(tk="any_character", count=1, **kw):
    return {"op": "return_to_bottom", "count": count, "optional": True, "target_kind": tk, **kw}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def opp_life_trigger():
    """[Trigger] If your opponent has 3 or less Life cards, play this card."""
    return {"timing": "trigger", "require_opp_life_lte": 3, "ops": [self_replay_from_trash()]}


def own_life_trigger():
    return {"timing": "trigger", "require_life_lte": 2, "ops": [self_replay_from_trash()]}


def stage_bottom_cost():
    """You may place 1 Stage with a cost of 1 at the bottom of the owner's deck (either player's Stage, Q&A)."""
    return {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_stage", "cost_eq": 1, "as_cost": True}


def vinsmoke_swap(name, cost):
    return {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
        don_minus(1), trash_self_cost(),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand_or_trash",
         "name_contains": name, "cost_eq": cost, "require_leader_trait": G66}]}]}


DEFICIT0 = {"require_don_field_deficit_gte": 0}

# ---------------------------------------------------------------- leaders
CARDS["OP06-001"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    trash_hand_cost(FILM), debuff_opp(2000), gain_don(1, rested=True)]}]}
CARDS["OP06-020"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character_active", "cost_lte": 3, "include_don": True},
    {"op": "cannot_take_life"}]}],
    "notes": "The cost-3 limit applies to Characters; any active DON!! can be rested."}
CARDS["OP06-021"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": "rest", "label": "Rest up to 1 of your opponent's Characters with a cost of 4 or less", "ops": [rest_opp_char(cost_lte=4)]},
        {"id": "cost", "label": "Give up to 1 of your opponent's Characters −1 cost during this turn", "ops": [
            {"op": "reduce_cost", "amount": -1, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}]}]}
CARDS["OP06-022"] = {"keywords": ["double_attack"], "abilities": [{"timing": "activate_main", "once": True, "require_opp_life_lte": 3, "ops": [
    {"op": "attach_don", "count": 2, "optional": True, "from_rested": True, "target_kind": "own_character"}]}]}
CARDS["OP06-042"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [draw(1)]}],
                     "notes": "Q&A: works for any DON!! returned to the DON!! deck during your turn."}
CARDS["OP06-080"] = {"abilities": [{"timing": "when_attacking", "optional": True, "require_don_attached_gte": 1, "ops": [
    dict(rest_don_cost(2), optional=True), trash_hand_cost(), mill(2), play_trash(trait_contains=TBP, cost_lte=4)]}],
    "notes": "Q&A: a Character trashed by this effect can be played."}

# ---------------------------------------------------------------- red 002-019
CARDS["OP06-002"] = {"abilities": both_turns(require_source_power_gte=7000, ops=[kw_self("banish")])}
CARDS["OP06-003"] = {"abilities": [{"timing": "on_play", "ops": [
    search(3, RA, card_type="character", power_lte=5000, destination="play", reveal_adds=False)]}]}
CARDS["OP06-004"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(name_contains="Lily Carnation")]}]}
CARDS["OP06-005"] = {}
CARDS["OP06-006"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "buff_self", "amount": 1000, "duration": "until_opp_turn_end"},
    {"op": "trash", "target_kind": "own_character", "trait_contains": FILM, "optional": False, "at_end_of_turn": True}]}],
    "notes": "Q&A: a {FILM} Character must be trashed at the end of the turn (this one or another)."}
CARDS["OP06-007"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(power_lte=10000)]}]}
CARDS["OP06-008"] = {}
CARDS["OP06-009"] = {"keywords": ["blocker"], "abilities": [
    {"timing": t, "once": True, "once_tag": "shuraiya", "ops": [{"op": "set_power_equal_opponent_leader"}]}
    for t in ("when_attacking", "on_block")],
    "notes": "Lasts until the start of your next turn; later boosts (e.g. Counters) still add."}
CARDS["OP06-010"] = {"abilities": both_turns(require_leader_trait=FILM, ops=[kw_self("blocker")])}
CARDS["OP06-011"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Uta", "as_cost": True},
    {"op": "buff_self", "amount": 5000, "duration": "turn"}]}]}
CARDS["OP06-012"] = {"abilities": both_turns(require_opp_char_base_power_gte=6000, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["OP06-013"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, FILM)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
], "notes": "Q&A: the [Trigger] does not play this card."}
CARDS["OP06-014"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    {"op": "trash_hand", "count": 20, "any_number": True, "optional": True, "as_cost": True, "owner": "self", "trait_contains": FILM},
    buff_battle(1000, per_last_trashed=True)]}],
    "notes": "Q&A: all the power goes to one card."}
CARDS["OP06-015"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "trash", "target_kind": "own_character", "power_gte": 6000, "as_cost": True, "optional": True},
    play_trash(trait_contains=FILM, power_gte=2000, power_lte=5000, as_rested=True)]}]}
CARDS["OP06-016"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_bottom", "target_kind": "self", "as_cost": True, "optional": True}, debuff_opp(3000)]}]}
CARDS["OP06-017"] = {"abilities": [
    {"timing": t, "optional": True, "ops": [life_to_hand(as_cost=True, optional=True), buff_turn(3000)]}
    for t in ("on_play", "counter_event")]}
CARDS["OP06-018"] = {"abilities": [
    {"timing": "on_play", "ops": [buff_turn(3000), buff_turn(1000, require_opp_char_power_gte=7000)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=5000)]},
], "notes": "Q&A: the +3000 and +1000 may go to different cards."}
CARDS["OP06-019"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(power_lte=5000)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=4000)]},
]}

# ---------------------------------------------------------------- green 023-041, 118
CARDS["OP06-023"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(),
        {"op": "deny_attack", "target_kind": "leader", "rested_only": True, "duration": "until_opp_turn_end", "optional": True}]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
], "notes": "Q&A: the Leader still becomes active, but cannot attack."}
CARDS["OP06-024"] = {"abilities": [{"timing": "on_play", "require_leader_trait": NFP, "ops": [
    play_hand(trait_contains=FM, cost_lte=4), life_to_hand()]}],
    "notes": "Q&A: the Life card is added even if no Character is played. The Leader condition is read as covering both parts."}
CARDS["OP06-025"] = {"abilities": [{"timing": "on_play", "ops": [search(4, f"{FM}|Merfolk", exclude_name="Camie")]}]}
CARDS["OP06-026"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "attribute": "Slash", "cost_lte": 4},
    {"op": "cannot_attack_leader"}]}],
    "notes": "Q&A: none of your cards can attack the opponent's Leader this turn."}
CARDS["OP06-027"] = {"abilities": [{"timing": "on_ko", "ops": [rest_opp_char(cost_lte=3)]}]}
CARDS["OP06-028"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_leader_trait": NFP, "ops": [
    {"op": "active_don", "count": 1, "optional": True}, {"op": "buff_self", "amount": 1000, "duration": "turn"}, life_to_hand()]}],
    "notes": "Q&A: the Life card is added even if no DON!! is set active."}
CARDS["OP06-029"] = {"abilities": [{"timing": "when_attacking", "once": True, "require_don_attached_gte": 1, "require_leader_trait": NFP, "ops": [
    {"op": "set_character_active", "target_kind": "self", "optional": False}, {"op": "buff_self", "amount": 1000, "duration": "turn"},
    life_to_hand()]}]}
CARDS["OP06-030"] = {"abilities": [{"timing": "when_attacking", "require_leader_trait": NFP, "ops": [
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "duration": "until_opp_turn_end", "optional": False},
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}, life_to_hand()]}]}
CARDS["OP06-031"] = {"abilities": [{"timing": "trigger", "ops": [play_hand(trait_contains=f"{FM}|Merfolk", cost_lte=3)]}]}
CARDS["OP06-032"] = {"keywords": ["blocker"]}
CARDS["OP06-033"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": "fishman", "label": "Trash 1 {Fish-Man} type card from your hand", "ops": [
            trash_hand_cost(FM), ko_opp(target_kind="opponent_character_rested")]},
        {"id": "ark_hand", "label": "Trash 1 [The Ark Noah] from your hand", "ops": [
            dict(trash_hand_cost(), name_contains="The Ark Noah"), ko_opp(target_kind="opponent_character_rested")]},
        {"id": "ark_field", "label": "Trash 1 [The Ark Noah] from your field", "ops": [
            {"op": "trash", "target_kind": "own_stage", "name_contains": "The Ark Noah", "as_cost": True, "optional": True},
            ko_opp(target_kind="opponent_character_rested")]}]}]}]}
CARDS["OP06-034"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    rest_opp_char(cost_lte=4), {"op": "buff_self", "amount": 1000, "duration": "turn"}, life_to_hand()]}]}
CARDS["OP06-035"] = {"keywords": ["rush"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "rest_opponent_char_or_don", "count": 2, "optional": True}, life_to_hand()]}],
    "notes": "Q&A: the Life card is added even if nothing is rested."}
CARDS["OP06-036"] = {"abilities": [
    {"timing": t, "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=4)]} for t in ("on_play", "on_ko")]}
CARDS["OP06-037"] = {}
CARDS["OP06-038"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000), buff_battle(2000, same_target_as_prior=True, optional=False, require_rested_cards_gte=8)]},
    {"timing": "trigger", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=3)]},
]}
CARDS["OP06-039"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "self", "options": [
        {"id": "rest", "label": "Rest up to 1 of your opponent's Characters with a cost of 6 or less", "ops": [rest_opp_char(cost_lte=6)]},
        {"id": "ko", "label": "K.O. up to 1 of your opponent's rested Characters with a cost of 6 or less", "ops": [
            ko_opp(target_kind="opponent_character_rested", cost_lte=6)]}]}]},
    activate_main_trigger(),
]}
CARDS["OP06-040"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(count=2, target_kind="opponent_character_rested", cost_lte=3)]},
    activate_main_trigger(),
]}
CARDS["OP06-041"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "rest_character", "all": True, "target_kind": "opponent_character", "optional": False}]},
    {"timing": "trigger", "ops": [self_replay_from_trash(from_zone="hand", card_type="stage")]},
]}
CARDS["OP06-118"] = {"abilities": [
    {"timing": "when_attacking", "once": True, "once_tag": "zoro_attack", "optional": True, "ops": [
        dict(rest_don_cost(1), optional=True), {"op": "set_character_active", "target_kind": "self", "optional": False}]},
    {"timing": "activate_main", "once": True, "once_tag": "zoro_main", "optional": True, "ops": [
        dict(rest_don_cost(2), optional=True), {"op": "set_character_active", "target_kind": "self", "optional": False}]},
], "notes": "Q&A: if [When Attacking] is skipped on the first attack, it can be used on a later one."}

# ---------------------------------------------------------------- blue 043-059, 119
CARDS["OP06-043"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(), to_bottom(cost_lte=2, as_cost=True), {"op": "buff_self", "amount": 3000, "duration": "turn"}]}],
    "notes": "Q&A: cannot be activated without a Character with a cost of 2 or less on either field."}
CARDS["OP06-044"] = {"abilities": [{"timing": "on_opp_event", "once": True, "require_your_turn": True, "ops": [
    {"op": "opponent_hand_to_bottom", "count": 1, "optional": False}]}]}
CARDS["OP06-045"] = {"abilities": [{"timing": "on_play", "ops": [
    draw(2), {"op": "hand_to_deck", "count": 2, "position": "bottom", "optional": False}]}]}
CARDS["OP06-046"] = {"abilities": [{"timing": "on_play", "ops": [to_bottom(cost_lte=2)]}]}
CARDS["OP06-047"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "opp_hand_reshuffle", "draw": 5}]}]}
CARDS["OP06-048"] = {"abilities": [
    {"timing": "your_turn", "on_opp_blocker": True, "optional": True, "require_leader_trait": "East Blue", "ops": [mill(4)]},
    {"timing": "on_opp_event", "require_your_turn": True, "optional": True, "require_leader_trait": "East Blue", "ops": [mill(4)]},
], "notes": "Q&A: not on an opponent's Event [Trigger]."}
CARDS["OP06-049"] = {}
CARDS["OP06-050"] = {"abilities": [{"timing": "on_play", "ops": [search(5, NAVY, exclude_name="Tashigi")]}]}
CARDS["OP06-051"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(count=2),
    {"op": "return_to_hand", "count": 1, "optional": False, "target_kind": "opponent_character", "chooser": "opponent"}]}],
    "notes": "Q&A: your opponent chooses the Character."}
CARDS["OP06-052"] = {"abilities": both_turns(require_don_attached_gte=1, require_hand_lte=4, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["OP06-053"] = {"abilities": [{"timing": "on_ko", "ops": [to_bottom(cost_lte=2)]}]}
CARDS["OP06-054"] = {"abilities": both_turns(require_hand_lte=5, ops=[kw_self("blocker")])}
CARDS["OP06-055"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "require_hand_lte": 4, "ops": [
    {"op": "deny_blocker", "duration": "battle", "optional": False}]}]}
CARDS["OP06-056"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "owner_orders_bottom", "start": True},
        to_bottom("opponent_character", cost_lte=2), to_bottom("opponent_character", cost_lte=1), {"op": "owner_orders_bottom"}]},
    activate_main_trigger(),
]}
CARDS["OP06-057"] = {"abilities": [
    {"timing": "on_play", "ops": [
        buff_turn(1000),
        search(1, card_type="character", cost_eq=2, destination="play", reveal_adds=False, order_bottom=False, to_top_or_bottom=True)]},
    {"timing": "trigger", "ops": [play_hand(cost_eq=2)]},
]}
CARDS["OP06-058"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "owner_orders_bottom", "start": True}, to_bottom(count=2, cost_lte=6), {"op": "owner_orders_bottom"}]},
    {"timing": "trigger", "ops": [to_bottom(cost_lte=5)]},
]}
CARDS["OP06-059"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_turn(1000), draw(1)]},
    {"timing": "trigger", "ops": [search(5, max_add=0, to_top_or_bottom=True, reveal_adds=False, order_bottom=False)]},
]}
CARDS["OP06-119"] = {"abilities": [{"timing": "on_play", "ops": [
    search(1, card_type="character", cost_lte=9, exclude_name="Sanji", destination="play", reveal_adds=False)]}]}

# ---------------------------------------------------------------- purple 060-079
CARDS["OP06-060"] = vinsmoke_swap("Vinsmoke Ichiji", 7)
CARDS["OP06-061"] = {"abilities": [{"timing": "on_play", **DEFICIT0, "ops": [debuff_opp(2000), kw_self("rush", "turn")]}],
                     "notes": "Q&A: both effects stay this turn even if the DON!! counts change."}
CARDS["OP06-062"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(1), trash_hand_cost(count=2),
        play_trash(count=4, trait_contains=G66, power_lte=4000, different_names=True)]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        don_minus(1), {"op": "rest_don", "count": 1, "owner": "opponent", "optional": True}]},
]}
CARDS["OP06-063"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "trait_contains": VF, "power_lte": 4000,
     "require_don_field_deficit_gte": 0}]}]}
CARDS["OP06-064"] = vinsmoke_swap("Vinsmoke Niji", 5)
CARDS["OP06-065"] = {"abilities": [{"timing": "on_play", **DEFICIT0, "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "ko", "label": "K.O. up to 1 of your opponent's Characters with a cost of 2 or less", "ops": [ko_opp(cost_lte=2)]},
    {"id": "bounce", "label": "Return up to 1 of your opponent's Characters with a cost of 4 or less to the owner's hand", "ops": [
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4}]}]}]}]}
CARDS["OP06-066"] = vinsmoke_swap("Vinsmoke Yonji", 4)
CARDS["OP06-067"] = {"keywords": ["blocker"], "abilities": both_turns(**DEFICIT0, ops=[{"op": "buff_self", "amount": 1000}])}
CARDS["OP06-068"] = vinsmoke_swap("Vinsmoke Reiju", 4)
CARDS["OP06-069"] = {"abilities": [{"timing": "on_play", **DEFICIT0, "require_hand_lte": 5, "ops": [draw(2)]}]}
CARDS["OP06-070"] = {}
CARDS["OP06-071"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1),
    {"op": "add_from_trash", "count": 2, "optional": True, "card_type": "character", "trait_contains": FILM, "cost_lte": 4,
     "require_leader_trait": FILM}]}]}
CARDS["OP06-072"] = {"abilities": both_turns(require_leader_trait=G66, require_don_field_deficit_gte=2, ops=[kw_self("blocker")]),
                     "notes": "Q&A: gaining [Blocker] after an attack is declared does not allow blocking that attack."}
CARDS["OP06-073"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_don_field_gte": 8, "ops": [
    draw(1), trash_own_hand(1)]}]}
CARDS["OP06-074"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1),
    {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"},
    {"op": "ko", "count": 1, "optional": False, "target_kind": "opponent_character", "same_target_as_prior": True, "power_lte": 5000}]}],
    "notes": "Q&A: negating does not change power; the K.O. checks current power."}
CARDS["OP06-075"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), rest_opp_char(count=2, cost_lte=2)]}]}
CARDS["OP06-076"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [ko_opp(cost_lte=2)]}]}
CARDS["OP06-077"] = {"abilities": [
    {"timing": "on_play", **DEFICIT0, "ops": [to_bottom("opponent_character", cost_lte=5)]},
    {"timing": "trigger", "ops": [to_bottom("opponent_character", cost_lte=4)]},
]}
CARDS["OP06-078"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, "GERMA", exclude_name="GERMA 66")]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP06-079"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    trash_hand_cost(), search(3, "GERMA")]}]}

# ---------------------------------------------------------------- black 081-098
CARDS["OP06-081"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "as_cost": True},
    ko_opp(target_kind="any_character", cost_lte=2)]}]}
CARDS["OP06-082"] = {"abilities": [
    {"timing": t, "require_leader_trait": TBP, "ops": [draw(2), trash_own_hand(2)]} for t in ("on_play", "on_ko")]}
CARDS["OP06-083"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_attack", "target_kind": "self"}]),
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "ko", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": TBP, "as_cost": True},
        {"op": "negate_effects", "target_kind": "self", "duration": "turn", "optional": False}]},
], "notes": "Q&A: negating this Character lets it attack this turn; its power is unchanged."}
CARDS["OP06-084"] = {"abilities": [{"timing": "on_ko", "ops": [buff_turn(1000)]}]}
CARDS["OP06-085"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 2, "ops": [
    {"op": "buff_self", "amount": 1000, "per_trash_cards": 5}]}]}
CARDS["OP06-086"] = {"abilities": [{"timing": "on_play", "ops": [
    play_trash(cost_lte=4), play_trash(cost_lte=2, rested_if_prior_played=True)]}],
    "notes": "The cost-4-or-less card is played active and the cost-2-or-less card rested; Q&A: a single card is played active."}
CARDS["OP06-087"] = {"keywords": ["blocker"]}
CARDS["OP06-088"] = {"abilities": both_turns(require_leader_trait="Dressrosa", require_leader_active=True, ops=[
    {"op": "buff_self", "amount": 2000}])}
CARDS["OP06-089"] = {"abilities": [{"timing": t, "ops": [mill(3)]} for t in ("on_play", "on_ko")]}
CARDS["OP06-090"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "as_cost": True},
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "any", "trait_contains": TBP, "exclude_name": "Dr. Hogback"}]}]}
CARDS["OP06-091"] = {"abilities": [{"timing": "on_play", "require_leader_trait": TBP, "ops": [mill(5)]}]}
CARDS["OP06-092"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "trash", "label": "Trash up to 1 of your opponent's Characters with a cost of 4 or less", "ops": [
        {"op": "trash", "optional": True, "target_kind": "opponent_character", "cost_lte": 4}]},
    {"id": "bottom", "label": "Your opponent places 3 cards from their trash at the bottom of their deck", "ops": [
        {"op": "trash_to_bottom", "count": 3, "owner": "opponent", "card_type": "any", "optional": False}]}]}]}],
    "notes": "Q&A: trashing is not a K.O.; with 2 or fewer cards in the trash, all are placed."}
CARDS["OP06-093"] = {"abilities": [{"timing": "on_play", "require_opp_hand_gte": 5, "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "trash", "label": "Your opponent trashes 1 card from their hand", "ops": [
        {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}]},
    {"id": "cost", "label": "Give up to 1 of your opponent's Characters −3 cost during this turn", "ops": [
        {"op": "reduce_cost", "amount": -3, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}]}]}
CARDS["OP06-094"] = {}
CARDS["OP06-095"] = {"abilities": [
    *({"timing": t, "ops": [
        buff_turn(1000, tk="leader", optional=False),
        {"op": "ko", "count": 5, "tally": True, "optional": True, "target_kind": "own_character", "trait_contains": TBP, "cost_lte": 2},
        {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "turn", "per_last_ko": True, "optional": False}]}
      for t in ("on_play", "counter_event")),
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
]}
CARDS["OP06-096"] = {"abilities": [
    {"timing": t, "optional": True, "ops": [
        life_to_hand(as_cost=True, optional=True),
        {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "cost_lte": 7, "battle_only": True, "duration": "turn",
         "optional": False}]}
    for t in ("counter_event", "trigger")]}
CARDS["OP06-097"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "chooser": "random"}]},
    activate_main_trigger(),
], "notes": "You pick 1 card from your opponent's hand without seeing it (picked at random)."}
CARDS["OP06-098"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), play_trash(trait_contains=TBP, cost_lte=2, as_rested=True, require_leader_trait=TBP)]}]}

# ---------------------------------------------------------------- yellow 099-117
CARDS["OP06-099"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "reorder_life", "owner": "self_or_opponent", "look_top": True, "count": 1, "optional": True}]}]}
CARDS["OP06-100"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "require_don_attached_gte": 2, "ops": [
        trash_hand_cost(), ko_opp(cost_lte_opp_life=True)]},
    opp_life_trigger(),
]}
CARDS["OP06-101"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "grant_keyword", "keyword": "banish", "count": 1, "optional": True,
                                   "target_kind": "own_leader_or_character", "duration": "turn"}]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=5)]},
]}
CARDS["OP06-102"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [stage_bottom_cost(), ko_opp(cost_lte=2)]},
    own_life_trigger(),
]}
CARDS["OP06-103"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "ops": [
        trash_hand_cost(count=2),
        {"op": "place_on_life", "owner": "self", "target_kind": "own_character", "power_lte": 0, "power_gte": 0, "position": "top_or_bottom",
         "face": "up", "optional": True}]},
    opp_life_trigger(),
], "notes": "Q&A: a Character with power below 0 cannot be chosen."}
CARDS["OP06-104"] = {"abilities": [
    {"timing": "on_ko", "require_opp_life_lte": 3, "ops": [{"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
    opp_life_trigger(),
]}
CARDS["OP06-105"] = {}
CARDS["OP06-106"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    life_to_hand(position="top_or_bottom", as_cost=True, optional=True),
    {"op": "hand_to_life", "count": 1, "optional": True, "position": "top"}]}],
    "notes": "Q&A: placed face-down without revealing."}
CARDS["OP06-107"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "place_on_life", "owner": "self", "target_kind": "own_character", "trait_contains": WANO, "exclude_name": "Kouzuki Momonosuke",
     "position": "top_or_bottom", "face": "up", "optional": True}]}]}
CARDS["OP06-108"] = {"abilities": [{"timing": "trigger", "ops": [buff_turn(2000, trait_contains=WANO)]}]}
CARDS["OP06-109"] = {"abilities": [
    *both_turns(require_don_attached_gte=2, require_opp_life_lte=3, ops=[{"op": "cannot_be_ko", "target_kind": "self", "optional": False}]),
    opp_life_trigger(),
], "notes": "Protects against the opponent's effects (your own effects do not K.O. it in practice)."}
CARDS["OP06-110"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 2, "ops": [
        {"op": "allow_attack_active", "target_kind": "self", "optional": False}]},
    opp_life_trigger(),
]}
CARDS["OP06-111"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [stage_bottom_cost(), rest_opp_char(cost_lte=4)]},
    own_life_trigger(),
]}
CARDS["OP06-112"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "ops": [trash_hand_cost(), {"op": "rest_don", "count": 1, "owner": "opponent", "optional": True}]},
    opp_life_trigger(),
]}
CARDS["OP06-113"] = {"abilities": both_turns(require_other_chars_trait=SHW, require_other_exclude_name="Raki", ops=[kw_self("blocker")])}
CARDS["OP06-114"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    stage_bottom_cost(), search(5, SHW, name_contains="Upper Yard", name_or_trait=True)]}]}
CARDS["OP06-115"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
    {"timing": "trigger", "require_life_lte": 0, "ops": [{"op": "add_life", "count": 1, "optional": True, "position": "top"}, trash_own_hand(1)]},
], "notes": "Q&A: works with 0 Life and 0 cards in hand."}
CARDS["OP06-116"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "self", "options": [
        {"id": "ko", "label": "K.O. up to 1 of your opponent's Characters with a cost of 5 or less", "ops": [ko_opp(cost_lte=5)]},
        {"id": "damage", "label": "If your opponent has 1 Life card, deal 1 damage, then add 1 card from the top of your Life to your hand",
         "ops": [{"op": "deal_life_damage", "count": 1, "require_opp_life_lte": 1, "require_opp_life_gte": 1},
                 life_to_hand(if_damage_dealt=True)]}]}]},
    {"timing": "trigger", "ops": [draw(1)]},
], "notes": "Q&A: no Life is added if your opponent did not have exactly 1 Life card."}
CARDS["OP06-117"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "rest_self": True, "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Enel", "as_cost": True},
    {"op": "ko", "all": True, "target_kind": "opponent_character", "cost_lte": 2, "optional": False}]}]}
