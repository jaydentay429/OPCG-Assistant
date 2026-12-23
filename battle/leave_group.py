"""Characters leaving the field at the same time (scripts mode).

One effect that removes several Characters removes them together (official card Q&A):

- 「cannot be K.O.'d / removed」 is judged for every Character before any of them leaves.
- A 「... would leave the field ..., instead ...」 replacement is offered once and paid once; it keeps
  every Character it covers. Its own source may be leaving too and can still protect the others.
- Then all remaining Characters leave together, and what that triggers waits in the trigger queue.

``state.leave_group`` holds the group while a player answers a replacement prompt:
  seat, how (ko | trash | return_hand | bottom | battle_ko), victims [[owner_seat, iid], ...],
  asked (replacements already offered), as_cost, tally, left, rest (ops of the same effect that follow).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from battle.state import CardInst, MatchState

CatalogFn = Callable[[str], dict[str, Any]]

LOG_KEYS = {"ko": "play.log.ko", "trash": "play.log.trashes", "return_hand": "play.log.return_hand", "bottom": "play.log.return_bottom_char"}


def _find(state: MatchState, seat: int, iid: str) -> CardInst | None:
    return next((c for c in state.player(seat).characters if c.iid == iid), None)


def is_protected(
    state: MatchState, seat: int, owner_seat: int, inst: CardInst, how: str, source: tuple[str, str], catalog: CatalogFn
) -> bool:
    """「cannot be K.O.'d」/「cannot be removed from the field」 against this effect."""
    from battle.effects import _removal_blocked
    from battle.engine import _static_battle_ko_immune, has_continuous_protection

    if how == "battle_ko":
        return bool(inst.battle_ko_shields) or _static_battle_ko_immune(state, owner_seat, inst, catalog)
    by_opponent = owner_seat != seat
    if by_opponent and _removal_blocked(state, owner_seat, inst, catalog):
        return True
    if how != "ko":
        return False
    if by_opponent and has_continuous_protection(state, owner_seat, inst.iid, "cannot_be_ko", catalog, source=source):
        return True
    return any(e.get("any_source") for e in inst.effect_ko_shields) or has_continuous_protection(
        state, owner_seat, inst.iid, "cannot_be_ko_any_source", catalog
    )


def leave(
    state: MatchState,
    seat: int,
    iids: list[str],
    how: str,
    catalog: CatalogFn,
    logs: list[dict[str, Any]],
    *,
    source: tuple[str, str] = ("", ""),
    as_cost: bool = False,
    rest: list[dict[str, Any]] | None = None,
) -> str:
    """Remove these Characters by an effect of ``seat`` (or the battle, ``battle_ko``).

    Returns "done", "kept" (nobody left the field) or "paused" (a replacement prompt is open;
    ``rest`` runs once it is settled).
    """
    victims: list[list[Any]] = []
    for iid in dict.fromkeys(iids):
        for owner in state.players:
            inst = _find(state, owner.seat, iid)
            if inst is None:
                continue
            if is_protected(state, seat, owner.seat, inst, how, source, catalog):
                logs.append({"key": "play.log.effect_unsupported", "id": "cannot_be_ko" if "ko" in how else "cannot_be_removed"})
            else:
                victims.append([owner.seat, iid])
    group = {"seat": seat, "how": how, "victims": victims, "asked": [], "as_cost": as_cost, "left": 0, "rest": [], "source": list(source)}
    state.leave_group = group
    if _offer_next(state, catalog):
        group["rest"] = list(rest or [])
        return "paused"
    _finish(state, catalog, logs)
    return "done" if group["left"] else "kept"


def resume(state: MatchState, catalog: CatalogFn) -> None:
    """Continue after a replacement prompt was answered: next prompt, or leave and run the rest of the effect."""
    group = state.leave_group
    if group is None or _offer_next(state, catalog):
        return
    logs: list[dict[str, Any]] = []
    state.resolving_depth += 1
    try:
        _finish(state, catalog, logs)
        if group["rest"] and not (group["as_cost"] and not group["left"]):
            # A cost whose Character stayed on the field was not paid: the effect stops there.
            from battle.effects import apply_ops

            logs.extend(apply_ops(state, int(group["seat"]), group["rest"], catalog))
    finally:
        state.resolving_depth -= 1
    for line in logs:
        state.add_log(line)


