#!/usr/bin/env python3
"""AI vs AI arena for tuning the battle AI by self-play (no API, no GPU).

Two AI versions play the same deals with seats swapped, over the AI sample decks
(``meta/ai_decks.json``), the eval pool (``meta/ai_eval_pool.json``) and recent
tournament decks (``meta/ai_win_decks.json``).

    # freeze the current AI as "v5" (copies battle/ai.py + battle/ai_search.py)
    python scripts/ai_arena.py snapshot v5
    # ... change the AI ...
    python scripts/ai_arena.py --a cand --b v5 --limit 160 --out runs/r1.jsonl
    python scripts/ai_arena.py summ runs/r1.jsonl cand v5

``cand`` is the working tree. Results are appended as JSONL, so an interrupted
run resumes. Every finished game also appends win-predictor features to
``<out>.feats`` (one row per seat per turn) for refitting ``battle/ai_value.json``.
"""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import random
import shutil
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".ai_snapshots"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(WORK))

_CARDS = None


def _cards():
    global _CARDS
    if _CARDS is None:
        _CARDS = json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))
    return _CARDS


@cache
def _cat_cached(cid: str):
    row = _cards().get(cid)
    if not isinstance(row, dict):
        return {}
    out = dict(row)
    out.setdefault("card_id", cid)
    out["id"] = cid
    if not out.get("card_type_en"):
        out["card_type_en"] = out.get("card_type") or out.get("category")
    if not out.get("colors_en"):
        out["colors_en"] = out.get("colors") or []
    return out


def catalog(cid):
    return _cat_cached(str(cid))


_POL = {}


def load_policy(name: str):
    if name in _POL:
        return _POL[name]
    if name == "cand":
        mod = importlib.import_module("battle.ai")
    else:
        path = WORK / f"ai_{name}.py"
        spec = importlib.util.spec_from_file_location(f"ai_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[f"ai_{name}"] = mod
        spec.loader.exec_module(mod)
    _POL[name] = mod
    return mod


def load_decks(which: str):
    decks = []
    if which in ("site", "all"):
        d = json.loads((ROOT / "meta" / "ai_decks.json").read_text(encoding="utf-8"))
        for r in d.get("decks", d):
            decks.append({"id": r["id"], "name": r.get("name"), "leader_card_id": r["leader_card_id"], "cards": r["cards"]})
    if which in ("pool", "all"):
        d = json.loads((ROOT / "meta" / "ai_eval_pool.json").read_text(encoding="utf-8"))
        for r in d.get("decks", d):
            decks.append({"id": r.get("id") or r["leader_card_id"], "name": r.get("name"), "leader_card_id": r["leader_card_id"], "cards": r["cards"]})
    if which in ("win", "all"):
        d = json.loads((ROOT / "meta" / "ai_win_decks.json").read_text(encoding="utf-8"))
        for r in d["decks"]:
            decks.append({"id": r["id"], "name": r.get("name"), "leader_card_id": r["leader_card_id"], "cards": r["cards"]})
    return list({d["id"]: d for d in decks}.values())


def valid_decks(decks):
    from battle import card_scripts
    from battle.engine import validate_battle_deck

    card_scripts.set_catalog(catalog)
    out = []
    for d in decks:
        err = validate_battle_deck(d["leader_card_id"], dict(d["cards"]), catalog)
        if err:
            print("skip deck", d["id"], d["name"], err[:120], file=sys.stderr)
        else:
            out.append(d)
    return out


def _spec(deck, seat):
    return {
        "user_id": f"ai{seat}",
        "username": f"AI{seat}",
        "is_ai": True,
        "leader_card_id": deck["leader_card_id"],
        "cards": dict(deck["cards"]),
    }


MAX_STEPS = 3000


def play(job):
    seed, pol0, pol1, d0, d1 = job
    from battle import card_scripts
    from battle.engine import start_match

    card_scripts.set_catalog(catalog)
    mods = [load_policy(pol0), load_policy(pol1)]
    base = load_policy("cand")
    rng = random.Random(seed)
    random.seed(seed)
    t0 = time.perf_counter()
    think = [0.0, 0.0]
    nact = [0, 0]
    steps = 0
    idle = 0
    err = None
    feats_rows = []
    try:
        state = start_match(f"arena-{seed}", _spec(d0, 0), _spec(d1, 1), catalog, rng=rng)
        from battle import ai_search as _fs
        last_turn = None
        while state.status == "playing" and steps < MAX_STEPS:
            if (state.phase == "main" and state.attack is None and not state.pending_choice
                    and not state.pending_search and not state.pending_effect
                    and state.turn_number != last_turn):
                last_turn = state.turn_number
                for s_ in (0, 1):
                    feats_rows.append((s_, _fs.features(state, s_, catalog)))
            seat = base._acting_seat(state)
            mod = mods[seat] if seat is not None else base
            t1 = time.perf_counter()
            adv = mod.step_ai_once(state, catalog, ask_llm=None)
            dt = time.perf_counter() - t1
            if seat is not None:
                think[seat] += dt
                nact[seat] += 1
            steps += 1
            if not adv:
                idle += 1
                if idle >= 3:
                    break
            else:
                idle = 0
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc} | {traceback.format_exc(limit=3)[-300:]}"
        state = None
    return {
        "seed": seed,
        "pol": [pol0, pol1],
        "deck": [d0["id"], d1["id"]],
        "winner": None if state is None else state.winner_seat,
        "status": None if state is None else state.status,
        "turns": None if state is None else state.turn_number,
        "steps": steps,
        "err": err,
        "sec": round(time.perf_counter() - t0, 2),
        "think": [round(x, 3) for x in think],
        "nact": nact,
        "feats": [[s_, f, 1 if (state is not None and state.winner_seat == s_) else 0] for s_, f in feats_rows]
        if state is not None and state.winner_seat in (0, 1) else [],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="cand")
    ap.add_argument("--b", default="base")
    ap.add_argument("--decks", default="site")
    ap.add_argument("--games", type=int, default=1, help="games per ordered deck pair per seat order")
    ap.add_argument("--mirror-only", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    decks = valid_decks(load_decks(args.decks))
    print(f"decks: {len(decks)}", file=sys.stderr)
    jobs = []
    s = args.seed * 100000
    for i, da in enumerate(decks):
        for j, db in enumerate(decks):
            if args.mirror_only and i != j:
                continue
            for g in range(args.games):
                s += 1
                # same seed, swap which policy holds which seat -> paired comparison
                jobs.append((s, args.a, args.b, da, db))
                jobs.append((s, args.b, args.a, da, db))
    if args.limit:
        random.Random(args.seed).shuffle(jobs)
        jobs = jobs[: args.limit]
    out = Path(args.out)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["seed"], tuple(r["pol"]), tuple(r["deck"])))
    jobs = [j for j in jobs if (j[0], (j[1], j[2]), (j[3]["id"], j[4]["id"])) not in done]
    print(f"jobs: {len(jobs)}", file=sys.stderr)
    with ProcessPoolExecutor(max_workers=args.workers) as ex, out.open("a") as fh:
        futs = [ex.submit(play, j) for j in jobs]
        for n, f in enumerate(as_completed(futs), 1):
            r = f.result()
            fe = r.pop("feats", [])
            if fe:
                with open(str(out) + ".feats", "a") as ff:
                    ff.writelines(json.dumps(row) + "\n" for row in fe)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            if n % 20 == 0:
                print(f"{n}/{len(jobs)}", file=sys.stderr)
    summarize(out, args.a, args.b)


