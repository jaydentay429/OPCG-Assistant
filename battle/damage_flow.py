"""Damage to a Leader, scripts mode (comprehensive rules 7-1-4, 8-6-2).

Damage is dealt one point at a time. Only the Life card's own [Trigger] may activate in between; every
other effect the damage triggers waits in the trigger queue until all of it has been dealt (Q&A OP11-102,
OP13-002, OP03-040). An effect's damage works the same way (Q&A EB03-055).

``state.damage_flow`` is set while damage is being dealt:
  seat (who takes it), dealer, hits (still to deal), banish, by_attack, taken (a Life card was taken),
  asked (「trash this Character instead」 was offered), hooked (watchers already triggered by this damage),
  park (the [Trigger] card that goes to the trash / hand once its effect is finished),
  rest (ops of the effect that dealt it), outer (damage this one interrupted).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from battle.state import MatchState, PendingEffect, PendingTrigger, new_iid

CatalogFn = Callable[[str], dict[str, Any]]


def start(
    state: MatchState, seat: int, hits: int, catalog: CatalogFn, *, dealer: int, banish: bool = False, by_attack: bool = False,
    rest: list[dict[str, Any]] | None = None,
) -> bool:
    """Deal ``hits`` damage to ``seat``'s Leader. True if it paused; ``rest`` then runs when it is finished."""
    flow = {
        "seat": seat, "dealer": dealer, "hits": hits, "banish": banish, "by_attack": by_attack, "taken": False, "dealt": 0,
        "asked": False, "hooked": [], "park": None, "rest": [], "outer": state.damage_flow,
    }
    state.damage_flow = flow
    if _deal(state, catalog):
        flow["rest"] = list(rest or [])
        return True
    return False


def resume(state: MatchState, catalog: CatalogFn) -> None:
    """Continue after a [Trigger] / replacement was settled, then run the rest of the effect that dealt the damage."""
    flow = state.damage_flow
    if flow is None or _deal(state, catalog):
        return
    if flow["rest"] and state.status == "playing":
        from battle.effects import apply_ops

        for line in apply_ops(state, int(flow["dealer"]), flow["rest"], catalog):
            state.add_log(line)


def depth(state: MatchState) -> int:
    """How many damage processes are nested right now (a [Trigger] can deal damage itself)."""
    n, flow = 0, state.damage_flow
    while flow is not None:
        n, flow = n + 1, flow["outer"]
    return n


def cancel(state: MatchState) -> None:
    """The damage was replaced: none of what is left is dealt (Q&A EB05-052)."""
    if state.damage_flow is not None:
        state.damage_flow["hits"] = 0


def _park_trigger_card(state: MatchState, flow: dict[str, Any]) -> None:
    park, flow["park"] = flow["park"], None
    if park:
        player = state.player(int(flow["seat"]))
        (player.hand if park["to_hand"] else player.trash).append(park["card_id"])


def _deal(state: MatchState, catalog: CatalogFn) -> bool:
    """Deal the remaining points. True if waiting for a player."""
    from battle.effects import card_has_trigger
    from battle.engine import (
        _life_card_to_hand,
        _offer_replace_life_damage,
        face_up_life_goes_to_deck,
        resolve_trigger_ops,
    )
    from battle.rules.checkpoints import mark_pending_defeat, rule_process

    flow = state.damage_flow
    assert flow is not None
    _park_trigger_card(state, flow)
    seat, player = int(flow["seat"]), state.player(int(flow["seat"]))
    while flow["hits"] > 0 and state.status == "playing":
        if not flow["asked"]:
            flow["asked"] = True
            if _offer_replace_life_damage(state, seat, catalog, banish=flow["banish"], remaining_hits=0):
                return True
        if not player.life:
            flow["hits"] = 0
            if not flow["taken"]:
                # 1-2-1-1-1; a second point is only dealt while Life is left (FAQ Q36 / Q400).
                mark_pending_defeat(state, seat, "play.log.damage_at_zero", name=player.username)
            break
        flow["hits"] -= 1
        flow["taken"] = True
        flow["dealt"] += 1
        card_id = player.life.pop(0)
        face_up = bool(player.life_face.pop(0)) if player.life_face else False
        player.life_face = (list(player.life_face) + [False] * len(player.life))[: len(player.life)]
        _queue_damage_watchers(state, flow, catalog)
        if flow["banish"]:
            player.trash.append(card_id)
            state.add_log("play.log.life_banish", name=player.username, left=len(player.life))
            continue
        info = catalog(card_id)
        if card_has_trigger(info) and not (face_up and face_up_life_goes_to_deck(state, seat, catalog)):
            ops = [{"card_id": card_id, "source_iid": card_id, **op} for op in resolve_trigger_ops(card_id, info)]
            state.pending_trigger = PendingTrigger(
                seat=seat, card_id=card_id, ops=ops, remaining_hits=int(flow["hits"]), banish=False,
                summary=_trigger_summary(card_id), face_up=face_up,
            )
            state.phase = "trigger"
            state.add_log("play.log.trigger_offer", name=player.username, id=card_id)
            state.touch()
            return True
        _life_card_to_hand(state, seat, card_id, face_up, catalog)
        state.add_log("play.log.life_taken", name=player.username, left=len(player.life))
    state.damage_flow = flow["outer"]
    state.player(int(flow["dealer"]))._last_life_damage_dealt = int(flow["dealt"])  # type: ignore[attr-defined]
    rule_process(state)
    return False


