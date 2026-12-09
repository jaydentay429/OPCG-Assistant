"""OP-01 card scripts. Build with: python scripts/build_card_scripts.py op01"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-01"
CARDS = {}

SHC = "Straw Hat Crew"
SN = "Supernovas"
WANO = "Land of Wano"
AKAZAYA = "The Akazaya Nine"
HEART = "Heart Pirates"
SWS = "The Seven Warlords of the Sea"
BW = "Baroque Works"
AKP = "Animal Kingdom Pirates"
ODEN = "Kouzuki Oden"


def draw(n=1, **kw):
    return {"op": "draw", "count": n, **kw}


def play_hand(**kw):
    return {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "hand", **kw}


def kw_self(kw, duration="permanent"):
    return {"op": "grant_keyword", "keyword": kw, "target_kind": "self", "duration": duration}


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def to_bottom(cost_lte):
    return {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": cost_lte}


def bounce(cost_lte, tk="any_character", **kw):
    return {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": tk, "cost_lte": cost_lte, **kw}


def active(n):
    return {"op": "active_don", "count": n, "optional": True}


def set_active(**kw):
    return {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", **kw}


def ko_rested(cost_lte, count=1, optional=True):
    return ko_opp(count=count, target_kind="opponent_character_rested", cost_lte=cost_lte, optional=optional)


def give_self_rested_don(n=2):
    return {"op": "attach_don", "count": n, "optional": True, "from_rested": True, "target_kind": "self"}


def life_cost():
    return {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True}


def trash_to_hand(**kw):
    return {"op": "add_from_trash", "count": 1, "optional": True, "destination": "hand", **kw}


def opp_trashes():
    return {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}


def look_top_or_bottom(n):
    return {"op": "look_deck", "count": n, "position": "top_or_bottom"}


def play_self_trigger():
    return {"timing": "trigger", "ops": [self_replay_from_trash()]}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def activate_counter_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "counter_event"}]}


# ---------------------------------------------------------------- leaders
CARDS["OP01-001"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "optional": False}]}],
    "notes": "Q&A: +1000 only, however many DON!! are given; Characters played later get it too."}
CARDS["OP01-002"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "require_chars_gte": 5, "ops": [
    rest_don_cost(2),
    {"op": "return_to_hand", "count": 1, "optional": False, "target_kind": "own_character"},
    play_hand(cost_lte=5, exclude_returned_colors=True)]}],
    "notes": "A multicolor card that shares any color with the returned Character is not a different color (no Q&A)."}
CARDS["OP01-003"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    rest_don_cost(4),
    set_active(trait_contains=f"{SN}|{SHC}", cost_lte=5),
    {"op": "buff", "amount": 1000, "target_kind": "own_character", "same_target_as_prior": True, "prior_set_active": True, "duration": "turn",
     "optional": False}]}],
    "notes": "Q&A: the Character set active can attack again."}
CARDS["OP01-031"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(trait=WANO), active(2)]}]}
CARDS["OP01-060"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "optional": True, "ops": [
    rest_don_cost(1),
    play_hand(from_zone="deck_top", trait_contains=SWS, cost_lte=4, as_rested=True)]}],
    "notes": "Q&A: a card not played goes back face-down on top of the deck."}
CARDS["OP01-061"] = {"abilities": [{"timing": "your_turn", "once": True, "on_opp_ko": True, "require_don_attached_gte": 1, "ops": [
    gain_don(1)]}],
    "notes": "Q&A: the DON!! condition is checked when the Character is K.O.'d."}
CARDS["OP01-062"] = {"abilities": [{"timing": "on_event", "once": True, "optional": True, "require_don_attached_gte": 1,
                                    "require_hand_lte": 4, "ops": [draw(1)]}],
    "notes": "Q&A: checked after the Event resolves; an Event's [Trigger] does not count. Declining to draw is treated as using it."}
CARDS["OP01-091"] = {"abilities": [{"timing": "your_turn", "require_don_field_gte": 10, "ops": [
    {"op": "buff", "amount": -1000, "all": True, "target_kind": "opponent_character", "optional": False}]}],
    "notes": "Q&A: DON!! given to cards count toward the 10."}

# ---------------------------------------------------------------- red 004-030, 120
CARDS["OP01-004"] = {"abilities": [{"timing": "on_opp_event", "once": True, "require_your_turn": True, "require_don_attached_gte": 1,
                                    "ops": [draw(1)]}],
    "notes": "Q&A: after the Event resolves; not an Event's [Trigger]; the draw is mandatory."}
CARDS["OP01-005"] = {"abilities": [{"timing": "on_play", "ops": [
    trash_to_hand(card_type="character", color="red", cost_lte=3, exclude_name="Uta")]}]}
CARDS["OP01-006"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(2000)]}]}
CARDS["OP01-007"] = {"abilities": [{"timing": "on_ko", "ops": [ko_opp(power_lte=4000)]}]}
CARDS["OP01-008"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [life_cost(), kw_self("rush", "turn")]}]}
CARDS["OP01-009"] = {"abilities": [play_self_trigger()]}
CARDS["OP01-010"] = {}
CARDS["OP01-011"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "hand_to_deck", "count": 1, "position": "bottom", "as_cost": True, "optional": True}, draw(1)]}]}
CARDS["OP01-012"] = {}
CARDS["OP01-013"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    life_cost(), {"op": "buff_self", "amount": 2000, "duration": "turn"}, give_self_rested_don(2)]}]}
CARDS["OP01-014"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "require_don_attached_gte": 1, "ops": [
    play_hand(color="red", cost_lte=2)]}],
    "notes": "Q&A: with 5 Characters, trash 1 to make room."}
CARDS["OP01-015"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    trash_hand_cost(), trash_to_hand(card_type="character", trait_contains=SHC, cost_lte=4, exclude_name="Tony Tony.Chopper")]}]}
CARDS["OP01-016"] = {"abilities": [{"timing": "on_play", "ops": [search(5, SHC, card_type="character", exclude_name="Nami")]}],
                     "notes": "Q&A: any color; not a card named exactly [Nami]."}
CARDS["OP01-017"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [ko_opp(power_lte=3000)]}]}
CARDS["OP01-018"] = {}
CARDS["OP01-019"] = {"keywords": ["blocker"], "abilities": [{"timing": "opponent_turn", "require_don_attached_gte": 2, "ops": [
    {"op": "buff_self", "amount": 3000}]}]}
CARDS["OP01-020"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [buff_turn(2000)]}]}
CARDS["OP01-021"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "allow_attack_active", "target_kind": "self", "optional": False}]}],
    "notes": "Q&A: it still cannot attack on the turn it is played."}
CARDS["OP01-022"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [debuff_opp(2000, count=2)]}],
                     "notes": "Q&A: two different Characters."}
CARDS["OP01-023"] = {}
CARDS["OP01-024"] = {"abilities": [
    *both_turns(require_don_attached_gte=2, ops=[
        {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "attacker_attribute": "Strike", "optional": False}]),
    {"timing": "activate_main", "once": True, "ops": [give_self_rested_don(2)]},
], "notes": "Q&A: battle only; effects can still K.O. it."}
CARDS["OP01-025"] = {"keywords": ["rush"]}
CARDS["OP01-026"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), ko_opp(power_lte=4000)]},
    {"timing": "trigger", "ops": [debuff_opp(10000, tk="opponent_leader_or_character", optional=False)]},
], "notes": "Q&A: if the attacker or target leaves, the battle ends before damage."}
CARDS["OP01-027"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(10000)]}]}
CARDS["OP01-028"] = {"abilities": [
    {"timing": "counter_event", "ops": [debuff_opp(2000, tk="opponent_leader_or_character")]},
    activate_counter_trigger(),
]}
CARDS["OP01-029"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "buff", "amount": 2000, "optional": False, "same_target_as_prior": True, "require_life_lte": 2, "duration": "battle"}]},
    {"timing": "trigger", "ops": [buff_turn(1000, optional=False)]},
]}
CARDS["OP01-030"] = {"abilities": [{"timing": "on_play", "ops": [search(5, SHC, card_type="character")]}, activate_main_trigger()]}
CARDS["OP01-120"] = {"keywords": ["rush"], "abilities": [{"timing": "when_attacking", "ops": [
    {"op": "deny_blocker", "duration": "battle", "power_lte": 2000, "optional": False}]}]}

# ---------------------------------------------------------------- green 032-059, 121
CARDS["OP01-032"] = {"abilities": both_turns(require_don_attached_gte=1, require_opp_rested_chars_gte=2, ops=[
    {"op": "buff_self", "amount": 2000}])}
CARDS["OP01-033"] = {"abilities": [{"timing": "on_play", "ops": [rest_opp_char(cost_lte=4)]}]}
CARDS["OP01-034"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [active(1)]}]}
CARDS["OP01-035"] = {"abilities": [{"timing": "when_attacking", "once": True, "require_don_attached_gte": 1, "ops": [
    rest_opp_char(cost_lte=5)]}],
    "notes": "Q&A: resolves after the attack target is set."}
CARDS["OP01-036"] = {}
CARDS["OP01-037"] = {"abilities": [play_self_trigger()]}
CARDS["OP01-038"] = {"abilities": [
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [ko_rested(2)]},
    {"timing": "on_ko", "ops": [{"op": "trash_hand", "count": 1, "owner": "self", "chooser": "random", "optional": False}]},
], "notes": "Q&A: the opponent picks from your face-down hand, modelled as random."}
CARDS["OP01-039"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "require_don_attached_gte": 1,
                                                             "require_chars_gte": 3, "ops": [draw(1)]}],
    "notes": "Q&A: Killer counts itself."}
CARDS["OP01-040"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": ODEN, "ops": [play_hand(trait_contains=AKAZAYA, cost_lte=3)]},
    {"timing": "when_attacking", "once": True, "require_don_attached_gte": 1, "ops": [set_active(trait_contains=AKAZAYA, cost_lte=3)]},
]}
CARDS["OP01-041"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_don_cost(1), search(5, WANO)]}],
    "notes": "Q&A: usable the turn it is played; any color."}
CARDS["OP01-042"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_don_cost(3), set_active(trait_contains=WANO, cost_lte=3, require_leader_name=ODEN)]}],
    "notes": "Q&A: the cost may be paid without the Leader condition; nothing happens then."}
CARDS["OP01-043"] = {}
CARDS["OP01-044"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_no_own_name": "Penguin", "ops": [
    play_hand(name_contains="Penguin")]}],
    "notes": "Q&A: [Shachi & Penguin] is not [Penguin]."}
CARDS["OP01-045"] = {}
CARDS["OP01-046"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_leader_name": ODEN, "ops": [
    active(2)]}]}
CARDS["OP01-047"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character"},
    play_hand(cost_lte=3)]}],
    "notes": "Q&A: the returned card can be played by this effect."}
CARDS["OP01-048"] = {"abilities": [{"timing": "on_play", "ops": [rest_opp_char(cost_lte=3)]}]}
CARDS["OP01-049"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    play_hand(trait_contains=HEART, cost_lte=4, exclude_name="Bepo")]}],
    "notes": "Q&A: with 5 Characters Bepo itself may be trashed; the battle then ends."}
CARDS["OP01-050"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_no_own_name": "Shachi", "ops": [
    play_hand(name_contains="Shachi")]}],
    "notes": "Q&A: [Shachi & Penguin] is not [Shachi]."}
CARDS["OP01-051"] = {"abilities": [
    {"timing": "opponent_turn", "while_rested": True, "require_don_attached_gte": 1, "ops": [{"op": "taunt"}]},
    {"timing": "activate_main", "once": True, "optional": True, "rest_self": True, "ops": [play_hand(cost_lte=3)]},
], "notes": "Q&A: any [Eustass\"Captain\"Kid] may be attacked; resting is allowed with nothing to play."}
CARDS["OP01-052"] = {"abilities": [{"timing": "when_attacking", "once": True, "require_rested_own_chars_gte": 2, "ops": [draw(1)]}],
                     "notes": "Q&A: the attacking Raizo counts."}
CARDS["OP01-053"] = {}
CARDS["OP01-054"] = {"abilities": [{"timing": "on_play", "ops": [ko_rested(4)]}]}
CARDS["OP01-055"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "rest_character", "count": 2, "target_kind": "own_character", "as_cost": True, "optional": True}, draw(2)]}],
    "notes": "Q&A: Characters played this turn may be rested."}
CARDS["OP01-056"] = {"abilities": [{"timing": "on_play", "ops": [ko_rested(5, count=2)]}]}
CARDS["OP01-057"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000), set_active()]},
    {"timing": "trigger", "ops": [ko_rested(4, optional=False)]},
], "notes": "Q&A: setting a Character active does not change the target or let it block."}
CARDS["OP01-058"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), rest_opp_char(cost_lte=4)]},
    {"timing": "trigger", "ops": [rest_opp_char(optional=False)]},
]}
CARDS["OP01-059"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(trait=WANO), set_active(trait_contains=WANO, cost_lte=3)]}]}
CARDS["OP01-121"] = {"also_named": [ODEN], "keywords": ["double_attack", "banish"]}

# ---------------------------------------------------------------- blue 063-090
CARDS["OP01-063"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "require_don_attached_gte": 1, "ops": [
    {"op": "reveal_opp_hand_pick", "card_type": "event"},
    {"op": "trash_life", "count": 1, "owner": "opponent", "position": "top", "to_deck_bottom": True, "optional": True,
     "if_revealed": True}]}],
    "notes": "Q&A: picked from the face-down hand, modelled as random; the top Life card is moved."}
CARDS["OP01-064"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    trash_hand_cost(), bounce(3, tk="opponent_character")]}]}
CARDS["OP01-065"] = {}
CARDS["OP01-066"] = {}
CARDS["OP01-067"] = {"keywords": ["banish"], "abilities": [{"timing": "hand_cost", "require_don_attached_gte": 1, "hand_color": "blue",
                                                            "hand_card_type": "event", "ops": [
    {"op": "hand_cost_reduce", "amount": -1}]}],
    "notes": "Q&A: costs do not go below 0."}
CARDS["OP01-068"] = {"abilities": [{"timing": "your_turn", "require_hand_gte": 5, "ops": [kw_self("double_attack")]}]}
CARDS["OP01-069"] = {"abilities": [{"timing": "on_ko", "ops": [
    play_hand(from_zone="deck", name_contains="Smiley"), {"op": "shuffle_deck"}]}]}
CARDS["OP01-070"] = {"abilities": [{"timing": "on_play", "ops": [to_bottom(7)]}]}
CARDS["OP01-071"] = {"abilities": [{"timing": "on_play", "ops": [to_bottom(3)]}, play_self_trigger()]}
CARDS["OP01-072"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "buff_self", "amount": 1000, "per_hand_cards": 1}]}]}
CARDS["OP01-073"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [look_top_or_bottom(5)]}],
                     "notes": "Q&A: all to the top or all to the bottom."}
CARDS["OP01-074"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [play_hand(name_contains="Pacifista", cost_lte=4)]}]}
CARDS["OP01-075"] = {"keywords": ["blocker"], "max_copies": 50}
CARDS["OP01-076"] = {}
CARDS["OP01-077"] = {"abilities": [{"timing": "on_play", "ops": [look_top_or_bottom(5)]}]}
CARDS["OP01-078"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "when_attacking", "require_don_attached_gte": 1, "require_hand_lte": 5, "ops": [draw(1)]},
    {"timing": "on_block", "require_don_attached_gte": 1, "require_hand_lte": 5, "ops": [draw(1)]},
]}
CARDS["OP01-079"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "require_leader_trait": BW, "ops": [
    trash_to_hand(card_type="event")]}]}
CARDS["OP01-080"] = {"abilities": [{"timing": "on_ko", "ops": [draw(1)]}]}
CARDS["OP01-081"] = {}
CARDS["OP01-082"] = {"abilities": [play_self_trigger()]}
CARDS["OP01-083"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_leader_trait": BW, "ops": [
    {"op": "buff_self", "amount": 1000, "per_trash_events": 2}]}]}
CARDS["OP01-084"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    search(5, BW, card_type="event")]}]}
CARDS["OP01-085"] = {"abilities": [{"timing": "on_play", "require_leader_trait": BW, "ops": [
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4,
     "duration": "until_opp_turn_end"}]}]}
CARDS["OP01-086"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), bounce(3, active_only=True)]},
    {"timing": "trigger", "ops": [bounce(4, optional=False)]},
]}
CARDS["OP01-087"] = {"abilities": [
    {"timing": "counter_event", "ops": [play_hand(trait_contains=BW, cost_lte=3, card_type="character_or_stage")]},
    activate_counter_trigger(),
], "notes": "Q&A: a Character played now cannot block this battle."}
CARDS["OP01-088"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000), look_top_or_bottom(3)]},
    {"timing": "trigger", "ops": [draw(2), {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}]},
]}
CARDS["OP01-089"] = {"abilities": [{"timing": "counter_event", "require_leader_trait": SWS, "ops": [bounce(5)]}]}
CARDS["OP01-090"] = {"abilities": [{"timing": "on_play", "ops": [search(5, BW, exclude_name="Baroque Works")]}]}

# ---------------------------------------------------------------- purple 092-119
CARDS["OP01-092"] = {}
CARDS["OP01-093"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [rest_don_cost(1), gain_don(1, rested=True)]}]}
CARDS["OP01-094"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(6),
    {"op": "ko", "all": True, "target_kind": "any_character", "exclude_self": True, "optional": False, "require_leader_trait": AKP}]}],
    "notes": "Q&A: the cost may be paid without the Leader condition; nothing happens then."}
CARDS["OP01-095"] = {"abilities": [{"timing": "on_play", "require_don_field_gte": 8, "ops": [draw(1)]}]}
CARDS["OP01-096"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(2), ko_opp(cost_lte=3), ko_opp(cost_lte=2)]}]}
CARDS["OP01-097"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), kw_self("rush", "turn"), debuff_opp(2000)]}]}
CARDS["OP01-098"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "deck_to_hand", "name_contains": "Artificial Devil Fruit SMILE", "shuffle": True}]}],
    "notes": "Always takes the card when there is one."}
CARDS["OP01-099"] = {"abilities": both_turns(ops=[
    {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "trait_any": ["Kurozumi Clan"], "exclude_name": "Kurozumi Semimaru",
     "battle_only": True, "optional": False}])}
CARDS["OP01-100"] = {"keywords": ["blocker"]}
CARDS["OP01-101"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    trash_hand_cost(), gain_don(1, rested=True)]}]}
CARDS["OP01-102"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [don_minus(1), opp_trashes()]}]}
CARDS["OP01-103"] = {}
CARDS["OP01-104"] = {"abilities": [play_self_trigger()]}
CARDS["OP01-105"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "reveal_opp_hand", "count": 2, "optional": False}]}],
                     "notes": "Information only."}
CARDS["OP01-106"] = {"abilities": [{"timing": "on_play", "ops": [gain_don(1, rested=True)]}, play_self_trigger()]}
CARDS["OP01-107"] = {}
CARDS["OP01-108"] = {"abilities": [{"timing": "on_ko", "optional": True, "ops": [don_minus(1), ko_opp(cost_lte=5)]}]}
CARDS["OP01-109"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "require_don_field_gte": 8, "ops": [
    {"op": "buff_self", "amount": 1000}]}]}
CARDS["OP01-110"] = {}
CARDS["OP01-111"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_block", "optional": True, "ops": [
    don_minus(1), {"op": "buff_self", "amount": 1000, "duration": "turn"}]}]}
CARDS["OP01-112"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(1), {"op": "allow_attack_active", "target_kind": "self", "optional": False}]}],
    "notes": "Q&A: it still cannot attack on the turn it is played."}
CARDS["OP01-113"] = {"abilities": [{"timing": "on_ko", "ops": [gain_don(1, rested=True)]}]}
CARDS["OP01-114"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), opp_trashes()]}],
                     "notes": "Q&A: the opponent chooses the card."}
CARDS["OP01-115"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(cost_lte=2), gain_don(1)]}, activate_main_trigger()]}
CARDS["OP01-116"] = {"abilities": [{"timing": "on_play", "ops": [
    search(5, "SMILE", destination="play", card_type="character", cost_lte=3, reveal_adds=False)]}, activate_main_trigger()]}
CARDS["OP01-117"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [don_minus(1), rest_opp_char(cost_lte=6)]}]}
CARDS["OP01-118"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [don_minus(2), buff_battle(2000), draw(1)]},
    {"timing": "trigger", "ops": [gain_don(1, optional=False)]},
], "notes": "Q&A: the draw is mandatory."}
CARDS["OP01-119"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), {**gain_don(1, rested=True), "require_life_lte": 2}]},
    {"timing": "trigger", "ops": [gain_don(1, optional=False)]},
]}
