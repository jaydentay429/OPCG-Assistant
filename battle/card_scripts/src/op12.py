"""OP-12 card scripts. Build with: python scripts/build_card_scripts.py op12"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-12"
CARDS = {}

LUFFY = "Monkey.D.Luffy"
ZORO = "Roronoa Zoro"
RAYLEIGH = "Silvers Rayleigh"


def give_rested(n=1, tk="own_leader_or_character", **kw):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": tk, **kw}


def reveal_events(n=2):
    """「You may reveal 2 Events from your hand」(Q&A: two copies of the same Event are fine)."""
    return {"op": "reveal_hand", "count": n, "optional": True, "as_cost": True, "card_type": "event", "owner": "self"}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def to_rayleigh(n):
    """「You may give N active DON!! cards to 1 of your [Silvers Rayleigh]」(Leader or Character; needs N active, Q&A)."""
    return {"op": "attach_don", "count": n, "optional": True, "as_cost": True, "from_active": True, "target_kind": "own_leader_or_character",
            "name_contains": RAYLEIGH}


def counter_char_or_rayleigh(amount=2000):
    """「Up to 1 of your Characters or [Silvers Rayleigh] gains +2000 power during this battle」."""
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": "own_character", "include_leader_if_name": RAYLEIGH,
            "duration": "battle"}


def search_luffy_or_red_event():
    return search(5, name_contains=LUFFY, or_event=True, color="red")


def search_slash_or_green_event():
    return search(5, attr_contains="Slash", or_event=True, color="green")


def leader_3000():
    return {"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}


# ---------------------------------------------------------------- red 001-019
CARDS["OP12-001"] = {"deck_ban_cost_gte": 5, "abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        reveal_events(),
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "base_power_lte": 4000, "duration": "turn"}]},
], "notes": "Deck rule: printed cost 5 or more cannot be included (Q&A: cost reducers do not help)."}
CARDS["OP12-002"] = {}
CARDS["OP12-003"] = {"abilities": [{"timing": "on_ko", "optional": True, "ops": [
    reveal_events(),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "red", "power_lte": 3000, "from_zone": "hand"}]}]}
CARDS["OP12-004"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    reveal_events(), {"op": "buff_self", "amount": 2000, "duration": "turn"}]}]}
CARDS["OP12-005"] = {}
CARDS["OP12-006"] = {"abilities": [{"timing": "on_play", "ops": [search_luffy_or_red_event()]}],
                     "notes": "Q&A: a non-red [Monkey.D.Luffy] may be added; the Event must be red."}
CARDS["OP12-007"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_keyword", "keyword": "rush", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": "Roger Pirates",
     "exclude_name": "Shanks", "duration": "turn"}]}]}
CARDS["OP12-008"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    trash_hand_cost(), debuff_opp(2000, tk="opponent_leader_or_character")]}]}
CARDS["OP12-009"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    reveal_events(), kw_self("rush", "turn"), {"op": "buff_self", "amount": 1000, "duration": "until_opp_turn_end"}]}]}
CARDS["OP12-010"] = {}
CARDS["OP12-011"] = {}
CARDS["OP12-012"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_keyword", "keyword": "blocker", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": "Roger Pirates",
     "exclude_name": "Buggy", "duration": "until_opp_turn_end"}]}]}
CARDS["OP12-013"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [reveal_events(), give_rested(2)]}]}
CARDS["OP12-014"] = {"abilities": [
    {"timing": "on_play", "ops": [search_luffy_or_red_event()]},
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), give_rested(2)]},
], "notes": "Q&A: DON!! given to this Character may be given again (they are rested when it is trashed)."}
CARDS["OP12-015"] = {"abilities": [
    *both_turns(require_given_don_gte=2, ops=[{"op": "buff_self", "amount": 2000}]),
    {"timing": "on_play", "optional": True, "ops": [
        reveal_events(),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "color": "red", "power_lte": 3000, "from_zone": "hand"},
        give_rested(1)]},
]}
CARDS["OP12-016"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        to_rayleigh(2), {"op": "deny_blocker", "duration": "turn", "when_given_card_attacks": True, "optional": False}]},
    {"timing": "counter_event", "ops": [counter_char_or_rayleigh()]},
]}
CARDS["OP12-017"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    to_rayleigh(1),
    search(4, card_type="character", or_event=True, color="red", cost_gte=3, event_ignores_cost=True)]}],
    "notes": "Q&A: both the Event and the cost 3+ Character must be red."}
CARDS["OP12-018"] = {"abilities": [{"timing": "counter_event", "ops": [
    counter_char_or_rayleigh(),
    {"op": "rest_don", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
    {"op": "buff", "amount": -1000, "all": True, "target_kind": "opponent_leader_or_character", "optional": False, "duration": "turn"}]}],
    "notes": "Q&A: with no active DON!! only the +2000 happens."}
CARDS["OP12-019"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        to_rayleigh(1), {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
    {"timing": "counter_event", "ops": [counter_char_or_rayleigh()]},
]}

# ---------------------------------------------------------------- green 020-039
CARDS["OP12-020"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_attached_gte": 3, "require_leader_battled_opp_char": True,
                                    "ops": [{"op": "set_character_active", "target_kind": "leader", "optional": False},
                                            {"op": "cannot_attack_char_base_cost_lte", "count": 7}]}],
                     "notes": "Q&A: a blocked attack where the blocker was a Character counts; a battle cancelled because the Character left does not."}
CARDS["OP12-021"] = {"keywords": ["blocker"], "abilities": both_turns(
    require_leader_attribute="Slash", require_don_rested_gte=6, ops=[{"op": "cannot_be_rested", "target_kind": "self", "optional": False}])}
CARDS["OP12-022"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    {"op": "skip_untap", "count": 1, "optional": True, "target_kind": "opponent_character_rested", "cost_lte": 5}]}]}
CARDS["OP12-023"] = {}
CARDS["OP12-024"] = {"abilities": [
    *both_turns(require_self_active=True, ops=[{"op": "cannot_be_ko", "target_kind": "self", "optional": False}]),
    {"timing": "when_attacking", "require_given_don_gte": 3, "ops": [rest_opp_char(target_kind="opponent_character", base_cost_lte=6)]},
]}
CARDS["OP12-025"] = {}
CARDS["OP12-026"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_opp_char(target_kind="opponent_character", base_cost_lte=4), give_rested(3, "leader", name_contains=ZORO)]}]}
CARDS["OP12-027"] = {"keywords": ["blocker"], "abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "opp_effect_ko", "optional": True, "target": "own_filtered", "attr_contains": "Slash", "cost_lte": 5,
     "exclude_self": True, "cost": "rest_self"}])}
CARDS["OP12-028"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), dict(search_slash_or_green_event(), require_leader_name=ZORO)]}],
    "notes": "Q&A: a non-green <Slash> card may be added."}
CARDS["OP12-029"] = {"abilities": [{"timing": "on_play", "ops": [
    rest_opp_char(target_kind="opponent_character", cost_lte=2), ko_opp(target_kind="opponent_character_rested", base_cost_lte=1)]}]}
CARDS["OP12-030"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "active_don", "count": 4, "optional": True},
    {"op": "cannot_play_from_hand", "card_type": "character", "base_cost_gte": 7, "duration": "turn", "also_effects": True}]}]}
CARDS["OP12-031"] = {"abilities": [{"timing": "on_play", "ops": [
    rest_opp_char(target_kind="opponent_character", base_cost_lte=6), give_rested(3, "leader", name_contains=ZORO)]}]}
CARDS["OP12-032"] = {}
CARDS["OP12-033"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "ops": [
    rest_opp_char(target_kind="opponent_character", cost_lte=5)]}]}
CARDS["OP12-034"] = {"abilities": [{"timing": "on_play", "require_leader_attribute": "Slash", "ops": [search_slash_or_green_event()]}]}
CARDS["OP12-035"] = {}
CARDS["OP12-036"] = {"abilities": both_turns(
    require_leader_attribute="Slash", cannot_play_by_effect_from_hand=True, ops=[
        {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "attacker_attribute": "Slash", "optional": False},
        {"op": "buff_self", "amount": 1000}]),
    "notes": "Q&A: only playing it from the hand by an effect is forbidden (from the trash is fine). "
             "The hand ban is read from these abilities whatever the Leader."}
CARDS["OP12-037"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(3), optional=True),
        {"op": "rest_character", "count": 2, "optional": True, "target_kind": "opponent_character", "include_don": True}]},
    {"timing": "counter_event", "ops": [leader_3000()]},
]}
CARDS["OP12-038"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        dict(rest_don_cost(2), optional=True), ko_opp(count=2, target_kind="opponent_character_rested", base_cost_lte=4)]},
    {"timing": "counter_event", "ops": [leader_3000()]},
]}
CARDS["OP12-039"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "set_character_active", "target_kind": "leader", "name_contains": ZORO, "optional": False}]},
    {"timing": "trigger", "ops": [{"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
]}

# ---------------------------------------------------------------- blue 040-060
NAVY = "Navy"
SHC = "Straw Hat Crew"
SANJI = "Sanji"
LAW = "Trafalgar Law"


def activate_event_from_hand(**kw):
    """「Activate up to 1 … Event from your hand」: resolve its [Main] without paying its printed cost (Q&A OP12-041)."""
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "event", "from_zone": "hand", **kw}


CARDS["OP12-040"] = {"abilities": both_turns(on_hand_trash_by_own_effect=True, require_effect_source_trait=NAVY, ops=[
    {"op": "draw", "count": 1, "equal_trashed": True}]),
    "notes": "Q&A: also when a Navy card's replacement cost trashes (OP12-053). Q&A OP12-056: the draw happens after the "
             "trashing effect finishes."}
CARDS["OP12-041"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        don_minus(1), activate_event_from_hand(trait_contains=SHC, base_cost_lte=3)]},
    {"timing": "when_attacking", "require_don_field_deficit_gte": 0, "ops": [gain_don(1, rested=True)]},
], "notes": "Q&A: costs printed in the Event's text (e.g. DON!! −2) are still paid; only [Main] effects."}
CARDS["OP12-042"] = {"abilities": [
    *both_turns(require_chars_base_cost_count_gte=2, require_chars_base_cost_gte=5, ops=[
        {"op": "grant_cost", "amount": 1, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "ops": [{"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 1}]},
]}
CARDS["OP12-043"] = {"abilities": [
    *both_turns(require_hand_gte=5, ops=[{"op": "grant_cost", "amount": 1, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(),
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "until_opp_turn_end"}]},
]}
CARDS["OP12-044"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": NAVY, "ops": [{"op": "draw", "count": 2}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [trash_hand_cost(), give_rested(1)]},
]}
CARDS["OP12-045"] = {}
CARDS["OP12-046"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "trash_hand", "count": 2, "owner": "self", "optional": False}]},
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(), {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 5}]},
], "notes": "Q&A: with fewer cards in hand, trash as many as you can."}
CARDS["OP12-047"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), search(5, NAVY, max_add=2, exclude_name="Sengoku")]}]}
CARDS["OP12-048"] = {"abilities": [{"timing": "opponent_turn", "ops": [
    {"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "trait_contains": NAVY, "color": "blue",
     "cost": "trash_hand", "also_rest_self": True}]}],
    "notes": "Q&A: needs this Character active and a card in hand; it may save itself."}
CARDS["OP12-049"] = {}
CARDS["OP12-050"] = {"keywords": ["blocker"]}
CARDS["OP12-051"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    trash_hand_cost(), {"op": "deny_blocker", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 4,
                        "duration": "turn"}]}]}
CARDS["OP12-052"] = {}
CARDS["OP12-053"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "self", "cost": "trash_hand"}]),
    {"timing": "opponent_turn", "require_leader_trait": NAVY, "ops": [
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"}, {"op": "buff_self", "amount": 1000}]},
]}
CARDS["OP12-054"] = {"abilities": [{"timing": "on_play", "require_leader_trait": "The Seven Warlords of the Sea", "ops": [
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1, "exclude_self": True}]}]}
CARDS["OP12-055"] = {}
CARDS["OP12-056"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": NAVY, "color": "blue", "power_lte": 8000,
     "exclude_name": "Monkey.D.Garp", "from_zone": "hand"}]}]}
CARDS["OP12-057"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(4000), {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), {"op": "draw", "count": 1}]},
]}
CARDS["OP12-058"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Whitebeard Pirates", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Whitebeard Pirates", "cost_lte": 9,
         "from_zone": "deck_top"},
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "effect_played_only": True, "duration": "turn"}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
], "notes": "Q&A: a revealed card that is not played stays face-down on top of the deck."}
CARDS["OP12-059"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": SANJI, "ops": [{"op": "draw", "count": 1}]},
    {"timing": "counter_event", "require_trash_events_gte": 4, "ops": [
        {"op": "buff", "amount": 4000, "target_kind": "leader", "duration": "battle", "optional": True}]},
], "notes": "Q&A: this card counts too (3 other Events in the trash are enough)."}
CARDS["OP12-060"] = {"abilities": [{"timing": "on_play", "require_leader_multicolor": True, "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "bounce", "label": "Return up to 1 opponent's cost 4 or less Character to hand", "ops": [
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4}]},
    {"id": "draw", "label": "If you have 6 or less cards in hand, draw 2", "ops": [{"op": "draw", "count": 2, "require_hand_lte": 6}]}]}]}],
    "notes": "Q&A: the hand size is counted after this Event left the hand."}

# ---------------------------------------------------------------- purple 061-080
CARDS["OP12-061"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "ko", "optional": True, "target": "own_filtered", "name_contains": LAW,
                                 "cost": "life_to_hand", "life_position": "top"}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        don_minus(1), {"op": "hand_cost_reduce", "amount": -2, "name_contains": LAW, "cost_gte": 4, "next_only": True}]},
], "notes": "Q&A: playing other cards (or a Law with cost 3 or less, or a free Law) does not use up the reduction."}
CARDS["OP12-062"] = {"abilities": [{"timing": "on_play", "require_leader_name": SANJI, "require_don_field_deficit_gte": 0, "ops": [
    gain_don(1, rested=True), {"op": "draw", "count": 1}]}]}
CARDS["OP12-063"] = {"keywords": ["blocker"], "abilities": both_turns(require_trash_events_gte=4, ops=[
    {"op": "buff_self", "amount": 2000}, {"op": "grant_cost", "amount": 5, "target_kind": "self", "optional": False}])}
CARDS["OP12-064"] = {}
CARDS["OP12-065"] = {"abilities": [
    *both_turns(require_trash_events_gte=4, ops=[kw_self("blocker")]),
    {"timing": "on_ko", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "card_type": "event"}]},
]}
CARDS["OP12-066"] = {"abilities": both_turns(require_trash_events_gte=4, ops=[kw_self("blocker")])}
CARDS["OP12-067"] = {}
CARDS["OP12-068"] = {}
CARDS["OP12-069"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "require_leader_trait": "Baroque Works", "ops": [
    don_minus(1), buff_battle(2000)]}]}
CARDS["OP12-070"] = {"abilities": [
    *both_turns(ops=[{"op": "buff_self", "amount": 1000, "per_trash_events": 5}]),
    *both_turns(ops=[{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "self", "cost": "return_don", "don_count": 1}]),
]}
CARDS["OP12-071"] = {"abilities": [{"timing": "on_play", "ops": [search(4, name_contains=SANJI, or_event=True)]}]}
CARDS["OP12-072"] = {"abilities": [{"timing": "on_don_returned", "require_your_turn": True, "require_leader_name": SANJI, "ops": [
    kw_self("rush", "turn")]}]}
CARDS["OP12-073"] = {"abilities": [{"timing": "on_play", "require_don_field_deficit_gte": 0, "ops": [
    gain_don(1),
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "name_contains": "Donquixote Rosinante", "optional": False,
     "duration": "until_opp_turn_end"},
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": "Heart Pirates",
     "exclude_name": "Donquixote Rosinante", "optional": False, "duration": "until_opp_turn_end"}]}],
    "notes": "Q&A: with more DON!! than the opponent, nothing happens (no +1000 either)."}
CARDS["OP12-074"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {**trash_hand_cost(), "card_type": "event"}, dict(gain_don(1), require_leader_name=SANJI)]}]}
CARDS["OP12-075"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(cost_lte=3), {"op": "gain_don", "count": 1, "owner": "opponent", "optional": True}]},
    {"timing": "trigger", "optional": True, "ops": [don_minus(1), self_replay_from_trash()]},
], "notes": "Q&A: the opponent decides whether to add the DON!!."}
CARDS["OP12-076"] = {}
CARDS["OP12-077"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": LAW,
         "duration": "turn"},
        {"op": "deny_blocker", "duration": "turn", "when_buffed_card_attacks": True, "optional": False}]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP12-078"] = {"abilities": [{"timing": "on_play", "require_don_field_deficit_gte": 0, "ops": [
    {"op": "draw", "count": 1}, debuff_opp(3000)]}],
    "notes": "Q&A: with more DON!! than the opponent, the −3000 does not happen either."}
CARDS["OP12-079"] = {"abilities": [{"timing": "on_play", "require_leader_name": SANJI, "ops": [search(3, reveal_adds=False)]}],
                     "notes": "Q&A: the added card is not revealed."}
CARDS["OP12-080"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "return_to_bottom", "target_kind": "own_stage", "as_cost": True, "optional": False},
        dict(search(3, card_type="event"), require_leader_name=SANJI)]},
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}


# ---------------------------------------------------------------- black 081-098
RA = "Revolutionary Army"
SUPERNOVAS = "Supernovas"


def ra_cost(n, blocker=False):
    """「If your Leader has the {Revolutionary Army} type, this Character gains (+[Blocker] and) +N cost」."""
    ops = [kw_self("blocker")] if blocker else []
    return both_turns(require_leader_trait=RA, ops=[*ops, {"op": "grant_cost", "amount": n, "target_kind": "self", "optional": False}])


def trigger_draw_mill():
    return {"timing": "trigger", "ops": [{"op": "draw", "count": 1}, {"op": "trash_deck_top", "count": 1, "optional": False}]}


CARDS["OP12-081"] = {"abilities": [
    {"timing": "when_attacking", "vs_leader_only": True, "require_own_char_cost_gte": 8, "require_own_char_cost_count_gte": 2,
     "ops": [{"op": "draw", "count": 1}]},
    {"timing": "on_opponent_play", "once": True, "optional": True, "require_played_base_cost_gte": 8, "or_played_by_character_effect": True,
     "ops": [{"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": False}]},
], "notes": "Q&A: a Character played by a [Trigger] is not played by a Character effect; only 1 Life card even if both conditions hold; "
            "you may skip one play and use it on a later one. Cost 8 for the draw counts the current cost (RA cost boosts count)."}
CARDS["OP12-082"] = {}
CARDS["OP12-083"] = {}
CARDS["OP12-084"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_leader_trait": RA, "ops": [
    {"op": "trash_deck_top", "count": 3, "optional": False}]}]}
CARDS["OP12-085"] = {"abilities": [
    *ra_cost(3),
    {"timing": "when_attacking", "require_leader_trait": RA, "require_opp_hand_gte": 5, "ops": [
        {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}]},
]}
CARDS["OP12-086"] = {"abilities": [{"timing": "on_play", "require_leader_trait": RA, "ops": [
    search(3, RA, name_contains="Nico Robin", name_or_trait=True, exclude_name="Koala", trash_rest=True, order_bottom=False)]}]}
CARDS["OP12-087"] = {"abilities": [
    *both_turns(require_leader_name="Koala|Monkey.D.Luffy", ops=[
        kw_self("blocker"), {"op": "grant_cost", "amount": 3, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(), {"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False, "require_opp_hand_gte": 5}]},
]}
CARDS["OP12-088"] = {}
CARDS["OP12-089"] = {"abilities": [
    *ra_cost(4, blocker=True),
    {"timing": "on_ko", "require_leader_trait": RA, "ops": [ko_opp(base_cost_lte=4)]},
]}
CARDS["OP12-090"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "trash_deck_top", "count": 2, "as_cost": True},
    {"op": "reduce_cost", "amount": -2, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}
CARDS["OP12-091"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "as_cost": True},
    {"op": "buff", "amount": 2000, "count": 2, "optional": True, "target_kind": "own_character", "trait_contains": "SMILE", "duration": "turn"}]}]}
CARDS["OP12-092"] = {}
CARDS["OP12-093"] = {"abilities": ra_cost(4)}
CARDS["OP12-094"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "trait_contains": RA, "as_cost": True},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 6, "from_zone": "trash",
     "require_leader_trait": RA}]}]}
CARDS["OP12-095"] = {"abilities": [*ra_cost(4), {"timing": "on_play", "ops": [
    {"op": "draw", "count": 1}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]}]}
CARDS["OP12-096"] = {"abilities": [
    {"timing": "on_play", "require_no_own_char_cost_gte": 8, "ops": [ko_opp(cost_lte=4)]},
    {"timing": "on_play", "require_own_char_cost_gte": 8, "ops": [ko_opp(cost_lte=6)]},
    trigger_draw_mill(),
], "notes": "With a cost 8+ Character the target limit becomes cost 6 or less (covers cost 4 or less too)."}
CARDS["OP12-097"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, RA, exclude_name="Captains Assembled", trash_rest=True, order_bottom=False)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP12-098"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "buff", "amount": 2000, "optional": False, "same_target_as_prior": True, "duration": "battle", "require_own_char_cost_gte": 8,
         "require_chars_trait": RA}]},
    trigger_draw_mill(),
]}

# ---------------------------------------------------------------- yellow 099-119
LAW_Y = "Trafalgar Law"
CARDS["OP12-099"] = {"abilities": [{"timing": "your_turn", "on_life_leave": True, "on_life_leave_from": "either", "ops": [
    {"op": "draw", "count": 1}, {"op": "cannot_draw_by_effect", "duration": "turn"}]}],
    "notes": "Q&A: either player's Life; with 2 copies the second draw is blocked by the first's restriction."}
CARDS["OP12-100"] = {"abilities": [
    *both_turns(require_life_lte=3, ops=[kw_self("blocker"), {"op": "grant_cost", "amount": 3, "target_kind": "self", "optional": False}]),
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top", "optional": True, "as_cost": True, "owner": "self"},
        {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["OP12-101"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_trait": SUPERNOVAS, "ops": [
        {"op": "buff", "amount": 1000, "target_kind": "leader", "optional": False, "duration": "until_opp_turn_end"}]},
    {"timing": "trigger", "require_leader_trait": SUPERNOVAS, "ops": [self_replay_from_trash()]},
], "notes": "Without a {Supernovas} Leader the rest cost does nothing, so it is not offered."}
CARDS["OP12-102"] = {"abilities": [
    *both_turns(ops=[{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "base_cost_lte": 6,
                      "cost": "flip_life", "face": "up", "life_position": "top"}]),
    {"timing": "opponent_turn", "require_no_other_name": "Shirahoshi", "require_no_other_base_cost_eq": 2, "ops": [
        {"op": "buff_all_own", "amount": 2000, "include_leader": False, "trait_contains": "Neptunian"}]},
], "notes": "Q&A: it can save itself. A top Life card already face-up cannot pay."}
CARDS["OP12-103"] = {}
CARDS["OP12-104"] = {"abilities": [{"timing": "trigger", "ops": [ko_opp(cost_lte=4)]}]}
CARDS["OP12-105"] = {"abilities": [{"timing": "on_play", "require_your_turn": True, "ops": [
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": LAW_Y,
     "duration": "turn"}]}]}
CARDS["OP12-106"] = {"keywords": ["blocker"]}
CARDS["OP12-107"] = {"abilities": [
    {"timing": "your_turn", "require_life_lte": 2, "ops": [kw_self("rush")]},
    {"timing": "on_ko", "require_opponent_turn": True, "ops": [{"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
]}
CARDS["OP12-108"] = {"abilities": [{"timing": "on_play", "ops": [search(5, name_contains=LAW_Y)]}]}
CARDS["OP12-109"] = {"abilities": [{"timing": "trigger", "ops": [ko_opp(cost_lte=1), {"op": "trigger_card_to_hand"}]}]}
CARDS["OP12-110"] = {}
CARDS["OP12-111"] = {}
CARDS["OP12-112"] = {"abilities": [{"timing": "trigger", "require_leader_multicolor": True, "ops": [{"op": "draw", "count": 2}]}]}
CARDS["OP12-113"] = {"abilities": [
    {"timing": "on_ko", "require_leader_trait": SUPERNOVAS, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": SUPERNOVAS, "cost_lte": 4,
         "as_rested": True, "from_zone": "hand"}]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=1), {"op": "trigger_card_to_hand"}]},
]}
CARDS["OP12-114"] = {}
CARDS["OP12-115"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(2000),
    {"op": "add_from_trash", "count": 1, "optional": True, "name_contains": LAW_Y, "card_type": "any", "require_life_lte": 2, "destination": "hand"}]}]}
CARDS["OP12-116"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, "Shandian Warrior", max_add=2, card_type="character", name_contains="Mont Blanc Noland",
                                         name_or_trait=True)]},
    {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP12-117"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(5),
        {"op": "place_on_life", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 9, "owner": "card_owner",
         "position": "top_or_bottom", "face": "down", "require_leader_trait": SUPERNOVAS}]},
    {"timing": "counter_event", "ops": [leader_3000()]},
]}
CARDS["OP12-118"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_rested_cards_gte": 8, "ops": [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "owner": "self", "optional": False},
    {"op": "active_don", "count": 1, "optional": True}]}],
    "notes": "Q&A: with 7 or fewer rested cards the DON!! is not set active either."}
CARDS["OP12-119"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        trash_hand_cost(), {"op": "add_life", "count": 1, "optional": True, "position": "top"},
        {"op": "grant_cost", "amount": 2, "target_kind": "self", "optional": False, "duration": "until_opp_turn_end"}]},
    {"timing": "on_ko", "require_opponent_turn": True, "ops": [{"op": "add_life", "count": 1, "optional": True, "position": "top"}]},
]}
