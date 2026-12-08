"""OP-08 card scripts. Build with: python scripts/build_card_scripts.py op08"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-08"
CARDS = {}

DK = "Drum Kingdom"
ANIMAL = "Animal"
MINKS = "Minks"
WB = "Whitebeard Pirates"
BMP = "Big Mom Pirates"
AKP = "Animal Kingdom Pirates"
SW = "Shandian Warrior"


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


def rest_self_cost():
    return {"op": "rest_character", "target_kind": "self", "as_cost": True, "optional": True}


def freeze(count=1, **kw):
    """「… will not become active in your opponent's next Refresh Phase」."""
    return {"op": "skip_untap", "count": count, "optional": True, "target_kind": "opponent_character_rested", **kw}


def reveal_wb_cost():
    return {"op": "reveal_hand", "count": 2, "as_cost": True, "optional": True, "owner": "self", "trait_contains": WB}


def seraph_trigger(**extra_ops):
    """[Trigger] You may trash 1 card from your hand: If you have 2 or less Life cards, play this card."""
    return {"timing": "trigger", "optional": True, "ops": [
        trash_hand_cost(), self_replay_from_trash(from_zone="hand", require_life_lte=2)]}


# ---------------------------------------------------------------- leaders
CARDS["OP08-001"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "attach_don", "count": 1, "target_count": 3, "optional": True, "from_rested": True, "target_kind": "own_character",
     "trait_contains": f"{ANIMAL}|{DK}"}]}],
    "notes": "Up to 3 different Characters, 1 rested DON!! each."}
CARDS["OP08-002"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_attached_gte": 1, "ops": [
    draw(1), {"op": "hand_to_deck", "count": 1, "position": "top_or_bottom", "optional": False},
    debuff_opp(2000)]}]}
CARDS["OP08-021"] = {"abilities": [{"timing": "activate_main", "once": True, "require_chars_trait_gte": 1, "require_chars_trait": MINKS, "ops": [
    rest_opp_char(cost_lte=5)]}]}
CARDS["OP08-057"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(2),
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": "draw", "label": "If you have 5 or less cards in your hand, draw 1 card", "ops": [draw(1, require_hand_lte=5)]},
        {"id": "cost", "label": "Give up to 1 of your opponent's Characters −2 cost", "ops": [
            {"op": "reduce_cost", "amount": -2, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}]}]}
CARDS["OP08-058"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "flip_life", "face": "up", "position": "top", "count": 2, "as_cost": True, "optional": True},
    gain_don(1, rested=True)]}],
    "notes": "Q&A: cannot be used if either of the top 2 Life cards is already face-up."}
CARDS["OP08-098"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    play_hand(trait_contains=SW, cost_lte_own_don_field=True),
    {"op": "life_to_hand", "count": 1, "position": "top", "owner": "self", "optional": False, "if_played": True}]}],
    "notes": "Q&A: with 0 Life the Character is still played."}

# ---------------------------------------------------------------- red 003-020, 118
CARDS["OP08-003"] = {"keywords": ["blocker"]}
CARDS["OP08-004"] = {"abilities": [{"timing": "on_play", "require_own_name_gte": 1, "require_own_name_contains": "Chess", "ops": [
    ko_opp(power_lte=3000)]}]}
CARDS["OP08-005"] = {"abilities": [{"timing": "on_play", "ops": [
    debuff_opp(2000), play_hand(name_contains="Kuromarimo", require_no_own_name="Kuromarimo")]}]}
CARDS["OP08-006"] = {"abilities": [{"timing": "your_turn", "require_trash_names_all": "Kuromarimo&Chess", "ops": [
    {"op": "buff_self", "amount": 2000}]}],
    "notes": "Q&A: needs a [Kuromarimo] and a [Chess] in the trash ([Chessmarimo] counts as neither)."}
CARDS["OP08-007"] = {"abilities": [
    {"timing": t, "ops": [search(5, ANIMAL, card_type="character", power_lte=4000, destination="play", as_rested=True, reveal_adds=False)]}
    for t in ("on_play", "when_attacking")]}
