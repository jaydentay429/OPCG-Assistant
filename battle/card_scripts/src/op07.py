"""OP-07 card scripts. Build with: python scripts/build_card_scripts.py op07"""

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *

SET = "OP-07"
CARDS = {}

RA = "Revolutionary Army"
SN = "Supernovas"
FM = "Fish-Man"
SW = "The Seven Warlords of the Sea"
KUJA = "Kuja Pirates"
AL = "Amazon Lily"
FOXY = "Foxy Pirates"
EGG = "Egghead"
CP = "CP"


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


def reduce_opp_cost(amount, **kw):
    return {"op": "reduce_cost", "amount": -abs(amount), "count": 1, "optional": True, "target_kind": "opponent_character",
            "duration": "turn", **kw}


def mill(n=2, **kw):
    return {"op": "trash_deck_top", "count": n, **kw}


def opp_trash_hand(**kw):
    return {"op": "trash_hand", "count": 1, "owner": "opponent", "optional": False, **kw}


def your_turn_on_play_buff(name):
    """[Your Turn] [On Play] Up to 1 of your [name] cards gains +2000 power during this turn."""
    return {"abilities": [{"timing": "on_play", "require_your_turn": True, "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": name,
         "duration": "turn"}]}],
        "notes": "Q&A: only works when played during your turn."}


def vegapunk_trigger():
    return {"timing": "trigger", "require_leader_name": "Vegapunk", "ops": [self_replay_from_trash()]}


def foxy_gain(active=False, **ab):
    return dict({"ops": [gain_don(1, rested=not active)]}, **ab)


DEFICIT0 = {"require_don_field_deficit_gte": 0}

# ---------------------------------------------------------------- leaders
CARDS["OP07-001"] = {"abilities": [{"timing": "activate_main", "once": True, "ops": [
    {"op": "move_given_don", "count": 2, "optional": True}]}],
    "notes": "Q&A: both DON!! go to the same Character; they may come from different cards, never back to the card they left."}
CARDS["OP07-019"] = {"abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    dict(rest_don_cost(1), optional=True),
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character"}]}]}
CARDS["OP07-038"] = {"abilities": [{"timing": "your_turn", "once": True, "on_char_removed_by_own_effect": True, "ops": [
    draw(1, require_hand_lte=5)]}],
    "notes": "Any Character (either side) removed from the field by your effect."}
CARDS["OP07-059"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    don_minus(3),
    {"op": "skip_untap", "target_kind": "leader", "require_rested": True, "optional": False, "require_chars_trait_gte": 3, "require_chars_trait": FOXY},
    {"op": "skip_untap", "count": 1, "optional": True, "target_kind": "opponent_character_rested",
     "require_chars_trait_gte": 3, "require_chars_trait": FOXY}]}],
    "notes": "Q&A: an active Leader is not selected; a rested Character can still be."}
CARDS["OP07-079"] = {"abilities": [{"timing": "when_attacking", "optional": True, "ops": [
    dict(mill(2), as_cost=True, optional=True), reduce_opp_cost(1)]}]}
CARDS["OP07-097"] = {"abilities": [
    *both_turns(ops=[{"op": "cannot_attack", "target_kind": "leader"}]),
    {"timing": "activate_main", "once": True, "optional": True, "ops": [
        dict(rest_don_cost(1), optional=True),
        {"op": "choose_one", "chooser": "self", "options": [
            {"id": "play", "label": "Play up to 1 {Egghead} type card with a cost of 5 or less from your hand", "ops": [
                play_hand(card_type="character_or_stage", trait_contains=EGG, cost_lte=5)]},
            {"id": "life", "label": "Add up to 1 {Egghead} type card with a cost of 5 or less to the top of your Life face-up", "ops": [
                {"op": "hand_to_life", "count": 1, "optional": True, "face": "up", "position": "top", "trait_contains": EGG,
                 "cost_lte": 5}]}]}]},
], "notes": "Q&A: an {Egghead} Event cannot be played by this effect."}

# ---------------------------------------------------------------- red 002-018
CARDS["OP07-002"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "set_base_power", "count": 1, "optional": True, "target_kind": "opponent_character", "amount": 0, "duration": "turn",
     "reset_power_mod": True}]}],
    "notes": "Q&A: later boosts (e.g. Counter +1000) still add; back to normal after this turn."}
