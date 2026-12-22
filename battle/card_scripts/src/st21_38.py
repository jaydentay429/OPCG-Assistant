"""ST-21 to ST-38 starter deck card scripts. Build with: python scripts/build_card_scripts.py st21_38"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "ST-21..ST-38"
CARDS = {}

SHC = "Straw Hat Crew"
WB = "Whitebeard Pirates"
RHP = "Red-Haired Pirates"
SN = "Supernovas"
CG = "Cross Guild"
BB = "Blackbeard Pirates"
WANO = "Land of Wano"
EGG = "Egghead"
NAVY = "Navy"
BMP = "Big Mom Pirates"
RA = "Revolutionary Army"
BW = "Baroque Works"
LUFFY = "Monkey.D.Luffy"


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


def to_bottom(count=1, tk="any_character", **kw):
    return {"op": "return_to_bottom", "count": count, "optional": True, "target_kind": tk, **kw}


def active(n=1, **kw):
    return {"op": "active_don", "count": n, "optional": True, **kw}


def leader_buff(amount, duration="turn", **kw):
    return {"op": "buff", "amount": amount, "target_kind": "leader", "duration": duration, "optional": False, **kw}


def add_life(n=1):
    return {"op": "add_life", "count": n, "position": "top", "optional": True}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def play_self_trigger(**kw):
    return {"timing": "trigger", "ops": [self_replay_from_trash()], **kw}


def reveal_cost(n, **kw):
    return {"op": "reveal_hand", "count": n, "as_cost": True, "optional": True, "owner": "self", **kw}


def reveal_top(trait):
    return {"op": "reveal_deck_top", "trait_contains": trait}


def char_6000_trash_cost():
    return {"op": "trash_hand", "count": 1, "card_type": "character", "power_eq": 6000, "as_cost": True, "optional": True, "owner": "self"}


# ================================================================ ST-21 Straw Hat Crew (red)
CARDS["ST21-001"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_attached_gte": 1, "ops": [
    give_rested(2, tk="own_character")]}]}
CARDS["ST21-002"] = {"abilities": [{"timing": "opponent_turn", "require_don_attached_gte": 2, "ops": [{"op": "buff_self", "amount": 2000}]}]}
CARDS["ST21-003"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "buff", "amount": 0, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SHC, "power_gte": 6000,
     "duration": "turn"},
    {"op": "deny_blocker", "duration": "turn", "when_buffed_card_attacks": True, "optional": False}]}],
    "notes": "The selection is a +0 buff so the Blocker lock follows that Character."}
CARDS["ST21-004"] = {"abilities": [{"timing": "on_ko", "require_don_attached_gte": 2, "ops": [draw(1)]}]}
CARDS["ST21-005"] = {}
CARDS["ST21-006"] = {}
CARDS["ST21-007"] = {"keywords": ["blocker"]}
CARDS["ST21-008"] = {}
CARDS["ST21-009"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested(2, trait_contains=SHC)]}]}
CARDS["ST21-010"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [ko_opp(power_lte=4000)]}]}
CARDS["ST21-011"] = {"abilities": [{"timing": "opponent_turn", "require_don_attached_gte": 2, "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": SHC, "base_power_lte": 4000,
     "optional": False}]}]}
CARDS["ST21-012"] = {"abilities": [{"timing": "when_attacking", "ops": [give_rested(2)]}]}
CARDS["ST21-013"] = {}
CARDS["ST21-014"] = {"keywords": ["rush"], "abilities": [{"timing": "when_attacking", "ops": [give_rested(1)]}]}
CARDS["ST21-015"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 2, "ops": [kw_self("rush")]},
    {"timing": "on_ko", "ops": [play_hand(color="red", power_lte=6000, exclude_name="Roronoa Zoro")]},
]}
CARDS["ST21-016"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"},
        {"op": "deny_blocker", "count": 1, "optional": True, "target_kind": "opponent_character", "power_lte": 4000, "duration": "turn"}]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=4000)]},
]}
CARDS["ST21-017"] = {"abilities": [
    {"timing": "on_play", "ops": [debuff_opp(5000), ko_opp(power_lte=2000, require_own_char_power_gte=6000)]},
    activate_main_trigger(),
]}

# ================================================================ ST-22 Whitebeard Pirates (blue)
CARDS["ST22-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    reveal_cost(1, trait_contains=WB), draw(1),
    {"op": "hand_to_deck", "count": 1, "revealed": True, "position": "top", "optional": False}]}]}
CARDS["ST22-002"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, WB, exclude_name="Izo")]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [
        trash_self_cost(), draw(1), {"op": "hand_to_deck", "count": 1, "position": "bottom", "optional": False, "owner": "self"}]},
]}
CARDS["ST22-003"] = {"keywords": ["double_attack"], "abilities": [{"timing": "on_play", "ops": [
    reveal_top(WB), draw(2, if_revealed=True)]}]}
CARDS["ST22-004"] = {}
CARDS["ST22-005"] = {"abilities": [
    *both_turns(ops=[{"op": "replace_leave", "trigger": "opp_effect", "target": "self", "cost": "trash_hand", "count": 2, "optional": True}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        rest_don_cost(3),
        {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character", "exclude_self": True},
        {"op": "set_character_active", "target_kind": "self", "optional": False}]},
]}
CARDS["ST22-006"] = {"abilities": [{"timing": "on_play", "ops": [
    reveal_top(WB), draw(2, if_revealed=True), trash_own_hand(1, if_revealed=True)]}]}
CARDS["ST22-007"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    reveal_top(WB), give_rested(1, if_revealed=True)]}]}
CARDS["ST22-008"] = {}
CARDS["ST22-009"] = {"keywords": ["blocker"]}
CARDS["ST22-010"] = {}
CARDS["ST22-011"] = {"abilities": [{"timing": "on_play", "require_your_turn": True, "optional": True, "ops": [
    reveal_cost(2, trait_contains=WB), leader_buff(2000, require_leader_trait=WB)]}]}
CARDS["ST22-012"] = {"abilities": [
    *both_turns(once=True, ops=[
        {"op": "replace_leave", "trigger": "opp_effect_ko", "target": "self", "cost": "trash_hand", "count": 1, "optional": True}]),
    {"timing": "when_attacking", "ops": [
        reveal_top(WB), {"op": "buff_self", "amount": 1000, "duration": "until_opp_turn_end", "if_revealed": True}]},
]}
CARDS["ST22-013"] = {}
CARDS["ST22-014"] = {}
CARDS["ST22-015"] = {"abilities": [{"timing": "on_play", "require_leader_trait": WB, "ops": [
    play_hand(name_contains="Edward.Newgate"),
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "owner": "self", "as_cost": True, "optional": True},
    leader_buff(2000, duration="until_opp_turn_end")]}],
    "notes": "No Q&A: read like OP04 Machvise, the Leader condition covers the whole effect."}
CARDS["ST22-016"] = {"abilities": [
    {"timing": "counter_event", "ops": [reveal_top(WB), buff_battle(4000, if_revealed=True)]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["ST22-017"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [reveal_cost(2, trait_contains=WB), draw(1), to_bottom(cost_lte=5)]},
    {"timing": "trigger", "ops": [bounce(3)]},
]}

# ================================================================ ST-23 Red-Haired Pirates (red)
CARDS["ST23-001"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "hand_cost", "require_own_char_power_gte": 10000, "ops": [{"op": "hand_cost_reduce", "amount": -4}]}]}
CARDS["ST23-002"] = {"abilities": [
    {"timing": "hand_cost", "require_opp_char_base_power_gte": 8000, "ops": [{"op": "hand_cost_reduce", "amount": -3}]},
    {"timing": "on_play", "require_leader_name_or_trait": True, "require_leader_name": "Uta", "require_leader_trait": RHP, "ops": [
        leader_buff(2000, duration="until_opp_turn_end")]},
]}
CARDS["ST23-003"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), ko_opp(base_power_lte=4000, require_leader_trait=RHP)]}]}
CARDS["ST23-004"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_don_cost(1), debuff_opp(1000)]}]}
CARDS["ST23-005"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [give_rested(1)]}]}

# ================================================================ ST-24 Supernovas (green)
CARDS["ST24-001"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_rested_cards_gte": 6, "ops": [
    draw(1), trash_own_hand(1)]}]}
CARDS["ST24-002"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, SN)]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [trash_self_cost(), active(1)]},
]}
CARDS["ST24-003"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [active(1)]}]}
CARDS["ST24-004"] = {"abilities": [{"timing": "on_play", "ops": [
    rest_opp_char(),
    {"op": "skip_untap", "target_kind": "opponent_character_rested", "count": 1, "optional": True, "same_target_as_prior": True},
    leader_buff(2000, duration="until_opp_turn_end", require_opp_rested_chars_gte=2)]}]}
CARDS["ST24-005"] = {"abilities": [{"timing": "on_play", "require_leader_trait": SN, "ops": [
    rest_opp_char(cost_lte=5), active(1, at_end_of_turn=True)]}],
    "notes": "No Q&A: the Leader condition is read as covering both parts."}

# ================================================================ ST-25 Cross Guild (blue)
_BIG2 = {"require_chars_base_cost_count_gte": 2, "require_chars_base_cost_gte": 5}
CARDS["ST25-001"] = {"abilities": [
    *both_turns(**_BIG2, ops=[{"op": "grant_cost", "amount": 1, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "require_leader_name": "Buggy", "ops": [draw(3), trash_own_hand(2)]},
]}
CARDS["ST25-002"] = {"abilities": [
    *both_turns(**_BIG2, ops=[kw_self("blocker"), {"op": "grant_cost", "amount": 1, "target_kind": "self", "optional": False}]),
    {"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": 5000}]},
]}
CARDS["ST25-003"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(2), trash_own_hand(1), play_hand(trait_contains=CG, cost_lte=4)]},
    *both_turns(once=True, ops=[
        {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "trait_contains": CG, "cost": "trash_hand", "count": 1,
         "optional": True}]),
]}
CARDS["ST25-004"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_hand_cost(), trash_self_cost(), play_hand(trait_contains=CG, cost_lte=6, require_leader_name="Buggy")]}]}
CARDS["ST25-005"] = {"abilities": [
    *both_turns(**_BIG2, ops=[kw_self("blocker"), {"op": "grant_cost", "amount": 1, "target_kind": "self", "optional": False}]),
    {"timing": "on_ko", "require_leader_name": "Buggy", "require_hand_lte": 3, "ops": [draw(1)]},
]}

# ================================================================ ST-26 Straw Hat Crew (purple)
CARDS["ST26-001"] = {"abilities": [
    {"timing": "hand_cost", "require_own_char_base_power_gte": 7000, "require_own_char_base_power_name": "San-Gorou|Sanji", "ops": [
        {"op": "hand_cost_reduce", "amount": -5}]},
    {"timing": "on_play", "ops": [
        {"op": "return_to_hand", "all": True, "count": 5, "optional": False, "target_kind": "own_character", "name_contains": "San-Gorou|Sanji"}]},
]}
CARDS["ST26-002"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(2), {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 1, "include_don": True}]}]}
CARDS["ST26-003"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(2), gain_don(1)]}]}
CARDS["ST26-004"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(2), debuff_opp(2000, count=2)]}]}
_ST26_005 = {"optional": True, "ops": [
    don_minus(2),
    {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "duration": "until_opp_turn_end", "optional": False,
     "require_leader_multicolor": True, "require_opp_don_field_gte": 5, "require_leader_trait": SHC}]}
CARDS["ST26-005"] = {"abilities": [dict(_ST26_005, timing="on_play"), dict(_ST26_005, timing="when_attacking")]}

# ================================================================ ST-27 Blackbeard Pirates (black)
CARDS["ST27-001"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "own_stage", "name_contains": "Fullalead", "as_cost": True},
        {"op": "buff_self", "amount": 4000, "duration": "turn", "require_leader_trait": BB}]},
    {"timing": "on_ko", "ops": [draw(1)]},
]}
CARDS["ST27-002"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(),
        {"op": "reduce_cost", "amount": -1, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn",
         "require_leader_trait": BB}]},
    {"timing": "on_ko", "ops": [draw(1)]},
]}
CARDS["ST27-003"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [
    play_hand(from_zone="trash", trait_contains=BB, cost_lte=5, as_rested=True)]}]}
CARDS["ST27-004"] = {"abilities": [
    *both_turns(require_leader_trait=BB, ops=[
        kw_self("blocker"), {"op": "grant_cost", "amount": 1, "target_kind": "self", "per_trash_cards": 4, "optional": False}]),
    {"timing": "on_play", "ops": [trash_own_hand(1)]},
]}
CARDS["ST27-005"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [ko_opp(target_kind="any_character", cost_lte=3)]},
    {"timing": "on_ko", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "color": "black"}]},
]}

# ================================================================ ST-28 Land of Wano (yellow)
CARDS["ST28-001"] = {"abilities": [{"timing": "on_play", "require_leader_trait": WANO, "require_opp_life_gte": 3, "ops": [
    ko_opp(base_cost_lte=5)]}]}
CARDS["ST28-002"] = {"abilities": [
    *both_turns(require_don_attached_gte=2, ops=[kw_self("blocker")]),
    {"timing": "on_play", "ops": [
        {"op": "grant_keyword", "keyword": "banish", "target_kind": "leader", "duration": "turn", "require_leader_trait": WANO}]},
]}
CARDS["ST28-003"] = {"abilities": [play_self_trigger(require_leader_trait=WANO, require_opp_life_lte=3)]}
CARDS["ST28-005"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 2, "ops": [{"op": "buff_self", "amount": 3000}]},
    {"timing": "on_play", "ops": [search(5, WANO, cost_gte=2)]},
]}

# ================================================================ ST-29 Egghead (yellow)
CARDS["ST29-001"] = {"abilities": [{"timing": "when_attacking", "require_life_lte": 2, "ops": [draw(1), trash_own_hand(1)]}]}
CARDS["ST29-002"] = {"abilities": [{"timing": t, "ops": [rest_opp_char(target_kind="opponent_character", cost_lte_opp_life=True)]}
                                   for t in ("on_play", "when_attacking")]}
CARDS["ST29-003"] = {"abilities": [
    *both_turns(require_life_lte_opponent=True, ops=[{"op": "buff_self", "amount": 1000}]),
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3)]},
]}
CARDS["ST29-004"] = {"abilities": [
    {"timing": "on_play", "ops": [search(4, SHC)]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]},
]}
CARDS["ST29-005"] = {"abilities": [play_self_trigger(require_leader_name=LUFFY)]}
CARDS["ST29-006"] = {}
CARDS["ST29-007"] = {"abilities": [
    {"timing": "on_ko", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "owner": "self", "as_cost": True, "optional": True},
        {"op": "hand_to_life", "count": 1, "optional": True, "position": "top"}]},
    {"timing": "trigger", "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": LUFFY,
         "duration": "turn"}]},
]}
CARDS["ST29-008"] = {"abilities": [
    *both_turns(ops=[{"op": "replace_leave", "trigger": "opp_effect_ko", "target": "own_filtered", "trait_contains": EGG, "cost": "flip_life",
                      "optional": True}]),
    play_self_trigger(require_leader_name=LUFFY),
]}
CARDS["ST29-009"] = {"keywords": ["blocker"], "abilities": [play_self_trigger(require_leader_name=LUFFY)]}
CARDS["ST29-010"] = {}
CARDS["ST29-011"] = {"keywords": ["blocker"]}
CARDS["ST29-012"] = {"abilities": [
    {"timing": "activate_main", "once": True, "ops": [give_rested(1, name_contains=LUFFY)]},
    play_self_trigger(),
]}
CARDS["ST29-013"] = {"abilities": [{"timing": "trigger", "ops": [ko_opp(cost_lte_total_life=True)]}]}
CARDS["ST29-014"] = {"keywords": ["rush_character"], "abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    dict(trash_hand_cost(), require_trigger=True), draw(1), give_rested(1)]}]}
CARDS["ST29-015"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000), debuff_opp(2000, tk="opponent_leader_or_character", require_life_lte=1)]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["ST29-016"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "leader", "duration": "turn", "require_leader_name": LUFFY}]},
    {"timing": "counter_event", "ops": [leader_buff(3000, duration="battle")]},
]}
CARDS["ST29-017"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), ko_opp(cost_lte=3, require_life_lte=2)]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
]}

# ================================================================ ST-30 Luffy & Ace (red/green)
ACE_LUFFY = "Portgas.D.Ace|Monkey.D.Luffy"
CARDS["ST30-001"] = {"abilities": [
    *both_turns(require_own_char_base_power_gte=7000, ops=[{"op": "buff_self", "amount": -2000}]),
    {"timing": "opponent_turn", "ops": [
        {"op": "buff", "amount": 3000, "all": True, "target_kind": "own_leader_or_character", "name_contains": ACE_LUFFY, "optional": False}]},
]}
CARDS["ST30-002"] = {"abilities": [{"timing": "on_play", "ops": [search(5, card_type="character", power_eq=6000)]}]}
CARDS["ST30-003"] = {"abilities": [{"timing": "your_turn", "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "base_power_eq": 6000, "optional": False}]}]}
CARDS["ST30-004"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    reveal_cost(2, card_type="character", power_eq=6000), draw(3), trash_own_hand(2)]}]}
CARDS["ST30-005"] = {}
CARDS["ST30-006"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [char_6000_trash_cost(), draw(2)]}]}
CARDS["ST30-007"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(1), kw_self("rush", "turn")]},
    {"timing": "when_attacking", "ops": [debuff_opp(1000)]},
]}
CARDS["ST30-008"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [
    char_6000_trash_cost(), self_replay_from_trash(as_rested=True)]}]}
CARDS["ST30-009"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "base_power_eq": 6000, "cost": "trash_self", "then_draw": 1,
     "optional": True}])}
CARDS["ST30-010"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "skip_untap", "target_kind": "opponent_character_rested", "count": 1, "optional": True}]}]}
CARDS["ST30-011"] = {"keywords": ["blocker"], "abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "own_filtered", "base_power_eq": 6000, "cost": "rest_self", "optional": True}])}
CARDS["ST30-012"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(1), kw_self("rush", "turn")]},
    {"timing": "when_attacking", "ops": [rest_opp_char(require_blocker=True)]},
]}
CARDS["ST30-013"] = {}
CARDS["ST30-015"] = {"abilities": [
    {"timing": "counter_event", "require_chars_base_power_count_gte": 2, "require_chars_base_power_eq": 6000, "ops": [buff_battle(4000)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=6000)]},
]}
CARDS["ST30-016"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(3000), draw(1, require_own_name_all=["Portgas.D.Ace", "Monkey.D.Luffy"], require_chars_base_power_eq=6000)]}]}
CARDS["ST30-017"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, card_type="character", power_eq=6000)]},
    activate_main_trigger(),
]}

# ================================================================ ST-31 Straw Hat Crew (red)
CARDS["ST31-001"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 2, "ops": [kw_self("rush")]},
    {"timing": "on_play", "ops": [draw(1), play_hand(trait_contains=SHC, cost_lte=5, exclude_name="Sanji")]},
]}
CARDS["ST31-002"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    draw(1), play_hand(card_type="character_or_stage", trait_contains=SHC, cost_eq=1)]}],
    "notes": "A cost-1 Event cannot be played this way; Characters and Stages can."}
CARDS["ST31-003"] = {"abilities": [{"timing": "opponent_turn", "require_given_don_gte": 3, "ops": [
    kw_self("blocker"), {"op": "buff_self", "amount": 3000}]}]}
CARDS["ST31-004"] = {"abilities": [
    {"timing": "your_turn", "require_given_don_gte": 3, "ops": [kw_self("rush")]},
    {"timing": "on_play", "ops": [
        debuff_opp(1000, per_own_trait=SHC, per_choose=True, include_leader=True, include_stage=True)]},
], "notes": "Each -1000 is its own 'up to 1' choice, so it may hit different Characters."}
CARDS["ST31-005"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, SHC)]},
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True}, give_rested(1, name_contains=LUFFY)]},
]}

# ================================================================ ST-32 green (Slash)
CARDS["ST32-001"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "choose_one", "as_cost": True, "optional": True, "options": [
        {"id": "leader", "label": "Rest your Leader", "require_leader_active": True, "require_leader_attribute": "Slash",
         "ops": [{"op": "rest_character", "target_kind": "leader", "target_iid": "leader", "as_cost": True}]},
        {"id": "don", "label": "Rest 1 of your DON!! cards", "require_don_active_gte": 1, "ops": [rest_don_cost(1)]}]},
    draw(2), trash_own_hand(1)]}]}
CARDS["ST32-002"] = {"abilities": [{"timing": "on_play", "ops": [
    draw(1), {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 6,
              "duration": "until_opp_turn_end"}]}]}
CARDS["ST32-003"] = {"abilities": [
    {"timing": "your_turn", "trigger_on": "self_rested", "ops": [draw(1), trash_own_hand(1)]},
    {"timing": "on_play", "require_leader_attribute": "Slash", "ops": [
        play_hand(cost_lte=5, name_contains="Perona", attr_contains="Slash", name_or_attribute=True)]},
]}
CARDS["ST32-004"] = {"abilities": [
    *both_turns(require_leader_attribute="Slash", ops=[kw_self("rush_character")]),
    {"timing": "on_play", "ops": [rest_opp_char(count=2, target_kind="opponent_character", cost_lte=2)]},
]}
CARDS["ST32-005"] = {"keywords": ["rush_character"], "abilities": [{"timing": "on_play", "require_leader_attribute": "Slash", "ops": [
    rest_opp_char(target_kind="opponent_character", cost_lte=2)]}]}

# ================================================================ ST-33 Navy (blue)
CARDS["ST33-001"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), draw(1)]}]}
CARDS["ST33-002"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "ops": [
        trash_hand_cost(), {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "require_opp_hand_gte": 6}]},
    {"timing": "on_ko", "ops": [play_hand(trait_contains=NAVY, cost_lte=4)]},
]}
CARDS["ST33-003"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), to_bottom(count=2, tk="opponent_character", cost_lte=2)]}]}
CARDS["ST33-004"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "hand_cost", "require_hand_trashed_by_effect_this_turn": True, "ops": [{"op": "hand_cost_reduce", "amount": -3}]}]}
CARDS["ST33-005"] = {"abilities": [{"timing": "on_play", "require_leader_trait": NAVY, "ops": [
    play_hand(trait_contains=NAVY, color="blue", power_lte=8000, exclude_name="Monkey.D.Garp")]}]}

# ================================================================ ST-34 Big Mom Pirates (purple)
CARDS["ST34-001"] = {"abilities": [
    {"timing": "on_don_returned", "once": True, "require_your_turn": True, "require_leader_trait": BMP, "ops": [gain_don(2, rested=True)]},
    {"timing": "on_ko", "ops": [play_hand(power_lte=8000)]},
]}
CARDS["ST34-002"] = {"abilities": [{"timing": "on_play", "require_leader_trait": BMP, "ops": [
    gain_don(1, rested=True), ko_opp(cost_lte=2)]}]}
CARDS["ST34-003"] = {"abilities": [{"timing": "on_play", "ops": [search(3, BMP)]}]}
CARDS["ST34-004"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(4), trash_hand_cost(), add_life(1),
    {"op": "set_base_power", "target_kind": "opponent_character", "amount": 0, "count": 1, "duration": "turn", "optional": True}]}]}
CARDS["ST34-005"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [don_minus(1), ko_opp(base_power_lte=2000)]}]}

# ================================================================ ST-35 Revolutionary Army (red/black)
_RA_PLAY = [give_rested(1, tk="leader"), play_hand(from_zone="hand_or_trash", trait_contains=RA, power_lte=4000)]
CARDS["ST35-001"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [ko_opp(base_power_lte=2000)]}]}
CARDS["ST35-002"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(3000)]}]}
CARDS["ST35-003"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "trash_deck_top", "count": 2, "as_cost": True},
    {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "require_opp_hand_gte": 7}]}]}
CARDS["ST35-004"] = {"abilities": [
    *both_turns(ops=[kw_self("blocker"), {"op": "grant_cost", "amount": 1, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "ops": list(_RA_PLAY)},
]}
CARDS["ST35-005"] = {"abilities": [
    *both_turns(ops=[{"op": "grant_cost", "amount": 3, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "ops": list(_RA_PLAY)},
]}

# ================================================================ ST-36 Supernovas (yellow)
CARDS["ST36-001"] = {"abilities": [{"timing": "on_ko", "optional": True, "ops": [trash_hand_cost(), add_life(1)]}]}
CARDS["ST36-002"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "require_leader_trait": "Kid Pirates", "ops": [add_life(1)]},
    play_self_trigger(require_opp_life_lte=3),
]}
CARDS["ST36-003"] = {"abilities": [{"timing": "trigger", "ops": [
    draw(1), {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "duration": "turn", "optional": False,
              "require_leader_trait": SN}]}]}
CARDS["ST36-004"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(trait=SN), draw(2)]}]}
CARDS["ST36-005"] = {"abilities": [
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
        {"op": "flip_life", "face": "down", "position": "top_or_bottom", "as_cost": True, "optional": True},
        {"op": "redirect_attack", "name_contains": 'Eustass"Captain"Kid', "base_power_gte": 5000, "include_leader": True, "optional": False}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "flip_life", "face": "up", "position": "top_or_bottom", "as_cost": True, "optional": True},
        give_rested(1, tk="leader")]},
]}

# ================================================================ ST-37 Alabasta (red)
CARDS["ST37-006"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [debuff_opp(3000)]}]}
CARDS["ST37-007"] = {"keywords": ["rush"], "abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "power_lte": 10000, "duration": "turn"}]}]}
CARDS["ST37-015"] = {"abilities": [
    {"timing": "counter_event", "require_only_own_chars_trait": "Alabasta", "ops": [buff_battle(4000)]},
    {"timing": "trigger", "ops": [{"op": "trash", "optional": True, "target_kind": "opponent_character", "power_lte": 5000}]},
]}

# ================================================================ ST-38 Baroque Works (blue/black)
CARDS["ST38-001"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "ops": [trash_hand_cost(), draw(1)]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "ko", "count": 1, "target_kind": "own_character", "trait_contains": BW, "base_cost_gte": 3, "as_cost": True, "optional": True},
        draw(1)]},
]}
CARDS["ST38-004"] = {"abilities": [{"timing": t, "ops": [bounce(2)]} for t in ("on_play", "on_ko")]}
_ST38_008 = {"ops": [{"op": "choose_one", "optional": True, "options": [
    {"id": "trash", "label": "Play a Baroque Works Character with cost 5 or less from your trash",
     "ops": [play_hand(from_zone="trash", trait_contains=BW, cost_lte=5)]},
    {"id": "ko", "label": "K.O. an opponent's Character with cost 5 or less", "ops": [ko_opp(cost_lte=5)]}]}]}
CARDS["ST38-008"] = {"abilities": [dict(_ST38_008, timing="on_play"), dict(_ST38_008, timing="on_ko")]}
CARDS["ST38-015"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": BW, "ops": [{"op": "choose_one", "options": [
        {"label": "Return up to 1 Character with a cost of 2 or less to the owner's hand", "ops": [bounce(2)]},
        {"label": "Place up to 1 Character with a cost of 2 or less at the bottom of the owner's deck", "ops": [to_bottom(cost_lte=2)]}]}]},
    {"timing": "counter_event", "ops": [leader_buff(3000, duration="battle")]},
]}

CARDS["ST28-004"] = {"abilities": [
    {"timing": "your_turn", "require_life_lte": 2, "ops": [{"op": "buff", "amount": 1000, "target_kind": "leader", "optional": False}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "return_don", "count": 2, "given_only": True, "to_cost_area": True, "as_cost": True, "optional": True},
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"},
        {"op": "buff_self", "amount": 1000, "duration": "turn"}]}],
    "notes": "The 2 DON!! can come from any of your Leader and Characters; they go to the cost area rested, not the DON!! deck."}
CARDS["ST30-014"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True},
    {"op": "attach_don", "count": 2, "target_count": 2, "optional": True, "from_rested": True, "target_kind": "own_character",
     "base_power_eq": 6000}]}]}
CARDS["ST37-001"] = {"deck_only_trait": "Alabasta", "abilities": [{"timing": "when_attacking", "ops": [
    {"op": "draw", "count": 2},
    {"op": "trash_hand", "count": 1, "owner": "self", "optional": False, "until_hand_size": 7, "at_end_of_turn": True}]}],
    "notes": "Each attack queues its own end-of-turn trash down to 7; the later ones do nothing."}

# ================================================================ ST-37 / ST-38 remaining cards (2026-12-22)
ALABASTA = "Alabasta"
CARDS["ST37-002"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [ko_opp(power_lte=2000)]}]}
CARDS["ST37-003"] = {"abilities": [{"timing": "on_play", "require_leader_trait": ALABASTA, "ops": [ko_opp(base_power_lte=4000)]}]}
CARDS["ST37-005"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_leader_trait": ALABASTA, "ops": [
    trash_self_cost(), debuff_opp(2000)]}]}
CARDS["ST37-008"] = {"abilities": don_x_buff(1, 1000)}
CARDS["ST37-009"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "trait_contains": ALABASTA,
     "cost": "return_self_to_bottom"}]),
    "notes": "Q&A: also for this Character itself; one replacement covers every Character leaving together."}
CARDS["ST37-010"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), trash_own_hand(1)]},
    {"timing": "on_ko", "ops": [trash_own_hand(1, owner="opponent")]}]}
CARDS["ST37-012"] = {"keywords": ["rush"], "abilities": [
    {"timing": "on_opponent_attack", "once": True, "optional": True, "require_leader_trait": ALABASTA, "ops": [
        trash_hand_cost(), {"op": "redirect_attack", "target_kind": "self", "optional": False}]}]}
CARDS["ST37-013"] = {"abilities": [
    {"timing": "on_ko", "ops": [play_hand(cost_lte=5)]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        trash_hand_cost(), give_rested(1), trash_own_hand(1, owner="opponent", require_opp_hand_gte=5)]}]}
CARDS["ST37-014"] = {"abilities": both_turns(require_only_own_chars_trait=ALABASTA, ops=[kw_self("blocker")])}
CARDS["ST37-016"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": ALABASTA, "ops": [ko_opp(base_power_lte=3000)]},
    {"timing": "counter_event", "ops": [leader_buff(3000, duration="battle")]}]}
CARDS["ST37-017"] = {"abilities": [
    {"timing": "on_play", "require_only_own_chars_trait": ALABASTA, "ops": [
        {"op": "trash", "optional": True, "target_kind": "opponent_character", "base_power_lte": 10000}]},
    {"timing": "trigger", "ops": [debuff_opp(3000, tk="opponent_leader_or_character")]}],
    "notes": "Q&A: does nothing with no Characters."}

CARDS["ST38-003"] = {"abilities": [
    {"timing": "on_play", "ops": [trash_own_hand(1, owner="opponent")]},
    {"timing": "on_ko", "ops": [play_hand(trait_contains=BW, cost_lte=5, exclude_name="Ms. All Sunday"), debuff_opp(2000)]}],
    "notes": "Q&A: the power reduction does not need a Character to be played."}
_ST38_005 = {"ops": [{"op": "look_deck", "count": 3, "position": "top_or_bottom"}, draw(1), trash_own_hand(1)]}
CARDS["ST38-005"] = {"keywords": ["blocker"], "abilities": [dict(_ST38_005, timing="on_play"), dict(_ST38_005, timing="on_ko")],
                     "notes": "Q&A: the looked-at cards all go to the top or all to the bottom."}
CARDS["ST38-006"] = {"abilities": [{"timing": "on_ko", "require_leader_trait": BW, "ops": [draw(2)]}]}
CARDS["ST38-007"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "require_hand_lte": 4, "ops": [draw(1)]}]}
CARDS["ST38-009"] = {"abilities": both_turns(require_trash_gte=10, ops=[kw_self("rush")])}
CARDS["ST38-010"] = {"abilities": [{"timing": "on_ko", "ops": [play_hand(trait_contains=BW, cost_lte=5)]}]}
CARDS["ST38-011"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), trash_own_hand(1)]},
    {"timing": "on_ko", "ops": [ko_opp(cost_lte=2)]}]}
CARDS["ST38-012"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "as_cost": True, "optional": True, "trait_contains": BW},
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["ST38-013"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": BW, "require_opp_chars_count_gte": 2, "require_opp_chars_base_cost_gte": 4,
     "ops": [ko_opp(cost_lte=5)]},
    {"timing": "on_ko", "require_opp_hand_gte": 6, "ops": [trash_own_hand(2, owner="opponent")]}]}
CARDS["ST38-016"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(1), {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "any", "trait_contains": BW}]},
    {"timing": "counter_event", "require_trash_gte": 10, "ops": [buff_battle(4000)]}],
    "notes": "Q&A: this card itself counts towards the 10 cards in the trash."}
CARDS["ST38-017"] = {"abilities": [
    {"timing": "on_play", "ops": [
        ko_opp(cost_lte=5), {"op": "ko", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": BW}]},
    activate_main_trigger()],
    "notes": "Q&A: either part may be skipped."}