CARDS["OP08-008"] = {"abilities": [
    {"timing": "on_play", "ops": [debuff_opp(1000)]},
    {"timing": "activate_main", "once": True, "optional": True, "require_don_attached_gte": 1, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True}, kw_self("rush", "turn")]},
]}
CARDS["OP08-009"] = {}
CARDS["OP08-010"] = {"abilities": [{"timing": "activate_main", "once": True, "require_don_attached_gte": 1, "ops": [
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": ANIMAL,
     "exclude_self": True, "duration": "turn"}]}]}
CARDS["OP08-011"] = {}
CARDS["OP08-012"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "require_leader_trait": DK, "ops": [
    ko_opp(power_lte=4000)]}]}
CARDS["OP08-013"] = {"abilities": both_turns(require_don_attached_gte=2, ops=[kw_self("rush")])}
CARDS["OP08-014"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    debuff_opp(2000), {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"}]}],
    "notes": "Q&A: the +2000 applies even if the opponent has no Characters."}
CARDS["OP08-015"] = {"abilities": [{"timing": "on_play", "ops": [
    search(4, DK, name_contains="Tony Tony.Chopper", name_or_trait=True, exclude_name="Dr.Kureha")]}]}
CARDS["OP08-016"] = {"abilities": [{"timing": "activate_main", "optional": True, "require_leader_name": "Tony Tony.Chopper", "ops": [
    rest_self_cost(),
    {"op": "buff", "amount": 2000, "all": True, "target_kind": "own_character", "name_contains": "Tony Tony.Chopper", "duration": "turn",
     "optional": False}]}]}
CARDS["OP08-017"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(4000), debuff_opp(1000, tk="opponent_leader_or_character")]},
    {"timing": "trigger", "ops": [{"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character",
                                   "duration": "turn"}]},
]}
CARDS["OP08-018"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "buff", "amount": 1000, "count": 3, "optional": True, "target_kind": "own_character", "duration": "turn"},
                                  debuff_opp(2000)]},
    {"timing": "trigger", "ops": [debuff_opp(3000, tk="opponent_leader_or_character")]},
]}
CARDS["OP08-019"] = {"abilities": [
    *({"timing": t, "ops": [debuff_opp(3000),
                            {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_character", "duration": "turn"}]}
      for t in ("on_play", "counter_event")),
    {"timing": "trigger", "ops": [ko_opp(power_lte=5000)]},
], "notes": "Q&A: the +3000 applies even if the opponent has no Characters."}
CARDS["OP08-020"] = {"abilities": [{"timing": "opponent_turn", "ops": [
    {"op": "buff_all_own", "amount": 1000, "trait_contains": DK, "include_leader": False}]}]}
CARDS["OP08-118"] = {"abilities": [{"timing": "on_play", "ops": [
    debuff_opp(3000, duration="until_opp_turn_end"),
    debuff_opp(2000, duration="until_opp_turn_end", exclude_prior_target=True),
    ko_opp(power_lte=3000)]}],
    "notes": "Q&A: the −3000, −2000 and K.O. may each pick a different Character."}

# ---------------------------------------------------------------- green 022-039
CARDS["OP08-022"] = {"abilities": [{"timing": "on_play", "require_leader_trait": MINKS, "ops": [freeze(2, cost_lte=5)]}]}
CARDS["OP08-023"] = {"abilities": [{"timing": t, "ops": [freeze(1, cost_lte=7)]} for t in ("on_play", "when_attacking")]}
CARDS["OP08-024"] = {"abilities": [{"timing": "when_attacking", "ops": [freeze(1, cost_lte=4)]}]}
CARDS["OP08-025"] = {"abilities": [{"timing": "on_play", "ops": [freeze(1, cost_lte=3)]}]}
CARDS["OP08-026"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [freeze(1, cost_lte=1)]}]}
CARDS["OP08-027"] = {}
CARDS["OP08-028"] = {"abilities": [{"timing": "on_play", "require_opp_rested_cards_gte": 7, "ops": [kw_self("rush", "turn")]}]}
CARDS["OP08-029"] = {"abilities": both_turns(require_self_active=True, ops=[
    {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "trait_any": [MINKS], "cost_lte": 3, "exclude_name": "Pekoms",
     "optional": False}]),
    "notes": "Protection from your own effects' K.O. is not modelled (effect K.O. protection only checks the opponent's effects)."}
CARDS["OP08-030"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [
    {"op": "choose_one", "chooser": "self", "options": [
        {"id": "don", "label": "Rest up to 1 of your opponent's DON!! cards", "ops": [
            {"op": "rest_don", "count": 1, "owner": "opponent", "optional": True}]},
        {"id": "ko", "label": "K.O. up to 1 of your opponent's rested Characters with a cost of 6 or less", "ops": [
            ko_opp(target_kind="opponent_character_rested", cost_lte=6)]}]}]}]}
