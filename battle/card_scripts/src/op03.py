"""OP-03 card scripts. Build with: python scripts/build_card_scripts.py op03"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-03"
CARDS = {}

WB = "Whitebeard Pirates"
EB = "East Blue"
W7 = "Water Seven"
GLC = "Galley-La Company"
ID = "Impel Down"
CP = "CP"
BMP = "Big Mom Pirates"
ACE = "Portgas.D.Ace"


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


def may_mill(n):
    """「you may trash N cards from the top of your deck」 inside a longer effect (Q&A: optional)."""
    return {"op": "choose_one", "chooser": "self", "options": [
        {"id": "mill", "label": f"Trash {n} card(s) from the top of your deck", "ops": [mill(n)]},
        {"id": "skip", "label": "Do not trash", "ops": []}]}


def buff_turn(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "turn", **kw}


def to_bottom(tk="any_character", count=1, **kw):
    return {"op": "return_to_bottom", "count": count, "optional": True, "target_kind": tk, **kw}


def bounce(cost_lte, tk="any_character"):
    return {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": tk, "cost_lte": cost_lte}


def cost_down(amount, count=1, **kw):
    return {"op": "reduce_cost", "amount": -amount, "count": count, "optional": True, "target_kind": "opponent_character", "duration": "turn",
            **kw}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def play_self_trigger(**kw):
    return {"timing": "trigger", "ops": [self_replay_from_trash()], **kw}


def trash_cost_trigger():
    """[Trigger] You may trash 1 card from your hand: Play this card."""
    return {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]}


def ko_rested(cost_lte, count=1):
    return ko_opp(count=count, target_kind="opponent_character_rested", cost_lte=cost_lte)


def rest_leader_cost():
    return {"op": "rest_character", "target_kind": "leader", "as_cost": True}


def leader_cannot_attack():
    return both_turns(ops=[{"op": "cannot_attack", "target_kind": "leader"}])


def rest_own_eb(count=1):
    return {"op": "rest_character", "count": count, "optional": True, "target_kind": "own_character", "trait_contains": EB, "as_cost": True}


def dealt_damage(n, don=1):
    """[DON!! xN] When this card's attack deals damage to your opponent's Life, you may trash N cards from the top of your deck."""
    return {"timing": "your_turn", "trigger_on": "own_attack_dealt_damage", "require_don_attached_gte": don, "optional": True,
            "ops": [mill(n)]}


def slash_battle_immune():
    return both_turns(ops=[{"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "attacker_attribute": "Slash",
                            "optional": False}])


def cp_to_bottom_cost():
    return {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "trait_contains": CP, "as_cost": True}


def trash_life_cost(position="top_or_bottom"):
    return {"op": "trash_life", "count": 1, "owner": "self", "position": position, "as_cost": True, "optional": True}


def life_to_hand_cost():
    return {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True}


def deck_to_life():
    return {"op": "add_life", "count": 1, "optional": True, "position": "top"}


def reorder_life():
    return {"op": "reorder_life", "owner": "self_or_opponent", "look_top": True, "count": 1, "optional": True}


# ---------------------------------------------------------------- leaders
CARDS["OP03-001"] = {"abilities": [{"timing": "on_own_leader_battle", "optional": True, "ops": [
    {"op": "trash_hand", "count": 20, "any_number": True, "optional": True, "as_cost": True, "card_type": "event_or_stage", "owner": "self"},
    {"op": "buff", "amount": 1000, "target_kind": "leader", "optional": False, "duration": "battle", "per_trash_cards": 1}]}],
    "notes": "Q&A: when attacking, before Blocker/Counter; when attacked, after the opponent's [When Attacking] and before your "
             "Blocker/Counter steps. Not again after a Blocker redirects the attack."}
CARDS["OP03-021"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    rest_don_cost(3), rest_own_eb(2),
    {"op": "set_character_active", "target_kind": "leader", "optional": False},
    rest_opp_char(cost_lte=5)]}]}
CARDS["OP03-022"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "optional": True, "ops": [
    rest_don_cost(1), play_hand(cost_lte=4, require_trigger=True)]}]}
CARDS["OP03-040"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "rule_deckout_win"}]},
    dealt_damage(1),
], "notes": "Q&A: the damage effect resolves after the Life card's [Trigger]."}
CARDS["OP03-058"] = {"abilities": [
    *leader_cannot_attack(),
    {"timing": "activate_main", "optional": True, "ops": [don_minus(1), rest_leader_cost(), play_hand(trait_contains=GLC, cost_lte=5)]},
]}
CARDS["OP03-076"] = {"abilities": [{"timing": "your_turn", "once": True, "on_opp_ko": True, "optional": True, "ops": [
    trash_hand_cost(count=2), {"op": "set_character_active", "target_kind": "leader", "optional": False}]}],
    "notes": "Q&A: the cost is paid when the Character is K.O.'d; declining keeps the once-per-turn for later."}
CARDS["OP03-077"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "optional": True, "ops": [
    rest_don_cost(2), trash_hand_cost(), dict(deck_to_life(), require_life_lte=1)]}]}
CARDS["OP03-099"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    reorder_life(), {"op": "buff_self", "amount": 1000, "duration": "battle"}]}],
    "notes": "Q&A: +1000 even with no Life cards; a face-up Life card stays face-up."}

# ---------------------------------------------------------------- red 002-020
CARDS["OP03-002"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "deny_blocker", "duration": "battle", "power_lte": 2000, "optional": False}]}]}
CARDS["OP03-003"] = {"abilities": [{"timing": "on_play", "ops": [search(5, WB, exclude_name="Izo")]}]}
CARDS["OP03-004"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "cannot_attack_leader_on_play_turn"}]},
    {"timing": "your_turn", "require_don_attached_gte": 1, "ops": [kw_self("rush")]},
]}
CARDS["OP03-005"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "turn"},
    {"op": "trash", "target_kind": "self", "at_end_of_turn": True, "optional": False}]}],
    "notes": "Q&A: not trashed if it went to the hand or deck before the end of the turn."}
CARDS["OP03-006"] = {}
CARDS["OP03-007"] = {}
CARDS["OP03-008"] = {"abilities": [
    *slash_battle_immune(),
    {"timing": "on_play", "ops": [search(5, card_type="event", color="red")]},
]}
CARDS["OP03-009"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "attach_don", "count": 1, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}]}]}
CARDS["OP03-010"] = {"keywords": ["blocker"]}
CARDS["OP03-011"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [debuff_opp(2000)]}]}
CARDS["OP03-012"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "trash", "target_kind": "own_character", "color": "red", "power_gte": 4000, "as_cost": True, "optional": True},
    draw(1), {"op": "buff_self", "amount": 1000, "duration": "battle"}]}],
    "notes": "Q&A: the trashed Character's [On K.O.] does not activate; current power counts (a boosted Character may be trashed)."}
CARDS["OP03-013"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "ops": [ko_opp(power_lte=3000)]},
    {"timing": "on_ko", "optional": True, "ops": [
        {**trash_hand_cost(), "card_type": "event"}, self_replay_from_trash(as_rested=True, optional=True)]},
]}
CARDS["OP03-014"] = {"abilities": [{"timing": "when_attacking", "ops": [play_hand(color="red", cost_eq=1)]}]}
CARDS["OP03-015"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "on_ko", "require_opponent_turn": True, "ops": [debuff_opp(2000, tk="opponent_leader_or_character")]}]}
CARDS["OP03-016"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": ACE, "ops": [
        ko_opp(power_lte=8000),
        {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "leader", "duration": "turn", "optional": False},
        {"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "turn", "optional": False}]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=6000)]},
], "notes": "Q&A: the Leader still gains [Double Attack] and +3000 when no Character is K.O.'d."}
_OP03_017 = [debuff_opp(4000)]
CARDS["OP03-017"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": WB, "ops": _OP03_017},
    {"timing": "counter_event", "require_leader_trait": WB, "ops": _OP03_017},
    activate_main_trigger(),
]}
CARDS["OP03-018"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [{**trash_hand_cost(), "card_type": "event"}, ko_opp(power_lte=5000), ko_opp(power_lte=4000)]},
    {"timing": "trigger", "ops": [ko_opp(power_lte=5000)]},
]}
CARDS["OP03-019"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "buff", "amount": 4000, "target_kind": "leader", "duration": "turn", "optional": False}]},
    {"timing": "trigger", "ops": [debuff_opp(10000, tk="opponent_leader_or_character")]},
]}
CARDS["OP03-020"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    rest_don_cost(2), dict(search(5, card_type="event"), require_leader_name=ACE)]}]}

# ---------------------------------------------------------------- green 023-039
CARDS["OP03-023"] = {}
CARDS["OP03-024"] = {"abilities": [{"timing": "on_play", "require_leader_trait": EB, "ops": [rest_opp_char(count=2, cost_lte=4)]}]}
CARDS["OP03-025"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_rested(4, count=2)]},
    {"timing": "your_turn", "require_don_attached_gte": 1, "ops": [kw_self("double_attack")]},
]}
CARDS["OP03-026"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": EB, "ops": [rest_opp_char()]},
    play_self_trigger(),
]}
CARDS["OP03-027"] = {"abilities": [{"timing": "on_play", "require_leader_trait": EB, "ops": [
    rest_opp_char(cost_lte=2), play_hand(name_contains="Buchi", require_no_own_name="Buchi")]}],
    "notes": "Q&A: without an {East Blue} Leader nothing happens (the [Buchi] play is part of the same condition)."}
CARDS["OP03-028"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "self", "options": [
    {"id": "active", "label": "Set up to 1 of your {East Blue} type Leader or Character cards with a cost of 6 or less as active",
     "ops": [{"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": EB,
              "cost_lte": 6, "include_active": True}]},
    {"id": "rest", "label": "Rest this Character and up to 1 of your opponent's Characters",
     "ops": [{"op": "rest_character", "target_kind": "self", "optional": False}, rest_opp_char()]}]}]}],
    "notes": "Q&A: once chosen, resting this Character is mandatory."}
CARDS["OP03-029"] = {"abilities": [{"timing": "on_play", "ops": [ko_rested(4)]}, play_self_trigger()]}
CARDS["OP03-030"] = {"abilities": [{"timing": "on_play", "ops": [search(5, EB, color="green", exclude_name="Nami")]}, play_self_trigger()]}
CARDS["OP03-031"] = {"keywords": ["blocker"]}
CARDS["OP03-032"] = {"abilities": slash_battle_immune()}
CARDS["OP03-033"] = {"abilities": [play_self_trigger(require_leader_trait=EB)],
                     "notes": "Q&A: without an {East Blue} Leader the card is trashed without being played."}
CARDS["OP03-034"] = {"abilities": [{"timing": "on_play", "ops": [ko_rested(2)]}]}
CARDS["OP03-035"] = {}
CARDS["OP03-036"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_own_eb(), {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_leader_or_character",
                        "name_contains": "Kuro", "include_active": True}]},
    {"timing": "trigger", "ops": [ko_rested(3)]},
], "notes": "Q&A: [Kuro] may be your Leader or a Character."}
CARDS["OP03-037"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_own_eb(), ko_rested(3)]},
    {"timing": "trigger", "ops": [play_hand(cost_lte=4, require_trigger=True)]},
]}
CARDS["OP03-038"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(count=2, cost_lte=2)]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=5)]},
]}
CARDS["OP03-039"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(cost_lte=1), buff_turn(1000, tk="own_character")]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}

# ---------------------------------------------------------------- blue 041-057, 122
CARDS["OP03-041"] = {"keywords": ["rush"], "abilities": [dealt_damage(7)]}
CARDS["OP03-042"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "name_contains": "Usopp", "color": "blue"}]}]}
CARDS["OP03-043"] = {"abilities": [{"timing": "your_turn", "trigger_on": "you_dealt_damage", "optional": True, "ops": [
    mill(3), {"op": "trash", "target_kind": "self", "optional": False}]}],
    "notes": "Q&A: any of your attacks that deals damage (once per attack, also with [Double Attack]); not Life moved by effects. "
             "Resolves after the Life card's [Trigger]."}
CARDS["OP03-044"] = {"abilities": [{"timing": "on_play", "ops": [draw(2), trash_own_hand(2)]}]}
CARDS["OP03-045"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "opponent_turn", "require_deck_lte": 20, "ops": [{"op": "buff_self", "amount": 3000}]}]}
CARDS["OP03-046"] = {}
CARDS["OP03-047"] = {"abilities": [
    dealt_damage(7),
    {"timing": "on_play", "ops": [bounce(3), may_mill(2)]},
], "notes": "Q&A: the trash from the deck is optional."}
CARDS["OP03-048"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Nami", "ops": [bounce(5, tk="opponent_character")]}]}
CARDS["OP03-049"] = {"abilities": [{"timing": "on_play", "require_deck_lte": 20, "ops": [bounce(3)]}]}
CARDS["OP03-050"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [mill(1)]}]}
CARDS["OP03-051"] = {"abilities": [
    dealt_damage(7),
    {"timing": "on_ko", "optional": True, "ops": [mill(3)]},
]}
CARDS["OP03-052"] = {}
CARDS["OP03-053"] = {"abilities": both_turns(require_don_attached_gte=1, require_deck_lte=20, ops=[{"op": "buff_self", "amount": 2000}])}
CARDS["OP03-054"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000), may_mill(1)]},
    {"timing": "trigger", "ops": [draw(1), may_mill(1)]},
], "notes": "Q&A: the trash from the deck is optional; the [Trigger] draw is not."}
CARDS["OP03-055"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(4000, tk="leader"), may_mill(2)]},
    {"timing": "trigger", "ops": [bounce(4)]},
], "notes": "Q&A: the trash from the deck is optional."}
CARDS["OP03-056"] = {"abilities": [{"timing": "on_play", "ops": [draw(2)]}, activate_main_trigger()]}
CARDS["OP03-057"] = {"abilities": [
    {"timing": "on_play", "ops": [to_bottom(cost_lte=5)]},
    {"timing": "trigger", "ops": [to_bottom(cost_lte=3)]},
]}
CARDS["OP03-122"] = {"also_named": ["Usopp"], "abilities": [{"timing": "on_play", "ops": [bounce(6), draw(2), trash_own_hand(2)]}],
                     "notes": "Q&A: you still draw 2 and trash 2 if you return no Character."}

# ---------------------------------------------------------------- purple 059-075
CARDS["OP03-059"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [don_minus(1), kw_self("banish", "battle")]}]}
CARDS["OP03-060"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [don_minus(1), draw(2), trash_own_hand(1)]}]}
CARDS["OP03-061"] = {}
CARDS["OP03-062"] = {"abilities": [{"timing": "on_play", "ops": [search(5, W7, exclude_name="Kokoro")]}]}
CARDS["OP03-063"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), draw(1, require_leader_trait=W7)]}]}
CARDS["OP03-064"] = {"abilities": [{"timing": "on_ko", "require_leader_trait": GLC, "ops": [gain_don(1, rested=True)]}]}
CARDS["OP03-065"] = {"keywords": ["blocker"]}
CARDS["OP03-066"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_don_cost(2), gain_don(1), ko_opp(cost_lte=4, require_don_field_gte=8)]}],
    "notes": "Q&A: the DON!! count is checked after adding the DON!! card."}
CARDS["OP03-067"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_leader_trait": GLC,
                                    "ops": [gain_don(1, rested=True)]}]}
CARDS["OP03-068"] = {"keywords": ["banish"], "abilities": [{"timing": "on_ko", "require_leader_trait": ID, "ops": [gain_don(1, rested=True)]}]}
CARDS["OP03-069"] = {"abilities": [{"timing": "on_ko", "require_leader_trait": ID, "ops": [draw(2), trash_own_hand(1)]}]}
CARDS["OP03-070"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), {**trash_hand_cost(), "card_type": "character", "cost_eq": 5}, kw_self("rush", "turn")]}]}
CARDS["OP03-071"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [don_minus(1), rest_opp_char(cost_lte=5)]}]}
CARDS["OP03-072"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
    {"timing": "trigger", "ops": [gain_don(1)]},
], "notes": "Q&A: no +3000 without trashing a card."}
CARDS["OP03-073"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(1), ko_opp(cost_lte=2, require_leader_trait=W7)]},
    activate_main_trigger(),
]}
CARDS["OP03-074"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [don_minus(2), to_bottom(tk="opponent_character", cost_lte=4)]},
    activate_main_trigger(),
]}
CARDS["OP03-075"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    dict(gain_don(1, rested=True), require_leader_name="Iceburg")]}]}

# ---------------------------------------------------------------- black 078-098
CARDS["OP03-078"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 1, "ops": [{"op": "static_reduce_opp_cost", "amount": -3}]},
    {"timing": "on_play", "require_opp_hand_gte": 6, "ops": [{"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False,
                                                              "chooser": "random"}]},
], "notes": "Q&A: you choose from the opponent's face-down hand (modelled as random)."}
CARDS["OP03-079"] = {"abilities": both_turns(require_don_attached_gte=1, ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}])}
CARDS["OP03-080"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [cp_to_bottom_cost(), ko_opp(cost_lte=3)]}]}
CARDS["OP03-081"] = {"abilities": [{"timing": "on_play", "ops": [draw(2), trash_own_hand(2), cost_down(2)]}]}
CARDS["OP03-082"] = {}
CARDS["OP03-083"] = {"abilities": [{"timing": "on_play", "ops": [search(5, max_add=2, destination="trash", reveal_adds=False)]}]}
CARDS["OP03-084"] = {}
CARDS["OP03-085"] = {}
CARDS["OP03-086"] = {"abilities": [{"timing": "on_play", "require_leader_trait": CP, "ops": [
    search(3, CP, exclude_name="Spandam", trash_rest=True, order_bottom=False)]}]}
CARDS["OP03-087"] = {}
CARDS["OP03-088"] = {"keywords": ["blocker"], "abilities": both_turns(ops=[
    {"op": "cannot_be_ko", "target_kind": "self", "any_source": True, "optional": False}])}
CARDS["OP03-089"] = {"abilities": [{"timing": "on_play", "ops": [
    search(3, "Navy", exclude_name="Brannew", trash_rest=True, order_bottom=False)]}],
    "notes": "Q&A: {Former Navy} / {Neo Navy} cards are not {Navy} type cards."}
CARDS["OP03-090"] = {"abilities": [
    *both_turns(require_don_attached_gte=1, ops=[kw_self("blocker")]),
    {"timing": "on_ko", "ops": [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash",
                                 "trait_contains": CP, "cost_lte": 4, "as_rested": True}]},
], "notes": "Q&A: may play a Character K.O.'d at the same time."}
CARDS["OP03-091"] = {"abilities": [{"timing": "on_play", "ops": [cost_down(0, require_no_effect=True, set_to_zero=True)]}],
                     "notes": "Q&A: it stays 0 when a cost aura of another card ends later in the turn."}
CARDS["OP03-092"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [cp_to_bottom_cost(), kw_self("rush", "turn")]}]}
CARDS["OP03-093"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_opp(cost_lte=1, require_leader_trait=CP)]}]}
CARDS["OP03-094"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": CP, "ops": [
        search(5, CP, card_type="character", cost_lte=5, destination="play", reveal_adds=False, trash_rest=True, order_bottom=False)]},
    {"timing": "trigger", "ops": [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "trash",
                                   "color": "black", "cost_lte": 3}]},
], "notes": "Q&A: the played Character's [On Play] resolves after the rest are trashed."}
CARDS["OP03-095"] = {"abilities": [
    {"timing": "on_play", "ops": [cost_down(2, count=2)]},
    {"timing": "trigger", "ops": [{"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}]},
], "notes": "Q&A: two different Characters (not −4 on one)."}
CARDS["OP03-096"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "self", "options": [
        {"id": "char", "label": "K.O. up to 1 of your opponent's Characters with a cost of 0", "ops": [ko_opp(cost_eq=0)]},
        {"id": "stage", "label": "K.O. up to 1 of your opponent's Stages with a cost of 3 or less",
         "ops": [ko_opp(target_kind="opponent_stage", cost_lte=3)]}]}]},
    {"timing": "trigger", "ops": [draw(2)]},
]}
CARDS["OP03-097"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
    {"timing": "trigger", "ops": [draw(1), ko_opp(cost_lte=1)]},
], "notes": "Q&A: no +3000 without trashing a card."}
CARDS["OP03-098"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [cost_down(2, require_leader_trait=CP)]},
    play_self_trigger(),
]}

# ---------------------------------------------------------------- yellow 100-121, 123
CARDS["OP03-100"] = {"abilities": [{"timing": "trigger", "optional": True, "ops": [trash_life_cost(), self_replay_from_trash()]}],
                     "notes": "Q&A: not usable with no Life cards left."}
CARDS["OP03-101"] = {}
CARDS["OP03-102"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "optional": True, "ops": [
    life_to_hand_cost(), deck_to_life()]}]}
CARDS["OP03-103"] = {}
CARDS["OP03-104"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [reorder_life()]}]}
CARDS["OP03-105"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "optional": True, "ops": [
    {**trash_hand_cost(), "require_trigger": True}, {"op": "buff_self", "amount": 3000, "duration": "battle"}]}]}
CARDS["OP03-106"] = {}
CARDS["OP03-107"] = {"keywords": ["blocker"]}
CARDS["OP03-108"] = {"abilities": [
    {"timing": "your_turn", "require_don_attached_gte": 1, "require_life_less_than_opponent": True, "ops": [
        kw_self("double_attack"), {"op": "buff_self", "amount": 1000}]},
    trash_cost_trigger(),
], "notes": "Q&A: the second damage is still dealt when the Life totals become equal after the first."}
CARDS["OP03-109"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_life_cost(), deck_to_life()]}]}
CARDS["OP03-110"] = {"abilities": [
    {"timing": "when_attacking", "optional": True, "ops": [life_to_hand_cost(), {"op": "buff_self", "amount": 2000, "duration": "battle"}]},
    trash_cost_trigger(),
]}
CARDS["OP03-111"] = {}
CARDS["OP03-112"] = {"abilities": [{"timing": "on_play", "ops": [
    search(4, BMP, name_contains="Sanji", name_or_trait=True, exclude_name="Charlotte Pudding")]}],
    "notes": "Q&A: [Sanji] does not need the {Big Mom Pirates} type."}
CARDS["OP03-113"] = {"abilities": [{"timing": "on_ko", "ops": [search(3, BMP)]}, trash_cost_trigger()]}
CARDS["OP03-114"] = {"abilities": [{"timing": "on_play", "require_leader_trait": BMP, "ops": [
    deck_to_life(), {"op": "trash_life", "count": 1, "owner": "opponent", "position": "top", "optional": True}]}],
    "notes": "The Leader condition covers both parts (as in the OP04-033 Q&A; not stated for this card)."}
CARDS["OP03-115"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {**trash_hand_cost(), "require_trigger": True}, ko_opp(cost_lte=1)]}]}
CARDS["OP03-116"] = {"abilities": [{"timing": "on_play", "ops": [draw(3), trash_own_hand(2)]}, play_self_trigger()]}
CARDS["OP03-117"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Charlotte Linlin",
         "duration": "until_opp_turn_end"}]},
    play_self_trigger(),
], "notes": "Q&A: [Charlotte Linlin] may be your Leader or a Character."}
CARDS["OP03-118"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(5000)]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(count=2), deck_to_life()]},
]}
CARDS["OP03-119"] = {"abilities": [
    {"timing": "on_play", "require_life_less_than_opponent": True, "ops": [ko_opp(cost_lte=4)]},
    {"timing": "trigger", "ops": [play_hand(cost_lte=4, require_trigger=True)]},
], "notes": "Q&A: the Life count is checked when the Event is activated."}
CARDS["OP03-120"] = {"abilities": [
    {"timing": "on_play", "require_opp_life_gte": 4, "ops": [{"op": "trash_life", "count": 1, "owner": "opponent", "position": "top", "optional": True}]},
    activate_main_trigger(),
]}
CARDS["OP03-121"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_life_cost("top"), ko_opp(cost_lte=5)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=5)]},
]}
CARDS["OP03-123"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "place_on_life", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 8, "owner": "card_owner",
     "position": "top_or_bottom", "face": "up"}]}],
    "notes": "Q&A: you may choose your own Character."}
