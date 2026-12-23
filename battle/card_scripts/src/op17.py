import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-17"
CARDS = {}
WB = "Whitebeard Pirates"
WANO = "Land of Wano"
NEWGATE_OR_WANO = {"require_leader_name_or_trait": True, "require_leader_name": "Edward.Newgate", "require_leader_trait": WANO}

# ---------------------------------------------------------------- red 001-019
CARDS["OP17-001"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    trash_hand_cost(), buff_battle(4000)]}]}
CARDS["OP17-002"] = {"abilities": [{"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": 3000}]}]}
CARDS["OP17-003"] = {"keywords": ["rush_character"], "abilities": [{"timing": "on_play", **NEWGATE_OR_WANO, "ops": [
    debuff_opp(6000, tk="opponent_character_rested")]}]}
CARDS["OP17-004"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "count": 1, "optional": True, "trait_contains": f"{WANO}|{WB}", "duration": "turn"}]}]}
CARDS["OP17-005"] = {"abilities": [
    {"timing": "hand_cost", "require_opp_char_power_gte": 10000, "ops": [{"op": "hand_cost_reduce", "amount": -4}]},
    {"timing": "on_play", "require_leader_monocolor": True, "ops": [
        {"op": "set_base_power", "target_kind": "leader", "amount": 8000, "duration": "until_opp_turn_end", "optional": False}]},
]}
CARDS["OP17-007"] = {"abilities": [{"timing": "on_play", **NEWGATE_OR_WANO, "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": f"{WANO}|{WB}", "power_lte": 6000, "from_zone": "hand"}]}]}
CARDS["OP17-008"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Edward.Newgate", "ops": [
    {"op": "set_base_power", "target_kind": "leader", "amount": 8000, "duration": "until_opp_turn_end", "optional": False}]}]}
CARDS["OP17-009"] = {"abilities": [
    {"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": 3000}]},
    {"timing": "on_play", "ops": [ko_opp(base_power_lte=2000)]},
]}
CARDS["OP17-010"] = {"abilities": [{"timing": "activate_main", "once": True, "require_opp_char_power_gte": 10000, "require_no_other_name": "Fossa", "ops": [
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "until_opp_turn_end"},
    {"op": "buff_self", "amount": 2000, "duration": "until_opp_turn_end"},
]}]}
CARDS["OP17-011"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 2, "ops": [debuff_opp(4000)]}]}
CARDS["OP17-012"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "ops": [
    {"op": "play_from_hand", "count": 1, "optional": True, "cost_eq": 1, "trait_contains": WB, "from_zone": "hand"}]}]}
CARDS["OP17-013"] = {"abilities": [
    {"timing": "hand_cost", "require_opp_char_power_gte": 10000, "ops": [{"op": "hand_cost_reduce", "amount": -2}]},
    {"timing": "on_play", "require_leader_name": "Edward.Newgate", "ops": [debuff_opp(6000, tk="opponent_character_rested")]},
]}
CARDS["OP17-014"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(base_power_lte=2000)]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [trash_self_cost(),
        {"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP17-015"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "cost": "ko_self"}]},
    {"timing": "on_ko", "optional": True, "ops": [trash_hand_cost(WB), self_replay_from_trash()]},
]}
CARDS["OP17-016"] = {"abilities": [{"timing": "on_play", "ops": [ko_opp(base_power_lte=2000), ko_opp(base_power_lte=2000)]}]}
CARDS["OP17-017"] = {"abilities": [{"timing": "counter_event", "ops": [
    buff_battle(2000, trait_contains=WB),
    debuff_opp(2000, tk="opponent_leader_or_character")]}]}
CARDS["OP17-018"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(2), {"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_stage"}]},
    {"timing": "counter_event", "require_chars_base_power_count_gte": 2, "require_chars_base_power_gte": 8000, "ops": [buff_battle(4000)]},
]}
CARDS["OP17-019"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, WB)]},
    {"timing": "trigger", "ops": [{"op": "buff", "amount": 1000, "target_kind": "leader", "duration": "turn", "optional": False}]},
]}

