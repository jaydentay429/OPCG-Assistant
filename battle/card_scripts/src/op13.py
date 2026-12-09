"""OP-13 card scripts. Build with: python scripts/build_card_scripts.py op13"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-13"
CARDS = {}

LUFFY = "Monkey.D.Luffy"
SHC = "Straw Hat Crew"
RA = "Revolutionary Army"
WB = "Whitebeard Pirates"
RP = "Roger Pirates"
CD = "Celestial Dragons"
FE = "Five Elders"
LEADER_3000 = {"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}
GIVEN_DON = {"require_given_don_gte": 1}


def give_rested(n=1, tk="leader", **kw):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": tk, **kw}


def active(n, **kw):
    return {"op": "active_don", "count": n, "optional": True, **kw}


def no_big_chars():
    """「you cannot play Character cards with a base cost of 5 or more during this turn」: effects too (Q&A OP13-023)."""
    return {"op": "cannot_play_from_hand", "card_type": "character", "base_cost_gte": 5, "duration": "turn", "also_effects": True}


def protect_7_trash(extra=()):
    """「If you have 7 or more cards in your trash, this Character cannot be removed from the field by your opponent's effects」."""
    ops = [{"op": "cannot_be_removed", "target_kind": "self", "optional": False}, *extra]
    return both_turns(require_trash_gte=7, ops=ops)


def kw_self(kw):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": "permanent"}


def trash_self_replace(trait):
    """「If your {X} Character would be K.O.'d by your opponent's effect, you may trash this Character instead」(may save itself, Q&A)."""
    return both_turns(ops=[{"op": "replace_leave", "trigger": "opp_effect_ko", "optional": True, "target": "own_filtered",
                            "trait_contains": trait, "cost": "trash_self"}])


def draw_trash(d, t):
    return [{"op": "draw", "count": d}, {"op": "trash_hand", "count": t, "owner": "self", "optional": False}]


# ---------------------------------------------------------------- leaders and red 001-022
CARDS["OP13-001"] = {"abilities": [{"timing": "on_opponent_attack", "require_don_attached_gte": 1, "require_don_active_lte": 5, "ops": [
    {"op": "rest_don", "any_number": True, "count": 10, "owner": "self", "optional": True},
    {"op": "buff", "amount": 2000, "per_rested_don": 1, "count": 1, "optional": True, "target_kind": "own_leader_or_character",
     "trait_contains": SHC, "duration": "battle"}]}],
    "notes": "Q&A: 5 or less active DON!! is checked when the effect would start."}
CARDS["OP13-002"] = {"abilities": [
    {"timing": "on_opponent_attack", "once": True, "once_tag": "atk", "optional": True, "ops": [
        trash_hand_cost(), debuff_opp(2000, tk="opponent_leader_or_character", duration="battle")]},
    {"timing": "on_life_damage", "once": True, "require_don_attached_gte": 1, "ops": [{"op": "draw", "count": 1}]},
    *both_turns(once=True, require_don_attached_gte=1, on_own_char_ko=True, require_victim_base_power_gte=6000, ops=[{"op": "draw", "count": 1}]),
], "notes": "The two [Once Per Turn] effects are counted separately. Q&A: a [Trigger] from the damage resolves first."}
CARDS["OP13-003"] = {"abilities": [
    {"timing": "on_don_phase", "require_don_field_gte": 1, "ops": [
        {"op": "attach_don", "count": 1, "from_active": True, "target_kind": "leader", "optional": False}]},
    *both_turns(require_don_field_lte=9, ops=[{"op": "buff_self", "amount": -2000}]),
], "notes": "Q&A: on your first turn (no DON!! before the DON!! Phase) nothing is given."}
CARDS["OP13-004"] = {"abilities": [
    *both_turns(require_life_gte=4, ops=[{"op": "buff_self", "amount": -1000}]),
    *both_turns(require_don_attached_gte=1, require_own_char_cost_gte=8, ops=[{"op": "buff_all_own", "amount": 1000, "include_leader": True}]),
]}
CARDS["OP13-005"] = {"abilities": [{"timing": "on_play", "ops": [give_rested()]}]}
CARDS["OP13-006"] = {"abilities": [{"timing": "on_play", "ops": [give_rested(2, "own_leader_or_character", name_contains=LUFFY)]}],
                     "notes": "Both DON!! go to the same card."}
