"""Check the targets the battle engine offers against an independent reading of each script's filters.

    python scripts/battle_target_audit.py [--boards 6] [--seed 1] [-v]

For every distinct scripted effect that selects Characters, random boards are set up (cost and power changed
by effects, rested / active, given DON!!, traits and names that do and do not match) and the options offered are
compared with the filters evaluated here from the rules, not with the engine's own filter code.
"""

from __future__ import annotations

import argparse
import copy
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "battle" / "tests" / "scripts")]

from harness import _CARDS, catalog, ch, match, player

from battle import card_scripts
from battle.card_scripts import needs_script
from battle.effects import apply_ops, live_keywords
from battle.engine import (
    _battle_ko_aura_from_others,
    _static_battle_ko_immune,
    current_base_power,
    detect_keywords,
    effective_character_cost,
    has_continuous_protection,
    inst_power,
)

FILTERS = {
    "cost_lte", "cost_gte", "cost_eq", "base_cost_lte", "base_cost_gte", "base_cost_eq", "power_lte", "power_gte", "power_eq",
    "base_power_lte", "base_power_gte", "base_power_eq", "trait_contains", "trait_all", "trait_any", "name_contains",
    "exclude_name", "exclude_trait", "color", "attr_contains", "attribute", "exclude_self", "require_blocker", "require_trigger",
    "rested_only", "active_only", "don_attached_gte", "require_no_effect", "include_leader",
}
PLAIN = {"op", "count", "optional", "target_kind", "duration", "amount", "keyword", "position", "face", "owner", "as_rested", "chooser"}
# Extra keys an 「all of …」 effect may have and still be checked by ``sweep``.
SWEEP = PLAIN | {"all", "battle_only", "any_source", "require_rested"}
AURA_OPS = {"buff", "buff_all_own", "set_base_power", "grant_cost", "grant_keyword", "cannot_be_ko", "cannot_be_removed"}
SELECTING = {
    "ko", "trash", "return_to_hand", "return_to_bottom", "rest_character", "buff", "reduce_cost", "grant_keyword", "deny_attack",
    "skip_untap", "deny_rest", "negate_effects", "place_on_life", "set_character_active", "rest_opponent_character", "deny_blocker",
    "attach_don", "grant_cost",
}
COLOR = {"red": "紅", "green": "綠", "blue": "藍", "purple": "紫", "black": "黑", "yellow": "黃"}


def walk(node):
    if isinstance(node, dict):
        if "op" in node:
            yield node
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)


def as_int(v):
    return int(str(v or 0).split()[0].replace(",", "") or 0)


def has_trait(info, want):
    traits = [t.lower() for t in info.get("traits_en") or []]
    return any(
        any(w[1:] in t for t in traits) if w.startswith("~") else w in traits
        for w in (x.strip().lower() for x in want.split("|"))
    )


def names_of(info):
    out = {str(info.get("name_en") or "").lower()}
    text = str(info.get("effect_en") or "")
    for part in text.split("treat this card's name as [")[1:]:
        out.add(part.split("]")[0].lower())
    return out


def listed(v):
    return v if isinstance(v, list) else str(v).split("|")


