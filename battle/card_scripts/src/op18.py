SET = "OP-18"
AA = ["Animal", "Alabasta"]


def both_turns(**ab):
    return [dict(ab, timing="your_turn"), dict(ab, timing="opponent_turn")]


CARDS = {}

# ---------------------------------------------------------------- red 001-020
CARDS["OP18-001"] = {  # Karoo (Leader)
    "abilities": [
        *both_turns(ops=[
            {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "all": True, "trait_all": AA, "duration": "permanent"},
            {"op": "buff", "amount": 1000, "target_kind": "own_character", "all": True, "trait_all": AA, "duration": "permanent"},
        ]),
        *both_turns(once=True, on_own_char_ko=True, on_own_trait_ko="Alabasta", ops=[{"op": "draw", "count": 1}]),
    ],
}
CARDS["OP18-002"] = {  # Igaram
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "trait_contains": "Alabasta"},
        {"op": "draw", "count": 2},
    ]}],
}
CARDS["OP18-004"] = {  # Karoo
    "abilities": [
        {"timing": "your_turn", "require_source_power_gte": 5000, "ops": [{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]},
        {"timing": "your_turn", "require_source_power_gte": 6000, "ops": [{"op": "grant_keyword", "keyword": "banish", "target_kind": "self", "duration": "permanent"}]},
        {"timing": "your_turn", "require_source_power_gte": 7000, "ops": [{"op": "grant_keyword", "keyword": "blockerless", "target_kind": "self", "duration": "permanent"}]},
    ],
    "notes": "Rush/Banish/Unblockable only matter on your own turn, so the gates are checked on your turn.",
}
CARDS["OP18-006"] = {  # Koza
    "abilities": both_turns(require_own_name_on_field="Nefeltari Vivi", ops=[
        {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"},
        {"op": "buff_self", "amount": 1000},
    ]),
}
CARDS["OP18-007"] = {  # Smoker
    "abilities": both_turns(require_leader_trait="Navy", ops=[
        {"op": "grant_keyword", "keyword": "banish", "target_kind": "self", "duration": "permanent"},
        {"op": "buff_self", "amount": 1000},
    ]),
}
CARDS["OP18-008"] = {  # Chaka
    "abilities": [
        {"timing": "your_turn", "require_leader_trait": "Alabasta", "ops": [{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]},
        {"timing": "on_play", "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "card_type": "character", "power_lte": 5000},
            {"op": "draw", "count": 2},
            {"op": "grant_keyword", "keyword": "banish", "target_kind": "self", "duration": "turn"},
        ]},
    ],
}
CARDS["OP18-010"] = {  # Tony Tony.Chopper
    "abilities": [{"timing": "on_ko", "ops": [
        {"op": "add_from_trash", "card_type": "character", "power_lte": 4000, "count": 1, "optional": True, "destination": "hand"},
    ]}],
}
CARDS["OP18-011"] = {  # Nefeltari Vivi
    "abilities": [
        {"timing": "your_turn", "ops": [{"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_all": AA, "duration": "permanent"}]},
        {"timing": "opponent_turn", "ops": [
            {"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_all": AA, "duration": "permanent"},
            {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"},
            {"op": "buff_self", "amount": 6000},
        ]},
    ],
}
CARDS["OP18-012"] = {  # Pincers
    "abilities": [{"timing": "when_attacking", "ops": [
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "trait_all": AA, "duration": "turn"},
    ]}],
}
CARDS["OP18-013"] = {  # Pell
    "abilities": [
        {"timing": "your_turn", "require_leader_trait": "Alabasta", "ops": [{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]},
        {"timing": "on_play", "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "card_type": "character", "power_lte": 5000},
            {"op": "draw", "count": 2},
            {"op": "trash", "optional": True, "target_kind": "opponent_character", "base_power_lte": 3000},
        ]},
    ],
}
CARDS["OP18-014"] = {  # Portgas.D.Ace
    "abilities": [{"timing": "when_attacking", "ops": [
        {"op": "grant_keyword", "keyword": "rush", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": "Alabasta", "duration": "turn"},
    ]}],
}
CARDS["OP18-016"] = {  # Monkey.D.Luffy
    "keywords": ["banish"],
    "abilities": [{"timing": "on_ko", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": "Alabasta", "power_lte": 6000, "from_zone": "hand"},
    ]}],
}
CARDS["OP18-018"] = {  # Let's Go, Karoo!!
    "abilities": [
        {"timing": "on_play", "ops": [{"op": "buff", "amount": 1000, "all": True, "target_kind": "own_character", "trait_contains": "Alabasta", "duration": "turn"}]},
        {"timing": "trigger", "ops": [{"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "turn"}]},
    ],
}
CARDS["OP18-009"] = {  # Super Spot-Billed Duck Troops
    "keywords": ["rush"],
    "abilities": [{"timing": "activate_main", "ops": [
        {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Karoo", "from_zone": "hand", "require_don_field_gte": 9},
    ]}],
}
CARDS["OP18-015"] = {  # Eyelashes
    "abilities": [{"timing": "on_opponent_attack", "optional": True, "ops": [
        {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "buff", "amount": -3000, "count": 1, "optional": True, "target_kind": "opponent_leader_or_character", "duration": "turn", "require_leader_trait": "Alabasta"},
    ]}],
}
CARDS["OP18-019"] = {  # Quack!!!
    "abilities": [
        {"timing": "on_play", "require_no_own_char_base_power_gte": 7000, "ops": [
            {"op": "buff", "amount": -3000, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn"},
        ]},
        {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle"}]},
    ],
}
CARDS["OP18-020"] = {  # Stop Fighting!!!
    "abilities": [{"timing": "counter_event", "ops": [
        {"op": "life_to_hand", "all": True, "as_cost": True, "optional": True},
        {"op": "buff", "amount": -5000, "all": True, "target_kind": "opponent_leader_or_character", "duration": "turn", "require_leader_name": "Nefeltari Vivi"},
    ]}],
}

# ---------------------------------------------------------------- green 021-040
CARDS["OP18-021"] = {  # Franky (Leader)
    "abilities": [
        {"timing": "hand_cost", "ops": [{"op": "hand_counter", "amount": 3000, "card_type": "stage", "all": True}]},
        {"timing": "activate_main", "once": True, "ops": [
            {"op": "return_don", "count": 1, "owner": "self", "as_cost": True},
            {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "stage", "cost_lte": 5, "from_zone": "hand"},
        ]},
    ],
}
CARDS["OP18-022"] = {  # Monkey.D.Luffy (Leader)
    "abilities": [{"timing": "when_attacking", "once": True, "optional": True, "require_don_attached_gte": 3, "ops": [
        {"op": "set_character_active", "target_kind": "leader", "optional": False},
        {"op": "skip_untap", "target_kind": "own_leader", "owner": "self", "optional": False},
    ]}],
}
CARDS["OP18-023"] = {  # Gaimon
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "grant_keyword", "keyword": "banish", "count": 1, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": "East Blue", "duration": "turn"},
    ]}],
}
CARDS["OP18-024"] = {  # Kokoro
    "keywords": ["blocker"],
    "abilities": [{"timing": "end_of_your_turn", "ops": [
        {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "set_character_active", "target_kind": "leader", "optional": False},
    ]}],
}
CARDS["OP18-025"] = {  # Gonbe
    "abilities": [{"timing": "end_of_your_turn", "while_rested": True, "ops": [
        {"op": "set_character_active", "target_kind": "leader", "optional": False},
    ]}],
}
CARDS["OP18-028"] = {  # Chimney
    "abilities": [{"timing": "activate_main", "ops": [
        {"op": "rest_character", "target_kind": "own_character", "count": 1, "as_cost": True, "optional": True, "name_contains": "Gonbe", "exclude_self": True},
        {"op": "rest_character", "target_kind": "self", "as_cost": True},
        {"op": "set_character_active", "target_kind": "leader", "optional": False, "require_leader_name": "Monkey.D.Luffy"},
    ]}],
    "notes": "Both rests are the cost; if [Gonbe] cannot be rested the effect does not happen.",
}
CARDS["OP18-029"] = {  # Tony Tony.Chopper
    "keywords": ["rush"],
    "abilities": [{"timing": "when_attacking", "once": True, "ops": [
        {"op": "attach_don", "count": 3, "from_rested": True, "optional": True, "target_kind": "leader"},
        {"op": "set_character_active", "target_kind": "self", "optional": False},
        {"op": "skip_untap", "target_kind": "self", "optional": False},
    ]}],
}
CARDS["OP18-030"] = {  # Nami
    "abilities": [{"timing": "opponent_turn", "while_rested": True, "ops": [{"op": "buff_self", "amount": -2000}]}],
}
CARDS["OP18-032"] = {  # Buggy
    "abilities": [
        {"timing": t, "ops": [{"op": "skip_untap", "target_kind": "opponent_character_rested", "power_lte": 8000, "count": 1, "optional": True}]}
        for t in ("on_play", "on_ko")
    ],
}
CARDS["OP18-033"] = {  # Banban
    "keywords": ["blocker"],
    "abilities": [{"timing": "end_of_your_turn", "ops": [
        {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "set_character_active", "target_kind": "own_character", "count": 1, "optional": True},
    ]}],
}
CARDS["OP18-034"] = {  # Franky
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character_or_stage", "cost_lte": 5, "trait_any": ["The Franky Family", "Straw Hat Crew"], "from_zone": "hand"},
        {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6, "require_own_stage_cost_gte": 5},
    ]}],
}
CARDS["OP18-036"] = {  # Monkey.D.Luffy
    "abilities": [{"timing": "end_of_your_turn", "ops": [
        {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True},
        {"op": "draw", "count": 1},
        {"op": "set_character_active", "target_kind": "leader", "optional": False},
    ]}],
}
CARDS["OP18-038"] = {  # Shoot Down That Flag.
    "abilities": [
        {"timing": "on_play", "ops": [{"op": "search_deck", "top_n": 5, "max_add": 1, "name_or_trait": True, "name_contains": "Sogeking", "trait_contains": "Straw Hat Crew", "order_bottom": True, "destination": "hand", "reveal_adds": True}]},
        {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]},
    ],
}
CARDS["OP18-039"] = {  # Gum-Gum Giant Axe
    "abilities": [{"timing": "counter_event", "ops": [
        {"op": "buff", "amount": 2000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "name_contains": "Monkey.D.Luffy", "duration": "battle"},
        {"op": "draw", "count": 1, "require_leader_active": True},
    ]}],
}
CARDS["OP18-040"] = {  # Diable Jambe Flambe Shot
    "abilities": [
        {"timing": "on_play", "ops": [{"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_character_rested", "cost_lte": 7}]},
        {"timing": "trigger", "ops": [{"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 7}]},
    ],
}
CARDS["OP18-005"] = {  # Kung Fu Jugon
    "abilities": [{"timing": "your_turn", "ops": [{"op": "buff_self", "amount": 1000, "per_own_name": "Kung Fu Jugon"}]}],
    "notes": "Counts your Characters named [Kung Fu Jugon], this one included.",
}

# ---------------------------------------------------------------- blue 041-059
BW = "Baroque Works"


def don_x1_plus_1000():
    return both_turns(require_don_attached_gte=1, ops=[{"op": "buff_self", "amount": 1000}])


CARDS["OP18-041"] = {  # Ms. All Sunday (Leader)
    "abilities": both_turns(on_own_char_ko=True, on_own_trait_ko=BW, require_victim_base_power_gte=3000, ops=[
        {"op": "draw", "count": 1},
        {"op": "trash_hand", "count": 1, "optional": False, "owner": "opponent"},
    ]),
}
CARDS["OP18-042"] = {  # Hack
    "abilities": [
        {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]},
        {"timing": "activate_main", "once": True, "ops": [
            {"op": "attach_don", "count": 1, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character", "trait_contains": "Dressrosa"},
        ]},
    ],
}
CARDS["OP18-044"] = {  # Mr.Beans & Miss.Katherina
    "abilities": [*don_x1_plus_1000(), {"timing": "on_play", "ops": [
        {"op": "draw", "count": 1}, {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"},
    ]}],
}
CARDS["OP18-045"] = {  # Mr.Prince
    "also_named": ["Sanji"],
    "abilities": both_turns(ops=[{"op": "buff_self", "amount": 1000, "per_trash_events": 5}]),
}
CARDS["OP18-046"] = {  # Mr.0 & Ms. All Sunday
    "abilities": [
        {"timing": "on_play", "ops": [
            {"op": "draw", "count": 2},
            {"op": "attach_don", "all": True, "optional": True, "from_rested": True, "count": 2, "max_per_target": 2, "target_kind": "own_leader_or_character"},
        ]},
        {"timing": "on_opponent_attack", "optional": True, "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
            {"op": "set_base_power", "target_kind": "leader", "amount": 7000, "optional": False, "duration": "turn", "require_leader_trait": BW},
        ]},
    ],
}
CARDS["OP18-047"] = {  # Mr.1(Daz.Bonez)
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "grant_keyword", "keyword": "blockerless", "target_kind": "leader", "duration": "turn", "require_leader_trait": "Cross Guild|Baroque Works"},
    ]}],
}
CARDS["OP18-048"] = {  # Mr.1 & Miss Doublefinger
    "keywords": ["rush"],
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": BW, "cost_lte": 5, "from_zone": "hand"},
    ]}],
}
CARDS["OP18-049"] = {  # Mr.2.Bon.Kurei(Bentham)
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "search_deck", "top_n": 5, "max_add": 1, "trait_contains": BW, "order_bottom": True, "destination": "hand", "reveal_adds": True},
        {"op": "attach_don", "count": 1, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character"},
    ]}],
}
CARDS["OP18-050"] = {  # Mr.3 & Miss.Goldenweek
    "keywords": ["blocker"],
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 7, "duration": "until_opp_turn_end", "require_leader_trait": BW},
    ]}],
}
CARDS["OP18-051"] = {  # Mr.4 & Miss.MerryChristmas
    "abilities": [*don_x1_plus_1000(), {"timing": "on_play", "optional": True, "ops": [
        {"op": "rest_don", "count": 5, "as_cost": True, "optional": True, "owner": "self"},
        {"op": "owner_orders_bottom", "start": True},
        {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 6},
        {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 5},
        {"op": "owner_orders_bottom"},
    ]}],
}
CARDS["OP18-052"] = {  # Mr.5 & Miss.Valentine
    "abilities": [*don_x1_plus_1000(), {"timing": "on_play", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "trait_contains": BW, "cost_lte": 3, "from_zone": "hand"},
    ]}],
}
CARDS["OP18-055"] = {  # Mr.9 & Ms. Wednesday
    "abilities": [*don_x1_plus_1000(), {"timing": "on_play", "ops": [
        {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 2},
    ]}],
}
CARDS["OP18-056"] = {  # Mr.13 & Ms.Friday
    "abilities": [*don_x1_plus_1000(), {"timing": "on_play", "optional": True, "ops": [
        {"op": "return_to_bottom", "count": 1, "optional": True, "as_cost": True, "exclude_self": True, "target_kind": "own_character", "trait_contains": BW},
        {"op": "trash_hand", "count": 1, "optional": False, "owner": "opponent"},
    ]}],
}
CARDS["OP18-057"] = {  # Atomic Dicer
    "abilities": [
        {"timing": "on_play", "optional": True, "ops": [
            {"op": "rest_don", "count": 3, "as_cost": True, "optional": True, "owner": "self"},
            {"op": "return_to_hand", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 5},
        ]},
        {"timing": "counter_event", "ops": [{"op": "buff", "amount": 3000, "target_kind": "leader", "duration": "battle"}]},
    ],
}
CARDS["OP18-058"] = {  # This Kingdom is Doomed.
    "abilities": [
        {"timing": t, "optional": True, "ops": [
            {"op": "return_to_hand", "count": 1, "as_cost": True, "optional": True, "target_kind": "own_character"},
            {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": 4},
        ]} for t in ("on_play", "trigger")
    ],
    "notes": "[Trigger] Activate this card's [Main] effect: same ops as [Main].",
}
CARDS["OP18-059"] = {  # I Pray For Your Success.
    "abilities": [
        {"timing": "on_play", "optional": True, "ops": [
            {"op": "rest_don", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
            {"op": "trash_hand", "count": 1, "as_cost": True, "owner": "self", "trait_contains": BW},
            {"op": "draw", "count": 2},
        ]},
        {"timing": "counter_event", "optional": True, "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
            {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "battle"},
        ]},
    ],
}

# ---------------------------------------------------------------- purple 060-078
SHC = "Straw Hat Crew"


def stage_draw_and_don():
    return {"timing": "on_play", "ops": [{"op": "draw", "count": 1}, {"op": "gain_don", "count": 1, "as_rested": True, "optional": True}]}


def own_stage_ko_cost():
    return {"op": "ko", "count": 1, "optional": True, "as_cost": True, "target_kind": "own_stage", "cost_lte": 5}


CARDS["OP18-060"] = {  # Saint Gunko (Leader)
    "abilities": [
        *both_turns(once=True, on_own_play_character=True, require_played_from_trash=True, ops=[
            {"op": "draw", "count": 2}, {"op": "trash_hand", "count": 1, "optional": False, "owner": "self"},
        ]),
        {"timing": "activate_main", "once": True, "optional": True, "ops": [
            {"op": "trash_hand", "count": 1, "optional": True, "as_cost": True, "owner": "self"},
            {"op": "gain_don", "count": 1, "optional": True, "require_own_char_base_power_gte": 8000},
        ]},
    ],
    "notes": "The 8000 check is after the cost: you can pay it and get nothing, as printed.",
}
CARDS["OP18-061"] = {  # Iceburg
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "search_deck", "top_n": 5, "max_add": 2, "card_type": "stage", "type_or_trait": True, "trait_contains": "Water Seven", "order_bottom": True, "destination": "hand", "reveal_adds": True},
    ]}],
}
CARDS["OP18-063"] = {  # Kiwi & Mozu
    "abilities": [{"timing": "on_play", "optional": True, "ops": [own_stage_ko_cost(), {"op": "gain_don", "count": 1, "as_rested": True}]}],
}
CARDS["OP18-064"] = {  # Saint Killingham
    "abilities": [
        {"timing": "on_play", "optional": True, "require_your_turn": True, "ops": [
            {"op": "return_don", "count": 1, "as_cost": True, "owner": "self"},
            {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "base_power_lte": 7000, "duration": "until_opp_turn_end"},
            {"op": "deny_attack", "count": 1, "optional": True, "target_kind": "opponent_character", "base_power_lte": 5000, "duration": "until_opp_turn_end"},
        ]},
        {"timing": "on_ko", "optional": True, "ops": [
            {"op": "return_don", "count": 1, "as_cost": True, "owner": "self"},
            {"op": "play_from_hand", "count": 1, "self_card": True, "from_zone": "trash", "optional": False},
        ]},
    ],
}
CARDS["OP18-065"] = {  # Saint Gunko
    "keywords": ["blocker"],
    "abilities": [{"timing": "on_play", "optional": True, "ops": [
        {"op": "return_don", "count": 1, "owner": "self", "as_cost": True},
        {"op": "play_from_hand", "count": 1, "card_type": "character", "optional": True, "power_lte": 6000, "trait_contains": "Celestial Dragons", "from_zone": "trash"},
    ]}],
}
CARDS["OP18-066"] = {  # Zambai
    "abilities": [{"timing": "activate_main", "optional": True, "ops": [
        own_stage_ko_cost(), {"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "turn"},
    ]}],
}
CARDS["OP18-067"] = {  # Charlotte Smoothie
    "abilities": [{"timing": "on_play", "optional": True, "ops": [
        {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "trait_contains": "Big Mom Pirates"},
        {"op": "draw", "count": 2},
    ]}],
}
CARDS["OP18-070"] = {  # Tom
    "abilities": [{"timing": "on_play", "optional": True, "ops": [
        {"op": "return_don", "count": 1, "as_cost": True, "owner": "self"},
        {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
        {"op": "add_from_trash", "count": 2, "optional": True, "card_type": "stage"},
    ]}],
}
CARDS["OP18-072"] = {  # The Franky Family
    "keywords": ["blocker"],
    "abilities": [{"timing": "activate_main", "once": True, "optional": True, "ops": [
        own_stage_ko_cost(),
        {"op": "buff", "amount": -3000, "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "turn", "require_played_this_turn": True},
    ]}],
}
CARDS["OP18-074"] = {  # Can You Please Sail on the Ship I Made?!
    "abilities": [
        {"timing": "counter_event", "ops": [
            {"op": "buff", "amount": 4000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "battle", "require_own_stage_cost_gte": 5},
        ]},
        {"timing": "trigger", "optional": True, "ops": [
            {"op": "return_don", "count": 1, "as_cost": True, "owner": "self"},
            {"op": "add_from_trash", "count": 2, "optional": True, "card_type": "stage"},
        ]},
    ],
}
CARDS["OP18-075"] = {  # Thousand Sunny
    "abilities": [stage_draw_and_don(), {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "return_don", "count": 2, "as_cost": True, "owner": "self"},
        {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SHC, "power_lte": 7000},
    ]}],
}
CARDS["OP18-076"] = {  # Shark Submerge 3
    "abilities": [stage_draw_and_don(), {"timing": "on_opponent_attack", "optional": True, "ops": [
        {"op": "rest_character", "target_kind": "self", "as_cost": True},
        {"op": "buff", "amount": 1000, "target_kind": "leader", "power_lte": 5000, "duration": "turn"},
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "duration": "turn"},
        {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "duration": "turn"},
    ]}],
}
CARDS["OP18-077"] = {  # White Hobby Horse 1
    "abilities": [stage_draw_and_don(), {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "grant_keyword", "keyword": "rush_character", "count": 1, "optional": True, "target_kind": "own_character", "trait_contains": SHC, "duration": "turn"},
    ]}],
}
CARDS["OP18-078"] = {  # Mini-Merry
    "abilities": [stage_draw_and_don(), {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
        {"op": "attach_don", "count": 1, "target_count": 4, "from_rested": True, "optional": True, "target_kind": "own_leader_or_character"},
    ]}],
}

