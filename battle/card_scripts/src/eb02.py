"""EB-02 card scripts. Build with: python scripts/build_card_scripts.py eb02"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "EB-02"
CARDS = {}

SHC = "Straw Hat Crew"


def give_rested(n=1, tk="own_leader_or_character", **kw):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": tk, **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def music_event():
    """「Look at 4 cards; reveal up to 1 card with a cost of 4 or more …」/ [Trigger] Activate this card's [Main] effect."""
    return {"abilities": [
        {"timing": "on_play", "ops": [search(4, cost_gte=4)]},
        {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
    ]}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def play_trash(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash", **kw}


def look7_then_play(name, don_gte=3):
    """Carrot / Iceburg: 「If you have 3 or more DON!! … reveal up to 1 [X] … and play up to 1 [X] from your hand.」"""
    return {"abilities": [{"timing": "on_play", "require_don_field_gte": don_gte, "ops": [
        search(7, name_contains=name),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "name_contains": name, "from_zone": "hand"}]}]}


# ---------------------------------------------------------------- red 001-009
CARDS["EB02-001"] = {}
CARDS["EB02-002"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    buff_turn(2000, "own_character", trait_contains="Revolutionary Army", exclude_name="Sabo")]}]}
CARDS["EB02-003"] = {"abilities": [
    {"timing": "opponent_turn", "require_don_attached_gte": 2, "ops": [{"op": "buff_self", "amount": 2000}]},
    {"timing": "on_play", "require_leader_trait": SHC, "ops": [give_rested(1)]},
]}
CARDS["EB02-004"] = {}
CARDS["EB02-005"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "buff_self", "amount": 2000}]},
    {"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": -2000}]},
]}
CARDS["EB02-006"] = {"abilities": [{"timing": "activate_main", "once": True, "require_leader_name_or_trait": True,
                                    "require_leader_name": "Portgas.D.Ace", "require_leader_trait": "Land of Wano", "ops": [
                                        give_rested(1, "leader"), kw_self("rush", "turn")]}],
                     "notes": "Q&A: Rush also needs the Leader condition."}
CARDS["EB02-007"] = {"abilities": [
    {"timing": "on_play", "ops": [buff_turn(1000, count=3), ko_opp(power_lte=3000)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=4000)]},
]}
CARDS["EB02-008"] = music_event()
CARDS["EB02-009"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    {"op": "move_given_don", "optional": True, "trait_contains": SHC}]}]}

# ---------------------------------------------------------------- green 010-021
CARDS["EB02-010"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    dict(don_minus(2), optional=True),
    {"op": "active_don", "count": 2, "optional": True, "require_only_own_chars_trait": SHC},
    {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "until_opp_turn_end", "optional": False,
     "require_only_own_chars_trait": SHC}]}],
    "notes": "Q&A: with no Characters, the 2 DON!! are still returned and nothing else happens."}
CARDS["EB02-011"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Fish-Man|East Blue", "ops": [
    give_rested(1, "leader"),
    {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5, "duration": "until_opp_turn_end"}]}],
    "notes": "Q&A: both parts need the Leader condition."}
CARDS["EB02-012"] = {"abilities": both_turns(require_own_name_on_field="Sarfunkel", ops=[kw_self("blocker")])}
CARDS["EB02-013"] = look7_then_play("Zou")
CARDS["EB02-014"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(name_contains="Gaimon")]}]}
CARDS["EB02-015"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "skip_untap", "count": 1, "optional": True, "target_kind": "opponent_character_rested"},
    {"op": "active_don", "count": 1, "optional": True, "at_end_of_turn": True}]}]}
CARDS["EB02-016"] = {"also_named": ["Tony Tony.Chopper"], "abilities": [{"timing": "on_play", "ops": [play_hand(trait_contains="Animal", cost_lte=3)]}]}
CARDS["EB02-017"] = {"abilities": [{"timing": "on_play", "ops": [search(5, SHC, exclude_name="Nami")]}]}
CARDS["EB02-018"] = {"abilities": [
    {"timing": "on_play", "require_no_other_name": "Buggy", "ops": [
        {"op": "grant_keyword", "keyword": "double_attack", "count": 1, "optional": True, "target_kind": "leader", "duration": "turn"}]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}
CARDS["EB02-019"] = {"abilities": [
    {"timing": "your_turn", "require_opp_chars_count_gte": 2, "ops": [kw_self("rush_character")]},
    {"timing": "on_play", "require_leader_trait": SHC, "ops": [rest_opp_char(cost_lte=4)]},
]}
CARDS["EB02-020"] = music_event()
CARDS["EB02-021"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 6000, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SHC, "duration": "turn"},
        {"op": "skip_untap", "target_kind": "own_character", "same_target_as_prior": True, "optional": False}]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}