CARDS["OP08-031"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": MINKS, "cost_lte": 2}]}]}
CARDS["OP08-032"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    rest_self_cost(), {"op": "active_don", "count": 1, "optional": True, "require_leader_trait": MINKS}]}]}
CARDS["OP08-033"] = {"abilities": [{"timing": "on_play", "require_leader_trait": MINKS, "require_opp_rested_cards_gte": 7, "ops": [
    ko_opp(target_kind="opponent_character_rested", cost_lte=2)]}]}
CARDS["OP08-034"] = {"abilities": [{"timing": "on_play", "ops": [search(5, MINKS, exclude_name="Wanda")]}]}
CARDS["OP08-035"] = {}
CARDS["OP08-036"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "skip_untap", "all": True, "target_kind": "opponent_character", "cost_lte": 7, "require_rested": True,
                                   "optional": False}]},
    {"timing": "trigger", "ops": [rest_opp_char()]},
], "notes": "Q&A: only Characters rested when this resolves stay rested."}
CARDS["OP08-037"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "rest_character", "count": 1, "target_kind": "own_character", "trait_contains": MINKS, "as_cost": True, "optional": True},
        rest_opp_char()]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP08-038"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "rest_character", "count": 2, "target_kind": "own_character", "as_cost": True, "optional": True},
        {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "duration": "until_opp_turn_end",
         "optional": False}]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=3)]},
], "notes": "Q&A: Characters played afterwards are not protected."}
CARDS["OP08-039"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "active_don", "count": 1, "optional": True, "require_leader_trait": MINKS}]},
    {"timing": "end_of_your_turn", "ops": [
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": MINKS}]},
], "notes": "Q&A: the [End of Your Turn] works whatever your Leader is."}

# ---------------------------------------------------------------- blue 040-056
CARDS["OP08-040"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    reveal_wb_cost(),
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4,
     "require_leader_trait": WB}]}]}
CARDS["OP08-041"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_hand", "target_kind": "self", "as_cost": True, "optional": True},
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 1,
     "require_leader_trait": "Kuja Pirates"}]}]}
CARDS["OP08-042"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 3}]}]}
CARDS["OP08-043"] = {"abilities": [{"timing": "on_play", "require_leader_trait": WB, "require_life_lte": 2, "ops": [
    {"op": "attack_tax", "all": False, "snapshot_opp_chars": True, "trash_hand": 2, "duration": "until_opp_turn_end"}]}],
    "notes": "Q&A: only Characters on the field when this resolves are affected."}
CARDS["OP08-044"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    reveal_wb_cost(), {"op": "buff_self", "amount": 2000, "duration": "turn"}]}]}
CARDS["OP08-045"] = {"abilities": both_turns(ops=[
    {"op": "replace_leave", "trigger": "ko_or_opp_effect", "target": "self", "cost": "trash_self", "then_draw": 1, "optional": False}]),
    "notes": "Q&A: being trashed this way is not a K.O."}
CARDS["OP08-046"] = {"abilities": [{"timing": "your_turn", "once": True, "on_char_removed_by_own_effect": True,
                                    "require_opp_hand_gte": 5, "ops": [
    {"op": "opponent_hand_to_bottom", "count": 1, "optional": False},
    {"op": "rest_character", "target_kind": "self", "optional": False}]}],
    "notes": "Q&A: works even if this Character is already rested."}
CARDS["OP08-047"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "return_to_hand", "count": 1, "target_kind": "own_character", "exclude_self": True, "as_cost": True, "optional": True},
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 6}]}]}
CARDS["OP08-048"] = {}
CARDS["OP08-049"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "reveal_deck_top", "trait_contains": WB},
    kw_self("rush", "turn") | {"if_revealed": True},
    {"op": "search_deck", "top_n": 1, "max_add": 0, "order_bottom": True, "to_top_or_bottom": True, "destination": "hand"}]}]}