def summarize(out, a, b):
    rows = [json.loads(x) for x in Path(out).read_text().splitlines()]
    w = {a: 0, b: 0}
    draws = errs = 0
    th = {a: [0.0, 0], b: [0.0, 0]}
    per = {}
    for r in rows:
        p0, p1 = r["pol"]
        if {p0, p1} != {a, b}:
            continue
        for seat, p in enumerate((p0, p1)):
            th[p][0] += r["think"][seat]
            th[p][1] += r["nact"][seat]
        if r["err"]:
            errs += 1
            continue
        if r["winner"] not in (0, 1):
            draws += 1
            continue
        wp = r["pol"][r["winner"]]
        w[wp] += 1
        dk = r["deck"][r["pol"].index(a)]
        per.setdefault(dk, [0, 0])
        per[dk][1] += 1
        if wp == a:
            per[dk][0] += 1
    n = w[a] + w[b]
    print(f"{a} wins {w[a]} / {n} = {w[a]/max(1,n):.3f}  ({b} {w[b]})  draws/stuck {draws} errors {errs}")
    for p in (a, b):
        print(f"  {p} avg think ms/action: {1000*th[p][0]/max(1,th[p][1]):.1f}")
    for dk, (x, y) in sorted(per.items()):
        print(f"  {a} as {dk}: {x}/{y}")


def snapshot(name: str) -> None:
    """Freeze battle/ai.py, battle/ai_search.py and its fitted weights as policy ``name``."""
    WORK.mkdir(exist_ok=True)
    ai_src = (ROOT / "battle" / "ai.py").read_text(encoding="utf-8")
    search_src = (ROOT / "battle" / "ai_search.py").read_text(encoding="utf-8")
    ai_src = ai_src.replace("from battle import ai_search", f"import ai_search_{name} as ai_search")
    search_src = search_src.replace("from battle.ai import step_ai_once", f"from ai_{name} import step_ai_once")
    search_src = search_src.replace('"ai_value.json"', f'"ai_value_{name}.json"')
    shutil.copy(ROOT / "battle" / "ai_value.json", WORK / f"ai_value_{name}.json")
    (WORK / f"ai_{name}.py").write_text(ai_src, encoding="utf-8")
    (WORK / f"ai_search_{name}.py").write_text(search_src, encoding="utf-8")
    print(f"saved {WORK}/ai_{name}.py")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "snapshot":
        snapshot(sys.argv[2])
    elif len(sys.argv) > 1 and sys.argv[1] == "summ":
        summarize(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        main()
