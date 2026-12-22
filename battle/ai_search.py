"""Look-ahead on top of the heuristic AI (``battle/ai.py``).

The heuristic scores every legal action. For the AI's own Main Phase moves,
its Block / Counter answers and its effect prompts (targets, searched cards,
optional effects), the few best are each tried on a copy of the match: the copy
plays on with the heuristic for both seats until the turn is over, and the
board is scored by a small win predictor (``battle/ai_value.json``, fitted on
self-play). Each candidate is tried on ``_SAMPLES`` different deals
of the hidden cards; the best average wins, and the heuristic's own pick keeps
a small edge (``_KEEP_MARGIN``).

Fairness: before each copy plays on, hidden cards are re-dealt at random. The
opponent's hand, deck and face-down Life are shuffled together and dealt back
in the same sizes; the AI's own deck and face-down Life are shuffled. So the
search never sees the real opponent hand or either deck order.

Cost is bounded by ``_BUDGET_SEC`` per decision. A sampling round cut short by
the budget is dropped (it would favour the candidates tried first), unless it
is the only one. ``OPCG_AI_SEARCH=0`` turns the search off.

Strength was measured with ``scripts/ai_arena.py`` (seat-swapped self-play).
"""

from __future__ import annotations

import copy
import json
import math
import os
import random
import threading
import time
from collections.abc import Callable
from operator import mul
from pathlib import Path
from typing import Any

from battle.effects import has_blocker
from battle.engine import (
    inst_power,
    legal_actions,
    printed_cost,
    printed_counter,
    printed_power,
)
from battle.state import MatchState

CatalogFn = Callable[[str], dict[str, Any]]

# Tunables (env overrides are for offline self-play experiments only).
_TOP_K = int(os.getenv("OPCG_AI_SEARCH_K", "4"))
_SAMPLES = int(os.getenv("OPCG_AI_SEARCH_N", "2"))
_HORIZON = int(os.getenv("OPCG_AI_SEARCH_H", "1"))
_BUDGET_SEC = float(os.getenv("OPCG_AI_SEARCH_BUDGET", "0.8"))
_MAX_ROLLOUT_STEPS = 160
# Heuristic choice keeps a small edge: switch only for a clearly better line.
_KEEP_MARGIN = float(os.getenv("OPCG_AI_SEARCH_MARGIN", "0.01"))
_ENABLED = os.getenv("OPCG_AI_SEARCH", "1") != "0"
# Also look ahead on Block / Counter decisions (rolls out to the start of the AI's next turn).
_DEFENSE = True
# Also look ahead on effect prompts: targets, searched cards, optional effects.
_CHOICES = True

# Per thread: rooms run their AI steps in worker threads (asyncio.to_thread).
_local = threading.local()
_NEVER = {"concede", "remove_don", "undo_search_order"}
_MIN_SCORE = -60.0
_SCORE_WINDOW = float(os.getenv("OPCG_AI_SEARCH_WINDOW", "120"))
# A turn has ~10-30 decisions; this only stops a pathological loop.
_MAX_SEARCHES_PER_TURN = 40
_turn_searches: dict[tuple, int] = {}

# Win predictor, fitted on self-play over the site, eval and tournament-winning decks (see ``_score``).
_VALUE: dict[str, Any] = json.loads(Path(__file__).with_name(os.getenv("OPCG_AI_VALUE", "ai_value.json")).read_text(encoding="utf-8"))


def searching() -> bool:
    return bool(getattr(_local, "active", False))