CARDS["OP08-050"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    draw(2), {"op": "hand_to_deck", "count": 2, "position": "top_or_bottom", "optional": False}]}]}
CARDS["OP08-051"] = {"abilities": [
    {"timing": "on_play", "require_your_turn": True, "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Edward Weevil",
         "duration": "turn"}]}]}
CARDS["OP08-052"] = {"abilities": [{"timing": "on_play", "ops": [
    search(1, WB, card_type="character", cost_lte=4, destination="play", to_top_or_bottom=True, reveal_adds=False)]}]}
CARDS["OP08-053"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": WB, "ops": [
        search(3, WB, name_contains="Monkey.D.Luffy", name_or_trait=True, to_top_or_bottom=True)]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP08-054"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(3000),
    search(1, WB, card_type="character", cost_lte=3, destination="play", to_top_or_bottom=True, reveal_adds=False)]}]}
CARDS["OP08-055"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    reveal_wb_cost(), {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 6}]}]}
CARDS["OP08-056"] = {"abilities": [
    {"timing": "your_turn", "once": True, "on_own_trait_leave_or_ko": WB, "on_any_leave": True, "victim_by_effect_only": True, "ops": [
        draw(1), {"op": "hand_to_deck", "count": 1, "position": "top_or_bottom", "optional": False}]},
    {"timing": "trigger", "ops": [self_replay_from_trash(from_zone="hand", card_type="stage")]},
]}

# ---------------------------------------------------------------- purple 059-077, 119
CARDS["OP08-059"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(),
    play_hand(name_contains="King", cost_lte=7, require_leader_trait=AKP, require_don_field_gte=10)]}]}
CARDS["OP08-060"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), kw_self("rush", "turn") | {"require_opp_don_field_gte": 5}]}],
    "notes": "Q&A: [Rush] stays even if the opponent's DON!! later drops below 5."}
CARDS["OP08-061"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [don_minus(1), ko_opp(cost_lte=3)]}]}
CARDS["OP08-062"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(),
    play_hand(name_contains="Charlotte Katakuri", cost_gte=3, cost_lte_opp_don_field=True, require_leader_trait=BMP)]}]}
CARDS["OP08-063"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "flip_life", "face": "down", "position": "top", "as_cost": True, "optional": True}, gain_don(1)]}],
    "notes": "Q&A: cannot be used if the top Life card is already face-down."}
CARDS["OP08-064"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(1), play_hand(name_contains="Biscuit Warrior")]}]}
CARDS["OP08-065"] = {}
CARDS["OP08-066"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [gain_don(1, rested=True)]}]}
CARDS["OP08-067"] = {"abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [gain_don(1, rested=True)]}]}
CARDS["OP08-068"] = {"abilities": [
    {"timing": "on_ko", "ops": [gain_don(1, rested=True)]},
    {"timing": "trigger", "optional": True, "ops": [don_minus(1), self_replay_from_trash(from_zone="hand")]},
]}
CARDS["OP08-069"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), trash_hand_cost(),
    {"op": "add_life", "count": 1, "optional": True, "position": "top"},
    {"op": "place_on_life", "count": 1, "owner": "opponent", "position": "top_or_bottom", "face": "up", "target_kind": "opponent_character",
     "cost_lte": 6, "optional": True}]}]}
CARDS["OP08-070"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "optional": True, "ops": [
    don_minus(1), play_hand(name_contains="Viscount Hiyoko", cost_lte=5)]}]}
CARDS["OP08-071"] = {"abilities": [{"timing": "on_ko", "require_opponent_turn": True, "optional": True, "ops": [
    don_minus(1), play_hand(from_zone="deck", name_contains="Baron Tamago", cost_lte=4)]}]}
CARDS["OP08-072"] = {"keywords": ["blocker"], "notes": "Deck rule: any number of copies may be in a deck."}
CARDS["OP08-073"] = {"abilities": [{"timing": "on_ko", "require_opponent_turn": True, "optional": True, "ops": [
    don_minus(1), play_hand(from_zone="deck", name_contains="Count Niwatori", cost_lte=6)]}]}
