from __future__ import annotations

import functools
import random
import re
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from typing import Any, Callable

from battle.card_scripts import scripts_mode as _cs_scripts_mode
from battle.effects import (
    apply_ops,
    card_has_trigger,
    card_type_of,
    detect_keywords,
    event_playable_in_main,
    has_activate_main,
    has_banish,
    has_blocker,
    has_blockerless,
    has_counter_timing,
    has_double_attack,
    has_main_timing,
    has_rush,
    has_rush_character,
    live_keywords,
    max_deck_copies,
    normalize_colors,
)
from battle.effect_library import (
    ability_needs_confirm,
    ensure_loaded,
    resolve_ability,
    resolve_activate_spec,
    resolve_trigger_ops,
)
from official_restriction import official_restriction_error
from battle.rules.checkpoints import (
    cancel_battle,
    combatants_present,
    concede as rules_concede,
    mark_pending_defeat,
    rule_process,
    set_loser as rules_set_loser,
)
from battle.rules import timings as rule_timings
from battle.trigger_queue import ORDER_PURPOSE
from battle.state import (
    CardInst,
    MatchState,
    PendingAttack,
    PendingChoice,
    PendingEffect,
    PendingSearch,
    PendingTrigger,
    PlayerState,
    new_iid,
)

CatalogFn = Callable[[str], dict[str, Any]]
LlmFn = Callable[[str], str] | None


def _to_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or value == "" or str(value).strip() in {"-", "—", "－"}:
            return default
        return int(str(value).strip().split()[0].replace(",", ""))
    except (TypeError, ValueError):
        return default


def printed_power(info: dict[str, Any]) -> int:
    return _to_int(info.get("power"), 0)


def printed_cost(info: dict[str, Any]) -> int:
    return max(0, _to_int(info.get("cost"), 0))


def printed_counter(info: dict[str, Any]) -> int:
    return max(0, _to_int(info.get("counter"), 0))


def effective_counter(state: MatchState, seat: int, card_id: str, catalog: CatalogFn) -> int:
    """Printed Counter, rewritten by in-play ``hand_counter`` auras (become +N)."""
    info = catalog(card_id)
    base = printed_counter(info)
    best = base
    try:
        from battle.effect_library import ability_is_runnable, get_abilities

        player = state.player(seat)
        sources: list[tuple[str, int]] = [(player.leader_card_id, int(player.leader_don or 0))]
        sources.extend((c.card_id, int(c.don_attached or 0)) for c in player.characters)
        sources.extend((s.card_id, 0) for s in player.stages)
        if card_id in player.hand and not any(c.card_id == card_id for c in player.characters):
            sources.append((card_id, 0))
        for src_cid, don in sources:
            if not src_cid:
                continue
            if src_cid in player.hand and src_cid != card_id:
                continue
            for ability in get_abilities(src_cid, "hand_cost"):
                if not ability_is_runnable(ability):
                    continue
                ops = [o for o in (ability.get("ops") or []) if o.get("op") == "hand_counter"]
                if not ops:
                    continue
                if not _ability_board_conditions_ok(
                    state, seat, ability, catalog, don_attached=don
                ):
                    continue
                for op in ops:
                    if op.get("self_only") and src_cid != card_id:
                        # 「this card in your hand has a +2000 Counter」(OP17-118): only itself, only from hand.
                        continue
                    want_type = str(op.get("card_type") or "character").strip().lower()
                    if want_type and card_type_of(info) != want_type:
                        continue
                    pow_v = printed_power(info)
                    if op.get("power_eq") is not None and pow_v != int(op["power_eq"]):
                        continue
                    if op.get("power_gte") is not None and pow_v < int(op["power_gte"]):
                        continue
                    if op.get("power_lte") is not None and pow_v > int(op["power_lte"]):
                        continue
                    if op.get("require_no_counter") and base > 0:
                        continue
                    if op.get("trait_contains") and not _info_has_trait(info, str(op["trait_contains"])):
                        # 「All of your {Land of Wano} type Character cards without a Counter」(EB01-001).
                        continue
                    amt = int(op.get("amount") or 0)
                    if op.get("add"):
                        best = max(best, base + amt)
                    else:
                        # 「變更成反擊+N」replaces the printed Counter.
                        best = max(best, amt)
    except Exception:
        return base
    return max(0, best)


def live_leader_keywords(state: MatchState, seat: int, catalog: CatalogFn) -> list[str]:
    """Innate Leader keywords plus this-turn grants and board your_turn/opponent_turn auras."""
    player = state.player(seat)
    info = catalog(player.leader_card_id) if player.leader_card_id else {}
    keys = [k for k in detect_keywords(info) if k != "trigger"]
    for k in player.leader_turn_keywords or []:
        if k and k not in keys:
            keys.append(k)
    for e in player.leader_keywords_until_end or []:
        k = str(e.get("keyword") or "")
        if k and k not in keys:
            keys.append(k)
    try:
        from battle.effect_library import ability_is_runnable, get_abilities

        my_turn = state.turn_seat == seat
        want = {"blocker", "rush", "rush_character", "double_attack", "banish", "blockerless"}
        missing = [k for k in want if k not in keys]
        if not missing:
            return keys
        sources: list[tuple[str, str, int]] = [
            ("leader", player.leader_card_id, int(player.leader_don or 0)),
            *[(c.iid, c.card_id, int(c.don_attached or 0)) for c in player.characters],
            *[(s.iid, s.card_id, 0) for s in player.stages],
        ]
        for src_iid, cid, don in sources:
            if not cid:
                continue
            for timing in ("your_turn", "opponent_turn"):
                if timing == "your_turn" and not my_turn:
                    continue
                if timing == "opponent_turn" and my_turn:
                    continue
                for ability in get_abilities(cid, timing):
                    if not ability_is_runnable(ability):
                        continue
                    if not _ability_board_conditions_ok(
                        state, seat, ability, catalog, don_attached=don, source_iid=src_iid
                    ):
                        continue
                    for o in ability.get("ops") or []:
                        if str(o.get("op") or "") != "grant_keyword":
                            continue
                        tk = str(o.get("target_kind") or "").strip().lower()
                        if tk not in {"leader", "own_leader"}:
                            continue
                        kw = str(o.get("keyword") or "").strip().lower()
                        if kw in missing and kw not in keys:
                            keys.append(kw)
                            missing = [k for k in missing if k != kw]
                            if not missing:
                                return keys
    except Exception:
        pass
    return keys


def leader_life_value(info: dict[str, Any]) -> int:
    life = _to_int(info.get("life"), 0)
    if life > 0:
        return min(10, life)
    return 5


def expand_deck(cards: dict[str, int]) -> list[str]:
    out: list[str] = []
    for cid, qty in (cards or {}).items():
        n = max(0, int(qty or 0))
        out.extend([cid] * n)
    return out


def deck_has_ranked_banned_cards(
    leader_id: str,
    cards: dict[str, int],
    *,
    on_date: date | None = None,
) -> list[str]:
    """Sorted card ids blocked in ranked play because effect data is missing."""
    from battle.set_legality import ranked_blocked_card_ids

    return ranked_blocked_card_ids(leader_id, cards, on_date=on_date)


def ranked_deck_ban_error(
    leader_id: str,
    cards: dict[str, int],
    *,
    on_date: date | None = None,
) -> str | None:
    """Human-readable ranked ban error, or None if the deck is ranked-legal.

    Scheduled sets still need runnable effect data. Release dates do not block.
    Official banned cards and banned pairs from ``official_restriction`` are
    rejected here as well.
    """
    from battle.set_legality import ranked_set_legality_error

    parts: list[str] = []
    official = official_restriction_error(leader_id, cards, lang="en", on_date=on_date)
    if official:
        parts.append(official)
    set_error = ranked_set_legality_error(leader_id, cards, on_date=on_date)
    if set_error:
        parts.append(set_error)
    if not parts:
        return None
    return " ".join(parts)


def validate_battle_deck(leader_id: str, cards: dict[str, int], catalog: CatalogFn) -> str | None:
    if not leader_id:
        return "Deck needs a Leader."
    leader = catalog(leader_id)
    if not leader or card_type_of(leader) != "leader":
        return "Invalid Leader."
    ban_event_cost_gte: int | None = None
    ban_cost_gte: int | None = None
    only_trait = ""
    try:
        from battle.effect_library import get_abilities, get_card_entry

        entry = get_card_entry(leader_id) or {}
        if entry.get("deck_ban_event_cost_gte") is not None:
            ban_event_cost_gte = int(entry["deck_ban_event_cost_gte"])
        if entry.get("deck_ban_cost_gte") is not None:
            # 「you cannot include cards with a cost of N or more in your deck」(OP12-001): printed cost (Q&A).
            ban_cost_gte = int(entry["deck_ban_cost_gte"])
        only_trait = str(entry.get("deck_only_trait") or "")
        for ab in get_abilities(leader_id):
            if ab.get("deck_ban_event_cost_gte") is not None:
                ban_event_cost_gte = int(ab["deck_ban_event_cost_gte"])
            for op in ab.get("ops") or []:
                if op.get("op") == "rule_ban_events_cost_gte":
                    ban_event_cost_gte = int(op.get("cost_gte") or 2)
    except Exception:
        ban_event_cost_gte = None
    total = 0
    leader_colors = normalize_colors(leader.get("colors_en") or leader.get("colors"))
    for cid, qty in cards.items():
        n = int(qty or 0)
        if n <= 0:
            continue
        info = catalog(cid)
        if not info:
            return f"Unknown card {cid}."
        limit = max_deck_copies(info)
        if n > limit:
            return f"{cid} exceeds the {limit}-copy limit."
        total += n
        if card_type_of(info) == "leader":
            return "Main deck cannot include Leaders."
        if ban_cost_gte is not None and printed_cost(info) >= ban_cost_gte:
            return f"{cid}: Leader forbids cards with cost ≥{ban_cost_gte}."
        if only_trait and not _info_has_trait(info, only_trait):
            return f"{cid}: Leader only allows {{{only_trait}}} type cards."
        if ban_event_cost_gte is not None and card_type_of(info) == "event":
            if printed_cost(info) >= int(ban_event_cost_gte):
                return f"{cid}: Leader forbids Events with cost ≥{ban_event_cost_gte}."
        card_colors = normalize_colors(info.get("colors_en") or info.get("colors"))
        if leader_colors and card_colors and leader_colors.isdisjoint(card_colors):
            return f"{cid} does not match Leader colors."
    if total != 50:
        return "Main deck must contain exactly 50 cards."
    return None


def start_match(
    room_code: str,
    p0: dict[str, Any],
    p1: dict[str, Any],
    catalog: CatalogFn,
    rng: random.Random | None = None,
) -> MatchState:
    """
    Setup per 5-2-1:
      draw 5 → mulligan (first then second) → place Life → first player's turn.
    """
    rng = rng or random.Random()
    seed = rng.randrange(1, 2**31 - 1)
    rng = random.Random(seed)
    first = 0 if rng.random() < 0.5 else 1
    players: list[PlayerState] = []
    start_effects = _cs_scripts_mode() and any(_game_start_ops(str(p["leader_card_id"])) for p in (p0, p1))
    for seat, spec in enumerate((p0, p1)):
        leader_id = str(spec["leader_card_id"])
        deck = expand_deck(spec["cards"])
        rng.shuffle(deck)
        # 5-2-1-6: opening hand only — Life is placed AFTER mulligan (5-2-1-7)
        hand = [] if start_effects else [deck.pop(0) for _ in range(min(5, len(deck)))]
        players.append(
            PlayerState(
                seat=seat,
                user_id=str(spec["user_id"]),
                username=str(spec.get("username") or f"P{seat + 1}"),
                is_ai=bool(spec.get("is_ai")),
                leader_card_id=leader_id,
                deck=deck,
                hand=hand,
                don_deck_size=_leader_don_deck_size(leader_id),
            )
        )
    state = MatchState(
        room_code=room_code,
        status="playing",
        phase="mulligan",
        turn_seat=first,
        first_seat=first,
        turn_number=1,
        players=players,
        mulligan_seat=first,
        rng_seed=seed,
    )
    if start_effects:
        state.mulligan_seat = None
        state.setup_seats = [first, state.other(first)]
        _advance(state, catalog)
        return state
    state.add_log("play.log.first_mulligan", name=state.player(first).username)
    return state


def _game_start_ops(leader_id: str) -> list[dict[str, Any]]:
    """「at the start of the game, play up to 1 {X} type Stage card from your deck」(OP13-079)."""
    from battle.effect_library import get_abilities

    return [
        {**op, "source_iid": "leader", "card_id": leader_id}
        for ab in get_abilities(leader_id, "on_game_start")
        for op in ab.get("ops") or []
        if op.get("op") == "play_from_hand"
    ]


def _advance_setup(state: MatchState, catalog: CatalogFn) -> None:
    """Before the opening hands (Q1065): each player's 「start of the game」 effects, first player first."""
    while state.setup_seats and not _pending_interactive(state):
        seat = state.setup_seats.pop(0)
        for line in apply_ops(state, seat, _game_start_ops(state.player(seat).leader_card_id), catalog):
            state.add_log(line)
    if state.setup_seats or _pending_interactive(state):
        return
    for player in state.players:
        player.hand = [player.deck.pop(0) for _ in range(min(5, len(player.deck)))]
    state.mulligan_seat = state.first_seat
    state.add_log("play.log.first_mulligan", name=state.player(state.first_seat).username)


def _rng(state: MatchState) -> random.Random:
    # Derive a working RNG; advance seed so reshuffles differ
    state.rng_seed = (state.rng_seed * 1103515245 + 12345) & 0x7FFFFFFF
    return random.Random(state.rng_seed)


def _place_life(state: MatchState, catalog: CatalogFn) -> None:
    """5-2-1-7: top-of-deck card becomes bottom of Life; damage peels from Life top."""
    for player in state.players:
        info = catalog(player.leader_card_id)
        n = leader_life_value(info)
        taken: list[str] = []
        for _ in range(min(n, len(player.deck))):
            taken.append(player.deck.pop(0))
        # taken[0] was deck top → Life bottom; reverse so life[0] is Life top
        player.life = list(reversed(taken))
        state.add_log("play.log.sets_life", name=player.username, n=len(player.life))


def _finish_mulligan_and_start(state: MatchState, catalog: CatalogFn) -> None:
    _place_life(state, catalog)
    state.mulligan_seat = None
    state.add_log("play.log.starts_turn1", name=state.player(state.first_seat).username)
    _begin_turn(state, state.first_seat, catalog)


def _clear_once_per_turn_flags(player: PlayerState) -> None:
    """【每回合1次】is once during the current turn, not once until the owner's refresh.

    Dual-timing leaders (e.g. OP17-058 [When Attacking]/[On Opponent's Attack]) must
    be usable again on the opponent's turn after firing on the owner's attack.
    """
    player.leader_once_used = False
    player.once_tags_used = []
    player.leader_on_opp_ko_used = False
    player.skipped_activate_iids = []
    for ch in player.characters:
        ch.once_used = False
        if hasattr(ch, "on_opp_ko_used"):
            ch.on_opp_ko_used = False
    for stg in player.stages:
        stg.once_used = False


def _static_refresh_locked(state: MatchState, seat: int, catalog: CatalogFn) -> set[str]:
    """Characters of ``seat`` that a continuous effect keeps rested in this Refresh Phase.

    OP05-040 Birdcage: 「all Characters with a cost of 5 or less do not become active in your and your
    opponent's Refresh Phases」 (op ``prevent_refresh`` on a static your_turn/opponent_turn ability).
    """
    from battle.effect_library import get_abilities

    locked: set[str] = set()
    for owner_seat in (0, 1):
        owner = state.player(owner_seat)
        sources = [(s.iid, s.card_id) for s in owner.stages] + [(c.iid, c.card_id) for c in owner.characters]
        for src_iid, cid in sources:
            if effects_negated_now(state, owner_seat, src_iid, catalog):
                continue
            for ab in get_abilities(cid):
                ops = [o for o in (ab.get("ops") or []) if isinstance(o, dict) and o.get("op") == "prevent_refresh"]
                if not ops or not _ability_board_conditions_ok(state, owner_seat, ab, catalog, source_iid=src_iid):
                    continue
                for op in ops:
                    who = str(op.get("target_kind") or "any_character")
                    if who.startswith("own") and owner_seat != seat:
                        continue
                    if who.startswith("opponent") and owner_seat == seat:
                        continue
                    for c in state.player(seat).characters:
                        cost = effective_character_cost(state, seat, c, catalog)
                        if op.get("cost_lte") is not None and cost > int(op["cost_lte"]):
                            continue
                        locked.add(c.iid)
    return locked


def _begin_turn(state: MatchState, seat: int, catalog: CatalogFn) -> None:
    player = state.player(seat)
    # New turn: Once Per Turn + hand-trash flags reset for both seats.
    for p in state.players:
        p.hand_trashed_by_effect_this_turn = False
        p.opp_life_left_this_turn = False
        p.opp_char_koed_this_turn = False
        _clear_once_per_turn_flags(p)
    # 6-2-3: return attached DON!! to cost area as rested
    returned = player.leader_don
    player.leader_don = 0
    for ch in player.characters:
        returned += ch.don_attached
        ch.don_attached = 0
    player.don_rested += returned
    # 6-2-4: rest → active
    if getattr(player, "leader_skip_untap", False):
        player.leader_skip_untap = False
        # Leader remains rested this refresh.
    else:
        player.leader_rested = False
    player.leader_power_mod = 0
    skip = set(player.skip_untap_iids)
    player.skip_untap_iids.clear()
    skip |= _static_refresh_locked(state, seat, catalog)
    for ch in player.characters:
        if ch.iid in skip:
            # Remains rested for this refresh.
            ch.power_mod = 0
            ch.base_power_override = None
            ch.power_override = None
            ch.cannot_be_ko = False
            ch.cannot_be_removed = False
            ch.summoning_sick = False
            continue
        ch.rested = False
        ch.power_mod = 0
        ch.base_power_override = None
        ch.power_override = None
        ch.cannot_be_ko = False
        ch.cannot_be_removed = False
        ch.summoning_sick = False
    for st in player.stages:
        if st.iid in skip:
            st.once_used = False
            continue
        st.rested = False
        st.once_used = False
    skip_don = max(0, int(getattr(player, "skip_untap_don", 0) or 0))
    player.skip_untap_don = 0
    keep_don = min(skip_don, int(player.don_rested or 0))
    player.don_active += max(0, int(player.don_rested or 0) - keep_don)
    player.don_rested = keep_don
    player.replace_battle_ko = False
    player.cannot_take_life = False
    player.attack_active_iids.clear()
    player.attacked_this_turn_iids.clear()
    player.deny_blocker.clear()
    state.phase = "main"
    if _cs_scripts_mode() and _fire_pre_draw_turn_start(state, seat, catalog):
        state.deferred_turn_finish = seat
        state.touch()
        return
    _finish_begin_turn(state, seat, catalog)


def _fire_pre_draw_turn_start(state: MatchState, seat: int, catalog: CatalogFn) -> bool:
    """「This effect can be activated at the start of your turn」(OP11-040) resolves in the Refresh Phase,
    before the draw (Q&A). Returns True when it paused on a choice."""
    from battle.effect_library import ability_is_runnable, get_abilities

    player = state.player(seat)
    if effects_negated_now(state, seat, "leader", catalog):
        return False
    for ab in get_abilities(player.leader_card_id):
        if not ab.get("pre_draw") or not ability_is_runnable(ab):
            continue
        if not _ability_board_conditions_ok(state, seat, ab, catalog, don_attached=int(player.leader_don or 0), source_iid="leader"):
            continue
        ops = [dict(o, source_iid="leader", card_id=player.leader_card_id) for o in ab.get("ops") or [] if isinstance(o, dict)]
        pending = PendingEffect(
            effect_id=new_iid("fx"),
            seat=seat,
            card_id=player.leader_card_id,
            source_iid="leader",
            summary=str(ab.get("summary") or "turn_start")[:240],
            ops=ops,
            uncertain=False,
        )
        if ab.get("optional"):
            state.pending_effect = pending
            return True
        _run_pending_effect(state, pending, catalog)
        return _pending_interactive(state)
    return False


def _finish_begin_turn(state: MatchState, seat: int, catalog: CatalogFn) -> None:
    player = state.player(seat)
    # Draw (6-3-1)
    is_first_turn = player.turns_completed == 0
    is_first_player_turn_one = is_first_turn and seat == state.first_seat
    if not is_first_player_turn_one:
        from battle.rules.checkpoints import deckout_deferred

        if not player.deck and deckout_deferred(state, seat):
            player.deck_zero_this_turn = True
        elif not player.deck:
            mark_pending_defeat(state, seat, "play.log.decks_out", name=player.username)
            rule_process(state)
            return
        else:
            player.hand.append(player.deck.pop(0))
        if not player.deck:
            mark_pending_defeat(state, seat, "play.log.decks_out", name=player.username)
    # DON!! (6-4-1 / 6-4-2 / 6-4-3)
    gain = 1 if is_first_player_turn_one else 2
    room = don_deck_room(player)
    gain = min(gain, room)
    had_don = int(player.don_given or 0) > 0
    player.don_given += gain
    player.don_active += gain
    state.phase = "main"
    state.attack = None
    state.pending_trigger = None
    state.trigger_resume = None
    if is_first_turn:
        state.add_log("play.log.first_turn_no_attack", name=player.username)
    if _cs_scripts_mode():
        state.turn_start_steps = ["turn_start", "rest_don", "main_start"]
        # 「If you have any DON!! cards on your field, 1 DON!! card placed …」: read before placing (Q1044, OP13-003).
        if gain > 0 and had_don:
            _fire_board_timing(state, seat, "on_don_phase", catalog)
        while state.turn_start_steps and state.status == "playing" and not _pending_interactive(state):
            _run_turn_start_step(state, catalog)
        rule_process(state)
        state.touch()
        return
    # After DON!! Phase placement (e.g. OP13-003 auto-attach 1 placed DON!! to Leader).
    if gain > 0:
        _fire_board_timing(state, seat, "on_don_phase", catalog)
    # 6-2-2 / 6-5-1 hooks (automatic timings)
    if not _pending_interactive(state):
        _fire_board_timing(state, seat, rule_timings.TURN_START, catalog)
    if player.rest_don_at_main_start:
        n = min(int(player.rest_don_at_main_start), int(player.don_active or 0))
        player.rest_don_at_main_start = 0
        if n > 0:
            player.don_active -= n
            player.don_rested += n
            state.add_log("play.log.effect_applied", summary="rest_don_at_main_start", n=n)
    if not _pending_interactive(state):
        _fire_board_timing(state, seat, rule_timings.MAIN_START, catalog)
    rule_process(state)
    state.touch()


def _run_turn_start_step(state: MatchState, catalog: CatalogFn) -> None:
    """Scripts mode: next step after the DON!! Phase. One that waits for a player holds back the later ones."""
    step, seat = state.turn_start_steps.pop(0), state.turn_seat
    if step == "turn_start":
        _fire_board_timing(state, seat, rule_timings.TURN_START, catalog)
    elif step == "main_start":
        _fire_board_timing(state, seat, rule_timings.MAIN_START, catalog)
    else:
        player = state.player(seat)
        n = min(int(player.rest_don_at_main_start or 0), int(player.don_active or 0))
        player.rest_don_at_main_start = 0
        if n > 0:
            player.don_active -= n
            player.don_rested += n
            state.add_log("play.log.effect_applied", summary="rest_don_at_main_start", n=n)


def _set_loser(state: MatchState, loser_seat: int, reason_key: str, **params) -> None:
    """Delegate to Ch.9 checkpoint (keeps call sites stable)."""
    rules_set_loser(state, loser_seat, reason_key, **params)


def _pending_interactive(state: MatchState) -> bool:
    return bool(
        state.pending_choice
        or state.pending_search
        or state.pending_effect
        or state.pending_trigger
        or getattr(state, "pending_replace", None)
    )


def _prompt_blocks(state: MatchState) -> bool:
    """Legacy mode stops firing watchers at the first prompt; in scripts mode they all wait in the trigger queue."""
    return _pending_interactive(state) and not _cs_scripts_mode()


def _simultaneous(fn):
    """Scripts mode: everything ``fn`` triggers happened at the same time, so it is queued as one group first.

    The wrapped function returns True when the game now waits for a player.
    """

    @functools.wraps(fn)
    def run(state: MatchState, *args: Any, **kwargs: Any) -> Any:
        if not _cs_scripts_mode():
            return fn(state, *args, **kwargs)
        from battle import trigger_queue

        state.trigger_hold += 1
        try:
            fn(state, *args, **kwargs)
        finally:
            state.trigger_hold -= 1
        catalog = next(a for a in (*args, *kwargs.values()) if callable(a))
        return trigger_queue.drain(state, catalog)

    return run


def _simultaneous_result(fn):
    """``_simultaneous`` for an action handler: keeps its result."""

    @functools.wraps(fn)
    def run(state: MatchState, *args: Any, **kwargs: Any) -> Any:
        state.trigger_hold += 1
        try:
            return fn(state, *args, **kwargs)
        finally:
            state.trigger_hold -= 1

    return run


def _record_event_activated(state: MatchState, seat: int, event_card_id: str, catalog: CatalogFn) -> None:
    """Track printed costs of Events activated this turn (for Lucy-style gates)."""
    info = catalog(event_card_id) or {}
    try:
        cost = int(info.get("cost") if info.get("cost") is not None else info.get("cost_en") or 0)
    except (TypeError, ValueError):
        cost = 0
    player = state.player(seat)
    costs = list(getattr(player, "event_activated_costs", None) or [])
    costs.append(cost)
    player.event_activated_costs = costs


@_simultaneous
def _event_after_effects(state: MatchState, seat: int, cid: str, catalog: CatalogFn, *, start: int = 0) -> None:
    """After an Event resolves: armed draws, own 「when you activate an Event」 watchers, then the opponent's.

    In scripts mode they wait in the trigger queue until the Event itself is finished.
    """
    steps = (
        lambda: _fire_armed_draw_on_event(state, seat, cid, catalog),
        lambda: _fire_board_timing(state, seat, "on_event", catalog),
        lambda: _fire_opp_activation_watchers(state, seat, catalog, kind="event"),
    )
    for i in range(start, len(steps)):
        if state.status != "playing":
            return
        if _prompt_blocks(state):
            return
        steps[i]()


def _fire_armed_draw_on_event(
    state: MatchState,
    seat: int,
    event_card_id: str,
    catalog: CatalogFn,
) -> bool:
    """Lucy-style arm: after Activate Main arm, draw when an Event with printed cost ≥ N is activated."""
    player = state.player(seat)
    rules = list(getattr(player, "draw_on_event_rules", None) or [])
    if not rules or state.status != "playing":
        return False
    info = catalog(event_card_id) or {}
    try:
        cost = int(info.get("cost") if info.get("cost") is not None else info.get("cost_en") or 0)
    except (TypeError, ValueError):
        cost = 0
    from battle.effects import apply_ops

    fired = False
    for rule in rules:
        need = int(rule.get("cost_gte") or 0)
        if cost < need:
            continue
        draw_n = max(1, min(5, int(rule.get("count") or 1)))
        fired = True
        if _cs_scripts_mode():
            pending = PendingEffect(
                effect_id=new_iid("fx"), seat=seat, card_id=player.leader_card_id, source_iid="", summary="draw_on_event",
                ops=[{"op": "draw", "count": draw_n}], uncertain=False,
            )
            _run_pending_effect(state, pending, catalog)
            continue
        logs = apply_ops(state, seat, [{"op": "draw", "count": draw_n}], catalog)
        for line in logs:
            state.add_log(line)
        if _pending_interactive(state) or state.status != "playing":
            break
    return fired


def _resume_board_timing(state: MatchState, catalog: CatalogFn) -> bool:
    """Continue a paused `_fire_board_timing` queue after confirm/choice settles."""
    if state.status == "playing" and not _pending_interactive(state):
        _flush_deferred_play_watchers(state, catalog)
        _try_enter_combat_steps(state, catalog)
    resume = getattr(state, "board_timing_resume", None)
    if not resume or state.status != "playing":
        return False
    if _pending_interactive(state):
        return True
    seat = int(resume.get("seat") or 0)
    timing = str(resume.get("timing") or "")
    remaining = list(resume.get("remaining") or [])
    state.board_timing_resume = None
    if not timing or not remaining:
        return False
    paused = _fire_board_timing(state, seat, timing, catalog, sources=remaining)
    if state.status == "playing" and not _pending_interactive(state):
        _try_enter_combat_steps(state, catalog)
    return paused


def _flush_deferred_play_watchers(state: MatchState, catalog: CatalogFn) -> bool:
    """Fire on_own_play_character watchers delayed by an interactive On Play."""
    pending = getattr(state, "deferred_play_watchers", None)
    if not pending or state.status != "playing" or _pending_interactive(state):
        return False
    state.deferred_play_watchers = None
    if pending.get("on_play_only"):
        seat = int(pending.get("seat") or 0)
        cid = str(pending.get("played_card_id") or "")
        on_play = resolve_ability(
            state, seat, cid, str(pending.get("played_iid") or ""), "on_play", catalog(cid), None,
            allow_llm=False, catalog=catalog,
        )
        if on_play and on_play.ops:
            _run_pending_effect(state, on_play, catalog)
        return _pending_interactive(state)
    return _fire_character_play_watchers(
        state,
        int(pending.get("seat") or 0),
        str(pending.get("played_iid") or ""),
        str(pending.get("played_card_id") or ""),
        catalog,
        from_zone=str(pending.get("from_zone") or "hand"),
        by_character_effect=bool(pending.get("by_character_effect")),
    )


def _after_character_enters(
    state: MatchState,
    seat: int,
    played_iid: str,
    played_card_id: str,
    catalog: CatalogFn,
    *,
    from_zone: str = "hand",
    by_character_effect: bool = False,
) -> None:
    """Apply play-from-zone watchers (e.g. OP16-079 Rush), then the card's On Play.

    Watchers run first so Rush is not skipped when On Play opens a choice/search.
    If On Play is interactive before watchers could run, defer them.
    """
    if _cs_scripts_mode():
        # The [On Play] and every 「when a Character is played」 trigger together: the turn player's first (8-6-1).
        from battle import trigger_queue

        state.trigger_hold += 1
        try:
            trigger_queue.push_timing(state, seat, played_card_id, played_iid, "on_play")
            _fire_character_play_watchers(
                state, seat, played_iid, played_card_id, catalog, from_zone=from_zone, by_character_effect=by_character_effect
            )
        finally:
            state.trigger_hold -= 1
        trigger_queue.drain(state, catalog)
        return
    # Prefer immediate watchers so Rush clears summoning sickness before On Play UI.
    if state.status == "playing" and not _pending_interactive(state):
        paused = _fire_character_play_watchers(
            state,
            seat,
            played_iid,
            played_card_id,
            catalog,
            from_zone=from_zone,
            by_character_effect=by_character_effect,
        )
        if paused and state.status == "playing" and _pending_interactive(state):
            # A watcher (e.g. OP13-100 "when you play a Character") is waiting for its choice/confirm:
            # run the played card's On Play after it settles instead of overwriting the pending effect.
            state.deferred_play_watchers = {
                "seat": seat,
                "played_iid": played_iid,
                "played_card_id": played_card_id,
                "on_play_only": True,
            }
            return
    elif state.status == "playing":
        state.deferred_play_watchers = {
            "seat": seat,
            "played_iid": played_iid,
            "played_card_id": played_card_id,
            "from_zone": from_zone,
            "by_character_effect": by_character_effect,
        }
        return
    if state.status != "playing":
        return
    info = catalog(played_card_id)
    pending = resolve_ability(
        state, seat, played_card_id, played_iid, "on_play", info, None, allow_llm=False, catalog=catalog
    )
    if pending and pending.ops:
        _run_pending_effect(state, pending, catalog)


def _queue_board_timing(
    state: MatchState,
    parts: list[tuple[int, str, str | None, list[tuple[str, str]]]],
    catalog: CatalogFn,
) -> bool:
    """Queue every ability of ``parts`` (seat, timing, trigger_on, sources) as one simultaneous group, then run them."""
    from battle import trigger_queue
    from battle.effect_library import get_abilities_readonly

    for seat, timing, trigger_on, sources in parts:
        for iid, cid in sources:
            abilities = get_abilities_readonly(cid, timing)
            if timing == rule_timings.ON_OPPONENT_ATTACK and abilities:
                # 「[DON!! xN]」 must hold when the attack is declared (Q&A), not only when its turn comes.
                p = state.player(seat)
                don = p.leader_don if iid == "leader" else next((c.don_attached for c in p.characters if c.iid == iid), 0)
                abilities = [a for a in abilities if int(a.get("require_don_attached_gte") or 0) <= int(don or 0)]
            if abilities:
                trigger_queue.push_timing(state, seat, cid, iid, timing, trigger_on=trigger_on)
    return trigger_queue.drain(state, catalog)


def _fire_board_timing(
    state: MatchState,
    seat: int,
    timing: str,
    catalog: CatalogFn,
    sources: list[tuple[str, str]] | None = None,
) -> bool:
    """
    Resolve automatic abilities for Leader / Characters / Stages at `timing`.
    Returns True if the game paused for interactive pending (choice/search/effect).
    """
    if state.status != "playing":
        return False
    player = state.player(seat)
    if sources is None:
        src_list: list[tuple[str, str]] = [("leader", player.leader_card_id)]
        src_list.extend((c.iid, c.card_id) for c in list(player.characters))
        src_list.extend((s.iid, s.card_id) for s in list(player.stages))
    else:
        src_list = list(sources)
    if _cs_scripts_mode():
        return _queue_board_timing(state, [(seat, timing, None, src_list)], catalog)
    for idx, (src_iid, cid) in enumerate(src_list):
        if state.status != "playing":
            return False
        # Source may have left mid-resolution
        if src_iid != "leader":
            if not any(c.iid == src_iid for c in player.characters) and not any(
                s.iid == src_iid for s in player.stages
            ):
                continue
        info = catalog(cid)
        pending = resolve_ability(
            state, seat, cid, src_iid, timing, info, None, allow_llm=False, catalog=catalog
        )
        if not pending or not pending.ops:
            continue
        if any(str(o.get("op") or "") == "unsupported" for o in pending.ops):
            continue
        _run_pending_effect(state, pending, catalog)
        if _pending_interactive(state):
            rest = src_list[idx + 1 :]
            if rest:
                state.board_timing_resume = {
                    "seat": seat,
                    "timing": timing,
                    "remaining": [[a, b] for a, b in rest],
                }
            return True
        rule_process(state)
    return False



@_simultaneous
def _fire_opp_activation_watchers(
    state: MatchState,
    activator_seat: int,
    catalog: CatalogFn,
    *,
    kind: str,
) -> bool:
    """Fire opponent board watchers when activator plays an Event or accepts a Trigger.

    kind: "event" → on_opp_event; "trigger" → on_opp_trigger (+ on_opp_event with also_on_opp_trigger).
    """
    if state.status != "playing":
        return False
    watcher = state.other(activator_seat)
    if kind == "event":
        return _fire_board_timing(state, watcher, "on_opp_event", catalog)
    if kind == "trigger":
        paused = _fire_board_timing(state, watcher, "on_opp_trigger", catalog)
        if paused:
            return True
        # Also fire on_opp_event abilities that opt into Trigger watches (OP11-102).
        from battle.effect_library import get_abilities, ability_is_runnable

        player = state.player(watcher)
        sources: list[tuple[str, str]] = [("leader", player.leader_card_id)]
        sources.extend((c.iid, c.card_id) for c in list(player.characters))
        sources.extend((s.iid, s.card_id) for s in list(player.stages))
        for src_iid, cid in sources:
            if state.status != "playing":
                return False
            if src_iid != "leader":
                if not any(c.iid == src_iid for c in player.characters) and not any(
                    s.iid == src_iid for s in player.stages
                ):
                    continue
            info = catalog(cid)
            for ab in get_abilities(cid, "on_opp_event"):
                if not ability_is_runnable(ab) or not ab.get("also_on_opp_trigger"):
                    continue
                pending = resolve_ability(
                    state, watcher, cid, src_iid, "on_opp_event", info, None, allow_llm=False, catalog=catalog
                )
                if not pending or not pending.ops:
                    continue
                if any(str(o.get("op") or "") == "unsupported" for o in pending.ops):
                    continue
                _run_pending_effect(state, pending, catalog)
                if _prompt_blocks(state):
                    return True
                rule_process(state)
        return False
    return False


def _played_card_gates_ok(
    ability: dict[str, Any],
    played_info: dict[str, Any],
    *,
    from_zone: str | None = None,
    by_character_effect: bool = False,
) -> bool:
    """Ability filters against the Character that just entered the field."""
    from battle.effects import card_has_trigger

    if ability.get("require_played_has_trigger") and not card_has_trigger(played_info):
        return False
    if ability.get("require_played_from_trash") and (from_zone or "").lower() != "trash":
        return False
    if ability.get("require_play_no_base_effect_from_hand"):
        # 「When you play a Character with no base effect from your hand」(OP02-026).
        from battle.effects import has_base_effect

        if (from_zone or "").lower() != "hand" or has_base_effect(played_info):
            return False
    trait = str(ability.get("require_played_trait") or "").strip()
    if trait and not _info_has_trait(played_info, trait):
        return False
    # OP12-081: base cost≥N OR played by a Character effect.
    base_gte = ability.get("require_played_base_cost_gte")
    or_by_char = bool(ability.get("or_played_by_character_effect"))
    if base_gte is not None:
        try:
            base = int(played_info.get("cost") or played_info.get("cost_en") or 99)
        except (TypeError, ValueError):
            base = 99
        ok_cost = base >= int(base_gte)
        if or_by_char:
            if not (ok_cost or by_character_effect):
                return False
        elif not ok_cost:
            return False
    elif ability.get("require_played_by_character_effect") and not by_character_effect:
        return False
    return True


@_simultaneous
def _fire_character_play_watchers(
    state: MatchState,
    seat: int,
    played_iid: str,
    played_card_id: str,
    catalog: CatalogFn,
    *,
    from_zone: str | None = "hand",
    by_character_effect: bool = False,
) -> bool:
    """Fire on_own_play_character / on_opp_play_character / on_opponent_play after a Character enters."""
    if state.status != "playing":
        return False
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.state import PendingEffect, new_iid

    played_info = catalog(played_card_id) or {}

    def _run_flagged(watcher: int, flag: str, timings: tuple[str, ...]) -> bool:
        player = state.player(watcher)
        sources: list[tuple[str, str]] = [("leader", player.leader_card_id)]
        sources.extend((c.iid, c.card_id) for c in list(player.characters))
        sources.extend((s.iid, s.card_id) for s in list(player.stages))
        for src_iid, cid in sources:
            if state.status != "playing":
                return False
            if src_iid == played_iid:
                # The just-played card itself is not a watcher for its own entrance.
                continue
            if src_iid != "leader":
                if not any(c.iid == src_iid for c in player.characters) and not any(
                    s.iid == src_iid for s in player.stages
                ):
                    continue
            info = catalog(cid)
            for timing in timings:
                for ab in get_abilities(cid, timing):
                    if not ability_is_runnable(ab) or not ab.get(flag):
                        continue
                    my_turn = state.turn_seat == watcher
                    if timing == "your_turn" and not my_turn:
                        continue
                    if timing == "opponent_turn" and my_turn:
                        continue
                    if not _played_card_gates_ok(
                        ab,
                        played_info,
                        from_zone=from_zone,
                        by_character_effect=by_character_effect,
                    ):
                        continue
                    don = 0
                    if src_iid == "leader":
                        don = int(player.leader_don or 0)
                    else:
                        inst = next((c for c in player.characters if c.iid == src_iid), None)
                        don = int(inst.don_attached or 0) if inst else 0
                    if not _trigger_gate_ok(
                        state, watcher, ab, catalog, don_attached=don, source_iid=src_iid
                    ):
                        continue
                    if ab.get("once"):
                        if src_iid == "leader" and player.leader_once_used:
                            continue
                        inst = next((c for c in player.characters if c.iid == src_iid), None)
                        if inst is not None and inst.once_used:
                            continue
                        stage = next((s for s in player.stages if s.iid == src_iid), None)
                        if stage is not None and stage.once_used:
                            continue
                    ops = []
                    for o in ab.get("ops") or []:
                        if not isinstance(o, dict):
                            continue
                        oo = dict(o)
                        oo.setdefault("source_iid", src_iid)
                        oo.setdefault("card_id", cid)
                        # OP16-079-class: keyword/buff the Character that just entered.
                        if flag == "on_own_play_character" and oo.get("op") in {
                            "grant_keyword",
                            "buff",
                            "buff_self",
                        }:
                            oo.setdefault("target_iid", played_iid)
                        ops.append(oo)
                    if not ops:
                        continue
                    pending = PendingEffect(
                        cond=ab,
                        effect_id=new_iid("fx"),
                        seat=watcher,
                        card_id=cid,
                        source_iid=src_iid,
                        summary=str(ab.get("summary") or flag)[:240],
                        ops=ops,
                        uncertain=ability_needs_confirm(ab, info),
                        once=bool(ab.get("once")),
                    )
                    _run_pending_effect(state, pending, catalog)
                    if _prompt_blocks(state):
                        return True
                    rule_process(state)
                    break
        return False

    def _run_on_opponent_play_timing(watcher: int) -> bool:
        """Fire timing=on_opponent_play with played-card gates (OP12-081)."""
        player = state.player(watcher)
        sources: list[tuple[str, str]] = [("leader", player.leader_card_id)]
        sources.extend((c.iid, c.card_id) for c in list(player.characters))
        for src_iid, cid in sources:
            if state.status != "playing":
                return False
            if src_iid == played_iid:
                continue
            if src_iid != "leader" and not any(c.iid == src_iid for c in player.characters):
                continue
            info = catalog(cid)
            for ab in get_abilities(cid, "on_opponent_play"):
                if not ability_is_runnable(ab):
                    continue
                if not _played_card_gates_ok(
                    ab,
                    played_info,
                    from_zone=from_zone,
                    by_character_effect=by_character_effect,
                ):
                    continue
                don = int(player.leader_don or 0) if src_iid == "leader" else 0
                if src_iid != "leader":
                    inst = next((c for c in player.characters if c.iid == src_iid), None)
                    don = int(inst.don_attached or 0) if inst else 0
                if not _trigger_gate_ok(
                    state, watcher, ab, catalog, don_attached=don, source_iid=src_iid
                ):
                    continue
                if ab.get("once"):
                    if src_iid == "leader" and player.leader_once_used:
                        continue
                    inst = next((c for c in player.characters if c.iid == src_iid), None)
                    if inst is not None and inst.once_used:
                        continue
                ops = []
                for o in ab.get("ops") or []:
                    if not isinstance(o, dict):
                        continue
                    oo = dict(o)
                    oo.setdefault("source_iid", src_iid)
                    oo.setdefault("card_id", cid)
                    ops.append(oo)
                if not ops:
                    continue
                pending = PendingEffect(
                    cond=ab,
                    effect_id=new_iid("fx"),
                    seat=watcher,
                    card_id=cid,
                    source_iid=src_iid,
                    summary=str(ab.get("summary") or "on_opponent_play")[:240],
                    ops=ops,
                    uncertain=ability_needs_confirm(ab, info),
                    once=bool(ab.get("once")),
                )
                _run_pending_effect(state, pending, catalog)
                if _prompt_blocks(state):
                    return True
                rule_process(state)
                break
        return False

    if _run_flagged(seat, "on_own_play_character", ("your_turn", "opponent_turn", "on_event")):
        return True
    opp = state.other(seat)
    if _run_on_opponent_play_timing(opp):
        return True
    if _run_flagged(opp, "on_opp_play_character", ("your_turn", "opponent_turn", "on_opponent_play")):
        return True
    return False


@_simultaneous
def _fire_trigger_activation_watchers(
    state: MatchState,
    activator_seat: int,
    catalog: CatalogFn,
    pre_iids: set[str] | None = None,
) -> bool:
    """Fire both seats' on_trigger watchers when a Trigger is accepted, then opp-only hooks.

    ``pre_iids``: Characters/Stages on the field when the Trigger activated. A card the Trigger itself
    played was not there when it activated, so it does not watch it (Q&A OP13-106).
    """
    if state.status != "playing":
        return False
    for seat in (activator_seat, state.other(activator_seat)):
        sources = None
        if pre_iids is not None:
            p = state.player(seat)
            sources = [("leader", p.leader_card_id)]
            sources.extend((c.iid, c.card_id) for c in p.characters if c.iid in pre_iids)
            sources.extend((x.iid, x.card_id) for x in p.stages if x.iid in pre_iids)
        if _fire_board_timing(state, seat, "on_trigger", catalog, sources):
            return True
    return _fire_opp_activation_watchers(state, activator_seat, catalog, kind="trigger")


def _attack_tax_needed(player: PlayerState, attacker_iid: str) -> int:
    """Return hand cards that must be trashed to declare this attack (0 = none)."""
    need = 0
    for rule in player.attack_tax_rules or []:
        if rule.get("all") or str(rule.get("iid") or "") == attacker_iid:
            need = max(need, int(rule.get("trash_hand") or 0))
    return need


def _fire_self_rested(state: MatchState, seat: int, source_iid: str, catalog: CatalogFn) -> None:
    """Fire your_turn abilities with trigger_on=self_rested after this character rests."""
    if source_iid == "leader" or state.status != "playing":
        return
    player = state.player(seat)
    inst = next((c for c in player.characters if c.iid == source_iid), None)
    if not inst:
        return
    # Only during the owner's turn (OP14-119 [Your Turn] when this becomes rested).
    if state.turn_seat != seat:
        return
    info = catalog(inst.card_id)
    pending = resolve_ability(
        state,
        seat,
        inst.card_id,
        source_iid,
        "your_turn",
        info,
        None,
        allow_llm=False,
        catalog=catalog,
        trigger_on="self_rested",
    )
    if pending and pending.ops:
        _run_pending_effect(state, pending, catalog)


@_simultaneous
def _fire_rested_by_opp(state: MatchState, seat: int, source_iid: str, catalog: CatalogFn, *, by_char: bool) -> None:
    """「When this Character is rested by your opponent's effect」(PRB02-009) and, for a Character source,
    「... by your opponent's Character's effect」(OP14-070)."""
    for trig in ("rested_by_opp_effect", "rested_by_opp_char") if by_char else ("rested_by_opp_effect",):
        if state.status != "playing" or ((state.pending_choice or state.pending_search) and not _cs_scripts_mode()):
            return
        inst = next((c for c in state.player(seat).characters if c.iid == source_iid), None)
        if not inst:
            return
        timing = "your_turn" if state.turn_seat == seat else "opponent_turn"
        pending = resolve_ability(
            state, seat, inst.card_id, source_iid, timing, catalog(inst.card_id), None, allow_llm=False, catalog=catalog,
            trigger_on=trig,
        )
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog)


def _fire_rested_by_opp_char(state: MatchState, seat: int, source_iid: str, catalog: CatalogFn) -> None:
    """「When this Character becomes rested by your opponent's Character's effect」(OP14-070)."""
    _fire_rested_by_opp(state, seat, source_iid, catalog, by_char=True)


@_simultaneous
def _fire_flagged_board_abilities(
    state: MatchState,
    seat: int,
    catalog: CatalogFn,
    *,
    timings: tuple[str, ...],
    trigger_on: str,
) -> bool:
    """Resolve board abilities for seat at given timings with an explicit trigger_on filter."""
    if state.status != "playing":
        return False
    player = state.player(seat)
    sources: list[tuple[str, str]] = [("leader", player.leader_card_id)]
    sources.extend((c.iid, c.card_id) for c in list(player.characters))
    sources.extend((s.iid, s.card_id) for s in list(player.stages))
    for src_iid, cid in sources:
        if state.status != "playing":
            return False
        if src_iid != "leader":
            if not any(c.iid == src_iid for c in player.characters) and not any(
                s.iid == src_iid for s in player.stages
            ):
                continue
        info = catalog(cid)
        for timing in timings:
            pending = resolve_ability(
                state,
                seat,
                cid,
                src_iid,
                timing,
                info,
                None,
                allow_llm=False,
                catalog=catalog,
                trigger_on=trigger_on,
            )
            if not pending or not pending.ops:
                continue
            if any(str(o.get("op") or "") == "unsupported" for o in pending.ops):
                continue
            _run_pending_effect(state, pending, catalog)
            if _prompt_blocks(state):
                return True
            rule_process(state)
    return False


@_simultaneous
def fire_on_life_damage(
    state: MatchState,
    damaged_seat: int,
    catalog: CatalogFn,
) -> bool:
    """Fire on_life_damage watchers when a player takes Life damage (e.g. OP13-002 Ace)."""
    if state.status != "playing":
        return False
    from battle.effect_library import ability_is_runnable, get_abilities

    paused = False
    player = state.player(damaged_seat)
    sources: list[tuple[str, str]] = [("leader", player.leader_card_id)]
    sources.extend((c.iid, c.card_id) for c in list(player.characters))
    for src_iid, cid in sources:
        if state.status != "playing":
            return paused
        if src_iid != "leader" and not any(c.iid == src_iid for c in player.characters):
            continue
        info = catalog(cid)
        for ab in get_abilities(cid, "on_life_damage"):
            if not ability_is_runnable(ab):
                continue
            if ab.get("once"):
                if src_iid == "leader" and player.leader_once_used:
                    continue
                inst = next((c for c in player.characters if c.iid == src_iid), None)
                if inst is not None and inst.once_used:
                    continue
            don_attached = int(player.leader_don or 0) if src_iid == "leader" else 0
            if src_iid != "leader":
                inst = next((c for c in player.characters if c.iid == src_iid), None)
                if inst is not None:
                    don_attached = int(inst.don_attached or 0)
            if not _ability_board_conditions_ok(
                state,
                damaged_seat,
                ab,
                catalog,
                don_attached=don_attached,
                source_iid=src_iid,
            ):
                continue
            pending = resolve_ability(
                state,
                damaged_seat,
                cid,
                src_iid,
                "on_life_damage",
                info,
                None,
                allow_llm=False,
                catalog=catalog,
            )
            if not pending or not pending.ops:
                continue
            if any(str(o.get("op") or "") == "unsupported" for o in pending.ops):
                continue
            if ab.get("once") and not _cs_scripts_mode():
                if src_iid == "leader":
                    player.leader_once_used = True
                else:
                    inst = next((c for c in player.characters if c.iid == src_iid), None)
                    if inst is not None:
                        inst.once_used = True
            _run_pending_effect(state, pending, catalog)
            if _prompt_blocks(state):
                paused = True
                break
        if paused:
            break
    return paused


@_simultaneous
def fire_life_leave(
    state: MatchState,
    life_owner_seat: int,
    catalog: CatalogFn,
) -> bool:
    """Fire your_turn/opponent_turn watchers with on_life_leave when a Life card leaves."""
    if state.status != "playing":
        return False
    # Mark for the opponent of the Life owner (hand-cost 「相手のライフが離れているターン中」).
    try:
        state.player(state.other(life_owner_seat)).opp_life_left_this_turn = True
    except Exception:
        pass
    from battle.effect_library import ability_is_runnable, get_abilities

    paused = False
    for watch_seat in (0, 1):
        if state.status != "playing":
            return paused
        player = state.player(watch_seat)
        my_turn = state.turn_seat == watch_seat
        sources: list[tuple[str, str]] = [("leader", player.leader_card_id)]
        sources.extend((c.iid, c.card_id) for c in list(player.characters))
        sources.extend((s.iid, s.card_id) for s in list(player.stages))
        for src_iid, cid in sources:
            if state.status != "playing":
                return paused
            if src_iid != "leader":
                if not any(c.iid == src_iid for c in player.characters) and not any(
                    s.iid == src_iid for s in player.stages
                ):
                    continue
            info = catalog(cid)
            for ab in get_abilities(cid):
                has_flag = bool(ab.get("on_life_leave")) or any(
                    isinstance(o, dict) and o.get("on_life_leave") for o in (ab.get("ops") or [])
                )
                if not has_flag:
                    continue
                if not ability_is_runnable(ab):
                    continue
                timing = str(ab.get("timing") or "")
                if timing == "opponent_turn" and my_turn:
                    continue
                if timing == "your_turn" and not my_turn:
                    continue
                if timing not in {"your_turn", "opponent_turn"}:
                    continue
                src_from = str(ab.get("on_life_leave_from") or "either").strip().lower()
                if src_from == "self" and life_owner_seat != watch_seat:
                    continue
                if src_from == "opponent" and life_owner_seat == watch_seat:
                    continue
                if ab.get("once"):
                    if src_iid == "leader" and player.leader_once_used:
                        continue
                    inst = next((c for c in player.characters if c.iid == src_iid), None)
                    if inst is not None and inst.once_used:
                        continue
                    stage = next((s for s in player.stages if s.iid == src_iid), None)
                    if stage is not None and stage.once_used:
                        continue
                don_attached = 0
                if src_iid == "leader":
                    don_attached = int(player.leader_don or 0)
                else:
                    inst = next((c for c in player.characters if c.iid == src_iid), None)
                    if inst is not None:
                        don_attached = int(inst.don_attached or 0)
                if not _ability_board_conditions_ok(
                    state,
                    watch_seat,
                    ab,
                    catalog,
                    don_attached=don_attached,
                    source_iid=src_iid,
                ):
                    continue
                pending = resolve_ability(
                    state,
                    watch_seat,
                    cid,
                    src_iid,
                    timing,
                    info,
                    None,
                    allow_llm=False,
                    catalog=catalog,
                    trigger_on="life_leave",
                )
                if not pending or not pending.ops:
                    continue
                if any(str(o.get("op") or "") == "unsupported" for o in pending.ops):
                    continue
                if ab.get("once") and not _cs_scripts_mode():
                    if src_iid == "leader":
                        player.leader_once_used = True
                    else:
                        inst = next((c for c in player.characters if c.iid == src_iid), None)
                        if inst is not None:
                            inst.once_used = True
                        else:
                            stage = next((s for s in player.stages if s.iid == src_iid), None)
                            if stage is not None:
                                stage.once_used = True
                _run_pending_effect(state, pending, catalog)
                if _prompt_blocks(state):
                    paused = True
                    return True
                rule_process(state)
    return paused


@_simultaneous
def _fire_don_returned(state: MatchState, seat: int, count: int, catalog: CatalogFn) -> bool:
    """Fire on_don_returned abilities after DON!! cards leave the field to the DON!! deck."""
    if state.status != "playing" or count <= 0:
        return False
    from battle.effect_library import get_abilities, ability_is_runnable

    player = state.player(seat)
    sources: list[tuple[str, str]] = [("leader", player.leader_card_id)]
    sources.extend((c.iid, c.card_id) for c in list(player.characters))
    for src_iid, cid in sources:
        if state.status != "playing":
            return False
        if src_iid != "leader" and not any(c.iid == src_iid for c in player.characters):
            continue
        info = catalog(cid)
        for ab in get_abilities(cid, "on_don_returned"):
            if not ability_is_runnable(ab):
                continue
            need = int(ab.get("on_return_don_from_field_gte") or ab.get("on_return_don_gte") or 1)
            if count < need:
                continue
            pending = resolve_ability(
                state, seat, cid, src_iid, "on_don_returned", info, None, allow_llm=False, catalog=catalog
            )
            if pending and pending.ops:
                _run_pending_effect(state, pending, catalog)
                if _prompt_blocks(state):
                    return True
                rule_process(state)
                break
    return False


def has_continuous_protection(
    state: MatchState,
    seat: int,
    iid: str,
    kind: str,
    catalog: CatalogFn,
    *,
    source: tuple[str, str] | None = None,
) -> bool:
    """Live-evaluate continuous cannot_be_ko / cannot_be_rested auras on a Character.

    ``source`` = (card_id, source_iid) of the effect doing it, for source-gated protection
    such as 「cannot be K.O.'d by effects of your opponent's Characters with 5000 base power or less」(OP14-003).
    """
    from battle.effect_library import get_abilities, ability_is_runnable

    player = state.player(seat)
    inst = next((c for c in player.characters if c.iid == iid), None)
    if not inst:
        return False
    # 「This Character cannot be K.O.'d by effects」(OP03-088): your own effects too, so it is checked apart.
    any_source_only = kind == "cannot_be_ko_any_source"
    if any_source_only:
        kind = "cannot_be_ko"
    elif kind == "cannot_be_ko" and (getattr(inst, "cannot_be_ko", False) or getattr(inst, "effect_ko_shields", None)):
        return True
    if kind == "cannot_be_rested" and getattr(inst, "cannot_be_rested", False):
        return True
    if kind == "cannot_be_removed" and getattr(inst, "cannot_be_removed", False):
        return True
    my_turn = state.turn_seat == seat
    for timing in ("your_turn", "opponent_turn"):
        if timing == "your_turn" and not my_turn:
            continue
        if timing == "opponent_turn" and my_turn:
            continue
        for ability in get_abilities(inst.card_id, timing):
            if not ability_is_runnable(ability):
                continue
            if ability.get("on_opp_blocker") or ability.get("on_opp_blocker_or_event"):
                continue
            ops = [o for o in (ability.get("ops") or []) if str(o.get("op") or "") == kind and not o.get("battle_only")]
            if any_source_only:
                ops = [o for o in ops if o.get("any_source") and str(o.get("target_kind") or "") == "self"]
            ops = [o for o in ops if o.get("opp_effect_base_power_lte") is None or _source_char_base_power_lte(
                state, seat, source, int(o["opp_effect_base_power_lte"]), catalog)]
            ops = [o for o in ops if not o.get("source_leader_or_character") or _source_is_leader_or_character(source, catalog)]
            ops = [o for o in ops if not o.get("source_char_lacks_attribute") or _source_char_lacks_attribute(
                source, str(o["source_char_lacks_attribute"]), catalog)]
            if any(o.get("all") for o in ops):
                # 「your Characters with a cost of 3 or less other than [X] …」(OP07-033): the filter applies to this card too.
                from battle.effects import _choice_options

                ops = [o for o in ops if not o.get("all") or str(o.get("target_kind") or "") == "own_character" and iid in _choice_options(
                    state, seat, "own_character", catalog, filters=o)]
            if not ops:
                continue
            if not _ability_board_conditions_ok(
                state, seat, ability, catalog, don_attached=int(inst.don_attached or 0), source_iid=iid
            ):
                continue
            return True
    if any_source_only:
        # 「your {Minks} type Characters … cannot be K.O.'d by effects」(OP08-029) printed on another card.
        return _field_protection_aura(state, seat, inst, kind, catalog, any_source_only=True)
    return _field_protection_aura(state, seat, inst, kind, catalog)


def _source_is_leader_or_character(source: tuple[str, str] | None, catalog: CatalogFn) -> bool:
    """「cannot be rested by your opponent's Leader and Character effects」(OP15-024): Events and Stages still can."""
    return not source or not source[0] or card_type_of(catalog(source[0])) in {"leader", "character"}


def _source_char_lacks_attribute(source: tuple[str, str] | None, attr: str, catalog: CatalogFn) -> bool:
    """「cannot be K.O.'d by effects of Characters without the <Special> attribute」(OP11-005): any owner's Character."""
    if not source:
        return False
    info = catalog(source[0]) if source[0] else {}
    if "CHARACTER" not in str(info.get("card_type") or info.get("card_type_en") or "").upper():
        return False
    attrs = info.get("attributes_en") or info.get("attribute_en") or []
    if isinstance(attrs, str):
        attrs = [attrs]
    return not any(attr.lower() in str(a).lower() for a in attrs)


def _source_char_base_power_lte(
    state: MatchState, seat: int, source: tuple[str, str] | None, limit: int, catalog: CatalogFn
) -> bool:
    """True when the effect comes from an opponent's Character whose base power is ``limit`` or less."""
    if not source:
        return False
    cid, src_iid = source
    info = catalog(cid) if cid else {}
    if "CHARACTER" not in str(info.get("card_type") or info.get("card_type_en") or "").upper():
        return False
    foe_seat = state.other(seat)
    inst = next((c for c in state.player(foe_seat).characters if c.iid == src_iid), None)
    if inst is not None and _cs_scripts_mode():
        base = current_base_power(state, foe_seat, inst, catalog)
    elif inst is not None and inst.base_power_override is not None:
        base = int(inst.base_power_override)
    elif inst is not None:
        cont = _continuous_base_power(state, foe_seat, inst, catalog)
        base = int(cont if cont is not None else printed_power(info))
    else:
        base = int(printed_power(info))
    return base <= limit


def _field_protection_aura(
    state: MatchState, seat: int, inst: CardInst, kind: str, catalog: CatalogFn, *, any_source_only: bool = False
) -> bool:
    """「All of your … Characters cannot be …」printed on another card of yours (EB04-057)."""
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.effects import _choice_options

    player = state.player(seat)
    my_turn = state.turn_seat == seat
    if kind in {"cannot_be_removed", "cannot_be_ko"}:
        # 「All of your opponent's Characters cannot be removed from the field by your effects」(OP14-079):
        # printed on the remover's Leader; callers only ask for removals by the opponent.
        foe = state.player(state.other(seat))
        foe_timing = "opponent_turn" if my_turn else "your_turn"
        for ability in get_abilities(foe.leader_card_id, foe_timing):
            if not ability_is_runnable(ability):
                continue
            if any(str(o.get("op") or "") == "opp_chars_cannot_be_removed" for o in (ability.get("ops") or [])) and (
                _ability_board_conditions_ok(state, foe.seat, ability, catalog, don_attached=int(foe.leader_don or 0), source_iid="leader")
            ):
                return True
    timing = "your_turn" if my_turn else "opponent_turn"
    sources: list[tuple[str, str, int]] = [("leader", player.leader_card_id, int(player.leader_don or 0))]
    sources.extend((c.iid, c.card_id, int(c.don_attached or 0)) for c in player.characters if c.iid != inst.iid)
    sources.extend((s.iid, s.card_id, 0) for s in (player.stages or []))
    for src_iid, cid, don in sources:
        for ability in get_abilities(cid, timing):
            if not ability_is_runnable(ability):
                continue
            ops = [
                o for o in (ability.get("ops") or [])
                if str(o.get("op") or "") == kind and o.get("all") and str(o.get("target_kind") or "") == "own_character"
                and (o.get("any_source") or not any_source_only)
            ]
            if not ops:
                continue
            if not _ability_board_conditions_ok(state, seat, ability, catalog, don_attached=don, source_iid=src_iid):
                continue
            for op in ops:
                if inst.iid in _choice_options(state, seat, "own_character", catalog, filters=op):
                    return True
    return False


def _static_attack_active(state: MatchState, seat: int, iid: str, catalog: CatalogFn) -> bool:
    """「This Character can also attack your opponent's active Characters」printed as a [Your Turn] aura (OP06-110)."""
    from battle.effect_library import ability_is_runnable, get_abilities

    player = state.player(seat)
    inst = next((c for c in player.characters if c.iid == iid), None)
    if inst is None or state.turn_seat != seat or effects_negated_now(state, seat, iid, catalog):
        return False
    for ab in get_abilities(inst.card_id, "your_turn"):
        if not ability_is_runnable(ab):
            continue
        if not any(o.get("op") == "allow_attack_active" and o.get("target_kind") == "self" for o in ab.get("ops") or []):
            continue
        if _ability_board_conditions_ok(state, seat, ab, catalog, don_attached=int(inst.don_attached or 0), source_iid=iid):
            return True
    return False


def _until_end_expires(entry: dict[str, Any], ending_seat: int, state: MatchState) -> bool:
    """An until-End-Phase entry ends at its seat's End Phase (not before expire_turn_gte, OP07-018)."""
    if int(entry.get("expire_seat", -1)) != ending_seat:
        return False
    return int(state.turn_number) >= int(entry.get("expire_turn_gte") or 0)


def _clear_turn_duration_effects(state: MatchState) -> None:
    """6-6-1-2 / 6-6-1-3: clear this-turn power mods and battle buffs."""
    ending_seat = state.turn_seat
    for p in state.players:
        p.leader_power_mod = 0
        p.attack_active_iids.clear()
        if hasattr(p, "attacked_this_turn_iids"):
            p.attacked_this_turn_iids.clear()
        p.deny_blocker.clear()
        p.replace_battle_ko = False
        p.cannot_take_life = False
        p.leader_effects_negated = False
        p.leader_effects_negated_until_end = [
            e for e in (p.leader_effects_negated_until_end or []) if int(e.get("expire_seat", -1)) != ending_seat
        ]
        p.cannot_play_rules.clear()
        p.deny_attack_iids.clear()
        p.deny_attack_leader = False
        p.deny_rest_iids.clear()
        p.temp_hand_cost_mods.clear()
        p.cannot_attack_opp_leader = False
        p.untap_on_char_battle = False
        p.leader_battled_opp_char = False
        p.cannot_draw_by_effect = False
        p.cannot_active_don_by_character = False
        p.draw_on_event_rules = []
        p.event_activated_costs = []
        p.cannot_attack_char_base_cost_lte = None
        p.pending_end_of_turn_ops = []
        p.leader_turn_keywords = []
        # until_opp_turn_end: expires at the restricted / named End Phase seat.
        if p.seat == ending_seat:
            p.deny_attack_until_opp_end_iids.clear()
            p.deny_attack_leader_until_opp_end = False
            p.deny_rest_until_opp_end_iids.clear()
        p.leader_power_until_end = [e for e in (p.leader_power_until_end or []) if not _until_end_expires(e, ending_seat, state)]
        p.leader_base_sets = [
            e for e in p.leader_base_sets if e.get("expire_seat") is not None and not _until_end_expires(e, ending_seat, state)
        ]
        p.leader_keywords_until_end = [
            e for e in (p.leader_keywords_until_end or []) if int(e.get("expire_seat", -1)) != ending_seat
        ]
        p.negate_on_play_until = [
            e for e in (p.negate_on_play_until or []) if int(e.get("expire_seat", -1)) != ending_seat
        ]
        kept_tax: list[dict[str, Any]] = []
        for rule in p.attack_tax_rules:
            dur = str(rule.get("duration") or "until_opp_turn_end")
            if dur == "turn":
                continue
            if dur == "until_opp_turn_end" and p.seat == ending_seat:
                continue
            kept_tax.append(rule)
        p.attack_tax_rules = kept_tax
        for ch in p.characters:
            ch.power_mod = 0
            ch.base_power_override = None
            ch.cannot_be_ko = False
            ch.battle_ko_shields = [
                e
                for e in (getattr(ch, "battle_ko_shields", None) or [])
                if int(e.get("expire_seat", -1)) != ending_seat
            ]
            if getattr(ch, "effect_ko_shields", None):
                ch.effect_ko_shields = [
                    e for e in ch.effect_ko_shields if int(e.get("expire_seat", -1)) != ending_seat
                ]
            ch.effects_negated = False
            ch.effects_negated_until_end = [
                e for e in (ch.effects_negated_until_end or []) if int(e.get("expire_seat", -1)) != ending_seat
            ]
            ch.cannot_attack = False
            ch.cost_mod = 0
            ch.turn_keywords.clear()
            ch.turn_attributes.clear()
            ch.power_until_end = [e for e in (ch.power_until_end or []) if not _until_end_expires(e, ending_seat, state)]
            ch.keywords_until_end = [
                e for e in (ch.keywords_until_end or []) if int(e.get("expire_seat", -1)) != ending_seat
            ]
            ch.cost_until_end = [
                e for e in (ch.cost_until_end or []) if int(e.get("expire_seat", -1)) != ending_seat
            ]
            # power_override lasts until start of your next turn — cleared in _begin_turn only.
            # taunt is continuous from card text — leave flag; legal_actions re-checks abilities.
    if state.attack:
        state.attack.counter_buffs.clear()


def _character_denied_attack(player: PlayerState, iid: str) -> bool:
    return iid in player.deny_attack_iids or iid in player.deny_attack_until_opp_end_iids


def _leader_denied_attack(player: PlayerState) -> bool:
    if player.deny_attack_leader or player.deny_attack_leader_until_opp_end:
        return True
    # Printed 「This Leader cannot attack.」(OP15-039).
    from battle.effect_library import get_abilities

    return any(
        isinstance(o, dict) and o.get("op") == "cannot_attack" and str(o.get("target_kind") or "") == "leader"
        for ab in get_abilities(player.leader_card_id or "")
        if ab.get("timing") in {"your_turn", "opponent_turn"}
        for o in (ab.get("ops") or [])
    )


def _character_denied_rest(player: PlayerState, iid: str) -> bool:
    if iid in player.deny_rest_iids or iid in player.deny_rest_until_opp_end_iids:
        return True
    inst = next((c for c in player.characters if c.iid == iid), None)
    if inst is None:
        inst = next((s for s in (getattr(player, "stages", None) or []) if s.iid == iid), None)
    return bool(inst is not None and getattr(inst, "cannot_be_rested", False))


def _battle_end_vs_char(state: MatchState, battled: tuple[int, str, int, str] | None, catalog: CatalogFn) -> None:
    """「At the end of a battle in which this Character battles your opponent's Character」(ST08-013) and
    「If this Character battles your opponent's Character」(ST02-010): abilities flagged on_battle_end_vs_char
    run for each Character still on the field after a Character-vs-Character battle. Ops with
    target "battled_opponent" point at the other Character of that battle."""
    if not battled or state.status != "playing":
        return
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.state import PendingEffect, new_iid

    a_seat, a_iid, d_seat, d_iid = battled
    for seat, iid, o_seat, o_iid in ((a_seat, a_iid, d_seat, d_iid), (d_seat, d_iid, a_seat, a_iid)):
        if state.status != "playing":
            return
        player = state.player(seat)
        inst = next((c for c in player.characters if c.iid == iid), None)
        if inst is None:
            continue
        for ab in get_abilities(inst.card_id):
            if not ab.get("on_battle_end_vs_char") or not ability_is_runnable(ab):
                continue
            timing = str(ab.get("timing") or "")
            if timing == "your_turn" and state.turn_seat != seat:
                continue
            if timing == "opponent_turn" and state.turn_seat == seat:
                continue
            tag = f"{inst.iid}|battle_end_vs_char"
            if ab.get("once") and tag in (player.once_tags_used or []):
                continue
            if not _ability_board_conditions_ok(state, seat, ab, catalog, don_attached=int(inst.don_attached or 0),
                                                source_iid=inst.iid):
                continue
            ops = []
            for o in ab.get("ops") or []:
                if not isinstance(o, dict):
                    continue
                oo = dict(o)
                oo.setdefault("source_iid", inst.iid)
                oo.setdefault("card_id", inst.card_id)
                oo = _retarget_battled(oo, o_iid, inst.iid)
                ops.append(oo)
            if ab.get("once"):
                player.once_tags_used = [*(player.once_tags_used or []), tag]
            pending = PendingEffect(
                cond=ab,
                effect_id=new_iid("fx"),
                seat=seat,
                card_id=inst.card_id,
                source_iid=inst.iid,
                summary=str(ab.get("summary") or "battle_end_vs_char")[:240],
                ops=ops,
                uncertain=False,
            )
            _run_pending_effect(state, pending, catalog)
            break


def _retarget_battled(op: dict, o_iid: str, s_iid: str) -> dict:
    if op.get("target") in {"battled_opponent", "battled_self"}:
        own = op.get("target") == "battled_self"
        op = {k: v for k, v in op.items() if k != "target"}
        op["target_iid"] = s_iid if own else o_iid
        op["target_kind"] = "own_character" if own else "opponent_character"
        if own:
            # 「If you do, K.O. this Character」(ST08-013): only when the other one really left.
            op["if_gone_iid"] = o_iid
    if op.get("op") == "choose_one":
        op["options"] = [
            {**opt, "ops": [_retarget_battled(dict(x), o_iid, s_iid) for x in (opt.get("ops") or []) if isinstance(x, dict)]}
            for opt in (op.get("options") or [])
        ]
    return op


def _battle_end_bottom_opp(state: MatchState, catalog: CatalogFn) -> None:
    """「[Your Turn] At the end of a battle in which this Character battles your opponent's Character
    with a cost of N or less, place that Character at the bottom of the owner's deck」(OP04-047).
    A Character K.O.'d in the battle is already in the trash (Q&A)."""
    atk = state.attack
    if not atk or not atk.attacker_iid or atk.attacker_iid == "leader":
        return
    atk_seat = int(atk.attacker_seat)
    if state.turn_seat != atk_seat:
        return
    atk_player = state.player(atk_seat)
    atk_inst = next((c for c in atk_player.characters if c.iid == atk.attacker_iid), None)
    if not atk_inst:
        return
    def_iid = atk.blocker_iid if atk.blocker_iid and atk.blocker_iid != "leader" else atk.target_iid
    if not def_iid or def_iid == "leader":
        return
    def_seat = state.other(atk_seat)
    defender = state.player(def_seat)
    victim = next((c for c in defender.characters if c.iid == def_iid), None)
    if not victim:
        return
    from battle.effect_library import ability_is_runnable, get_abilities

    for ab in get_abilities(atk_inst.card_id, "your_turn"):
        if not ability_is_runnable(ab):
            continue
        for o in ab.get("ops") or []:
            if not isinstance(o, dict) or o.get("op") != "battle_end_bottom_opp":
                continue
            if effective_character_cost(state, def_seat, victim, catalog) > int(o.get("cost_lte") or 0):
                continue
            pending = PendingEffect(
                effect_id=new_iid("fx"),
                seat=atk_seat,
                card_id=atk_inst.card_id,
                source_iid=atk_inst.iid,
                summary="battle_end_bottom_opp",
                ops=[{"op": "return_to_bottom", "target_kind": "opponent_character", "target_iid": victim.iid, "count": 1,
                      "optional": False, "card_id": atk_inst.card_id, "source_iid": atk_inst.iid}],
            )
            _run_pending_effect(state, pending, catalog)
            return


def _battle_end_self_bottom(state: MatchState, catalog: CatalogFn) -> None:
    """「Then, at the end of this battle, place this Character at the bottom of the owner's deck」(OP02-064).
    Not if it left the field during the battle (Q&A)."""
    atk = state.attack
    if not atk or not atk.attacker_iid or atk.attacker_iid == "leader":
        return
    owner = state.player(int(atk.attacker_seat))
    inst = next((c for c in owner.characters if c.iid == atk.attacker_iid), None)
    if inst is None or not getattr(inst, "battle_end_to_bottom", False):
        return
    from battle.effects import apply_ops as _apply_bottom

    for line in _apply_bottom(state, int(atk.attacker_seat), [
        {"op": "return_to_bottom", "target_kind": "own_character", "target_iid": inst.iid, "count": 1, "optional": False,
         "card_id": inst.card_id, "source_iid": inst.iid}], catalog):
        state.add_log(line)


def _clear_battle_deny_blocker(state: MatchState) -> None:
    for p in state.players:
        p.deny_blocker = [d for d in p.deny_blocker if str(d.get("duration")) != "battle"]
        p.leader_power_until_end = [
            e for e in (p.leader_power_until_end or []) if str(e.get("expire_kind") or "") != "battle"
        ]
        for ch in p.characters:
            ch.power_until_end = [
                e for e in (ch.power_until_end or []) if str(e.get("expire_kind") or "") != "battle"
            ]
            for attr in ("battle_ko_shields", "effect_ko_shields"):
                if getattr(ch, attr, None):
                    setattr(ch, attr, [e for e in getattr(ch, attr) if not e.get("battle")])


def _blocker_denied(state: MatchState, attacker_seat: int, blocker: CardInst, catalog: CatalogFn) -> bool:
    """True if attacker's deny_blocker effects prevent this blocker from activating."""
    atk = state.player(attacker_seat)
    if not atk.deny_blocker:
        return False
    power = inst_power(state, state.other(attacker_seat), blocker.iid, catalog)
    info = catalog(blocker.card_id) or {}
    try:
        base_cost = int(info.get("cost") or info.get("cost_en") or 0)
    except (TypeError, ValueError):
        base_cost = 0
    attack = state.attack
    attacker_is_leader = bool(attack and attack.attacker_seat == attacker_seat and attack.attacker_iid == "leader")
    for rule in atk.deny_blocker:
        if rule.get("when_leader_attacks") and not attacker_is_leader:
            continue
        want_atk = str(rule.get("when_attacker_iid") or "").strip()
        if want_atk:
            if not attack or attack.attacker_seat != attacker_seat:
                continue
            got = str(attack.attacker_iid or "")
            if want_atk == "leader":
                if got != "leader":
                    continue
            elif got != want_atk:
                continue
        rule_tid = str(rule.get("target_iid") or "").strip()
        if rule_tid and rule_tid != blocker.iid:
            continue
        if rule.get("iids") is not None and blocker.iid not in rule["iids"]:
            continue
        if rule.get("power_lte") is not None and power > int(rule["power_lte"]):
            continue
        if rule.get("power_gte") is not None and power < int(rule["power_gte"]):
            continue
        # 「cost」is the current cost (EB05-048: a Character reduced to 0); 「base cost」is printed.
        cur_cost = effective_character_cost(state, state.other(attacker_seat), blocker, catalog)
        if rule.get("cost_lte") is not None and cur_cost > int(rule["cost_lte"]):
            continue
        if rule.get("cost_gte") is not None and cur_cost < int(rule["cost_gte"]):
            continue
        if rule.get("cost_eq") is not None and cur_cost != int(rule["cost_eq"]):
            continue
        if rule.get("base_cost_lte") is not None and base_cost > int(rule["base_cost_lte"]):
            continue
        if rule.get("base_cost_gte") is not None and base_cost < int(rule["base_cost_gte"]):
            continue
        return True
    return False


def _continue_end_phase(state: MatchState, catalog: CatalogFn) -> dict[str, Any]:
    """Advance 6-6 end phase steps until cleanup completes or interaction pauses."""
    while state.status == "playing" and state.phase == "end":
        if _pending_interactive(state) or (_cs_scripts_mode() and _settle_triggers(state, catalog)):
            state.touch()
            return {"ok": True}
        step = state.end_phase_step or "your_end"
        if step == "your_end":
            # 6-6-1-1: turn player's 【我方的回合结束时】. Move on first, so a pause on the last
            # source does not fire the step again (remaining sources resume via board_timing_resume).
            state.end_phase_step = "your_end_queued"
            if _fire_board_timing(state, state.turn_seat, rule_timings.END_OF_YOUR_TURN, catalog):
                state.touch()
                return {"ok": True}
            continue
        if step == "your_end_queued":
            # Event/Character ops queued with at_end_of_turn (e.g. P-058, OP13-066).
            ending = state.player(state.turn_seat)
            queued = list(getattr(ending, "pending_end_of_turn_ops", None) or [])
            if queued:
                ending.pending_end_of_turn_ops = []
                from battle.effects import apply_ops

                apply_ops(state, state.turn_seat, queued, catalog)
                if _pending_interactive(state):
                    state.touch()
                    return {"ok": True}
                rule_process(state)
                if state.status != "playing":
                    return {"ok": True}
            state.end_phase_step = "opp_end"
            continue
        if step == "opp_end":
            # then non-turn player's 【对方的回合结束时】
            state.end_phase_step = "cleanup"
            if _fire_board_timing(state, state.other(state.turn_seat), rule_timings.END_OF_OPPONENT_TURN, catalog):
                state.touch()
                return {"ok": True}
            continue
        if step == "cleanup":
            _clear_turn_duration_effects(state)
            rule_process(state)
            from battle.rules.checkpoints import end_of_turn_deckout

            end_of_turn_deckout(state)
            if state.status != "playing":
                return {"ok": True}
            ending = state.player(state.turn_seat)
            ending.turns_completed += 1
            nxt = state.other(state.turn_seat)
            extra = getattr(state, "pending_extra_turn_seat", None)
            if extra is not None and int(extra) == state.turn_seat:
                # Extra turn (OP05-119): the same player takes the next turn.
                state.pending_extra_turn_seat = None
                nxt = state.turn_seat
            if nxt == state.first_seat:
                state.turn_number += 1
            state.turn_seat = nxt
            state.end_phase_step = None
            state.add_log("play.log.turn_passes", name=state.player(nxt).username)
            _begin_turn(state, nxt, catalog)
            rule_process(state)
            return {"ok": True}
        # Unknown step — bail to next turn
        state.end_phase_step = "cleanup"
    return {"ok": True}


def _resume_end_phase_if_needed(state: MatchState, catalog: CatalogFn) -> None:
    if state.status == "playing" and state.phase == "end" and not _pending_interactive(state):
        _continue_end_phase(state, catalog)


def inst_effects_negated(player, source_iid: str) -> bool:
    """True if Leader/Character effects are currently negated (this turn or until-opp-end)."""
    if source_iid == "leader" or str(source_iid).startswith("leader-"):
        if player.leader_effects_negated:
            return True
        return bool(player.leader_effects_negated_until_end)
    inst = next((c for c in player.characters if c.iid == source_iid), None)
    if not inst:
        return False
    if inst.effects_negated:
        return True
    return bool(getattr(inst, "effects_negated_until_end", None))


def _characters_enter_rested(player: Any) -> bool:
    """A Leader or Character of ``player`` says 「Your Character cards are played rested」."""
    from battle.effect_library import get_abilities

    for cid in [player.leader_card_id, *(c.card_id for c in player.characters)]:
        for ab in get_abilities(cid):
            if ab.get("characters_enter_rested") or any(o.get("op") == "play_characters_rested" for o in (ab.get("ops") or [])):
                return True
    return False


def on_play_negated(state: MatchState, seat: int) -> bool:
    """Scripts mode: 「Your [On Play] effects are negated」 on your Leader, or an opponent's
    「your opponent's [On Play] effects are negated until the end of your opponent's next turn」(OP09-081)."""
    from battle.effect_library import get_abilities

    player = state.player(seat)
    if player.negate_on_play_until:
        return True
    if inst_effects_negated(player, "leader"):
        return False
    timing = "your_turn" if state.turn_seat == seat else "opponent_turn"
    for ab in get_abilities(player.leader_card_id, timing):
        for op in ab.get("ops") or []:
            if op.get("op") == "negate_on_play" and str(op.get("side") or "") == "self":
                return True
    return False


def _script_has_op(card_id: str, *kinds: str) -> bool:
    """Scripts mode: a continuous ([Your Turn] / [Opponent's Turn]) ability of the card has one of these ops."""
    from battle.card_scripts import derived, script_abilities_shared

    return derived(
        card_id,
        "ops:" + "|".join(kinds),
        lambda: any(
            o.get("op") in kinds
            for t in ("your_turn", "opponent_turn")
            for a in script_abilities_shared(card_id, t)
            for o in a.get("ops") or []
        ),
    )


def _may_negate_own(card_id: str) -> bool:
    """Scripts mode: this card has a 「… have their effects negated」 aura over its own side (OP13-064)."""
    from battle.card_scripts import derived, script_abilities_shared

    return derived(
        card_id,
        "may_negate_own",
        lambda: any(o.get("op") == "negate_effects" and o.get("exclude_trait") for a in script_abilities_shared(card_id) for o in a.get("ops") or []),
    )


def negated_by_own_aura(state: MatchState, seat: int, iid: str, catalog: CatalogFn) -> bool:
    """「Your Leader and all of your Characters that do not have a type including X have their effects negated」(OP13-064).

    A continuous negation from one of your own Characters, read live from the board.
    """
    from battle.effect_library import get_abilities_readonly

    player = state.player(seat)
    my_turn = state.turn_seat == seat
    timing = "your_turn" if my_turn else "opponent_turn"
    if iid == "leader" or str(iid).startswith("leader-"):
        target_cid = player.leader_card_id
        is_leader = True
    else:
        inst = next((c for c in player.characters if c.iid == iid), None)
        if inst is None:
            return False
        target_cid = inst.card_id
        is_leader = False
    if _cs_scripts_mode() and not any(_may_negate_own(c.card_id) for c in player.characters):
        return False
    target_info = None
    for src in player.characters:
        if src.iid == iid:
            continue
        for ab in get_abilities_readonly(src.card_id, timing):
            for op in ab.get("ops") or []:
                if op.get("op") != "negate_effects" or not op.get("all") or not op.get("exclude_trait"):
                    continue
                if str(op.get("target_kind") or "") != "own_character":
                    continue
                if is_leader and not op.get("include_leader"):
                    continue
                if target_info is None:
                    target_info = catalog(target_cid) or {}
                if not _info_has_trait(target_info, str(op["exclude_trait"])):
                    return True
    return False


def effects_negated_now(state: MatchState, seat: int, iid: str, catalog: CatalogFn) -> bool:
    return inst_effects_negated(state.player(seat), iid) or negated_by_own_aura(state, seat, iid, catalog)


def _log_unit_ref(state: MatchState, seat: int, iid: str) -> str:
    """Card id or a stable role token for battle logs. Never an instance id."""
    token = str(iid or "")
    if token in {"", "leader"} or token.startswith("leader"):
        return "leader"
    owner = state.player(seat)
    inst = next((c for c in owner.characters if c.iid == token), None)
    if inst is None:
        inst = next((s for s in owner.stages if s.iid == token), None)
    if inst is not None and inst.card_id:
        return str(inst.card_id)
    return "character"


_board_memo = threading.local()


@contextmanager
def unchanged_board(state: MatchState) -> Iterator[None]:
    """While the caller only reads ``state`` (the AI scoring its moves), work out each card's power once."""
    before = getattr(_board_memo, "power", None)
    _board_memo.power = (state, {})
    try:
        yield
    finally:
        _board_memo.power = before


def inst_power(state: MatchState, seat: int, iid: str, catalog: CatalogFn) -> int:
    memo = getattr(_board_memo, "power", None)
    if memo is None or memo[0] is not state:
        return _inst_power(state, seat, iid, catalog)
    known = memo[1]
    key = (seat, iid)
    if key not in known:
        known[key] = _inst_power(state, seat, iid, catalog)
    return known[key]


def _inst_power(state: MatchState, seat: int, iid: str, catalog: CatalogFn) -> int:
    player = state.player(seat)
    # 6-5-5-2: attached DON!! only raise power during that player's turn
    don_counts = state.turn_seat == seat
    battle_buff = 0
    if state.attack and state.attack.attacker_seat != seat:
        battle_buff = int(state.attack.counter_buffs.get(iid, 0))
    if iid == "leader":
        don = player.leader_don * 1000 if don_counts else 0
        until = sum(int(e.get("amount") or 0) for e in (player.leader_power_until_end or []))
        cont_lead = _continuous_leader_base_power(state, seat, catalog)
        printed = cont_lead if cont_lead is not None else printed_power(catalog(player.leader_card_id))
        if _cs_scripts_mode():
            printed = leader_base_power(state, seat, catalog)
        base = printed + player.leader_power_mod + until + don + battle_buff
        return base + _static_power_bonus(state, seat, "leader", player.leader_card_id, player.leader_don, catalog)
    inst = next((c for c in player.characters if c.iid == iid), None)
    if not inst:
        return 0
    if inst.power_override is not None and not _cs_scripts_mode():
        return int(inst.power_override) + battle_buff
    don = inst.don_attached * 1000 if don_counts else 0
    printed = printed_power(catalog(inst.card_id))
    if _cs_scripts_mode():
        base_printed = current_base_power(state, seat, inst, catalog)
    elif inst.base_power_override is not None:
        base_printed = int(inst.base_power_override)
    else:
        cont = _continuous_base_power(state, seat, inst, catalog)
        base_printed = cont if cont is not None else printed
    until = sum(int(e.get("amount") or 0) for e in (inst.power_until_end or []))
    base = base_printed + inst.power_mod + until + don + battle_buff
    total = base + _static_power_bonus(state, seat, iid, inst.card_id, inst.don_attached, catalog)
    total += _foe_character_power_aura(state, seat, iid, catalog)
    return total


def current_base_power(state: MatchState, seat: int, inst: CardInst, catalog: CatalogFn) -> int:
    """「元々のパワー」 right now: printed power unless an effect sets it (the highest one applies, rules 4-9-2)."""
    sets = [
        v for v in (inst.base_power_override, inst.power_override, _continuous_base_power(state, seat, inst, catalog)) if v is not None
    ]
    return int(max(sets)) if sets else printed_power(catalog(inst.card_id))


def leader_base_power(state: MatchState, seat: int, catalog: CatalogFn) -> int:
    """The Leader's 「元々のパワー」 right now, like ``current_base_power``."""
    player = state.player(seat)
    sets = [int(e["amount"]) for e in player.leader_base_sets]
    cont = _continuous_leader_base_power(state, seat, catalog)
    if cont is not None:
        sets.append(int(cont))
    return max(sets) if sets else printed_power(catalog(player.leader_card_id))


def _base_power_for_rules(state: MatchState, seat: int, inst: CardInst, catalog: CatalogFn) -> int:
    """Base power for a card's condition. Legacy mode reads the printed power (or an override)."""
    if _cs_scripts_mode():
        return current_base_power(state, seat, inst, catalog)
    return printed_power(catalog(inst.card_id)) if inst.base_power_override is None else int(inst.base_power_override)


def _continuous_base_power(
    state: MatchState,
    seat: int,
    inst: CardInst,
    catalog: CatalogFn,
) -> int | None:
    """Live continuous base-power rewrites (self auras + board all-trait auras)."""
    from battle.effect_library import ability_is_runnable, continuous_base_power_abilities, get_abilities_readonly

    player = state.player(seat)
    info = catalog(inst.card_id)
    my_turn = state.turn_seat == seat
    best: int | None = None

    def _op_applies_to_victim(op: dict[str, Any], *, src_iid: str) -> int | None:
        kind = str(op.get("op") or "")
        if kind == "continuous_base_from_own_leader_printed":
            return printed_power(catalog(player.leader_card_id))
        if kind not in {"set_base_power", "continuous_set_base_power"}:
            return None
        tk = str(op.get("target_kind") or "self").strip().lower()
        amt = int(op.get("amount") or 0)
        if amt <= 0:
            return None
        if tk in {"self", ""}:
            if src_iid != inst.iid:
                return None
        elif tk in {"own_character", "own_characters"}:
            # Board-wide rewrite needs all / trait / name filter; bare own_character on self only.
            if not (op.get("all") or op.get("trait_contains") or op.get("name_contains")):
                if src_iid != inst.iid:
                    return None
        elif tk == "leader":
            return None
        else:
            return None
        trait = str(op.get("trait_contains") or "").strip()
        if trait and not _info_has_trait(info, trait):
            return None
        name_raw = str(op.get("name_contains") or "").strip()
        if name_raw and not _card_name_has(info, name_raw.split("|")[0]):
            # Allow multi-alias via any part.
            parts = [p.strip() for p in name_raw.replace("|", "/").split("/") if p.strip()]
            if parts and not any(_card_name_has(info, p) for p in parts):
                return None
        if op.get("require_trigger") and (not card_has_trigger(info) or effects_negated_now(state, seat, inst.iid, catalog)):
            return None
        if op.get("base_power_eq") is not None:
            if printed_power(info) != int(op["base_power_eq"]):
                return None
        return amt

    for ability in continuous_base_power_abilities(inst.card_id, info):
        timing = str(ability.get("timing") or "")
        if timing == "your_turn" and not my_turn:
            continue
        if timing == "opponent_turn" and my_turn:
            continue
        if not _ability_board_conditions_ok(
            state,
            seat,
            ability,
            catalog,
            don_attached=int(inst.don_attached or 0),
            source_iid=inst.iid,
        ):
            continue
        if ability.get("require_hand_lte") is not None and len(player.hand) > int(ability["require_hand_lte"]):
            continue
        if ability.get("require_hand_gte") is not None and len(player.hand) < int(ability["require_hand_gte"]):
            continue
        for op in ability.get("ops") or []:
            amt = _op_applies_to_victim(op, src_iid=inst.iid)
            if amt is not None:
                best = amt if best is None else max(best, amt)

    # Board auras (e.g. OP13-084: all Five Elders base → 7000).
    sources: list[tuple[str, str, int]] = [
        ("leader", player.leader_card_id, int(player.leader_don or 0)),
        *[(c.iid, c.card_id, int(c.don_attached or 0)) for c in player.characters],
        *[(s.iid, s.card_id, 0) for s in player.stages],
    ]
    for src_iid, cid, don in sources:
        if src_iid == inst.iid:
            continue
        for timing in ("your_turn", "opponent_turn"):
            if timing == "your_turn" and not my_turn:
                continue
            if timing == "opponent_turn" and my_turn:
                continue
            for ability in get_abilities_readonly(cid, timing):
                if not ability_is_runnable(ability):
                    continue
                if not any(
                    o.get("op") in {"set_base_power", "continuous_set_base_power"}
                    and (
                        o.get("all")
                        or str(o.get("target_kind") or "") in {"own_character", "own_characters"}
                    )
                    for o in (ability.get("ops") or [])
                ):
                    continue
                if not _ability_board_conditions_ok(
                    state, seat, ability, catalog, don_attached=don, source_iid=src_iid
                ):
                    continue
                for op in ability.get("ops") or []:
                    amt = _op_applies_to_victim(op, src_iid=src_iid)
                    if amt is not None:
                        best = amt if best is None else max(best, amt)
    return best


def _continuous_leader_base_power(
    state: MatchState,
    seat: int,
    catalog: CatalogFn,
) -> int | None:
    """Live continuous Leader base-power rewrite from own board (e.g. OP15-092 trash≥20)."""
    from battle.effect_library import ability_is_runnable, get_abilities_readonly

    player = state.player(seat)
    my_turn = state.turn_seat == seat
    best: int | None = None
    sources: list[tuple[str, str, int]] = [
        ("leader", player.leader_card_id, int(player.leader_don or 0)),
        *[(c.iid, c.card_id, int(c.don_attached or 0)) for c in player.characters],
        *[(s.iid, s.card_id, 0) for s in player.stages],
    ]
    for src_iid, cid, don in sources:
        for timing in ("your_turn", "opponent_turn"):
            if timing == "your_turn" and not my_turn:
                continue
            if timing == "opponent_turn" and my_turn:
                continue
            for ability in get_abilities_readonly(cid, timing):
                if not ability_is_runnable(ability):
                    continue
                if not any(
                    o.get("op") in {"set_base_power", "continuous_set_base_power"}
                    and str(o.get("target_kind") or "") == "leader"
                    for o in (ability.get("ops") or [])
                ):
                    continue
                if not _ability_board_conditions_ok(
                    state, seat, ability, catalog, don_attached=don, source_iid=src_iid
                ):
                    continue
                for op in ability.get("ops") or []:
                    if op.get("op") not in {"set_base_power", "continuous_set_base_power"}:
                        continue
                    if str(op.get("target_kind") or "") != "leader":
                        continue
                    amt = int(op.get("amount") or 0)
                    if amt > 0:
                        best = amt if best is None else max(best, amt)
    return best


def _static_power_bonus(
    state: MatchState,
    seat: int,
    iid: str,
    card_id: str,
    don_attached: int,
    catalog: CatalogFn,
) -> int:
    """Continuous [DON!! xN] self-power from ability text / effect library."""
    from battle.effect_library import static_power_abilities

    player = state.player(seat)
    foe = state.player(state.other(seat))
    info = catalog(card_id)
    my_turn = state.turn_seat == seat
    bonus = 0
    self_negated = effects_negated_now(state, seat, iid, catalog)
    for ability in [] if self_negated else static_power_abilities(card_id, info):
        timing = str(ability.get("timing") or "")
        if timing == "your_turn" and not my_turn:
            continue
        if timing == "opponent_turn" and my_turn:
            continue
        if not _ability_board_conditions_ok(
            state, seat, ability, catalog, don_attached=don_attached, source_iid=iid
        ):
            continue
        for op in ability.get("ops") or []:
            if op.get("op") == "buff_self":
                amt = int(op.get("amount") or 0)
                if op.get("per_own_name"):
                    # "+N for every [Name]" counts your Leader and Characters with that exact name (OP18-005 Q&A).
                    want = str(op["per_own_name"])
                    amt *= sum(
                        1 for cid in (player.leader_card_id, *(ch.card_id for ch in player.characters)) if _card_name_has(catalog(cid), want)
                    )
                elif op.get("per_rested_don"):
                    step = max(1, int(op["per_rested_don"]))
                    amt *= int(player.don_rested or 0) // step
                elif op.get("per_hand_cards"):
                    # 「+1000 power for every card in your hand」(OP01-072).
                    step = max(1, int(op["per_hand_cards"]))
                    amt *= len(player.hand) // step
                elif op.get("per_trash_cards"):
                    step = max(1, int(op["per_trash_cards"]))
                    amt *= len(player.trash) // step
                elif op.get("per_trash_events"):
                    step = max(1, int(op["per_trash_events"]))
                    ev = 0
                    for tid in player.trash:
                        tinfo = catalog(tid)
                        if card_type_of(tinfo) == "event":
                            ev += 1
                    amt *= ev // step
                elif op.get("per_distinct_own_char_names"):
                    names = set()
                    for ch in player.characters:
                        ninfo = catalog(ch.card_id) or {}
                        # HK paper uses Chinese card names; prefer name then name_en.
                        # Normalize middle-dot variants so 「蒙其・D・魯夫」==「蒙其·D·鲁夫」.
                        raw = str(ninfo.get("name") or ninfo.get("name_en") or ch.card_id).strip().lower()
                        for a, b in (("・", "."), ("·", "."), ("．", "."), (" ", ""), ("-", ".")):
                            raw = raw.replace(a, b)
                        if raw:
                            names.add(raw)
                    amt *= max(0, len(names))
                elif op.get("per_own_chars"):
                    step = max(1, int(op["per_own_chars"]))
                    amt *= len(player.characters) // step
                bonus += amt
    # Continuous board auras from other own cards (stages / characters / leader).
    bonus += _board_power_aura_bonus(state, seat, iid, card_id, catalog)
    return bonus


def _aura_cost_ok(
    state: MatchState,
    seat: int,
    target_iid: str,
    target_info: dict[str, Any],
    op: dict[str, Any],
    catalog: CatalogFn,
    player: PlayerState,
) -> bool:
    """Honor cost_* / base_cost_* / base_power_* / color / exclude_name on live board auras.

    Scripts mode: 「cost」 is the current cost and 「base power」 the current base power."""
    if target_iid == "leader":
        return not any(
            op.get(k) is not None
            for k in ("cost_lte", "cost_eq", "cost_gte", "base_cost_lte", "base_cost_gte", "base_cost_eq",
                      "base_power_lte", "base_power_eq")
        )
    # ST21-011 / ST30-003: 「with N base power or less」/「with N base power」.
    inst = next((c for c in player.characters if c.iid == target_iid), None) if _cs_scripts_mode() else None
    if op.get("base_power_lte") is not None or op.get("base_power_eq") is not None:
        base = current_base_power(state, seat, inst, catalog) if inst is not None else printed_power(target_info)
        if op.get("base_power_lte") is not None and base > int(op["base_power_lte"]):
            return False
        if op.get("base_power_eq") is not None and base != int(op["base_power_eq"]):
            return False
    if inst is not None and op.get("color") and not _info_has_color(target_info, str(op["color"])):
        return False
    if inst is not None and op.get("exclude_name"):
        from battle.effects import _card_excluded_by_name

        if _card_excluded_by_name(target_info, str(op["exclude_name"])):
            return False
    printed = printed_cost(target_info)
    cost = printed
    if inst is not None and any(op.get(k) is not None for k in ("cost_lte", "cost_gte", "cost_eq")):
        cost = effective_character_cost(state, seat, inst, catalog)
    if op.get("cost_lte") is not None and cost > int(op["cost_lte"]):
        return False
    if op.get("cost_gte") is not None and cost < int(op["cost_gte"]):
        return False
    if op.get("cost_eq") is not None and cost != int(op["cost_eq"]):
        return False
    if op.get("base_cost_lte") is not None and printed > int(op["base_cost_lte"]):
        return False
    if op.get("base_cost_gte") is not None and printed < int(op["base_cost_gte"]):
        return False
    if op.get("base_cost_eq") is not None and printed != int(op["base_cost_eq"]):
        return False
    return True


def _board_power_aura_bonus(
    state: MatchState,
    seat: int,
    target_iid: str,
    target_card_id: str,
    catalog: CatalogFn,
) -> int:
    """Live +power from own board your_turn/opponent_turn buff_all_own / buff-leader auras."""
    from battle.effect_library import ability_is_runnable, get_abilities_readonly

    player = state.player(seat)
    my_turn = state.turn_seat == seat
    bonus = 0
    sources: list[tuple[str, str, int]] = [
        ("leader", player.leader_card_id, int(player.leader_don or 0)),
    ]
    sources.extend((c.iid, c.card_id, int(c.don_attached or 0)) for c in player.characters)
    sources.extend((s.iid, s.card_id, 0) for s in player.stages)
    target_info = catalog(target_card_id)
    for src_iid, src_cid, don_att in sources:
        if _cs_scripts_mode() and not _script_has_op(src_cid, "buff", "buff_all_own"):
            continue
        if (src_iid == "leader" or any(c.iid == src_iid for c in player.characters)) and effects_negated_now(
            state, seat, src_iid, catalog
        ):
            continue
        for timing in ("your_turn", "opponent_turn"):
            if timing == "your_turn" and not my_turn:
                continue
            if timing == "opponent_turn" and my_turn:
                continue
            for ability in get_abilities_readonly(src_cid, timing):
                if not ability_is_runnable(ability):
                    continue
                if not any(
                    str(o.get("op") or "") in {"buff", "buff_all_own"} and int(o.get("amount") or 0)
                    for o in ability.get("ops") or []
                ):
                    continue
                if not _ability_board_conditions_ok(
                    state, seat, ability, catalog, don_attached=don_att, source_iid=src_iid
                ):
                    continue
                for op in ability.get("ops") or []:
                    kind = str(op.get("op") or "")
                    amt = int(op.get("amount") or 0)
                    if not amt:
                        continue
                    board_wide = bool(
                        op.get("all")
                        or op.get("name_contains")
                        or op.get("trait_contains")
                        or op.get("trait_includes")
                        or op.get("trait_all")
                        or op.get("trait_any")
                    )
                    if src_iid == target_iid:
                        if kind == "buff_all_own":
                            if op.get("exclude_self"):
                                continue
                        elif kind == "buff":
                            if not board_wide or op.get("exclude_self"):
                                # 「All of your {X} Characters other than this Character」(OP04-012).
                                continue
                        else:
                            continue
                    if kind == "buff_all_own":
                        if target_iid == "leader":
                            if not op.get("include_leader", True):
                                continue
                            if not _op_traits_ok(target_info, op):
                                continue
                        else:
                            if not _op_traits_ok(target_info, op):
                                continue
                            if op.get("exclude_self") and src_iid == target_iid:
                                continue
                        if not _aura_cost_ok(state, seat, target_iid, target_info, op, catalog, player):
                            continue
                        bonus += amt
                    elif kind == "buff":
                        tk = str(op.get("target_kind") or "")
                        if target_iid == "leader":
                            if tk not in {"leader", "own_leader_or_character"}:
                                continue
                        else:
                            if tk not in {"own_character", "own_leader_or_character", "own_characters"}:
                                continue
                            if not board_wide:
                                # targeted buffs are not live auras
                                continue
                        needle = str(op.get("name_contains") or "").strip()
                        if needle and not any(
                            _card_name_has(target_info, p) for p in needle.split("|") if p.strip()
                        ):
                            continue
                        trait = str(op.get("trait_contains") or op.get("trait_includes") or "").strip()
                        if (trait or op.get("trait_all") or op.get("trait_any")) and not _op_traits_ok(
                            target_info, op
                        ):
                            continue
                        if not _aura_cost_ok(state, seat, target_iid, target_info, op, catalog, player):
                            continue
                        bonus += amt
    return bonus


def _foe_character_power_aura(
    state: MatchState,
    seat: int,
    target_iid: str,
    catalog: CatalogFn,
) -> int:
    """Live −power from opponent's board auras (e.g. OP09-004 Jack: all opp Characters −1000)."""
    if target_iid == "leader":
        return 0
    from battle.effect_library import ability_is_runnable, get_abilities_readonly

    foe_seat = state.other(seat)
    foe = state.player(foe_seat)
    bonus = 0
    sources: list[tuple[str, str, int]] = [
        ("leader", foe.leader_card_id, int(foe.leader_don or 0)),
    ]
    sources.extend((c.iid, c.card_id, int(c.don_attached or 0)) for c in foe.characters)
    sources.extend((s.iid, s.card_id, 0) for s in foe.stages)
    for src_iid, src_cid, don_att in sources:
        for timing in ("your_turn", "opponent_turn"):
            # Timing is relative to the aura controller (foe).
            if timing == "your_turn" and state.turn_seat != foe_seat:
                continue
            if timing == "opponent_turn" and state.turn_seat == foe_seat:
                continue
            for ability in get_abilities_readonly(src_cid, timing):
                if not ability_is_runnable(ability):
                    continue
                if not any(str(o.get("op") or "") == "buff" and int(o.get("amount") or 0) < 0 for o in ability.get("ops") or []):
                    continue
                if not _ability_board_conditions_ok(
                    state, foe_seat, ability, catalog, don_attached=don_att, source_iid=src_iid
                ):
                    continue
                for op in ability.get("ops") or []:
                    if str(op.get("op") or "") != "buff":
                        continue
                    amt = int(op.get("amount") or 0)
                    if amt >= 0:
                        continue
                    tk = str(op.get("target_kind") or "").strip().lower()
                    if tk not in {"opponent_character", "opponent_characters", "all_opponent_characters"}:
                        continue
                    # Continuous all-opp Character debuff (Jack / rested auras).
                    if not (op.get("all") or op.get("optional") is False):
                        continue
                    bonus += amt
    return bonus


def _don_on_field(player: PlayerState) -> int:
    """Total DON!! cards on a player's field (cost area + attached)."""
    attached = int(player.leader_don or 0) + sum(int(c.don_attached or 0) for c in player.characters)
    return int(player.don_active or 0) + int(player.don_rested or 0) + attached


def don_deck_cap(player: PlayerState) -> int:
    """Printed DON!! deck size (10 unless a leader rule shrinks it)."""
    n = int(getattr(player, "don_deck_size", 0) or 0)
    return n if n > 0 else 10


def don_deck_room(player: PlayerState) -> int:
    return max(0, don_deck_cap(player) - int(player.don_given or 0))


def _leader_don_deck_size(leader_card_id: str) -> int:
    from battle.effect_library import get_abilities

    cap = 10
    for ab in get_abilities(leader_card_id) or []:
        for op in ab.get("ops") or []:
            if str(op.get("op") or "") == "rule_don_deck_size":
                try:
                    cap = max(1, min(10, int(op.get("count") or 10)))
                except (TypeError, ValueError):
                    cap = 10
    return cap


_OWN_POWER_GATE_ACTIVE: set[tuple[Any, ...]] = set()



def _card_name_has(info: dict[str, Any], needle: str) -> bool:
    from battle import card_scripts

    if card_scripts.scripts_mode():
        from battle.effects import _card_has_name

        return _card_has_name(info, needle)
    names = f"{info.get('name') or ''} {info.get('name_en') or ''}".lower()
    return (needle or "").strip().lower() in names


def _trigger_gate_ok(
    state: MatchState, seat: int, ability: dict[str, Any], catalog: CatalogFn, *, don_attached: int = 0, source_iid: str | None = None
) -> bool:
    """Conditions of an effect that has just triggered.

    Scripts mode: only when it may trigger ([Your Turn], [DON!! xN]); an 「If …」 is read when its turn comes
    (``trigger_queue._ready``). Legacy mode: everything now.
    """
    if _cs_scripts_mode():
        ability = {k: v for k, v in ability.items() if k in _TRIGGER_GATES}
    return _ability_board_conditions_ok(state, seat, ability, catalog, don_attached=don_attached, source_iid=source_iid)


_TRIGGER_GATES = {"require_your_turn", "require_opponent_turn", "require_don_attached_gte"}


def _ability_board_conditions_ok(
    state: MatchState,
    seat: int,
    ability: dict[str, Any],
    catalog: CatalogFn,
    *,
    don_attached: int = 0,
    source_iid: str | None = None,
) -> bool:
    """Shared gates for continuous cost / hand-cost abilities."""
    player = state.player(seat)
    foe = state.player(state.other(seat))
    my_turn = state.turn_seat == seat
    if source_iid and _cs_scripts_mode() and effects_negated_now(state, seat, source_iid, catalog):
        return False
    if ability.get("require_your_turn") and not my_turn:
        return False
    if ability.get("require_opponent_turn") and my_turn:
        return False
    if ability.get("require_all_don_rested"):
        # All DON!! on field are rested ⇒ no active DON!! remaining.
        if int(player.don_active or 0) > 0:
            return False
        if _cs_scripts_mode() and (int(player.leader_don or 0) or any(int(c.don_attached or 0) for c in player.characters)):
            # A given DON!! card is not rested (Q&A OP02-027).
            return False
    if ability.get("require_source_active"):
        src = None
        if source_iid and source_iid != "leader":
            src = next((c for c in player.characters if c.iid == source_iid), None)
        if src is None or bool(getattr(src, "rested", False)):
            return False
    if ability.get("require_source_rested") or ability.get("while_rested"):
        src = None
        if source_iid and source_iid != "leader":
            src = next((c for c in player.characters if c.iid == source_iid), None)
            if src is None:
                src = next((s for s in player.stages if s.iid == source_iid), None)
        if src is None or not bool(getattr(src, "rested", False)):
            return False
    if ability.get("require_source_power_gte") is not None:
        need = int(ability["require_source_power_gte"])
        if not source_iid or source_iid == "leader":
            return False
        # Do not call inst_power here: that re-enters board auras and this gate.
        src = next((c for c in player.characters if c.iid == source_iid), None)
        if src is None:
            return False
        don = src.don_attached * 1000 if my_turn else 0
        until = sum(int(e.get("amount") or 0) for e in (src.power_until_end or []))
        current = printed_power(catalog(src.card_id)) + int(src.power_mod or 0) + don + until
        if current < need:
            return False
    if ability.get("require_source_cost_gte") is not None:
        need = int(ability["require_source_cost_gte"])
        if not source_iid or source_iid == "leader":
            return False
        src = next((c for c in player.characters if c.iid == source_iid), None)
        if src is None:
            return False
        if effective_character_cost(state, seat, src, catalog) < need:
            return False
    if ability.get("require_played_this_turn"):
        # Proxy: summoning_sick stays True until next refresh → played this turn.
        src = None
        if source_iid and source_iid != "leader":
            src = next((c for c in player.characters if c.iid == source_iid), None)
        if src is None:
            # Fallback: any matching source card_id on ability summary is not available;
            # require at least one summoning-sick character when source unknown is too loose.
            return False
        if int(getattr(src, "played_turn", -1)) >= 0:
            if int(src.played_turn) != int(state.turn_number or 0):
                return False
        elif not src.summoning_sick:
            return False
    if ability.get("require_activated_this_turn"):
        # Once-per-turn activate already happened this turn.
        if source_iid == "leader":
            if not player.leader_once_used:
                return False
        else:
            src = None
            if source_iid:
                src = next((c for c in player.characters if c.iid == source_iid), None)
            if src is None or not src.once_used:
                return False
    need_don = int(ability.get("require_don_attached_gte") or 0)
    if don_attached < need_don:
        return False
    if ability.get("require_hand_gte") is not None and len(player.hand) < int(ability["require_hand_gte"]):
        return False
    if ability.get("require_hand_lte") is not None and len(player.hand) > int(ability["require_hand_lte"]):
        return False
    if ability.get("require_opp_char_koed_this_turn") and not bool(getattr(player, "opp_char_koed_this_turn", False)):
        return False
    if ability.get("require_life_face_up") and not any(player.life_face[: len(player.life)]):
        # 「If you have a face-up Life card」(EB03-051).
        return False
    if ability.get("require_hand_trashed_by_effect_this_turn") and not bool(
        getattr(player, "hand_trashed_by_effect_this_turn", False)
    ):
        return False
    if ability.get("require_opp_life_left_this_turn") and not bool(
        getattr(player, "opp_life_left_this_turn", False)
    ):
        return False
    if ability.get("require_opp_hand_gte") is not None and len(foe.hand) < int(ability["require_opp_hand_gte"]):
        return False
    if ability.get("require_opp_hand_lte") is not None and len(foe.hand) > int(ability["require_opp_hand_lte"]):
        return False
    if ability.get("require_chars_gte") is not None and len(player.characters) < int(ability["require_chars_gte"]):
        return False
    if ability.get("require_chars_lte") is not None and len(player.characters) > int(ability["require_chars_lte"]):
        return False
    if ability.get("require_no_own_name"):
        # 「If you don't have [Rock]」(OP10-008).
        nm = str(ability["require_no_own_name"])
        if any(_card_name_has(catalog(c.card_id), nm) for c in player.characters):
            return False
    if ability.get("require_no_other_name"):
        name = str(ability.get("require_no_other_name") or "").strip()
        if name:
            opts = [x.strip() for x in name.split("|") if x.strip()] or [name]
            base_eq = ability.get("require_no_other_base_cost_eq")
            n = 0
            for c in player.characters:
                if not any(_card_name_has(catalog(c.card_id), o) for o in opts):
                    continue
                if base_eq is not None:
                    try:
                        if int(printed_cost(catalog(c.card_id))) != int(base_eq):
                            continue
                    except (TypeError, ValueError):
                        continue
                n += 1
            if n > 1:
                return False
    if ability.get("require_life_gte") is not None and len(player.life) < int(ability["require_life_gte"]):
        return False
    if ability.get("require_life_lte") is not None and len(player.life) > int(ability["require_life_lte"]):
        return False
    if ability.get("require_life_less_than_opponent") and not (len(player.life) < len(foe.life)):
        return False
    if ability.get("require_life_lte_opponent") and not (len(player.life) <= len(foe.life)):
        return False
    if ability.get("require_opp_attacker_attribute"):
        # 「when your opponent's Character attacks. If that Character has the <Slash> attribute」(OP11-088).
        atk = state.attack
        if not atk or atk.attacker_iid == "leader" or atk.attacker_seat == seat:
            return False
        a_inst = next((c for c in state.player(atk.attacker_seat).characters if c.iid == atk.attacker_iid), None)
        if a_inst is None:
            return False
        from battle.effects import card_attr_blob

        if str(ability["require_opp_attacker_attribute"]).lower() not in card_attr_blob(catalog(a_inst.card_id)).lower():
            return False
    if ability.get("require_battling_char_attribute"):
        # 「When this Character battles <Strike> attribute Characters」(ST05-010): the other side of the
        # current battle is a Character with that attribute.
        atk = state.attack
        if not atk or not source_iid:
            return False
        a_iid = str(atk.attacker_iid or "")
        d_iid = str(atk.blocker_iid or atk.target_iid or "")
        if source_iid == a_iid and int(atk.attacker_seat) == seat:
            other_seat, other_iid = state.other(seat), d_iid
        elif source_iid == d_iid and int(atk.attacker_seat) != seat:
            other_seat, other_iid = int(atk.attacker_seat), a_iid
        else:
            return False
        if not other_iid or other_iid == "leader":
            return False
        o_inst = next((c for c in state.player(other_seat).characters if c.iid == other_iid), None)
        if o_inst is None:
            return False
        from battle.effects import card_attr_blob as _attr_blob

        if str(ability["require_battling_char_attribute"]).lower() not in _attr_blob(catalog(o_inst.card_id)).lower():
            return False
    if ability.get("require_own_chars_all_trait"):
        # 「when you only have Characters with a type including "GERMA"」(OP11-043 / OP11-046).
        need = str(ability["require_own_chars_all_trait"])
        if not all(_info_has_trait(catalog(c.card_id), need) for c in player.characters):
            return False
    if ability.get("require_other_chars_trait"):
        trait = str(ability["require_other_chars_trait"])
        opts = [t.strip() for t in trait.split("|") if t.strip()] or [trait]
        src = source_iid
        color = str(ability.get("require_chars_color") or "").strip()
        excl = str(ability.get("require_other_exclude_name") or "").strip()
        found = False
        for c in player.characters:
            if src and c.iid == src:
                continue
            info = catalog(c.card_id)
            if not any(_info_has_trait(info, t) for t in opts):
                continue
            if color and not _info_has_color(info, color):
                continue
            if excl and any(_card_name_has(info, p) for p in excl.split("|") if p.strip()):
                continue
            found = True
            break
        if not found:
            return False
    elif ability.get("require_chars_color"):
        color = str(ability["require_chars_color"]).strip()
        if color and not any(_info_has_color(catalog(c.card_id), color) for c in player.characters):
            return False
    if ability.get("require_don_active_lte") is not None:
        if int(player.don_active or 0) > int(ability["require_don_active_lte"]):
            return False
    if ability.get("require_deck_lte") is not None and len(player.deck) > int(ability["require_deck_lte"]):
        return False
    if ability.get("require_trash_gte") is not None and len(player.trash) < int(ability["require_trash_gte"]):
        return False
    if ability.get("require_trash_lte") is not None and len(player.trash) > int(ability["require_trash_lte"]):
        # 「If you have 14 or less cards in your trash」 complement of a 15+ upgrade (OP04-094/095).
        return False
    if ability.get("require_trash_events_gte") is not None:
        n = sum(1 for cid in player.trash if card_type_of(catalog(cid)) == "event")
        # The Event being activated is already in the trash and counts too (Q&A Q986, OP12-059).
        if n < int(ability["require_trash_events_gte"]):
            return False
    if ability.get("require_opp_rested_chars_gte") is not None:
        rested = sum(1 for c in foe.characters if c.rested)
        if rested < int(ability["require_opp_rested_chars_gte"]):
            return False
    # 「the number of cards in your hand is at least N less than the number in your opponent's hand」(OP09-092).
    if ability.get("require_hand_deficit_gte") is not None and len(player.hand) > len(foe.hand) - int(
        ability["require_hand_deficit_gte"]
    ):
        return False
    if ability.get("require_don_field_deficit_gte") is not None:
        if _don_on_field(player) > _don_on_field(foe) - int(ability["require_don_field_deficit_gte"]):
            return False
    if ability.get("require_don_field_gte") is not None:
        if _don_on_field(player) < int(ability["require_don_field_gte"]):
            return False
    if ability.get("require_don_rested_gte") is not None:
        if int(player.don_rested or 0) < int(ability["require_don_rested_gte"]):
            return False
    if ability.get("require_opp_don_field_gte") is not None:
        if _don_on_field(foe) < int(ability["require_opp_don_field_gte"]):
            return False
    if ability.get("require_opp_don_field_lte") is not None and _don_on_field(foe) > int(ability["require_opp_don_field_lte"]):
        return False
    if ability.get("require_either_don_field_gte") is not None:
        need = int(ability["require_either_don_field_gte"])
        if _don_on_field(player) < need and _don_on_field(foe) < need:
            return False
    if ability.get("require_either_don_field_lte") is not None:
        need = int(ability["require_either_don_field_lte"])
        if _don_on_field(player) > need and _don_on_field(foe) > need:
            return False
    if ability.get("require_either_life_lte") is not None:
        need = int(ability["require_either_life_lte"])
        if len(player.life) > need and len(foe.life) > need:
            return False
    if ability.get("require_either_life_gte") is not None:
        need = int(ability["require_either_life_gte"])
        if len(player.life) < need and len(foe.life) < need:
            return False
    if ability.get("require_don_field_lte") is not None:
        if _don_on_field(player) > int(ability["require_don_field_lte"]):
            return False
    if ability.get("require_turn_gte") is not None:
        # Paper 「自己第N回合之後」= this player's Nth turn or later (turns_completed is ended turns).
        my_turn_n = int(player.turns_completed or 0) + 1
        if my_turn_n < int(ability["require_turn_gte"]):
            return False
    if ability.get("require_don_field_0_or_gte") is not None:
        n = _don_on_field(player)
        gte = int(ability["require_don_field_0_or_gte"])
        if not (n == 0 or n >= gte):
            return False
    if ability.get("require_opp_char_power_gte") is not None:
        need = int(ability["require_opp_char_power_gte"])
        if not any(inst_power(state, state.other(seat), c.iid, catalog) >= need for c in foe.characters):
            return False
    if ability.get("require_own_char_power_gte") is not None and not ability.get("require_own_name_contains"):
        # "If you have a Character with N power or more [and a type including X]" (OP16-005).
        # With a name (OP15-080 「[Gecko Moria] with 10000 power」) the later check covers Leader too.
        need_pow = int(ability["require_own_char_power_gte"])
        want_trait = str(ability.get("require_chars_trait") or "").strip()
        if not any(
            inst_power(state, seat, c.iid, catalog) >= need_pow
            and (not want_trait or _info_has_trait(catalog(c.card_id), want_trait))
            for c in player.characters
        ):
            return False
    if ability.get("require_no_own_char_cost_gte") is not None:
        # "If you have no Characters with [type X and] a cost of N or more" (OP16-017).
        need_cost = int(ability["require_no_own_char_cost_gte"])
        want_trait = str(ability.get("require_chars_trait") or "").strip()
        if any(
            effective_character_cost(state, seat, c, catalog) >= need_cost
            and (not want_trait or _info_has_trait(catalog(c.card_id), want_trait))
            for c in player.characters
        ):
            return False
    if ability.get("require_leader_name_includes"):
        # "If your Leader's card name includes 'Ace'" (OP16-015): substring of the printed name.
        lead_info = catalog(player.leader_card_id) or {}
        needle = str(ability["require_leader_name_includes"]).strip().lower()
        names = " ".join(str(lead_info.get(k) or "") for k in ("name_en", "name")).lower()
        if needle not in names:
            return False
    if ability.get("require_only_own_chars_trait"):
        # "If the only Characters on your field are {X} type Characters" — needs at least one (OP16-022 Q&A).
        want_trait = str(ability["require_only_own_chars_trait"])
        if not player.characters or not all(_info_has_trait(catalog(c.card_id), want_trait) for c in player.characters):
            return False
    if ability.get("require_own_distinct_names_gte") is not None:
        # "If you have 5 {X} type Characters with different card names" (OP16-038).
        want_trait = str(ability.get("require_chars_trait") or "").strip()
        # 「both the {A} and {B} types」(EB06-001)
        want_all = [t.strip() for t in str(ability.get("require_chars_trait_and") or "").split("|") if t.strip()]
        names = {
            str((catalog(c.card_id) or {}).get("name_en") or c.card_id)
            for c in player.characters
            if (not want_trait or _info_has_trait(catalog(c.card_id), want_trait))
            and all(_info_has_trait(catalog(c.card_id), t) for t in want_all)
        }
        if len(names) < int(ability["require_own_distinct_names_gte"]):
            return False
    if ability.get("require_own_active_cards_gte") is not None:
        # "You may rest N of your cards" cost: Leader, Characters, Stages and DON!! that are active.
        active = (0 if player.leader_rested else 1) + sum(1 for c in player.characters if not c.rested)
        active += sum(1 for s in (player.stages or []) if not getattr(s, "rested", False))
        active += int(player.don_active or 0)
        if active < int(ability["require_own_active_cards_gte"]):
            return False
    if ability.get("require_opp_leader_power_gte") is not None:
        # "If your opponent's Leader has N power or more" (OP17-034).
        if inst_power(state, state.other(seat), "leader", catalog) < int(ability["require_opp_leader_power_gte"]):
            return False
    if ability.get("require_own_chars_all_cost_gte") is not None:
        # "If you only have Characters with a cost of N or more" (OP18-087).
        need_cost = int(ability["require_own_chars_all_cost_gte"])
        if not player.characters or any(
            effective_character_cost(state, seat, c, catalog) < need_cost for c in player.characters
        ):
            return False
    if ability.get("require_own_name_gte") is not None:
        names = str(ability.get("require_own_name_contains") or "")
        name_opts = [x for x in names.split("|") if x] if names else []
        need_n = int(ability["require_own_name_gte"])
        n = 0
        # 「X cards」(not 「X Characters」) include the Leader when it is (treated as) X.
        if ability.get("require_own_name_include_leader") and name_opts and any(_card_name_has(catalog(player.leader_card_id) or {}, nm) for nm in name_opts):
            n += 1
        for c in player.characters:
            cinfo = catalog(c.card_id)
            if name_opts and not any(_card_name_has(cinfo, nm) for nm in name_opts):
                continue
            n += 1
        if n < need_n:
            return False
    if ability.get("require_leader_battled_opp_char") and not player.leader_battled_opp_char:
        return False
    if ability.get("require_leader_active") and player.leader_rested:
        # 「If your Leader … is active」(OP06-088).
        return False
    # 「If you only have Characters without a Counter」(OP17-118): needs at least 1 Character (Q&A).
    if ability.get("require_own_chars_all_no_counter") and (
        not player.characters or any(printed_counter(catalog(c.card_id)) > 0 for c in player.characters)
    ):
        return False
    if ability.get("require_leader_don_gte") is not None and int(player.leader_don or 0) < int(ability["require_leader_don_gte"]):
        # 「your active [Monkey.D.Luffy] Leader with 3 or more DON!! cards given」(OP18-027).
        return False
    if ability.get("require_self_active") and source_iid:
        # 「If this Character is active」(OP12-024).
        me = next((c for c in player.characters if c.iid == source_iid), None)
        if me is None or me.rested:
            return False
    if ability.get("require_given_don_gte") is not None:
        given = int(player.leader_don or 0) + sum(int(c.don_attached or 0) for c in player.characters)
        if given < int(ability["require_given_don_gte"]):
            return False
    if ability.get("require_opp_given_don_gte") is not None:
        given = int(foe.leader_don or 0) + sum(int(c.don_attached or 0) for c in foe.characters)
        if given < int(ability["require_opp_given_don_gte"]):
            return False
    if ability.get("require_chars_base_cost_count_gte") is not None:
        need_cost = int(ability.get("require_chars_base_cost_gte") or 0)
        need_n = int(ability["require_chars_base_cost_count_gte"])
        n = 0
        for c in player.characters:
            try:
                n += 1 if printed_cost(catalog(c.card_id)) >= need_cost else 0
            except Exception:
                pass
        if n < need_n:
            return False
    if ability.get("require_chars_base_power_count_gte") is not None:
        need_pow = int(ability.get("require_chars_base_power_gte") or 0)
        need_n = int(ability["require_chars_base_power_count_gte"])
        n = 0
        for c in player.characters:
            try:
                n += 1 if _base_power_for_rules(state, seat, c, catalog) >= need_pow else 0
            except Exception:
                pass
        if n < need_n:
            return False
    if ability.get("require_chars_power_count_lte") is not None:
        # 「If you have 2 or less Characters with 5000 power or more」(EB02-022: counts itself).
        need_pow = int(ability.get("require_chars_power_count_threshold") or 0)
        n = sum(1 for c in player.characters if inst_power(state, seat, c.iid, catalog) >= need_pow)
        if n > int(ability["require_chars_power_count_lte"]):
            return False
    if ability.get("require_don_active_gte") is not None:
        if int(player.don_active or 0) < int(ability["require_don_active_gte"]):
            return False
    if ability.get("require_own_name_on_field"):
        needle = str(ability["require_own_name_on_field"]).strip()
        if needle:
            needles = [x.strip() for x in needle.split("|") if x.strip()] or [needle]
            found = any(_card_name_has(catalog(player.leader_card_id), n) for n in needles)
            if not found:
                found = any(
                    any(_card_name_has(catalog(c.card_id), n) for n in needles) for c in player.characters
                )
            if not found:
                found = any(
                    any(_card_name_has(catalog(s.card_id), n) for n in needles)
                    for s in (getattr(player, "stages", None) or [])
                )
            if not found:
                return False
    if ability.get("require_own_name_all"):
        # Every entry (pipe = OR aliases) must match at least one own Character/Leader.
        raw = ability.get("require_own_name_all")
        needles: list[str] = []
        if isinstance(raw, list):
            needles = [str(x).strip() for x in raw if str(x).strip()]
        elif isinstance(raw, str) and raw.strip():
            needles = [x.strip() for x in raw.split(";") if x.strip()]
        need_pow = ability.get("require_chars_base_power_eq")
        for needle in needles:
            opts = [x.strip() for x in needle.split("|") if x.strip()] or [needle]
            found = False
            if need_pow is not None:
                want = int(need_pow)
                for c in player.characters:
                    info = catalog(c.card_id)
                    if _base_power_for_rules(state, seat, c, catalog) != want:
                        continue
                    if any(_card_name_has(info, opt) for opt in opts):
                        found = True
                        break
            else:
                pool = [catalog(player.leader_card_id)] + [catalog(c.card_id) for c in player.characters]
                found = any(_card_name_has(info, opt) for info in pool for opt in opts)
            if not found:
                return False
    elif ability.get("require_chars_base_power_eq") is not None:
        want = int(ability["require_chars_base_power_eq"])
        if not any(_base_power_for_rules(state, seat, c, catalog) == want for c in player.characters):
            return False
    if ability.get("require_no_own_name_on_field"):
        needle = str(ability["require_no_own_name_on_field"]).strip()
        if needle:
            opts = [x.strip() for x in needle.split("|") if x.strip()] or [needle]
            if any(_card_name_has(catalog(c.card_id), opt) for c in player.characters for opt in opts):
                return False
    if ability.get("require_no_name_on_field"):
        needle = str(ability["require_no_name_on_field"]).strip()
        if needle:
            opts = [x.strip() for x in needle.split("|") if x.strip()] or [needle]
            for s in (seat, state.other(seat)):
                for c in state.player(s).characters:
                    if any(_card_name_has(catalog(c.card_id), opt) for opt in opts):
                        return False
    if ability.get("require_chars_base_cost_count_lte") is not None:
        need_cost = int(ability.get("require_chars_base_cost_gte") or 0)
        need_n = int(ability["require_chars_base_cost_count_lte"])
        n = 0
        for c in player.characters:
            try:
                n += 1 if printed_cost(catalog(c.card_id)) >= need_cost else 0
            except Exception:
                pass
        if n > need_n:
            return False
    if ability.get("require_own_char_cost_gte") is not None:
        gte = int(ability["require_own_char_cost_gte"])
        trait = str(ability.get("require_chars_trait") or "").strip()
        cap = ability.get("require_own_char_cost_count_lte")
        need_n = int(ability.get("require_own_char_cost_count_gte") or (0 if cap is not None else 1))
        n = 0
        for c in player.characters:
            if effective_character_cost(state, seat, c, catalog) < gte:
                continue
            if trait and not _info_has_trait(catalog(c.card_id), trait):
                continue
            n += 1
        if n < need_n:
            return False
        if cap is not None and n > int(cap):
            # 「if you do not have 5 Characters with a cost of 5 or more」(OP09-051).
            return False
    if ability.get("vs_leader_only") or ability.get("require_vs_leader"):
        tgt = getattr(state, "_attack_target_iid", None)
        if tgt is None and state.attack:
            tgt = state.attack.target_iid
        if tgt != "leader":
            return False
    if ability.get("require_field_char_cost_gte") is not None:
        gte = int(ability["require_field_char_cost_gte"])
        has = False
        for s in (seat, state.other(seat)):
            for c in state.player(s).characters:
                if effective_character_cost(state, s, c, catalog) >= gte:
                    has = True
                    break
            if has:
                break
        if not has:
            return False
    for key, seats in (
        ("require_field_char_cost_0_or_gte", (seat, state.other(seat))),
        ("require_opp_char_cost_0_or_gte", (state.other(seat),)),
    ):
        # 「If there is a Character with a cost of 0 or with a cost of 8 or more」(OP14-090/094/098/120).
        if ability.get(key) is None:
            continue
        gte = int(ability[key])
        costs = [effective_character_cost(state, s, c, catalog) for s in seats for c in state.player(s).characters]
        if not any(v == 0 or v >= gte for v in costs):
            return False
    if ability.get("require_field_char_base_power_gte") is not None:
        gte = int(ability["require_field_char_base_power_gte"])
        has = False
        for s in (seat, state.other(seat)):
            for c in state.player(s).characters:
                if _base_power_for_rules(state, s, c, catalog) >= gte:
                    has = True
                    break
            if has:
                break
        if not has:
            return False
    if ability.get("require_field_char_power_gte") is not None:
        gte = int(ability["require_field_char_power_gte"])
        has = False
        for s in (seat, state.other(seat)):
            for c in state.player(s).characters:
                if inst_power(state, s, c.iid, catalog) >= gte:
                    has = True
                    break
            if has:
                break
        if not has:
            return False
    if ability.get("require_opp_chars_count_gte") is not None:
        need_n = int(ability["require_opp_chars_count_gte"])
        need_pow = ability.get("require_opp_chars_base_power_gte")
        if need_pow is not None:
            count = 0
            for fc in foe.characters:
                if _base_power_for_rules(state, foe.seat, fc, catalog) >= int(need_pow):
                    count += 1
            if count < need_n:
                return False
        elif ability.get("require_opp_chars_base_cost_gte") is not None:
            # 「2 or more Characters with a base cost of 4 or more」(ST38-013)
            need_cost = int(ability["require_opp_chars_base_cost_gte"])
            if sum(printed_cost(catalog(c.card_id)) >= need_cost for c in foe.characters) < need_n:
                return False
        elif len(foe.characters) < need_n:
            return False
    if ability.get("require_chars_cost_sum_gte") is not None:
        total = 0
        for c in player.characters:
            try:
                total += int(printed_cost(catalog(c.card_id)))
            except Exception:
                pass
        if total < int(ability["require_chars_cost_sum_gte"]):
            return False
    if ability.get("require_chars_deficit_gte") is not None:
        if len(player.characters) > len(foe.characters) - int(ability["require_chars_deficit_gte"]):
            return False
    if ability.get("require_rested_cards_gte") is not None:
        rested = int(player.don_rested or 0) + sum(1 for c in player.characters if c.rested)
        if player.leader_rested:
            rested += 1
        rested += sum(1 for s in (getattr(player, "stages", None) or []) if getattr(s, "rested", False))
        if rested < int(ability["require_rested_cards_gte"]):
            return False
    if ability.get("require_opp_rested_cards_gte") is not None:
        # 「your opponent has 5 or more rested cards」(OP11-023): DON!!, Leader, Characters and Stages.
        rested = int(foe.don_rested or 0) + sum(1 for c in foe.characters if c.rested) + (1 if foe.leader_rested else 0)
        rested += sum(1 for s in (getattr(foe, "stages", None) or []) if getattr(s, "rested", False))
        if rested < int(ability["require_opp_rested_cards_gte"]):
            return False
    if ability.get("require_opp_life_lte") is not None and len(foe.life) > int(ability["require_opp_life_lte"]):
        return False
    if ability.get("require_opp_life_gte") is not None and len(foe.life) < int(ability["require_opp_life_gte"]):
        return False
    total_gte = ability.get("require_total_life_gte")
    if total_gte is not None and len(player.life) + len(foe.life) < int(total_gte):
        return False
    if ability.get("require_total_life_lte") is not None:
        if len(player.life) + len(foe.life) > int(ability["require_total_life_lte"]):
            return False
    if ability.get("require_life_plus_hand_lte") is not None:
        if len(player.life) + len(player.hand) > int(ability["require_life_plus_hand_lte"]):
            return False
    if ability.get("require_rested_own_chars_gte") is not None:
        trait = str(ability.get("require_rested_own_chars_trait") or "").strip()
        opts = [t.strip() for t in trait.split("|") if t.strip()] if trait else []
        rested = 0
        for c in player.characters:
            if not c.rested:
                continue
            if opts and not any(_info_has_trait(catalog(c.card_id), t) for t in opts):
                continue
            # ST16-005: 「If you have a rested [Uta]」.
            rname = str(ability.get("require_rested_own_chars_name") or "").strip()
            if rname and not _card_name_has(catalog(c.card_id), rname):
                continue
            rested += 1
        if rested < int(ability["require_rested_own_chars_gte"]):
            return False
    elif ability.get("require_rested_own_chars_trait"):
        # Trait filter without count still requires at least one matching rested Character.
        trait = str(ability["require_rested_own_chars_trait"])
        opts = [t.strip() for t in trait.split("|") if t.strip()] or [trait]
        if not any(
            c.rested and any(_info_has_trait(catalog(c.card_id), t) for t in opts) for c in player.characters
        ):
            return False
    if ability.get("require_field_chars_cost_count_gte") is not None:
        need_cost = int(ability.get("require_field_chars_cost_gte") or ability.get("require_chars_base_cost_gte") or 0)
        need_n = int(ability["require_field_chars_cost_count_gte"])
        n = 0
        for s in (seat, state.other(seat)):
            for c in state.player(s).characters:
                try:
                    if effective_character_cost(state, s, c, catalog) >= need_cost:
                        n += 1
                except Exception:
                    pass
        if n < need_n:
            return False
    if ability.get("require_own_trigger_chars_gte") is not None:
        need_n = int(ability["require_own_trigger_chars_gte"])
        n = sum(1 for c in player.characters if card_has_trigger(catalog(c.card_id)))
        if n < need_n:
            return False
    if ability.get("require_hand_only_chars_no_counter"):
        for cid in player.hand:
            info = catalog(cid)
            if card_type_of(info) != "character":
                return False
            if printed_counter(info) > 0:
                return False
    if ability.get("require_all_chars_trait"):
        if not _chars_all_have_trait(player, str(ability["require_all_chars_trait"]), catalog):
            return False
    if ability.get("require_chars_trait") and ability.get("require_chars_trait_gte") is not None:
        trait = str(ability["require_chars_trait"])
        opts = [t.strip() for t in trait.split("|") if t.strip()] or [trait]
        n = sum(
            1
            for c in player.characters
            if any(_info_has_trait(catalog(c.card_id), t) for t in opts)
            and (not ability.get("require_chars_color") or _info_has_color(catalog(c.card_id), str(ability["require_chars_color"])))
        )
        if n < int(ability["require_chars_trait_gte"]):
            return False
    if ability.get("require_distinct_own_chars_trait_gte") is not None:
        trait = str(
            ability.get("require_distinct_own_chars_trait")
            or ability.get("require_chars_trait")
            or ""
        )
        opts = [t.strip() for t in trait.split("|") if t.strip()] if trait else []
        names: set[str] = set()
        for c in player.characters:
            info = catalog(c.card_id) or {}
            if opts and not any(_info_has_trait(info, t) for t in opts):
                continue
            raw = str(info.get("name") or info.get("name_en") or c.card_id).strip().lower()
            for a, b in (("・", "."), ("·", "."), ("．", "."), (" ", ""), ("-", ".")):
                raw = raw.replace(a, b)
            if raw:
                names.add(raw)
        if len(names) < int(ability["require_distinct_own_chars_trait_gte"]):
            return False
    if ability.get("require_trash_names_all"):
        # AND of OR-groups: "NameA|別名A&NameB|別名B"
        # Card names match exactly: [Chessmarimo] is neither [Chess] nor [Kuromarimo] (OP08-006 Q&A).
        from battle.effects import _card_has_name

        groups = [g.strip() for g in str(ability["require_trash_names_all"]).split("&") if g.strip()]
        trash_infos = [catalog(cid) or {} for cid in player.trash]
        for g in groups:
            needles = [x.strip() for x in g.split("|") if x.strip()]
            if needles and not any(_card_has_name(info, n) for info in trash_infos for n in needles):
                return False
    if (
        ability.get("require_leader_trait")
        and not ability.get("require_leader_name_or_trait")
        and not ability.get("require_leader_trait_or_attribute")
    ):
        lead = catalog(player.leader_card_id)
        trait_req = str(ability["require_leader_trait"])
        # Support OR lists encoded as "A|B" (e.g. Land of Wano|Whitebeard Pirates).
        opts = [t.strip() for t in trait_req.split("|") if t.strip()] or [trait_req]
        if not any(_info_has_trait(lead, t) for t in opts):
            return False
    if (
        ability.get("require_leader_name")
        and not ability.get("require_leader_name_or_trait")
        and not ability.get("require_leader_name_or_multicolor")
    ):
        needles = [x.strip() for x in str(ability["require_leader_name"]).split("|") if x.strip()]
        info = catalog(player.leader_card_id)
        if needles and not any(_card_name_has(info, n) for n in needles):
            return False
    if ability.get("require_leader_multicolor"):
        lead = catalog(player.leader_card_id)
        colors = normalize_colors(lead.get("colors_en") or lead.get("colors"))
        if len(colors) < 2:
            return False
    if ability.get("require_leader_monocolor"):
        lead = catalog(player.leader_card_id)
        colors = normalize_colors(lead.get("colors_en") or lead.get("colors"))
        if len(colors) != 1:
            return False
    if ability.get("require_leader_color"):
        lead = catalog(player.leader_card_id)
        colors = normalize_colors(lead.get("colors_en") or lead.get("colors"))
        want = str(ability["require_leader_color"]).strip().lower()
        aliases = {
            "blue": {"blue", "藍", "蓝"},
            "red": {"red", "紅", "红"},
            "green": {"green", "綠", "绿"},
            "yellow": {"yellow", "黃", "黄"},
            "black": {"black", "黑"},
            "purple": {"purple", "紫"},
        }
        opts = [x.strip() for x in want.split("|") if x.strip()] or [want]
        expanded: set[str] = set()
        for o in opts:
            expanded |= {a.lower() for a in aliases.get(o, (o,))}
            expanded.add(o)
        color_blob = {str(c).strip().lower() for c in colors}
        if not (expanded & color_blob):
            return False
    if ability.get("require_leader_name_or_multicolor"):
        needles = [x.strip() for x in str(ability.get("require_leader_name") or "").split("|") if x.strip()]
        info = catalog(player.leader_card_id)
        name_ok = bool(needles) and any(_card_name_has(info, n) for n in needles)
        colors = normalize_colors(info.get("colors_en") or info.get("colors"))
        if not name_ok and len(colors) < 2:
            return False
    if ability.get("require_leader_attribute"):
        want = str(ability["require_leader_attribute"]).strip().lower()
        info = catalog(player.leader_card_id)
        from battle.effects import card_attr_blob, attr_alias_keys

        blob = card_attr_blob(info).lower()
        opts = [a.strip().lower() for a in want.split("|") if a.strip()] or [want]
        attr_ok = not opts or any(any(k in blob for k in attr_alias_keys(o)) for o in opts)
        if not attr_ok and ability.get("require_leader_trait_or_attribute"):
            # 「has the {X} type or the <Y> attribute」(OP13-025).
            t_opts = [t.strip() for t in str(ability.get("require_leader_trait") or "").split("|") if t.strip()]
            attr_ok = any(_info_has_trait(info, t) for t in t_opts)
        if not attr_ok:
            return False
    if ability.get("require_opp_leader_attribute"):
        want = str(ability["require_opp_leader_attribute"]).strip().lower()
        info = catalog(foe.leader_card_id)
        from battle.effects import card_attr_blob, attr_alias_keys

        blob = card_attr_blob(info).lower()
        opts = [a.strip().lower() for a in want.split("|") if a.strip()] or [want]
        if opts and not any(any(k in blob for k in attr_alias_keys(o)) for o in opts):
            return False
    if ability.get("require_no_own_char_cost_gte") is not None:
        need = int(ability["require_no_own_char_cost_gte"])
        trait = str(ability.get("require_chars_trait") or "")
        found = False
        for c in player.characters:
            cinfo = catalog(c.card_id)
            if printed_cost(cinfo) < need:
                continue
            if trait and not _info_has_trait(cinfo, trait):
                continue
            found = True
            break
        if found:
            return False
    if ability.get("require_own_char_power_gte") is not None:
        need = int(ability["require_own_char_power_gte"])
        names = str(ability.get("require_own_name_contains") or "")
        name_opts = [x for x in names.split("|") if x] if names else []
        trait = str(ability.get("require_chars_trait") or "")
        ok = False
        # Power of the named card can loop back into this gate (OP15-080 Oars ↔ Moria): a nested check counts as unmet.
        guard_key = (seat, names, need, trait)
        if guard_key in _OWN_POWER_GATE_ACTIVE:
            return False
        _OWN_POWER_GATE_ACTIVE.add(guard_key)
        try:
            # 「場上有力量值N以上的『Name』」— Leader or Character.
            lead_info = catalog(player.leader_card_id)
            if (not name_opts or any(_card_name_has(lead_info, n) for n in name_opts)) and (
                not trait or _info_has_trait(lead_info, trait)
            ):
                if inst_power(state, seat, "leader", catalog) >= need:
                    ok = True
            if not ok:
                for c in player.characters:
                    cinfo = catalog(c.card_id)
                    if name_opts and not any(_card_name_has(cinfo, n) for n in name_opts):
                        continue
                    if trait and not _info_has_trait(cinfo, trait):
                        continue
                    if inst_power(state, seat, c.iid, catalog) >= need:
                        ok = True
                        break
        finally:
            _OWN_POWER_GATE_ACTIVE.discard(guard_key)
        if not ok:
            return False
    if ability.get("require_own_char_base_power_gte") is not None:
        # 「自己原本力量值N以上」— own Characters only, printed/base power.
        need = int(ability["require_own_char_base_power_gte"])
        ok = False
        # ST26-001: 「a [San-Gorou] or [Sanji] Character with 7000 base power or more」.
        base_names = [x.strip() for x in str(ability.get("require_own_char_base_power_name") or "").split("|") if x.strip()]
        for c in player.characters:
            cinfo = catalog(c.card_id)
            if base_names and not any(_card_name_has(cinfo, n) for n in base_names):
                continue
            if _base_power_for_rules(state, seat, c, catalog) >= need:
                ok = True
                break
        if not ok:
            return False
    if ability.get("require_own_char_no_base_effect"):
        # 「If you have a Character with no base effect」(P-133).
        from battle.effects import has_base_effect

        if all(has_base_effect(catalog(c.card_id) or {}) for c in player.characters):
            return False
    if ability.get("require_no_own_char_base_power_gte") is not None:
        # "If you have no Characters with N base power or more" (OP18-019).
        need = int(ability["require_no_own_char_base_power_gte"])
        for c in player.characters:
            if _base_power_for_rules(state, seat, c, catalog) >= need:
                return False
    if ability.get("require_other_own_char_power_gte") is not None:
        need = int(ability["require_other_own_char_power_gte"])
        ok = False
        for c in player.characters:
            if source_iid and c.iid == source_iid:
                continue
            if inst_power(state, seat, c.iid, catalog) >= need:
                ok = True
                break
        if not ok:
            return False
    if ability.get("require_opp_chars_count_lte") is not None:
        if len(foe.characters) > int(ability["require_opp_chars_count_lte"]):
            return False
    if ability.get("require_leader_name_or_trait"):
        needles = [x.strip() for x in str(ability.get("require_leader_name") or "").split("|") if x.strip()]
        info = catalog(player.leader_card_id)
        name_ok = bool(needles) and any(_card_name_has(info, n) for n in needles)
        trait = str(ability.get("require_leader_trait") or "")
        trait_ok = bool(trait) and _info_has_trait(info, trait)
        if not name_ok and not trait_ok:
            return False
    if ability.get("require_opp_char_base_power_gte") is not None:
        need = int(ability["require_opp_char_base_power_gte"])
        lead_pow = 0 if _cs_scripts_mode() else printed_power(catalog(foe.leader_card_id))
        if lead_pow < need and not any(_base_power_for_rules(state, foe.seat, c, catalog) >= need for c in foe.characters):
            return False
    if ability.get("require_opp_field_char_base_power_gte") is not None:
        need = int(ability["require_opp_field_char_base_power_gte"])
        if not any(_base_power_for_rules(state, foe.seat, c, catalog) >= need for c in foe.characters):
            return False
    if ability.get("require_opp_char_cost_eq") is not None:
        need = int(ability["require_opp_char_cost_eq"])
        if not any(effective_character_cost(state, state.other(seat), c, catalog) == need for c in foe.characters):
            return False
    if ability.get("require_leader_power_lte") is not None:
        if inst_power(state, seat, "leader", catalog) > int(ability["require_leader_power_lte"]):
            return False
    if ability.get("require_leader_power_gte") is not None and inst_power(state, seat, "leader", catalog) < int(
        ability["require_leader_power_gte"]
    ):
        return False
    if ability.get("require_opp_leader_power_gte") is not None:
        need = int(ability["require_opp_leader_power_gte"])
        if inst_power(state, state.other(seat), "leader", catalog) < need:
            return False
    if ability.get("require_field_char_cost_eq") is not None:
        need = int(ability["require_field_char_cost_eq"])
        has = False
        for s in (seat, state.other(seat)):
            for c in state.player(s).characters:
                if effective_character_cost(state, s, c, catalog) == need:
                    has = True
                    break
            if has:
                break
        if not has:
            return False
    if ability.get("require_field_char_cost_0_or_gte") is not None:
        gte = int(ability["require_field_char_cost_0_or_gte"])
        has = False
        for s in (seat, state.other(seat)):
            for c in state.player(s).characters:
                cost = effective_character_cost(state, s, c, catalog)
                if cost == 0 or cost >= gte:
                    has = True
                    break
            if has:
                break
        if not has:
            return False
    return True


def static_opp_cost_aura(state: MatchState, owner_seat: int, catalog: CatalogFn) -> int:
    """Sum of continuous −cost auras affecting Characters owned by owner_seat."""
    from battle.effect_library import static_cost_abilities

    controller = state.other(owner_seat)
    if state.turn_seat != controller:
        return 0
    player = state.player(controller)
    total = 0
    for ability in static_cost_abilities(player.leader_card_id, catalog(player.leader_card_id)):
        if not _ability_board_conditions_ok(
            state, controller, ability, catalog, don_attached=int(player.leader_don or 0)
        ):
            continue
        for op in ability.get("ops") or []:
            if op.get("op") == "static_reduce_opp_cost":
                total += int(op.get("amount") or 0)
    for ch in player.characters:
        if effects_negated_now(state, controller, ch.iid, catalog):
            continue
        for ability in static_cost_abilities(ch.card_id, catalog(ch.card_id)):
            if not _ability_board_conditions_ok(
                state, controller, ability, catalog, don_attached=int(ch.don_attached or 0)
            ):
                continue
            for op in ability.get("ops") or []:
                if op.get("op") == "static_reduce_opp_cost":
                    total += int(op.get("amount") or 0)
    return total


def effective_character_cost(
    state: MatchState,
    owner_seat: int,
    inst: CardInst,
    catalog: CatalogFn,
) -> int:
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.effects import parse_static_self_cost

    info = catalog(inst.card_id)
    base = printed_cost(info) + int(getattr(inst, "cost_mod", 0) or 0)
    base += sum(int(e.get("amount") or 0) for e in (getattr(inst, "cost_until_end", None) or []))
    base += static_opp_cost_aura(state, owner_seat, catalog)
    # Continuous self +cost (plain or scaled by trash) + board all-trait auras (e.g. OP14-086).
    player = state.player(owner_seat)
    my_turn = state.turn_seat == owner_seat
    seen_static: set[tuple[Any, ...]] = set()
    printed = printed_cost(info)

    def _grant_amt(op: dict[str, Any]) -> int:
        amt = int(op.get("amount") or 0)
        if op.get("per_trash_cards"):
            step = max(1, int(op["per_trash_cards"]))
            amt *= len(player.trash) // step
        elif op.get("per_trash_events"):
            step = max(1, int(op["per_trash_events"]))
            ev = sum(1 for tid in player.trash if card_type_of(catalog(tid)) == "event")
            amt *= ev // step
        return amt

    def _op_applies_to_victim(op: dict[str, Any], *, src_iid: str) -> int | None:
        if op.get("op") != "grant_cost":
            return None
        tk = str(op.get("target_kind") or "self").strip().lower()
        trait = str(op.get("trait_contains") or op.get("trait_includes") or "").strip()
        name_needle = str(op.get("name_contains") or "").strip()
        board_wide = bool(op.get("all") or tk in {"all_own", "own_characters"})
        if tk in {"self", ""}:
            if src_iid != inst.iid:
                return None
        elif tk in {"own_character", "own_characters", "all_own"}:
            # Bare own_character without filters is self-only continuous; board auras need all/trait.
            if not board_wide and not trait and not name_needle:
                if src_iid != inst.iid:
                    return None
            # Optional one-shot named grants are not continuous auras.
            if name_needle and not board_wide and not op.get("all") and tk != "self":
                return None
        else:
            return None
        if trait and not _info_has_trait(info, trait):
            return None
        if op.get("color") and _cs_scripts_mode() and not _info_has_color(info, str(op["color"])):
            return None
        if name_needle:
            blob = " ".join(
                str(x or "")
                for x in (info.get("name"), info.get("name_en"), info.get("name_cn"), inst.card_id)
            ).lower()
            parts = [p.strip().lower() for p in name_needle.replace("|", "/").split("/") if p.strip()]
            if parts and not any(p in blob for p in parts):
                return None
        # Scripts mode: the cost at this point, after one-time changes and the turn player's
        # continuous effects (Q850, Q851: OP10-042 with a -3).
        have = base if _cs_scripts_mode() else printed
        if op.get("cost_gte") is not None and have < int(op["cost_gte"]):
            return None
        if op.get("cost_lte") is not None and have > int(op["cost_lte"]):
            return None
        if op.get("cost_eq") is not None and have != int(op["cost_eq"]):
            return None
        return _grant_amt(op)

    ability_lists: list[list[dict[str, Any]]] = []
    for timing in ("your_turn", "opponent_turn"):
        if timing == "your_turn" and not my_turn:
            continue
        if timing == "opponent_turn" and my_turn:
            continue
        ability_lists.append(list(get_abilities(inst.card_id, timing)))
    # Template fallback for untimed "這張角色卡的費用+N" when not curated.
    for ab in parse_static_self_cost(info):
        timing = str(ab.get("timing") or "")
        if timing == "your_turn" and not my_turn:
            continue
        if timing == "opponent_turn" and my_turn:
            continue
        ability_lists.append([ab])
    for abilities in ability_lists:
        for ability in abilities:
            if not ability_is_runnable(ability):
                continue
            if not any(o.get("op") == "grant_cost" for o in (ability.get("ops") or [])):
                continue
            key = (
                "self",
                ability.get("timing"),
                ability.get("require_trash_gte"),
                ability.get("require_leader_trait"),
                tuple(
                    (
                        o.get("op"),
                        o.get("amount"),
                        o.get("target_kind"),
                        o.get("trait_contains") or o.get("trait_includes"),
                        o.get("per_trash_cards"),
                        o.get("per_trash_events"),
                    )
                    for o in (ability.get("ops") or [])
                    if o.get("op") == "grant_cost"
                ),
            )
            if key in seen_static:
                continue
            if not _ability_board_conditions_ok(
                state,
                owner_seat,
                ability,
                catalog,
                don_attached=int(inst.don_attached or 0),
                source_iid=inst.iid,
            ):
                continue
            applied = False
            for op in ability.get("ops") or []:
                amt = _op_applies_to_victim(op, src_iid=inst.iid)
                if amt is None:
                    continue
                base += amt
                applied = True
            if applied:
                seen_static.add(key)

    # Board auras from other own Characters / Leader / Stages (OP14-086, OP10-042, …).
    sources: list[tuple[str, str, int]] = [
        ("leader", player.leader_card_id, int(player.leader_don or 0)),
        *[(c.iid, c.card_id, int(c.don_attached or 0)) for c in player.characters],
        *[(s.iid, s.card_id, 0) for s in player.stages],
    ]
    for src_iid, cid, don in sources:
        if src_iid == inst.iid:
            continue
        for timing in ("your_turn", "opponent_turn"):
            if timing == "your_turn" and not my_turn:
                continue
            if timing == "opponent_turn" and my_turn:
                continue
            for ability in get_abilities(cid, timing):
                if not ability_is_runnable(ability):
                    continue
                if not any(
                    o.get("op") == "grant_cost"
                    and (
                        o.get("all")
                        or str(o.get("target_kind") or "") in {"all_own", "own_characters", "own_character"}
                    )
                    for o in (ability.get("ops") or [])
                ):
                    continue
                key = (
                    "aura",
                    src_iid,
                    ability.get("timing"),
                    ability.get("require_trash_gte"),
                    tuple(
                        (
                            o.get("amount"),
                            o.get("target_kind"),
                            o.get("trait_contains") or o.get("trait_includes"),
                            o.get("cost_gte"),
                            o.get("cost_lte"),
                            o.get("cost_eq"),
                        )
                        for o in (ability.get("ops") or [])
                        if o.get("op") == "grant_cost"
                    ),
                )
                if key in seen_static:
                    continue
                if not _ability_board_conditions_ok(
                    state, owner_seat, ability, catalog, don_attached=don, source_iid=src_iid
                ):
                    continue
                applied = False
                for op in ability.get("ops") or []:
                    amt = _op_applies_to_victim(op, src_iid=src_iid)
                    if amt is None:
                        continue
                    base += amt
                    applied = True
                if applied:
                    seen_static.add(key)
    return max(0, base)


def effective_play_cost(state: MatchState, seat: int, card_id: str, catalog: CatalogFn, *, as_card: bool = False) -> int:
    """Printed cost after hand_cost reductions from the card itself and board auras.

    ``as_card``: the cost the card has in hand (「a cost of 3 or less」, Q&A ST26-001). What only makes the next
    play cheaper does not change it (Q&A OP02-025)."""
    from battle.effect_library import hand_cost_abilities

    info = catalog(card_id)
    cost = printed_cost(info)
    player = state.player(seat)

    def _apply_ability(ability: dict[str, Any], *, don_attached: int, source_on_board: bool) -> None:
        nonlocal cost
        if ability.get("hand_color") or ability.get("hand_card_type"):
            if not source_on_board:
                return
            want_color = str(ability.get("hand_color") or "").lower()
            want_type = str(ability.get("hand_card_type") or "").lower()
            colors = normalize_colors(info.get("colors_en") or info.get("colors"))
            ctype = card_type_of(info)
            if want_type and ctype != want_type:
                return
            if want_color and want_color not in colors:
                return
        else:
            # "This card in hand −N" only applies when evaluating that card itself.
            # Board auras that filter via op trait/name/cost still apply from the board.
            has_board_filter = any(
                (
                    o.get("trait_contains")
                    or o.get("name_contains")
                    or o.get("cost_gte") is not None
                    or o.get("cost_lte") is not None
                )
                for o in (ability.get("ops") or [])
                if isinstance(o, dict) and o.get("op") == "hand_cost_reduce"
            )
            if source_on_board and not has_board_filter:
                return
            if (not source_on_board) and has_board_filter:
                return
        if not _ability_board_conditions_ok(state, seat, ability, catalog, don_attached=don_attached):
            return
        for op in ability.get("ops") or []:
            if op.get("op") != "hand_cost_reduce":
                continue
            trait = str(op.get("trait_contains") or "").strip()
            if trait and not _info_has_trait(info, trait):
                continue
            name_raw = str(op.get("name_contains") or "").strip().lower()
            if name_raw:
                blob = " ".join(
                    str(x or "")
                    for x in (info.get("name"), info.get("name_en"), info.get("name_cn"), card_id)
                ).lower()
                parts = [p.strip() for p in name_raw.replace("|", "/").split("/") if p.strip()]
                if parts and not any(p in blob for p in parts):
                    continue
            if op.get("cost_gte") is not None and printed_cost(info) < int(op["cost_gte"]):
                continue
            cost += int(op.get("amount") or 0)

    for ability in hand_cost_abilities(card_id, info):
        _apply_ability(ability, don_attached=0, source_on_board=False)
    for ability in hand_cost_abilities(player.leader_card_id, catalog(player.leader_card_id)):
        _apply_ability(ability, don_attached=int(player.leader_don or 0), source_on_board=True)
    for ch in player.characters:
        for ability in hand_cost_abilities(ch.card_id, catalog(ch.card_id)):
            _apply_ability(ability, don_attached=int(ch.don_attached or 0), source_on_board=True)
    for stg in player.stages:
        for ability in hand_cost_abilities(stg.card_id, catalog(stg.card_id)):
            _apply_ability(ability, don_attached=0, source_on_board=True)
    # Activate: Main temporary reductions (e.g. OP12-061).
    for mod in list(getattr(player, "temp_hand_cost_mods", None) or []):
        if as_card and mod.get("next_only"):
            continue
        name_raw = str(mod.get("name_contains") or "").strip().lower()
        if name_raw:
            blob = " ".join(
                str(x or "")
                for x in (info.get("name"), info.get("name_en"), info.get("name_cn"), card_id)
            ).lower()
            parts = [p.strip() for p in name_raw.replace("|", "/").split("/") if p.strip()]
            if parts and not any(p in blob for p in parts):
                continue
        if mod.get("cost_gte") is not None and printed_cost(info) < int(mod["cost_gte"]):
            continue
        if not _temp_mod_kind_ok(mod, info):
            continue
        cost += int(mod.get("amount") or 0)
    return max(0, cost)


def _temp_mod_kind_ok(mod: dict[str, Any], info: dict[str, Any]) -> bool:
    """Type / card-type filters of a temporary hand-cost reduction (OP02-025)."""
    trait = str(mod.get("trait_contains") or "").strip()
    if trait and not _info_has_trait(info, trait):
        return False
    want = str(mod.get("card_type") or "").strip().lower()
    return not want or card_type_of(info) == want


def _return_attached_don(player: PlayerState, amount: int) -> None:
    if amount > 0:
        player.don_rested += amount


def _remove_character(player: PlayerState, iid: str, *, to_trash: bool = True) -> CardInst | None:
    inst = next((c for c in player.characters if c.iid == iid), None)
    if not inst:
        return None
    left = getattr(player, "_left_don", None)
    if not isinstance(left, dict):
        left = {}
        player._left_don = left  # type: ignore[attr-defined]
    left[str(inst.iid)] = int(inst.don_attached or 0)
    _return_attached_don(player, inst.don_attached)
    inst.don_attached = 0
    player.characters = [c for c in player.characters if c.iid != iid]
    if to_trash:
        player.trash.append(inst.card_id)
    return inst


def _static_battle_ko_immune(state: MatchState, seat: int, inst: CardInst, catalog: CatalogFn) -> bool:
    """「this Character cannot be K.O.'d in battle [by <X> attribute cards]」printed on the Character (OP12-036)."""
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.effects import attr_alias_keys, card_attr_blob

    attack = state.attack
    timing = "your_turn" if state.turn_seat == seat else "opponent_turn"
    for ability in get_abilities(inst.card_id, timing):
        if not ability_is_runnable(ability):
            continue
        ops = [
            o for o in (ability.get("ops") or [])
            if o.get("op") == "cannot_be_ko" and o.get("battle_only") and str(o.get("target_kind") or "self") == "self"
        ]
        if not ops or not _ability_board_conditions_ok(
            state, seat, ability, catalog, don_attached=int(inst.don_attached or 0), source_iid=inst.iid
        ):
            continue
        for op in ops:
            if op.get("vs_leader_only"):
                # 「cannot be K.O.'d in battle by Leaders」(OP09-025).
                if attack is not None and attack.attacker_iid == "leader":
                    return True
                continue
            lacks = str(op.get("attacker_lacks_attribute") or "").strip()
            if lacks:
                if attack is None or attack.attacker_iid == "leader":
                    continue
                a_inst = next((c for c in state.player(attack.attacker_seat).characters if c.iid == attack.attacker_iid), None)
                if a_inst is None:
                    continue
                a_attrs = card_attr_blob(catalog(a_inst.card_id), a_inst).lower()
                if not any(k.lower() in a_attrs for k in attr_alias_keys(lacks)):
                    return True
                continue
            want = str(op.get("attacker_attribute") or "").strip()
            if not want:
                return True
            if attack is None:
                continue
            atk_player = state.player(attack.attacker_seat)
            if attack.attacker_iid == "leader":
                info, atk_inst = catalog(atk_player.leader_card_id), None
            else:
                atk_inst = next((c for c in atk_player.characters if c.iid == attack.attacker_iid), None)
                info = catalog(atk_inst.card_id) if atk_inst else {}
            attrs = card_attr_blob(info, atk_inst).lower()
            if any(k.lower() in attrs for k in attr_alias_keys(want)):
                return True
    return _battle_ko_aura_from_others(state, seat, inst, catalog, timing)


def _battle_ko_aura_from_others(state: MatchState, seat: int, inst: CardInst, catalog: CatalogFn, timing: str) -> bool:
    """「{X} type Characters other than your [Name] cannot be K.O.'d in battle」(OP01-099), from another own Character."""
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.effects import _card_excluded_by_name

    info = catalog(inst.card_id) or {}
    for src in state.player(seat).characters:
        if src.iid == inst.iid or effects_negated_now(state, seat, src.iid, catalog):
            continue
        for ability in get_abilities(src.card_id, timing):
            if not ability_is_runnable(ability):
                continue
            ops = [
                o for o in (ability.get("ops") or [])
                if o.get("op") == "cannot_be_ko" and o.get("battle_only") and o.get("target_kind") == "own_character" and o.get("all")
            ]
            if not ops or not _ability_board_conditions_ok(
                state, seat, ability, catalog, don_attached=int(src.don_attached or 0), source_iid=src.iid
            ):
                continue
            for op in ops:
                if not _op_traits_ok(info, op):
                    continue
                excl = str(op.get("exclude_name") or "")
                if excl and _card_excluded_by_name(info, excl):
                    continue
                return True
    return False


def queue_on_ko(
    state: MatchState, owner_seat: int, inst: CardInst, catalog: CatalogFn, *, don: int, by_opponent_effect: bool
) -> None:
    """Scripts mode: the K.O.'d Character's [On K.O.] waits its turn. Its DON!! xN is read from when it was on the field
    (10-2-17); the rest of its conditions are read when it activates (Q&A ST38-007)."""
    from battle import trigger_queue

    left = getattr(state, "_left_don", None)
    if not isinstance(left, dict):
        left = {}
        state._left_don = left  # type: ignore[attr-defined]
    left[str(inst.iid)] = int(don)
    trigger_queue.push_timing(state, owner_seat, inst.card_id, inst.iid, rule_timings.ON_KO)
    if by_opponent_effect:
        trigger_queue.push_timing(state, owner_seat, inst.card_id, inst.iid, rule_timings.ON_KO, trigger_on="ko_by_opponent_effect")
    trigger_queue.drain(state, catalog)


def queue_board_watchers(state: MatchState, seat: int, catalog: CatalogFn, trigger_on: str, *, times: int = 1) -> None:
    """Scripts mode: 「[Your Turn] When ...」 board abilities tagged ``trigger_on``, one waiting effect per source."""
    from battle.effect_library import ability_is_runnable, get_abilities

    player = state.player(seat)
    if state.turn_seat != seat or state.status != "playing":
        return
    sources = [("leader", player.leader_card_id, int(player.leader_don or 0))]
    sources.extend((c.iid, c.card_id, int(c.don_attached or 0)) for c in player.characters)
    for iid, cid, don in sources:
        for ab in get_abilities(cid):
            if str(ab.get("trigger_on") or "") != trigger_on or not ability_is_runnable(ab):
                continue
            if effects_negated_now(state, seat, iid, catalog):
                continue
            if not _trigger_gate_ok(state, seat, ab, catalog, don_attached=don, source_iid=iid):
                continue
            for _ in range(max(1, times)):
                pending = PendingEffect(
                    cond=ab,
                    effect_id=new_iid("fx"), seat=seat, card_id=cid, source_iid=iid,
                    summary=str(ab.get("summary") or trigger_on)[:240],
                    ops=[{"source_iid": iid, "card_id": cid, **o} for o in ab.get("ops") or [] if isinstance(o, dict)],
                    uncertain=ability_needs_confirm(ab, catalog(cid) or {}),
                    once=bool(ab.get("once")), once_tag=str(ab.get("once_tag") or trigger_on),
                )
                _run_pending_effect(state, pending, catalog)


def fire_caused_battle_ko(state: MatchState, catalog: CatalogFn) -> None:
    """Scripts mode: 「When this Character battles and K.O.'s your opponent's Character」(OP04-086)."""
    from battle.effect_library import get_abilities

    atk = state.attack
    if atk is None or not atk.attacker_iid or atk.attacker_iid == "leader":
        return
    inst = next((c for c in state.player(atk.attacker_seat).characters if c.iid == atk.attacker_iid), None)
    if inst is None or not any(ab.get("on_ko_caused_by_battle") for ab in get_abilities(inst.card_id, "on_ko")):
        return
    pending = resolve_ability(
        state, atk.attacker_seat, inst.card_id, inst.iid, rule_timings.ON_KO, catalog(inst.card_id), None,
        allow_llm=False, catalog=catalog, trigger_on="caused_battle_ko",
    )
    if pending and pending.ops:
        _run_pending_effect(state, pending, catalog)


def apply_battle_character_ko(
    state: MatchState,
    def_seat: int,
    inst: CardInst,
    catalog: CatalogFn,
) -> None:
    """Finish a battle K.O. after replace_leave was declined or did not apply."""
    if getattr(inst, "battle_ko_shields", None) or _static_battle_ko_immune(state, def_seat, inst, catalog):
        state.add_log("play.log.effect_applied", summary="cannot_battle_ko", id=inst.card_id)
        return
    defender = state.player(def_seat)
    ko_cid = inst.card_id
    target_iid = inst.iid
    ko_info = catalog(ko_cid)
    removed = _remove_character(defender, inst.iid, to_trash=True)
    if not removed:
        return
    state.add_log("play.log.ko", id=removed.card_id)
    pending = resolve_ability(
        state, def_seat, ko_cid, target_iid, rule_timings.ON_KO, ko_info, None, allow_llm=False, catalog=catalog
    )
    if pending and pending.ops:
        _run_pending_effect(state, pending, catalog)
    fire_own_trait_leave_or_ko(
        state,
        def_seat,
        ko_cid,
        catalog,
        by_opponent_effect=True,
        by_ko=True,
        by_battle=True,
    )
    fire_on_opp_ko(state, def_seat, catalog)
    atk = state.attack
    if atk and atk.attacker_iid and atk.attacker_iid != "leader":
        atk_seat = atk.attacker_seat
        atk_player = state.player(atk_seat)
        atk_inst = next((c for c in atk_player.characters if c.iid == atk.attacker_iid), None)
        if atk_inst:
            from battle.effect_library import ability_is_runnable, get_abilities

            for ab in get_abilities(atk_inst.card_id, "on_ko"):
                if not ab.get("on_ko_caused_by_battle"):
                    continue
                if not ability_is_runnable(ab):
                    continue
                if ab.get("once") and atk_inst.once_used:
                    continue
                need_don = int(ab.get("require_don_attached_gte") or 0)
                if int(atk_inst.don_attached or 0) < need_don:
                    continue
                pending_a = resolve_ability(
                    state,
                    atk_seat,
                    atk_inst.card_id,
                    atk_inst.iid,
                    rule_timings.ON_KO,
                    catalog(atk_inst.card_id),
                    None,
                    allow_llm=False,
                    catalog=catalog,
                    trigger_on="caused_battle_ko",
                )
                if pending_a and pending_a.ops:
                    if ab.get("once"):
                        atk_inst.once_used = True
                    _run_pending_effect(state, pending_a, catalog)
                break


@_simultaneous
def fire_own_trait_leave_or_ko(
    state: MatchState,
    owner_seat: int,
    victim_card_id: str,
    catalog: CatalogFn,
    *,
    by_opponent_effect: bool = False,
    by_ko: bool = True,
    by_battle: bool = False,
    victim: CardInst | None = None,
    victim_base_power: int | None = None,
    victim_don: int = 0,
) -> None:
    """Fire board watchers with on_own_trait_leave_or_ko when an own Character leaves/KO.

    ``victim`` (scripts mode): the Character that left; 「When your Character is K.O.'d」 and 「... removed from the
    field by your effect」 also see their own card go (Q&A EB01-047, OP08-046). ``victim_base_power``: its base power
    just before it left (Q&A OP14-053).

    Leaders with this flag are included (e.g. OP16-041 Buggy, OP10-042 Usopp).
    Abilities with on_any_leave fire on any leave (bounce/bottom/trash), not only KO/opp.
    """
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.state import PendingEffect, new_iid

    owner = state.player(owner_seat)
    victim_info = catalog(victim_card_id) or {}
    # (card_id, source_iid, don_attached, once_used)
    watchers: list[tuple[str, str, int, bool]] = [
        (
            owner.leader_card_id,
            "leader",
            int(owner.leader_don or 0),
            bool(owner.leader_once_used),
        )
    ]
    watchers.extend(
        (
            c.card_id,
            c.iid,
            int(c.don_attached or 0),
            bool(getattr(c, "once_used", False)),
        )
        for c in list(owner.characters)
    )
    # Stages watch too (OP13-078 Oro Jackson).
    watchers.extend((s.card_id, s.iid, 0, bool(getattr(s, "once_used", False))) for s in list(owner.stages))
    if victim is not None and by_ko:
        watchers.append((victim.card_id, victim.iid, victim_don, bool(victim.once_used)))
    for card_id, source_iid, don_att, once_used in watchers:
        for ab in get_abilities(card_id):
            if ab.get("victim_by_opp_effect_only") and (by_battle or not by_opponent_effect):
                # 「removed from the field by your opponent's effect」: not a battle K.O.
                continue
            if ab.get("victim_by_effect_only") and by_battle:
                # 「removed from the field by an effect」(OP08-056): not a battle K.O.
                continue
            trait = str(ab.get("on_own_trait_leave_or_ko") or "").strip()
            ko_only = str(ab.get("on_own_trait_ko") or "").strip()
            any_own_ko = bool(ab.get("on_own_char_ko"))
            if victim is not None and source_iid == victim.iid and not any_own_ko:
                continue
            if not trait and by_ko:
                trait = ko_only
            if not trait and not any_own_ko:
                continue
            if any_own_ko and not by_ko:
                continue
            if ko_only and not str(ab.get("on_own_trait_leave_or_ko") or "").strip() and not by_ko and not any_own_ko:
                continue
            if not ability_is_runnable(ab):
                continue
            timing = str(ab.get("timing") or "")
            my_turn = state.turn_seat == owner_seat
            if timing == "opponent_turn" and my_turn:
                continue
            if timing == "your_turn" and not my_turn:
                continue
            any_leave = bool(ab.get("on_any_leave"))
            if not any_leave and not by_ko and not by_opponent_effect:
                continue
            if trait and not _info_has_trait(victim_info, trait):
                continue
            if ab.get("require_victim_base_power_gte") is not None:
                base = victim_base_power if victim_base_power is not None else printed_power(victim_info)
                if base < int(ab["require_victim_base_power_gte"]):
                    continue
            if ab.get("require_victim_attr"):
                from battle.effects import attr_alias_keys, card_attr_blob

                needle = str(ab.get("require_victim_attr") or "").strip().lower()
                opts = [x.strip() for x in needle.split("|") if x.strip()] or [needle]
                blob = card_attr_blob(victim_info).lower()
                if not any(any(k in blob for k in attr_alias_keys(o)) for o in opts):
                    continue
            if ab.get("require_victim_without_keyword"):
                from battle.effects import has_blocker, live_keywords

                ban = str(ab.get("require_victim_without_keyword") or "").strip().lower()
                # Victim is often already off the board; use printed/granted keywords on card info.
                if ban == "blocker":
                    if has_blocker(victim_info):
                        continue
                elif ban in live_keywords(victim_info):
                    continue
            if ab.get("once") and once_used:
                continue
            if not _trigger_gate_ok(
                state,
                owner_seat,
                ab,
                catalog,
                don_attached=don_att,
                source_iid=source_iid,
            ):
                continue
            ops = list(ab.get("ops") or [])
            if not ops:
                continue
            # Annotate source so apply_ops can resolve self targets.
            annotated = []
            for o in ops:
                if not isinstance(o, dict):
                    continue
                oo = dict(o)
                oo.setdefault("source_iid", source_iid)
                oo.setdefault("card_id", card_id)
                annotated.append(oo)
            pending = PendingEffect(
                cond=ab,
                effect_id=new_iid("fx"),
                seat=owner_seat,
                card_id=card_id,
                source_iid=source_iid,
                summary=str(ab.get("summary") or "on_own_trait_leave_or_ko")[:240],
                ops=annotated,
                uncertain=ability_needs_confirm(ab, catalog(card_id) or {}),
                once=bool(ab.get("once")),
            )
            _run_pending_effect(state, pending, catalog)
            break
    if not by_battle:
        remover = owner_seat if not by_opponent_effect else state.other(owner_seat)
        _fire_removed_by_own_effect(state, remover, catalog, victim=victim if remover == owner_seat else None)


@_simultaneous
def _fire_removed_by_own_effect(
    state: MatchState, remover_seat: int, catalog: CatalogFn, *, victim: CardInst | None = None
) -> None:
    """「When a Character is removed from the field by your effect」, either side's Character (OP08-046)."""
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.state import PendingEffect, new_iid

    if state.status != "playing" or (_pending_interactive(state) and not _cs_scripts_mode()):
        return
    me = state.player(remover_seat)
    my_turn = state.turn_seat == remover_seat
    # The Leader can watch too (OP07-038).
    sources = [("leader", me.leader_card_id, bool(me.leader_once_used), int(me.leader_don or 0))]
    sources.extend((c.iid, c.card_id, bool(c.once_used), int(c.don_attached or 0)) for c in me.characters)
    if victim is not None and (me.trash and me.trash[-1] == victim.card_id):
        sources.append((victim.iid, victim.card_id, bool(victim.once_used), 0))
    for src_iid, src_cid, used, don in sources:
        own_exit = victim is not None and src_iid == victim.iid
        if src_iid != "leader" and not own_exit and not any(x.iid == src_iid for x in me.characters):
            continue
        for ab in get_abilities(src_cid):
            if not ab.get("on_char_removed_by_own_effect") or not ability_is_runnable(ab):
                continue
            timing = str(ab.get("timing") or "")
            if (timing == "your_turn" and not my_turn) or (timing == "opponent_turn" and my_turn):
                continue
            if ab.get("once") and used:
                continue
            if not _trigger_gate_ok(state, remover_seat, ab, catalog, don_attached=don, source_iid=src_iid):
                continue
            ops = [dict(o, source_iid=o.get("source_iid") or src_iid, card_id=o.get("card_id") or src_cid)
                   for o in (ab.get("ops") or []) if isinstance(o, dict)]
            if not ops:
                continue
            pending = PendingEffect(
                cond=ab,
                effect_id=new_iid("fx"),
                seat=remover_seat,
                card_id=src_cid,
                source_iid=src_iid,
                summary=str(ab.get("summary") or "on_char_removed_by_own_effect")[:240],
                ops=ops,
                uncertain=ability_needs_confirm(ab, catalog(src_cid) or {}),
                once=bool(ab.get("once")),
            )
            _run_pending_effect(state, pending, catalog)
            if _pending_interactive(state) and not _cs_scripts_mode():
                return


@_simultaneous
def fire_hand_trash_by_effect(
    state: MatchState,
    hand_owner_seat: int,
    catalog: CatalogFn,
    *,
    effect_card_id: str = "",
    by_own_effect: bool = True,
    trashed_count: int = 1,
) -> None:
    """Fire watchers when cards are trashed from hand by an effect (OP12-040 / OP14-049 / ST33-004)."""
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.state import PendingEffect, new_iid

    if state.status != "playing" or trashed_count <= 0:
        return
    owner = state.player(hand_owner_seat)
    owner.hand_trashed_by_effect_this_turn = True
    setattr(owner, "_last_trash_hand_count", int(trashed_count))
    effect_info = catalog(effect_card_id) if effect_card_id else {}
    my_turn = state.turn_seat == hand_owner_seat
    watchers: list[tuple[str, str, int, bool]] = [
        (
            owner.leader_card_id,
            "leader",
            int(owner.leader_don or 0),
            bool(owner.leader_once_used),
        )
    ]
    watchers.extend(
        (
            c.card_id,
            c.iid,
            int(c.don_attached or 0),
            bool(getattr(c, "once_used", False)),
        )
        for c in list(owner.characters)
    )
    for card_id, source_iid, don_att, once_used in watchers:
        for ab in get_abilities(card_id):
            own_flag = bool(ab.get("on_hand_trash_by_own_effect"))
            any_flag = bool(ab.get("on_hand_trashed_by_effect"))
            if not own_flag and not any_flag:
                continue
            if own_flag and not by_own_effect:
                continue
            if not ability_is_runnable(ab):
                continue
            timing = str(ab.get("timing") or "")
            if timing == "opponent_turn" and my_turn:
                continue
            if timing == "your_turn" and not my_turn:
                continue
            if timing not in {"your_turn", "opponent_turn", ""}:
                # hand_cost abilities are evaluated continuously — skip here
                if timing == "hand_cost":
                    continue
            src_trait = str(ab.get("require_effect_source_trait") or "").strip()
            if src_trait:
                if not effect_card_id or not _info_has_trait(effect_info, src_trait):
                    continue
            src_leader = str(ab.get("require_effect_source_leader_name") or "").strip()
            # 「trashed from your hand by your [Marshall.D.Teach] Leader's effect」(OP18-080).
            if src_leader and (
                not effect_card_id or effect_card_id != owner.leader_card_id or not _card_name_has(effect_info, src_leader)
            ):
                continue
            if ab.get("once") and once_used:
                continue
            if not _trigger_gate_ok(
                state,
                hand_owner_seat,
                ab,
                catalog,
                don_attached=don_att,
                source_iid=source_iid,
            ):
                continue
            ops = list(ab.get("ops") or [])
            if not ops:
                continue
            annotated = []
            for o in ops:
                if not isinstance(o, dict):
                    continue
                oo = dict(o)
                oo.setdefault("source_iid", source_iid)
                oo.setdefault("card_id", card_id)
                annotated.append(oo)
            pending = PendingEffect(
                cond=ab,
                effect_id=new_iid("fx"),
                seat=hand_owner_seat,
                card_id=card_id,
                source_iid=source_iid,
                summary=str(ab.get("summary") or "on_hand_trash")[:240],
                ops=annotated,
                uncertain=ability_needs_confirm(ab, catalog(card_id) or {}),
                once=bool(ab.get("once")),
            )
            _run_pending_effect(state, pending, catalog)
            break


@_simultaneous
def fire_on_opp_ko(
    state: MatchState,
    victim_owner_seat: int,
    catalog: CatalogFn,
) -> None:
    """When a Character is KO'd, fire the other seat's on_opp_ko watchers (e.g. EB04-044)."""
    if state.status != "playing":
        return
    watcher_seat = state.other(victim_owner_seat)
    # 「If your opponent's Character has been K.O.'d during this turn」(OP16-100).
    state.player(watcher_seat).opp_char_koed_this_turn = True
    _fire_ko_watchers(state, watcher_seat, catalog, ("on_opp_ko", "on_any_ko"))
    # ST08-001: 「When a Character is K.O.'d」 also watches your own Characters.
    _fire_ko_watchers(state, victim_owner_seat, catalog, ("on_any_ko",))


def _fire_ko_watchers(state: MatchState, watcher_seat: int, catalog: CatalogFn, flags: tuple[str, ...]) -> None:
    from battle.effect_library import ability_is_runnable, get_abilities
    from battle.state import PendingEffect, new_iid

    if state.status != "playing":
        return
    watcher = state.player(watcher_seat)
    my_turn = state.turn_seat == watcher_seat
    sources: list[tuple[str, str, CardInst | None]] = [
        (c.card_id, c.iid, c) for c in list(watcher.characters)
    ]
    sources.append((watcher.leader_card_id, "leader", None))
    for card_id, source_iid, inst in sources:
        if state.status != "playing":
            return
        for ab in get_abilities(card_id):
            ops_raw = [o for o in (ab.get("ops") or []) if isinstance(o, dict)]
            flagged = any(bool(ab.get(f)) for f in flags) or any(o.get("on_opp_ko") for o in ops_raw if "on_opp_ko" in flags)
            if not flagged:
                continue
            if not ability_is_runnable(ab):
                continue
            timing = str(ab.get("timing") or "")
            if timing == "opponent_turn" and my_turn:
                continue
            if timing == "your_turn" and not my_turn:
                continue
            once = bool(ab.get("once") or any(o.get("once") for o in ops_raw))
            if once:
                if inst is None:
                    if getattr(watcher, "leader_on_opp_ko_used", False):
                        continue
                elif getattr(inst, "on_opp_ko_used", False):
                    continue
            don = int(inst.don_attached or 0) if inst is not None else int(watcher.leader_don or 0)
            if not _ability_board_conditions_ok(
                state,
                watcher_seat,
                ab,
                catalog,
                don_attached=don,
                source_iid=source_iid,
            ):
                continue
            ops = []
            ability_flag = any(bool(ab.get(f)) for f in flags)
            for o in ops_raw:
                if o.get("on_opp_ko") or ability_flag:
                    oo = dict(o)
                    oo.setdefault("source_iid", source_iid)
                    oo.setdefault("card_id", card_id)
                    ops.append(oo)
            if not ops:
                continue
            if once and ab.get("optional"):
                # Declining (or not paying) keeps it for a later K.O. this turn (OP03-076 Q&A):
                # mark it used only once the cost is paid.
                at = max((i + 1 for i, o in enumerate(ops) if o.get("as_cost")), default=0)
                ops.insert(at, {"op": "mark_on_opp_ko_used", "source_iid": source_iid, "card_id": card_id})
            elif once:
                if inst is None:
                    watcher.leader_on_opp_ko_used = True
                else:
                    inst.on_opp_ko_used = True
            pending = PendingEffect(
                cond=ab,
                effect_id=new_iid("fx"),
                seat=watcher_seat,
                card_id=card_id,
                source_iid=source_iid,
                summary=str(ab.get("summary") or "on_opp_ko")[:240],
                ops=ops,
                uncertain=ability_needs_confirm(ab, catalog(card_id) or {}),
                once=False,
            )
            _run_pending_effect(state, pending, catalog, used_flag="on_opp_ko_used" if once and ab.get("optional") else "")
            break


def _trait_aliases(needle: str) -> tuple[str, ...]:
    key = (needle or "").strip().lower()
    aliases = {
        "impel down": ("impel down", "推進城", "推进城", "インペルダウン"),
        "推進城": ("impel down", "推進城", "推进城", "インペルダウン"),
        "推进城": ("impel down", "推進城", "推进城", "インペルダウン"),
        "インペルダウン": ("impel down", "推進城", "推进城", "インペルダウン"),
        "straw hat crew": ("straw hat crew", "草帽一行人"),
        "草帽一行人": ("straw hat crew", "草帽一行人"),
        "land of wano": ("land of wano", "和之國", "和之国"),
        "和之國": ("land of wano", "和之國", "和之国"),
        "和之国": ("land of wano", "和之國", "和之国"),
        "minks": ("minks", "純毛族", "纯毛族"),
        "純毛族": ("minks", "純毛族", "纯毛族"),
        "纯毛族": ("minks", "純毛族", "纯毛族"),
        "navy": ("navy", "海軍", "海军"),
        "海軍": ("navy", "海軍", "海军"),
        "海军": ("navy", "海軍", "海军"),
        "dressrosa": ("dressrosa", "多雷斯羅薩", "多雷斯罗萨"),
        "多雷斯羅薩": ("dressrosa", "多雷斯羅薩", "多雷斯罗萨"),
        "多雷斯罗萨": ("dressrosa", "多雷斯羅薩", "多雷斯罗萨"),
        "music": ("music", "音樂", "音乐"),
        "音樂": ("music", "音樂", "音乐"),
        "音乐": ("music", "音樂", "音乐"),
        "animal kingdom pirates": ("animal kingdom pirates", "百獣海賊団", "百獸海賊團", "百兽海贼团"),
        "百獣海賊団": ("animal kingdom pirates", "百獣海賊団", "百獸海賊團", "百兽海贼团"),
        "百獸海賊團": ("animal kingdom pirates", "百獣海賊団", "百獸海賊團", "百兽海贼团"),
        "百兽海贼团": ("animal kingdom pirates", "百獣海賊団", "百獸海賊團", "百兽海贼团"),
        "w7": ("w7", "W7", "water seven", "水之七島", "水之七岛"),
        "water seven": ("w7", "W7", "water seven", "水之七島", "水之七岛"),
        "水之七島": ("w7", "W7", "water seven", "水之七島", "水之七岛"),
        "水之七岛": ("w7", "W7", "water seven", "水之七島", "水之七岛"),
        "film": ("film", "FILM"),
        "foxy pirates": ("foxy pirates", "弗克西海賊團", "弗克西海贼团"),
        "弗克西海賊團": ("foxy pirates", "弗克西海賊團", "弗克西海贼团"),
        "弗克西海贼团": ("foxy pirates", "弗克西海賊團", "弗克西海贼团"),
        "baroque works": ("baroque works", "b・w", "b.w", "b·w", "B・W", "巴洛克工作社"),
        "b・w": ("baroque works", "b・w", "b.w", "b·w", "B・W", "巴洛克工作社"),
        "b.w": ("baroque works", "b・w", "b.w", "b·w", "B・W", "巴洛克工作社"),
        "b·w": ("baroque works", "b・w", "b.w", "b·w", "B・W", "巴洛克工作社"),
        "巴洛克工作社": ("baroque works", "b・w", "b.w", "b·w", "B・W", "巴洛克工作社"),
        "thriller bark pirates": ("thriller bark pirates", "恐怖三桅帆船海賊團", "恐怖三桅帆船海贼团"),
        "恐怖三桅帆船海賊團": ("thriller bark pirates", "恐怖三桅帆船海賊團", "恐怖三桅帆船海贼团"),
        "恐怖三桅帆船海贼团": ("thriller bark pirates", "恐怖三桅帆船海賊團", "恐怖三桅帆船海贼团"),
        "dressrosa": ("dressrosa", "多雷斯羅薩", "多雷斯罗萨"),
        "多雷斯羅薩": ("dressrosa", "多雷斯羅薩", "多雷斯罗萨"),
        "多雷斯罗萨": ("dressrosa", "多雷斯羅薩", "多雷斯罗萨"),
        "homies": ("homies", "歡樂友人", "欢乐友人"),
        "歡樂友人": ("homies", "歡樂友人", "欢乐友人"),
        "欢乐友人": ("homies", "歡樂友人", "欢乐友人"),
        "kid pirates": ("kid pirates", "基德海賊團", "基德海贼团"),
        "基德海賊團": ("kid pirates", "基德海賊團", "基德海贼团"),
        "基德海贼团": ("kid pirates", "基德海賊團", "基德海贼团"),
        "shandian warrior": ("shandian warrior", "shandian warriors", "香朵拉的戰士", "香朵拉的战士"),
        "shandian warriors": ("shandian warrior", "shandian warriors", "香朵拉的戰士", "香朵拉的战士"),
        "香朵拉的戰士": ("shandian warrior", "shandian warriors", "香朵拉的戰士", "香朵拉的战士"),
        "香朵拉的战士": ("shandian warrior", "shandian warriors", "香朵拉的戰士", "香朵拉的战士"),
        "red-haired pirates": ("red-haired pirates", "red hair pirates", "紅髮海賊團", "红发海贼团"),
        "紅髮海賊團": ("red-haired pirates", "red hair pirates", "紅髮海賊團", "红发海贼团"),
        "红发海贼团": ("red-haired pirates", "red hair pirates", "紅髮海賊團", "红发海贼团"),
        "scientist": ("scientist", "科學家", "科学家"),
        "科學家": ("scientist", "科學家", "科学家"),
        "科学家": ("scientist", "科學家", "科学家"),
        "amazon lily": ("amazon lily", "亞馬遜百合", "亚马逊百合"),
        "亞馬遜百合": ("amazon lily", "亞馬遜百合", "亚马逊百合"),
        "亚马逊百合": ("amazon lily", "亞馬遜百合", "亚马逊百合"),
        "kuja pirates": ("kuja pirates", "九蛇海賊團", "九蛇海贼团"),
        "九蛇海賊團": ("kuja pirates", "九蛇海賊團", "九蛇海贼团"),
        "九蛇海贼团": ("kuja pirates", "九蛇海賊團", "九蛇海贼团"),
        "supernovas": ("supernovas", "超新星"),
        "超新星": ("supernovas", "超新星"),
        "heart pirates": ("heart pirates", "哈特海賊團", "哈特海贼团"),
        "哈特海賊團": ("heart pirates", "哈特海賊團", "哈特海贼团"),
        "哈特海贼团": ("heart pirates", "哈特海賊團", "哈特海贼团"),
        "neptunian": ("neptunian", "海王類", "海王类"),
        "海王類": ("neptunian", "海王類", "海王类"),
        "海王类": ("neptunian", "海王類", "海王类"),
        "fish-man island": ("fish-man island", "fish man island", "魚人島", "鱼人岛"),
        "魚人島": ("fish-man island", "fish man island", "魚人島", "鱼人岛"),
        "鱼人岛": ("fish-man island", "fish man island", "魚人島", "鱼人岛"),
        "firetank pirates": ("firetank pirates", "火戰車海賊團", "火战车海贼团"),
        "火戰車海賊團": ("firetank pirates", "火戰車海賊團", "火战车海贼团"),
        "alabasta": ("alabasta", "阿拉巴斯坦王國", "阿拉巴斯坦王国"),
        "阿拉巴斯坦王國": ("alabasta", "阿拉巴斯坦王國", "阿拉巴斯坦王国"),
        "merfolk": ("merfolk", "人魚族", "人鱼族"),
        "人魚族": ("merfolk", "人魚族", "人鱼族"),
        "big mom pirates": ("big mom pirates", "big-mom pirates", "BIG MOM海賊團", "BIG MOM海贼团"),
        "big mom海賊團": ("big mom pirates", "BIG MOM海賊團", "BIG MOM海贼团"),
        "revolutionary army": ("revolutionary army", "革命軍", "革命军"),
        "革命軍": ("revolutionary army", "革命軍", "革命军"),
        "blackbeard pirates": ("blackbeard pirates", "黑鬍子海賊團", "黑胡子海贼团"),
        "黑鬍子海賊團": ("blackbeard pirates", "黑鬍子海賊團", "黑胡子海贼团"),
        "egghead": ("egghead", "蛋頭", "蛋头"),
        "蛋頭": ("egghead", "蛋頭", "蛋头"),
        "蛋头": ("egghead", "蛋頭", "蛋头"),
        "animal": ("animal", "動物", "动物"),
        "動物": ("animal", "動物", "动物"),
        "动物": ("animal", "動物", "动物"),
        "celestial dragons": ("celestial dragons", "天龍人", "天龙人"),
        "天龍人": ("celestial dragons", "天龍人", "天龙人"),
        "天龙人": ("celestial dragons", "天龍人", "天龙人"),
        "sky island": ("sky island", "空島", "空岛"),
        "空島": ("sky island", "空島", "空岛"),
        "空岛": ("sky island", "空島", "空岛"),
        "fish-man": ("fish-man", "fish man", "魚人族", "鱼人族"),
        "魚人族": ("fish-man", "fish man", "魚人族", "鱼人族"),
        "鱼人族": ("fish-man", "fish man", "魚人族", "鱼人族"),
        "rocks pirates": ("rocks pirates", "洛克斯海賊團", "洛克斯海贼团"),
        "洛克斯海賊團": ("rocks pirates", "洛克斯海賊團", "洛克斯海贼团"),
        "洛克斯海贼团": ("rocks pirates", "洛克斯海賊團", "洛克斯海贼团"),
        "bonney pirates": ("bonney pirates", "波妮海賊團", "波妮海贼团"),
        "波妮海賊團": ("bonney pirates", "波妮海賊團", "波妮海贼团"),
        "波妮海贼团": ("bonney pirates", "波妮海賊團", "波妮海贼团"),
        "cross guild": ("cross guild", "十字公會", "十字公会"),
        "十字公會": ("cross guild", "十字公會", "十字公会"),
        "十字公会": ("cross guild", "十字公會", "十字公会"),
        "punk hazard": ("punk hazard", "龐克哈薩特", "庞克哈萨特", "パンクハザード"),
        "龐克哈薩特": ("punk hazard", "龐克哈薩特", "庞克哈萨特", "パンクハザード"),
        "庞克哈萨特": ("punk hazard", "龐克哈薩特", "庞克哈萨特", "パンクハザード"),
        "パンクハザード": ("punk hazard", "龐克哈薩特", "庞克哈萨特", "パンクハザード"),
    }
    return aliases.get(key, (needle,))


def _info_has_color(info: dict[str, Any], needle: str) -> bool:
    """True if printed colors match a color name or ZH alias (pipe OR)."""
    want = str(needle or "").strip().lower()
    if not want:
        return True
    aliases = {
        "blue": {"blue", "藍", "蓝"},
        "red": {"red", "紅", "红"},
        "green": {"green", "綠", "绿"},
        "yellow": {"yellow", "黃", "黄"},
        "black": {"black", "黑"},
        "purple": {"purple", "紫"},
    }
    opts = [x.strip() for x in want.split("|") if x.strip()] or [want]
    expanded: set[str] = set()
    for o in opts:
        expanded |= {a.lower() for a in aliases.get(o, (o,))}
        expanded.add(o)
    colors = normalize_colors(info.get("colors_en") or info.get("colors"))
    blob = {str(c).strip().lower() for c in colors}
    for key in ("colors", "colors_en", "color"):
        v = info.get(key)
        if isinstance(v, list):
            blob.update(str(x).strip().lower() for x in v if x)
        elif v:
            blob.add(str(v).strip().lower())
    return bool(expanded & blob)


def _trait_values(info: dict[str, Any]) -> list[str]:
    raw: list[Any] = []
    for key in ("traits", "traits_en", "trait", "trait_en"):
        v = info.get(key)
        if isinstance(v, list):
            raw.extend(v)
        elif v:
            raw.append(v)
    return [str(x or "").strip().lower() for x in raw if str(x or "").strip()]


def trait_keys_hit(info: dict[str, Any], opt: str, keys: Any = None) -> bool:
    """Does the card have type ``opt`` (or one of its alias ``keys``)?

    Scripts mode follows the comprehensive rules: ``{Navy}`` names the whole
    type, so it does not match "Former Navy" / "Neo Navy" (OP03-089 Q&A).
    A leading ``~`` marks the card text's 「type including "X"」, which is a
    substring match.  Legacy (parsed-text) mode keeps the old substring match.
    """
    opt = str(opt or "").strip()
    substring = opt.startswith("~")
    if substring:
        opt = opt[1:].strip()
    if not opt:
        return True
    if keys is None:
        keys = (opt,)
    keys = [str(k).lstrip("~").strip().lower() for k in keys if str(k).strip()]
    vals = _trait_values(info)
    if substring or not _cs_scripts_mode():
        blob = " ".join(vals)
        return any(k in blob for k in keys)
    return any(k in vals for k in keys)


def _info_has_trait(info: dict[str, Any], trait: str) -> bool:
    opts = [t.strip() for t in str(trait or "").split("|") if t.strip()] or [str(trait or "").strip()]
    for opt in opts:
        sub = opt.startswith("~")
        base = opt[1:].strip() if sub else opt
        keys = _trait_aliases(base)
        if trait_keys_hit(info, ("~" if sub else "") + base, keys):
            return True
    return False


def _op_traits_ok(info: dict[str, Any], op: dict[str, Any]) -> bool:
    """AND-all (`trait_all`) then OR (`trait_contains` / `trait_any`)."""
    ta = op.get("trait_all")
    if isinstance(ta, list) and ta:
        if not all(_info_has_trait(info, str(t)) for t in ta):
            return False
    trait = str(op.get("trait_contains") or op.get("trait_includes") or "").strip()
    if trait and not _info_has_trait(info, trait):
        return False
    trait_any = op.get("trait_any")
    if isinstance(trait_any, list) and trait_any:
        if not any(_info_has_trait(info, str(t)) for t in trait_any):
            return False
    return True


def _chars_all_have_trait(player: PlayerState, trait: str, catalog: CatalogFn) -> bool:
    """True iff there is at least one character and every character has the trait.

    Empty board fails: 「角色卡只有擁有《…》」requires characters that are all of that type,
    not vacuously true with zero characters (e.g. OP16-022).
    Pipe-separated trait aliases (GERMA|杰爾馬) count as OR matches per character.
    """
    if not trait:
        return True
    if not player.characters:
        return False
    opts = [t.strip() for t in str(trait).split("|") if t.strip()] or [trait]
    for ch in player.characters:
        info = catalog(ch.card_id)
        if not any(_info_has_trait(info, t) for t in opts):
            return False
    return True


def _activation_payable(
    state: MatchState, seat: int, spec: dict[str, Any], source_iid: str, card_id: str, catalog: CatalogFn
) -> bool:
    """[Activate: Main]: all costs must be payable, or it cannot be activated (rules 8-3-1)."""
    if not _cs_scripts_mode():
        return True
    from battle.costs import costs_payable

    ops = [{"source_iid": source_iid, "card_id": card_id, **op} for op in spec.get("ops") or []]
    return costs_payable(state, seat, ops, catalog)


def _activate_spec_legal(
    player: PlayerState,
    spec: dict[str, Any],
    catalog: CatalogFn,
    *,
    is_leader: bool,
    source_rested: bool = False,
    source_once_used: bool = False,
) -> bool:
    if not spec or not spec.get("ops"):
        return False
    if spec.get("once") and (source_once_used or (is_leader and player.leader_once_used)):
        return False
    if spec.get("rest_self") and (source_rested or (is_leader and player.leader_rested)):
        return False
    if int(spec.get("cost_don") or 0) > player.don_active:
        return False
    ops = list(spec.get("ops") or [])
    ret_n = sum(int(o.get("count") or 0) for o in ops if o.get("op") == "return_don")
    if ret_n and _don_on_field(player) < ret_n:
        return False
    rest_don_n = sum(
        int(o.get("count") or 0)
        for o in ops
        if o.get("op") == "rest_don" and not o.get("any_number") and not o.get("optional")
    )
    if rest_don_n and int(player.don_active or 0) < rest_don_n:
        return False
    attached_ret = sum(
        int(o.get("count") or 0)
        for o in ops
        if o.get("op") == "return_attached_don" and (o.get("as_cost") or not o.get("optional"))
    )
    if attached_ret:
        total_attached = int(player.leader_don or 0) + sum(int(c.don_attached or 0) for c in player.characters)
        if total_attached < attached_ret:
            return False
    if spec.get("require_trash_gte") is not None and len(player.trash) < int(spec["require_trash_gte"]):
        return False
    # 「Leader has {X} type or is [Y]」 is checked by _ability_board_conditions_ok (EB02-006).
    name_or_trait = bool(spec.get("require_leader_name_or_trait"))
    lead_name = "" if name_or_trait else str(spec.get("require_leader_name") or "").strip()
    if lead_name:
        needles = [x.strip() for x in lead_name.split("|") if x.strip()] or [lead_name]
        lead = catalog(player.leader_card_id)
        if not any(_card_name_has(lead, n) for n in needles):
            return False
    if spec.get("require_own_name_all"):
        raw = spec.get("require_own_name_all")
        needles_all: list[str] = []
        if isinstance(raw, list):
            needles_all = [str(x).strip() for x in raw if str(x).strip()]
        elif isinstance(raw, str) and raw.strip():
            needles_all = [x.strip() for x in raw.split(";") if x.strip()]
        pool = [catalog(player.leader_card_id)] + [catalog(c.card_id) for c in player.characters]
        for needle in needles_all:
            opts = [x.strip() for x in needle.split("|") if x.strip()] or [needle]
            if not any(_card_name_has(info, opt) for info in pool for opt in opts):
                return False
    if any(o.get("op") == "active_don" for o in ops):
        # Optional / gated active_don (e.g. OP14-020: only if field has cost≥5) must not
        # block paying the colon-cost when there is currently no rested DON!! to stand.
        hard = [
            o
            for o in ops
            if o.get("op") == "active_don"
            and not o.get("optional")
            and o.get("require_field_char_cost_gte") is None
            and o.get("require_field_char_cost_eq") is None
            and o.get("require_field_char_cost_0_or_gte") is None
        ]
        if hard:
            need = max(int(o.get("count") or 1) for o in hard)
            available_rested = player.don_rested
            if ret_n:
                overflow = max(0, ret_n - player.don_active)
                available_rested = max(0, player.don_rested - overflow)
            if available_rested <= 0:
                return False
            if available_rested < need and need > 0:
                pass
    req = str(spec.get("require_all_chars_trait") or "").strip()
    if req and not _chars_all_have_trait(player, req, catalog):
        return False
    lead_req = "" if name_or_trait else str(spec.get("require_leader_trait") or "").strip()
    if lead_req:
        lead = catalog(player.leader_card_id)
        opts = [t.strip() for t in lead_req.split("|") if t.strip()] or [lead_req]
        if not any(_info_has_trait(lead, t) for t in opts):
            return False
    if spec.get("require_chars_gte") is not None and len(player.characters) < int(spec["require_chars_gte"]):
        return False
    if spec.get("require_chars_lte") is not None and len(player.characters) > int(spec["require_chars_lte"]):
        return False
    if spec.get("require_no_other_name"):
        name = str(spec.get("require_no_other_name") or "").strip()
        if name:
            opts = [x.strip() for x in name.split("|") if x.strip()] or [name]
            n = sum(
                1
                for c in player.characters
                if any(_card_name_has(catalog(c.card_id), o) for o in opts)
            )
            if n > 1:
                return False
    pow_req = int(spec.get("require_char_power_gte") or 0)
    if pow_req > 0:
        ok = False
        for ch in player.characters:
            try:
                raw = catalog(ch.card_id).get("power")
                p = int(str(raw).split()[0].replace(",", "") or 0) + ch.power_mod + ch.don_attached * 1000
            except Exception:
                p = ch.power_mod
            if p >= pow_req:
                ok = True
                break
        if not ok:
            return False
    return True


def _no_leader_attack_on_play_turn(state: MatchState, seat: int, ch: CardInst, catalog: CatalogFn) -> bool:
    from battle.effect_library import get_abilities_readonly

    if effects_negated_now(state, seat, ch.iid, catalog):
        return False
    return any(
        isinstance(o, dict) and o.get("op") == "cannot_attack_leader_on_play_turn"
        for ab in get_abilities_readonly(ch.card_id)
        for o in (ab.get("ops") or [])
    )


def _character_cannot_attack(
    state: MatchState, seat: int, ch: CardInst, catalog: CatalogFn
) -> bool:
    """True if this Character is currently barred from attacking."""
    if ch.cannot_attack:
        return True
    from battle.effect_library import get_abilities_readonly

    foe = state.player(state.other(seat))
    # A negated Character loses its own printed「cannot attack」(OP06-083 Q&A).
    negated = effects_negated_now(state, seat, ch.iid, catalog)
    for ability in get_abilities_readonly(ch.card_id):
        if not any(o.get("op") == "cannot_attack" for o in (ability.get("ops") or [])):
            continue
        if negated and not ability.get("negated_when_hand_trashed"):
            continue
        # Negated this turn (e.g. OP14-056 after hand trash).
        if ability.get("negated_when_hand_trashed") and ch.effects_negated:
            continue
        need_n = ability.get("require_opp_chars_count_gte")
        need_pow = ability.get("require_opp_chars_base_power_gte")
        if need_n is not None and need_pow is not None:
            # Cannot attack UNLESS opponent has N chars with base power ≥ X.
            count = 0
            for fc in foe.characters:
                if _base_power_for_rules(state, foe.seat, fc, catalog) >= int(need_pow):
                    count += 1
            if count >= int(need_n):
                continue  # condition met → may attack
            return True
        unless_pow = next((o.get("unless_field_char_base_power_gte") for o in (ability.get("ops") or [])
                           if o.get("op") == "cannot_attack" and o.get("unless_field_char_base_power_gte") is not None), None)
        if unless_pow is not None:
            # 「cannot attack unless there is a Character with 12000 base power or more」(EB04-051): either field.
            if any(_base_power_for_rules(state, p.seat, c, catalog) >= int(unless_pow)
                   for p in state.players for c in p.characters):
                continue
        # Script gates (「If your Leader …, this Character cannot attack」) must hold for the ban to apply.
        if not _ability_board_conditions_ok(state, seat, ability, catalog, source_iid=ch.iid):
            continue
        return True
    return _cannot_attack_by_field_aura(state, ch, catalog)


def _cannot_attack_by_field_aura(state: MatchState, ch: CardInst, catalog: CatalogFn) -> bool:
    """「If your Leader is [Buggy], all Characters with a cost of 3 or 4 cannot attack」(P-084): either side."""
    from battle.effect_library import get_abilities_readonly

    cost: int | None = None
    for src_seat, src_player in enumerate(state.players):
        for src in src_player.characters:
            for ability in get_abilities_readonly(src.card_id):
                for op in ability.get("ops") or []:
                    if op.get("op") != "cannot_attack_all":
                        continue
                    if effects_negated_now(state, src_seat, src.iid, catalog):
                        continue
                    if not _ability_board_conditions_ok(state, src_seat, ability, catalog, source_iid=src.iid):
                        continue
                    if cost is None:
                        owner_seat = next(i for i, p in enumerate(state.players) if any(c is ch for c in p.characters))
                        cost = effective_character_cost(state, owner_seat, ch, catalog)
                    if op.get("cost_gte") is not None and cost < int(op["cost_gte"]):
                        continue
                    if op.get("cost_lte") is not None and cost > int(op["cost_lte"]):
                        continue
                    return True
    return False


def _taunt_targets(state: MatchState, owner_seat: int, catalog: CatalogFn) -> list[str]:
    """Iids of rested taunt Characters the opponent must attack."""
    from battle.effect_library import get_abilities_readonly

    owner = state.player(owner_seat)
    out: list[str] = []
    for ch in owner.characters:
        if not ch.rested and not ch.taunt:
            # Library-driven taunt only while rested.
            pass
        abilities = get_abilities_readonly(ch.card_id)
        taunt_abs = [
            a for a in abilities if any(o.get("op") == "taunt" for o in (a.get("ops") or []))
        ]
        # A gated taunt ("If your Leader's type includes …", OP17-044) only counts while its gate holds.
        is_taunt = ch.taunt or any(
            _ability_board_conditions_ok(
                state, owner_seat, a, catalog, don_attached=int(ch.don_attached or 0), source_iid=ch.iid
            )
            for a in taunt_abs
        )
        if not is_taunt:
            continue
        while_rested = any(
            a.get("while_rested") or any(o.get("while_rested") for o in (a.get("ops") or []))
            for a in abilities
        )
        if while_rested and not ch.rested:
            continue
        if ch.rested or ch.taunt:
            out.append(ch.iid)
    return out


def legal_actions(state: MatchState, seat: int, catalog: CatalogFn) -> list[dict[str, Any]]:
    if state.status != "playing":
        return []
    # 1-2-3: concede is always available while playing (except during opponent-only prompts
    # we still allow it — official: any time).
    concede_action = {"type": "concede"}
    if state.pending_choice and state.pending_choice.seat == seat:
        actions: list[dict[str, Any]] = [concede_action]
        if state.pending_choice.optional:
            actions.append({"type": "skip_choice"})
        for tid in state.pending_choice.options:
            actions.append({"type": "select_choice", "target_iid": tid})
        return actions
    # Waiting on the other player — do not allow voluntary actions that skip their prompt.
    if state.pending_choice and state.pending_choice.seat != seat:
        return [concede_action]
    if state.pending_search and state.pending_search.seat == seat:
        pending = state.pending_search
        if pending.phase == "choose_dest":
            return [
                concede_action,
                {"type": "select_choice", "target_iid": "deck:top"},
                {"type": "select_choice", "target_iid": "deck:bottom"},
            ]
        if pending.phase == "order":
            actions = [concede_action]
            if pending.bottom_order:
                actions.append({"type": "undo_search_order"})
            for idx in range(len(pending.revealed)):
                actions.append(
                    {
                        "type": "order_search_bottom",
                        "index": idx,
                        "card_id": pending.revealed[idx],
                    }
                )
            return actions
        actions = [concede_action]
        if str(pending.destination or "") != "deck_top_life_rest":
            # 「place 1 card at the top of your deck」(ST13-004/016) is not optional.
            actions.append({"type": "skip_search"})
        if pending.selected:
            actions.append({"type": "confirm_search", "n": len(pending.selected)})
        full = len(pending.selected) >= int(pending.max_add or 1) > 1
        for idx in pending.eligible:
            if full and idx not in pending.selected:
                continue
            actions.append(
                {
                    "type": "select_search",
                    "index": idx,
                    "card_id": pending.revealed[idx],
                    "selected": idx in pending.selected,
                }
            )
        return actions
    if state.pending_search and state.pending_search.seat != seat:
        return [concede_action]
    if state.pending_effect:
        if state.pending_effect.seat != seat:
            return [concede_action]
        pe = state.pending_effect
        return [
            concede_action,
            {
                "type": "confirm_effect",
                "accept": True,
                "source_iid": pe.source_iid,
                "card_id": pe.card_id,
            },
            {
                "type": "confirm_effect",
                "accept": False,
                "source_iid": pe.source_iid,
                "card_id": pe.card_id,
            },
        ]
    # End phase (6-6): wait for interactive resolution; otherwise no voluntary actions
    if state.phase == "end":
        return [concede_action]
    # 5-2-1-6 mulligan
    if state.phase == "mulligan":
        if state.mulligan_seat != seat:
            return [concede_action]
        return [
            concede_action,
            {"type": "mulligan", "redraw": False},
            {"type": "mulligan", "redraw": True},
        ]
    # 10-1-5 Trigger choice
    if state.phase == "trigger" and state.pending_trigger and state.pending_trigger.seat == seat:
        return [
            concede_action,
            {"type": "trigger", "accept": True},
            {"type": "trigger", "accept": False},
        ]
    actions = [concede_action]
    player = state.player(seat)
    # Attack declared; When Attacking / 【对方攻击时】 still settling — no main-phase plays.
    if state.attack and not state.attack.combat_entered:
        return actions
    if state.phase == "block" and state.attack and state.attack.attacker_seat != seat:
        actions.append({"type": "block", "blocker_iid": None})
        attacked_iid = state.attack.target_iid
        for ch in player.characters:
            if ch.iid == attacked_iid:
                continue
            info = catalog(ch.card_id)
            if (not ch.rested) and has_blocker(info, ch, state=state, owner_seat=seat, catalog=catalog):
                if _character_denied_rest(player, ch.iid):
                    continue
                if _blocker_denied(state, state.attack.attacker_seat, ch, catalog):
                    continue
                actions.append({"type": "block", "blocker_iid": ch.iid})
        if attacked_iid != "leader" and _leader_can_block(state, seat, catalog):
            actions.append({"type": "block", "blocker_iid": "leader"})
        return actions
    if state.phase == "counter" and state.attack and state.attack.attacker_seat != seat:
        actions.append({"type": "pass_counter"})
        defended = state.attack.blocker_iid or state.attack.target_iid
        buff_targets = ["leader"]
        if defended != "leader":
            buff_targets.append(defended)
        if _cs_scripts_mode():
            # A Counter value may go to the Leader or any own Character (rulebook FAQ Q20).
            buff_targets.extend(c.iid for c in player.characters if c.iid not in buff_targets)
        for idx, cid in enumerate(player.hand):
            info = catalog(cid)
            ctype = card_type_of(info)
            counter = effective_counter(state, seat, cid, catalog)
            if ctype == "event":
                if (has_counter_timing(info) or counter > 0) and effective_play_cost(state, seat, cid, catalog) <= player.don_active:
                    if has_main_timing(info) and not has_counter_timing(info) and counter <= 0:
                        continue
                    if counter > 0:
                        for bt in buff_targets:
                            actions.append(
                                {
                                    "type": "counter",
                                    "hand_index": idx,
                                    "card_id": cid,
                                    "counter": counter,
                                    "buff_target": bt,
                                }
                            )
                    else:
                        actions.append(
                            {
                                "type": "counter",
                                "hand_index": idx,
                                "card_id": cid,
                                "counter": 0,
                                "buff_target": defended,
                            }
                        )
            elif ctype in {"character", "stage"} and counter > 0:  # any card with a Counter value (OP18-021 Stages)
                for bt in buff_targets:
                    actions.append(
                        {
                            "type": "counter",
                            "hand_index": idx,
                            "card_id": cid,
                            "counter": counter,
                            "buff_target": bt,
                        }
                    )
        return actions
    if state.phase != "main" or state.turn_seat != seat:
        # Attacker during block/counter (or any non-main wait) — concede only.
        return [concede_action]
    # Play cards
    for idx, cid in enumerate(player.hand):
        info = catalog(cid)
        cost = effective_play_cost(state, seat, cid, catalog)
        ctype = card_type_of(info)
        if cost > player.don_active:
            continue
        if ctype == "event" and not event_playable_in_main(info):
            continue
        if _blocked_by_cannot_play(player, info, ctype):
            # Do not offer a play the engine would refuse (OP17-085 "cannot play Characters this turn").
            continue
        if ctype == "character":
            if len(player.characters) < 5:
                actions.append({"type": "play_card", "hand_index": idx, "card_id": cid, "cost": cost, "card_type": ctype})
            else:
                for ch in player.characters:
                    actions.append(
                        {
                            "type": "play_card",
                            "hand_index": idx,
                            "card_id": cid,
                            "cost": cost,
                            "card_type": ctype,
                            "replace_iid": ch.iid,
                        }
                    )
        elif ctype in {"event", "stage"}:
            actions.append({"type": "play_card", "hand_index": idx, "card_id": cid, "cost": cost, "card_type": ctype})
    # 【启动主要】 characters + leader + stages
    ensure_loaded()
    for ch in player.characters:
        info = catalog(ch.card_id)
        if not has_activate_main(info):
            continue
        spec = resolve_activate_spec(ch.card_id, info)
        if not spec:
            continue
        if spec.get("rest_self") and _character_denied_rest(player, ch.iid):
            continue
        if not _activate_spec_legal(
            player,
            spec,
            catalog,
            is_leader=False,
            source_rested=ch.rested,
            source_once_used=ch.once_used,
        ):
            continue
        if not _ability_board_conditions_ok(
            state,
            seat,
            spec,
            catalog,
            don_attached=int(ch.don_attached or 0),
            source_iid=ch.iid,
        ):
            continue
        if not _activation_payable(state, seat, spec, ch.iid, ch.card_id, catalog):
            continue
        actions.append(
            {
                "type": "activate_main",
                "source_iid": ch.iid,
                "card_id": ch.card_id,
                "summary": spec.get("summary") or "Activate: Main",
            }
        )
    for st in player.stages:
        info = catalog(st.card_id)
        if not has_activate_main(info):
            continue
        spec = resolve_activate_spec(st.card_id, info)
        if not spec:
            continue
        if not _activate_spec_legal(
            player,
            spec,
            catalog,
            is_leader=False,
            source_rested=st.rested,
            source_once_used=st.once_used,
        ):
            continue
        if not _ability_board_conditions_ok(state, seat, spec, catalog, source_iid=st.iid):
            # Same check as _activate_main (EB02-041's DON!! comparison).
            continue
        if not _activation_payable(state, seat, spec, st.iid, st.card_id, catalog):
            continue
        actions.append(
            {
                "type": "activate_main",
                "source_iid": st.iid,
                "card_id": st.card_id,
                "summary": spec.get("summary") or "Activate: Main",
            }
        )
    leader_info = catalog(player.leader_card_id)
    if has_activate_main(leader_info):
        spec = resolve_activate_spec(player.leader_card_id, leader_info)
        if (
            spec
            and _activate_spec_legal(
                player,
                spec,
                catalog,
                is_leader=True,
                source_rested=player.leader_rested,
                source_once_used=player.leader_once_used,
            )
            and _ability_board_conditions_ok(
                state,
                seat,
                spec,
                catalog,
                don_attached=int(player.leader_don or 0),
                source_iid="leader",
            )
            and _activation_payable(state, seat, spec, "leader", player.leader_card_id, catalog)
        ):
            actions.append(
                {
                    "type": "activate_main",
                    "source_iid": "leader",
                    "card_id": player.leader_card_id,
                    "summary": spec.get("summary") or "Activate: Main",
                }
            )
    # Give DON!! from the cost area (6-5-5).
    if player.don_active > 0:
        actions.append({"type": "attach_don", "target_iid": "leader", "amount": 1})
        for ch in player.characters:
            actions.append({"type": "attach_don", "target_iid": ch.iid, "amount": 1})
    if not _cs_scripts_mode():
        # Old text-parsing mode only: given DON!! cannot be taken back or moved (rulebook FAQ Q4).
        locked = set(getattr(player, "attacked_this_turn_iids", None) or [])
        if player.leader_don > 0 and "leader" not in locked:
            actions.append({"type": "remove_don", "target_iid": "leader", "amount": 1})
        for ch in player.characters:
            if int(ch.don_attached or 0) > 0 and ch.iid not in locked:
                actions.append({"type": "remove_don", "target_iid": ch.iid, "amount": 1})
    # Attacks — 6-5-6-1
    if player.turns_completed >= 1:
        foe = state.player(state.other(seat))
        rested_targets = [c.iid for c in foe.characters if c.rested]
        active_targets = [c.iid for c in foe.characters if not c.rested]

        def _char_targets_for(attacker_iid: str) -> list[str]:
            out = list(rested_targets)
            if attacker_iid in player.attack_active_iids or _static_attack_active(state, seat, attacker_iid, catalog):
                out.extend(active_targets)
            lim = player.cannot_attack_char_base_cost_lte
            if lim is not None and (attacker_iid == "leader" or not _cs_scripts_mode()):
                out = [t for t in out if printed_cost(catalog(next(c.card_id for c in foe.characters if c.iid == t))) > int(lim)]
            return out

        if not player.leader_rested:
            if _leader_denied_attack(player):
                pass
            elif _attack_tax_needed(player, "leader") > len(player.hand):
                pass
            else:
                taunt_tgts = _taunt_targets(state, state.other(seat), catalog)
                if taunt_tgts:
                    for t in taunt_tgts:
                        actions.append({"type": "attack", "attacker_iid": "leader", "target_iid": t})
                else:
                    if not getattr(player, "cannot_attack_opp_leader", False):
                        actions.append({"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
                    for t in _char_targets_for("leader"):
                        actions.append({"type": "attack", "attacker_iid": "leader", "target_iid": t})
        for ch in player.characters:
            info = catalog(ch.card_id)
            if ch.rested:
                continue
            # Attack declaration rests the attacker (7-1-1). Rest-lock (Hancock OP16-032,
            # ST32-002, etc.) therefore also bars declaring an attack.
            if _character_denied_rest(player, ch.iid):
                continue
            if _character_denied_attack(player, ch.iid):
                continue
            if _character_cannot_attack(state, seat, ch, catalog):
                continue
            tax = _attack_tax_needed(player, ch.iid)
            if tax > len(player.hand):
                continue
            full_rush = has_rush(info, ch, state=state, owner_seat=seat, catalog=catalog)
            char_rush = has_rush_character(info, ch, state=state, owner_seat=seat, catalog=catalog)
            can_leader = (not ch.summoning_sick) or full_rush
            can_char = (not ch.summoning_sick) or full_rush or char_rush
            taunt_tgts = _taunt_targets(state, state.other(seat), catalog)
            if taunt_tgts:
                if can_leader or can_char:
                    for t in taunt_tgts:
                        actions.append({"type": "attack", "attacker_iid": ch.iid, "target_iid": t})
                continue
            if can_leader and ch.summoning_sick and _no_leader_attack_on_play_turn(state, seat, ch, catalog):
                # 「This Character cannot attack a Leader on the turn in which it is played」(OP03-004).
                can_leader = False
            if can_leader:
                if not getattr(player, "cannot_attack_opp_leader", False):
                    actions.append({"type": "attack", "attacker_iid": ch.iid, "target_iid": "leader"})
            if can_char:
                for t in _char_targets_for(ch.iid):
                    actions.append({"type": "attack", "attacker_iid": ch.iid, "target_iid": t})
    actions.append({"type": "end_turn"})
    return actions


def apply_action(
    state: MatchState,
    seat: int,
    action: dict[str, Any],
    catalog: CatalogFn,
    ask_llm: LlmFn = None,
) -> dict[str, Any]:
    if state.status != "playing":
        return {"ok": False, "error": "Match is over."}
    legal = legal_actions(state, seat, catalog)
    if not _action_allowed(action, legal):
        return {"ok": False, "error": "Illegal action."}

    if not _cs_scripts_mode():
        return _perform_action(state, seat, action, catalog, ask_llm)
    kind = str(action.get("type") or "")
    state.in_action += 1
    # What an answered prompt triggers waits until the effect behind it is finished.
    hold = 1 if kind in _ANSWER_KINDS or kind == "attach_don" else 0
    state.trigger_hold += hold
    try:
        result = _perform_action(state, seat, action, catalog, ask_llm)
        if result.get("ok") and kind not in {"mulligan", "concede"}:
            _advance(state, catalog)
    finally:
        state.trigger_hold -= hold
        state.in_action -= 1
    return result


_ANSWER_KINDS = {
    "trigger", "confirm_effect", "select_search", "confirm_search", "skip_search", "order_search_bottom", "select_choice", "skip_choice",
}


def _perform_action(
    state: MatchState,
    seat: int,
    action: dict[str, Any],
    catalog: CatalogFn,
    ask_llm: LlmFn = None,
) -> dict[str, Any]:
    kind = str(action.get("type") or "")
    if kind == "mulligan":
        result = _do_mulligan(state, seat, bool(action.get("redraw")), catalog)
    elif kind == "trigger":
        result = _resolve_trigger(state, seat, bool(action.get("accept")), catalog)
    elif kind == "confirm_effect":
        result = _confirm_effect(state, seat, bool(action.get("accept")), catalog)
    elif kind == "select_search":
        result = _toggle_or_resolve_search(state, seat, int(action["index"]), catalog)
    elif kind == "confirm_search":
        pending = state.pending_search
        if not pending or pending.seat != seat or pending.phase != "pick":
            result = {"ok": False, "error": "No pending search to confirm."}
        else:
            result = _resolve_search(state, seat, list(pending.selected), catalog)
    elif kind == "skip_search":
        result = _resolve_search(state, seat, [], catalog)
    elif kind == "order_search_bottom":
        result = _order_search_bottom(state, seat, int(action["index"]), catalog)
    elif kind == "undo_search_order":
        result = _undo_search_order(state, seat)
    elif kind == "select_choice":
        tid = str(action.get("target_iid") or "")
        if (
            state.pending_search
            and state.pending_search.seat == seat
            and state.pending_search.phase == "choose_dest"
            and tid in {"deck:top", "deck:bottom"}
        ):
            result = _resolve_search_dest(state, seat, tid, catalog)
        else:
            result = _resolve_choice(state, seat, tid, catalog)
    elif kind == "skip_choice":
        result = _resolve_choice(state, seat, None, catalog)
    elif kind == "play_card":
        result = _play_card(
            state,
            seat,
            int(action["hand_index"]),
            catalog,
            ask_llm,
            replace_iid=None if action.get("replace_iid") in (None, "", "null") else str(action.get("replace_iid")),
        )
    elif kind == "activate_main":
        result = _activate_main(state, seat, str(action["source_iid"]), catalog)
    elif kind == "attach_don":
        result = _attach_don(state, seat, str(action.get("target_iid") or "leader"), catalog)
    elif kind == "remove_don":
        result = _remove_don(state, seat, str(action.get("target_iid") or "leader"))
    elif kind == "attack":
        result = _declare_attack(state, seat, str(action["attacker_iid"]), str(action["target_iid"]), catalog)
    elif kind == "block":
        blocker = action.get("blocker_iid")
        result = _choose_block(state, seat, None if blocker in (None, "", "null") else str(blocker), catalog)
    elif kind == "counter":
        result = _play_counter(
            state,
            seat,
            int(action["hand_index"]),
            catalog,
            buff_target=str(action.get("buff_target") or (state.attack.target_iid if state.attack else "leader")),
        )
    elif kind == "pass_counter":
        result = _resolve_attack(state, catalog)
    elif kind == "end_turn":
        result = _end_turn(state, catalog)
    elif kind == "concede":
        result = rules_concede(state, seat)
    else:
        result = {"ok": False, "error": "Unknown action."}

    if (
        result.get("ok")
        and kind in {"select_search", "confirm_search", "skip_search", "order_search_bottom"}
        and state.pending_search is None
        and (state.deferred_event_tail is not None or state.deferred_turn_finish is not None)
    ):
        # An Event that paused on a deck search finishes its 「when you activate an Event」 tail (OP01-062).
        _finish_cleared_interactive(state, catalog)
    if result.get("ok") and kind != "end_turn":
        _resume_end_phase_if_needed(state, catalog)
        rule_process(state)
    return result


def _action_allowed(action: dict[str, Any], legal: list[dict[str, Any]]) -> bool:
    kind = action.get("type")
    for item in legal:
        if item.get("type") != kind:
            continue
        if kind == "mulligan" and bool(item.get("redraw")) == bool(action.get("redraw")):
            return True
        if kind == "trigger" and bool(item.get("accept")) == bool(action.get("accept")):
            return True
        if kind == "play_card" and int(item.get("hand_index", -1)) == int(action.get("hand_index", -2)):
            left = item.get("replace_iid")
            right = action.get("replace_iid")
            if left in (None, "") and right in (None, "", "null"):
                return True
            if left == right:
                return True
        if kind == "activate_main" and item.get("source_iid") == action.get("source_iid"):
            return True
        if kind == "attach_don" and item.get("target_iid") == action.get("target_iid"):
            return True
        if kind == "remove_don" and item.get("target_iid") == action.get("target_iid"):
            return True
        if kind == "attack" and item.get("attacker_iid") == action.get("attacker_iid") and item.get("target_iid") == action.get("target_iid"):
            return True
        if kind == "block":
            left = item.get("blocker_iid")
            right = action.get("blocker_iid")
            if left in (None, "") and right in (None, "", "null"):
                return True
            if left == right:
                return True
        if kind == "counter" and int(item.get("hand_index", -1)) == int(action.get("hand_index", -2)):
            left = item.get("buff_target")
            right = action.get("buff_target")
            if left in (None, "") or right in (None, "", "null") or left == right:
                return True
        if kind in {"pass_counter", "end_turn", "concede"}:
            return True
        if kind == "confirm_effect" and bool(item.get("accept")) == bool(action.get("accept")):
            return True
        if kind == "select_search" and int(item.get("index", -1)) == int(action.get("index", -2)):
            return True
        if kind == "confirm_search":
            return True
        if kind == "skip_search":
            return True
        if kind == "order_search_bottom" and int(item.get("index", -1)) == int(action.get("index", -2)):
            return True
        if kind == "undo_search_order":
            return True
        if kind == "select_choice" and str(item.get("target_iid") or "") == str(action.get("target_iid") or ""):
            return True
        if kind == "skip_choice":
            return True
    return False


def _do_mulligan(state: MatchState, seat: int, redraw: bool, catalog: CatalogFn) -> dict[str, Any]:
    player = state.player(seat)
    if redraw:
        rng = _rng(state)
        player.deck.extend(player.hand)
        player.hand.clear()
        rng.shuffle(player.deck)
        player.hand = [player.deck.pop(0) for _ in range(min(5, len(player.deck)))]
        state.add_log("play.log.mulligans", name=player.username)
    else:
        state.add_log("play.log.keeps_hand", name=player.username)
    player.mulligan_done = True
    # First player then second (5-2-1-6)
    if seat == state.first_seat:
        other = state.other(seat)
        if not state.player(other).mulligan_done:
            state.mulligan_seat = other
            state.touch()
            return {"ok": True}
    if all(p.mulligan_done for p in state.players):
        _finish_mulligan_and_start(state, catalog)
    else:
        # Second finished before first somehow — wait for remaining
        for i, p in enumerate(state.players):
            if not p.mulligan_done:
                state.mulligan_seat = i
                break
    state.touch()
    return {"ok": True}


def _spend_don(player: PlayerState, cost: int) -> bool:
    if cost > player.don_active:
        return False
    player.don_active -= cost
    player.don_rested += cost
    return True


def _resolve_order_choice(state: MatchState, token: str, catalog: CatalogFn) -> None:
    from battle import trigger_queue

    held, state.trigger_hold = state.trigger_hold, 0
    try:
        trigger_queue.resolve_order_choice(state, token, catalog)
    finally:
        state.trigger_hold = held


def _run_pending_effect(
    state: MatchState, pending: PendingEffect, catalog: CatalogFn, *, nested: bool = False, used_flag: str = ""
) -> None:
    """Activate an effect. Scripts mode: it waits in the trigger queue while another effect is resolving
    or a prompt is open, unless it is part of that effect (``nested``: an Event activated by an effect)."""
    if not pending.ops:
        return
    if not _cs_scripts_mode() or nested:
        _execute_pending_effect(state, pending, catalog)
        return
    from battle import trigger_queue

    trigger_queue.push_effect(state, pending, used_flag=used_flag)
    trigger_queue.drain(state, catalog)


def _settle_triggers(state: MatchState, catalog: CatalogFn) -> bool:
    """Run the waiting triggers now (the action reached a point where they activate). True if a prompt is open."""
    if not state.trigger_queue:
        return _pending_interactive(state)
    from battle import trigger_queue

    held, state.trigger_hold = state.trigger_hold, 0
    try:
        return trigger_queue.drain(state, catalog)
    finally:
        state.trigger_hold = held


def _execute_pending_effect(state: MatchState, pending: PendingEffect, catalog: CatalogFn) -> None:
    # Optional / uncertain abilities wait for the controller to accept before applying
    # (and before consuming once-per-turn).
    if _cs_scripts_mode():
        from battle.costs import costs_payable

        if not costs_payable(state, pending.seat, pending.ops, catalog):
            return
    if pending.uncertain:
        pending.confirmations = {}
        state.pending_effect = pending
        state.add_log("play.log.effect_pending", id=pending.card_id, summary=pending.summary)
        return
    if pending.once and getattr(pending, "once_tag", ""):
        tagged = state.player(pending.seat)
        tagged.once_tags_used.append(f"{pending.source_iid}|{pending.once_tag}")
    elif pending.once:
        player = state.player(pending.seat)
        if pending.source_iid == "leader":
            player.leader_once_used = True
        else:
            inst = next((c for c in player.characters if c.iid == pending.source_iid), None)
            if inst is not None:
                inst.once_used = True
            else:
                stage = next((s for s in player.stages if s.iid == pending.source_iid), None)
                if stage is not None:
                    stage.once_used = True
    logs = apply_ops(state, pending.seat, pending.ops, catalog)
    for line in logs:
        state.add_log(line)
    if not state.pending_search and not state.pending_choice:
        state.add_log("play.log.effect_applied", id=pending.card_id, summary=pending.summary)


def _blocked_by_cannot_play(player: PlayerState, info: dict[str, Any], ctype: str, *, effects_only: bool = False) -> bool:
    """True if this-turn cannot_play_from_hand rules forbid playing this card.

    ``effects_only``: a play by an effect, which only rules marked ``also_effects`` stop.
    """
    rules = [r for r in player.cannot_play_rules if r.get("also_effects")] if effects_only else player.cannot_play_rules
    if not rules:
        return False
    try:
        base_cost = int(info.get("cost") or info.get("cost_en") or 0)
    except (TypeError, ValueError):
        base_cost = 0
    for rule in rules:
        want = str(rule.get("card_type") or "any").lower()
        if want not in {"any", ctype}:
            continue
        if rule.get("base_cost_gte") is not None and base_cost < int(rule["base_cost_gte"]):
            continue
        if rule.get("base_cost_lte") is not None and base_cost > int(rule["base_cost_lte"]):
            continue
        return True
    return False


def _play_card(
    state: MatchState,
    seat: int,
    hand_index: int,
    catalog: CatalogFn,
    ask_llm: LlmFn,
    replace_iid: str | None = None,
) -> dict[str, Any]:
    player = state.player(seat)
    if hand_index < 0 or hand_index >= len(player.hand):
        return {"ok": False, "error": "Invalid hand index."}
    cid = player.hand[hand_index]
    info = catalog(cid)
    cost = effective_play_cost(state, seat, cid, catalog)
    ctype = card_type_of(info)
    if ctype == "event" and not event_playable_in_main(info):
        return {"ok": False, "error": "This event is Counter-only."}
    if _blocked_by_cannot_play(player, info, ctype):
        return {"ok": False, "error": "Cannot play this card from hand this turn."}
    if ctype == "character" and len(player.characters) >= 5:
        if not replace_iid or not any(c.iid == replace_iid for c in player.characters):
            return {"ok": False, "error": "Character area is full — choose a character to trash (3-7-6-1)."}
    if not _spend_don(player, cost):
        return {"ok": False, "error": "Not enough active DON!!."}
    # Consume matching next_only temp hand-cost mods after a successful pay.
    kept_mods: list[dict[str, Any]] = []
    consumed_one = False
    for mod in list(getattr(player, "temp_hand_cost_mods", None) or []):
        if consumed_one or not mod.get("next_only"):
            kept_mods.append(mod)
            continue
        name_raw = str(mod.get("name_contains") or "").strip().lower()
        matched = True
        if name_raw:
            blob = " ".join(
                str(x or "")
                for x in (info.get("name"), info.get("name_en"), info.get("name_cn"), cid)
            ).lower()
            parts = [p.strip() for p in name_raw.replace("|", "/").split("/") if p.strip()]
            matched = bool(parts) and any(p in blob for p in parts)
        if matched and (mod.get("cost_gte") is None or printed_cost(info) >= int(mod["cost_gte"])) and _temp_mod_kind_ok(mod, info):
            consumed_one = True
            continue
        kept_mods.append(mod)
    player.temp_hand_cost_mods = kept_mods
    leader_colors = normalize_colors(catalog(player.leader_card_id).get("colors_en") or catalog(player.leader_card_id).get("colors"))
    card_colors = normalize_colors(info.get("colors_en") or info.get("colors"))
    if leader_colors and card_colors and leader_colors.isdisjoint(card_colors):
        player.don_active += cost
        player.don_rested -= cost
        return {"ok": False, "error": "Card color does not match Leader."}
    player.hand.pop(hand_index)
    keywords = detect_keywords(info)
    if ctype == "character":
        replace_at: int | None = None
        if len(player.characters) >= 5 and replace_iid:
            replace_at = next((i for i, c in enumerate(player.characters) if c.iid == replace_iid), None)
            removed = _remove_character(player, replace_iid, to_trash=True)
            if removed:
                state.add_log("play.log.trash_for_space", name=player.username, id=removed.card_id)
        rush_full = has_rush(info)
        enter_rested = False
        try:
            from battle.effect_library import get_abilities

            for board_ch in player.characters:
                for ab in get_abilities(board_ch.card_id):
                    if ab.get("characters_enter_rested"):
                        enter_rested = True
                        break
                    if any(o.get("op") == "play_characters_rested" for o in (ab.get("ops") or [])):
                        enter_rested = True
                        break
                if enter_rested:
                    break
            if not enter_rested:
                for ab in get_abilities(player.leader_card_id):
                    if ab.get("characters_enter_rested") or any(
                        o.get("op") == "play_characters_rested" for o in (ab.get("ops") or [])
                    ):
                        enter_rested = True
                        break
        except Exception:
            enter_rested = False
        inst = CardInst(
            iid=new_iid("ch"),
            card_id=cid,
            summoning_sick=not rush_full,
            keywords=keywords,
            rested=enter_rested,
            played_turn=int(state.turn_number or 0),
        )
        if replace_at is not None:
            player.characters.insert(min(replace_at, len(player.characters)), inst)
        else:
            player.characters.append(inst)
        state.add_log("play.log.plays", name=player.username, id=cid)
        _after_character_enters(state, seat, inst.iid, cid, catalog, from_zone="hand")
    elif ctype == "stage":
        if player.stages:
            old = player.stages.pop(0)
            player.trash.append(old.card_id)
        inst = CardInst(iid=new_iid("st"), card_id=cid, summoning_sick=False, keywords=keywords)
        player.stages.append(inst)
        state.add_log("play.log.sets_stage", name=player.username, id=cid)
        pending = resolve_ability(
            state, seat, cid, inst.iid, "on_play", info, None, allow_llm=False, catalog=catalog
        )
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog)
    else:
        player.trash.append(cid)
        state.add_log("play.log.plays_event", name=player.username, id=cid)
        _record_event_activated(state, seat, cid, catalog)
        pending = _resolve_event_play_ability(state, seat, cid, info, catalog)
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog)
        _event_after_effects(state, seat, cid, catalog)
    state.touch()
    return {"ok": True}


def _activate_don_cost_to_spend(spec: dict[str, Any]) -> int:
    """DON!! rest cost encoded as cost_don must not double-pay rest_don/return_don as_cost ops."""
    cost = int(spec.get("cost_don") or 0)
    if cost <= 0:
        return 0
    for o in spec.get("ops") or []:
        if not isinstance(o, dict) or not o.get("as_cost"):
            continue
        if o.get("op") in {"rest_don", "return_don"}:
            return 0
    return cost


def _resolve_event_play_ability(
    state: MatchState,
    seat: int,
    cid: str,
    info: dict[str, Any],
    catalog: CatalogFn,
) -> Any:
    pending = resolve_ability(state, seat, cid, cid, "on_play", info, None, allow_llm=False, catalog=catalog)
    if (not pending or not pending.ops):
        pending = resolve_ability(state, seat, cid, cid, "main_start", info, None, allow_llm=False, catalog=catalog)
    return pending


def _activate_main(state: MatchState, seat: int, source_iid: str, catalog: CatalogFn) -> dict[str, Any]:
    player = state.player(seat)
    if source_iid == "leader":
        info = catalog(player.leader_card_id)
        cid = player.leader_card_id
        spec = resolve_activate_spec(cid, info)
        if not spec or not spec.get("ops"):
            return {"ok": False, "error": "No Activate: Main effect."}
        if not _activate_spec_legal(
            player, spec, catalog, is_leader=True, source_rested=player.leader_rested, source_once_used=player.leader_once_used
        ):
            return {"ok": False, "error": "Activate: Main conditions not met."}
        if not _ability_board_conditions_ok(
            state, seat, spec, catalog, don_attached=int(player.leader_don or 0), source_iid="leader"
        ) or not _activation_payable(state, seat, spec, "leader", cid, catalog):
            return {"ok": False, "error": "Activate: Main conditions not met."}
        cost = _activate_don_cost_to_spend(spec)
        if cost and not _spend_don(player, cost):
            return {"ok": False, "error": "Not enough DON!!."}
        if spec.get("rest_self"):
            player.leader_rested = True
        ops = list(spec.get("ops") or [])
        for op in ops:
            op.setdefault("source_iid", "leader")
            op.setdefault("card_id", cid)
            if op.get("op") == "buff_self":
                op["source_iid"] = "leader"
            if op.get("op") == "search_deck":
                op["summary"] = str(spec.get("summary") or "")
        logs = apply_ops(state, seat, ops, catalog)
        _stamp_activate_once(state, seat, "leader", bool(spec.get("once")))
        state.add_log("play.log.activate_main", name=player.username, id=cid)
        for line in logs:
            state.add_log(line)
        state.touch()
        return {"ok": True}

    inst = next((c for c in player.characters if c.iid == source_iid), None)
    stage = None if inst else next((s for s in player.stages if s.iid == source_iid), None)
    if not inst and not stage:
        return {"ok": False, "error": "Invalid source."}
    src = inst or stage
    assert src is not None
    info = catalog(src.card_id)
    spec = resolve_activate_spec(src.card_id, info)
    if not spec or not spec.get("ops"):
        return {"ok": False, "error": "No Activate: Main effect."}
    if not _activate_spec_legal(
        player,
        spec,
        catalog,
        is_leader=False,
        source_rested=src.rested,
        source_once_used=src.once_used,
    ):
        return {"ok": False, "error": "Activate: Main conditions not met."}
    if not _ability_board_conditions_ok(
        state,
        seat,
        spec,
        catalog,
        don_attached=int(getattr(src, "don_attached", 0) or 0),
        source_iid=src.iid,
    ) or not _activation_payable(state, seat, spec, src.iid, src.card_id, catalog):
        return {"ok": False, "error": "Activate: Main conditions not met."}
    cost = _activate_don_cost_to_spend(spec)
    if cost and not _spend_don(player, cost):
        return {"ok": False, "error": "Not enough DON!!."}
    if spec.get("rest_self"):
        if inst is not None and _character_denied_rest(player, src.iid):
            return {"ok": False, "error": "This Character cannot be rested."}
        was_active = not src.rested
        src.rested = True
        if was_active:
            _fire_self_rested(state, seat, src.iid, catalog)
    ops = list(spec.get("ops") or [])
    for op in ops:
        op.setdefault("source_iid", src.iid)
        op.setdefault("card_id", src.card_id)
        if op.get("op") == "buff_self":
            op["source_iid"] = src.iid
        if op.get("op") == "search_deck":
            op["summary"] = str(spec.get("summary") or "")
    logs = apply_ops(state, seat, ops, catalog)
    _stamp_activate_once(state, seat, src.iid, bool(spec.get("once")))
    state.add_log("play.log.activate_main", name=player.username, id=src.card_id)
    for line in logs:
        state.add_log(line)
    state.touch()
    return {"ok": True}


def _set_activate_once_used(state: MatchState, seat: int, source_iid: str) -> None:
    player = state.player(seat)
    if source_iid == "leader":
        player.leader_once_used = True
        return
    inst = next((c for c in player.characters if c.iid == source_iid), None)
    if inst is not None:
        inst.once_used = True
        return
    stage = next((s for s in player.stages if s.iid == source_iid), None)
    if stage is not None:
        stage.once_used = True


def _stamp_activate_once(state: MatchState, seat: int, source_iid: str, once: bool) -> None:
    """Mark once-per-turn only after cost is paid; defer while a choice/search is open."""
    if not once:
        return
    if state.pending_choice is not None:
        state.pending_choice.mark_once = True
        state.pending_choice.mark_once_source_iid = source_iid
        return
    if _pending_interactive(state):
        # Search / effect confirm still open — treat as paid activation (cost already applied).
        _set_activate_once_used(state, seat, source_iid)
        return
    _set_activate_once_used(state, seat, source_iid)


def _propagate_or_commit_once(state: MatchState, pending: PendingChoice, controller: int, *, paid: bool) -> None:
    """After resolving a choice: decline as_cost → no once; else commit or re-stamp."""
    if not pending.mark_once:
        return
    src = pending.mark_once_source_iid or pending.source_iid
    if not paid:
        return
    if state.pending_choice is not None:
        state.pending_choice.mark_once = True
        state.pending_choice.mark_once_source_iid = src
        return
    if _pending_interactive(state):
        _set_activate_once_used(state, controller, src)
        return
    _set_activate_once_used(state, controller, src)


def _attach_don(state: MatchState, seat: int, target_iid: str, catalog: CatalogFn) -> dict[str, Any]:
    player = state.player(seat)
    if player.don_active <= 0:
        return {"ok": False, "error": "No active DON!!."}
    player.don_active -= 1
    if target_iid == "leader":
        player.leader_don += 1
        src_cid = player.leader_card_id
        src_iid = "leader"
    else:
        inst = next((c for c in player.characters if c.iid == target_iid), None)
        if not inst:
            player.don_active += 1
            return {"ok": False, "error": "Invalid DON target."}
        inst.don_attached += 1
        src_cid = inst.card_id
        src_iid = inst.iid
    state.add_log("play.log.attach_don", name=player.username, n=1)
    info = catalog(src_cid)
    pending = resolve_ability(
        state, seat, src_cid, src_iid, "on_don_attached", info, None, allow_llm=False, catalog=catalog
    )
    if pending and pending.ops:
        _run_pending_effect(state, pending, catalog)
    # Board watchers: "when this Leader or 1 of your Characters is given a DON!!"
    watchers: list[tuple[str, str, dict[str, Any]]] = []
    lead_info = catalog(player.leader_card_id)
    if src_iid != "leader" or True:
        watchers.append((player.leader_card_id, "leader", lead_info))
    for ch in player.characters:
        watchers.append((ch.card_id, ch.iid, catalog(ch.card_id)))
    seen_src = {(src_cid, src_iid)}
    for w_cid, w_iid, w_info in watchers:
        if (w_cid, w_iid) in seen_src and w_iid == src_iid:
            # Target already resolved above; still allow watchers with on_any_own_don_attach
            pass
        pending_w = resolve_ability(
            state, seat, w_cid, w_iid, "on_don_attached", w_info, None, allow_llm=False, catalog=catalog
        )
        if not pending_w or not pending_w.ops:
            continue
        # Prefer library ability flag
        from battle.effect_library import get_abilities, ability_is_runnable

        watch_ok = False
        for ab in get_abilities(w_cid, "on_don_attached"):
            if ability_is_runnable(ab) and ab.get("on_any_own_don_attach"):
                watch_ok = True
                break
        if not watch_ok:
            continue
        if w_iid == src_iid:
            continue  # already fired as target
        if pending_w.ops:
            _run_pending_effect(state, pending_w, catalog)
            if _pending_interactive(state):
                break
    if not _pending_interactive(state):
        fire_own_don_given(state, seat, catalog)
    state.touch()
    return {"ok": True}


def fire_own_don_given(state: MatchState, seat: int, catalog: CatalogFn) -> None:
    """「[Your Turn] When this Leader or 1 of your Characters is given a DON!! card」(OP02-002)."""
    from battle.effects import _board_watcher_ops

    ops = _board_watcher_ops(state, seat, catalog, "own_don_given", your_turn_only=True)
    if not ops:
        return
    pending = PendingEffect(
        effect_id=new_iid("fx"),
        seat=seat,
        card_id=str(ops[0].get("card_id") or ""),
        source_iid=str(ops[0].get("source_iid") or ""),
        summary="own_don_given",
        ops=ops,
    )
    _run_pending_effect(state, pending, catalog)


def _remove_don(state: MatchState, seat: int, target_iid: str) -> dict[str, Any]:
    player = state.player(seat)
    locked = set(getattr(player, "attacked_this_turn_iids", None) or [])
    if target_iid in locked:
        return {"ok": False, "error": "Cannot remove DON!! after this card attacked this turn."}
    if target_iid == "leader":
        if player.leader_don <= 0:
            return {"ok": False, "error": "No DON!! attached to Leader."}
        player.leader_don -= 1
    else:
        inst = next((c for c in player.characters if c.iid == target_iid), None)
        if not inst:
            return {"ok": False, "error": "Invalid DON target."}
        if inst.don_attached <= 0:
            return {"ok": False, "error": "No DON!! attached to Character."}
        inst.don_attached -= 1
    player.don_active += 1
    state.add_log("play.log.remove_don", name=player.username)
    state.touch()
    return {"ok": True}


def _try_enter_combat_steps(state: MatchState, catalog: CatalogFn) -> None:
    """Enter Block/Counter only after When Attacking (and then 【对方攻击时】) settle.

    Unblockable attacks skip Block → Counter. Stamping ``phase=counter`` while the
    attacker still had a When Attacking prompt kept hotseat ``_acting_seat`` on the
    attacker, so the board never flipped to the defender.
    """
    attack = state.attack
    if not attack or state.status != "playing" or attack.combat_entered:
        return
    if _pending_interactive(state):
        return
    if _cs_scripts_mode():
        # Read now: effects at the attack may have changed power or keywords.
        attack.declared_power = inst_power(state, attack.attacker_seat, attack.attacker_iid, catalog)
        attack.combat_phase = "counter" if "blockerless" in attacker_keywords(state, catalog) else "block"
    if not attack.opp_attack_watchers_done:
        attack.opp_attack_watchers_done = True
        def_seat = state.other(attack.attacker_seat)
        if str(attack.target_iid or "") == "leader":
            _fire_board_timing(state, def_seat, "on_own_leader_battle", catalog)
            if state.status != "playing" or _pending_interactive(state):
                return
        _fire_board_timing(state, def_seat, rule_timings.ON_OPPONENT_ATTACK, catalog)
        if state.status != "playing" or _pending_interactive(state):
            return
    if not combatants_present(state):
        cancel_battle(state)
        rule_process(state)
        return
    phase = str(attack.combat_phase or "block")
    if phase not in {"block", "counter"}:
        phase = "block"
    state.phase = phase
    attack.combat_entered = True
    atk = state.player(attack.attacker_seat)
    def_seat = state.other(attack.attacker_seat)
    attacker_ref = _log_unit_ref(state, attack.attacker_seat, str(attack.attacker_iid or ""))
    target_ref = _log_unit_ref(state, def_seat, str(attack.target_iid or ""))
    if phase == "counter":
        state.add_log(
            "play.log.attack_blockerless",
            name=atk.username,
            attacker=attacker_ref,
            target=target_ref,
            power=attack.declared_power,
        )
    else:
        state.add_log(
            "play.log.attack",
            name=atk.username,
            attacker=attacker_ref,
            target=target_ref,
            power=attack.declared_power,
        )
    rule_process(state)
    state.touch()


def _resume_trigger_tail(state: MatchState, catalog: CatalogFn) -> bool:
    """
    Finish Trigger aftermath after a nested choice/search/effect clears.

    Without this, phase can stay ``trigger`` with ``pending_trigger is None`` and
    ``attack.combat_entered`` already True — nobody acts (AI / hotseat freeze).
    """
    if state.status != "playing" or _pending_interactive(state):
        return False
    resume = getattr(state, "trigger_resume", None)
    orphan = state.phase == "trigger" and state.pending_trigger is None
    if not resume and not orphan:
        return False

    remaining = 0
    banish = False
    seat = state.turn_seat
    if isinstance(resume, dict):
        try:
            seat = int(resume.get("seat", seat))
        except (TypeError, ValueError):
            seat = state.turn_seat
        try:
            remaining = int(resume.get("remaining_hits") or 0)
        except (TypeError, ValueError):
            remaining = 0
        banish = bool(resume.get("banish"))
    state.trigger_resume = None

    if remaining > 0:
        paused = _deal_leader_damage_batch(state, seat, catalog, hits=remaining, banish=banish, continuing=True)
        if paused or _pending_interactive(state):
            return True

    # Trigger chain done — leave battle and return to main.
    if not _pending_interactive(state):
        state.attack = None
        if state.status == "playing" and state.phase == "trigger":
            state.phase = "main"
    rule_process(state)
    state.touch()
    return True


def _finish_cleared_interactive(state: MatchState, catalog: CatalogFn) -> None:
    """Shared post-choice / post-effect progress (combat enter + trigger tail + board resume)."""
    if state.status != "playing" or _pending_interactive(state):
        return
    if _cs_scripts_mode():
        _advance(state, catalog)
        return
    if state.deferred_turn_finish is not None:
        turn_seat = state.deferred_turn_finish
        state.deferred_turn_finish = None
        _finish_begin_turn(state, turn_seat, catalog)
        if state.status != "playing" or _pending_interactive(state):
            return
    if state.deferred_event_tail is not None:
        tail = state.deferred_event_tail
        state.deferred_event_tail = None
        _event_after_effects(state, int(tail["seat"]), str(tail["cid"]), catalog, start=int(tail.get("step") or 0))
        if state.status != "playing" or _pending_interactive(state):
            return
    if state.deferred_don_returned is not None:
        ret = state.deferred_don_returned
        state.deferred_don_returned = None
        _fire_don_returned(state, int(ret["seat"]), int(ret["n"]), catalog)
        if state.status != "playing" or _pending_interactive(state):
            return
    if state.deferred_trigger_watchers is not None:
        tw = state.deferred_trigger_watchers
        state.deferred_trigger_watchers = None
        _fire_trigger_activation_watchers(state, int(tw["seat"]), catalog, set(tw.get("pre_iids") or []))
        if state.status != "playing" or _pending_interactive(state):
            return
    if state.deferred_opp_event_seat is not None:
        ev_seat = state.deferred_opp_event_seat
        state.deferred_opp_event_seat = None
        _fire_opp_activation_watchers(state, ev_seat, catalog, kind="event")
        if state.status != "playing" or _pending_interactive(state):
            return
    _try_enter_combat_steps(state, catalog)
    if state.status != "playing" or _pending_interactive(state):
        return
    _resume_trigger_tail(state, catalog)
    if state.status != "playing" or _pending_interactive(state):
        return
    _resume_board_timing(state, catalog)
    if state.status != "playing" or _pending_interactive(state):
        return
    _resume_end_phase_if_needed(state, catalog)


def _declare_attack(
    state: MatchState,
    seat: int,
    attacker_iid: str,
    target_iid: str,
    catalog: CatalogFn,
) -> dict[str, Any]:
    player = state.player(seat)
    foe = state.player(state.other(seat))
    if player.turns_completed == 0:
        return {"ok": False, "error": "Cannot attack on your first turn."}
    if target_iid != "leader":
        tgt = next((c for c in foe.characters if c.iid == target_iid), None)
        can_hit_active = attacker_iid in player.attack_active_iids or _static_attack_active(state, seat, attacker_iid, catalog)
        if not tgt or (not tgt.rested and not can_hit_active):
            return {"ok": False, "error": "Can only attack Leader or rested Characters (7-1-1-2)."}
        # OP12-020-style: cannot attack Characters with printed base cost ≤ N this turn.
        lim = player.cannot_attack_char_base_cost_lte
        if lim is not None and (attacker_iid == "leader" or not _cs_scripts_mode()):
            try:
                if printed_cost(catalog(tgt.card_id)) <= int(lim):
                    return {"ok": False, "error": f"Cannot attack Characters with base cost ≤{lim} this turn."}
            except Exception:
                pass
    attacker_info = None
    attacker_inst = None
    tax = _attack_tax_needed(player, attacker_iid)
    if tax > len(player.hand):
        return {"ok": False, "error": "Not enough hand cards to pay attack tax."}
    if attacker_iid == "leader":
        if _leader_denied_attack(player):
            return {"ok": False, "error": "Leader cannot attack this turn."}
        if player.leader_rested:
            return {"ok": False, "error": "Leader is rested."}
        player.leader_rested = True
        attacker_info = catalog(player.leader_card_id)
    else:
        inst = next((c for c in player.characters if c.iid == attacker_iid), None)
        if not inst or inst.rested:
            return {"ok": False, "error": "Invalid attacker."}
        if _character_denied_rest(player, attacker_iid):
            return {"ok": False, "error": "This Character cannot be rested."}
        if _character_denied_attack(player, attacker_iid):
            return {"ok": False, "error": "This Character cannot attack."}
        info = catalog(inst.card_id)
        if inst.summoning_sick:
            if target_iid == "leader" and not has_rush(
                info, inst, state=state, owner_seat=seat, catalog=catalog
            ):
                return {"ok": False, "error": "Cannot attack Leader this turn (no Rush)."}
            if target_iid != "leader" and not (
                has_rush(info, inst, state=state, owner_seat=seat, catalog=catalog)
                or has_rush_character(info, inst, state=state, owner_seat=seat, catalog=catalog)
            ):
                return {"ok": False, "error": "Cannot attack this turn (summoning sickness)."}
        inst.rested = True
        attacker_info = info
        attacker_inst = inst
        if not _cs_scripts_mode():
            _fire_self_rested(state, seat, attacker_iid, catalog)
    # Lock attached DON!! on this attacker for the rest of the turn.
    if attacker_iid not in player.attacked_this_turn_iids:
        player.attacked_this_turn_iids.append(attacker_iid)
    # Pay attack tax (trash N from hand) before When Attacking.
    if tax > 0:
        for _ in range(tax):
            if not player.hand:
                break
            player.trash.append(player.hand.pop(0))
        state.add_log("play.log.trash_hand", name=player.username, n=tax)
    if _cs_scripts_mode():
        _queue_attack_effects(state, seat, attacker_iid, target_iid, catalog)
        _advance(state, catalog)
        state.touch()
        return {"ok": True}
    # When Attacking abilities first (may change base power this turn) — 7-1 / 10-2-2
    if attacker_info:
        atk_cid = player.leader_card_id if attacker_iid == "leader" else (attacker_inst.card_id if attacker_inst else "")
        atk_src = attacker_iid
        if atk_cid:
            state._attack_target_iid = target_iid
            try:
                pending = resolve_ability(
                    state, seat, atk_cid, atk_src, rule_timings.WHEN_ATTACKING, attacker_info, None, allow_llm=False, catalog=catalog
                )
                if pending and pending.ops:
                    _run_pending_effect(state, pending, catalog)
            finally:
                state._attack_target_iid = None
    power = inst_power(state, seat, attacker_iid, catalog)
    blockerless = bool(
        attacker_info
        and (
            has_blockerless(attacker_info, attacker_inst)
            or (
                attacker_iid == "leader"
                and "blockerless" in live_leader_keywords(state, seat, catalog)
            )
        )
    )
    state.attack = PendingAttack(
        attacker_seat=seat,
        attacker_iid=attacker_iid,
        target_iid=target_iid,
        declared_power=power,
        combat_phase="counter" if blockerless else "block",
    )
    # 「When this Leader attacks」(OP03-001): after [When Attacking]; the attack exists so an
    # interactive prompt here resumes into Block/Counter like a [When Attacking] prompt does.
    if attacker_iid == "leader":
        if _fire_board_timing(state, seat, "on_own_leader_battle", catalog):
            if state.status != "playing":
                return {"ok": True}
            if _pending_interactive(state):
                state.touch()
                return {"ok": True}
        if state.attack is not None:
            state.attack.declared_power = inst_power(state, seat, attacker_iid, catalog)
    # Keep phase=main while When Attacking is interactive; then 【对方攻击时】 → Block/Counter.
    _try_enter_combat_steps(state, catalog)
    if state.status != "playing":
        return {"ok": True}
    state.touch()
    return {"ok": True}


def _queue_attack_effects(state: MatchState, seat: int, attacker_iid: str, target_iid: str, catalog: CatalogFn) -> None:
    """7-1-1-3: everything the attack triggers, both players', triggers together (8-6-1 puts them in order)."""
    from battle import trigger_queue

    state.attack = PendingAttack(
        attacker_seat=seat,
        attacker_iid=attacker_iid,
        target_iid=target_iid,
        declared_power=inst_power(state, seat, attacker_iid, catalog),
        combat_phase="block",
        opp_attack_watchers_done=True,
    )
    def_seat = state.other(seat)
    attacker_cid = state.player(seat).leader_card_id
    state.trigger_hold += 1
    try:
        if attacker_iid != "leader":
            attacker_cid = next(c.card_id for c in state.player(seat).characters if c.iid == attacker_iid)
            _fire_self_rested(state, seat, attacker_iid, catalog)
        trigger_queue.push_timing(state, seat, attacker_cid, attacker_iid, rule_timings.WHEN_ATTACKING)
        if attacker_iid == "leader":
            _fire_board_timing(state, seat, "on_own_leader_battle", catalog)
        if target_iid == "leader":
            _fire_board_timing(state, def_seat, "on_own_leader_battle", catalog)
        _fire_board_timing(state, def_seat, rule_timings.ON_OPPONENT_ATTACK, catalog)
    finally:
        state.trigger_hold -= 1


def _leader_can_block(state: MatchState, seat: int, catalog: CatalogFn) -> bool:
    """A Leader printed with [Blocker] (OP05-022) may block while active."""
    player = state.player(seat)
    if player.leader_rested or not state.attack:
        return False
    if not has_blocker(catalog(player.leader_card_id), None, state=state, owner_seat=seat, catalog=catalog):
        return False
    if effects_negated_now(state, seat, "leader", catalog):
        return False
    pseudo = CardInst(iid="leader", card_id=player.leader_card_id)
    return not _blocker_denied(state, state.attack.attacker_seat, pseudo, catalog)


@_simultaneous_result
def _choose_block(state: MatchState, seat: int, blocker_iid: str | None, catalog: CatalogFn) -> dict[str, Any]:
    if not state.attack:
        return {"ok": False, "error": "No attack."}
    if blocker_iid == "leader":
        # Leader with [Blocker] (OP05-022): rests and becomes the attack target; losing deals damage (Q&A).
        player = state.player(seat)
        if state.attack.target_iid == "leader" or not _leader_can_block(state, seat, catalog):
            return {"ok": False, "error": "Invalid blocker."}
        player.leader_rested = True
        state.attack.blocker_iid = "leader"
        state.attack.target_iid = "leader"
        state.add_log("play.log.blocks", name=player.username, id=player.leader_card_id)
        info = catalog(player.leader_card_id)
        pending = resolve_ability(
            state, seat, player.leader_card_id, "leader", rule_timings.ON_BLOCK, info, None, allow_llm=False, catalog=catalog
        )
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog)
        _fire_flagged_board_abilities(
            state, state.attack.attacker_seat if state.attack else state.other(seat), catalog,
            timings=("your_turn", "opponent_turn"), trigger_on="opp_blocker",
        )
    elif blocker_iid:
        player = state.player(seat)
        inst = next((c for c in player.characters if c.iid == blocker_iid), None)
        if not inst:
            return {"ok": False, "error": "Invalid blocker."}
        if _character_denied_rest(player, blocker_iid):
            return {"ok": False, "error": "This Character cannot be rested."}
        inst.rested = True
        state.attack.blocker_iid = blocker_iid
        state.attack.target_iid = blocker_iid
        state.add_log("play.log.blocks", name=player.username, id=inst.card_id)
        # 7-1-2-2 / 10-2-6: 【阻挡时】
        info = catalog(inst.card_id)
        pending = resolve_ability(
            state, seat, inst.card_id, blocker_iid, rule_timings.ON_BLOCK, info, None, allow_llm=False, catalog=catalog
        )
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog)
        # Opponent activated Blocker → fire attacker's on_opp_blocker watchers (e.g. OP09-118, OP06-048).
        atk_seat = state.attack.attacker_seat if state.attack else state.other(seat)
        _fire_flagged_board_abilities(
            state,
            atk_seat,
            catalog,
            timings=("your_turn", "opponent_turn"),
            trigger_on="opp_blocker",
        )
        if not combatants_present(state):
            cancel_battle(state)
            rule_process(state)
            return {"ok": True}
    else:
        state.add_log("play.log.no_block", name=state.player(seat).username)
    if state.status == "playing" and state.attack:
        state.phase = "counter"
    rule_process(state)
    state.touch()
    return {"ok": True}


def _play_counter(
    state: MatchState,
    seat: int,
    hand_index: int,
    catalog: CatalogFn,
    buff_target: str = "leader",
) -> dict[str, Any]:
    if not state.attack:
        return {"ok": False, "error": "No attack."}
    player = state.player(seat)
    cid = player.hand.pop(hand_index)
    info = catalog(cid)
    cost = effective_play_cost(state, seat, cid, catalog)
    if card_type_of(info) == "event":
        if not _spend_don(player, cost):
            player.hand.insert(hand_index, cid)
            return {"ok": False, "error": "Not enough DON!! for counter event."}
    player.trash.append(cid)
    bonus = effective_counter(state, seat, cid, catalog)
    if bonus > 0:
        key = buff_target if buff_target else "leader"
        state.attack.counter_buffs[key] = state.attack.counter_buffs.get(key, 0) + bonus
        state.add_log("play.log.counters", name=player.username, id=cid, bonus=bonus, target=key)
    else:
        state.add_log("play.log.counter_event", name=player.username, id=cid)
    # Text-based Counter event effects (library / templates; no live LLM mid-battle)
    if card_type_of(info) == "event":
        _record_event_activated(state, seat, cid, catalog)
    if card_type_of(info) == "event" and has_counter_timing(info):
        pending = resolve_ability(state, seat, cid, cid, "counter_event", info, None, allow_llm=False, catalog=catalog)
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog)
        else:
            # Fall back to on_play-shaped counter text when timing tag is shared
            pending = resolve_ability(
                state, seat, cid, cid, "on_play", info, None, allow_llm=False, catalog=catalog
            )
            if pending and pending.ops and not bonus:
                _run_pending_effect(state, pending, catalog)
    if card_type_of(info) == "event":
        _event_after_effects(state, seat, cid, catalog)
    elif state.status == "playing" and not _pending_interactive(state) and not _cs_scripts_mode():
        _fire_opp_activation_watchers(state, seat, catalog, kind="event")
    state.touch()
    return {"ok": True}


def _resolve_attack_rules(state: MatchState, catalog: CatalogFn) -> None:
    """Damage step (7-1-4), scripts mode. ``_advance`` carries on to the end of the battle."""
    from battle import damage_flow, leave_group

    attack = state.attack
    assert attack is not None
    atk_seat, def_seat = attack.attacker_seat, state.other(attack.attacker_seat)
    target_iid = attack.blocker_iid or attack.target_iid
    keys = attacker_keywords(state, catalog)
    success = inst_power(state, atk_seat, attack.attacker_iid, catalog) >= inst_power(state, def_seat, target_iid, catalog)
    state.phase = "main"
    battled = None
    if target_iid != "leader":
        if attack.attacker_iid == "leader":
            state.player(atk_seat).leader_battled_opp_char = True
        else:
            battled = (int(atk_seat), str(attack.attacker_iid), int(def_seat), str(target_iid))
    state.battle_finish = {"battled": battled, "step": "effects"}
    if not success:
        state.add_log("play.log.attack_leader_fails" if target_iid == "leader" else "play.log.attack_fails")
    elif target_iid == "leader":
        damage_flow.start(
            state, def_seat, 2 if "double_attack" in keys else 1, catalog, dealer=atk_seat, banish="banish" in keys, by_attack=True
        )
    else:
        logs: list[dict[str, Any]] = []
        leave_group.leave(state, atk_seat, [target_iid], "battle_ko", catalog, logs)
        for line in logs:
            state.add_log(line)


def _keep_battle_power(state: MatchState, catalog: CatalogFn) -> None:
    """「When this Character battles <Strike> attribute Characters, +3000 power during this turn」(ST05-010):
    after the battle the bonus stays for the turn, so a second battle adds another +3000 (Q206)."""
    from battle.effect_library import get_abilities_readonly

    atk = state.attack
    if atk is None:
        return
    pairs = ((int(atk.attacker_seat), atk.attacker_iid), (state.other(atk.attacker_seat), atk.blocker_iid or atk.target_iid))
    for seat, iid in pairs:
        inst = next((c for c in state.player(seat).characters if c.iid == iid), None)
        if inst is None:
            continue
        timing = "your_turn" if state.turn_seat == seat else "opponent_turn"
        for ab in get_abilities_readonly(inst.card_id, timing):
            amount = sum(int(o.get("amount") or 0) for o in ab.get("ops") or [] if o.get("stays_after_battle"))
            if amount and not effects_negated_now(state, seat, iid, catalog) and _ability_board_conditions_ok(
                state, seat, ab, catalog, don_attached=int(inst.don_attached or 0), source_iid=iid
            ):
                inst.power_mod += amount


def _advance_battle_end(state: MatchState, catalog: CatalogFn) -> None:
    """End of battle (7-1-5): 「at the end of this battle」 effects, then 「during this battle」 effects expire."""
    finish = state.battle_finish
    assert finish is not None
    if finish["step"] == "effects":
        finish["step"] = "close"
        state.trigger_hold += 1
        try:
            _battle_end_bottom_opp(state, catalog)
            _battle_end_self_bottom(state, catalog)
            _battle_end_vs_char(state, finish["battled"], catalog)
        finally:
            state.trigger_hold -= 1
        return
    state.battle_finish = None
    _keep_battle_power(state, catalog)
    _clear_battle_deny_blocker(state)
    state.attack = None
    rule_process(state)


def _advance(state: MatchState, catalog: CatalogFn) -> None:
    """Scripts mode: carry the game on until a player has to decide something.

    Order: Characters leaving together, damage being dealt, waiting triggered effects, then the interrupted
    step (end of battle, turn start, attack declaration, End Phase).
    """
    from battle import damage_flow, leave_group

    held, state.trigger_hold = state.trigger_hold, 0
    try:
        while state.status == "playing" and not _pending_interactive(state):
            if state.leave_group is not None:
                leave_group.resume(state, catalog)
            elif state.damage_flow is not None and not (
                state.effect_stack and int(state.effect_stack[-1]["depth"]) >= damage_flow.depth(state)
            ):
                damage_flow.resume(state, catalog)
            elif state.effect_stack:
                item = state.effect_stack.pop()
                for line in apply_ops(state, int(item["seat"]), item["ops"], catalog):
                    state.add_log(line)
            elif state.phase == "mulligan" and state.setup_seats is not None:
                _advance_setup(state, catalog)
                if not state.setup_seats and not _pending_interactive(state):
                    state.setup_seats = None
            elif state.deferred_don_returned is not None:
                ret, state.deferred_don_returned = state.deferred_don_returned, None
                _fire_don_returned(state, int(ret["seat"]), int(ret["n"]), catalog)
            elif state.trigger_queue:
                _settle_triggers(state, catalog)
            elif state.battle_finish is not None:
                _advance_battle_end(state, catalog)
            elif state.deferred_turn_finish is not None:
                turn_seat, state.deferred_turn_finish = state.deferred_turn_finish, None
                _finish_begin_turn(state, turn_seat, catalog)
            elif state.turn_start_steps:
                _run_turn_start_step(state, catalog)
            elif state.attack is not None and not state.attack.combat_entered:
                _try_enter_combat_steps(state, catalog)
            elif state.attack is not None and state.phase in {"block", "counter"} and not combatants_present(state):
                cancel_battle(state)
                _clear_battle_deny_blocker(state)
            elif state.phase == "end":
                _continue_end_phase(state, catalog)
            else:
                break
        rule_process(state)
    finally:
        state.trigger_hold = held


def continue_effect(state: MatchState, seat: int, ops: list[dict[str, Any]], catalog: CatalogFn, depth: int) -> list[dict[str, Any]]:
    """Carry on with ``ops`` after an effect inside them ran; if that one is still waiting for a player, after it."""
    if not ops or state.status != "playing":
        return []
    from battle import damage_flow

    if _cs_scripts_mode() and (_pending_interactive(state) or damage_flow.depth(state) > depth):
        state.effect_stack.append({"seat": seat, "ops": list(ops), "depth": depth})
        return []
    return apply_ops(state, seat, ops, catalog)


def attacker_keywords(state: MatchState, catalog: CatalogFn) -> list[str]:
    """Keywords the attacker has right now, including conditional ones and those other cards give it."""
    attack = state.attack
    assert attack is not None
    player = state.player(attack.attacker_seat)
    if attack.attacker_iid == "leader":
        return live_leader_keywords(state, attack.attacker_seat, catalog)
    inst = next((c for c in player.characters if c.iid == attack.attacker_iid), None)
    if inst is None:
        return []
    return live_keywords(catalog(inst.card_id), inst, state=state, owner_seat=attack.attacker_seat, catalog=catalog)


def _resolve_attack(state: MatchState, catalog: CatalogFn) -> dict[str, Any]:
    attack = state.attack
    if not attack:
        state.phase = "main"
        return {"ok": True}
    # 7-1-3-1-3: if attacker or target left during Counter step, cancel damage
    if not combatants_present(state):
        cancel_battle(state)
        rule_process(state)
        return {"ok": True}
    if _cs_scripts_mode():
        _resolve_attack_rules(state, catalog)
        _advance(state, catalog)
        state.touch()
        return {"ok": True}
    atk_seat = attack.attacker_seat
    def_seat = state.other(atk_seat)
    atk_power = inst_power(state, atk_seat, attack.attacker_iid, catalog)
    target_iid = attack.blocker_iid or attack.target_iid
    def_power = inst_power(state, def_seat, "leader" if target_iid == "leader" else target_iid, catalog)
    double = False
    banish = False
    attacker_player = state.player(atk_seat)
    if attack.attacker_iid == "leader":
        info = catalog(attacker_player.leader_card_id)
        lead_keys = live_leader_keywords(state, atk_seat, catalog)
        double = "double_attack" in lead_keys
        banish = "banish" in lead_keys
    else:
        inst = next((c for c in attacker_player.characters if c.iid == attack.attacker_iid), None)
        if not inst:
            cancel_battle(state)
            rule_process(state)
            return {"ok": True}
        info = catalog(inst.card_id)
        double = has_double_attack(info, inst)
        banish = has_banish(info, inst)

    hits = 2 if double and target_iid == "leader" else 1
    success = atk_power >= def_power
    battled = (
        (int(atk_seat), str(attack.attacker_iid), int(def_seat), str(target_iid))
        if attack.attacker_iid != "leader" and target_iid != "leader"
        else None
    )

    if attack.attacker_iid == "leader" and (
        attack.target_iid != "leader" or (attack.blocker_iid and attack.blocker_iid != "leader")
    ):
        attacker_player.leader_battled_opp_char = True
    # OP12-020 (legacy): if Leader battles an opponent Character this turn, set Leader active.
    if (
        attack.attacker_iid == "leader"
        and getattr(attacker_player, "untap_on_char_battle", False)
        and (attack.target_iid != "leader" or (attack.blocker_iid and attack.blocker_iid != "leader"))
    ):
        attacker_player.leader_rested = False
        state.add_log("play.log.effect_applied", summary="untap_on_char_battle")

    if target_iid == "leader":
        if success:
            paused = _deal_leader_damage_batch(state, def_seat, catalog, hits=hits, banish=banish)
            if paused:
                return {"ok": True}
        else:
            state.add_log("play.log.attack_leader_fails")
    elif success:
        defender = state.player(def_seat)
        inst = next((c for c in defender.characters if c.iid == target_iid), None)
        if inst:
            # Counter/protection: trash 1 hand instead of battle KO.
            if defender.replace_battle_ko and defender.hand and not _cs_scripts_mode():
                cid = defender.hand.pop(0)
                defender.trash.append(cid)
                state.add_log("play.log.trashes", name=defender.username, id=cid)
                state.add_log("play.log.effect_applied", summary="replace_battle_ko")
            else:
                from battle.leave_replace import stash_replace_resume, try_replace_leave

                if try_replace_leave(
                    state, def_seat, inst, by_opponent=True, catalog=catalog
                ):
                    if stash_replace_resume(
                        state,
                        leave_kind="battle_ko",
                        apply_seat=int(getattr(state.attack, "attacker_seat", 0) or 0),
                    ):
                        state.touch()
                        return {"ok": True}
                else:
                    apply_battle_character_ko(state, def_seat, inst, catalog)
                    # Keep On K.O. / leave prompts; do not let rule_process (e.g. decks_out)
                    # wipe pending_choice via set_loser before the controller finishes.
                    if (
                        state.pending_choice
                        or state.pending_search
                        or state.pending_effect
                        or state.pending_trigger
                    ):
                        _clear_battle_deny_blocker(state)
                        state.attack = None
                        if state.status == "playing":
                            state.phase = "main"
                        state.touch()
                        return {"ok": True}
    else:
        state.add_log("play.log.attack_fails")

    _battle_end_bottom_opp(state, catalog)
    _battle_end_self_bottom(state, catalog)
    _battle_end_vs_char(state, battled, catalog)
    _clear_battle_deny_blocker(state)
    state.attack = None
    if state.status == "playing":
        state.phase = "main"
    rule_process(state)
    state.touch()
    return {"ok": True}


def _deal_leader_damage_batch(
    state: MatchState,
    seat: int,
    catalog: CatalogFn,
    hits: int,
    banish: bool,
    continuing: bool = False,
) -> bool:
    """Deal up to `hits` life damage. Returns True if paused on Trigger choice.

    ``continuing`` is True when these hits are the rest of an attack whose first
    damage was already dealt (e.g. after a Trigger or a replacement choice).
    """
    for i in range(hits):
        if state.status != "playing":
            return False
        remaining = hits - 1 - i
        paused = _deal_one_life_damage(
            state, seat, catalog, banish=banish, remaining_hits=remaining, extra_hit=continuing or i > 0
        )
        if paused:
            return True
    return False


def _offer_replace_life_damage(
    state: MatchState,
    seat: int,
    catalog: CatalogFn,
    *,
    banish: bool,
    remaining_hits: int,
    extra_hit: bool = False,
) -> bool:
    """Optional 「即將受到傷害時，可廢棄這張角色卡代替」. True if paused for a choice."""
    if state.pending_choice or state.pending_trigger or state.pending_search or state.pending_effect:
        return False
    from battle.effect_library import ability_is_runnable, get_abilities

    player = state.player(seat)
    options: list[str] = []
    card_id = ""
    for ch in list(player.characters):
        hit = False
        if _cs_scripts_mode() and effects_negated_now(state, seat, ch.iid, catalog):
            continue
        for timing in ("your_turn", "opponent_turn"):
            for ab in get_abilities(ch.card_id, timing):
                if not ability_is_runnable(ab):
                    continue
                if any(str(o.get("op") or "") == "replace_life_damage" for o in (ab.get("ops") or [])):
                    hit = True
                    card_id = ch.card_id
                    break
            if hit:
                break
        if hit:
            options.append(ch.iid)
    if not options:
        return False
    state.pending_choice = PendingChoice(
        seat=seat,
        card_id=card_id,
        source_iid=options[0],
        target_kind="own_character",
        options=options,
        remaining_ops=[
            {
                "op": "_life_damage_resume",
                "seat": seat,
                "banish": banish,
                "remaining_hits": int(remaining_hits or 0),
                "extra_hit": bool(extra_hit),
            }
        ],
        optional=True,
        summary="You may trash this Character instead of taking damage",
        purpose="replace_life_damage",
    )
    state.add_log({"key": "play.log.choice_offer", "name": player.username})
    state.touch()
    return True


def _deal_one_life_damage(
    state: MatchState,
    seat: int,
    catalog: CatalogFn,
    banish: bool = False,
    remaining_hits: int = 0,
    skip_replace: bool = False,
    extra_hit: bool = False,
) -> bool:
    """
    Returns True if the game paused for optional Trigger (10-1-5).

    ``extra_hit``: the 2nd+ damage of one attack ([Double Attack]). Official
    FAQ Q36/Q400: when the first damage took the last Life card, the rest of
    the damage is not dealt, so the player does not lose from it.
    """
    player = state.player(seat)
    # Skip only when an earlier hit of this attack took the last Life card;
    # if that hit was replaced (no Life taken), this one is dealt normally.
    life_taken = bool(state.attack.life_taken) if state.attack is not None else True
    if extra_hit and not player.life and life_taken:
        return False
    if not skip_replace and _offer_replace_life_damage(
        state, seat, catalog, banish=banish, remaining_hits=remaining_hits, extra_hit=extra_hit
    ):
        return True
    if not player.life:
        # 1-2-1-1-1: life already 0 and Leader takes damage → defeat at rule processing
        mark_pending_defeat(state, seat, "play.log.damage_at_zero", name=player.username)
        rule_process(state)
        return False
    card_id = player.life.pop(0)
    if state.attack is not None:
        state.attack.life_taken = True
    face_up = bool(player.life_face and player.life_face[0])
    # Keep life_face aligned with remaining Life (index 0 = top / damage order).
    if player.life_face:
        player.life_face.pop(0)
    while len(player.life_face) > len(player.life):
        player.life_face.pop()
    while len(player.life_face) < len(player.life):
        player.life_face.append(False)
    try:
        fire_on_life_damage(state, seat, catalog)
    except Exception:
        pass
    hooks = _deal_damage_hooks(state, seat, catalog)
    if hooks:
        resume = {"seat": seat, "card_id": card_id, "banish": banish, "remaining_hits": int(remaining_hits or 0),
                  "face_up": face_up}
        if _run_damage_hooks(state, hooks, resume, catalog):
            return True
    return _finish_life_damage_card(state, seat, card_id, catalog, banish=banish, remaining_hits=remaining_hits,
                                    face_up=face_up)


def face_up_life_goes_to_deck(state: MatchState, seat: int, catalog: CatalogFn) -> bool:
    """「Your face-up Life cards are placed at the bottom of your deck instead of being added to your hand」(ST13-003).
    Such a card never reaches the hand, so its [Trigger] cannot be used either (Q&A)."""
    from battle.effect_library import get_abilities

    return (
        _cs_scripts_mode()
        and not effects_negated_now(state, seat, "leader", catalog)
        and any(
            o.get("op") == "rule_face_up_life_to_deck_bottom"
            for ab in get_abilities(state.player(seat).leader_card_id)
            for o in (ab.get("ops") or [])
        )
    )


def _life_card_to_hand(state: MatchState, seat: int, card_id: str, face_up: bool, catalog: CatalogFn) -> None:
    """A damaged Life card goes to the hand by the rules, unless the Leader sends face-up ones to the deck bottom
    (「Your face-up Life cards are placed at the bottom of your deck instead of being added to your hand」, ST13-003)."""
    player = state.player(seat)
    if face_up and face_up_life_goes_to_deck(state, seat, catalog):
        player.deck.append(card_id)
        state.add_log("play.log.return_bottom", name=player.username, n=1)
        return
    player.hand.append(card_id)


def _deal_damage_hooks(state: MatchState, dmg_seat: int, catalog: CatalogFn) -> list[dict[str, Any]]:
    """Attacker-side 「When this Character's attack deals damage to your opponent's Life」/「When you deal damage
    to your opponent's Life」watchers (OP03-040/041/043/047/051). Q&A: they resolve before that Life card's
    [Trigger], and fire once per attack even with [Double Attack] (OP03-043)."""
    from battle.effect_library import ability_is_runnable, get_abilities

    atk = state.attack
    if atk is None or not atk.attacker_iid:
        return []
    atk_seat = int(atk.attacker_seat)
    if atk_seat == dmg_seat:
        return []
    p = state.player(atk_seat)
    done = getattr(p, "_dmg_hooks_done", None)
    if not isinstance(done, set):
        done = set()
        p._dmg_hooks_done = done  # type: ignore[attr-defined]
    sources = [("leader", p.leader_card_id, int(p.leader_don or 0))]
    sources.extend((c.iid, c.card_id, int(c.don_attached or 0)) for c in p.characters)
    out: list[dict[str, Any]] = []
    for src, cid, don in sources:
        if effects_negated_now(state, atk_seat, src, catalog):
            continue
        for ab in get_abilities(cid, "your_turn"):
            ton = str(ab.get("trigger_on") or "")
            if ton not in {"own_attack_dealt_damage", "you_dealt_damage"} or not ability_is_runnable(ab):
                continue
            if ton == "own_attack_dealt_damage" and atk.attacker_iid != src:
                continue
            key = (int(state.turn_number or 0), str(atk.attacker_iid), src, ton)
            if key in done:
                continue
            if not _ability_board_conditions_ok(state, atk_seat, ab, catalog, don_attached=don, source_iid=src):
                continue
            done.add(key)
            ops = [dict(o, source_iid=src, card_id=cid) for o in (ab.get("ops") or []) if isinstance(o, dict)]
            out.append({"seat": atk_seat, "src": src, "card_id": cid, "ops": ops, "optional": bool(ab.get("optional"))})
    return out


def _run_damage_hooks(state: MatchState, hooks: list[dict[str, Any]], resume: dict[str, Any], catalog: CatalogFn) -> bool:
    """Run damage hooks in order; an optional one asks its controller first. True if paused."""
    from battle.effects import apply_ops

    for i, hook in enumerate(hooks):
        if hook.get("optional"):
            state.pending_choice = PendingChoice(
                seat=int(hook["seat"]),
                card_id=str(hook["card_id"]),
                source_iid=str(hook["src"]),
                target_kind="self",
                options=[str(hook["src"])],
                remaining_ops=[{"op": "_deal_damage_hook", "hook": hook, "rest": hooks[i + 1:], "resume": resume}],
                optional=True,
                summary="Use this effect?",
                purpose="deal_damage_hook",
            )
            state.add_log({"key": "play.log.choice_offer", "name": state.player(int(hook["seat"])).username})
            state.touch()
            return True
        for line in apply_ops(state, int(hook["seat"]), list(hook["ops"]), catalog):
            state.add_log(line)
    return False


def _finish_life_damage_card(
    state: MatchState,
    seat: int,
    card_id: str,
    catalog: CatalogFn,
    *,
    banish: bool,
    remaining_hits: int,
    face_up: bool = False,
) -> bool:
    """The damaged Life card goes to the trash ([Banish]), offers its [Trigger], or goes to the hand."""
    player = state.player(seat)
    if banish:
        player.trash.append(card_id)
        state.add_log("play.log.life_banish", name=player.username, left=len(player.life))
        try:
            if fire_life_leave(state, seat, catalog):
                return True
        except Exception:
            pass
        return False
    info = catalog(card_id)
    if card_has_trigger(info):
        ops = []
        for raw in resolve_trigger_ops(card_id, info):
            op = dict(raw)
            op.setdefault("card_id", card_id)
            op.setdefault("source_iid", card_id)
            ops.append(op)
        summary = f"Trigger on {card_id}"
        try:
            from battle.effect_library import lookup_runnable_ability

            ab = lookup_runnable_ability(card_id, "trigger")
            if ab and ab.get("summary"):
                summary = str(ab.get("summary"))[:240]
            elif info.get("effect"):
                # Prefer trigger clause from paper text when present.
                import re as _re

                m = _re.search(r"(【觸發器】|【触发器】|【触发】|\[Trigger\])[^\n【\[]*", str(info.get("effect") or ""))
                if m:
                    summary = m.group(0).strip()[:240]
        except Exception:
            pass
        state.pending_trigger = PendingTrigger(
            seat=seat,
            card_id=card_id,
            ops=ops,
            remaining_hits=remaining_hits,
            banish=banish,
            summary=summary,
            face_up=face_up,
        )
        state.phase = "trigger"
        state.add_log("play.log.trigger_offer", name=player.username, id=card_id)
        state.touch()
        return True
    _life_card_to_hand(state, seat, card_id, face_up, catalog)
    state.add_log("play.log.life_taken", name=player.username, left=len(player.life))
    try:
        if fire_life_leave(state, seat, catalog):
            return True
    except Exception:
        pass
    return False


def _resolve_trigger(state: MatchState, seat: int, accept: bool, catalog: CatalogFn) -> dict[str, Any]:
    if _cs_scripts_mode():
        from battle import damage_flow

        result = damage_flow.resolve_trigger(state, seat, accept, catalog)
        _advance(state, catalog)
        state.touch()
        return result
    pending = state.pending_trigger
    if not pending or pending.seat != seat:
        return {"ok": False, "error": "No pending Trigger."}
    player = state.player(seat)
    card_id = pending.card_id
    remaining = pending.remaining_hits
    banish = pending.banish
    state.pending_trigger = None
    state.trigger_resume = None
    if accept:
        # Park in trash first so 「使這張卡片登場」can find self_card (10-1-5-3
        # default destination is trash unless the effect plays the card).
        state.add_log("play.log.trigger_yes", name=player.username, id=card_id)
        from battle import card_scripts as _cs_mod

        # Script mode: the card is not in the trash while its [Trigger] resolves (Q&A OP15-079 / OP15-097), except
        # when the effect plays this card itself (self_card), which finds it there.
        park_late = bool(_cs_mod.scripts_mode() and pending.ops and not any(
            isinstance(o, dict) and o.get("self_card") for o in pending.ops))
        if not park_late:
            player.trash.append(card_id)
        if pending.ops and _cs_mod.scripts_mode():
            # "[Trigger] If your Leader ...": the card is still revealed and trashed,
            # but nothing happens when the script's gate fails.
            from battle.effect_library import lookup_runnable_ability

            trig = lookup_runnable_ability(card_id, "trigger") or {}
            if not _ability_board_conditions_ok(state, seat, trig, catalog):
                pending.ops = []
        pre_iids = {c.iid for p in state.players for c in [*p.characters, *p.stages]}
        if pending.ops:
            stamped = []
            for raw in pending.ops:
                op = dict(raw)
                op.setdefault("card_id", card_id)
                op.setdefault("source_iid", card_id)
                stamped.append(op)
            logs = apply_ops(state, seat, stamped, catalog)
            for line in logs:
                state.add_log(line)
        if park_late:
            if any(isinstance(o, dict) and o.get("op") == "trigger_card_to_hand" for o in pending.ops or []):
                player.hand.append(card_id)  # 「and add this card to your hand」(OP12-109 / OP12-113)
            else:
                player.trash.append(card_id)
        if state.status == "playing" and not _pending_interactive(state):
            _fire_trigger_activation_watchers(state, seat, catalog, pre_iids)
        elif state.status == "playing":
            state.deferred_trigger_watchers = {"seat": seat, "pre_iids": sorted(pre_iids)}
    else:
        _life_card_to_hand(state, seat, card_id, bool(getattr(pending, "face_up", False)), catalog)
        state.add_log("play.log.trigger_no", name=player.username, id=card_id)
    try:
        if state.status == "playing" and not _pending_interactive(state):
            fire_life_leave(state, seat, catalog)
    except Exception:
        pass
    # Nested choice/search/effect from Trigger ops — stash remaining hits and wait.
    if state.status == "playing" and _pending_interactive(state):
        state.trigger_resume = {
            "seat": seat,
            "remaining_hits": int(remaining or 0),
            "banish": bool(banish),
        }
        rule_process(state)
        state.touch()
        return {"ok": True}
    # Continue remaining double-attack hits
    if remaining > 0 and state.status == "playing" and not _pending_interactive(state):
        paused = _deal_leader_damage_batch(state, seat, catalog, hits=remaining, banish=banish, continuing=True)
        if paused:
            return {"ok": True}
    # Finish battle
    if not _pending_interactive(state):
        state.attack = None
        if state.status == "playing":
            state.phase = "main"
    rule_process(state)
    state.touch()
    return {"ok": True}


def _end_turn(state: MatchState, catalog: CatalogFn) -> dict[str, Any]:
    # 6-6 End phase pipeline
    state.phase = "end"
    state.end_phase_step = "your_end"
    state.attack = None
    return _continue_end_phase(state, catalog)


def _check_winner(state: MatchState) -> None:
    """Compatibility wrapper — prefer Ch.9 rule_process."""
    rule_process(state)


def _confirm_effect(state: MatchState, seat: int, accept: bool, catalog: CatalogFn) -> dict[str, Any]:
    pending = state.pending_effect
    if not pending:
        return {"ok": False, "error": "No pending effect."}
    # Only the effect controller accepts / declines optional activations.
    if seat != pending.seat:
        return {"ok": False, "error": "Waiting for the effect controller."}
    pending.confirmations[seat] = accept
    if not accept:
        from battle.leave_replace import finish_optional_replace

        if getattr(state, "pending_replace", None):
            logs = finish_optional_replace(state, catalog, accept=False)
            for line in logs:
                state.add_log(line)
        else:
            state.add_log("play.log.effect_skipped")
            state.pending_effect = None
        state.touch()
        if state.status == "playing" and not _pending_interactive(state):
            _finish_cleared_interactive(state, catalog)
        return {"ok": True}
    # Accept: consume once-per-turn, then resolve ops.
    if getattr(state, "pending_replace", None):
        from battle.leave_replace import finish_optional_replace

        logs = finish_optional_replace(state, catalog, accept=True)
        for line in logs:
            state.add_log(line)
        state.touch()
        if state.status == "playing" and not _pending_interactive(state):
            _finish_cleared_interactive(state, catalog)
        return {"ok": True}
    if pending.once and getattr(pending, "once_tag", ""):
        tagged = state.player(pending.seat)
        tagged.once_tags_used.append(f"{pending.source_iid}|{pending.once_tag}")
    elif pending.once:
        player = state.player(pending.seat)
        if pending.source_iid == "leader":
            player.leader_once_used = True
        else:
            inst = next((c for c in player.characters if c.iid == pending.source_iid), None)
            if inst is not None:
                inst.once_used = True
            else:
                stage = next((s for s in player.stages if s.iid == pending.source_iid), None)
                if stage is not None:
                    stage.once_used = True
    for op in pending.ops:
        op.setdefault("card_id", pending.card_id)
        op.setdefault("source_iid", pending.source_iid)
        if op.get("op") == "search_deck":
            op.setdefault("card_id", pending.card_id)
            op.setdefault("source_iid", pending.source_iid)
    logs = apply_ops(state, pending.seat, pending.ops, catalog)
    for line in logs:
        state.add_log(line)
    if not state.pending_search and not state.pending_choice:
        state.add_log("play.log.effect_applied", id=pending.card_id, summary=pending.summary)
    # Only clear the prompt we just resolved: its ops may have raised a new one
    # (e.g. a K.O. offering an optional replacement), which must stay.
    if state.pending_effect is pending:
        state.pending_effect = None
    state.touch()
    if state.status == "playing" and not _pending_interactive(state):
        _finish_cleared_interactive(state, catalog)
    return {"ok": True}


def _resolve_choice(state: MatchState, seat: int, target_iid: str | None, catalog: CatalogFn) -> dict[str, Any]:
    pending = state.pending_choice
    if not pending or pending.seat != seat:
        return {"ok": False, "error": "No pending choice."}
    if target_iid is None and pending.then_op is not None and pending.remaining_ops \
            and isinstance(pending.remaining_ops[0], dict) and pending.remaining_ops[0].get("_up_to_more"):
        # Stopping an "up to N" pick early also ends the rest of that pick.
        pending.remaining_ops = list(pending.remaining_ops[1:])
    if pending.purpose == "replace_life_damage":
        if target_iid is not None and target_iid not in pending.options:
            return {"ok": False, "error": "Invalid choice target."}
        if _cs_scripts_mode():
            from battle import damage_flow

            state.pending_choice = None
            if target_iid is not None:
                # All of the damage is replaced (Q&A EB05-052). Trashing it is this player's own effect.
                damage_flow.cancel(state)
                for line in apply_ops(state, seat, [{"op": "trash", "target_iid": target_iid, "target_kind": "own_character",
                                                     "optional": False}], catalog):
                    state.add_log(line)
            _advance(state, catalog)
            state.touch()
            return {"ok": True}
        resume = (pending.remaining_ops or [{}])[0] if pending.remaining_ops else {}
        try:
            remaining = int(resume.get("remaining_hits") or 0)
        except (TypeError, ValueError):
            remaining = 0
        banish = bool(resume.get("banish"))
        try:
            dmg_seat = int(resume.get("seat", seat))
        except (TypeError, ValueError):
            dmg_seat = seat
        player = state.player(dmg_seat)
        state.pending_choice = None
        if target_iid is not None:
            inst = next((c for c in player.characters if c.iid == target_iid), None)
            if inst is not None:
                if inst.don_attached:
                    player.don_rested = int(player.don_rested or 0) + int(inst.don_attached or 0)
                    inst.don_attached = 0
                player.characters = [c for c in player.characters if c.iid != inst.iid]
                player.trash.append(inst.card_id)
                state.add_log(
                    {"key": "play.log.effect_applied", "summary": "replace_life_damage", "id": inst.card_id}
                )
            if remaining > 0 and state.status == "playing":
                paused = _deal_leader_damage_batch(
                    state, dmg_seat, catalog, hits=remaining, banish=banish, continuing=True
                )
                if paused:
                    state.touch()
                    return {"ok": True}
        else:
            paused = _deal_one_life_damage(
                state,
                dmg_seat,
                catalog,
                banish=banish,
                remaining_hits=remaining,
                skip_replace=True,
                extra_hit=bool(resume.get("extra_hit")),
            )
            if paused:
                state.touch()
                return {"ok": True}
            if remaining > 0 and state.status == "playing":
                paused = _deal_leader_damage_batch(
                    state, dmg_seat, catalog, hits=remaining, banish=banish, continuing=True
                )
                if paused:
                    state.touch()
                    return {"ok": True}
        state.touch()
        if state.status == "playing" and not _pending_interactive(state):
            _finish_cleared_interactive(state, catalog)
        return {"ok": True}
    if pending.purpose == "deal_damage_hook":
        if target_iid is not None and target_iid not in pending.options:
            return {"ok": False, "error": "Invalid choice target."}
        from battle.effects import apply_ops as _apply_hook_ops

        data = (pending.remaining_ops or [{}])[0]
        hook = dict(data.get("hook") or {})
        resume = dict(data.get("resume") or {})
        state.pending_choice = None
        if target_iid is not None:
            for line in _apply_hook_ops(state, int(hook.get("seat", seat)), list(hook.get("ops") or []), catalog):
                state.add_log(line)
        dmg_seat = int(resume.get("seat", 0))
        remaining = int(resume.get("remaining_hits") or 0)
        banish = bool(resume.get("banish"))
        if state.status == "playing" and _run_damage_hooks(state, list(data.get("rest") or []), resume, catalog):
            return {"ok": True}
        if state.status == "playing":
            paused = _finish_life_damage_card(
                state, dmg_seat, str(resume.get("card_id") or ""), catalog, banish=banish, remaining_hits=remaining,
                face_up=bool(resume.get("face_up")),
            )
            if paused:
                state.touch()
                return {"ok": True}
            if remaining > 0 and state.status == "playing":
                if _deal_leader_damage_batch(state, dmg_seat, catalog, hits=remaining, banish=banish, continuing=True):
                    state.touch()
                    return {"ok": True}
        state.touch()
        if state.status == "playing" and not _pending_interactive(state):
            _finish_cleared_interactive(state, catalog)
        return {"ok": True}
    if pending.purpose == "replace_leave":
        if target_iid is not None and target_iid not in pending.options:
            return {"ok": False, "error": "Invalid choice target."}
        from battle.leave_replace import finish_optional_replace

        state.pending_choice = None
        logs = finish_optional_replace(
            state, catalog, accept=target_iid is not None, target_iid=target_iid
        )
        for line in logs:
            state.add_log(line)
        state.touch()
        if state.status == "playing" and not _pending_interactive(state):
            _finish_cleared_interactive(state, catalog)
        return {"ok": True}
    if pending.purpose == ORDER_PURPOSE:
        if target_iid not in pending.options:
            return {"ok": False, "error": "Invalid choice target."}
        state.pending_choice = None
        _resolve_order_choice(state, str(target_iid), catalog)
        state.touch()
        return {"ok": True}
    from battle import damage_flow as _flow

    depth = _flow.depth(state)
    remaining = list(pending.remaining_ops or [])
    if target_iid is None and remaining and isinstance(remaining[0], dict) and remaining[0].get("_picked"):
        # Stopping an 「up to N」 pick: the ones already picked leave the field together.
        state.pending_choice = None
        logs = apply_ops(state, pending.controller_seat if pending.controller_seat is not None else seat,
                         [dict(remaining[0], _commit=True), *remaining[1:]], catalog)
        for line in logs:
            state.add_log(line)
        state.touch()
        return {"ok": True}
    then_op = pending.then_op
    target_kind = pending.target_kind
    controller = pending.controller_seat if pending.controller_seat is not None else seat
    state.pending_choice = None
    if target_iid is None:
        # Skip optional choice
        first = remaining[0] if remaining else None
        # Colon-cost declined: cancel everything after the colon (do not run remaining).
        if isinstance(first, dict) and first.get("as_cost"):
            paid = 0
            try:
                paid = int(getattr(state.player(controller), "_last_trash_hand_count", 0) or 0)
            except Exception:
                paid = 0
            # Any-number cost already paid at least once: stop trashing and resolve the rest.
            if first.get("op") == "trash_hand" and first.get("any_number") and paid > 0:
                rest = remaining[1:]
                if rest:
                    logs = apply_ops(state, controller, rest, catalog)
                    for line in logs:
                        state.add_log(line)
                _propagate_or_commit_once(state, pending, controller, paid=True)
                state.touch()
                if state.status == "playing" and not _pending_interactive(state):
                    _finish_cleared_interactive(state, catalog)
                return {"ok": True}
            rest_paid = 0
            try:
                rest_paid = int(getattr(state.player(controller), "_last_rest_don_count", 0) or 0)
            except Exception:
                rest_paid = 0
            if first.get("op") == "rest_don" and first.get("any_number") and rest_paid > 0:
                rest = remaining[1:]
                if rest:
                    logs = apply_ops(state, controller, rest, catalog)
                    for line in logs:
                        state.add_log(line)
                _propagate_or_commit_once(state, pending, controller, paid=True)
                state.touch()
                if state.status == "playing" and not _pending_interactive(state):
                    _finish_cleared_interactive(state, catalog)
                return {"ok": True}
            ret_paid = 0
            try:
                ret_paid = int(getattr(state.player(controller), "_last_return_don_count", 0) or 0)
            except Exception:
                ret_paid = 0
            if first.get("op") == "return_don" and first.get("any_number") and ret_paid > 0:
                rest = remaining[1:]
                if rest:
                    logs = apply_ops(state, controller, rest, catalog)
                    for line in logs:
                        state.add_log(line)
                from battle import card_scripts as _cs_ret

                if _cs_ret.scripts_mode() and first.get("_continue_return_don"):
                    # The player stopped returning: the DON!! went back as one return (OP09-061).
                    don_seat = state.other(controller) if str(first.get("owner") or "") == "opponent" else controller
                    state.deferred_don_returned = {"seat": don_seat, "n": ret_paid}
                _propagate_or_commit_once(state, pending, controller, paid=True)
                state.touch()
                if state.status == "playing" and not _pending_interactive(state):
                    _finish_cleared_interactive(state, catalog)
                return {"ok": True}
            _propagate_or_commit_once(state, pending, controller, paid=False)
            state.touch()
            if state.status == "playing" and not _pending_interactive(state):
                _finish_cleared_interactive(state, catalog)
            return {"ok": True}
        if then_op is None and remaining:
            # The first remaining op is the one that asked: drop it, or it asks again (OP18-105).
            remaining = remaining[1:]
        if remaining:
            logs = apply_ops(state, controller, remaining, catalog)
            for line in logs:
                state.add_log(line)
        _propagate_or_commit_once(state, pending, controller, paid=True)
        state.touch()
        if state.status == "playing" and not _pending_interactive(state):
            _finish_cleared_interactive(state, catalog)
        return {"ok": True}
    if target_iid not in pending.options:
        return {"ok": False, "error": "Invalid choice target."}

    logs: list[dict[str, Any]] = []
    if target_kind == "effect_option":
        branch = [dict(x) for x in ((pending.option_branches or {}).get(str(target_iid)) or [])]
        for bo in branch:
            # 「this Character」 inside a branch is the card that offered the choice (OP09-084).
            if pending.source_iid:
                bo.setdefault("source_iid", pending.source_iid)
            if pending.card_id:
                bo.setdefault("card_id", pending.card_id)
        if branch:
            logs = apply_ops(state, controller, branch, catalog)
        if remaining:
            logs.extend(continue_effect(state, controller, remaining, catalog, depth))
    elif target_kind == "life_owner":
        if remaining:
            first = dict(remaining[0])
            if target_iid in {"life_owner:opponent", "opponent"}:
                first["owner"] = "opponent"
                first["life_owner"] = "opponent"
            else:
                first["owner"] = "self"
                first["life_owner"] = "self"
            first.pop("target_iid", None)
            logs = apply_ops(state, controller, [first, *remaining[1:]], catalog)
    elif target_kind == "life_position":
        if remaining:
            first = dict(remaining[0])
            first["target_iid"] = target_iid
            if not re.match(r"^life:\d+$", str(target_iid)):
                # 「life:N」 names one card for a position-"any" pick (ST13-009); keep that position.
                first["position"] = "bottom" if target_iid == "life:bottom" else "top"
            logs = apply_ops(state, controller, [first, *remaining[1:]], catalog)
    elif remaining and isinstance(remaining[0], dict) and not (
        # A play / add-from-trash pick must not hand its token to the next hand op (EB04-025).
        then_op and str(then_op.get("op") or "") in {"play_from_hand", "add_from_trash", "hand_to_life"}
    ) and remaining[0].get("op") in {
        "trash_hand",
        "opponent_hand_to_bottom",
        "reveal_hand",
        "hand_to_deck",
    }:
        first = dict(remaining[0])
        first["target_iid"] = target_iid
        first["optional"] = False
        logs = apply_ops(state, controller, [first, *remaining[1:]], catalog)
    elif remaining and remaining[0].get("op") in {"activate_hand_trigger", "cards_to_life"} and str(target_iid).startswith(("hand:", "trash:")):
        # 「Activate the [Trigger] effect of the revealed card」(OP18-105): the pick feeds the op, not a play.
        first = dict(remaining[0])
        first["target_iid"] = target_iid
        logs = apply_ops(state, controller, [first, *remaining[1:]], catalog)
    elif target_kind == "hand_card" or str(target_iid).startswith("hand:") or str(target_iid).startswith("trash:"):
        if then_op and then_op.get("op") == "hand_to_life":
            op = dict(then_op)
            op["target_iid"] = target_iid
            logs = apply_ops(state, controller, [op, *remaining], catalog)
        elif then_op and then_op.get("op") == "add_from_trash":
            # Choice picked a trash:idx:cid token — move that card to hand or Life.
            from battle.effects import _deliver_trash_card

            m = re.match(r"^trash:(\d+):(.+)$", str(target_iid))
            player = state.player(controller)
            if str(then_op.get("owner") or "self") == "opponent":
                player = state.player(state.other(controller))
            if m:
                idx = int(m.group(1))
                cid = m.group(2)
                moved_cid = ""
                if 0 <= idx < len(player.trash) and player.trash[idx] == cid:
                    moved_cid = player.trash.pop(idx)
                elif cid in player.trash:
                    player.trash.remove(cid)
                    moved_cid = cid
                if moved_cid:
                    dest = _deliver_trash_card(player, moved_cid, then_op)
                    key = {"life": "play.log.add_life", "deck": "play.log.return_bottom"}.get(dest, "play.log.draws")
                    logs.append({"key": key, "name": player.username, "n": 1})
            if remaining:
                logs.extend(apply_ops(state, controller, remaining, catalog))
        else:
            as_rested = bool(then_op and then_op.get("as_rested"))
            replace_iid = str((then_op or {}).get("replace_iid") or "") or None
            src = str((then_op or {}).get("source_iid") or pending.source_iid or "")
            by_char = bool(
                (then_op or {}).get("by_character_effect")
                or (src and src != "leader" and any(c.iid == src for c in state.player(controller).characters))
            )
            picked_cid = str(target_iid).split(":", 2)[-1]
            picked_cost = printed_cost(catalog(picked_cid))
            if str(target_iid).startswith("hand:") and _cs_scripts_mode():
                picked_cost = effective_play_cost(state, controller, picked_cid, catalog, as_card=True)
            played = _effect_play_from_hand_token(
                state,
                controller,
                target_iid,
                catalog,
                as_rested=as_rested,
                replace_iid=replace_iid,
                by_character_effect=by_char,
            )
            if not played.get("ok") and played.get("need_replace"):
                # Board full — ask which Character to trash for space (same slot).
                options = [c.iid for c in state.player(controller).characters]
                if options:
                    play_then = dict(then_op or {"op": "play_from_hand", "optional": True})
                    play_then["token"] = target_iid
                    state.pending_choice = PendingChoice(
                        seat=controller,
                        card_id=str((then_op or {}).get("card_id") or pending.card_id or ""),
                        source_iid=str((then_op or {}).get("source_iid") or pending.source_iid or ""),
                        target_kind="own_character",
                        options=options,
                        remaining_ops=list(remaining),
                        optional=bool((then_op or {}).get("optional", True)),
                        summary="Choose a Character to trash for space",
                        purpose="replace",
                        then_op={
                            "op": "play_token_after_replace",
                            "token": target_iid,
                            "as_rested": as_rested,
                        },
                    )
                    state.add_log("play.log.choice_offer", name=state.player(controller).username)
                    state.touch()
                    return {"ok": True}
            if not played.get("ok"):
                state.add_log({"key": "play.log.effect_unsupported", "id": str(played.get("error") or "play_from_hand")})
            else:
                logs.extend(played.get("logs") or [])
                if remaining and str(target_iid).startswith(("hand:", "trash:")):
                    m_play = re.match(r"^(hand|trash):(\d+):(.+)$", str(target_iid))
                    played_cid = m_play.group(3) if m_play else ""
                    if played_cid:
                        patched_remaining: list[dict[str, Any]] = []
                        skipped_cont = False
                        for rop in remaining:
                            if (
                                not skipped_cont
                                and isinstance(rop, dict)
                                and rop.get("op") == "play_from_hand"
                            ):
                                rop = dict(rop)
                                if rop.get("total_cost_lte") is not None:
                                    nb = int(rop["total_cost_lte"]) - picked_cost
                                    if nb <= 0:
                                        skipped_cont = True
                                        continue
                                    rop["total_cost_lte"] = nb
                                if rop.get("different_names"):
                                    info = catalog(played_cid)
                                    nm = str(info.get("name") or info.get("name_en") or played_cid)
                                    prior = str(rop.get("exclude_name") or "").strip()
                                    rop["exclude_name"] = f"{prior}|{nm}" if prior else nm
                                skipped_cont = True
                            patched_remaining.append(rop)
                        remaining = patched_remaining
            if remaining:
                logs.extend(continue_effect(state, controller, remaining, catalog, depth))
    elif then_op and then_op.get("op") == "play_token_after_replace":
        src = str(then_op.get("source_iid") or pending.source_iid or "")
        by_char = bool(
            then_op.get("by_character_effect")
            or (src and src != "leader" and any(c.iid == src for c in state.player(controller).characters))
        )
        played = _effect_play_from_hand_token(
            state,
            controller,
            str(then_op.get("token") or ""),
            catalog,
            as_rested=bool(then_op.get("as_rested")),
            replace_iid=target_iid,
            by_character_effect=by_char,
            origin=str(then_op.get("origin") or "") or None,
        )
        if played.get("ok"):
            logs.extend(played.get("logs") or [])
        if remaining:
            logs.extend(continue_effect(state, controller, remaining, catalog, depth))
    elif then_op and isinstance(then_op, dict):
        op = dict(then_op)
        op["target_iid"] = target_iid
        logs = apply_ops(state, controller, [op, *remaining], catalog)
    elif remaining:
        first = dict(remaining[0])
        first["target_iid"] = target_iid
        logs = apply_ops(state, controller, [first, *remaining[1:]], catalog)
    for line in logs:
        state.add_log(line)
    # If a When Attacking choice rewrote base power, refresh declared attack power.
    if state.attack and state.attack.attacker_seat == controller:
        state.attack.declared_power = inst_power(state, controller, state.attack.attacker_iid, catalog)
    _propagate_or_commit_once(state, pending, controller, paid=True)
    state.touch()
    if state.status == "playing" and not _pending_interactive(state):
        _finish_cleared_interactive(state, catalog)
    return {"ok": True}


def _effect_play_from_hand_token(
    state: MatchState,
    seat: int,
    token: str,
    catalog: CatalogFn,
    *,
    as_rested: bool = False,
    replace_iid: str | None = None,
    by_character_effect: bool = False,
    origin: str | None = None,
) -> dict[str, Any]:
    """Play a hand/trash card for free via effect (no DON!! cost).

    Token: hand:{idx}:{card_id} or trash:{idx}:{card_id}.
    ``origin``: where the card really comes from when it is only parked in the hand (a deck search).
    """
    player = state.player(seat)
    m = re.match(r"^(hand|trash|deck|life):(\d+):(.+)$", str(token))
    if not m:
        return {"ok": False, "error": "Bad hand/trash token."}
    if m.group(1) == "life":
        # 「Reveal 1 card from the top of your Life cards … you may play that card」(OP10-022).
        lidx, lcid = int(m.group(2)), m.group(3)
        if lidx >= len(player.life) or player.life[lidx] != lcid:
            return {"ok": False, "error": "Card no longer in life."}
        player.life.pop(lidx)
        faces = list(getattr(player, "life_face", None) or [])
        if lidx < len(faces):
            faces.pop(lidx)
            player.life_face = faces
        player.hand.append(lcid)
        token = f"hand:{len(player.hand) - 1}:{lcid}"
        m = re.match(r"^(hand|trash|deck):(\d+):(.+)$", token)
        assert m is not None
    zone = m.group(1)
    idx = int(m.group(2))
    cid = m.group(3)
    pile = player.hand if zone == "hand" else player.deck if zone == "deck" else player.trash
    if idx < 0 or idx >= len(pile) or pile[idx] != cid:
        # Index may have drifted; find first matching card id.
        try:
            idx = pile.index(cid)
        except ValueError:
            return {"ok": False, "error": f"Card no longer in {zone}."}
    info = catalog(cid)
    ctype = card_type_of(info)
    if ctype == "stage":
        pile.pop(idx)
        if player.stages:
            old = player.stages.pop(0)
            player.trash.append(old.card_id)
        keywords = detect_keywords(info)
        inst = CardInst(
            iid=new_iid("st"),
            card_id=cid,
            rested=bool(as_rested),
            summoning_sick=False,
            keywords=keywords,
        )
        player.stages.append(inst)
        logs: list[dict[str, Any]] = [{"key": "play.log.sets_stage", "name": player.username, "id": cid}]
        prev = int(getattr(player, "_last_play_from_hand_count", 0) or 0)
        setattr(player, "_last_play_from_hand_count", prev + 1)
        pending = resolve_ability(
            state, seat, cid, inst.iid, "on_play", info, None, allow_llm=False, catalog=catalog
        )
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog)
        return {"ok": True, "logs": logs}
    if ctype == "event":
        # Activate Event from hand/trash via effect (usually free; e.g. OP15-046 Sabo).
        pile.pop(idx)
        player.trash.append(cid)
        logs = [{"key": "play.log.plays_event", "name": player.username, "id": cid}]
        _record_event_activated(state, seat, cid, catalog)
        # Prefer Main/on_play text; Counter-only events still resolve counter_event ops if present.
        pending = _resolve_event_play_ability(state, seat, cid, info, catalog)
        if (not pending or not pending.ops) and has_counter_timing(info) and not _cs_scripts_mode():
            pending = resolve_ability(
                state, seat, cid, cid, "counter_event", info, None, allow_llm=False, catalog=catalog
            )
        if pending and pending.ops:
            _run_pending_effect(state, pending, catalog, nested=True)
        _event_after_effects(state, seat, cid, catalog)
        return {"ok": True, "logs": logs}
    if ctype != "character":
        return {"ok": False, "error": "Only characters/stages/events supported for play_from_hand."}
    replace_at: int | None = None
    if len(player.characters) >= 5:
        if not replace_iid or not any(c.iid == replace_iid for c in player.characters):
            return {"ok": False, "error": "Character area full.", "need_replace": True}
        replace_at = next(i for i, c in enumerate(player.characters) if c.iid == replace_iid)
        removed = _remove_character(player, replace_iid, to_trash=True)
        if removed:
            state.add_log("play.log.trash_for_space", name=player.username, id=removed.card_id)
    pile.pop(idx)
    keywords = detect_keywords(info)
    rush_full = has_rush(info)
    if not as_rested and _cs_scripts_mode() and _characters_enter_rested(player):
        # 「Your Character cards are played rested」(OP09-022) covers plays by effects too.
        as_rested = True
    inst = CardInst(
        iid=new_iid("ch"),
        card_id=cid,
        rested=bool(as_rested),
        summoning_sick=not rush_full,
        keywords=keywords,
        played_turn=int(state.turn_number or 0),
    )
    if replace_at is not None:
        player.characters.insert(min(replace_at, len(player.characters)), inst)
    else:
        player.characters.append(inst)
    logs = [{"key": "play.log.plays", "name": player.username, "id": cid}]
    player._last_effect_played_iids = [inst.iid]
    prev = int(getattr(player, "_last_play_from_hand_count", 0) or 0)
    setattr(player, "_last_play_from_hand_count", prev + 1)
    _after_character_enters(
        state,
        seat,
        inst.iid,
        cid,
        catalog,
        from_zone=origin or zone,
        by_character_effect=by_character_effect,
    )
    return {"ok": True, "logs": logs}


def _toggle_or_resolve_search(state: MatchState, seat: int, index: int, catalog: CatalogFn) -> dict[str, Any]:
    """Toggle a search pick. Auto-resolve when max_add == 1; otherwise wait for confirm_search."""
    pending = state.pending_search
    if not pending or pending.seat != seat:
        return {"ok": False, "error": "No pending search."}
    if pending.phase != "pick":
        return {"ok": False, "error": "Search pick already resolved."}
    idx = int(index)
    if idx not in pending.eligible:
        return {"ok": False, "error": "Card is not eligible."}
    selected = list(pending.selected or [])
    if idx in selected:
        selected = [x for x in selected if x != idx]
    else:
        if len(selected) >= max(1, int(pending.max_add or 1)):
            if int(pending.max_add or 1) <= 1:
                selected = [idx]
            else:
                return {"ok": False, "error": "Already selected the maximum number of cards."}
        else:
            selected.append(idx)
    pending.selected = selected
    # Single-add searches keep one-tap UX.
    if int(pending.max_add or 1) <= 1 and selected:
        return _resolve_search(state, seat, selected, catalog)
    state.touch()
    return {"ok": True}


def _finish_search(state: MatchState, seat: int, remaining: list[dict[str, Any]], catalog: CatalogFn) -> dict[str, Any]:
    state.pending_search = None
    if remaining:
        logs = apply_ops(state, seat, remaining, catalog)
        for line in logs:
            state.add_log(line)
    state.touch()
    return {"ok": True}


def _resolve_search(state: MatchState, seat: int, picks: list[int], catalog: CatalogFn) -> dict[str, Any]:
    pending = state.pending_search
    if not pending or pending.seat != seat:
        return {"ok": False, "error": "No pending search."}
    if pending.phase != "pick":
        return {"ok": False, "error": "Search pick already resolved."}
    player = state.player(seat)
    selected: list[str] = []
    leftovers: list[str] = []
    pick_set = {int(i) for i in picks}
    for i, cid in enumerate(pending.revealed):
        if i in pick_set and i in pending.eligible and len(selected) < pending.max_add:
            selected.append(cid)
        else:
            leftovers.append(cid)
    if selected:
        if str(pending.destination or "hand") == "play":
            for cid in selected:
                # Park into hand briefly so the free-play helper can consume it.
                player.hand.append(cid)
                token = f"hand:{len(player.hand) - 1}:{cid}"
                by_char = any(c.iid == pending.source_iid for c in player.characters)
                played = _effect_play_from_hand_token(
                    state, seat, token, catalog, as_rested=bool(getattr(pending, "play_rested", False)),
                    by_character_effect=by_char and _cs_scripts_mode(), origin="deck" if _cs_scripts_mode() else None,
                )
                if played.get("need_replace") and _cs_scripts_mode():
                    # 3-7-6-1: with 5 Characters already there, 1 of them is trashed to make room.
                    pending.remaining_ops = [
                        {"op": "play_from_hand", "self_card": True, "card_id": cid, "source_iid": pending.source_iid, "from_zone": "hand",
                         "card_type": "character", "as_rested": bool(getattr(pending, "play_rested", False)), "optional": False,
                         "origin": "deck"},
                        *(pending.remaining_ops or []),
                    ]
                    continue
                if not played.get("ok"):
                    # Could not play (board full etc.) — leave in hand as fallback.
                    state.add_log(
                        {
                            "key": "play.log.effect_unsupported",
                            "id": str(played.get("error") or "search_play"),
                        }
                    )
                else:
                    for line in played.get("logs") or []:
                        state.add_log(line)
            if pending.reveal_adds:
                state.add_log(
                    {
                        "key": "play.log.searches_reveal",
                        "name": player.username,
                        "n": len(selected),
                        "ids": ", ".join(selected),
                    }
                )
            else:
                state.add_log({"key": "play.log.searches", "name": player.username, "n": len(selected)})
        elif str(pending.destination or "hand") == "trash":
            # 「Look at 5 cards … and trash up to 2 cards」(OP03-083): picks go to the trash.
            player.trash.extend(selected)
            state.add_log({"key": "play.log.trashes_many", "name": player.username, "n": len(selected)})
        elif str(pending.destination or "hand") == "life":
            from battle.effects import _place_cid_on_life

            face_up = str(getattr(pending, "face", None) or "down").strip().lower() == "up"
            for cid in selected:
                _place_cid_on_life(player, cid, top=True, face_up=face_up)
            if pending.reveal_adds:
                state.add_log(
                    {
                        "key": "play.log.searches_reveal",
                        "name": player.username,
                        "n": len(selected),
                        "ids": ", ".join(selected),
                    }
                )
                state.public_search_adds = {"seat": seat, "n": len(selected), "ids": list(selected)}
            else:
                state.add_log({"key": "play.log.searches", "name": player.username, "n": len(selected)})
                state.public_search_adds = {"seat": seat, "n": len(selected), "ids": []}
            state.add_log({"key": "play.log.add_life", "name": player.username, "n": len(selected)})
        elif str(pending.destination or "") == "deck_top_life_rest":
            # ST13-016 style: selected → deck top; leftovers → reorder onto Life.
            remaining = list(pending.remaining_ops or [])
            life_seat = getattr(pending, "life_seat", None)
            life_owner = state.player(int(life_seat)) if life_seat is not None else player
            if selected:
                player.deck = list(selected) + player.deck
                state.add_log({"key": "play.log.effect_applied", "summary": "life_to_deck_top", "n": len(selected)})
            if leftovers:
                if len(leftovers) == 1:
                    life_owner.life = list(leftovers)
                    life_owner.life_face = _restore_life_faces(life_owner, life_owner.life)
                    return _finish_search(state, seat, remaining, catalog)
                state.pending_search = PendingSearch(
                    seat=pending.seat,
                    card_id=pending.card_id,
                    source_iid=pending.source_iid,
                    revealed=list(leftovers),
                    eligible=list(range(len(leftovers))),
                    max_add=0,
                    summary=pending.summary,
                    remaining_ops=remaining,
                    phase="order",
                    bottom_order=[],
                    order_bottom=True,
                    destination="life_reorder",
                    life_seat=life_owner.seat,
                    order_dest="top",
                    reveal_adds=pending.reveal_adds,
                    added_card_ids=list(selected),
                )
                state.add_log("play.log.search_order", name=player.username, n=len(leftovers))
                state.touch()
                return {"ok": True}
            return _finish_search(state, seat, remaining, catalog)
        else:
            player.hand.extend(selected)
            if pending.reveal_adds:
                state.add_log(
                    {
                        "key": "play.log.searches_reveal",
                        "name": player.username,
                        "n": len(selected),
                        "ids": ", ".join(selected),
                    }
                )
                state.public_search_adds = {"seat": seat, "n": len(selected), "ids": list(selected)}
            else:
                state.add_log({"key": "play.log.searches", "name": player.username, "n": len(selected)})
                state.public_search_adds = {"seat": seat, "n": len(selected), "ids": []}
    if selected:
        # 「If you did not add a card to your hand, draw 1 card」(P-134).
        pending.remaining_ops = [op for op in pending.remaining_ops or [] if not op.get("if_none_added")]
    remaining = list(pending.remaining_ops or [])
    # Trash-the-rest looks: leftovers go to trash (no bottom order).
    if leftovers and bool(getattr(pending, "trash_rest", False)):
        player.trash.extend(leftovers)
        state.add_log({"key": "play.log.trashes_many", "name": player.username, "n": len(leftovers)})
        return _finish_search(state, seat, remaining, catalog)
    # Unchosen / ineligible revealed cards go to bottom; ask for order when ≥2.
    if len(leftovers) >= 2 and pending.order_bottom:
        to_tb = bool(getattr(pending, "to_top_or_bottom", False))
        dest = str(getattr(pending, "order_dest", None) or "").strip().lower()
        if to_tb and dest not in {"top", "bottom"}:
            phase = "choose_dest"
            dest = ""
        else:
            phase = "order"
            if dest not in {"top", "bottom"}:
                dest = "bottom"
        state.pending_search = PendingSearch(
            seat=pending.seat,
            card_id=pending.card_id,
            source_iid=pending.source_iid,
            revealed=list(leftovers),
            eligible=list(range(len(leftovers))),
            max_add=0,
            trait_contains=pending.trait_contains,
            name_contains=pending.name_contains,
            card_type=pending.card_type,
            summary=pending.summary,
            remaining_ops=remaining,
            phase=phase,
            bottom_order=[],
            order_bottom=True,
            exclude_name=pending.exclude_name,
            destination=pending.destination,
            face=str(getattr(pending, "face", None) or "down"),
            trash_rest=False,
            reveal_adds=pending.reveal_adds,
            added_card_ids=list(selected),
            order_dest=dest,
            to_top_or_bottom=to_tb,
        )
        if phase == "choose_dest":
            state.add_log("play.log.choice_offer", name=player.username)
        else:
            state.add_log("play.log.search_order", name=player.username, n=len(leftovers))
        state.touch()
        return {"ok": True}
    # Single leftover (or no order): still respect top vs bottom when to_top_or_bottom.
    if leftovers:
        to_tb = bool(getattr(pending, "to_top_or_bottom", False))
        dest = str(getattr(pending, "order_dest", None) or "bottom").strip().lower()
        if to_tb and dest not in {"top", "bottom"}:
            state.pending_search = PendingSearch(
                seat=pending.seat,
                card_id=pending.card_id,
                source_iid=pending.source_iid,
                revealed=list(leftovers),
                eligible=list(range(len(leftovers))),
                max_add=0,
                trait_contains=pending.trait_contains,
                name_contains=pending.name_contains,
                card_type=pending.card_type,
                summary=pending.summary,
                remaining_ops=remaining,
                phase="choose_dest",
                bottom_order=[],
                order_bottom=bool(pending.order_bottom),
                exclude_name=pending.exclude_name,
                destination=pending.destination,
                face=str(getattr(pending, "face", None) or "down"),
                trash_rest=False,
                reveal_adds=pending.reveal_adds,
                added_card_ids=list(selected),
                order_dest="",
                to_top_or_bottom=True,
            )
            state.add_log("play.log.choice_offer", name=player.username)
            state.touch()
            return {"ok": True}
        if dest == "top":
            player.deck = list(leftovers) + player.deck
        else:
            player.deck.extend(leftovers)
        return _finish_search(state, seat, remaining, catalog)
    return _finish_search(state, seat, remaining, catalog)


def _restore_life_faces(life_owner, cards: list[str]) -> list[bool]:
    """Life cards put back after being looked at keep the face they had (a face-up card stays face-up)."""
    stash = list(getattr(life_owner, "_reorder_faces", None) or [])
    life_owner._reorder_faces = []  # type: ignore[attr-defined]
    out: list[bool] = []
    for cid in cards:
        hit = next((i for i, (c, _) in enumerate(stash) if c == cid), None)
        out.append(bool(stash.pop(hit)[1]) if hit is not None else False)
    return out


def _order_search_bottom(state: MatchState, seat: int, index: int, catalog: CatalogFn) -> dict[str, Any]:
    pending = state.pending_search
    if not pending or pending.seat != seat or pending.phase != "order":
        return {"ok": False, "error": "No pending search order."}
    if index < 0 or index >= len(pending.revealed):
        return {"ok": False, "error": "Invalid order index."}
    cid = pending.revealed.pop(index)
    pending.bottom_order.append(cid)
    pending.eligible = list(range(len(pending.revealed)))
    if pending.revealed:
        state.touch()
        return {"ok": True}
    player = state.player(seat)
    dest = str(getattr(pending, "order_dest", None) or "bottom").strip().lower()
    destination = str(getattr(pending, "destination", None) or "hand")
    if destination == "life_reorder":
        life_seat = getattr(pending, "life_seat", None)
        life_owner = state.player(int(life_seat)) if life_seat is not None else player
        # First chosen = Life top (index 0).
        life_owner.life = list(pending.bottom_order)
        life_owner.life_face = _restore_life_faces(life_owner, life_owner.life)
        state.add_log(
            {
                "key": "play.log.effect_applied",
                "summary": "reorder_life",
                "n": len(life_owner.life),
            }
        )
        remaining = list(pending.remaining_ops or [])
        return _finish_search(state, seat, remaining, catalog)
    if dest == "top":
        player.deck = list(pending.bottom_order) + player.deck
    else:
        player.deck.extend(pending.bottom_order)
    remaining = list(pending.remaining_ops or [])
    return _finish_search(state, seat, remaining, catalog)


def _resolve_search_dest(state: MatchState, seat: int, target_iid: str, catalog: CatalogFn) -> dict[str, Any]:
    """Choose top vs bottom for search leftovers (paper: 卡組上面或下面)."""
    pending = state.pending_search
    if not pending or pending.seat != seat or pending.phase != "choose_dest":
        return {"ok": False, "error": "No pending search destination."}
    dest = "top" if target_iid == "deck:top" else "bottom"
    leftovers = list(pending.revealed)
    remaining = list(pending.remaining_ops or [])
    if len(leftovers) >= 2 and pending.order_bottom:
        state.pending_search = PendingSearch(
            seat=pending.seat,
            card_id=pending.card_id,
            source_iid=pending.source_iid,
            revealed=leftovers,
            eligible=list(range(len(leftovers))),
            max_add=0,
            trait_contains=pending.trait_contains,
            name_contains=pending.name_contains,
            card_type=pending.card_type,
            summary=pending.summary,
            remaining_ops=remaining,
            phase="order",
            bottom_order=[],
            order_bottom=True,
            exclude_name=pending.exclude_name,
            destination=pending.destination,
            face=str(getattr(pending, "face", None) or "down"),
            trash_rest=False,
            reveal_adds=pending.reveal_adds,
            added_card_ids=list(getattr(pending, "added_card_ids", None) or []),
            order_dest=dest,
            to_top_or_bottom=True,
        )
        state.add_log("play.log.search_order", name=state.player(seat).username, n=len(leftovers))
        state.touch()
        return {"ok": True}
    player = state.player(seat)
    if dest == "top":
        player.deck = leftovers + player.deck
    else:
        player.deck.extend(leftovers)
    return _finish_search(state, seat, remaining, catalog)


def _undo_search_order(state: MatchState, seat: int) -> dict[str, Any]:
    pending = state.pending_search
    if not pending or pending.seat != seat or pending.phase != "order":
        return {"ok": False, "error": "No pending search order."}
    if not pending.bottom_order:
        return {"ok": False, "error": "Nothing to undo."}
    cid = pending.bottom_order.pop()
    pending.revealed.append(cid)
    pending.eligible = list(range(len(pending.revealed)))
    state.touch()
    return {"ok": True}


def _purpose_from_op(op: dict[str, Any] | None) -> str:
    from battle.choice_purpose import purpose_from_op

    return purpose_from_op(op)


def _pending_choice_purpose(pending: Any) -> str:
    from battle.choice_purpose import view_choice_purpose

    return view_choice_purpose(pending)


def public_view(state: MatchState, viewer_seat: int | None, catalog: CatalogFn) -> dict[str, Any]:
    def enrich_char(p: PlayerState, c: CardInst) -> dict[str, Any]:
        info = catalog(c.card_id)
        keys = [k for k in live_keywords(info, c, state=state, owner_seat=p.seat, catalog=catalog) if k != "trigger"]
        pub = c.to_public()
        pub["keywords"] = keys
        pub["power"] = inst_power(state, p.seat, c.iid, catalog)
        pub["cost"] = effective_character_cost(state, p.seat, c, catalog)
        pub["cannot_attack"] = (
            _character_cannot_attack(state, p.seat, c, catalog)
            or _character_denied_attack(p, c.iid)
            or _character_denied_rest(p, c.iid)
        )
        pub["cannot_rest"] = _character_denied_rest(p, c.iid)
        return pub

    def player_view(p: PlayerState, hide_hand: bool) -> dict[str, Any]:
        leader_keys = live_leader_keywords(state, p.seat, catalog)
        # Face-up Life cards are public to both players (card id); face-down stay opaque.
        life_faces: list[dict[str, Any]] = []
        faces = list(p.life_face or [])
        if faces and len(faces) != len(p.life):
            # Keep aligned defensively.
            while len(faces) < len(p.life):
                faces.append(False)
            faces = faces[: len(p.life)]
        if not faces:
            life_faces = [{"face_up": False, "card_id": None} for _ in p.life]
        else:
            for cid, up in zip(p.life, faces):
                life_faces.append(
                    {
                        "face_up": bool(up),
                        "card_id": cid if up else None,
                    }
                )
        return {
            "seat": p.seat,
            "user_id": p.user_id,
            "username": p.username,
            "is_ai": p.is_ai,
            "leader_card_id": p.leader_card_id,
            "leader_rested": p.leader_rested,
            "leader_don": p.leader_don,
            "leader_power": inst_power(state, p.seat, "leader", catalog) if state.players else 0,
            "leader_keywords": leader_keys,
            "leader_cannot_attack": bool(_leader_denied_attack(p)),
            "life": p.life_count,
            "life_faces": life_faces,
            "deck_count": len(p.deck),
            "hand_count": len(p.hand),
            "hand": [] if hide_hand else list(p.hand),
            # Trash is public; send the full pile so either player can inspect it.
            "trash": list(p.trash),
            "characters": [enrich_char(p, c) for c in p.characters],
            "stages": [enrich_char(p, c) for c in p.stages],
            "don_active": p.don_active,
            "don_rested": p.don_rested,
            "don_given": p.don_given,
            "don_deck_size": don_deck_cap(p),
            "mulligan_done": p.mulligan_done,
        }

    return {
        "room_code": state.room_code,
        "status": state.status,
        "phase": state.phase,
        "turn_seat": state.turn_seat,
        "first_seat": state.first_seat,
        "turn_number": state.turn_number,
        "mulligan_seat": state.mulligan_seat,
        "winner_seat": state.winner_seat,
        "viewer_seat": viewer_seat,
        "acting_seat": viewer_seat,
        "vs_ai": any(bool(getattr(p, "is_ai", False)) for p in state.players),
        "log": list(state.log[-24:]),
        "attack": None
        if not state.attack
        else {
            "attacker_seat": state.attack.attacker_seat,
            "attacker_iid": state.attack.attacker_iid,
            "target_iid": state.attack.target_iid,
            "declared_power": state.attack.declared_power,
            "blocker_iid": state.attack.blocker_iid,
            "counter_bonus": state.attack.counter_bonus,
            "counter_buffs": dict(state.attack.counter_buffs),
            "combat_entered": bool(state.attack.combat_entered),
            "combat_phase": str(state.attack.combat_phase or "block"),
        },
        "pending_effect": None
        if not state.pending_effect
        else {
            "effect_id": state.pending_effect.effect_id,
            "seat": state.pending_effect.seat,
            "card_id": state.pending_effect.card_id,
            "source_iid": state.pending_effect.source_iid,
            "summary": state.pending_effect.summary,
            "ops": state.pending_effect.ops,
            "uncertain": state.pending_effect.uncertain,
            "confirmations": state.pending_effect.confirmations,
        },
        "pending_trigger": None
        if not state.pending_trigger
        else {
            "seat": state.pending_trigger.seat,
            "card_id": state.pending_trigger.card_id,
            "summary": state.pending_trigger.summary,
            "ops": state.pending_trigger.ops,
            "remaining_hits": state.pending_trigger.remaining_hits,
        },
        "pending_search": None
        if not state.pending_search
        else {
            "seat": state.pending_search.seat,
            "card_id": state.pending_search.card_id,
            "source_iid": state.pending_search.source_iid,
            "phase": state.pending_search.phase,
            "revealed": list(state.pending_search.revealed)
            if viewer_seat is not None and viewer_seat == state.pending_search.seat
            else [None] * len(state.pending_search.revealed),
            "eligible": list(state.pending_search.eligible)
            if viewer_seat is not None and viewer_seat == state.pending_search.seat
            else [],
            "bottom_order": list(state.pending_search.bottom_order)
            if viewer_seat is not None and viewer_seat == state.pending_search.seat
            else [None] * len(state.pending_search.bottom_order),
            "max_add": state.pending_search.max_add,
            "selected": list(state.pending_search.selected)
            if viewer_seat is not None and viewer_seat == state.pending_search.seat
            else [],
            "trait_contains": state.pending_search.trait_contains,
            "name_contains": state.pending_search.name_contains,
            "card_type": state.pending_search.card_type,
            "exclude_name": state.pending_search.exclude_name,
            "summary": state.pending_search.summary,
            "order_bottom": state.pending_search.order_bottom,
            "to_top_or_bottom": bool(getattr(state.pending_search, "to_top_or_bottom", False)),
            "order_dest": str(getattr(state.pending_search, "order_dest", None) or ""),
            "trash_rest": bool(getattr(state.pending_search, "trash_rest", False)),
            "reveal_adds": bool(state.pending_search.reveal_adds),
            "destination": state.pending_search.destination,
        },
        "public_search_adds": None
        if not state.public_search_adds
        else {
            "seat": state.public_search_adds.get("seat"),
            "n": int(state.public_search_adds.get("n") or len(state.public_search_adds.get("ids") or [])),
            # Restricted search: expose selected card ids to both players.
            # Unrestricted: ids stay empty (count-only disclosure).
            "ids": list(state.public_search_adds.get("ids") or []),
        },
        "pending_choice": None
        if not state.pending_choice
        else {
            "seat": state.pending_choice.seat,
            "card_id": state.pending_choice.card_id,
            "source_iid": state.pending_choice.source_iid,
            "target_kind": state.pending_choice.target_kind,
            "options": list(state.pending_choice.options)
            if viewer_seat is not None and viewer_seat == state.pending_choice.seat
            else [],
            "option_labels": dict(state.pending_choice.option_labels)
            if viewer_seat is not None and viewer_seat == state.pending_choice.seat
            else {},
            "optional": state.pending_choice.optional,
            "multi_select": bool(state.pending_choice.multi_select),
            "summary": state.pending_choice.summary,
            "purpose": _pending_choice_purpose(state.pending_choice),
        },
        "players": [
            player_view(p, hide_hand=(viewer_seat is None or p.seat != viewer_seat))
            for p in state.players
        ],
        "legal_actions": legal_actions(state, viewer_seat, catalog) if viewer_seat is not None else [],
    }