# ---------------------------------------------------------------- green 020-038
RHP = "Red-Haired Pirates"
RHP_LEADER = {"require_leader_trait": RHP}


def rest_opp(count=1, **kw):
    kw.setdefault("target_kind", "opponent_character_active")
    return {"op": "rest_character", "count": count, "optional": True, **kw}


def rest_own_cards(n):
    """"You may rest N of your cards" (Leader, Characters, Stages, DON!!)."""
    return {"op": "rest_character", "target_kind": "own_character", "count": n, "as_cost": True, "optional": True,
            "include_leader": True, "include_don": True, "include_stage": True}


CARDS["OP17-020"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "choose_one", "as_cost": True, "optional": True, "options": [
        {"id": "trash", "label": "Trash 1 card from your hand", "require_hand_gte": 1, "ops": [trash_hand_cost()]},
        {"id": "don", "label": "Rest 1 of your DON!! cards", "require_don_active_gte": 1, "ops": [rest_don_cost(1)]},
    ]},
    {"op": "skip_untap", "target_kind": "opponent_character_rested", "count": 1, "optional": True},
]}]}
CARDS["OP17-021"] = {"abilities": [{"timing": "your_turn", "ops": [
    {"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "trait_contains": RHP, "cost": "rest_own"}]}]}
CARDS["OP17-022"] = {"keywords": ["rush"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "active_don", "count": 2},
    {"op": "rest_character", "all": True, "target_kind": "opponent_character", "optional": False}]}]}
CARDS["OP17-023"] = {"abilities": [{"timing": "your_turn", "ops": [
    {"op": "replace_leave", "trigger": "ko", "optional": True, "target": "own_filtered", "trait_contains": "East Blue|Straw Hat Crew", "cost": "rest_self"}]}]}
CARDS["OP17-024"] = {"keywords": ["banish"], "abilities": [{"timing": "on_play", "ops": [rest_opp()]}]}
CARDS["OP17-025"] = {"abilities": [
    {"timing": "on_ko", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=6)]},
    {"timing": "activate_main", "once": True, "require_leader_name": "Shanks", "ops": [
        {"op": "attach_don", "count": 1, "from_rested": True, "optional": True, "target_kind": "leader"}]},
]}
CARDS["OP17-026"] = {"abilities": [
    {"timing": "when_attacking", **RHP_LEADER, "ops": [rest_opp(cost_lte=2)]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP17-027"] = {"keywords": ["rush_character"], "abilities": [{"timing": "on_play", **RHP_LEADER, "ops": [
    {"op": "draw", "count": 1}, rest_opp(), rest_opp()]}]}
CARDS["OP17-028"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    ko_opp(target_kind="opponent_character_rested", cost_lte=6)]}]}
CARDS["OP17-029"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "active_don", "count": 1}, rest_opp(cost_lte=2), rest_opp(cost_lte=2)]}]}
CARDS["OP17-030"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        rest_don_cost(1),
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"}]},
    {"timing": "activate_main", "once": True, "require_hand_lte": 5, "ops": [{"op": "active_don", "count": 1}]},
]}
CARDS["OP17-031"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1}, rest_opp(cost_lte=8)]},
    {"timing": "end_of_your_turn", "ops": [
        {"op": "set_character_active", "target_kind": "own_character", "count": 1, "optional": True, "trait_contains": RHP}]},
]}
CARDS["OP17-032"] = {"abilities": [{"timing": "on_play", "ops": [search(3, RHP)]}]}
CARDS["OP17-033"] = {"abilities": [
    {"timing": "on_play", "ops": [search(3, RHP)]},
    {"timing": "on_opponent_attack", "optional": True, "ops": [trash_self_cost(), rest_opp(target_kind="opponent_leader_or_character")]},
]}
CARDS["OP17-034"] = {"abilities": [{"timing": "activate_main", "once": True, "require_opp_leader_power_gte": 6000, "ops": [
    {"op": "active_don", "count": 1},
    {"op": "set_base_power", "target_kind": "leader", "amount": 6000, "duration": "until_opp_turn_end", "optional": False, "require_leader_trait": RHP}]}]}
