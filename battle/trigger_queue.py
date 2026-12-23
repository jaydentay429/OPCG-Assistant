"""Triggered effects that wait their turn (comprehensive rules 8-6), scripts mode only.

- An effect that triggers while another effect is resolving activates after that effect is
  finished (8-6-3), never in the middle of it.
- Effects that trigger together: the turn player's first, then the other player's. The controller
  picks the order of their own (8-6-1).
- Effects triggered by a waiting effect go behind the ones that were already waiting.
- While damage is being dealt only the Life card's [Trigger] may interrupt (8-6-2, ``damage_flow``).
- ``state.trigger_hold``: the engine is collecting effects that trigger together.
- An effect whose card left the field (or was negated) before it activates is lost (8-1-3-1-3),
  except [On K.O.] and other effects whose card had already left when they triggered.

Queue entry (plain dict so match snapshots stay copyable):
  id, batch, seat, card_id, iid, needs_source, and either
  ``pending`` (a ready PendingEffect) or ``timing`` + ``trigger_on`` (looked up when its turn comes,
  so conditions are read then). ``used_flag`` names a CardInst / Leader flag that also spends it.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from battle.state import MatchState, PendingChoice, PendingEffect, new_iid

CatalogFn = Callable[[str], dict[str, Any]]

ORDER_PURPOSE = "trigger_order"
# Effects that cannot change what the other waiting effects do: no need to ask for an order.
_FIRST_OPS = {"grant_keyword", "buff_self"}
_QUIET_OPS = _FIRST_OPS | {"draw", "active_don", "gain_don"}


def active() -> bool:
    from battle.card_scripts import scripts_mode

    return scripts_mode()


def _interactive(state: MatchState) -> bool:
    from battle.engine import _pending_interactive

    return _pending_interactive(state)


def busy(state: MatchState) -> bool:
    """True while a new trigger has to wait."""
    return (
        state.resolving_depth > 0
        or state.trigger_hold > 0
        or state.damage_flow is not None
        or state.leave_group is not None
        or bool(state.effect_stack)
        or _interactive(state)
    )


def _on_field(state: MatchState, seat: int, iid: str) -> bool:
    p = state.player(seat)
    return any(c.iid == iid for c in p.characters) or any(s.iid == iid for s in p.stages)


def _push(state: MatchState, entry: dict[str, Any]) -> None:
    iid = str(entry.get("iid") or "")
    entry["id"] = new_iid("tq")
    entry["batch"] = int(state.trigger_batch)
    entry["needs_source"] = bool(iid) and iid != "leader" and _on_field(state, int(entry["seat"]), iid)
    state.trigger_queue.append(entry)


def push_effect(state: MatchState, pending: PendingEffect, *, used_flag: str = "") -> None:
    _push(
        state,
        {"seat": int(pending.seat), "card_id": pending.card_id, "iid": pending.source_iid, "pending": pending, "used_flag": used_flag},
    )


def push_timing(state: MatchState, seat: int, card_id: str, iid: str, timing: str, *, trigger_on: str | None = None) -> None:
    _push(state, {"seat": int(seat), "card_id": card_id, "iid": iid, "timing": timing, "trigger_on": trigger_on})


def _once_spent(state: MatchState, pending: PendingEffect) -> bool:
    if not pending.once:
        return False
    p = state.player(pending.seat)
    if pending.once_tag:
        return f"{pending.source_iid}|{pending.once_tag}" in (p.once_tags_used or [])
    if pending.source_iid == "leader":
        return bool(p.leader_once_used)
    src = next((c for c in [*p.characters, *p.stages] if c.iid == pending.source_iid), None)
    return bool(src is not None and src.once_used)


def _flag_spent(state: MatchState, entry: dict[str, Any]) -> bool:
    flag = str(entry.get("used_flag") or "")
    if not flag:
        return False
    p = state.player(int(entry["seat"]))
    if entry["iid"] == "leader":
        return bool(getattr(p, f"leader_{flag}", False))
    src = next((c for c in p.characters if c.iid == entry["iid"]), None)
    return bool(src is not None and getattr(src, flag, False))


def _conditions_ok(state: MatchState, seat: int, iid: str, ability: dict[str, Any], catalog: CatalogFn) -> bool:
    """「If …」 of a triggered effect, read when it activates (Q1027), not when it triggered."""
    from battle.engine import _ability_board_conditions_ok

    if ability.get("on_life_leave"):
        # 「When your number of Life cards becomes 0」 is what triggered it, not an 「If」 (OP05-098, Q526).
        ability = {k: v for k, v in ability.items() if k != "require_life_lte"}
    p = state.player(seat)
    don = p.leader_don if iid == "leader" else next((c.don_attached for c in p.characters if c.iid == iid), 0)
    return _ability_board_conditions_ok(state, seat, ability, catalog, don_attached=int(don or 0), source_iid=iid)


def _ready(state: MatchState, entry: dict[str, Any], catalog: CatalogFn) -> PendingEffect | None:
    """The effect to run if this entry can activate now, else None."""
    from battle.engine import inst_effects_negated, negated_by_own_aura, resolve_ability

    seat, iid = int(entry["seat"]), str(entry["iid"])
    if entry.get("needs_source") and not _on_field(state, seat, iid):
        return None
    pending = entry.get("pending")
    if pending is None:
        pending = resolve_ability(
            state, seat, str(entry["card_id"]), iid, str(entry["timing"]), catalog(str(entry["card_id"])), None,
            allow_llm=False, catalog=catalog, trigger_on=entry.get("trigger_on"),
        )
    elif entry.get("needs_source") or iid == "leader":
        if inst_effects_negated(state.player(seat), iid) or negated_by_own_aura(state, seat, iid, catalog):
            return None
        if pending.cond and not _conditions_ok(state, seat, iid, pending.cond, catalog):
            return None
    if pending is None or not pending.ops or any(str(o.get("op") or "") == "unsupported" for o in pending.ops):
        return None
    if _once_spent(state, pending) or _flag_spent(state, entry):
        return None
    return pending


def _op_names(pending: PendingEffect) -> set[str]:
    return {str(o.get("op") or "") for o in pending.ops}


def _needs_order(ready: list[tuple[dict[str, Any], PendingEffect]]) -> bool:
    if len({(e["card_id"], p.summary) for e, p in ready}) < 2:
        return False
    return any(p.uncertain or not _op_names(p) <= _QUIET_OPS for _, p in ready)


def _first_quiet(ready: list[tuple[dict[str, Any], PendingEffect]]) -> tuple[dict[str, Any], PendingEffect] | None:
    return next(((e, p) for e, p in ready if not p.uncertain and _op_names(p) <= _FIRST_OPS), None)


def _run(state: MatchState, entry: dict[str, Any], pending: PendingEffect, catalog: CatalogFn) -> None:
    from battle.engine import _execute_pending_effect
    from battle.rules.checkpoints import rule_process

    state.trigger_queue = [e for e in state.trigger_queue if e["id"] != entry["id"]]
    state.trigger_batch += 1
    _execute_pending_effect(state, pending, catalog)
    if not _interactive(state):
        rule_process(state)


def drain(state: MatchState, catalog: CatalogFn) -> bool:
    """Activate waiting effects in order. True if the game now waits for a player."""
    while state.trigger_queue and state.status == "playing" and not busy(state):
        batch = min(e["batch"] for e in state.trigger_queue)
        group = [e for e in state.trigger_queue if e["batch"] == batch]
        seat = state.turn_seat if any(e["seat"] == state.turn_seat for e in group) else state.other(state.turn_seat)
        group = [e for e in group if e["seat"] == seat]
        ready = [(e, p) for e in group if (p := _ready(state, e, catalog)) is not None]
        if not ready:
            gone = {e["id"] for e in group}
            state.trigger_queue = [e for e in state.trigger_queue if e["id"] not in gone]
            continue
        pick = _first_quiet(ready) if len(ready) > 1 else ready[0]
        if pick is None:
            if _needs_order(ready):
                _ask_order(state, seat, ready)
                break
            pick = ready[0]
        _run(state, *pick, catalog)
    if state.status != "playing":
        state.trigger_queue = []
    return _interactive(state)


def _ask_order(state: MatchState, seat: int, ready: list[tuple[dict[str, Any], PendingEffect]]) -> None:
    labels: dict[str, str] = {}
    for e, p in ready:
        labels[f"trg:{e['id']}"] = f"{e['card_id']}: {p.summary}"[:240]
    state.pending_choice = PendingChoice(
        seat=seat,
        card_id=str(ready[0][0]["card_id"]),
        source_iid=str(ready[0][0]["iid"]),
        target_kind="effect_option",
        options=list(labels),
        optional=False,
        summary="Choose which effect to activate first",
        purpose=ORDER_PURPOSE,
        option_labels=labels,
        controller_seat=seat,
    )
    state.add_log("play.log.choice_offer", name=state.player(seat).username)


def resolve_order_choice(state: MatchState, token: str, catalog: CatalogFn) -> None:
    """The player picked which waiting effect goes first; the rest follow (asking again if needed)."""
    entry = next((e for e in state.trigger_queue if f"trg:{e['id']}" == token), None)
    if entry is not None:
        pending = _ready(state, entry, catalog)
        if pending is not None:
            _run(state, entry, pending, catalog)
        else:
            state.trigger_queue = [e for e in state.trigger_queue if e["id"] != entry["id"]]
    drain(state, catalog)
