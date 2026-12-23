"""Shared helpers for card script sources."""


def both_turns(**ab):
    return [dict(ab, timing="your_turn"), dict(ab, timing="opponent_turn")]


def don_x_buff(n=1, amount=1000):
    return both_turns(require_don_attached_gte=n, ops=[{"op": "buff_self", "amount": amount}])


def trash_hand_cost(trait=None, count=1):
    op = {"op": "trash_hand", "count": count, "as_cost": True, "optional": True, "owner": "self"}
    if trait:
        op["trait_contains"] = trait
    return op


def rest_don_cost(n):
    return {"op": "rest_don", "count": n, "as_cost": True, "owner": "self"}


def don_minus(n=1):
    return {"op": "return_don", "count": n, "as_cost": True, "owner": "self"}


def trash_self_cost():
    return {"op": "trash", "target_kind": "self", "as_cost": True, "optional": True}


def buff_battle(amount, tk="own_leader_or_character", **kw):
    return {"op": "buff", "amount": amount, "count": 1, "optional": True, "target_kind": tk, "duration": "battle", **kw}


def debuff_opp(amount, tk="opponent_character", duration="turn", **kw):
    return {"op": "buff", "amount": -abs(amount), "count": 1, "optional": True, "target_kind": tk, "duration": duration, **kw}


def ko_opp(count=1, **kw):
    return {"op": "ko", "count": count, "optional": True, "target_kind": "opponent_character", **kw}


def search(top_n, trait=None, max_add=1, **kw):
    op = {"op": "search_deck", "top_n": top_n, "max_add": max_add, "order_bottom": True, "destination": "hand", "reveal_adds": True, **kw}
    if trait:
        op["trait_contains"] = trait
    return op


def self_replay_from_trash(**kw):
    return {"op": "play_from_hand", "count": 1, "self_card": True, "from_zone": "trash", "optional": False, **kw}


def gain_don(n=1, rested=False, optional=True):
    op = {"op": "gain_don", "count": n, "optional": optional}
    if rested:
        op["as_rested"] = True
    return op


def unsupported(cards, why):
    for cid in cards:
        yield cid, {"status": "unsupported", "notes": why}


def rest_opp_char(count=1, **kw):
    """Rest up to N of the opponent's active Characters."""
    kw.setdefault("target_kind", "opponent_character_active")
    return {"op": "rest_character", "count": count, "optional": True, **kw}


def when(gate, *ops):
    """「If X, do A. Then, do B.」: X covers A and B (Q860, Q1002, Q1089, Q1146, Q1161, Q1292). Use it after a cost,
    where the condition cannot sit on the ability because the cost may be paid without it."""
    return [{**op, **gate} for op in ops]
