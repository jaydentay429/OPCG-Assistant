"""OP-09 card scripts. Build with: python scripts/build_card_scripts.py op09"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-09"
CARDS = {}

RH = "Red-Haired Pirates"
ODY = "ODYSSEY"
CG = "Cross Guild"
BB = "Blackbeard Pirates"
RA = "Revolutionary Army"
SHC = "Straw Hat Crew"
KID = "Kid Pirates"


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def trash_own_hand(n=1, **kw):
    return {"op": "trash_hand", "count": n, "owner": "self", "optional": False, **kw}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def return_any_don():
    """「You may return 1 or more DON!! cards from your field to your DON!! deck」."""
    return {"op": "return_don", "any_number": True, "count": 10, "owner": "self", "as_cost": True, "optional": True}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def rest_self_cost():
    return {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True}


def rested_chars(n=2, **ab):
    return dict(ab, require_rested_own_chars_gte=n)


def life_total_trigger(**kw):
    """[Trigger] 「If your Leader has the {Revolutionary Army} type and you and your opponent have a total of 5 or less Life cards, play this card.」"""
    ab = {"timing": "trigger", "require_total_life_lte": 5, "ops": [self_replay_from_trash(from_zone="hand")]}
    ab.update(kw)
    return ab


# ---------------------------------------------------------------- leaders
CARDS["OP09-001"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    debuff_opp(1000, tk="opponent_leader_or_character")]}],
    "notes": "Q&A: works on a Leader or Character attack; skipping one attack keeps it for a later attack."}
CARDS["OP09-022"] = {"abilities": [
    *both_turns(ops=[{"op": "play_characters_rested"}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        dict(rest_don_cost(3), optional=True), gain_don(1, rested=True),
        play_hand(trait_contains=ODY, cost_lte=5)]},
], "notes": "Q&A: Characters played rested this way do not count as rested by your effect."}
CARDS["OP09-042"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    dict(rest_don_cost(5), optional=True), trash_hand_cost(), play_hand(trait_contains=CG)]}]}
CARDS["OP09-061"] = {"abilities": [
    *both_turns(require_don_attached_gte=1, ops=[
        {"op": "grant_cost", "amount": 1, "all": True, "target_kind": "all_own", "optional": False}]),
    {"timing": "on_don_returned", "once": True, "require_your_turn": True, "on_return_don_from_field_gte": 2, "ops": [
        gain_don(1), gain_don(1, rested=True)]},
], "notes": "Q&A: the 2 or more DON!! must be returned at the same time."}
CARDS["OP09-062"] = {"keywords": ["banish"], "abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    dict(trash_hand_cost(), require_trigger=True), gain_don(1, rested=True)]}]}
CARDS["OP09-081"] = {"abilities": [
    *both_turns(ops=[{"op": "negate_on_play", "side": "self", "duration": "permanent"}]),
    {"timing": "activate_main", "optional": True, "ops": [
        trash_hand_cost(), {"op": "negate_on_play", "side": "opponent", "duration": "until_opp_turn_end"}]},
], "notes": "Q&A: [On Play] cards can still be played; their [On Play] does nothing. [When Attacking] still works."}

# ---------------------------------------------------------------- red 002-021, 118
CARDS["OP09-002"] = {"abilities": [{"timing": "on_play", "ops": [search(5, RH)]}]}
CARDS["OP09-003"] = {"abilities": [{"timing": "when_attacking", "ops": [debuff_opp(2000)]}]}
CARDS["OP09-004"] = {"keywords": ["rush"], "abilities": both_turns(ops=[
    {"op": "buff", "amount": -1000, "all": True, "target_kind": "opponent_character", "optional": False}])}
CARDS["OP09-005"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_opp_chars_count_gte": 2,
                                                             "require_opp_chars_base_power_gte": 5000, "ops": [
                                                                 draw(2), trash_own_hand(1)]}]}
CARDS["OP09-006"] = {}
CARDS["OP09-007"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "leader", "power_lte": 4000, "duration": "turn"}]}]}
CARDS["OP09-008"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_bottom", "target_kind": "self", "as_cost": True}, debuff_opp(3000)]}]}
CARDS["OP09-009"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "trash", "optional": True, "target_kind": "opponent_character", "power_lte": 6000}]}],
    "notes": "Q&A: a trashed Character's [On K.O.] does not activate."}
CARDS["OP09-010"] = {"abilities": [
    {"timing": "on_play", "ops": [play_hand(name_contains="Monster")]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [{"op": "buff_self", "amount": 2000, "duration": "turn"}]},
]}
CARDS["OP09-011"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_trait": RH, "ops": [
    debuff_opp(2000)]}]}
CARDS["OP09-012"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "effect_ko", "target": "own_filtered", "name_contains": "Bonk Punch", "exclude_self": True,
     "cost": "trash_self", "optional": True}])}
CARDS["OP09-013"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "leader",
                                   "duration": "until_opp_turn_end"}]},
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [debuff_opp(1000)]},
]}
CARDS["OP09-014"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "deny_blocker", "count": 1, "optional": True, "target_kind": "opponent_character", "power_lte": 4000, "duration": "turn"}]}],
    "notes": "Q&A: the chosen Character stays unable to block even if its power rises later."}
CARDS["OP09-015"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "require_leader_trait": RH, "ops": [
    ko_opp(base_power_lte=6000)]}]}
CARDS["OP09-016"] = {}
CARDS["OP09-017"] = {"abilities": both_turns(require_don_attached_gte=1, require_leader_trait=KID, require_leader_power_gte=7000, ops=[
    kw_self("rush")])}
CARDS["OP09-018"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(count=2, total_power_lte=4000)]}],
                     "notes": "Q&A: one Character is fine; power after −power effects counts toward the total."}
CARDS["OP09-019"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": RH, "ops": [debuff_opp(3000), draw(1, require_opp_char_power_gte=5000)]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP09-020"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, RH, exclude_name="Come On!! We'll Fight You!!")]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP09-021"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_trait": RH, "ops": [
    debuff_opp(1000)]}]}
CARDS["OP09-118"] = {"keywords": ["rush"], "abilities": both_turns(on_opp_blocker=True, require_either_life_lte=0, ops=[{"op": "win_game"}]),
                     "notes": "Q&A: only when the opponent activates [Blocker]; Life going to 0 from an [On Block] effect does not count."}

# ---------------------------------------------------------------- green 023-041
CARDS["OP09-023"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": ODY, "ops": [{"op": "active_don", "count": 3, "optional": True}]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [dict(rest_don_cost(1), optional=True), buff_battle(2000)]},
]}
CARDS["OP09-024"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [draw(2), trash_own_hand(2)]}]}
CARDS["OP09-025"] = {"abilities": both_turns(require_leader_trait=ODY, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "vs_leader_only": True, "optional": False}])}
CARDS["OP09-026"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [ko_opp(cost_lte=5)]}]}
CARDS["OP09-027"] = {"abilities": [{"timing": "when_attacking", "once": True, "require_rested_own_chars_gte": 3, "ops": [draw(1)]}]}
CARDS["OP09-028"] = {"abilities": [{"timing": "on_ko", "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash", "trait_any": [ODY, SHC],
     "cost_lte": 4, "as_rested": True}]}]}
CARDS["OP09-029"] = {"abilities": [{"timing": "end_of_your_turn", "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": ODY, "cost_lte": 4}]}]}
CARDS["OP09-030"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character"},
    play_hand(trait_contains=ODY, cost_lte=3, exclude_name="Trafalgar Law")]}],
    "notes": "Q&A: this Character itself may be returned."}
CARDS["OP09-031"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "require_rested_own_chars_gte": 2, "ops": [
    {"op": "set_character_active", "target_kind": "self", "optional": False}]}]}
CARDS["OP09-032"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "ops": [
    {"op": "set_character_active", "target_kind": "self", "optional": False}]}],
    "notes": "Q&A: it can then block the same attack."}
CARDS["OP09-033"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [
    {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "trait_any": [ODY, SHC], "duration": "until_opp_turn_end", "optional": False}]}],
    "notes": "「by effects」: the engine protects against the opponent's effects (own effects that K.O. your own Characters are not modelled)."}
CARDS["OP09-034"] = {"abilities": [{"timing": "on_play", "ops": [
    search(5, "Thriller Bark Pirates", name_contains="Dracule Mihawk", name_or_trait=True), trash_own_hand(1)]}]}
CARDS["OP09-035"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [rest_opp_char(cost_lte=5)]}]}
CARDS["OP09-036"] = {"abilities": [{"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6, "include_don": True}]}]}
CARDS["OP09-037"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, ODY, exclude_name="Lim")]},
    {"timing": "end_of_your_turn", "require_rested_own_chars_gte": 3, "ops": [{"op": "set_character_active", "target_kind": "self",
                                                                               "optional": False}]},
], "notes": "Q&A: 3 rested Characters other than this one are needed; only this Character is set active."}
CARDS["OP09-038"] = {}
CARDS["OP09-039"] = {"abilities": [
    {"timing": "counter_event", "require_leader_trait": ODY, "require_rested_own_chars_gte": 2, "ops": [{
        "op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
    {"timing": "trigger", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=4)]},
]}
CARDS["OP09-040"] = {"abilities": [
    {"timing": "on_play", "require_rested_own_chars_gte": 2, "ops": [ko_opp(cost_lte=4)]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}
CARDS["OP09-041"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "set_character_active", "count": 2, "optional": True, "target_kind": "own_character", "require_leader_trait": ODY,
         "require_rested_own_chars_gte": 2}]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
], "notes": "Q&A: a Character set active by this [Counter] cannot block in this battle (the Block Step is over)."}

# ---------------------------------------------------------------- blue 043-060
CARDS["OP09-043"] = {"abilities": [{"timing": "on_ko", "require_leader_trait": CG, "ops": [play_hand(cost_lte=5, exclude_name="Alvida")]}]}
CARDS["OP09-044"] = {"abilities": [{"timing": "when_attacking", "ops": [
    search(5, trait_any=["Land of Wano", "Whitebeard Pirates"]), trash_own_hand(1)]}]}
CARDS["OP09-045"] = {"abilities": both_turns(require_own_name_gte=1, require_own_name_contains="Buggy|Mohji", ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["OP09-046"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(trait_any=[CG, "Baroque Works"], cost_lte=5)]}]}
CARDS["OP09-047"] = {"keywords": ["double_attack"], "abilities": [{"timing": "on_ko", "ops": [draw(2), trash_own_hand(1)]}]}
CARDS["OP09-048"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [draw(2), trash_own_hand(1)]}]}
CARDS["OP09-049"] = {}
CARDS["OP09-050"] = {"abilities": [{"timing": "when_attacking", "ops": [search(5, card_type="event", color="blue")]}]}
CARDS["OP09-051"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character"},
    {"op": "return_to_bottom", "target_kind": "self", "optional": False, "require_own_char_cost_gte": 5,
     "require_own_char_cost_count_lte": 4}]}],
    "notes": "Counts your own Characters with a cost of 5 or more (this one included)."}
CARDS["OP09-052"] = {"abilities": [{"timing": "on_ko", "on_ko_by_opponent_effect": True, "require_opponent_turn": True, "optional": True, "ops": [
    trash_hand_cost(), self_replay_from_trash(as_rested=True)]}],
    "notes": "Q&A: the hand trash is paid when this Character is K.O.'d by the opponent's effect on their turn."}
CARDS["OP09-053"] = {"abilities": [{"timing": "on_play", "ops": [search(5, name_contains="Richie"), play_hand(name_contains="Richie")]}]}
CARDS["OP09-054"] = {"keywords": ["blocker"]}
CARDS["OP09-055"] = {}
CARDS["OP09-056"] = {"abilities": [{"timing": "on_play", "ops": [search(4, trait_any=[CG, "Baroque Works"], exclude_name="Mr.3(Galdino)")]}]}
CARDS["OP09-057"] = {"abilities": [
    {"timing": "on_play", "ops": [search(4, CG)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP09-058"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "return_to_hand", "count": 1, "optional": False, "target_kind": "opponent_character", "cost_lte": 6,
                                   "chooser": "opponent"}]},
    {"timing": "trigger", "ops": [{"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 3}]},
], "notes": "Q&A: the opponent picks; a Character that cannot be removed may be picked and stays."}
CARDS["OP09-059"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(3000), {"op": "trash_hand", "count": 2, "any_number": True, "optional": True, "owner": "self"},
                                                            {"op": "trash_deck_top", "count": 2, "equal_trashed": True}]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP09-060"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "hand_to_deck", "count": 2, "position": "bottom", "as_cost": True, "optional": True, "owner": "self"},
    {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True},
    draw(2, require_leader_trait=CG)]}]}

# ---------------------------------------------------------------- purple 063-080, 119
CARDS["OP09-063"] = {}
CARDS["OP09-064"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "leader", "trait_contains": KID}]}]}
CARDS["OP09-065"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    return_any_don(), kw_self("rush", "turn"), rest_opp_char(cost_lte=6)]}]}
CARDS["OP09-066"] = {"abilities": [{"timing": "on_play", "require_don_field_deficit_gte": 1, "ops": [ko_opp(cost_lte=3)]}]}
CARDS["OP09-067"] = {}
CARDS["OP09-068"] = {"abilities": [{"timing": "end_of_your_turn", "optional": True, "ops": [
    return_any_don(), {"op": "set_character_active", "target_kind": "self", "optional": False},
    kw_self("blocker", "until_opp_turn_end")]}],
    "notes": "Q&A: the [Blocker] gained this way is not removed by negating this Character's effects."}
CARDS["OP09-069"] = {"abilities": [{"timing": "on_play", "ops": [search(4, trait_any=[SHC, "Heart Pirates"], cost_gte=2)]}]}
CARDS["OP09-070"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    return_any_don(), {"op": "attach_don", "count": 2, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}]}]}
CARDS["OP09-071"] = {"keywords": ["blocker"]}
CARDS["OP09-072"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(2), trash_hand_cost(), draw(2)]}]}
CARDS["OP09-073"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [return_any_don(), debuff_opp(2000, count=2)]}]}
CARDS["OP09-074"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]}]}
CARDS["OP09-075"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True},
    gain_don(1) | {"require_leader_trait": KID}]}]}
CARDS["OP09-076"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [return_any_don(), gain_don(1)]}]}
CARDS["OP09-077"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(2), ko_opp(power_lte=6000)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP09-078"] = {"abilities": [{"timing": "counter_event", "optional": True, "ops": [
    don_minus(2), trash_hand_cost(), buff_battle(4000, require_leader_trait=SHC), draw(2, require_leader_trait=SHC)]}],
    "notes": "No Q&A: the Leader condition is read as covering the draw too."}
CARDS["OP09-079"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(2), rest_opp_char(cost_lte=5), draw(1)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP09-080"] = {"abilities": [{"timing": "opponent_turn", "optional": True, "on_own_trait_leave_or_ko": SHC, "victim_by_opp_effect_only": True,
                                    "ops": [{"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True},
                                            gain_don(1, rested=True)]}]}
CARDS["OP09-119"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [return_any_don(), draw(1), kw_self("rush", "turn")]}]}

# ---------------------------------------------------------------- black 082-099
CARDS["OP09-082"] = {}
CARDS["OP09-083"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_trait": BB, "ops": [
        {"op": "reduce_cost", "amount": -3, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]},
    {"timing": "on_ko", "ops": [draw(1)]},
]}
CARDS["OP09-084"] = {"abilities": [{"timing": "activate_main", "once": True, "require_leader_trait": BB, "ops": [
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": k, "label": label, "ops": [kw_self(k, "until_opp_turn_end")]}
        for k, label in (("double_attack", "[Double Attack]"), ("banish", "[Banish]"), ("blocker", "[Blocker]"))]}]}],
    "notes": "Q&A: the keyword gained this way is not removed by negating this Character's effects."}
CARDS["OP09-085"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash", "trait_contains": "Thriller Bark Pirates",
     "cost_lte": 2, "as_rested": True}]}]}
CARDS["OP09-086"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_be_ko", "target_kind": "self", "optional": False}]),
    *both_turns(require_leader_trait=BB, ops=[{"op": "buff_self", "amount": 1000, "per_trash_cards": 4}]),
], "notes": "Q&A: trashing a Counter card raises the trash count and the power at once."}
CARDS["OP09-087"] = {"abilities": [{"timing": "on_play", "require_opp_hand_gte": 5, "ops": [
    {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}]}]}
CARDS["OP09-088"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    trash_hand_cost(count=2), draw(2)]}]}
CARDS["OP09-089"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_hand_cost(), trash_self_cost(),
    draw(1, require_leader_trait=BB),
    {"op": "reduce_cost", "amount": -2, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn",
     "require_leader_trait": BB}]}],
    "notes": "Q&A: the drawn card can be looked at before choosing the −2 cost target."}
CARDS["OP09-090"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "require_leader_trait": BB, "ops": [ko_opp(cost_lte=1)]},
    {"timing": "on_ko", "ops": [draw(1)]},
]}
CARDS["OP09-091"] = {"keywords": ["blocker"]}
CARDS["OP09-092"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_hand_deficit_gte": 3,
                                    "ops": [draw(2), trash_own_hand(1)]}]}
CARDS["OP09-093"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "require_leader_trait": BB,
                                                             "require_played_this_turn": True, "ops": [
    {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_leader", "duration": "turn"},
    {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"},
    {"op": "deny_attack", "count": 1, "optional": False, "target_kind": "opponent_character", "same_target_as_negated": True,
     "duration": "until_opp_turn_end"}]}],
    "notes": "Q&A: the chosen Character cannot attack until the end of the opponent's next turn."}
CARDS["OP09-094"] = {}
CARDS["OP09-095"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(rest_don_cost(1), optional=True), search(5, BB)]}]}
CARDS["OP09-096"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, BB, exclude_name="My Era...Begins!!", order_bottom=False, trash_rest=True)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP09-097"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character", "duration": "turn"},
        debuff_opp(4000, tk="opponent_leader_or_character", same_target_as_negated=True)]},
    {"timing": "trigger", "ops": [
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character", "duration": "turn"}]},
]}
CARDS["OP09-098"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": BB, "ops": [
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"},
        ko_opp(cost_lte=4, same_target_as_prior=True, optional=False)]},
    {"timing": "trigger", "ops": [
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character", "duration": "turn"}]},
], "notes": "Q&A: the cost check uses the current cost (a −cost effect counts)."}
CARDS["OP09-099"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_hand_cost(), {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True}, search(3, BB)]}]}

# ---------------------------------------------------------------- yellow 100-117
CARDS["OP09-100"] = {"keywords": ["blocker"], "abilities": [life_total_trigger(require_leader_trait=RA)],
                     "notes": "Q&A: the trigger's Life total does not include this card."}
CARDS["OP09-101"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "place_on_life", "count": 1, "owner": "opponent", "position": "top_or_bottom", "face": "up", "target_kind": "opponent_character",
     "cost_lte": 3, "as_cost": True, "optional": True},
    {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}]}],
    "notes": "Q&A: with no opponent Character of cost 3 or less the cost cannot be paid."}
CARDS["OP09-102"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Nico Robin", "ops": [search(3, require_trigger=True)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP09-103"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
    play_hand(trait_contains=RA, cost_lte=4), draw(1, if_played=True)]}],
    "notes": "Q&A: no draw if no Character is played."}
CARDS["OP09-104"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "hand_to_life", "count": 1, "optional": True, "face": "up", "position": "top", "card_type": "character", "trait_contains": RA},
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "owner": "self", "optional": False, "require_life_gte": 2}]},
    {"timing": "trigger", "require_leader_multicolor": True, "ops": [draw(2)]},
], "notes": "Q&A: the Life-to-hand part happens even if no card was added to Life."}
CARDS["OP09-105"] = {"abilities": [{"timing": "trigger", "require_leader_trait": "Egghead", "ops": [
    {"op": "add_life", "count": 1, "optional": True, "position": "top"}, trash_own_hand(2)]}],
    "notes": "Q&A: works with 1 or fewer cards in hand (trash what you have)."}
CARDS["OP09-106"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "leader",
                                   "require_leader_name": "Nico Robin", "duration": "turn"}]},
    {"timing": "trigger", "require_leader_name": "Nico Robin", "ops": [draw(3), trash_own_hand(2)]},
]}
CARDS["OP09-107"] = {"abilities": [
    {"timing": "on_play", "require_opp_life_gte": 3, "ops": [{"op": "trash_life", "count": 1, "owner": "opponent", "position": "top",
                                                              "optional": True}]},
    {"timing": "trigger", "ops": [play_hand(cost_lte=3, color="yellow")]},
]}
CARDS["OP09-108"] = {"abilities": [life_total_trigger(require_leader_trait=RA)],
                     "notes": "Q&A: the trigger's Life total does not include this card."}
CARDS["OP09-109"] = {"keywords": ["blocker"], "abilities": [{"timing": "trigger", "require_leader_name": "Nico Robin", "ops": [
    self_replay_from_trash(from_zone="hand")]}]}
CARDS["OP09-110"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(2), trash_own_hand(2)]},
    {"timing": "trigger", "ops": [self_replay_from_trash(from_zone="hand")]},
]}
CARDS["OP09-111"] = {"abilities": [{"timing": "trigger", "require_leader_trait": "Egghead", "require_opp_hand_gte": 6, "ops": [
    {"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False}]}]}
CARDS["OP09-112"] = {"abilities": [
    {"timing": "on_play", "require_life_lte": 2, "ops": [draw(1)]},
    life_total_trigger(require_leader_trait=RA),
], "notes": "Q&A: the trigger's Life total does not include this card."}
CARDS["OP09-113"] = {}
CARDS["OP09-114"] = {"abilities": [
    {"timing": "on_play", "require_total_life_lte": 5, "ops": [ko_opp(power_lte=2000)]},
    life_total_trigger(),
], "notes": "Q&A: the trigger's Life total does not include this card."}
CARDS["OP09-115"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(cost_lte=3, require_trigger=True)]},
    {"timing": "trigger", "ops": [draw(1)]},
], "notes": "Q&A: a Character whose effects are negated has no [Trigger]."}
CARDS["OP09-116"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000)]},
    {"timing": "trigger", "ops": [play_hand(trait_contains=RA, cost_lte=4)]},
]}
CARDS["OP09-117"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, max_add=2, require_trigger=True, exclude_name="Dereshi!")]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
