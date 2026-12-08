"""ST-11 to ST-20 starter deck card scripts. Build with: python scripts/build_card_scripts.py st11_20"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "ST-11..ST-20"
CARDS = {}

SHC = "Straw Hat Crew"
WB = "Whitebeard Pirates"
BMP = "Big Mom Pirates"
NAVY = "Navy"
SW = "The Seven Warlords of the Sea"
FILM = "FILM"
BROTHERS = "Sabo|Portgas.D.Ace|Monkey.D.Luffy"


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


def active(n=1, **kw):
    return {"op": "active_don", "count": n, "optional": True, **kw}


def leader_buff(amount, duration="turn", **kw):
    return {"op": "buff", "amount": amount, "target_kind": "leader", "duration": duration, "optional": False, **kw}


def cost_down(amount, **kw):
    return {"op": "reduce_cost", "amount": -amount, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn", **kw}


def plus_cost(amount, **kw):
    return {"op": "grant_cost", "amount": amount, "count": 1, "optional": True, "target_kind": "own_character", "duration": "until_opp_turn_end",
            **kw}


def life_cost(position="top_or_bottom"):
    return {"op": "life_to_hand", "count": 1, "position": position, "owner": "self", "as_cost": True, "optional": True}


def trash_life_cost(position="top_or_bottom"):
    return {"op": "trash_life", "count": 1, "position": position, "owner": "self", "as_cost": True, "optional": True}


def activate_main_trigger():
    return {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]}


def play_self_trigger(**kw):
    return {"timing": "trigger", "ops": [self_replay_from_trash()], **kw}


def look_top_or_bottom(n=3):
    return {"op": "look_deck", "count": n, "position": "top_or_bottom"}


def reveal_play_cost2(**kw):
    """「Reveal 1 card from the top of your deck, play up to 1 Character card with a cost of 2, and place the rest at the top or bottom」."""
    return search(1, destination="play", card_type="character", cost_eq=2, to_top_or_bottom=True, reveal_adds=False, **kw)


# ================================================================ ST-11 Uta (green)
CARDS["ST11-001"] = {"abilities": [{"timing": "when_attacking", "once": True, "require_don_attached_gte": 1, "ops": [search(1, FILM)]}]}
CARDS["ST11-002"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "optional": True, "ops": [
    {**trash_hand_cost(), "card_type": "event"},
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": FILM}]}]}
CARDS["ST11-003"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Uta", "ops": [{"op": "choose_one", "options": [
    {"id": "rest", "label": "Rest up to 1 of your opponent's Characters with a cost of 5 or less",
     "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=5)]},
    {"id": "ko", "label": "K.O. up to 1 of your opponent's rested Characters with a cost of 5 or less",
     "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=5)]}]}]}]}
CARDS["ST11-004"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Uta", "ops": [
    search(3, FILM, exclude_name="New Genesis"), active(1)]}]}
CARDS["ST11-005"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "set_character_active", "target_kind": "leader", "optional": True, "require_leader_name": "Uta"}]},
    {"timing": "trigger", "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
]}

# ================================================================ ST-12 Zoro & Sanji (green/blue)
CARDS["ST12-001"] = {"abilities": [{"timing": "when_attacking", "once": True, "require_don_attached_gte": 1, "optional": True, "ops": [
    {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character", "cost_gte": 2},
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "power_lte": 7000}]}]}
CARDS["ST12-002"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=4)]},
    play_self_trigger(),
]}
CARDS["ST12-003"] = {"abilities": [{"timing": "on_play", "require_chars_lte": 2, "ops": [
    play_hand(cost_lte=4, trait_contains="Muggy Kingdom", attr_contains="Slash", trait_or_attribute=True, exclude_name="Dracule Mihawk",
              as_rested=True)]}],
    "notes": "This Character counts toward the 2."}
CARDS["ST12-004"] = {}
CARDS["ST12-005"] = {}
CARDS["ST12-006"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [{"op": "choose_one", "options": [
    {"id": "rest", "label": "Rest up to 1 of your opponent's Characters with a cost of 2 or less",
     "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=2)]},
    {"id": "ko", "label": "K.O. up to 1 of your opponent's rested Characters with a cost of 2 or less",
     "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=2)]}]}]}]}
CARDS["ST12-007"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    rest_don_cost(2),
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "attribute": "Slash", "cost_lte": 4,
     "require_opp_life_gte": 3}]}]}
CARDS["ST12-008"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    rest_opp_char(target_kind="opponent_character", cost_lte=6)]}]}
CARDS["ST12-009"] = {}
CARDS["ST12-010"] = {"abilities": [
    {"timing": "on_play", "ops": [reveal_play_cost2()]},
    {"timing": "when_attacking", "once": True, "require_hand_lte": 6, "ops": [draw(1)]},
]}
CARDS["ST12-011"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_hand_lte": 5, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}]}
CARDS["ST12-012"] = {"abilities": [{"timing": "activate_main", "ops": [{"op": "return_to_hand", "target_kind": "self", "optional": False}]}]}
CARDS["ST12-013"] = {"abilities": [
    {"timing": "on_play", "ops": [look_top_or_bottom(3)]},
    {"timing": "when_attacking", "ops": [reveal_play_cost2(as_rested=True)]},
]}
CARDS["ST12-014"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [look_top_or_bottom(3)]}]}
CARDS["ST12-015"] = {}
CARDS["ST12-016"] = {"abilities": [
    {"timing": "on_play", "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=4)]},
    {"timing": "counter_event", "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=4)]},
    activate_main_trigger(),
], "notes": "A Leader has no cost, so only Characters with a cost of 4 or less can be chosen."}
CARDS["ST12-017"] = {"abilities": [{"timing": "counter_event", "ops": [buff_battle(2000), reveal_play_cost2()]}]}

# ================================================================ ST-13 Three Brothers (yellow)
CARDS["ST13-005"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_life_cost(),
    {"op": "hand_to_life", "count": 1, "optional": True, "position": "top", "card_type": "character", "cost_eq": 5}]}]}
CARDS["ST13-006"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "play_from_hand", "count": 3, "optional": True, "card_type": "character", "name_contains": BROTHERS, "cost_eq": 2,
     "different_names": True, "from_zone": "hand"}]}]}
CARDS["ST13-008"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_life_cost(), ko_opp(cost_lte=5)]}]}
CARDS["ST13-011"] = {"abilities": [{"timing": "on_play", "require_life_lte": 2, "ops": [kw_self("rush", "turn")]}]}
CARDS["ST13-012"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [life_cost(), {"op": "reorder_life", "owner": "self"}]}]}
CARDS["ST13-013"] = {"abilities": [{"timing": "on_play", "ops": [search(5, name_contains=BROTHERS, cost_lte=5)]}]}
CARDS["ST13-015"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"},
    draw(1, require_life_gte=1),
    {"op": "trash_life", "count": 1, "position": "top", "owner": "self", "optional": False}]}],
    "notes": "With 0 Life cards there is no draw and nothing to trash."}
_LIFE_SWAP_TRIGGER = {"timing": "trigger", "optional": True, "ops": [
    life_cost(), {"op": "hand_to_life", "count": 1, "optional": True, "position": "top"}]}
CARDS["ST13-017"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), {"op": "reorder_life", "owner": "self"}]},
    dict(_LIFE_SWAP_TRIGGER),
]}
CARDS["ST13-018"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(2000), draw(1, require_life_lte=0)]},
    dict(_LIFE_SWAP_TRIGGER),
]}
CARDS["ST13-019"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, name_contains=BROTHERS, cost_lte=5)]},
    activate_main_trigger(),
]}

# ================================================================ ST-14 Straw Hat Crew (black, cost)
_COST8 = {"require_own_char_cost_gte": 8}
CARDS["ST14-001"] = {"abilities": [
    *both_turns(require_don_attached_gte=1, ops=[
        {"op": "grant_cost", "amount": 1, "target_kind": "own_character", "all": True, "optional": False}]),
    *both_turns(require_don_attached_gte=1, **_COST8, ops=[{"op": "buff_self", "amount": 1000}]),
]}
CARDS["ST14-002"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, **_COST8, "ops": [ko_opp(cost_lte=4)]}]}
CARDS["ST14-003"] = {"abilities": [{"timing": "on_play", "require_own_char_cost_gte": 6, "ops": [ko_opp(cost_lte=5)]}]}
CARDS["ST14-004"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [plus_cost(2, trait_contains=SHC, color="black")]}]}
CARDS["ST14-005"] = {}
CARDS["ST14-006"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "require_hand_lte": 6, **_COST8, "ops": [draw(1)]}]}
CARDS["ST14-007"] = {"abilities": [{"timing": t, **_COST8, "ops": [cost_down(5)]} for t in ("on_play", "when_attacking")]}
CARDS["ST14-008"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    plus_cost(2, trait_contains=SHC, color="black"), draw(1, **_COST8), trash_own_hand(1, **_COST8)]}]}
CARDS["ST14-009"] = {"abilities": [{"timing": "opponent_turn", "require_don_attached_gte": 1, "require_own_char_cost_gte": 6, "ops": [
    {"op": "cannot_be_ko", "target_kind": "self", "optional": False}, {"op": "buff_self", "amount": 2000}]}]}
CARDS["ST14-010"] = {}
CARDS["ST14-011"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    plus_cost(2, trait_contains=SHC, color="black")]}]}
CARDS["ST14-012"] = {"abilities": [{"timing": "your_turn", "require_own_char_cost_gte": 10, "ops": [kw_self("rush")]}]}
CARDS["ST14-013"] = {}
CARDS["ST14-014"] = {"abilities": [
    {"timing": "counter_event", **_COST8, "ops": [buff_battle(3000)]},
    {"timing": "trigger", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "cost_lte": 2}]},
]}
CARDS["ST14-015"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"},
        ko_opp(cost_lte=2, **_COST8)]},
    {"timing": "trigger", **_COST8, "ops": [ko_opp(cost_lte=5)]},
]}
CARDS["ST14-016"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), plus_cost(3)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3)]},
]}
CARDS["ST14-017"] = {"abilities": [
    *both_turns(ops=[{"op": "grant_cost", "amount": 1, "target_kind": "own_character", "all": True, "trait_contains": SHC, "color": "black",
                      "optional": False}]),
    {"timing": "on_play", "require_leader_trait": SHC, "ops": [draw(1)]},
]}

# ================================================================ ST-15 Whitebeard (red)
CARDS["ST15-001"] = {"abilities": [{"timing": "when_attacking", "require_leader_name": "Edward.Newgate", "ops": [{"op": "cannot_take_life"}]}],
                     "notes": "A drawback: you cannot add Life cards to your hand with your own effects this turn."}
CARDS["ST15-002"] = {"abilities": [
    {"timing": "on_play", "ops": [give_rested(1)]},
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [ko_opp(power_lte=5000)]},
]}
CARDS["ST15-003"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "on_ko_by_opponent_effect": True, "require_opponent_turn": True, "ops": [
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "leader", "duration": "turn"}]}],
    "notes": "Read as K.O. by the opponent's effect: in the opponent's turn only their effects normally K.O. it."}
CARDS["ST15-004"] = {"abilities": [{"timing": "on_play", "require_leader_trait": WB, "ops": [
    {"op": "buff", "amount": -2000, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"},
    {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False}]}],
    "notes": "No Q&A: read like OP04 Machvise, the Leader condition covers the Life part too."}
CARDS["ST15-005"] = {"abilities": [
    {"timing": "your_turn", "require_leader_trait": WB, "ops": [kw_self("rush")]},
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "self",
                                 "cost": "self_power_minus", "amount": -2000}]),
]}

# ================================================================ ST-16 Uta (green)
CARDS["ST16-001"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(trait=FILM), give_rested(1)]}]}
CARDS["ST16-002"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    {"op": "trash_hand", "count": 20, "any_number": True, "optional": True, "as_cost": True, "trait_contains": "Music", "owner": "self"},
    buff_battle(1000, per_last_trashed=True)]}]}
CARDS["ST16-003"] = {"abilities": both_turns(require_leader_trait=FILM, require_rested_cards_gte=6, ops=[{"op": "buff_self", "amount": 2000}])}
CARDS["ST16-004"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(target_kind="opponent_character_rested")]}]}
CARDS["ST16-005"] = {"abilities": both_turns(require_rested_own_chars_gte=1, require_rested_own_chars_name="Uta", ops=[
    {"op": "buff_self", "amount": 1000}])}

# ================================================================ ST-17 Seven Warlords (blue)
CARDS["ST17-001"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "reveal_deck_top", "trait_contains": SW}, draw(2, if_revealed=True),
    {"op": "hand_to_deck", "count": 1, "position": "top", "optional": False, "owner": "self", "if_revealed": True}]}]}
CARDS["ST17-002"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character"},
    bounce(4, require_leader_trait=SW)]}]}
CARDS["ST17-003"] = {"abilities": [{"timing": "on_play", "ops": [{"op": "look_deck", "count": 3, "position": "top"}]}]}
CARDS["ST17-004"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    look_top_or_bottom(3), give_rested(1, trait_contains=SW)]}]}
CARDS["ST17-005"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "hand_to_deck", "count": 1, "position": "top", "optional": True, "owner": "self", "as_cost": True}, give_rested(2)]}]}

# ================================================================ ST-18 Straw Hat Crew (purple)
_DON8 = {"require_don_field_gte": 8}
CARDS["ST18-001"] = {"abilities": [{"timing": "on_play", **_DON8, "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=5)]}]}
CARDS["ST18-002"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", **_DON8, "ops": [trash_own_hand(1), draw(2)]}]}
CARDS["ST18-003"] = {"abilities": [{"timing": "when_attacking", "once": True, **_DON8, "ops": [draw(1)]}]}
CARDS["ST18-004"] = {"abilities": [{"timing": "on_play", "ops": [search(5, SHC, color="purple")]}]}
CARDS["ST18-005"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), play_hand(color="purple", trait_contains=SHC, cost_lte=5)]}]}

# ================================================================ ST-19 Navy (black)
CARDS["ST19-001"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {**trash_hand_cost(trait=NAVY), "color": "black"},
    {"op": "deny_attack", "count": 2, "optional": True, "target_kind": "opponent_character", "cost_lte": 4, "duration": "until_opp_turn_end"}]}]}
CARDS["ST19-002"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {**trash_hand_cost(trait=NAVY, count=2), "color": "black"}, draw(3, require_leader_trait=NAVY)]}]}
CARDS["ST19-003"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Smoker", "ops": [cost_down(4)]},
    {"timing": "activate_main", "once": True, "require_played_this_turn": True, "ops": [
        {"op": "trash", "optional": True, "target_kind": "opponent_character", "cost_eq": 0}]},
]}
CARDS["ST19-004"] = {"abilities": [
    {"timing": "opponent_turn", "require_don_attached_gte": 1, "ops": [{"op": "grant_cost", "amount": 4, "target_kind": "self", "optional": False}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        {"op": "trash_to_bottom", "count": 1, "owner": "self", "as_cost": True}, give_rested(1)]},
]}
CARDS["ST19-005"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 1, "owner": "self", "as_cost": True}, cost_down(1)]}]}

# ================================================================ ST-20 Big Mom Pirates (yellow)
CARDS["ST20-001"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "flip_life", "face": "up", "position": "top", "as_cost": True, "optional": True}, give_rested(1)]}]}
CARDS["ST20-002"] = {"abilities": [
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "effect_ko", "target": "self", "cost": "trash_life", "life_position": "top",
                                 "optional": True}]),
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), self_replay_from_trash()]},
]}
CARDS["ST20-003"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "reorder_life", "owner": "self_or_opponent", "look_top": True, "count": 1, "optional": True},
    {"op": "trigger_card_to_hand"}]}]}
CARDS["ST20-004"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        life_cost("top"),
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": BMP, "cost_lte": 3}]},
    {"timing": "trigger", "ops": [rest_opp_char(target_kind="opponent_character", cost_lte=3)]},
]}
CARDS["ST20-005"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "choose_one", "chooser": "opponent", "optional": False, "options": [
        {"id": "hand", "label": "Your opponent trashes 2 cards from their hand",
         "ops": [{"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False}]},
        {"id": "life", "label": "Trash 1 card from the top of your opponent's Life cards",
         "ops": [{"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": False}]},
    ]}]}],
    "notes": "The opponent picks; both options act on the opponent."}

CARDS["ST13-001"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "require_don_attached_gte": 1, "ops": [
    {"op": "place_on_life", "owner": "self", "target_kind": "own_character", "cost_gte": 3, "power_gte": 7000, "position": "top",
     "face": "up", "as_cost": True, "optional": True},
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "duration": "until_opp_turn_end"}]}],
    "notes": "No Q&A. 'Until the start of your next turn' is kept until the end of the opponent's turn (same for power)."}
CARDS["ST13-002"] = {"abilities": [
    {"timing": "activate_main", "once": True, "require_don_attached_gte": 2, "ops": [
        {"op": "search_deck", "top_n": 5, "max_add": 1, "order_bottom": True, "destination": "life", "face": "up", "reveal_adds": True,
         "card_type": "character", "cost_eq": 5}]},
    {"timing": "end_of_your_turn", "ops": [{"op": "trash_life", "position": "all_face_up", "all": True, "face_up": True, "owner": "self",
                                            "optional": False}]}]}
CARDS["ST13-003"] = {"abilities": [
    *both_turns(ops=[{"op": "rule_face_up_life_to_deck_bottom"}]),
    {"timing": "activate_main", "once": True, "optional": True, "require_don_attached_gte": 2, "ops": [
        trash_own_hand(1, as_cost=True, optional=True),
        {"op": "cards_to_life", "count": 2, "optional": True, "from_zone": "hand_or_trash", "card_type": "character", "cost_eq": 5,
         "face": "up", "require_life_lte": 0}]}],
    "notes": "No Q&A. A face-up Life card can still use its [Trigger]; only the add-to-hand part goes to the deck bottom instead."}
CARDS["ST13-004"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_life", "count": 1, "optional": False, "position": "top"},
    {"op": "reorder_life", "owner": "self", "to_deck_top": True}]}]}
for _cid, _name in (("ST13-007", "Sabo"), ("ST13-010", "Portgas.D.Ace"), ("ST13-014", "Monkey.D.Luffy")):
    CARDS[_cid] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
        {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "from_zone": "life_top", "name_contains": _name,
         "cost_eq": 5},
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "leader", "duration": "until_opp_turn_end",
         "if_played": True}]}],
        "notes": "A card that is not played stays on top of the Life face-down (as in the OP10-022 Q&A)."}
CARDS["ST13-009"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "flip_life", "face": "down", "position": "any", "as_cost": True, "optional": True},
    {"op": "trash_life", "count": 1, "owner": "opponent", "position": "top", "optional": True, "require_opp_hand_gte": 7}]}]}
CARDS["ST13-016"] = {"keywords": ["rush"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "reorder_life", "owner": "self", "to_deck_top": True}]}]}
