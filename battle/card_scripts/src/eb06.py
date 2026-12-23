"""EB-06 card scripts (cards revealed so far). Build with: python scripts/build_card_scripts.py eb06

Written from the Japanese text on the official reveal images. When the official card list comes out the
text fingerprint changes and each card is blocked until its script is checked again.
"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "EB-06"
CARDS = {}

EB = "East Blue"
SHC = "Straw Hat Crew"
RHP = "Red-Haired Pirates"
FISH = "Fish-Man"
NAVY = "Navy"
RA = "Revolutionary Army"
ROGER = "Roger Pirates"


def draw(n=1):
    return {"op": "draw", "count": n}


def trash_own_hand(n=1):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def replace(trigger, target, cost, **kw):
    return {"op": "replace_leave", "trigger": trigger, "target": target, "cost": cost, "optional": True, **kw}


def ra_trigger():
    return {"timing": "trigger", "require_leader_trait": RA, "require_total_life_lte": 5, "ops": [self_replay_from_trash()]}


# ---------------------------------------------------------------- red
CARDS["EB06-001"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_own_distinct_names_gte": 5,
                                    "require_chars_trait_and": f"{EB}|{SHC}", "ops": [
    rest_don_cost(1),
    {"op": "set_base_power", "target_kind": "own_character", "all": True, "amount_from": "opponent_leader_power", "duration": "turn",
     "optional": False}]}]}
CARDS["EB06-003"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": RHP, "ops": [play_hand(trait_contains=RHP, power_eq=7000)]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [
        trash_hand_cost(count=2), {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "duration": "turn", "optional": False}]}]}
CARDS["EB06-007"] = {"abilities": [{"timing": "on_play", "require_leader_trait": RHP, "ops": [search(5, RHP, max_add=2)]}]}
CARDS["EB06-008"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    trash_self_cost(), {"op": "trash", "optional": True, "target_kind": "opponent_character", "power_lte": 6000}]}]}
CARDS["EB06-009"] = {"abilities": [
    *both_turns(once=True, ops=[replace("opp_effect", "own_filtered", "trash_hand", count=2)]),
    {"timing": "on_play", "optional": True, "require_leader_trait": SHC, "ops": [
        {**trash_hand_cost(count=2), "card_type": "character", "power_lte": 2000}, draw(4)]}]}

# ---------------------------------------------------------------- green
CARDS["EB06-013"] = {"keywords": ["blocker"], "abilities": both_turns(ops=[
    replace("opp_effect", "own_filtered", "rest_self", trait_contains=EB, exclude_self=True)])}
CARDS["EB06-016"] = {"abilities": [
    {"timing": "end_of_your_turn", "ops": [
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": EB}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "attach_don", "count": 1, "as_cost": True, "optional": True, "from_rested": True, "from_owner": "opponent",
         "target_kind": "opponent_character"},
        {"op": "active_don", "count": 1, "optional": True}]}]}
CARDS["EB06-017"] = {"abilities": [{"timing": "on_play", "ops": [rest_opp_char(cost_lte=3)]}]}
CARDS["EB06-018"] = {"abilities": [
    *[{"timing": t, "ops": [search(5, "ODYSSEY", max_add=2)]} for t in ("on_play", "on_ko")],
    {"timing": "activate_main", "once": True, "require_no_other_name": "Lim", "require_no_other_base_cost_eq": 5, "ops": [
        {"op": "active_don", "count": 2, "optional": True}]}]}

# ---------------------------------------------------------------- blue
CARDS["EB06-022"] = {"abilities": [
    *both_turns(require_leader_trait=FISH, ops=[{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "on_play", "ops": [draw(3), play_hand(trait_contains=FISH, cost_eq=1)]}]}


def _mill_either(n):
    return {"op": "choose_one", "optional": True, "options": [
        {"id": "opponent", "label": f"Trash {n} cards from the top of your opponent's deck",
         "ops": [{"op": "trash_deck_top", "count": n, "owner": "opponent"}]},
        {"id": "self", "label": f"Trash {n} cards from the top of your deck", "ops": [{"op": "trash_deck_top", "count": n}]}]}


CARDS["EB06-024"] = {"abilities": [
    {"timing": "your_turn", "trigger_on": "own_attack_dealt_damage", "ops": [_mill_either(3)]},
    {"timing": "on_ko", "ops": [_mill_either(4)]}]}
CARDS["EB06-025"] = {"abilities": [
    {"timing": "on_ko", "ops": [draw(2), trash_own_hand(1)]},
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(), draw(2), {"op": "hand_to_deck", "count": 2, "position": "bottom", "optional": False}]}]}
CARDS["EB06-028"] = {"abilities": [
    *both_turns(ops=[{"op": "buff_self", "amount": 1000, "per_trash_events": 4}]),
    *both_turns(once=True, ops=[replace("opp_effect", "self", "trash_hand", count=2)])]}

# ---------------------------------------------------------------- purple
CARDS["EB06-033"] = {"abilities": [{"timing": "on_play", "ops": [search(5, card_type="stage")]}]}
CARDS["EB06-034"] = {"abilities": [
    *both_turns(require_leader_trait=ROGER, ops=[
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}]),
    {"timing": "on_play", "require_given_don_gte": 1, "ops": [gain_don(1, rested=True)]}]}
CARDS["EB06-035"] = {"abilities": [{"timing": "on_play", "require_given_don_gte": 1, "ops": [
    play_hand(trait_contains=ROGER, power_lte=7000, exclude_name="Silvers Rayleigh")]}]}
CARDS["EB06-037"] = {"abilities": [
    *both_turns(once=True, ops=[replace("opp_effect_ko", "own_filtered", "return_don", don_count=1)]),
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(NAVY), draw(2), gain_don(1)]}]}

# ---------------------------------------------------------------- black
CARDS["EB06-042"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), play_hand(from_zone="trash", name_contains="Usopp", power_eq=1000)]}]}
CARDS["EB06-044"] = {"abilities": [{"timing": "on_play", "optional": True, "require_leader_trait": NAVY, "ops": [
    trash_hand_cost(NAVY, count=2), draw(4)]}]}
CARDS["EB06-045"] = {"abilities": [{"timing": "on_play", "require_leader_trait": SHC, "ops": [{"op": "choose_one", "options": [
    {"id": "play", "label": "Play up to 2 Characters with 1000 power other than [Nami] from your trash",
     "ops": [play_hand(from_zone="trash", count=2, power_eq=1000, exclude_name="Nami")]},
    {"id": "add", "label": "Add up to 3 Characters with a cost of 4 or less from your trash to your hand",
     "ops": [{"op": "add_from_trash", "count": 3, "optional": True, "card_type": "character", "cost_lte": 4}]}]}]}]}

# ---------------------------------------------------------------- yellow
CARDS["EB06-052"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "add_life", "count": 1, "position": "top", "optional": True}]}, ra_trigger()]}
CARDS["EB06-055"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "reveal_hand", "count": 3, "require_trigger": True, "as_cost": True, "optional": True}, draw(3)]},
    {"timing": "trigger", "ops": [{"op": "choose_one", "optional": True, "options": [
        {"id": "slash", "label": "K.O. up to 1 <Slash> Character with a cost of 7 or less", "ops": [ko_opp(attr_contains="Slash", cost_lte=7)]},
        {"id": "any", "label": "K.O. up to 1 Character with a cost of 5 or less", "ops": [ko_opp(cost_lte=5)]}]}]}]}
CARDS["EB06-056"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True}, debuff_opp(3000)]},
    ra_trigger()]}
CARDS["EB06-058"] = {"keywords": ["rush_character"], "abilities": [
    {"timing": "on_play", "require_leader_name_or_trait": True, "require_leader_name": "Monkey.D.Luffy", "require_leader_trait": RA, "ops": [
        {"op": "attach_don", "count": 3, "optional": True, "from_rested": True, "target_kind": "leader"},
        {"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": True}]}]}