CARDS["OP13-007"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "attach_don", "count": 1, "from_active": True, "target_kind": "own_leader_or_character", "as_cost": True, "optional": True},
    trash_self_cost(), debuff_opp(3000)]}]}
CARDS["OP13-008"] = {"abilities": trash_self_replace(RA)}
CARDS["OP13-009"] = {"abilities": both_turns(require_other_chars_trait="Mountain Bandits", ops=[kw_self("double_attack")])}
CARDS["OP13-010"] = {}
CARDS["OP13-011"] = {}
CARDS["OP13-012"] = {"abilities": [{"timing": "on_play", "ops": [search(4, "Alabasta|Straw Hat Crew", cost_gte=2)]}]}
CARDS["OP13-013"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(power_lte=0)]}]}
CARDS["OP13-014"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Portgas.D.Ace",
     "duration": "turn"}]}]}
CARDS["OP13-015"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": LUFFY, "duration": "turn"}]}]}
CARDS["OP13-016"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Sabo|Portgas.D.Ace|Monkey.D.Luffy", "ops": [search(4, cost_gte=3)]}]}
CARDS["OP13-017"] = {"abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "trait_contains": RA, "cost": "self_power_minus",
     "amount": -2000}]), "notes": "Q&A: works even when this Character has 2000 power or less."}
CARDS["OP13-018"] = {}
CARDS["OP13-019"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [dict(rest_don_cost(4), optional=True), debuff_opp(3000), ko_opp(power_lte=3000)]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
]}
CARDS["OP13-020"] = {"abilities": [{"timing": t, "ops": [debuff_opp(5000)]} for t in ("on_play", "trigger")]}
CARDS["OP13-021"] = {"abilities": [
    {"timing": "on_play", "ops": [give_rested(1, "own_leader_or_character", name_contains=LUFFY), debuff_opp(2000)]},
    {"timing": "trigger", "ops": [debuff_opp(2000)]},
]}
CARDS["OP13-022"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "self", "as_cost": True},
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "base_power_lte": 2000, "duration": "turn"}]}]}

# ---------------------------------------------------------------- green 023-040
CARDS["OP13-023"] = {"abilities": [
    {"timing": "on_play", "ops": [active(2), no_big_chars()]},
    {"timing": "on_ko", "ops": [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 5, "as_rested": True,
                                 "from_zone": "hand"}]},
], "notes": "Q&A: the ban also stops effects from playing base cost 5+ Characters that turn."}
CARDS["OP13-024"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "reveal_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "trait_any": ["Music", "FILM"]},
    active(2, at_end_of_turn=True)]}]}
CARDS["OP13-025"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_trait": "FILM", "require_leader_attribute": "Strike",
                                                              "require_leader_trait_or_attribute": True, "ops": [active(1)]}]}
CARDS["OP13-026"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    dict(rest_don_cost(1), optional=True), {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["OP13-027"] = {"abilities": [
    {"timing": "on_play", "ops": [active(2)]},
    {"timing": "end_of_your_turn", "require_leader_trait": "FILM|Straw Hat Crew", "ops": [active(1)]},
]}
CARDS["OP13-028"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "active_don", "count": 10, "all": True, "optional": False},
    {"op": "cannot_play_from_hand", "card_type": "any", "duration": "turn"}]}],
    "notes": "Q&A: effects can still play Characters that turn."}
CARDS["OP13-029"] = {}
CARDS["OP13-030"] = {"abilities": [{"timing": "on_play", "ops": [active(2)]}]}
CARDS["OP13-031"] = {"abilities": [
    *both_turns(require_life_lte=1, ops=[kw_self("blocker")]),
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "return_to_hand", "count": 1, "target_kind": "own_character", "as_cost": True, "optional": True},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 5, "as_rested": True, "from_zone": "hand"}]},
], "notes": "Q&A: it may return itself."}
CARDS["OP13-032"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 8, "duration": "until_opp_turn_end"}]}]}
CARDS["OP13-033"] = {"abilities": [{"timing": "on_ko", "ops": [
    {"op": "rest_character", "target_kind": "opponent_character", "count": 2, "optional": True, "include_leader": True, "include_don": True,
     "include_stage": True}]}]}
