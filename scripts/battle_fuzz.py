#!/usr/bin/env python3
"""Random self-play over the reviewed card scripts, to catch hangs, crashes and lost cards.

Every game uses two random legal decks and random legal actions; after every action the state is
checked (nothing left waiting without a prompt, no card or DON!! gained or lost).

    python scripts/battle_fuzz.py --games 400            # seeds 1..400
    python scripts/battle_fuzz.py --seed 37 --games 1 -v # replay one seed
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

MAX_ACTIONS = 4000


@cache
def _cards() -> dict:
    return json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))


@cache
def _info(cid: str) -> dict:
    row = _cards().get(cid)
    if not isinstance(row, dict):
        return {}
    out = {**row, "card_id": cid, "id": cid}
    out["card_type_en"] = out.get("card_type_en") or out.get("card_type") or out.get("category")
    out["colors_en"] = out.get("colors_en") or out.get("colors") or []
    return out


def catalog(cid: str) -> dict:
    return _info(str(cid))


@cache
def _pool() -> tuple[list[str], dict[str, list[str]]]:
    """(leader ids, colour -> main deck ids) of the cards a battle accepts."""
    from battle import card_scripts

    card_scripts.set_catalog(catalog)
    leaders, by_color = [], collections.defaultdict(list)
    for cid, row in _cards().items():
        if not isinstance(row, dict) or card_scripts.block_reason(cid):
            continue
        info = catalog(cid)
        if str(info["card_type_en"]).lower() == "leader":
            leaders.append(cid)
        elif str(info["card_type_en"]).lower() in {"character", "event", "stage"}:
            for color in info["colors_en"]:
                by_color[color].append(cid)
    return leaders, by_color


def random_deck(rng: random.Random) -> dict:
    from battle.engine import validate_battle_deck

    leaders, by_color = _pool()
    while True:
        leader = rng.choice(leaders)
        pool = sorted({cid for color in catalog(leader)["colors_en"] for cid in by_color[color]})
        traits = set(catalog(leader).get("traits_en") or [])
        # Half of the cards share a type with the Leader, so conditions are met more often.
        kin = [cid for cid in pool if traits & set(catalog(cid).get("traits_en") or [])]
        for _ in range(20):
            cards: dict[str, int] = {}
            while sum(cards.values()) < 50:
                cid = rng.choice(kin if kin and rng.random() < 0.5 else pool)
                if cid not in cards:
                    cards[cid] = min(4, 50 - sum(cards.values()))
            if not validate_battle_deck(leader, cards, catalog):
                return {"leader_card_id": leader, "cards": cards}


def problems(state, sizes: list[int]) -> list[str]:
    from battle.engine import _pending_interactive

    out = []
    if state.status == "playing" and not _pending_interactive(state):
        out += [k for k in ("trigger_queue", "effect_stack", "leave_group", "damage_flow", "battle_finish", "turn_start_steps") if getattr(state, k)]
    if state.trigger_hold or state.resolving_depth or state.in_action:
        out.append(f"hold={state.trigger_hold} depth={state.resolving_depth} action={state.in_action}")
    cards = 0
    for p in state.players:
        cards += len(p.hand) + len(p.deck) + len(p.trash) + len(p.life) + len(p.characters) + len(p.stages)
        attached = p.leader_don + sum(c.don_attached for c in p.characters)
        if min(p.don_active, p.don_rested, attached) < 0 or p.don_active + p.don_rested + attached != p.don_given:
            out.append(f"DON!! seat {p.seat}: {p.don_active}+{p.don_rested}+{attached} != {p.don_given}")
        if p.don_given > (p.don_deck_size or 10):
            out.append(f"DON!! seat {p.seat}: {p.don_given} on the field")
        if len(p.characters) > 5 or len(p.stages) > 1:
            out.append(f"seat {p.seat}: {len(p.characters)} characters, {len(p.stages)} stages")
        if len(p.life_face) > len(p.life):
            out.append(f"seat {p.seat}: life_face {len(p.life_face)} > life {len(p.life)}")
    cards += bool(state.pending_trigger)
    flow = state.damage_flow
    while flow:
        cards += bool(flow["park"])
        flow = flow["outer"]
    if state.pending_search:
        cards += len(state.pending_search.revealed) + len(state.pending_search.bottom_order or [])
    if state.status == "playing" and cards != sum(sizes):
        out.append(f"cards: {cards} != {sum(sizes)}")
    return out


def _asked(state) -> tuple | None:
    """What a prompt asks, to notice one that comes back after it was declined (an AI would loop forever)."""
    p = state.pending_choice
    if p is None:
        return None
    return p.card_id, p.seat, p.source_iid, p.target_kind, tuple(p.options), json.dumps(p.remaining_ops, default=str)


def play(seed: int, verbose: bool = False) -> dict:
    from battle import card_scripts
    from battle.ai import _acting_seat
    from battle.engine import apply_action, legal_actions, start_match

    card_scripts.set_catalog(catalog)
    rng = random.Random(seed)
    random.seed(seed)
    decks = [random_deck(rng), random_deck(rng)]
    trail: collections.deque = collections.deque(maxlen=12)
    n, repeats, state = 0, 0, None
    try:
        state = start_match(
            f"fuzz-{seed}", *({"user_id": f"u{i}", "username": f"P{i}", "is_ai": True, **d} for i, d in enumerate(decks)), catalog, rng=rng
        )
        sizes = [50, 50]
        while state.status == "playing" and n < MAX_ACTIONS:
            seat = _acting_seat(state)
            legal = [] if seat is None else [
                a for a in legal_actions(state, seat, catalog) if a["type"] not in {"concede", "remove_don", "undo_search_order"}
            ]
            if not legal:
                return {"seed": seed, "err": f"nobody can act: phase={state.phase} seat={seat}", "trail": list(trail)}
            # Ending the turn is one action among many: keep turns long enough to use cards.
            go_on = [a for a in legal if a["type"] != "end_turn"]
            action = rng.choice(go_on if go_on and rng.random() < 0.93 else legal)
            source = state.pending_choice or state.pending_effect or state.pending_search or state.pending_trigger
            hand = state.player(seat).hand
            card = hand[action["hand_index"]] if "hand_index" in action else getattr(source, "card_id", "")
            trail.append(f"{seat} {card} {json.dumps(action, ensure_ascii=False)} {getattr(source, 'summary', '')}")
            if verbose:
                print(n, state.turn_number, state.phase, trail[-1])
            before = _asked(state)
            result = apply_action(state, seat, action, catalog)
            n += 1
            # The same trigger can wait twice (OP02-002 given 2 DON!!), so a few repeats are fine.
            repeats = repeats + 1 if action["type"].startswith("skip") and before and before == _asked(state) else 0
            if repeats >= 4:
                return {"seed": seed, "err": f"declining asks the same thing again: {before[0]}", "trail": list(trail)}
            if not result.get("ok"):
                return {"seed": seed, "err": f"legal action refused: {result.get('error')}", "trail": list(trail)}
            bad = problems(state, sizes)
            if bad:
                return {"seed": seed, "err": "; ".join(bad), "trail": list(trail)}
    except Exception as exc:  # noqa: BLE001 - every crash is a finding
        return {"seed": seed, "err": f"{type(exc).__name__}: {exc}", "trail": [*trail, traceback.format_exc()[-900:]]}
    return {"seed": seed, "err": "" if state.status != "playing" else "no end after many actions", "n": n, "turns": state.turn_number,
            "trail": list(trail)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()
    seeds = range(args.seed, args.seed + args.games)
    if args.games == 1:
        results = [play(args.seed, args.verbose)]
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            results = list(ex.map(play, seeds, chunksize=4))
    bad = [r for r in results if r["err"]]
    kinds = collections.Counter(r["err"][:110] for r in bad)
    for kind, count in kinds.most_common(25):
        first = next(r for r in bad if r["err"][:110] == kind)
        print(f"\n[{count}x] {first['err']}  (seed {first['seed']})")
        for line in first["trail"][-5:]:
            print("   ", line[:900])
    done = [r for r in results if not r["err"]]
    print(f"\n{len(results)} games, {len(bad)} with problems, {sum(r['n'] for r in done)} actions, "
          f"{sum(r['turns'] for r in done) / max(1, len(done)):.1f} turns on average")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