# ---------------------------------------------------------------- blue 022-031
CARDS["EB02-022"] = {"abilities": [{"timing": "on_play", "require_chars_power_count_lte": 2, "require_chars_power_count_threshold": 5000,
                                    "ops": [play_hand(power_lte=6000, require_no_effect=True)]}],
                     "notes": "Q&A: this Usopp counts toward the 2."}
CARDS["EB02-023"] = {"abilities": [{"timing": "your_turn", "once": True, "trigger_on": "opp_char_returned_to_hand", "ops": [
    {"op": "look_deck", "count": 3, "position": "top_or_bottom"}]}]}
CARDS["EB02-024"] = {"also_named": ["Usopp"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "draw", "count": 2}, {"op": "hand_to_deck", "count": 2, "position": "bottom", "optional": False},
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1}]}]}
CARDS["EB02-025"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_name": "Donquixote Rosinante",
                                    "ops": [dict(rest_don_cost(1), optional=True),
                                            search(5, card_type="character", cost_lte=2, destination="play", as_rested=True, reveal_adds=False)]}]}
CARDS["EB02-026"] = {"abilities": [{"timing": "on_play", "require_leader_multicolor": True, "require_hand_lte": 5, "ops": [
    {"op": "draw", "count": 2}]}]}
CARDS["EB02-027"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "power_lte": 1000}]}]}
CARDS["EB02-028"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "Whitebeard Pirates", "ops": [
    search(5, card_type="character", cost_eq=2), play_hand(cost_eq=2, as_rested=True)]}],
    "notes": "Q&A: needs a Leader whose type includes Whitebeard Pirates."}
CARDS["EB02-029"] = {}
CARDS["EB02-030"] = {"abilities": [
    {"timing": "counter_event", "ops": [{"op": "replace_battle_ko"}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
], "notes": "Q&A: only Characters on the field when this resolves are covered."}
CARDS["EB02-031"] = music_event()

# ---------------------------------------------------------------- purple 032-041
CARDS["EB02-032"] = look7_then_play("Galley-La Company")
CARDS["EB02-033"] = {"abilities": both_turns(require_own_name_on_field="Merry Go", ops=[kw_self("blocker")])}
CARDS["EB02-034"] = {}
CARDS["EB02-035"] = {"abilities": [
    {"timing": "on_don_returned", "once": True, "require_your_turn": True, "on_return_don_from_field_gte": 2, "ops": [gain_don(1)]},
    {"timing": "on_play", "require_don_field_deficit_gte": 0, "ops": [{"op": "draw", "count": 1}]},
], "notes": "Q&A: 2 or more DON!! must be returned at the same time."}
CARDS["EB02-036"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [
    don_minus(1), search(3, SHC)]}]}
CARDS["EB02-037"] = {"abilities": [
    {"timing": t, "require_leader_trait": SHC, "require_don_field_deficit_gte": 0, "ops": [gain_don(1, rested=True)]}
    for t in ("on_play", "when_attacking")
]}
CARDS["EB02-038"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(trait_contains="Impel Down", cost_lte=2)]}]}
CARDS["EB02-039"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "trait_contains": "GERMA 66",
     "card_type": "character", "power_lte": 4000},
    play_trash(base_power_gte=5000, base_power_lte=7000, same_name_as_trashed=True, require_don_field_deficit_gte=0)]}]}
CARDS["EB02-040"] = music_event()
CARDS["EB02-041"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": SHC, "ops": [{"op": "draw", "count": 1}]},
    {"timing": "activate_main", "optional": True, "rest_self": True, "require_don_field_deficit_gte": 0, "ops": [
        {"op": "grant_cost", "amount": 2, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SHC,
         "duration": "until_opp_turn_end"}]},
]}