CARDS["OP07-003"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), debuff_opp(2000, count=2)]}]}
CARDS["OP07-004"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), search(5, card_type="character", power_lte=2000)]}]}
CARDS["OP07-005"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [debuff_opp(2000)]}]}
CARDS["OP07-006"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "buff", "amount": -5000, "target_kind": "leader", "as_cost": True, "require_leader_active": True, "duration": "turn",
     "optional": True},
    draw(1), trash_own_hand(1)]}]}
CARDS["OP07-007"] = {}
CARDS["OP07-008"] = {"keywords": ["blocker"], "abilities": [{"timing": "trigger", "ops": [self_replay_from_trash()]}]}
CARDS["OP07-009"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "grant_keyword", "keyword": "double_attack", "count": 1, "optional": True, "target_kind": "own_character", "color": "red",
     "cost_eq": 1, "duration": "turn"}]}]}
CARDS["OP07-010"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_opponent_attack", "once": True, "optional": True, "ops": [
    trash_hand_cost(), buff_battle(2000)]}]}
CARDS["OP07-011"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [ko_opp(power_lte=2000)]}]}
CARDS["OP07-012"] = {"abilities": [{"timing": "on_play", "ops": [debuff_opp(1000)]}]}
CARDS["OP07-013"] = {"abilities": [{"timing": "on_play", "require_leader_name": "Portgas.D.Ace", "ops": [
    search(5, name_contains="Portgas.D.Ace", or_event=True, color="red")]}]}
CARDS["OP07-014"] = your_turn_on_play_buff("Portgas.D.Ace")
CARDS["OP07-015"] = {"keywords": ["rush"], "abilities": [{"timing": "on_play", "ops": [
    {"op": "attach_don", "count": 2, "optional": True, "from_rested": True, "target_kind": "own_leader_or_character"}]}]}
CARDS["OP07-016"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": RA, "duration": "turn"},
        debuff_opp(1000)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP07-017"] = {"abilities": [
    {"timing": "on_play", "ops": [ko_opp(power_lte=3000), ko_opp(target_kind="opponent_stage", cost_lte=1)]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
], "notes": "Q&A: the Character can be K.O.'d even if there is no Stage."}
CARDS["OP07-018"] = {"abilities": [
    {"timing": t, "ops": [{"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": RA,
                           "duration": "until_own_next_turn_end"}]}
    for t in ("counter_event", "trigger")]}

# ---------------------------------------------------------------- green 020-037
CARDS["OP07-020"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_ko", "require_leader_trait": FM, "ops": [
    play_hand(trait_contains=f"{FM}|Merfolk", cost_lte=3)]}]}
CARDS["OP07-021"] = {"keywords": ["blocker"], "abilities": [{"timing": "end_of_your_turn", "ops": [
    {"op": "active_don", "count": 1, "optional": True}]}]}
CARDS["OP07-022"] = {"abilities": [{"timing": "on_play", "ops": [search(5, "Land of Wano", color="green", exclude_name="Otama")]}]}
CARDS["OP07-023"] = {"keywords": ["blocker"], "abilities": both_turns(require_don_rested_gte=6, ops=[{"op": "buff_self", "amount": 1000}])}
CARDS["OP07-024"] = {"abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
    rest_self_cost(),
    {"op": "grant_keyword", "keyword": "blocker", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": FM,
     "cost_lte": 5, "duration": "turn"}]}],
    "notes": "Q&A: the granted [Blocker] can be used against that attack."}
CARDS["OP07-025"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(name_contains="Caribou", cost_lte=4, as_rested=True)]}]}
CARDS["OP07-026"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "skip_untap", "count": 1, "optional": True, "target_kind": "opponent_character_or_don_rested"}]}],
    "notes": "Q&A: only a rested DON!! in the cost area (not given DON!!)."}
CARDS["OP07-027"] = {}
CARDS["OP07-028"] = {}
CARDS["OP07-029"] = {"abilities": [
    *both_turns(require_leader_trait=SN, ops=[kw_self("blocker")]),
    *both_turns(once=True, ops=[{"op": "replace_leave", "trigger": "opp_effect", "target": "self", "cost": "rest_other_character",
                                 "rest_owner": "opponent", "optional": True}]),
], "notes": "Q&A: needs an active opponent's Character that can be rested."}
CARDS["OP07-030"] = {"abilities": both_turns(require_own_name_gte=1, require_own_name_contains="Camie", ops=[kw_self("blocker")])}
CARDS["OP07-031"] = {"keywords": ["blocker"], "abilities": [{"timing": "your_turn", "once": True, "trigger_on": "char_rested_by_own_effect",
                                                              "ops": [draw(1), trash_own_hand(1)]}],
                     "notes": "Q&A: resting your own Character to pay a cost counts."}