def _fight(state: MatchState, seat: int, catalog: CatalogFn) -> dict[str, float]:
    """What strong players count: attackers that reach the other Leader, big bodies, rested bodies open to attack."""
    me = state.player(seat)
    try:
        foe_lead = inst_power(state, 1 - seat, "leader", catalog)
        foe_best = max(
            [inst_power(state, 1 - seat, "leader", catalog), *(inst_power(state, 1 - seat, c.iid, catalog) for c in state.player(1 - seat).characters)]
        )
        powers = [(c, inst_power(state, seat, c.iid, catalog)) for c in me.characters]
        lead = inst_power(state, seat, "leader", catalog)
    except Exception:  # noqa: BLE001 — a feature must never break a move
        return {"reach": 0.0, "big": 0.0, "open": 0.0}
    return {
        "reach": float((lead >= foe_lead) + sum(1 for _, p in powers if p >= foe_lead)),
        "big": float(sum(1 for _, p in powers if p >= 7000)),
        "open": sum(printed_cost(catalog(c.card_id) or {}) for c, p in powers if c.rested and p <= foe_best) / 5.0,
    }


def features(state: MatchState, seat: int, catalog: CatalogFn) -> dict[str, float]:
    """What ``seat`` may know: both boards, its own hand, only the size of the other hand."""
    me = state.player(seat)
    op = state.player(1 - seat)

    def board(p, owner):
        pw = cs = bl = rn = rc = 0.0
        for ch in p.characters:
            info = catalog(ch.card_id) or {}
            pw += printed_power(info) / 1000.0
            cost = printed_cost(info)
            cs += cost
            if ch.rested:
                rn += 1
                rc += cost
            try:
                if has_blocker(info, ch, state=state, owner_seat=owner, catalog=catalog):
                    bl += 1
            except Exception:  # noqa: BLE001, S110 — a feature must never break a move
                pass
        return len(p.characters), pw, cs, bl, rn, rc

    nm, pm, cm, bm, rnm, rcm = board(me, seat)
    no, po, co, bo, rno, rco = board(op, 1 - seat)
    lm, lo = me.life_count, op.life_count
    fm, fo = _fight(state, seat, catalog), _fight(state, 1 - seat, catalog)
    # Who runs out first if both sides just attack: bodies that reach the Leader against Life + Blockers.
    race_me = fm["reach"] - lo - bo
    race_opp = fo["reach"] - lm - bm
    return {
        "reach_me": fm["reach"],
        "reach_opp": fo["reach"],
        "race_me": max(-6.0, min(3.0, race_me)),
        "race_opp": max(-6.0, min(3.0, race_opp)),
        "lethal_me": float(race_me >= 1),
        "lethal_opp": float(race_opp >= 1),
        "big_me": fm["big"],
        "big_opp": fo["big"],
        "open_me": fm["open"],
        "open_opp": fo["open"],
        "ctr_hand_me": sum(1.0 for c in me.hand if printed_counter(catalog(c) or {}) >= 2000),
        "event_don_me": float(min(me.don_active, 4)) if state.turn_seat != seat else 0.0,
        "event_don_opp": float(min(op.don_active, 4)) if state.turn_seat == seat else 0.0,
        "trash_me": len(me.trash) / 10.0,
        "trash_opp": len(op.trash) / 10.0,
        "deck_me": len(me.deck) / 10.0,
        "deck_opp": len(op.deck) / 10.0,
        "turn_no": min(20.0, state.turn_number) / 10.0,
        "bias": 1.0,
        "my_turn": 1.0 if state.turn_seat == seat else 0.0,
        "life_me": lm,
        "life_opp": lo,
        "life_me_le1": float(lm <= 1),
        "life_opp_le1": float(lo <= 1),
        "life_me_le2": float(lm <= 2),
        "life_opp_le2": float(lo <= 2),
        "life_opp_0": float(lo == 0),
        "life_me_0": float(lm == 0),
        "hand_me": len(me.hand),
        "hand_opp": len(op.hand),
        "chars_me": nm,
        "chars_opp": no,
        "pow_me": pm,
        "pow_opp": po,
        "cost_me": cm,
        "cost_opp": co,
        "blk_me": bm,
        "blk_opp": bo,
        "don_me": me.don_total,
        "don_opp": op.don_total,
        "ctr_me": sum(printed_counter(catalog(c) or {}) for c in me.hand) / 1000.0,
        "deck_me_low": float(len(me.deck) <= 5),
        "deck_opp_low": float(len(op.deck) <= 5),
        "lead_pow_me": printed_power(catalog(me.leader_card_id) or {}) / 1000.0,
        "lead_pow_opp": printed_power(catalog(op.leader_card_id) or {}) / 1000.0,
        "rest_n_me": rnm,
        "rest_cost_me": rcm,
        "rest_n_opp": rno,
        "rest_cost_opp": rco,
        "don_att_me": me.leader_don + sum(c.don_attached for c in me.characters),
        "don_att_opp": op.leader_don + sum(c.don_attached for c in op.characters),
        "life_x_hand_me": lm * len(me.hand) / 10.0,
        "life_x_hand_opp": lo * len(op.hand) / 10.0,
    }