CARDS["OP13-034"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "FILM|Straw Hat Crew", "ops": [active(1)]}]}
CARDS["OP13-035"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "self", "label": "Set this Character as active", "ops": [{"op": "set_character_active", "target_kind": "self", "optional": False}]},
    {"id": "don", "label": "Set up to 1 DON!! as active", "ops": [active(1)]}]}]}]}
CARDS["OP13-036"] = {}
CARDS["OP13-037"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "FILM|Straw Hat Crew", "ops": [active(2)]},
    {"timing": "end_of_your_turn", "ops": [{"op": "set_character_active", "target_kind": "self", "optional": False}]},
]}
CARDS["OP13-038"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=5), active(2, at_end_of_turn=True)]},
    {"timing": "trigger", "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=5)]},
]}
CARDS["OP13-039"] = {"abilities": [
    {"timing": "counter_event", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=4)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "counter_event"}]},
]}
CARDS["OP13-040"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(2), optional=True),
        {"op": "skip_untap", "count": 2, "optional": True, "target_kind": "opponent_character_rested", "cost_lte": 7}]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
]}

# ---------------------------------------------------------------- blue 041-059
CARDS["OP13-041"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "draw", "count": 2}]}]}
CARDS["OP13-042"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    *draw_trash(2, 1), give_rested(2, "leader"), give_rested(2, "own_character")]}],
    "notes": "Q&A: 2 to the Leader and 2 to one Character, not to two Characters."}
CARDS["OP13-043"] = {"abilities": [{"timing": "on_play", "require_life_lte": 3, "ops": draw_trash(2, 1)}]}
CARDS["OP13-044"] = {"abilities": [
    {"timing": "when_attacking", "ops": [give_rested(1, "own_leader_or_character", trait_contains=WB)]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP13-045"] = {"abilities": [{"timing": "when_attacking", "require_hand_lte": 4, "ops": [{"op": "draw", "count": 1}]}]}
CARDS["OP13-046"] = {"keywords": ["double_attack"], "abilities": both_turns(once=True, ops=[
    {"op": "replace_leave", "trigger": "ko_or_opp_effect", "optional": True, "target": "self", "cost": "trash_hand", "count": 1,
     "hand_trait_contains": WB}])}
CARDS["OP13-047"] = {"abilities": trash_self_replace(WB)}
CARDS["OP13-048"] = {}
CARDS["OP13-049"] = {}
CARDS["OP13-050"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Boa Hancock", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Boa Hancock", "cost_lte": 3, "from_zone": "hand"}]}]}
CARDS["OP13-051"] = {"abilities": [{"timing": "on_ko", "require_leader_name": "Boa Hancock", "require_leader_name_or_multicolor": True,
                                     "ops": [{"op": "draw", "count": 2}]}]}
CARDS["OP13-052"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_name": "Boa Hancock", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Boa Hancock", "cost_lte": 6, "from_zone": "hand"}]}]}
CARDS["OP13-053"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "trash", "target_kind": "own_character", "trait_contains": WB, "as_cost": True, "optional": True},
    {"op": "draw", "count": 1}, {"op": "grant_keyword", "keyword": "banish", "target_kind": "self", "duration": "turn"}]}],
    "notes": "Q&A: it may trash itself and still draws."}
CARDS["OP13-054"] = {"abilities": [{"timing": "on_play", "require_life_lte": 3, "ops": [{"op": "draw", "count": 2}, give_rested()]}],
                     "notes": "Q&A: with 4 or more Life the DON!! is not given either."}
CARDS["OP13-055"] = {"abilities": [{"timing": "when_attacking", "require_hand_lte": 4, "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": WB, "optional": False, "duration": "turn"}]}]}
CARDS["OP13-056"] = {"abilities": [{"timing": "when_attacking", "require_leader_trait": WB, "ops": [{"op": "draw", "count": 1}]}]}
CARDS["OP13-057"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_life_lte": 1, "ops": [
        dict(rest_don_cost(1), optional=True), {"op": "deny_blocker", "when_leader_attacks": True, "duration": "turn", "optional": False}]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
]}
CARDS["OP13-058"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(1), optional=True),
        {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "power_lte": 3000}]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
]}
CARDS["OP13-059"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "return_to_hand", "count": 1, "target_kind": "own_character", "as_cost": True, "optional": True},
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 6}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}