CARDS["OP07-032"] = {"keywords": ["rush_character"], "abilities": [{"timing": "on_play", "require_leader_trait": f"{FM}|Merfolk", "ops": [
    rest_opp_char(cost_lte=6)]}]}
CARDS["OP07-033"] = {"abilities": both_turns(require_chars_gte=3, ops=[
    {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "cost_lte": 3, "exclude_name": "Monkey.D.Luffy", "optional": False}]),
    "notes": "Protects against the opponent's effects only."}
CARDS["OP07-034"] = {"abilities": [{"timing": "when_attacking", "require_chars_gte": 3, "ops": [
    {"op": "buff_self", "amount": 2000, "duration": "turn"}]}]}
CARDS["OP07-035"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000), buff_battle(1000, same_target_as_prior=True, optional=False, require_chars_gte=3)]},
    {"timing": "trigger", "ops": [ko_opp(target_kind="opponent_character_rested", cost_lte=4)]},
]}
CARDS["OP07-036"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"},
        {"op": "rest_character", "count": 1, "optional": True, "target_kind": "own_character", "cost_gte": 3, "as_cost": True},
        rest_opp_char(cost_lte=5)]},
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}
CARDS["OP07-037"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, SN, exclude_name="More Pizza!!")]},
    {"timing": "trigger", "ops": [draw(1)]},
]}

# ---------------------------------------------------------------- blue 039-058
CARDS["OP07-039"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "ops": [
    {"op": "look_deck", "count": 3, "position": "top_or_bottom"}]}]}
CARDS["OP07-040"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    dict(rest_don_cost(1), optional=True),
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 2}]}]}
CARDS["OP07-041"] = {"abilities": [{"timing": "on_play", "ops": [search(5, f"{AL}|{KUJA}", exclude_name="Gloriosa (Grandma Nyon)")]}]}
CARDS["OP07-042"] = {"abilities": both_turns(once=True, require_leader_trait=SW, ops=[
    {"op": "replace_leave", "trigger": "opp_effect", "target": "self", "cost": "return_own_to_bottom", "exclude_name": "Gecko Moria",
     "optional": True}]),
    "notes": "Q&A: with no other Character, it cannot be replaced."}
CARDS["OP07-043"] = your_turn_on_play_buff("Boa Hancock")
CARDS["OP07-044"] = {"abilities": [{"timing": "on_play", "ops": [draw(1)]}]}
CARDS["OP07-045"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(trait_contains=SW, cost_lte=4, exclude_name="Jinbe")]}]}
CARDS["OP07-046"] = {"abilities": [{"timing": "on_play", "ops": [search(5, SW)]}]}
CARDS["OP07-047"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "return_to_hand", "target_kind": "self", "as_cost": True, "optional": True},
    {"op": "opponent_hand_to_bottom", "count": 1, "optional": False, "require_opp_hand_gte": 6}]}]}
CARDS["OP07-048"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    dict(rest_don_cost(2), optional=True),
    search(1, SW, card_type="character", cost_lte=4, destination="play", as_rested=True)]}],
    "notes": "Reveal the top card; a matching Character may be played rested, otherwise it goes to the bottom."}
CARDS["OP07-049"] = {"abilities": [{"timing": "on_play", "ops": [play_hand(name_contains="Edward Weevil", cost_lte=4, as_rested=True)]}]}
CARDS["OP07-050"] = {"abilities": [{"timing": "on_play", "require_chars_trait_gte": 2, "require_chars_trait": f"{AL}|{KUJA}", "ops": [
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 3}]}]}
CARDS["OP07-051"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "exclude_name": "Monkey.D.Luffy",
     "duration": "until_opp_turn_end"},
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 1}]}]}
CARDS["OP07-052"] = {"abilities": [{"timing": "on_play", "require_chars_trait_gte": 2, "require_chars_trait": f"{AL}|{KUJA}", "ops": [
    {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 2}]}]}
