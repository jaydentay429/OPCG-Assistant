"""Can every activation cost of an effect be paid? (scripts mode)

「A: B」 effects: when the player cannot pay all of A, the effect cannot be activated at all and no part
of A is paid (rules 8-3-1, official Q&A for ST34-004, OP04-055, OP06-043, OP12-016, ST36-005).
An Event can still be played then: nothing happens and it goes to the trash (Q&A for OP18-117).
Costs are the ``as_cost`` ops. The check only reads the state; unknown cost shapes count as payable,
and the op itself still stops the effect when it cannot be paid.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from battle.state import MatchState, PlayerState

CatalogFn = Callable[[str], dict[str, Any]]

CHECKED = "_costs_ok"
_BOARD_KINDS = {"trash", "ko", "return_to_hand", "return_to_bottom", "rest_character", "place_on_life"}
_FILTER_KEYS = (
    "name_contains", "exclude_name", "trait_contains", "trait_all", "trait_any", "color", "attr_contains",
    "cost_lte", "cost_eq", "cost_gte", "base_cost_lte", "base_cost_eq", "base_cost_gte",
    "power_lte", "power_gte", "base_power_lte", "base_power_eq", "base_power_gte",
    "require_blocker", "require_trigger", "require_no_effect", "include_leader", "include_stage",
)  # fmt: skip


def leading_costs(ops: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for op in ops:
        if not op.get("as_cost"):
            break
        out.append(op)
    return out


def _count(op: dict[str, Any]) -> int:
    return max(1, int(op.get("count") or 1))


def card_ok(info: dict[str, Any], op: dict[str, Any]) -> bool:
    """A card in hand or trash that this cost may use (printed values)."""
    from battle.effects import (
        _card_color_blob,
        _card_matches_name_contains,
        _color_aliases,
        _printed_cost,
        _printed_power,
        card_has_trigger,
        card_type_of,
    )
    from battle.engine import _info_has_trait, _op_traits_ok

    want = str(op.get("card_type") or "").strip().lower()
    ctype = card_type_of(info)
    type_ok = want in {"", "any"} or ctype == want or (want == "event_or_stage" and ctype in {"event", "stage"})
    trait = str(op.get("trait_contains") or "").strip()
    trait_ok = (not trait or _info_has_trait(info, trait)) and _op_traits_ok(
        info, {"trait_all": op.get("trait_all"), "trait_any": op.get("trait_any")}
    )
    if op.get("type_or_trait"):
        if not (type_ok or trait_ok):
            return False
    elif not (type_ok and trait_ok):
        return False
    if op.get("require_trigger") and not card_has_trigger(info):
        return False
    name = str(op.get("name_contains") or "").strip()
    if name and not _card_matches_name_contains(info, name):
        return False
    color = str(op.get("color") or "").strip()
    if color and not any(a.lower() in _card_color_blob(info) for a in _color_aliases(color)):
        return False
    for field, value in (("cost", _printed_cost(info)), ("power", _printed_power(info))):
        if op.get(f"{field}_lte") is not None and value > int(op[f"{field}_lte"]):
            return False
        if op.get(f"{field}_gte") is not None and value < int(op[f"{field}_gte"]):
            return False
        if op.get(f"{field}_eq") is not None and value != int(op[f"{field}_eq"]):
            return False
    return True


def _don_on_field(p: PlayerState) -> int:
    return int(p.don_active) + int(p.don_rested) + _given_don(p)


def _given_don(p: PlayerState) -> int:
    return int(p.leader_don) + sum(int(c.don_attached) for c in p.characters)


class _Pool:
    """What is left to pay with while the costs are checked in order."""

    def __init__(self, player: PlayerState) -> None:
        self.hand = list(player.hand)
        self.trash = len(player.trash)
        self.active = int(player.don_active)
        self.field = _don_on_field(player)
        self.gone: set[str] = set()
        self.rested: set[str] = set()


def _board_targets(state: MatchState, seat: int, op: dict[str, Any], pool: _Pool, catalog: CatalogFn) -> list[str]:
    from battle.effects import _choice_options
    from battle.engine import _character_denied_rest

    player = state.player(seat)
    source = str(op.get("source_iid") or "")
    tk = str(op.get("target_kind") or "")
    resting = op.get("op") == "rest_character"
    if tk == "self" or op.get("target_iid") == "leader" or (resting and tk == "leader"):
        targets = ["leader" if (tk == "leader" or op.get("target_iid") == "leader") else source]
    else:
        filters = {k: op[k] for k in _FILTER_KEYS if op.get(k) is not None}
        targets = _choice_options(state, seat, tk or "own_character", catalog, filters)
        if op.get("include_stage") or tk == "own_leader_or_stage":
            targets = [*targets, *[s.iid for s in player.stages if s.iid not in targets]]
    if op.get("exclude_self"):
        targets = [t for t in targets if t != source]
    targets = [t for t in targets if t not in pool.gone]
    if not resting:
        return targets
    out = []
    for iid in targets:
        if iid == "don" or iid in pool.rested:
            continue
        if iid == "leader":
            active = not player.leader_rested
        else:
            card = next((c for p in state.players for c in [*p.characters, *p.stages] if c.iid == iid), None)
            active = card is not None and not card.rested
        if active and not _character_denied_rest(player, iid):
            out.append(iid)
    if op.get("include_don"):
        out.extend(["don"] * max(0, pool.active))
    return out


def _pay(state: MatchState, seat: int, op: dict[str, Any], pool: _Pool, catalog: CatalogFn) -> bool:
    kind = str(op.get("op") or "")
    player = state.player(seat)
    foe = state.player(state.other(seat))
    n = _count(op)
    if op.get("require_leader_active") and player.leader_rested:
        return False
    if kind in {"trash_hand", "reveal_hand", "hand_to_deck"}:
        if op.get("any_number") or op.get("all"):
            return True
        usable = [c for c in pool.hand if kind == "hand_to_deck" or card_ok(catalog(c) or {}, op)]
        if len(usable) < n:
            return False
        if kind != "reveal_hand":
            for cid in usable[:n]:
                pool.hand.remove(cid)
        return True
    if kind == "rest_don":
        if pool.active < n and not (op.get("any_number") and pool.active > 0):
            return False
        pool.active -= n
        return True
    if kind == "return_don":
        have = _given_don(player) if op.get("given_only") else pool.active if op.get("active_only") else pool.field
        if have < (1 if op.get("any_number") else n):
            return False
        pool.field -= n
        pool.active = min(pool.active, pool.field) if not op.get("active_only") else pool.active - n
        return True
    if kind == "attach_don":
        giver = foe if str(op.get("from_owner") or "self") == "opponent" else player
        have = int(giver.don_rested) if op.get("from_rested") else pool.active
        if have < n:
            return False
        if not op.get("from_rested"):
            pool.active -= n
        return bool(_attach_targets(state, seat, op, catalog))
    if kind in {"trash_to_bottom", "trash_to_deck_shuffle"}:
        from battle.effects import _trash_to_bottom_matches

        have = len(_trash_to_bottom_matches(player, op, catalog)) if kind == "trash_to_bottom" else len(player.trash)
        return have >= n
    if kind == "trash_deck_top":
        return len(player.deck) >= n
    if kind in {"life_to_hand", "trash_life"}:
        owner = foe if str(op.get("owner") or "self") == "opponent" else player
        if kind == "life_to_hand" and owner is player and getattr(player, "cannot_take_life", False):
            return False
        if op.get("until_life_eq") is not None:
            return len(owner.life) > int(op["until_life_eq"])
        return len(owner.life) >= (1 if op.get("all") else n)
    if kind == "flip_life":
        return _can_flip(player, op, n)
    if kind == "choose_one":
        from battle.effects import attr_alias_keys, card_attr_blob

        blob = card_attr_blob(catalog(player.leader_card_id)).lower()
        return any(
            costs_payable(state, seat, list(o.get("ops") or []), catalog)
            for o in op.get("options") or []
            # 「your <Slash> attribute Leader」(ST32-001).
            if not o.get("require_leader_attribute") or any(k in blob for k in attr_alias_keys(str(o["require_leader_attribute"]).lower()))
        )
    if kind in _BOARD_KINDS:
        targets = _board_targets(state, seat, op, pool, catalog)
        if len(targets) < n:
            return False
        if len(targets) == n:
            (pool.rested if kind == "rest_character" else pool.gone).update(t for t in targets if t != "don")
        return True
    return True


def _attach_targets(state: MatchState, seat: int, op: dict[str, Any], catalog: CatalogFn) -> list[str]:
    from battle.effects import _card_matches_name_contains, _choice_options

    tk = str(op.get("target_kind") or "")
    name = str(op.get("name_contains") or "").strip()
    if tk in {"self", "leader"} and not name:
        return ["leader"]
    if tk.startswith("opponent"):
        foe = state.player(state.other(seat))
        lead = foe.leader_card_id if tk == "opponent_leader_or_character" else ""
        cards = [("leader", lead)] * bool(lead) + [(c.iid, c.card_id) for c in foe.characters]
    else:
        player = state.player(seat)
        cards = [] if tk == "own_character" else [("leader", player.leader_card_id)]
        cards += [(c.iid, c.card_id) for c in player.characters] if tk != "leader" else []
        if tk not in {"own_character", "own_leader_or_character", "leader"}:
            return _choice_options(state, seat, tk, catalog, {}) or ["?"]
    return [iid for iid, cid in cards if not name or _card_matches_name_contains(catalog(cid) or {}, name)]


def _can_flip(player: PlayerState, op: dict[str, Any], n: int) -> bool:
    """A Life card already on the wanted side cannot be turned to pay (OP15-099, ST36-005 Q&A)."""
    total = len(player.life)
    if total < n:
        return False
    if op.get("all"):
        return True
    up = str(op.get("face") or "down") == "up"
    faces = [bool(f) for f in player.life_face[:total]]
    faces += [False] * (total - len(faces))
    pos = str(op.get("position") or "top_or_bottom")
    if pos == "top":
        return all(f != up for f in faces[:n])
    if pos == "bottom":
        return all(f != up for f in faces[total - n :])
    if pos == "any":
        return sum(f != up for f in faces) >= n
    return faces[0] != up or faces[-1] != up


def costs_payable(
    state: MatchState,
    seat: int,
    ops: list[dict[str, Any]],
    catalog: CatalogFn,
) -> bool:
    """True if all leading costs of ``ops`` can be paid."""
    costs = leading_costs(ops)
    if not costs or costs[0].get(CHECKED):
        return True
    pool = _Pool(state.player(seat))
    return all(_pay(state, seat, op, pool, catalog) for op in costs)