CARDS["OP17-036"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(6), rest_opp(),
        ko_opp(target_kind="opponent_character_rested", cost_lte=6), ko_opp(target_kind="opponent_character_rested", cost_lte=6)]},
    {"timing": "counter_event", "ops": [buff_battle(4000, name_contains="Shanks")]},
]}
CARDS["OP17-037"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, RHP)]},
    {"timing": "counter_event", "optional": True, "require_own_active_cards_gte": 1, "ops": [rest_own_cards(1), buff_battle(3000)]},
]}
CARDS["OP17-038"] = {"abilities": [
    {"timing": "on_play", "optional": True, "require_own_active_cards_gte": 4, "ops": [rest_own_cards(4), rest_opp()]},
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
]}

# ---------------------------------------------------------------- blue 039-057
ROCKS = "Rocks Pirates"


def rocks_counter():
    return {"timing": "counter_event", "ops": [buff_battle(2000, trait_contains=ROCKS)]}


CARDS["OP17-039"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "reveal_deck_top", "trait_contains": ROCKS},
    {"op": "draw", "count": 2, "if_revealed": True}]}]}
CARDS["OP17-040"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1}]},
    {"timing": "on_own_leader_battle", "once": True, "optional": True, "require_leader_trait": ROCKS, "ops": [
        trash_hand_cost(), {"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP17-041"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), {"op": "owner_orders_bottom", "start": True},
    {"op": "return_to_bottom", "all": True, "target_kind": "opponent_character", "base_cost_eq": 1, "optional": False},
    {"op": "owner_orders_bottom"}]}]}
CARDS["OP17-042"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "reveal_hand", "count": 3, "trait_contains": ROCKS, "as_cost": True, "optional": True},
    debuff_opp(3000)]}]}
CARDS["OP17-043"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "replace_leave", "trigger": "leave", "optional": True, "target": "self", "cost": "trash_hand", "count": 2}]},
    {"timing": "on_play", "ops": [
        {"op": "set_base_power", "target_kind": "leader", "amount": 6000, "duration": "until_opp_turn_end", "optional": False}]},
]}
CARDS["OP17-044"] = {"abilities": [
    {"timing": "opponent_turn", "while_rested": True, "require_leader_trait": ROCKS, "ops": [{"op": "taunt"}]},
    {"timing": "activate_main", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True},
        {"op": "draw", "count": 1},
        {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"}]},
]}
CARDS["OP17-045"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "cost": "trash_hand", "count": 2}]},
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1}]},
]}
CARDS["OP17-046"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 5}]}]}
CARDS["OP17-047"] = {"abilities": [{"timing": "end_of_your_turn", "require_hand_lte": 2, "ops": [
    {"op": "opponent_hand_to_bottom", "count": 1}]}]}
CARDS["OP17-048"] = {"keywords": ["rush_character"], "abilities": [
    {"timing": t, "once": True, "optional": True, "ops": [trash_hand_cost(ROCKS), debuff_opp(3000)]}
    for t in ("when_attacking", "on_opponent_attack")
]}
CARDS["OP17-049"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "choose_one", "chooser": "opponent", "optional": False, "options": [
        {"id": "draw", "label": "Your opponent draws 2 cards", "ops": [{"op": "draw", "count": 2}]},
        {"id": "trash", "label": "You trash 2 cards from your hand", "ops": [
            {"op": "trash_hand", "count": 2, "owner": "opponent", "optional": False}]},
    ]}]},
    {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [trash_hand_cost(), buff_battle(1000)]},
]}
CARDS["OP17-050"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "look_deck", "count": 2}, {"op": "draw", "count": 1}]}]}
CARDS["OP17-052"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "event", "color": "blue", "cost_eq": 0}]}]}
CARDS["OP17-053"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "opponent_hand_to_bottom", "count": 2}]},
    {"timing": "activate_main", "once": True, "optional": True, "ops": [trash_hand_cost(), {"op": "buff_self", "amount": 3000}]},
]}
CARDS["OP17-054"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 6, "duration": "until_opp_turn_end"}]},
    {"timing": "activate_main", "optional": True, "require_don_active_gte": 3, "ops": [
        rest_don_cost(3), {"op": "rest_character", "target_kind": "self", "as_cost": True},
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "until_opp_turn_end"}]},
]}
CARDS["OP17-055"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(1),
        {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "own_leader_or_character", "count": 1, "optional": True, "name_contains": "Rocks.D.Xebec", "duration": "turn"}]},
    rocks_counter(),
]}
CARDS["OP17-056"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(5),
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 6}]},
    rocks_counter(),
]}
CARDS["OP17-057"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    {"op": "rest_character", "target_kind": "own_stage", "as_cost": True}, trash_hand_cost(), buff_battle(1000, trait_contains=ROCKS)]}]}