CARDS["OP07-053"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [
    draw(2), {"op": "hand_to_deck", "count": 2, "position": "top_or_bottom", "optional": False}]}]}
CARDS["OP07-054"] = {"keywords": ["blocker"], "abilities": [{"timing": "on_play", "ops": [draw(1)]}]}
CARDS["OP07-055"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(4000), {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character"}]},
    {"timing": "trigger", "optional": True, "ops": [
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character", "as_cost": True},
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5}]},
]}
CARDS["OP07-056"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character", "cost_gte": 2, "as_cost": True},
        buff_battle(4000)]},
    {"timing": "trigger", "ops": [draw(2), {"op": "hand_to_deck", "count": 2, "position": "bottom", "optional": False}]},
]}
CARDS["OP07-057"] = {"abilities": [
    {"timing": "on_play", "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": SW,
         "duration": "turn"},
        {"op": "deny_blocker", "duration": "turn", "when_buffed_card_attacks": True, "optional": False}]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP07-058"] = {"abilities": [{"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
    trash_hand_cost(),
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": f"{AL}|{KUJA}",
     "require_leader_trait": KUJA}]}]}

# ---------------------------------------------------------------- purple 060-078
CARDS["OP07-060"] = {"abilities": [{"timing": "activate_main", "once": True, "require_leader_trait": FOXY,
                                    "require_no_other_name": "Itomimizu", "ops": [gain_don(1, rested=True)]}]}
CARDS["OP07-061"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), draw(1, require_leader_trait="The Vinsmoke Family")]}]}
CARDS["OP07-062"] = {"abilities": [{"timing": "on_play", **DEFICIT0, "ops": [
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": "The Vinsmoke Family",
     "cost_eq": 1}]}]}
CARDS["OP07-063"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1),
    {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6, "duration": "until_opp_turn_end",
     "require_leader_trait": FOXY}]}]}
CARDS["OP07-064"] = {"keywords": ["blocker"], "abilities": [
    {"timing": "hand_cost", "require_don_field_deficit_gte": 2, "ops": [{"op": "hand_cost_reduce", "amount": -3}]}]}
CARDS["OP07-065"] = {"abilities": [foxy_gain(active=True, timing="on_play", require_leader_trait=FOXY, **DEFICIT0)]}
CARDS["OP07-066"] = {"keywords": ["blocker"], "abilities": [foxy_gain(timing="on_play", **DEFICIT0)]}
CARDS["OP07-067"] = {}
CARDS["OP07-068"] = {"abilities": [foxy_gain(timing="when_attacking", require_don_attached_gte=1, **DEFICIT0)]}
CARDS["OP07-069"] = {"abilities": both_turns(**DEFICIT0, ops=[
    {"op": "cannot_be_ko", "all": True, "target_kind": "own_character", "trait_any": [FOXY], "exclude_name": "Pickles",
     "optional": False}]),
    "notes": "Protects against the opponent's effects only."}
CARDS["OP07-070"] = {"abilities": [{"timing": "on_play", **DEFICIT0, "ops": [
    play_hand(card_type="character_or_stage", trait_contains=FOXY, cost_lte=4)]}]}
CARDS["OP07-071"] = {"abilities": [
    {"timing": "opponent_turn", "require_leader_trait": FOXY, "ops": [
        {"op": "buff", "amount": -1000, "all": True, "target_kind": "opponent_character", "optional": False}]},
    foxy_gain(timing="activate_main", once=True),
]}
CARDS["OP07-072"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    don_minus(1), search(5, FOXY), play_hand(color="purple", power_lte=4000)]}]}
CARDS["OP07-073"] = {"abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
    don_minus(3), {"op": "set_character_active", "target_kind": "self", "optional": False, "require_opp_chars_count_gte": 3}]}]}
CARDS["OP07-074"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    trash_self_cost(), dict(gain_don(1, rested=True), require_leader_trait=FOXY)]}]}
CARDS["OP07-075"] = {"abilities": [{"timing": "counter_event", "optional": True, "ops": [
    don_minus(1), debuff_opp(2000, tk="opponent_leader"), debuff_opp(2000)]}]}