def ok(st, seat, c, op, src):
    info = catalog(c.card_id)
    cost, bcost = effective_character_cost(st, seat, c, catalog), as_int(info.get("cost"))
    pw, bp = inst_power(st, seat, c.iid, catalog), current_base_power(st, seat, c, catalog)
    for key, have in (("cost", cost), ("base_cost", bcost), ("power", pw), ("base_power", bp)):
        for suffix, test in (("lte", have.__le__), ("gte", have.__ge__), ("eq", have.__eq__)):
            if op.get(f"{key}_{suffix}") is not None and not test(int(op[f"{key}_{suffix}"])):
                return False
    if op.get("trait_contains") and not has_trait(info, op["trait_contains"]):
        return False
    if op.get("trait_all") and not all(has_trait(info, t) for t in listed(op["trait_all"])):
        return False
    if op.get("trait_any") and not any(has_trait(info, t) for t in listed(op["trait_any"])):
        return False
    if op.get("exclude_trait") and has_trait(info, op["exclude_trait"]):
        return False
    if op.get("name_contains") and not {n.strip().lower() for n in op["name_contains"].split("|")} & names_of(info):
        return False
    if op.get("exclude_name") and {n.strip().lower() for n in op["exclude_name"].split("|")} & names_of(info):
        return False
    if op.get("color") and COLOR[op["color"].lower()] not in (info.get("colors") or []):
        return False
    attr = op.get("attr_contains") or (op.get("attribute") if op["op"] != "grant_attribute" else None)
    if attr and not {a.strip().lower() for a in attr.split("|")} & {a.lower() for a in info.get("attributes_en") or []}:
        return False
    if op.get("require_trigger") and not any(
        line.startswith("[Trigger]") for line in f"{info.get('trigger_en') or ''}\n{info.get('effect_en') or ''}".splitlines()
    ):
        return False
    if op.get("require_blocker") and "blocker" not in {*c.keywords, *detect_keywords(info)}:
        return False
    if op.get("require_no_effect") and needs_script(info):
        return False
    if op.get("exclude_self") and c.iid == src:
        return False
    if op.get("rested_only") and op["op"] != "deny_attack" and not c.rested or op.get("active_only") and c.rested:
        # deny_attack rested_only is 「休息狀態的領航卡、或角色卡」(PRB02-017): only the Leader has to be rested.
        return False
    if op.get("don_attached_gte") and c.don_attached < op["don_attached_gte"]:
        return False
    tk = op["target_kind"]
    if tk.endswith("_rested") and not c.rested or tk.endswith("_active") and c.rested:
        return False
    return not (op["op"] == "set_character_active" and not c.rested and not op.get("include_active"))


def _snapshot(st) -> dict[str, str]:
    """Everything about each Character that an effect may change (its own fields + the players' marks on it)."""
    out = {}
    for p in st.players:
        for c in p.characters:
            marks = sorted(k for k, v in vars(p).items() if k not in {"characters", "don_active", "don_rested"} and c.iid in repr(v))
            out[c.iid] = repr((sorted((k, repr(v)) for k, v in vars(c).items()), marks))
    return out


AURA = "AURA-001"


def _aura_reading(st, seat, c, op) -> object:
    """What the aura ``op`` can change about Character ``c``."""
    kind = op["op"]
    if kind in {"buff", "buff_all_own"}:
        return inst_power(st, seat, c.iid, catalog)
    if kind == "set_base_power":
        return current_base_power(st, seat, c, catalog)
    if kind == "grant_cost":
        return effective_character_cost(st, seat, c, catalog)
    if kind == "grant_keyword":
        return op["keyword"] in live_keywords(catalog(c.card_id), c, state=st, owner_seat=seat, catalog=catalog)
    if op.get("battle_only"):
        return _static_battle_ko_immune(st, seat, c, catalog) or _battle_ko_aura_from_others(st, seat, c, catalog, "your_turn")
    return has_continuous_protection(st, seat, c.iid, "cannot_be_ko" if kind == "cannot_be_ko" else kind, catalog)