# ---------------------------------------------------------------- purple 058-078
AKP = "Animal Kingdom Pirates"
AKP_LEADER = {"require_leader_trait": AKP}
COST10 = {"require_own_char_cost_gte": 10}  # "If you have a Character with a cost of 10 or more"


def don_cost_ability(timing, ops, **gates):
    """"DON!! −N: …" — paying is optional; the gate hides it when the condition is false."""
    n = gates.pop("don", 1)
    return {"timing": timing, "optional": True, **gates, "ops": [don_minus(n), *ops]}


def trash_buff(amount):
    return {"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [trash_hand_cost(), buff_battle(amount)]}


CARDS["OP17-058"] = {"abilities": [
    {"timing": t, "once": True, "optional": True, "ops": [don_minus(1), debuff_opp(2000)]}
    for t in ("when_attacking", "on_opponent_attack")
]}
CARDS["OP17-059"] = {"keywords": ["blocker"], "abilities": [don_cost_ability("on_play", [
    {"op": "draw", "count": 1}, ko_opp(cost_lte=2), ko_opp(cost_lte=2)])]}
CARDS["OP17-060"] = {"abilities": [{"timing": "on_play", "require_leader_trait": AKP, "ops": [
    gain_don(1), ko_opp(power_lte=3000)]}]}
CARDS["OP17-061"] = {"abilities": [
    don_cost_ability("on_play", [{"op": "add_life", "count": 1, "optional": True, "position": "top"}], **AKP_LEADER),
    {"timing": "activate_main", "optional": True, "ops": [
        trash_self_cost(),
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "King|Queen|Jack", "from_zone": "hand"}]},
]}
CARDS["OP17-062"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_don_returned", "once": True, "require_your_turn": True, "ops": [
    gain_don(1), {"op": "active_don", "count": 1}]}]}
CARDS["OP17-063"] = {"abilities": [
    {"timing": "hand_cost", "ops": [{"op": "hand_counter", "amount": 1000, "card_type": "character", "all": True, "require_no_counter": True}]},
    {"timing": "activate_main", "once": True, "optional": True, "require_played_this_turn": True, "ops": [
        don_minus(1),
        {"op": "negate_effects", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6, "duration": "turn"},
        {"op": "ko", "same_target_as_prior": True, "optional": False, "target_kind": "opponent_character"}]},
]}
CARDS["OP17-064"] = {"keywords": ["blocker"], "abilities": [trash_buff(2000)]}
CARDS["OP17-065"] = {"keywords": ["banish"], "abilities": [don_cost_ability("on_play", [
    {"op": "draw", "count": 1},
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5, "duration": "until_opp_turn_end"},
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5, "duration": "until_opp_turn_end"}])]}
CARDS["OP17-066"] = {"abilities": [don_cost_ability("on_play", [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"}], **COST10)]}
CARDS["OP17-067"] = {"abilities": [don_cost_ability("on_play", [rest_opp()], **COST10)]}
CARDS["OP17-068"] = {"abilities": [{"timing": "when_attacking", "optional": True, **AKP_LEADER, "ops": [
    trash_hand_cost(count=2), gain_don(2, rested=True)]}]}
CARDS["OP17-069"] = {"keywords": ["rush_character"], "abilities": [don_cost_ability("on_play", [debuff_opp(2000)], **AKP_LEADER)]}
CARDS["OP17-071"] = {"abilities": [
    don_cost_ability("on_play", [ko_opp(cost_lte=2), ko_opp(cost_lte=2)]),
    {"timing": "trigger", "ops": [self_replay_from_trash()]},
]}
CARDS["OP17-072"] = {"keywords": ["blocker"], "abilities": [trash_buff(1000)]}
CARDS["OP17-073"] = {"abilities": [{"timing": "on_play", "optional": True, **AKP_LEADER, "ops": [trash_hand_cost(), gain_don(1)]}]}
CARDS["OP17-074"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [gain_don(1, rested=True)]}]}
CARDS["OP17-075"] = {"abilities": [don_cost_ability("on_play", [
    {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "face_down": True}], don=2)]}
CARDS["OP17-076"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [trash_hand_cost(), buff_battle(3000)]},
    don_cost_ability("trigger", [{"op": "draw", "count": 2}]),
]}
CARDS["OP17-077"] = {"abilities": [
    {"timing": "on_play", "optional": True, **AKP_LEADER, "ops": [rest_don_cost(3), trash_hand_cost(count=2), gain_don(3, rested=True)]},
    don_cost_ability("counter_event", [{"op": "buff", "amount": 4000, "target_kind": "leader", "duration": "battle", "optional": False}]),
]}
CARDS["OP17-078"] = {"abilities": [
    {"timing": "on_play", "optional": True, **AKP_LEADER, "ops": [rest_don_cost(2), trash_hand_cost(count=2), gain_don(3, rested=True)]},
    {"timing": "counter_event", "ops": [buff_battle(4000)]},
]}