CARDS["OP07-076"] = {"abilities": [
    {"timing": "counter_event", "optional": True, "ops": [don_minus(1), buff_battle(2000), rest_opp_char()]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}
CARDS["OP07-077"] = {"abilities": [
    {"timing": "on_play", "require_leader_trait": "Animal Kingdom Pirates|Big Mom Pirates", "ops": [
        search(5, "Animal Kingdom Pirates|Big Mom Pirates")]},
    {"timing": "trigger", "ops": [{"op": "activate_timing", "timing": "on_play"}]},
]}
CARDS["OP07-078"] = {"abilities": [
    {"timing": "on_play", **DEFICIT0, "ops": [
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Foxy"}]},
    {"timing": "trigger", "ops": [gain_don(1)]},
]}

# ---------------------------------------------------------------- black 080-096, 118
CARDS["OP07-080"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "trait_contains": CP, "as_cost": True}, reduce_opp_cost(3)]}]}
CARDS["OP07-081"] = {"abilities": [{"timing": "your_turn", "require_don_attached_gte": 1, "ops": [
    {"op": "static_reduce_opp_cost", "amount": -1}]}]}
CARDS["OP07-082"] = {"abilities": [{"timing": "on_play", "ops": [mill(2), reduce_opp_cost(1)]}]}
CARDS["OP07-083"] = {"abilities": [{"timing": "activate_main", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 4, "owner": "self", "card_type": "any", "trait_contains": "Thriller Bark Pirates", "as_cost": True},
    kw_self("banish", "turn"), {"op": "buff_self", "amount": 1000, "duration": "turn"}]}]}
CARDS["OP07-084"] = {"keywords": ["blocker"]}
CARDS["OP07-085"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash", "target_kind": "own_character", "as_cost": True, "optional": True}, ko_opp()]}],
    "notes": "Q&A: this Character itself may be trashed for the cost."}
CARDS["OP07-086"] = {"abilities": [{"timing": "on_play", "ops": [mill(2), reduce_opp_cost(2)]}]}
CARDS["OP07-087"] = {"abilities": [{"timing": "your_turn", "require_opp_char_cost_eq": 0, "ops": [{"op": "buff_self", "amount": 3000}]}]}
CARDS["OP07-088"] = your_turn_on_play_buff("Rob Lucci")
CARDS["OP07-089"] = {}
CARDS["OP07-090"] = {"abilities": [{"timing": "on_play", "ops": [opp_trash_hand(), draw(1, owner="opponent")]}],
                     "notes": "Revealing the hand has no game effect here; Q&A: the drawn card is not revealed."}
CARDS["OP07-091"] = {"abilities": [{"timing": "when_attacking", "ops": [
    {"op": "trash", "optional": True, "target_kind": "opponent_character", "cost_lte": 2},
    {"op": "trash_to_bottom", "any_number": True, "owner": "self", "card_type": "character", "cost_gte": 4,
     "buff_self_per_n": 3, "buff_self_amount": 1000}]}]}
CARDS["OP07-092"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 2, "owner": "self", "card_type": "any", "trait_contains": CP, "as_cost": True}, ko_opp(cost_lte=1)]}]}
CARDS["OP07-093"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_to_bottom", "count": 3, "owner": "self", "card_type": "any", "as_cost": True},
    opp_trash_hand(),
    {"op": "trash_to_bottom", "count": 1, "owner": "opponent", "card_type": "any", "pick": True, "optional": True}]}],
    "notes": "Q&A: you choose the card from the opponent's trash."}
CARDS["OP07-094"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(2000),
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": CP, "require_trash_gte": 10}]},
    {"timing": "trigger", "ops": [{"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "own_character"}]},
]}
CARDS["OP07-095"] = {"abilities": [
    {"timing": "counter_event", "ops": [
        buff_battle(4000), buff_battle(2000, same_target_as_prior=True, optional=False, require_trash_gte=10)]},
    {"timing": "trigger", "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
]}
CARDS["OP07-096"] = {"abilities": [
    {"timing": "on_play", "ops": [draw(1), reduce_opp_cost(3, require_trash_gte=10)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=3)]},
]}
CARDS["OP07-118"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    trash_hand_cost(), ko_opp(cost_lte=5), ko_opp(cost_lte=3, exclude_prior_target=True)]}]}

# ---------------------------------------------------------------- yellow 098-117, 119
CARDS["OP07-098"] = {"abilities": [
    *both_turns(require_life_less_than_opponent=True, ops=[
        {"op": "cannot_be_ko", "target_kind": "self", "battle_only": True, "optional": False}]),
    vegapunk_trigger(),
]}
CARDS["OP07-099"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": EGG,
     "duration": "until_own_next_turn_end"}]}]}