def saved(state: MatchState, iids: list[str]) -> None:
    """A paid replacement keeps these Characters on the field."""
    if state.leave_group is not None:
        state.leave_group["victims"] = [v for v in state.leave_group["victims"] if v[1] not in set(iids)]


def _offer_next(state: MatchState, catalog: CatalogFn) -> bool:
    """Open the next replacement prompt of the group. False when there is none left."""
    from battle.effect_library import get_abilities
    from battle.engine import _ability_board_conditions_ok, effects_negated_now
    from battle.leave_replace import (
        _begin_optional_replace,
        _pay_src,
        _replace_cost_payable,
        _replace_covers,
        _replace_trigger_ok,
    )

    group = state.leave_group
    assert group is not None
    how, seat = str(group["how"]), int(group["seat"])
    by_effect, by_ko = how != "battle_ko", how in {"ko", "battle_ko"}
    # 8-1-3-4: the turn player's replacements first.
    for owner_seat in (state.turn_seat, state.other(state.turn_seat)):
        victims = [i for s, iid in group["victims"] if s == owner_seat and (i := _find(state, owner_seat, iid)) is not None]
        if not victims:
            continue
        owner, foe = state.player(owner_seat), state.player(state.other(owner_seat))
        by_opponent = owner_seat != seat
        for card_id, src_iid, src, ab_key, ab, op in _replacements(state, owner_seat, victims, how, get_abilities):
            key = f"{src_iid}|{ab_key}"
            if key in group["asked"] or not _replace_trigger_ok(op, by_opponent=by_opponent, by_ko=by_ko, by_effect=by_effect):
                continue
            if effects_negated_now(state, owner_seat, src_iid, catalog):
                continue
            once = bool(op.get("once") or ab.get("once"))
            if once and bool(src.once_used if src is not None else owner.leader_once_used):
                continue
            don = int(src.don_attached or 0) if src is not None else int(owner.leader_don or 0)
            if ab and not _ability_board_conditions_ok(state, owner_seat, ab, catalog, don_attached=don, source_iid=src_iid):
                continue
            covered = op.get("_covers")
            if covered is None:
                covered = [v.iid for v in victims if _replace_covers(state, owner_seat, v, src_iid, op, catalog)]
            cost = str(op.get("cost") or "trash_life")
            if cost in {"trash_self", "ko_self", "return_self_to_hand"} and str(op.get("target") or "self") != "self":
                # The source leaves to pay: it cannot be the Character that is kept.
                covered = [iid for iid in covered if iid != src_iid]
            if not covered:
                continue
            first = next(v for v in victims if v.iid == covered[0])
            if cost != "to_life" and not _replace_cost_payable(owner, op, _pay_src(op, src, first), catalog, foe):
                continue
            group["asked"].append(key)
            if _begin_optional_replace(
                state, owner_seat, first, src, src_iid, card_id, op, once, catalog, covers=covered, how=how
            ):
                if bool(op.get("optional", True)):
                    return True
                from battle.leave_replace import finish_optional_replace

                state.pending_effect = None
                state.pending_choice = None
                finish_optional_replace(state, catalog, accept=True)
                return _offer_next(state, catalog)
    return False