# ---------------------------------------------------------------- black 079-098
ELB = "Elbaph"
ANY12 = {"require_field_char_cost_gte": 12}  # "If there is a Character with a cost of 12 or more" (either side)
ELB_LEADER = {"require_leader_trait": ELB}


def plus_12_cost(**gates):
    return both_turns(**gates, ops=[{"op": "grant_cost", "amount": 12, "optional": False, "target_kind": "self", "duration": "permanent"}])


def plus_3000_if_12():
    return both_turns(**ANY12, ops=[{"op": "buff_self", "amount": 3000}])


def giant_pair(partner):
    return {"abilities": [*plus_12_cost(), {"timing": "on_play", **ELB_LEADER, "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": partner, "cost_lte": 5, "from_zone": "hand_or_trash"},
        {"op": "cannot_play_from_hand", "card_type": "character", "also_effects": True}]}]}


CARDS["OP17-079"] = {"abilities": both_turns(ops=[
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "own_character", "all": True, "cost_gte": 12, "duration": "permanent", "optional": False}])}
CARDS["OP17-080"] = {"abilities": [*plus_3000_if_12(), {"timing": "on_play", "ops": [search(3, ELB, trash_rest=True, order_bottom=False)]}]}
CARDS["OP17-081"] = {"abilities": [*plus_12_cost(**ELB_LEADER), {"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), {"op": "add_from_trash", "count": 1, "optional": True, "card_type": "character", "cost_lte": 8, "exclude_name": "Gerd"}]}]}
CARDS["OP17-082"] = {"abilities": [*plus_3000_if_12(), {"timing": "on_play", "ops": [
    {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 2, "optional": False, "owner": "self"}]}]}
CARDS["OP17-083"] = {"abilities": both_turns(**ANY12, ops=[
    {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent", "optional": False},
    {"op": "buff_self", "amount": 3000}])}
CARDS["OP17-084"] = {"abilities": [{"timing": "on_play", **ANY12, "ops": [
    {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "own_character", "count": 1, "optional": True, "duration": "turn"}]}]}
CARDS["OP17-085"] = giant_pair("Brogy")
CARDS["OP17-086"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [trash_hand_cost(ELB), {"op": "draw", "count": 2}]}]}
CARDS["OP17-087"] = {"abilities": [*plus_3000_if_12(), {"timing": "on_play", **ANY12, "ops": [debuff_opp(3000)]}]}
CARDS["OP17-089"] = {"abilities": [*plus_12_cost(), {"timing": "on_play", "ops": [search(3, ELB, trash_rest=True, order_bottom=False)]}]}
CARDS["OP17-090"] = {"abilities": [*plus_3000_if_12(), {"timing": "on_play", **ANY12, "ops": [ko_opp(cost_lte=2)]}]}
CARDS["OP17-091"] = {"abilities": [*plus_3000_if_12(), {"timing": "on_play", **ANY12, "ops": [
    {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}]}]}
CARDS["OP17-092"] = giant_pair("Dorry")
CARDS["OP17-093"] = {"abilities": [
    {"timing": "your_turn", **ANY12, "ops": [{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent", "optional": False}]},
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 2, "from_zone": "trash"}]},
]}
CARDS["OP17-094"] = {"abilities": plus_12_cost(**ELB_LEADER)}
CARDS["OP17-095"] = {"abilities": [*plus_3000_if_12(), {"timing": "your_turn", "ops": [
    {"op": "replace_leave", "trigger": "opp_effect", "optional": True, "target": "own_filtered", "cost": "trash_to_bottom", "trash_count": 3}]}]}
CARDS["OP17-096"] = {"abilities": [
    {"timing": "counter_event", **ANY12, "ops": [buff_battle(4000)]},
    {"timing": "trigger", "ops": [{"op": "add_from_trash", "count": 1, "optional": True, "trait_contains": ELB}]},
]}
CARDS["OP17-097"] = {"abilities": [
    {"timing": "on_play", "ops": [{"op": "reduce_cost", "amount": -1, "all": True, "target_kind": "opponent_character", "optional": False}]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}
CARDS["OP17-098"] = {"abilities": [
    {"timing": "on_play", "optional": True, **ANY12, "ops": [rest_don_cost(6), ko_opp(cost_lte=6), ko_opp(cost_lte=6)]},
    {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle", "optional": False}]},
]}

# ---------------------------------------------------------------- yellow 099-117, 118-119
BM = "Big Mom Pirates"
BM_LEADER = {"require_leader_trait": BM}
PLAY_SELF = {"timing": "trigger", "ops": [self_replay_from_trash()]}
LIFE_TOP = {"op": "add_life", "count": 1, "optional": True, "position": "top"}


def your_turn_on_play(ops, **kw):
    return {"timing": "on_play", "require_your_turn": True, **kw, "ops": ops}


CARDS["OP17-099"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    trash_hand_cost(),
    {"op": "choose_one", "chooser": "opponent", "optional": False, "options": [
        {"id": "life", "label": "Your opponent trashes 1 card from their hand, then adds their deck top to their Life", "ops": [
            {"op": "trash_hand", "count": 1, "owner": "self", "optional": False}, LIFE_TOP]},
        {"id": "trash", "label": "Your opponent trashes 1 card from your hand (face-down)", "ops": [
            {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, "face_down": True}]},
    ]}]}]}
CARDS["OP17-101"] = {"abilities": [
    {"timing": "activate_main", "once": True, "optional": True, "require_life_gte": 1, "ops": [
        {"op": "life_to_hand", "count": 1, "as_cost": True, "position": "top"}, debuff_opp(3000)]},
    {"timing": "trigger", "optional": True, "ops": [trash_hand_cost(), ko_opp(cost_lte=5)]},
]}
CARDS["OP17-102"] = {"abilities": [
    {"timing": "on_ko", "ops": [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "power_lte": 4000,
                                 "exclude_name": "Charlotte Oven", "from_zone": "trash"}]},
    PLAY_SELF,
]}
CARDS["OP17-103"] = {"abilities": [your_turn_on_play(when({"require_leader_trait": BM}, LIFE_TOP, debuff_opp(3000))), PLAY_SELF]}
CARDS["OP17-104"] = {"abilities": [your_turn_on_play([rest_don_cost(2), {**LIFE_TOP, "require_leader_trait": BM}], optional=True), PLAY_SELF]}
CARDS["OP17-105"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {**trash_hand_cost(), "require_trigger": True},
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "require_trigger": True}]}]}
CARDS["OP17-106"] = {"abilities": [your_turn_on_play([rest_don_cost(2), LIFE_TOP,
    {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False}], optional=True), PLAY_SELF]}