# ---------------------------------------------------------------- purple 060-078
CARDS["OP13-060"] = {"abilities": trash_self_replace(RP)}
CARDS["OP13-061"] = {"abilities": [{"timing": "on_play", **GIVEN_DON, "ops": [gain_don(1, rested=True), ko_opp(cost_lte=1)]}]}
CARDS["OP13-062"] = {"abilities": [
    {"timing": "on_play", **GIVEN_DON, "ops": [gain_don(1)]},
    {"timing": "when_attacking", "ops": [{"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character",
                                          "base_power_lte": 3000}]},
]}
CARDS["OP13-063"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", **GIVEN_DON, "ops": [gain_don(1, rested=True)]}]}
CARDS["OP13-064"] = {"abilities": [
    *both_turns(ops=[{"op": "negate_effects", "all": True, "target_kind": "own_character", "include_leader": True, "exclude_trait": RP,
                      "optional": False, "duration": "turn"}]),
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(3),
        {"op": "buff", "amount": 2000, "target_kind": "leader", "optional": False, "duration": "until_opp_turn_end"},
        {"op": "buff", "amount": -2000, "all": True, "target_kind": "opponent_character", "optional": False, "duration": "until_opp_turn_end"}]},
], "notes": "Q&A: Characters your opponent plays later do not get −2000."}
CARDS["OP13-065"] = {"abilities": [{"timing": "on_play", "ops": [search(5, RP, exclude_name="Shanks")]}]}
CARDS["OP13-066"] = {"keywords": ["rush"], "abilities": [{"timing": "on_play", **GIVEN_DON, "ops": [
    rest_opp_char(target_kind="opponent_character", cost_lte=5), dict(gain_don(1), at_end_of_turn=True)]}]}
CARDS["OP13-067"] = {"abilities": [{"timing": "on_play", "require_leader_trait": RP, "ops": [*draw_trash(2, 1), gain_don(1, rested=True)]}]}
CARDS["OP13-068"] = {"abilities": [
    *both_turns(require_don_field_gte=8, ops=[{"op": "buff_self", "amount": 2000}]),
    {"timing": "on_play", "require_leader_trait": RP, "ops": [gain_don(1, rested=True)]},
]}
CARDS["OP13-069"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "stage", "cost_lte": 3}]}]}
CARDS["OP13-070"] = {}
CARDS["OP13-071"] = {"abilities": [{"timing": "on_play", "require_don_field_gte": 8, "ops": [ko_opp(base_power_lte=3000)]}]}
CARDS["OP13-072"] = {"abilities": [{"timing": "on_play", "require_leader_trait": RP, **GIVEN_DON, "ops": [gain_don(1, rested=True)]}]}
CARDS["OP13-073"] = {}
CARDS["OP13-074"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Homies", "power_lte": 3000, "from_zone": "hand"}]}]}
CARDS["OP13-075"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_leader_name": "Gol.D.Roger", **GIVEN_DON, "ops": [
        dict(rest_don_cost(1), optional=True), gain_don(1, rested=True)]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
]}
CARDS["OP13-076"] = {"abilities": [
    {"timing": "on_play", "optional": True, **GIVEN_DON, "ops": [dict(rest_don_cost(5), optional=True), debuff_opp(8000)]},
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
]}
CARDS["OP13-077"] = {"abilities": [
    {"timing": "on_play", "optional": True, **GIVEN_DON, "ops": [
        dict(rest_don_cost(3), optional=True), ko_opp(base_power_lte=4000), ko_opp(base_power_lte=3000)]},
    {"timing": "counter_event", "ops": [dict(LEADER_3000, duration="turn")]},
], "notes": "Q&A: base power counts, not current power."}
CARDS["OP13-078"] = {"abilities": both_turns(once=True, on_own_trait_leave_or_ko=RP, victim_by_opp_effect_only=True, ops=[gain_don(1, rested=True)])}