# ---------------------------------------------------------------- black 079-097
HKOG = "Holy Knights of God"


def plus_12_cost():
    return both_turns(ops=[{"op": "grant_cost", "amount": 12, "optional": False, "target_kind": "self", "duration": "permanent"}])


def ko_trash2_replay():
    return {"timing": "on_ko", "optional": True, "ops": [
        {"op": "trash_hand", "count": 2, "as_cost": True, "optional": True, "owner": "self"},
        {"op": "play_from_hand", "count": 1, "self_card": True, "from_zone": "trash", "optional": False},
    ]}


CARDS["OP18-079"] = {  # Spandam (Leader)
    "abilities": [{"timing": "activate_main", "optional": True, "ops": [
        {"op": "trash_hand", "count": 1, "trait_contains": "CP", "as_cost": True, "optional": True, "owner": "self"},
        {"op": "rest_don", "count": 2, "owner": "self", "as_cost": True},
        {"op": "rest_character", "target_kind": "leader", "target_iid": "leader", "as_cost": True},
        {"op": "add_life", "count": 1, "position": "top", "optional": True},
    ]}],
}
CARDS["OP18-081"] = {  # Oars
    "abilities": both_turns(require_own_name_gte=1, require_own_name_contains="Gecko Moria", ops=[
        {"op": "grant_keyword", "keyword": "double_attack", "target_kind": "self", "duration": "permanent"},
        {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"},
    ]) + [{"timing": "trigger", "ops": [
        {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 4, "trait_contains": "Thriller Bark Pirates", "from_zone": "trash", "as_rested": True},
    ]}],
}
CARDS["OP18-083"] = {  # Saint Killingham
    "abilities": [
        {"timing": "on_play", "require_your_turn": True, "ops": [
            {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "name_contains": "Sleeptids", "from_zone": "trash"},
        ]},
        ko_trash2_replay(),
    ],
}
CARDS["OP18-084"] = {  # Saint Gunko
    "abilities": [
        {"timing": "on_play", "ops": [
            {"op": "search_deck", "top_n": 4, "max_add": 1, "trait_contains": HKOG, "trash_rest": True, "destination": "hand", "reveal_adds": True},
        ]},
        {"timing": "activate_main", "optional": True, "ops": [
            {"op": "rest_don", "count": 4, "as_cost": True, "owner": "self"},
            {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 6, "trait_contains": HKOG, "from_zone": "trash"},
        ]},
    ],
}
CARDS["OP18-085"] = {  # Cerberus
    "abilities": [{"timing": "activate_main", "optional": True, "ops": [
        {"op": "return_to_hand", "target_kind": "self", "as_cost": True},
        {"op": "choose_one", "optional": True, "options": [
            {"id": kw, "label": label, "ops": [
                {"op": "grant_keyword", "keyword": kw, "target_kind": "own_character", "count": 1, "optional": True, "duration": "turn", "name_contains": "Saint Shamrock"},
            ]} for kw, label in (("rush", "Rush"), ("banish", "Banish"), ("blockerless", "Unblockable"))
        ]},
    ]}],
}
CARDS["OP18-086"] = {  # Goldberg
    "abilities": [*plus_12_cost(), {"timing": "on_ko", "ops": [
        {"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 4},
    ]}],
}
CARDS["OP18-088"] = {  # Saint Sommers
    "abilities": [
        {"timing": "on_play", "require_your_turn": True, "require_don_field_gte": 6, "ops": [
            {"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_character", "base_cost_lte": 4},
        ]},
        ko_trash2_replay(),
    ],
}
CARDS["OP18-089"] = {  # Dorry
    "abilities": [*plus_12_cost(), {"timing": "on_play", "optional": True, "ops": [
        {"op": "trash_hand", "count": 1, "optional": True, "as_cost": True, "owner": "self"},
        {"op": "trash_hand", "count": 1, "optional": False, "owner": "opponent"},
    ]}],
}
CARDS["OP18-091"] = {  # Brogy
    "abilities": [*plus_12_cost(), {"timing": "when_attacking", "optional": True, "ops": [
        {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
        {"op": "add_from_trash", "card_type": "character", "cost_lte": 2, "count": 1, "optional": True, "destination": "hand"},
    ]}],
}
CARDS["OP18-092"] = {  # Roronoa Zoro
    "abilities": [
        *both_turns(require_field_char_cost_gte=12, ops=[{"op": "buff_self", "amount": 3000}]),
        {"timing": "your_turn", "require_trash_gte": 10, "ops": [{"op": "grant_keyword", "keyword": "rush", "target_kind": "self", "duration": "permanent"}]},
    ],
    "notes": "Any Character counts for the cost 12 check, yours or your opponent's.",
}
CARDS["OP18-093"] = {  # Sleeptids
    "keywords": ["blocker"],
    "max_copies": 50,
}
CARDS["OP18-094"] = {  # Hee Hee Hee!! I Smell Adventure!!
    "abilities": [{"timing": "on_play", "ops": [
        {"op": "search_deck", "top_n": 5, "max_add": 1, "trait_contains": "Elbaph", "order_bottom": True, "destination": "hand", "reveal_adds": True},
    ]}, {"timing": "trigger", "ops": [{"op": "draw", "count": 1}]}],
}
CARDS["OP18-095"] = {  # I'm Late, I'm Very Late!!
    "abilities": [{"timing": t, "require_leader_trait": "Celestial Dragons", "ops": [
        {"op": "search_deck", "top_n": 5, "max_add": 1, "name_or_trait": True, "name_contains": "Sleeptids", "trait_contains": HKOG, "order_bottom": True, "destination": "hand", "reveal_adds": True},
    ]} for t in ("on_play", "trigger")],
    "notes": "[Trigger] Activate this card's [Main] effect: same ops as [Main].",
}
CARDS["OP18-096"] = {  # I'll Make the Call
    "abilities": [
        {"timing": "on_play", "optional": True, "ops": [
            {"op": "rest_don", "count": 3, "as_cost": True, "owner": "self"},
            {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 6, "trait_contains": HKOG, "from_zone": "trash"},
        ]},
        {"timing": "counter_event", "ops": [
            {"op": "buff", "amount": 4000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "battle", "require_trash_gte": 10},
        ]},
    ],
}

# ---------------------------------------------------------------- yellow 098-117, plus 118-119
CP = "CP"


def cp_trigger(*ops):
    return {"timing": "trigger", "require_leader_trait": CP, "ops": list(ops)}


def cp_hand_to_life():
    return {"op": "hand_to_life", "count": 1, "optional": True, "face": "up", "position": "top_or_bottom", "trait_contains": CP}


def bottom_any(cost):
    return {"op": "return_to_bottom", "count": 1, "optional": True, "target_kind": "any_character", "cost_lte": cost}


def ko_or_rest_6():
    return {"op": "choose_one", "optional": True, "options": [
        {"id": "ko", "label": "K.O.", "ops": [{"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6}]},
        {"id": "rest", "label": "Rest", "ops": [{"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6}]},
    ]}


CARDS["OP18-098"] = {"keywords": ["blockerless"]}  # Onigumo
CARDS["OP18-099"] = {  # Kaku
    "abilities": [
        {"timing": "on_play", "ops": [cp_hand_to_life()]},
        cp_trigger({"op": "draw", "count": 1}, bottom_any(8)),
    ],
}
CARDS["OP18-100"] = {  # Kalifa
    "abilities": [
        {"timing": "on_play", "ops": [{"op": "draw", "count": 1}, cp_hand_to_life()]},
        cp_trigger({"op": "draw", "count": 1}, {"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_leader_or_character"}),
    ],
}
CARDS["OP18-101"] = {  # Kumadori
    "abilities": [{"timing": "on_ko", "ops": [cp_hand_to_life()]}, cp_trigger(ko_or_rest_6())],
}
CARDS["OP18-103"] = {  # Jabra
    "abilities": [
        {"timing": "on_ko", "ops": [
            {"op": "add_life", "count": 1, "position": "top", "optional": True},
            {"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": True},
        ]},
        cp_trigger({"op": "draw", "count": 1}, bottom_any(8)),
    ],
}
CARDS["OP18-104"] = {"keywords": ["banish"]}  # Strawberry
CARDS["OP18-106"] = {"keywords": ["double_attack"]}  # Doberman
CARDS["OP18-107"] = {"keywords": ["blocker"], "abilities": [cp_trigger(bottom_any(5))]}  # Nero
CARDS["OP18-108"] = {  # Funkfreed
    "abilities": [
        {"timing": "on_play", "optional": True, "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self", "trait_contains": CP},
            {"op": "draw", "count": 2},
        ]},
        {"timing": "activate_main", "optional": True, "rest_self": True, "ops": [
            {"op": "buff", "amount": 1000, "count": 1, "optional": True, "target_kind": "own_character", "name_contains": "Spandam", "include_leader_if_name": "Spandam", "duration": "turn"},
        ]},
    ],
}
CARDS["OP18-109"] = {"keywords": ["blocker"], "abilities": [cp_trigger(ko_or_rest_6())]}  # Fukurou
CARDS["OP18-110"] = {  # Blueno
    "abilities": [
        {"timing": "on_play", "ops": [
            {"op": "search_deck", "top_n": 4, "max_add": 1, "trait_contains": CP, "exclude_name": "Blueno", "order_bottom": True, "destination": "hand", "reveal_adds": True},
        ]},
        {"timing": "trigger", "ops": [
            {"op": "draw", "count": 1},
            {"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 2},
        ]},
    ],
}
CARDS["OP18-111"] = {"keywords": ["rush"]}  # Momonga
CARDS["OP18-112"] = {"keywords": ["blocker"]}  # Yamakaji
CARDS["OP18-113"] = {  # Rob Lucci
    "abilities": [
        *[{"timing": t, "ops": [{"op": "trash_life", "count": 1, "position": "top", "owner": "opponent", "optional": True}]} for t in ("on_play", "on_ko")],
        cp_trigger({"op": "draw", "count": 1}, bottom_any(8)),
    ],
}
CARDS["OP18-115"] = {  # Ten Finger Pistol
    "abilities": [
        {"timing": "on_play", "ops": [{"op": "ko", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 5}]},
        cp_trigger({"op": "draw", "count": 1}, bottom_any(7)),
    ],
}
CARDS["OP18-116"] = {  # Iron Body Empty Tree
    "abilities": [
        {"timing": "counter_event", "optional": True, "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
            {"op": "buff", "amount": 3000, "count": 1, "optional": True, "target_kind": "own_leader_or_character", "duration": "battle"},
        ]},
        cp_trigger({"op": "rest_character", "count": 1, "optional": True, "target_kind": "opponent_character"}),
    ],
}
CARDS["OP18-118"] = {  # Monkey.D.Luffy
    "abilities": [
        {"timing": "on_play", "ops": [
            {"op": "active_don", "count": 3},
            {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "duration": "until_opp_turn_end"},
        ]},
        {"timing": "end_of_your_turn", "ops": [
            {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_leader_or_character", "include_stage": True, "trait_contains": "Water Seven"},
        ]},
    ],
}
CARDS["OP18-119"] = {  # Saint Shamrock
    "abilities": [
        {"timing": "on_ko", "optional": True, "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
            {"op": "play_from_hand", "count": 1, "self_card": True, "from_zone": "trash", "optional": False},
        ]},
        {"timing": "activate_main", "once": True, "require_played_this_turn": True, "ops": [
            {"op": "play_from_hand", "count": 1, "optional": True, "card_type": "character", "cost_lte": 6, "trait_contains": HKOG, "from_zone": "trash"},
        ]},
    ],
}

# ---------------------------------------------------------------- harder OP-18 cards (round 2)
def opp_effect_shield(**op):
    return {"op": "replace_leave", "trigger": "opp_effect", "optional": True, **op}


CARDS["OP18-017"] = {  # Roronoa Zoro
    "abilities": [
        {"timing": "your_turn", "once": True, "ops": [opp_effect_shield(
            target="own_filtered", trait_contains="Alabasta", cost="self_power_minus", apply_to="leader", amount=-2000)]},
        {"timing": "when_attacking", "ops": [
            {"op": "grant_keyword", "keyword": "rush", "target_kind": "own_character", "count": 1, "optional": True, "trait_contains": "Alabasta", "duration": "turn"},
        ]},
    ],
    "notes": "The shield sits on one ability; the engine checks it whenever a Character would leave, on either turn.",
}
CARDS["OP18-026"] = {  # Sanji
    "abilities": [{"timing": "your_turn", "ops": [opp_effect_shield(target="own_filtered", trait_contains="Straw Hat Crew", cost="trash_self")]}],
}
CARDS["OP18-031"] = {  # Nico Robin
    "abilities": [
        {"timing": "opponent_turn", "require_opponent_turn": True, "ops": [opp_effect_shield(target="own_filtered", cost="rest_self")]},
        {"timing": "end_of_your_turn", "ops": [
            {"op": "set_character_active", "count": 1, "optional": True, "target_kind": "own_leader_or_character", "include_stage": True, "trait_contains": "Water Seven"},
            {"op": "active_don", "count": 1},
        ]},
    ],
}
CARDS["OP18-037"] = {  # Yokozuna
    "keywords": ["blocker"],
    "abilities": [{"timing": "on_ko", "ops": [
        {"op": "rest_opponent_character", "count": 1, "optional": True, "include_leader": True, "include_don": True, "include_stage": True},
    ]}],
}
CARDS["OP18-053"] = {  # Mr.7 & Miss.Father'sDay
    "abilities": [*don_x1_plus_1000(), {"timing": "on_play", "ops": [
        {"op": "search_deck", "top_n": 3, "max_add": 0, "order_bottom": True, "to_top_or_bottom": True, "destination": "hand"},
    ]}],
}
CARDS["OP18-054"] = {  # Mr.8 & Ms. Monday
    "abilities": [
        *don_x1_plus_1000(),
        {"timing": "opponent_turn", "require_opponent_turn": True, "once": True, "ops": [
            opp_effect_shield(target="own_filtered", trait_contains=BW, cost="trash_hand")]},
    ],
}
CARDS["OP18-068"] = {  # Senor Pink
    "abilities": [
        {"timing": "your_turn", "once": True, "ops": [{"op": "replace_leave", "trigger": "ko", "optional": True, "target": "self", "cost": "return_don", "don_count": 1}]},
        {"timing": "on_play", "optional": True, "ops": [
            {"op": "return_don", "count": 1, "as_cost": True, "owner": "self"},
            {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 7, "duration": "until_opp_turn_end"},
        ]},
    ],
}
CARDS["OP18-069"] = {  # Sodomu & Gomora
    "abilities": [{"timing": "your_turn", "ops": [{"op": "replace_leave", "trigger": "ko", "optional": True, "target": "own_filtered",
                                                   "trait_contains": "The Franky Family", "cost": "return_don", "don_count": 1, "also_rest_self": True}]}],
}
CARDS["OP18-071"] = {  # Trebol
    "abilities": [
        {"timing": "your_turn", "once": True, "ops": [opp_effect_shield(target="own_filtered", trait_contains="Donquixote Pirates", cost="return_don", don_count=1)]},
        {"timing": "opponent_turn", "require_leader_name": "Sugar", "ops": [
            {"op": "grant_keyword", "keyword": "blocker", "target_kind": "self", "duration": "permanent"},
            {"op": "buff_self", "amount": 2000},
        ]},
    ],
}
CARDS["OP18-082"] = {  # Catarina Devon
    "abilities": [
        {"timing": "when_attacking", "ops": [
            {"op": "set_base_power", "target_kind": "self", "amount": 0, "amount_from": "opponent_leader_power", "duration": "turn", "optional": False},
        ]},
        {"timing": "on_ko", "optional": True, "ops": [
            {"op": "trash_hand", "count": 1, "as_cost": True, "optional": True, "owner": "self"},
            {"op": "play_from_hand", "count": 1, "self_card": True, "from_zone": "trash", "optional": False, "as_rested": True, "require_leader_trait": "Blackbeard Pirates"},
        ]},
    ],
}
CARDS["OP18-087"] = {  # Stansen
    "abilities": [
        *plus_12_cost(),
        *both_turns(require_own_chars_all_cost_gte=12, ops=[{"op": "buff_self", "amount": 2000}]),
    ],
}
CARDS["OP18-097"] = {  # Abyss Pentagram
    "abilities": [
        {"timing": "hand_cost", "require_leader_trait": "Celestial Dragons", "hand_card_type": "character", "ops": [
            {"op": "hand_cost_reduce", "amount": -1, "trait_contains": "Holy Knights of God|Five Elders", "cost_gte": 2},
        ]},
        {"timing": "on_play", "ops": [{"op": "draw", "count": 1}, {"op": "trash_deck_top", "count": 2}]},
    ],
}
CARDS["OP18-114"] = {  # Wanze
    "abilities": [
        {"timing": "on_play", "ops": [{"op": "reorder_life", "owner": "self"}]},
        cp_trigger(bottom_any(5)),
    ],
}

CARDS["OP18-027"] = {"abilities": [
    {"timing": "opponent_turn", "require_leader_name": "Monkey.D.Luffy", "require_leader_active": True, "require_leader_don_gte": 3,
     "ops": [{"op": "set_base_power", "target_kind": "leader", "amount": 7000, "optional": False}]},
    {"timing": "on_play", "ops": [
        {"op": "active_don", "count": 2},
        {"op": "deny_rest", "count": 1, "optional": True, "target_kind": "opponent_character", "cost_lte": 6, "duration": "until_opp_turn_end"}]}]}

CARDS["OP18-080"] = {"abilities": [
    {"timing": "your_turn", "once": True, "on_hand_trashed_by_effect": True, "require_effect_source_leader_name": "Marshall.D.Teach",
     "require_no_other_name": "Van Augur", "ops": [{"op": "draw", "count": 1}]},
    {"timing": "on_ko", "ops": [{"op": "draw", "count": 1}]}],
    "notes": "No Q&A. Both [Marshall.D.Teach] Leaders (OP09-081, OP16-080) only trash from hand as a cost, so a cost trash counts."}

CARDS["OP18-105"] = {"abilities": [cp_trigger(
    {"op": "activate_hand_trigger", "trait_contains": "CP", "exclude_name": "Spandam", "optional": True})],
    "notes": "Q&A: the revealed card goes back to the hand and Spandam is trashed. A 「play this card」 [Trigger] part is left out, "
             "since the card stays in the hand."}

CARDS["OP18-117"] = {"abilities": [{"timing": "on_play", "optional": True, "ops": [
    {"op": "trash_life", "until_life_eq": 0, "owner": "self", "position": "top", "as_cost": True, "optional": True},
    {"op": "trash", "all": True, "target_kind": "own_character", "optional": False, "require_leader_name": "Spandam"},
    {"op": "trash", "all": True, "target_kind": "opponent_character", "optional": False, "require_leader_name": "Spandam"},
    {"op": "play_from_hand", "count": 5, "optional": True, "card_type": "character", "from_zone": "deck_or_trash",
     "trait_contains": "Vice Admiral", "distinct_from_own_field_names": True, "require_leader_name": "Spandam"}]}],
    "notes": "Q&A: with 0 Life nothing happens. Without a [Spandam] Leader the Life is still trashed but nothing else happens. "
             "The deck is shuffled after the plays."}

# ---------------------------------------------------------------- not yet supported (blocked from decks)
_REPLACE = "Replacement effect (\"would be removed / K.O.'d ... instead\"); needs a tested replacement hook before it can be played."
for _cid, _why in {
    # "OP18-017": _REPLACE,
    # "OP18-026": _REPLACE,
    # "OP18-031": _REPLACE,
    # "OP18-054": _REPLACE,
    # "OP18-068": _REPLACE,
    # "OP18-069": _REPLACE,
    # "OP18-071": _REPLACE,
    # "OP18-037": "\"Rest up to 1 of your opponent's cards\" can pick DON!! and Stages too; the engine has no op for that yet.",
    # "OP18-053": "Look at 3, reorder, then top or bottom: needs a reorder-only search op test.",
    # "OP18-082": "Base power becomes the opponent Leader's power: no tested op yet.",
    # "OP18-087": "\"If you only have Characters with a cost of 12 or more\" needs a new gate.",
    # "OP18-097": "Leader-gated play-cost reduction for two types: not yet tested.",
    # "OP18-114": "Look at and reorder your Life cards: not yet modelled.",
}.items():
    CARDS[_cid] = {"status": "unsupported", "notes": _why}