CARDS["OP17-107"] = {"abilities": [PLAY_SELF]}
CARDS["OP17-108"] = {"keywords": ["blocker"], "abilities": [{"timing": "trigger", "ops": [rest_opp(cost_lte=6)]}]}
CARDS["OP17-109"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [{**trash_hand_cost(), "require_trigger": True}, {"op": "draw", "count": 3}]},
    {"timing": "trigger", "ops": [search(5, BM)]},
]}
CARDS["OP17-110"] = {"abilities": [your_turn_on_play([
    {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": BM, "cost_lte": 6, "from_zone": "hand"},
    {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"}]), PLAY_SELF]}
CARDS["OP17-111"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "reveal_hand", "count": 2, "require_trigger": True, "as_cost": True, "optional": True},
    ko_opp(cost_lte=1), ko_opp(cost_lte=1)]}, PLAY_SELF]}
CARDS["OP17-112"] = {"abilities": [
    {"timing": "your_turn", "ops": [{"op": "set_base_power", "target_kind": "own_character", "all": True, "amount": 8000,
                                     "require_trigger": True, "base_power_eq": 4000, "optional": False}]},
    {"timing": "on_play", "ops": [{"op": "draw", "count": 1}, {"op": "choose_one", "optional": False, "options": [
        {"id": "life", "label": "Add your deck top to the top of your Life", "ops": [LIFE_TOP]},
        {"id": "opp_life", "label": "Add your opponent's top Life card to their hand", "ops": [
            {"op": "life_to_hand", "count": 1, "owner": "opponent", "hand_owner": "life_owner", "position": "top", "optional": True}]},
    ]}]},
]}
CARDS["OP17-113"] = {"abilities": [{"timing": "on_play", "ops": [search(3, BM)]}]}
CARDS["OP17-114"] = {"abilities": [your_turn_on_play([rest_don_cost(2), {"op": "draw", "count": 1}, LIFE_TOP,
    debuff_opp(3000), debuff_opp(3000)], optional=True), PLAY_SELF]}
CARDS["OP17-115"] = {"abilities": [
    {"timing": "on_play", "require_leader_name": "Charlotte Linlin", "ops": [
        {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "leader", "duration": "turn", "optional": False}]},
    {"timing": "counter_event", "ops": [buff_battle(4000, name_contains="Charlotte Linlin")]},
]}
CARDS["OP17-116"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [rest_don_cost(2), {"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_stage"}]},
    {"timing": "counter_event", "require_own_trigger_chars_gte": 2, "ops": [buff_battle(4000)]},
]}
CARDS["OP17-117"] = {"abilities": [
    {"timing": "counter_event", "ops": [buff_battle(3000, name_contains="Charlotte Linlin")]},
    {"timing": "trigger", "ops": [{"op": "choose_one", "chooser": "opponent", "optional": False, "options": [
        {"id": "trash", "label": "Trash 3 cards from your hand", "require_opp_hand_gte": 3, "ops": [
            {"op": "trash_hand", "count": 3, "owner": "opponent", "optional": False}]},
        {"id": "ko", "label": "Let your opponent K.O. up to 1 of your Characters with a cost of 6 or less", "ops": [ko_opp(cost_lte=6)]},
    ]}]},
]}
CARDS["OP17-119"] = {"abilities": [
    *plus_12_cost(),
    {"timing": "opponent_turn", "ops": [{"op": "buff_self", "amount": 3000}]},
    {"timing": "on_play", "ops": [ko_opp(count=5, total_cost_lte=4)]},
]}
CARDS["OP17-118"] = {"abilities": [
    {"timing": "hand_cost", "require_own_chars_all_no_counter": True, "ops": [
        {"op": "hand_counter", "amount": 2000, "card_type": "character", "self_only": True}]},
    {"timing": "on_play", "ops": [
        {"op": "draw", "count": 1},
        {"op": "play_from_hand", "count": 2, "optional": True, "card_type": "character_or_stage", "from_zone": "hand",
         "trait_contains": "Rocks Pirates", "different_names": True, "total_cost_lte": 9, "cost_lte": 9}]}],
    "notes": "Q&A: no Counter with 0 Characters; only the Character area counts; playing just 1 card is allowed."}