# ---------------------------------------------------------------- black 079-099
CARDS["OP13-079"] = {"abilities": [
    {"timing": "on_game_start", "deck_ban_event_cost_gte": 2, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "trait_contains": "Mary Geoise", "from_zone": "deck"}]},
    {"timing": "activate_main", "once": True, "ops": [{"op": "choose_one", "chooser": "self", "options": [
        {"id": "char", "label": "Trash 1 of your {Celestial Dragons} Characters", "ops": [
            {"op": "trash", "target_kind": "own_character", "trait_contains": CD, "as_cost": True, "optional": True},
            {"op": "draw", "count": 1}]},
        {"id": "hand", "label": "Trash 1 card from your hand", "ops": [trash_hand_cost(), {"op": "draw", "count": 1}]}]}]},
], "notes": "The start-of-game Stage is the first {Mary Geoise} Stage in the shuffled deck (no choice is offered yet)."}
CARDS["OP13-080"] = {"abilities": [
    *protect_7_trash([kw_self("rush")]),
    {"timing": "when_attacking", "require_trash_gte": 10, "ops": [debuff_opp(2000)]},
]}
CARDS["OP13-081"] = {"abilities": [
    *both_turns(require_leader_trait=RA, ops=[{"op": "grant_cost", "amount": 3, "target_kind": "self", "optional": False}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "trash_to_bottom", "count": 1, "owner": "self", "as_cost": True}, give_rested(1, "own_leader_or_character")]},
]}
CARDS["OP13-082"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_leader_name": "Imu", "ops": [
    dict(rest_don_cost(1), optional=True), trash_hand_cost(),
    {"op": "trash", "all": True, "target_kind": "own_character", "optional": False},
    {"op": "play_from_hand", "count": 5, "optional": True, "card_type": "character", "trait_contains": FE, "power_eq": 5000, "different_names": True,
     "from_zone": "trash"}]}], "notes": "Q&A: it trashes itself too."}
CARDS["OP13-083"] = {"abilities": [*protect_7_trash(), {"timing": "on_play", "ops": [search(5, FE)]}]}
CARDS["OP13-084"] = {"abilities": [
    *protect_7_trash(),
    {"timing": "your_turn", "require_trash_gte": 10, "ops": [
        {"op": "set_base_power", "all": True, "target_kind": "own_character", "trait_contains": FE, "amount": 7000, "optional": False}]},
]}
CARDS["OP13-085"] = {}
CARDS["OP13-086"] = {"abilities": [{"timing": "on_play", "ops": [
    search(3, CD, exclude_name="Saint Shalria", trash_rest=True), {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]}]}
CARDS["OP13-087"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [{"op": "trash_deck_top", "count": 1}]}]}
CARDS["OP13-088"] = {}
CARDS["OP13-089"] = {"abilities": [*protect_7_trash([kw_self("blocker")]), {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]}]}
CARDS["OP13-090"] = {}
CARDS["OP13-091"] = {"abilities": [
    *protect_7_trash([kw_self("blocker")]),
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_opp(base_cost_lte=5)]},
]}
CARDS["OP13-092"] = {"abilities": [{"timing": "on_play", "require_life_lte": 3, "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "trait_contains": "Mary Geoise", "cost_eq": 1, "from_zone": "trash"}]}]}
CARDS["OP13-093"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": draw_trash(2, 2)}]}
CARDS["OP13-094"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": CD, "duration": "turn"}]}]}
CARDS["OP13-095"] = {"abilities": [{"timing": "on_play", "optional": True, "require_only_own_chars_trait": CD, "ops": [
    trash_hand_cost(), ko_opp(count=2, base_cost_lte=3)]}]}
CARDS["OP13-096"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, CD, exclude_name="The Five Elders Are at Your Service!!!", trash_rest=True)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP13-097"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_only_own_chars_trait": CD, "require_chars_gte": 1, "ops": [
        dict(rest_don_cost(5), optional=True), ko_opp(base_cost_lte=6)]},
    {"timing": "counter_event", "ops": [LEADER_3000]},
], "notes": "Q&A: with no Characters nothing is K.O.'d."}
CARDS["OP13-098"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_leader_name": "Imu", "ops": [
        dict(rest_don_cost(1), optional=True), ko_opp(target_kind="opponent_stage", cost_eq=7)]},
    {"timing": "counter_event", "require_leader_name": "Imu", "ops": [buff_battle(4000)]},
]}
CARDS["OP13-099"] = {"abilities": [
    {"timing": "your_turn", "require_trash_gte": 19, "ops": [{"op": "buff", "amount": 1000, "target_kind": "leader", "optional": False}]},
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True}, rest_don_cost(3),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": FE, "color": "black",
         "cost_lte_own_don_field": True, "from_zone": "hand"}]},
]}