CARDS["OP08-074"] = {"abilities": [{"timing": "activate_main", "once": True, "require_no_other_name": "Black Maria", "ops": [
    gain_don(5, rested=True), {"op": "equalize_don_to_opponent", "at_end_of_turn": True}]}],
    "notes": "Q&A: the end-of-turn return still happens if this Character left the field; it counts as DON!! returning."}
CARDS["OP08-075"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        don_minus(1), rest_opp_char(target_kind="opponent_character", cost_lte=2), {"op": "flip_life", "all": True, "face": "down", "optional": False}]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP08-076"] = {"abilities": [
    {"timing": "on_play", "ops": [gain_don(1), gain_don(1) | {"require_opp_char_power_gte": 6000}]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP08-077"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(2), ko_opp(count=2, cost_lte=6, require_leader_trait=f"{AKP}|{BMP}")]}]}
CARDS["OP08-119"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    don_minus(10),
    {"op": "ko", "all": True, "target_kind": "any_character", "exclude_self": True, "optional": False},
    {"op": "add_life", "count": 1, "optional": True, "position": "top"},
    {"op": "trash_life", "count": 1, "owner": "opponent", "position": "top", "optional": True}]}]}

# ---------------------------------------------------------------- black 078-097
CARDS["OP08-078"] = {}
CARDS["OP08-079"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "trash", "optional": True, "target_kind": "opponent_character", "cost_lte": 7, "require_played_this_turn": True},
    {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "require_played_this_turn": True}]}],
    "notes": "Q&A: may be activated on later turns; then only the hand trash happens."}
CARDS["OP08-080"] = {"abilities": [{"timing": "on_play", "ops": [search(5, AKP, exclude_name="Queen")]}]}
CARDS["OP08-081"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "trait_contains": "CP", "as_cost": True},
    ko_opp(cost_eq=0)]}]}
CARDS["OP08-082"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    rest_don_cost(1), rest_self_cost(),
    {"op": "reduce_cost", "amount": -2, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}
CARDS["OP08-083"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "static_reduce_opp_cost", "amount": -1}]}]}
CARDS["OP08-084"] = {"abilities": [
    *both_turns(ops=[{"op": "grant_cost", "amount": 4, "target_kind": "self", "optional": False}]),
    {"timing": "activate_main", "optional": True, "ops": [rest_self_cost(), draw(1), trash_own_hand(1), ko_opp(cost_lte=3)]},
], "notes": "Q&A: the +4 cost applies only on the field."}
CARDS["OP08-085"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_own_char_cost_gte": 8, "ops": [
    ko_opp(cost_lte=4)]}]}
CARDS["OP08-086"] = {"abilities": [{"timing": "on_play", "require_opp_char_cost_eq": 0, "ops": [draw(2), trash_own_hand(2)]}]}
CARDS["OP08-087"] = {"keywords": ["blocker"], "abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "reduce_cost", "amount": -1, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"}]}]}
CARDS["OP08-088"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_cost", "amount": 1, "count": 1, "optional": True, "target_kind": "own_character", "duration": "until_opp_turn_end"}]}]}
CARDS["OP08-089"] = {}
CARDS["OP08-090"] = {"abilities": [{"timing": "on_play", "ops": [play_trash(trait_contains="SMILE", cost_lte=2)]}]}
CARDS["OP08-091"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_opp(cost_lte=3)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3)]},
]}
CARDS["OP08-092"] = {"abilities": [{"timing": "on_play", "ops": [play_trash(name_contains="Ulti", cost_lte=4)]}]}
CARDS["OP08-093"] = {"abilities": both_turns(require_don_attached_gte=1, ops=[
    {"op": "grant_cost", "amount": 2, "target_kind": "self", "optional": False}])}
CARDS["OP08-094"] = {"abilities": [
    *({"timing": t, "optional": True, "ops": [
        {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "as_cost": True}, ko_opp(cost_lte=2)]}
      for t in ("on_play", "counter_event")),
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP08-095"] = {"abilities": [
    {"timing": "on_play", "require_trash_gte": 10, "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "duration": "until_opp_turn_end"}]},
    {"timing": "trigger", "ops": [{"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character",
                                   "duration": "turn"}]},
]}
CARDS["OP08-096"] = {"abilities": [
    {"timing": "counter_event", "ops": [{"op": "trash_deck_top", "count": 1}, buff_battle(5000, if_trashed_cost_gte=6)]},
    {"timing": "trigger", "ops": [play_trash(color="black", cost_lte=3)]},
]}
CARDS["OP08-097"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": AKP, "ops": [
        {"op": "reduce_cost", "amount": -2, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"},
        ko_opp(cost_eq=0)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3)]},
]}

