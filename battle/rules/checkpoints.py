"""Chapter 9 rule-processing checkpoints and combat integrity helpers."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from battle.state import MatchState


def set_loser(state: MatchState, loser_seat: int, reason_key: str, **params: Any) -> None:
    """Apply immediate loss (also used by concede 1-2-3)."""
    if state.status != "playing":
        return
    state.winner_seat = state.other(loser_seat)
    state.status = "finished"
    state.phase = "gameover"
    state.end_phase_step = None
    state.attack = None
    state.pending_trigger = None
    state.trigger_resume = None
    state.pending_effect = None
    state.pending_search = None
    state.pending_choice = None
    state.add_log(reason_key, **params)
    state.add_log("play.log.wins", name=state.player(state.winner_seat).username)
    state.touch()


def set_draw(state: MatchState, reason_key: str) -> None:
    """Both players lose at the same time (1-2-1-1, Q1324): nobody wins."""
    if state.status != "playing":
        return
    set_loser(state, 0, reason_key, name=state.player(0).username)
    state.log.pop()  # the 「wins」 line
    state.winner_seat = None
    state.add_log("play.log.draw_game")
    state.touch()


def mark_pending_defeat(state: MatchState, seat: int, reason_key: str, **params: Any) -> None:
    """Record that seat meets a defeat condition (applied at next rule_process)."""
    if state.status != "playing":
        return
    flags = getattr(state, "pending_defeats", None)
    if flags is None:
        state.pending_defeats = {}
        flags = state.pending_defeats
    flags[int(seat)] = {"key": reason_key, "params": dict(params)}


def concede(state: MatchState, seat: int) -> dict[str, Any]:
    """1-2-3: player concedes and loses immediately."""
    if state.status != "playing":
        return {"ok": False, "error": "Match is not in progress."}
    if seat not in (0, 1):
        return {"ok": False, "error": "Invalid seat."}
    set_loser(state, seat, "play.log.concedes", name=state.player(seat).username)
    return {"ok": True}


def deckout_deferred(state: MatchState, seat: int) -> bool:
    """Leader rule 「you do not lose when your deck has 0 cards」(OP15-022)."""
    from battle.effect_library import get_abilities

    player = state.player(seat)
    lead = player.leader_card_id
    if not lead or player.leader_effects_negated or player.leader_effects_negated_until_end:
        # Negated: the usual rule applies again (Q1304).
        return False
    return any(
        isinstance(o, dict) and o.get("op") == "rule_deckout_end_of_turn"
        for ab in get_abilities(lead)
        for o in (ab.get("ops") or [])
    )


def deckout_wins(state: MatchState, seat: int) -> bool:
    """Leader rule 「When your deck is reduced to 0, you win the game instead of losing」(OP03-040)."""
    from battle.effect_library import get_abilities

    lead = state.player(seat).leader_card_id
    return bool(lead) and any(
        isinstance(o, dict) and o.get("op") == "rule_deckout_win"
        for ab in get_abilities(lead)
        for o in (ab.get("ops") or [])
    )


def end_of_turn_deckout(state: MatchState) -> None:
    """「You lose at the end of the turn in which your deck becomes 0 cards」(even if refilled)."""
    out = [p for p in state.players if getattr(p, "deck_zero_this_turn", False)]
    for player in out:
        player.deck_zero_this_turn = False
    if len(out) == 2:
        set_draw(state, "play.log.decks_out")
    elif out:
        set_loser(state, out[0].seat, "play.log.decks_out", name=out[0].username)


def rule_process(state: MatchState) -> None:
    """
    9-1 / 9-2: apply pending defeats and check deck-empty defeat conditions.
    Life-at-0 + Leader damage is usually marked when damage is dealt.
    """
    if state.status != "playing":
        return
    # Deck empty (1-2-1-1-2). Ignore while a seat is mid-search: revealed cards
    # are held out of the deck until the search finishes (order / trash rest).
    for seat, player in enumerate(state.players):
        if not player.deck:
            pending = state.pending_search
            if pending and pending.seat == seat and (pending.revealed or pending.bottom_order):
                continue
            if deckout_wins(state, seat):
                set_loser(state, state.other(seat), "play.log.decks_out_win", name=player.username)
                return
            if deckout_deferred(state, seat):
                player.deck_zero_this_turn = True
                continue
            mark_pending_defeat(state, seat, "play.log.decks_out", name=player.username)
    flags = getattr(state, "pending_defeats", None) or {}
    for seat in list(flags.keys()):
        info = flags.get(seat) or {}
        if str(info.get("key") or "") == "play.log.decks_out" and deckout_wins(state, int(seat)):
            set_loser(state, state.other(int(seat)), "play.log.decks_out_win", name=state.player(int(seat)).username)
            return
        if str(info.get("key") or "") == "play.log.decks_out" and deckout_deferred(state, int(seat)):
            # OP15-022: no loss at 0 cards; the loss comes at the end of this turn.
            state.player(int(seat)).deck_zero_this_turn = True
            flags.pop(seat, None)
    if not flags:
        return
    if len([s for s in flags if flags[s]]) == 2:
        set_draw(state, str((flags.get(0) or flags.get("0") or {}).get("key") or "play.log.decks_out"))
        return
    for seat in sorted(flags.keys()):
        if state.status != "playing":
            return
        info = flags.get(seat)
        if not info:
            continue
        set_loser(state, int(seat), str(info.get("key") or "play.log.decks_out"), **(info.get("params") or {}))
        return


def combatants_present(state: MatchState) -> bool:
    """
    7-1-3-1-3: after Counter step, attacker and the attack target must still be
    on the field (Leader always 'present'; Character must still be in characters).
    """
    attack = state.attack
    if not attack:
        return False
    atk_seat = attack.attacker_seat
    def_seat = state.other(atk_seat)
    attacker = state.player(atk_seat)
    defender = state.player(def_seat)

    if attack.attacker_iid == "leader":
        pass  # Leader cannot leave leader area in this engine
    else:
        if not any(c.iid == attack.attacker_iid for c in attacker.characters):
            return False

    target_iid = attack.blocker_iid or attack.target_iid
    if target_iid == "leader":
        return True
    return any(c.iid == target_iid for c in defender.characters)


def cancel_battle(state: MatchState, reason_key: str = "play.log.battle_cancelled") -> None:
    """Clear pending attack without dealing damage (7-1-3-1-3)."""
    if state.attack:
        state.add_log(reason_key)
    state.attack = None
    if state.status == "playing" and state.phase in {"block", "counter", "trigger"}:
        state.phase = "main"
    state.touch()