# ---------------------------------------------------------------- yellow 100-117
CARDS["OP13-100"] = {"abilities": [{"timing": "your_turn", "once": True, "optional": True, "on_own_play_character": True,
                                     "require_played_has_trigger": True, "ops": [give_rested(2, "own_leader_or_character")]}],
                     "notes": "Q&A: the played Character itself may get the DON!!."}
CARDS["OP13-101"] = {}
CARDS["OP13-102"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "require_life_lte_opponent": True, "ops": [
        trash_self_cost(), {"op": "draw", "count": 1}, rest_opp_char(target_kind="opponent_character", cost_lte=3)]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}, rest_opp_char(target_kind="opponent_character", cost_lte=3)]},
], "notes": "Q&A: with more Life than your opponent nothing happens."}
CARDS["OP13-103"] = {}
CARDS["OP13-104"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "require_leader_multicolor": True, "ops": [
    trash_hand_cost(), {"op": "add_life", "count": 1, "optional": True, "position": "top"}]}]}
CARDS["OP13-105"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "reorder_life", "owner": "self", "optional": False}]}]}
CARDS["OP13-106"] = {"abilities": [
    {"timing": "on_trigger", "require_opponent_turn": True, "ops": [{"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "turn"}]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
], "notes": "Q&A: played by its own [Trigger], it does not gain [Blocker] from that [Trigger]."}
CARDS["OP13-107"] = {}
CARDS["OP13-108"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Egghead", "ops": [
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"},
        {"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": False}]},
    {"timing": "trigger", "require_life_lte": 1, "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=7)]},
], "notes": "Q&A: without an {Egghead} Leader your opponent does not add Life to hand either."}
CARDS["OP13-109"] = {"abilities": [
    *both_turns(ops=[{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "self", "cost": "flip_life", "face": "up",
                      "life_position": "top"}]),
    {"timing": "trigger", "ops": draw_trash(2, 1)},
], "notes": "Q&A: a top Life card that is already face-up cannot pay this."}
CARDS["OP13-110"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_trait": "Egghead", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 5, "require_trigger": True, "from_zone": "hand"}]}]}
CARDS["OP13-111"] = {}
CARDS["OP13-112"] = {"abilities": both_turns(require_given_don_gte=2, ops=[kw_self("blocker")])}
CARDS["OP13-113"] = {"abilities": [
    {"timing": "on_play", "ops": [search(4, require_trigger=True, exclude_name="Lilith")]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
], "notes": "Q&A: its [Trigger] does not play it."}


def _flip_then_debuff():
    return [{"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True}, debuff_opp(2000)]


CARDS["OP13-114"] = {"abilities": [
    *[{"timing": t, "optional": True, "ops": _flip_then_debuff()} for t in ("on_play", "when_attacking")],
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]},
]}
CARDS["OP13-115"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(3000),
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn",
         "require_opp_life_lte": 2}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP13-116"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, "Supernovas", card_type="character")]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP13-117"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True}, ko_opp(base_cost_lte=6)]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}

# ---------------------------------------------------------------- 118-120
CARDS["OP13-118"] = {"keywords": ["double_attack"], "abilities": [{"timing": "on_play", "require_leader_multicolor": True, "ops": [
    active(4), no_big_chars()]}], "notes": "Q&A: with a mono-colored Leader the ban does not happen either."}
CARDS["OP13-119"] = {"abilities": [
    *both_turns(require_life_lte=3, ops=[kw_self("rush")]),
    {"timing": "on_play", "ops": [
        give_rested(),
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 4, "owner": "opponent", "if_returned": True,
         "from_zone": "hand"}]},
], "notes": "Q&A: your opponent chooses whether to play; nothing is played if nothing was returned."}
CARDS["OP13-120"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "grant_cost", "amount": 2, "count": 1, "optional": True, "target_kind": "own_character", "duration": "until_opp_turn_end"},
    give_rested()]}], "notes": "Q&A: cost may go above 10."}