# ---------------------------------------------------------------- yellow 099-117
CARDS["OP08-099"] = {}
CARDS["OP08-100"] = {"abilities": [{"timing": "on_play", "ops": [
    search(7, name_contains="Upper Yard", card_type="stage", destination="play", reveal_adds=False)]}]}
CARDS["OP08-101"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "trash_life", "count": 1, "owner": "self", "position": "top", "as_cost": True, "optional": True},
    {"op": "add_life", "count": 1, "optional": False, "position": "top", "at_end_of_turn": True, "require_leader_trait": BMP}]}]}
CARDS["OP08-102"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(), ko_opp(cost_lte_own_life=True)]}]}
CARDS["OP08-103"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True},
    {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "duration": "until_opp_turn_end"}]}]}
CARDS["OP08-104"] = {"abilities": [{"timing": "trigger", "optional": True, "ops": [
    trash_hand_cost(), self_replay_from_trash(from_zone="hand"), draw(1)]}]}
CARDS["OP08-105"] = {"abilities": [
    {"timing": "your_turn", "once": True, "require_don_attached_gte": 1, "on_life_leave": True, "on_life_leave_from": "opponent", "ops": [
        draw(2), trash_own_hand(1)]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
], "notes": "Q&A: any removal of an opponent's Life card counts (their own effects too); looking or reordering does not."}
CARDS["OP08-106"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [trash_hand_cost() | {"require_trigger": True}, ko_opp(cost_lte=5), draw(1, require_hand_lte=3)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP08-107"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    rest_self_cost(),
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Charlotte Pudding",
     "duration": "turn"}]}]}
CARDS["OP08-108"] = {}
CARDS["OP08-109"] = {"abilities": [{"timing": "on_play", "require_leader_trait": SW, "require_own_name_on_field": "Kalgara", "ops": [
    {"op": "add_life", "count": 1, "optional": True, "position": "top"}]}]}
CARDS["OP08-110"] = {"abilities": [{"timing": "on_play", "ops": [
    search(5, name_contains="Upper Yard"),
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "from_zone": "hand", "name_contains": "Upper Yard"}]}]}
CARDS["OP08-111"] = {"abilities": [
    {"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [{"op": "deny_blocker", "duration": "battle", "optional": False}]},
    seraph_trigger(),
]}
CARDS["OP08-112"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6,
                                   "exclude_name": "Monkey.D.Luffy", "duration": "until_opp_turn_end"}]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP08-113"] = {"abilities": [{"timing": "trigger", "optional": True, "ops": [
    trash_hand_cost(), self_replay_from_trash(from_zone="hand", require_life_lte=2), ko_opp(cost_lte=3, require_life_lte=2)]}]}
CARDS["OP08-114"] = {"abilities": [
    *both_turns(require_don_attached_gte=1, require_life_less_than_opponent=True, ops=[
        {"op": "buff_self", "amount": 2000},
        {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "attacker_attribute": "Slash", "optional": False}]),
    seraph_trigger(),
], "notes": "Q&A: the +2000 applies outside battles with <Slash> cards too."}
CARDS["OP08-115"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(3000, require_leader_trait=SW),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "from_zone": "hand", "name_contains": "Upper Yard"}]},
    {"timing": "trigger", "ops": [draw(2), trash_own_hand(1)]},
], "notes": "No Q&A: the Leader condition is read as covering only the +3000."}
CARDS["OP08-116"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(4000),
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "owner": "self", "optional": True},
    {"op": "hand_to_life", "count": 1, "optional": True, "face": "up", "position": "top", "trait_contains": SW, "if_life_to_hand": True}]}]}
CARDS["OP08-117"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "trash_life", "count": 1, "owner": "self", "position": "top", "as_cost": True, "optional": True}, ko_opp(cost_lte=7)]},
    {"timing": "trigger", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top", "as_cost": True, "owner": "self", "optional": True},
        {"op": "hand_to_life", "count": 1, "optional": True, "position": "top"}]},
]}