def _replacements(state: MatchState, owner_seat: int, victims: list[CardInst], how: str, get_abilities):
    """(card_id, source iid, source, key, ability, op) for every replace_leave this player has."""
    owner = state.player(owner_seat)
    covered = getattr(owner, "_replace_battle_ko_iids", None)
    if how == "battle_ko" and owner.replace_battle_ko and owner.hand and isinstance(covered, set):
        # 「[Counter] If any of your Characters would be K.O.'d in battle during this turn,
        # you may trash 1 card from your hand instead.」(EB02-030)
        op = {"op": "replace_leave", "trigger": "ko", "cost": "trash_hand", "optional": True, "summary": "replace_battle_ko",
              "_covers": [v.iid for v in victims if v.iid in covered]}
        yield owner.leader_card_id, "leader", None, "replace_battle_ko", {}, op
    sources: list[tuple[str, str, CardInst | None]] = [(c.card_id, c.iid, c) for c in owner.characters]
    sources.append((owner.leader_card_id, "leader", None))
    sources.extend((s.card_id, s.iid, s) for s in owner.stages)
    for card_id, iid, inst in sources:
        # An effect without a turn icon is written under [Your Turn], or under both turns: it is one effect either way,
        # so it is offered once. One written only under [Opponent's Turn] has that icon.
        offered: list[dict[str, Any]] = []
        for a, ab in enumerate(get_abilities(card_id)):
            for o, op in enumerate(ab.get("ops") or []):
                if op.get("op") != "replace_leave" or op in offered:
                    continue
                offered.append(op)
                if ab.get("timing") == "opponent_turn" and state.turn_seat == owner_seat:
                    continue
                yield card_id, iid, inst, f"{a}.{o}", ab, op


def _finish(state: MatchState, catalog: CatalogFn, logs: list[dict[str, Any]]) -> None:
    """Move every remaining Character of the group, then queue what their leaving triggers."""
    from battle.engine import current_base_power, effects_negated_now

    group = state.leave_group
    assert group is not None
    state.leave_group = None
    how = str(group["how"])
    gone: list[dict[str, Any]] = []
    for owner_seat, iid in group["victims"]:
        inst = _find(state, owner_seat, iid)
        if inst is not None:
            gone.append(
                {
                    "seat": owner_seat,
                    "inst": inst,
                    "negated": effects_negated_now(state, owner_seat, iid, catalog),
                    "base_power": current_base_power(state, owner_seat, inst, catalog),
                    "don": int(inst.don_attached or 0),
                }
            )
    for g in gone:
        owner, inst = state.player(g["seat"]), g["inst"]
        owner.don_rested += g["don"]
        inst.don_attached = 0
        owner.characters = [c for c in owner.characters if c.iid != inst.iid]
        {"return_hand": owner.hand, "bottom": owner.deck}.get(how, owner.trash).append(inst.card_id)
        if how == "bottom":
            owner.bottomed_run += 1
        logs.append({"key": LOG_KEYS.get(how, "play.log.ko"), "id": inst.card_id, "name": owner.username})
    group["left"] = len(gone)
    if not gone:
        return
    state.trigger_hold += 1
    try:
        _after_leaving(state, group, gone, catalog)
    finally:
        state.trigger_hold -= 1


def _after_leaving(state: MatchState, group: dict[str, Any], gone: list[dict[str, Any]], catalog: CatalogFn) -> None:
    from battle.engine import (
        fire_caused_battle_ko,
        fire_on_opp_ko,
        fire_own_trait_leave_or_ko,
        queue_on_ko,
    )

    seat, how = int(group["seat"]), str(group["how"])
    controller = state.player(seat)
    by_ko, by_battle = how in {"ko", "battle_ko"}, how == "battle_ko"
    if how == "return_hand":
        controller._last_returned_cid = gone[-1]["inst"].card_id  # type: ignore[attr-defined]
        prev = int(getattr(controller, "_last_return_to_hand_count", 0) or 0)
        controller._last_return_to_hand_count = prev + len(gone)  # type: ignore[attr-defined]
        if any(g["seat"] != seat for g in gone):
            from battle.engine import queue_board_watchers

            queue_board_watchers(state, seat, catalog, "opp_char_returned_to_hand")
    for g in gone:
        inst, owner_seat = g["inst"], int(g["seat"])
        by_opponent = owner_seat != seat
        if by_ko and not g["negated"]:
            queue_on_ko(state, owner_seat, inst, catalog, don=g["don"], by_opponent_effect=by_opponent and not by_battle)
        fire_own_trait_leave_or_ko(
            state, owner_seat, inst.card_id, catalog, by_opponent_effect=by_opponent, by_ko=by_ko, by_battle=by_battle,
            victim=None if g["negated"] else inst, victim_base_power=g["base_power"], victim_don=g["don"],
        )
        if by_ko:
            fire_on_opp_ko(state, owner_seat, catalog)
    if by_battle:
        fire_caused_battle_ko(state, catalog)