def _score(f: dict[str, float]) -> float:
    """Win predictor (log-odds): a small neural net on top of a linear part, fitted offline (``ai_value.json``)."""
    m = _VALUE
    x = [f.get(name, 0.0) for name in m["names"]]
    z = m["c"] + sum(map(mul, m["lin"], x))
    for row, b, v in zip(m["W"], m["b"], m["v"], strict=True):
        z += v * math.tanh(b + sum(map(mul, row, x)))
    return z


def evaluate(state: MatchState, seat: int, catalog: CatalogFn) -> float:
    """Estimated chance that ``seat`` wins from here (0..1)."""
    if state.status != "playing":
        if state.winner_seat == seat:
            return 1.0
        if state.winner_seat is None:
            return 0.5
        return 0.0
    z = _score(features(state, seat, catalog))
    z = max(-30.0, min(30.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def _clone(state: MatchState) -> MatchState:
    log = state.log
    state.log = []
    try:
        return copy.deepcopy(state)
    finally:
        state.log = log


def _determinize(state: MatchState, seat: int, rng: random.Random) -> None:
    """Re-deal what ``seat`` cannot see: foe hand+deck+face-down Life, own deck+face-down Life."""
    me = state.player(seat)
    op = state.player(1 - seat)

    def hidden_life_slots(p) -> list[int]:
        face = list(p.life_face or [])
        return [i for i in range(len(p.life)) if not (i < len(face) and face[i])]

    op_slots = hidden_life_slots(op)
    pool = list(op.hand) + list(op.deck) + [op.life[i] for i in op_slots]
    rng.shuffle(pool)
    n_hand = len(op.hand)
    op.hand = pool[:n_hand]
    rest = pool[n_hand:]
    for i in op_slots:
        op.life[i] = rest.pop()
    op.deck = rest

    my_slots = hidden_life_slots(me)
    pool = list(me.deck) + [me.life[i] for i in my_slots]
    rng.shuffle(pool)
    for i in my_slots:
        me.life[i] = pool.pop()
    me.deck = pool


def _quiet_main(state: MatchState) -> bool:
    return (
        state.status == "playing"
        and state.phase == "main"
        and state.attack is None
        and not state.pending_choice
        and not state.pending_search
        and not state.pending_effect
        and state.pending_trigger is None
        and getattr(state, "pending_replace", None) is None
    )


def _defending(state: MatchState, seat: int) -> bool:
    """Block / Counter step of the opponent's attack, nothing else pending."""
    return (
        _DEFENSE
        and state.status == "playing"
        and state.phase in {"block", "counter"}
        and state.attack is not None
        and int(state.attack.attacker_seat) != seat
        and not state.pending_choice
        and not state.pending_search
        and not state.pending_effect
        and state.pending_trigger is None
        and getattr(state, "pending_replace", None) is None
    )


def _choosing(state: MatchState, seat: int) -> bool:
    """A target / search / optional-effect prompt that ``seat`` answers."""
    if not _CHOICES or state.status != "playing":
        return False
    for pending in (state.pending_choice, state.pending_search, state.pending_effect):
        if pending is not None:
            return int(getattr(pending, "seat", -1)) == seat
    return False


def _rollout(state: MatchState, seat: int, catalog: CatalogFn, horizon: int) -> None:
    from battle.ai import step_ai_once

    for p in state.players:
        p.is_ai = True
    start_turn = state.turn_number
    steps = 0
    idle = 0
    while state.status == "playing" and steps < _MAX_ROLLOUT_STEPS:
        if state.turn_number != start_turn and _quiet_main(state):
            if horizon <= 1:
                return
            if state.turn_seat == seat:
                return
        advanced = step_ai_once(state, catalog, ask_llm=None)
        steps += 1
        idle = 0 if advanced else idle + 1
        if idle >= 3:
            return


def _key(action: dict[str, Any]) -> tuple:
    return tuple(sorted((k, str(v)) for k, v in action.items()))


def search_main_action(
    state: MatchState,
    seat: int,
    catalog: CatalogFn,
    ranked: list[tuple[float, dict[str, Any]]],
) -> dict[str, Any] | None:
    """Best of the heuristic's top actions by look-ahead; None to keep the heuristic pick."""
    if not _ENABLED or searching() or not ranked:
        return None
    if not (
        (_quiet_main(state) and state.turn_seat == seat)
        or _defending(state, seat)
        or _choosing(state, seat)
    ):
        return None
    turn_key = (state.room_code, state.turn_number, seat)
    used = _turn_searches.get(turn_key, 0)
    if used >= _MAX_SEARCHES_PER_TURN:
        return None
    if len(_turn_searches) > 2000:
        _turn_searches.clear()
    _turn_searches[turn_key] = used + 1
    top = ranked[0][0]
    cands: list[dict[str, Any]] = []
    seen = set()
    for score, a in ranked:
        kind = a.get("type")
        if kind in _NEVER:
            continue
        # The heuristic marks hopeless moves very low (declined Activate: Main is -400):
        # those are its loop guards, so the search must not bring them back.
        if kind != "end_turn" and (score < _MIN_SCORE or score < top - _SCORE_WINDOW):
            continue
        k = _key(a)
        if k in seen:
            continue
        seen.add(k)
        cands.append(a)
        if len(cands) >= _TOP_K:
            break
    if len(cands) <= 1:
        return None
    horizon = _HORIZON
    budget = _BUDGET_SEC
    t0 = time.perf_counter()
    rng = random.Random((state.rng_seed * 31 + state.turn_number * 7 + len(state.log)) & 0x7FFFFFFF)
    seeds = [rng.randrange(1, 2**31 - 1) for _ in range(_SAMPLES)]
    from battle.engine import apply_action

    rounds: list[dict[int, float]] = []
    _local.active = True
    try:
        for si, sd in enumerate(seeds):
            got: dict[int, float] = {}
            complete = True
            for ci, action in enumerate(cands):
                if time.perf_counter() - t0 > budget and (si > 0 or ci > 1):
                    complete = False
                    break
                sim = _clone(state)
                _determinize(sim, seat, random.Random(sd))
                sim.rng_seed = sd
                try:
                    res = apply_action(sim, seat, dict(action), catalog, ask_llm=None)
                    if not res.get("ok"):
                        continue
                    _rollout(sim, seat, catalog, horizon)
                    got[ci] = evaluate(sim, seat, catalog)
                except Exception:  # noqa: BLE001, S112 — a failed simulation just drops that line
                    continue
            # A round cut short by the time budget would favour the candidates
            # tried first; keep it only when nothing else was measured.
            if complete or not rounds:
                rounds.append(got)
            if not complete:
                break
    finally:
        _local.active = False
    if not rounds or 0 not in rounds[0]:
        return None
    usable = [r for r in rounds if 0 in r]
    best_i = 0
    best_v = sum(r[0] for r in usable) / len(usable) + _KEEP_MARGIN
    for ci in range(1, len(cands)):
        if any(ci not in r for r in usable):
            continue
        v = sum(r[ci] for r in usable) / len(usable)
        if v > best_v:
            best_v = v
            best_i = ci
    return cands[best_i]


def legal_main_actions(state: MatchState, seat: int, catalog: CatalogFn) -> list[dict[str, Any]]:
    return [a for a in legal_actions(state, seat, catalog) if a.get("type") != "concede"]