def _trigger_summary(card_id: str) -> str:
    from battle.effect_library import lookup_runnable_ability

    ab = lookup_runnable_ability(card_id, "trigger") or {}
    return str(ab.get("summary") or f"Trigger on {card_id}")[:240]


def _queue_damage_watchers(state: MatchState, flow: dict[str, Any], catalog: CatalogFn) -> None:
    """Everything this point of damage triggers. Conditions are read now (Q&A OP05-098); it all waits its turn."""
    from battle.engine import fire_life_leave, fire_on_life_damage

    seat = int(flow["seat"])
    fire_on_life_damage(state, seat, catalog)
    if int(flow["dealer"]) != seat:
        _queue_dealer_watchers(state, flow, catalog)
    fire_life_leave(state, seat, catalog)


def _queue_dealer_watchers(state: MatchState, flow: dict[str, Any], catalog: CatalogFn) -> None:
    """「When this Character's attack deals damage to your opponent's Life」/「When you deal damage to your opponent's
    Life」(OP03-040/041/043/047/051): once per attack, also with [Double Attack] (Q&A OP03-043)."""
    from battle import trigger_queue
    from battle.effect_library import (
        ability_is_runnable,
        ability_needs_confirm,
        get_abilities,
    )
    from battle.engine import _ability_board_conditions_ok, effects_negated_now

    dealer = int(flow["dealer"])
    p = state.player(dealer)
    attacker = str(state.attack.attacker_iid) if flow["by_attack"] and state.attack is not None else ""
    sources = [("leader", p.leader_card_id, int(p.leader_don or 0))]
    sources.extend((c.iid, c.card_id, int(c.don_attached or 0)) for c in p.characters)
    for src, cid, don in sources:
        if effects_negated_now(state, dealer, src, catalog):
            continue
        for ab in get_abilities(cid, "your_turn"):
            ton = str(ab.get("trigger_on") or "")
            if ton not in {"own_attack_dealt_damage", "you_dealt_damage"} or not ability_is_runnable(ab):
                continue
            if (ton == "own_attack_dealt_damage" and attacker != src) or f"{src}|{ton}" in flow["hooked"]:
                continue
            if state.turn_seat != dealer or not _ability_board_conditions_ok(state, dealer, ab, catalog, don_attached=don, source_iid=src):
                continue
            flow["hooked"].append(f"{src}|{ton}")
            ops = [{**o, "source_iid": src, "card_id": cid} for o in ab.get("ops") or [] if isinstance(o, dict)]
            trigger_queue.push_effect(
                state,
                PendingEffect(
                    effect_id=new_iid("fx"), seat=dealer, card_id=cid, source_iid=src, summary=str(ab.get("summary") or ton)[:240],
                    ops=ops, uncertain=ability_needs_confirm(ab, catalog(cid) or {}), once=bool(ab.get("once")),
                ),
            )


def resolve_trigger(state: MatchState, seat: int, accept: bool, catalog: CatalogFn) -> dict[str, Any]:
    """The player answered 「Activate this [Trigger]?」."""
    from battle.effect_library import lookup_runnable_ability
    from battle.effects import apply_ops
    from battle.engine import (
        _ability_board_conditions_ok,
        _fire_trigger_activation_watchers,
        _life_card_to_hand,
    )

    pending, flow = state.pending_trigger, state.damage_flow
    if pending is None or pending.seat != seat:
        return {"ok": False, "error": "No pending Trigger."}
    player, card_id = state.player(seat), pending.card_id
    state.pending_trigger = None
    state.phase = "main"
    if not accept:
        _life_card_to_hand(state, seat, card_id, pending.face_up, catalog)
        state.add_log("play.log.trigger_no", name=player.username, id=card_id)
        return {"ok": True}
    state.add_log("play.log.trigger_yes", name=player.username, id=card_id)
    ops = [{"card_id": card_id, "source_iid": card_id, **o} for o in pending.ops or [] if isinstance(o, dict)]
    # 「[Trigger] If your Leader ...」: the card is still revealed and trashed when the condition fails.
    if not _ability_board_conditions_ok(state, seat, lookup_runnable_ability(card_id, "trigger") or {}, catalog):
        ops = []
    state.trigger_hold += 1
    try:
        # Watchers must be on the field when the [Trigger] activates (Q&A OP13-106).
        _fire_trigger_activation_watchers(state, seat, catalog)
        if flow is None or any(o.get("self_card") for o in ops):
            # 「Play this card」 finds it in the trash.
            player.trash.append(card_id)
        else:
            # It is not in the trash while its [Trigger] resolves (Q&A OP15-079 / OP15-097).
            flow["park"] = {"card_id": card_id, "to_hand": any(o.get("op") == "trigger_card_to_hand" for o in ops)}
        for line in apply_ops(state, seat, ops, catalog) if ops else []:
            state.add_log(line)
    finally:
        state.trigger_hold -= 1
    return {"ok": True}