# ---------------------------------------------------------------- black 042-051
CARDS["EB02-042"] = {}
CARDS["EB02-043"] = {}
CARDS["EB02-044"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    play_trash(trait_contains="Navy", color="black", cost_lte=4, as_rested=True)]}]}
CARDS["EB02-045"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "as_cost": True},
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": "draw", "label": "Draw 1 card", "ops": [{"op": "draw", "count": 1}]},
        {"id": "trash", "label": "If your opponent has 5 or more cards in hand, they trash 1", "ops": [
            {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "require_opp_hand_gte": 5}]},
    ]}]}]}
CARDS["EB02-046"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "trash_deck_top", "count": 2},
    {"op": "reduce_cost", "amount": -1, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}
CARDS["EB02-047"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_hand_cost(), trash_self_cost(), play_trash(trait_contains="CP", cost_lte=5, exclude_name="Blueno")]}]}
CARDS["EB02-048"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "name_contains": "Laboon", "destination": "hand"}]},
    {"timing": "on_ko", "ops": [play_hand(name_contains="Laboon", cost_lte=4)]},
]}
CARDS["EB02-049"] = {"abilities": [
    {"timing": "on_play", "ops": [give_rested(2, "leader")]},
    {"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_name": "Monkey.D.Garp", "ops": [ko_opp(cost_lte=1)]},
]}
CARDS["EB02-050"] = music_event()
CARDS["EB02-051"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "ko", "label": "K.O. up to 1 opponent Character with cost 2 or less", "ops": [ko_opp(cost_lte=2)]},
    {"id": "cost", "label": "Give up to 1 opponent Character -4 cost this turn", "ops": [
        {"op": "reduce_cost", "amount": -4, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]},
]}]}]}

# ---------------------------------------------------------------- yellow 052-060
CARDS["EB02-052"] = {"abilities": [
    *both_turns(require_leader_trait="Sky Island", ops=[kw_self("rush")]),
    {"timing": "when_attacking", "optional": True, "ops": [
        trash_hand_cost(),
        {"op": "buff_self", "amount": 1000, "duration": "turn", "require_life_lte": 1},
        {"op": "add_life", "count": 1, "optional": True, "position": "top", "require_life_lte": 1}]},
], "notes": "Q&A: the +1000 only happens when the Life condition is met (checked before adding Life)."}
CARDS["EB02-053"] = {"abilities": [
    {"timing": t, "ops": [{"op": "reorder_life", "owner": "self_or_opponent", "look_top": True, "count": 1, "optional": True}]}
    for t in ("on_play", "on_ko")
]}
CARDS["EB02-054"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_life_lte": 2, "ops": [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]}]}
CARDS["EB02-055"] = {"abilities": [{"timing": "trigger", "require_leader_trait": "Fish-Man|Merfolk", "require_life_lte": 2, "ops": [
    self_replay_from_trash(from_zone="hand")]}],
    "notes": "Q&A: the Life count does not include this card."}
CARDS["EB02-056"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "on_play", "ops": [
        search(5, "Scientist", card_type="character", cost_lte=5, exclude_name="Vegapunk", destination="play", reveal_adds=False),
        {"op": "trash_hand", "count": 1, "owner": "self", "optional": False, "require_opp_chars_count_lte": 2}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["EB02-057"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
    {"op": "place_on_life", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 3, "owner": "card_owner",
     "position": "top_or_bottom", "face": "up"}]}]}
CARDS["EB02-058"] = music_event()
CARDS["EB02-059"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(1000),
    play_hand(color="yellow", trait_contains=SHC, name_contains="Sanji", name_or_trait=True, cost_lte=5, require_life_lte=1)]}],
    "notes": "Q&A: a [Sanji] must also be yellow."}
CARDS["EB02-060"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True},
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SHC,
     "duration": "until_opp_turn_end"}]}]}

# ---------------------------------------------------------------- 061
CARDS["EB02-061"] = {"abilities": [
    {"timing": "your_turn", "require_leader_multicolor": True, "require_opp_don_field_gte": 5, "ops": [kw_self("rush")]},
    {"timing": "when_attacking", "once": True, "optional": True, "ops": [
        dict(don_minus(2), active_only=True, optional=True),
        {"op": "set_character_active", "target_kind": "self", "optional": False},
        {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}]},
], "notes": "Q&A: if the opponent drops below 5 DON!!, this Character can no longer attack via Rush."}