CARDS["OP07-100"] = {"abilities": [
    {"timing": "on_play", "require_life_lte": 2, "ops": [draw(2), trash_own_hand(2)]},
    vegapunk_trigger(),
]}
CARDS["OP07-101"] = {"keywords": ["blocker"], "abilities": [vegapunk_trigger()]}
CARDS["OP07-102"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4}, {"op": "trigger_card_to_hand"}]}]}
CARDS["OP07-103"] = {"abilities": [{"timing": "trigger", "ops": [
    {"op": "grant_keyword", "keyword": "blocker", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": EGG,
     "duration": "turn"},
    {"op": "trigger_card_to_hand"}]}]}
CARDS["OP07-104"] = {"abilities": [{"timing": "trigger", "require_leader_trait": EGG, "ops": [draw(2)]}]}
CARDS["OP07-105"] = {"abilities": [
    {"timing": "on_ko", "require_life_lte": 2, "ops": [play_trash(trait_contains=EGG, cost_lte=4, as_rested=True)]},
    vegapunk_trigger(),
]}
CARDS["OP07-106"] = {"abilities": [{"timing": "when_attacking", "require_don_attached_gte": 1, "require_life_lte": 1, "ops": [
    ko_opp(cost_lte=3)]}]}
CARDS["OP07-107"] = {"abilities": [{"timing": "trigger", "ops": [draw(1), self_replay_from_trash(require_life_lte=1)]}],
                     "notes": "Q&A: with 2 or more Life, draw 1 and this card is trashed."}
CARDS["OP07-108"] = {}
CARDS["OP07-109"] = {"abilities": [
    {"timing": "activate_main", "optional": True, "ops": [trash_self_cost(), ko_opp(cost_lte=4, require_life_lte=2), draw(1)]},
    {"timing": "trigger", "ops": [ko_opp(cost_lte=4)]},
], "notes": "The Life condition is read as covering only the K.O.; the draw always happens."}
CARDS["OP07-110"] = {"abilities": [
    {"timing": "on_play", "optional": True, "ops": [
        {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True}, ko_opp(cost_lte=2)]},
    vegapunk_trigger(),
]}
CARDS["OP07-111"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, EGG, exclude_name="Lilith")]},
    vegapunk_trigger(),
]}
CARDS["OP07-112"] = {"abilities": [{"timing": "when_attacking", "once": True, "optional": True, "ops": [
    {"op": "life_to_hand", "count": 1, "position": "top_or_bottom", "as_cost": True, "owner": "self", "optional": True},
    rest_opp_char(cost_lte=4),
    {"op": "add_life", "count": 1, "optional": True, "position": "top", "require_life_lte": 1}]}]}
CARDS["OP07-113"] = {"abilities": [{"timing": "trigger", "require_leader_trait": EGG, "ops": [
    {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character"}]}]}
CARDS["OP07-114"] = {"abilities": [
    {"timing": "on_play", "ops": [search(5, EGG, exclude_name="He Possesses the World's Most Brilliant Mind")]},
    {"timing": "trigger", "ops": [draw(1)]},
]}
CARDS["OP07-115"] = {"abilities": [
    {"timing": "counter_event", "require_life_lte": 2, "ops": [buff_battle(3000)]},
    {"timing": "trigger", "ops": [play_trash(trait_contains=EGG, cost_lte=5)]},
]}
CARDS["OP07-116"] = {"abilities": [
    *({"timing": t, "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"},
        rest_opp_char(cost_lte=4, require_opp_life_lte=2)]} for t in ("on_play", "counter_event")),
    {"timing": "trigger", "ops": [rest_opp_char(cost_lte=4)]},
]}
CARDS["OP07-117"] = {"abilities": [
    {"timing": "end_of_your_turn", "require_life_lte": 3, "ops": [
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": EGG, "cost_lte": 5}]},
    {"timing": "trigger", "ops": [self_replay_from_trash(from_zone="hand", card_type="stage")]},
]}
CARDS["OP07-119"] = {"abilities": [{"timing": "on_play", "ops": [
    {"op": "add_life", "count": 1, "optional": True, "position": "top"},
    dict(kw_self("rush", "turn"), require_life_lte=2)]}],
    "notes": "Q&A: with 2 or less Life it gains [Rush] even if no Life was added."}