def aura_diff(st, op) -> tuple[set[str], set[str]]:
    """(covered by the text, really changed) for a continuous 「all of …」 effect of the extra Character m9."""
    seats = [1] if "opponent" in str(op.get("target_kind") or "") else [0]
    st.player(0).characters.append(ch("m9", AURA))
    scripts = card_scripts.load_scripts()
    read = []
    for abilities in ([], [{"timing": "your_turn", "ops": [op], "status": "verified"}]):
        scripts[AURA] = {"card_id": AURA, "status": "reviewed", "abilities": abilities}
        card_scripts._entry_cache.pop(AURA, None)
        card_scripts._derived_cache.clear()
        # The Characters a cost or power filter lets in are read without the aura itself.
        read.append({c.iid: _aura_reading(st, s, c, op) for s in (0, 1) for c in st.player(s).characters})
        if not abilities:
            want = {c.iid for s in seats for c in st.player(s).characters if ok(st, s, c, op, "m9")}
    changed = {i for i in read[0] if read[0][i] != read[1][i]}
    if op["op"] == "grant_cost":
        want = {i for i in want if read[1][i] > 0}  # 1-3-6-2: a cost still below 0 counts as 0
    if op["op"] in {"grant_keyword", "set_base_power"} or op["op"].startswith("cannot"):
        # No visible change when the Character already had it.
        want = {i for i in want if read[0][i] is not True and read[0][i] != op.get("amount", "")}
    return want, changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=6)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("-v", action="store_true")
    args = ap.parse_args()
    ops, where, skipped, sweeps, auras = {}, defaultdict(list), defaultdict(int), {}, {}
    for f in sorted((ROOT / "battle" / "card_scripts").glob("*.json")):
        for cid, card in json.loads(f.read_text(encoding="utf-8"))["cards"].items():
            for ab in card.get("abilities") or []:
                if ab["timing"] in {"your_turn", "opponent_turn"} and not ab.get("trigger_on"):
                    for op in ab.get("ops") or []:
                        if (op.get("all") or op["op"] == "buff_all_own") and op["op"] in AURA_OPS and set(op) <= FILTERS | SWEEP:
                            key = "aura " + json.dumps(op, sort_keys=True)
                            auras.setdefault(key, {"target_kind": "own_character", **op})
                            where[key].append(cid)
            for op in walk([a for a in card.get("abilities") or [] if a["timing"] not in {"your_turn", "opponent_turn"} or a.get("trigger_on")]):
                tk = str(op.get("target_kind") or "")
                if op.get("all") and op["op"] in SELECTING | {"cannot_be_ko", "set_base_power"} and "character" in tk and set(op) <= FILTERS | SWEEP:
                    key = json.dumps(op, sort_keys=True)
                    sweeps.setdefault(key, op)
                    where[key].append(cid)
                if op["op"] not in SELECTING or "character" not in tk or op.get("all"):
                    continue
                keep = {k: v for k, v in op.items() if k in FILTERS | PLAIN and k != "count"}
                extra = set(op) - FILTERS - PLAIN - {"as_cost", "from_rested", "from_active"}
                if any(k.startswith(("if_", "same_", "per_", "cost_lte_", "exclude_prior", "prior_", "total_", "tally", "from_owner")) for k in extra):
                    skipped["dynamic"] += 1
                    continue
                if op.get("from_rested"):
                    keep["from_rested"] = True
                key = json.dumps({k: v for k, v in keep.items() if k not in {"amount", "duration", "keyword"}}, sort_keys=True)
                ops.setdefault(key, keep)
                where[key].append(cid)
    rng = random.Random(args.seed)
    # Vanilla-ish pool: Characters whose own text cannot change the board while we look at it.
    pool = [
        cid for cid, c in _CARDS.items()
        if cid.count("-") == 1 and c.get("category") == "Character" and not str(c.get("effect_en") or "").strip().startswith(("If", "[Your", "[Opp", "[DON"))
        and "cannot be" not in str(c.get("effect_en") or "") and "Your " not in str(c.get("effect_en") or "")
    ]
    def board(good):
        def side(tag):
            return [
                ch(f"{tag}{i}", rng.choice(good if rng.random() < 0.6 else pool), rested=rng.random() < 0.5, don_attached=rng.choice([0, 0, 1, 2, 3]),
                   cost_mod=rng.choice([0, 0, -2, 2]), power_mod=rng.choice([0, 0, -2000, 3000]))
                for i in range(4)
            ]

        return match(player(0, "VL:5000", characters=side("m"), don_active=4, don_rested=4, don_given=10),
                     player(1, "VL:5000", characters=side("f"), don_active=4, don_rested=4, don_given=10))

    bad, compared, unprompted = defaultdict(list), 0, defaultdict(list)
    def fitting(op):
        def fits(cid):
            info = catalog(cid)
            return all((
                not op.get("trait_contains") or has_trait(info, op["trait_contains"]),
                not op.get("name_contains") or bool({n.strip().lower() for n in op["name_contains"].split("|")} & names_of(info)),
                not op.get("color") or COLOR[op["color"].lower()] in (info.get("colors") or []),
            ))
        return [c for c in pool if fits(c)] or pool

    for key, op in ops.items():
        good = fitting(op)
        for _ in range(args.boards):
            st = board(good)
            src = "m0"
            tk = op["target_kind"]
            seats = [1] if "opponent" in tk else [0] if tk.startswith("own") else [0, 1]
            want = {c.iid for s in seats for c in st.player(s).characters if ok(st, s, c, op, src)}
            run = {**copy.deepcopy(op), "count": 1, "optional": True, "card_id": "V:1:1000", "source_iid": src}
            apply_ops(st, 0, [run], catalog)
            pc = st.pending_choice
            if pc is None:
                if want:
                    unprompted[key].append(sorted(want))
                continue
            if op["op"].startswith("rest_"):
                # Choosing a card that is already rested changes nothing: offering it or not is the same.
                pc.options = [o for o in pc.options if not any(c.iid == o and c.rested for p in st.players for c in p.characters)]
                want = {i for i in want if not any(c.iid == i and c.rested for p in st.players for c in p.characters)}
            got = {o for o in pc.options if o[0] in "mf" and o[1:].isdigit()}
            compared += 1
            if got != want:
                desc = {c.iid: (c.card_id, c.rested, c.cost_mod, c.power_mod, c.don_attached) for p in st.players for c in p.characters}
                bad[key].append((sorted(want - got), sorted(got - want), {i: desc[i] for i in got ^ want}))
    # 「All of …」: whatever changed after the effect must be exactly the Characters the text covers.
    for key, op in sweeps.items():
        good = fitting(op)
        for _ in range(args.boards):
            st = board(good)
            seats = [1] if "opponent" in op["target_kind"] else [0] if op["target_kind"].startswith("own") else [0, 1]
            want = {c.iid for s in seats for c in st.player(s).characters
                    if ok(st, s, c, {**op, "include_active": True}, "m0") and not (op.get("require_rested") and not c.rested)}
            before = _snapshot(st)
            desc = {c.iid: (c.card_id, c.rested, c.cost_mod, c.power_mod, c.don_attached) for p in st.players for c in p.characters}
            apply_ops(st, 0, [{**copy.deepcopy(op), "card_id": "V:1:1000", "source_iid": "m0"}], catalog)
            after = _snapshot(st)
            if st.pending_choice or st.pending_replace or st.pending_effect or st.leave_group:
                continue  # a replacement effect is being offered
            changed = {i for i in before if before[i] != after.get(i)}
            if op["op"] in {"rest_character", "set_character_active"}:
                want = {i for i in want if desc[i][1] == (op["op"] == "set_character_active")}
            compared += 1
            if changed != want:
                bad[key].append((sorted(want - changed), sorted(changed - want), {i: desc[i] for i in changed ^ want}))
    for key, op in auras.items():
        good = fitting(op)
        for _ in range(args.boards):
            st = board(good)
            desc = {c.iid: (c.card_id, c.rested, c.cost_mod, c.power_mod, c.don_attached) for p in st.players for c in p.characters}
            want, changed = aura_diff(st, op)
            compared += 1
            if changed != want:
                bad[key].append((sorted(want - changed), sorted(changed - want), {i: desc.get(i) for i in changed ^ want}))
    print(f"{len(ops)} distinct effects + {len(auras)} continuous + {len(sweeps)} 「all」 effects, {compared} boards compared, skipped {dict(skipped)}")
    for key, rows in unprompted.items():
        if len(rows) > args.boards // 2:
            print("NO PROMPT", where[key][:4], key, rows[0])
    for key, rows in bad.items():
        print("MISMATCH", where[key][:4], key, "missing", rows[0][0], "extra", rows[0][1], rows[0][2] if args.v else "")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
