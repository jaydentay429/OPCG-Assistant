"""Build battle/card_scripts/<SET>.json from a hand-written source in battle/card_scripts/src/.

    python scripts/build_card_scripts.py op17        # writes battle/card_scripts/OP17.json

The JSON is what the engine loads; the source is only the readable way to write it.
Each card gets the fingerprint of its current official text, so a text change fails the tests.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from battle import card_scripts as cs

_INCLUDING = re.compile(r'types? includ(?:ing|es) "([^"]+)"', re.IGNORECASE)


def _mark_including(node, names: set[str]):
    """「type including "X"」 is a substring match: prefix those trait values with ``~``."""
    if isinstance(node, list):
        return [_mark_including(x, names) for x in node]
    if not isinstance(node, dict):
        return node
    out = {}
    for k, v in node.items():
        if "trait" in k and isinstance(v, str):
            v = "|".join(("~" + p) if p.strip().lower() in names else p for p in v.split("|"))
        elif "trait" in k and isinstance(v, list):
            v = [("~" + p) if isinstance(p, str) and p.strip().lower() in names else p for p in v]
        else:
            v = _mark_including(v, names)
        out[k] = v
    return out


def main(name: str) -> None:
    src = ROOT / "battle" / "card_scripts" / "src" / f"{name.lower()}.py"
    cards = json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))
    spec = importlib.util.spec_from_file_location(f"card_src_{name}", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {
        "set": mod.SET,
        "source": "Official card text (en.onepiece-cardgame.com card list). Each reviewed card has a runtime test in battle/tests/scripts/.",
        "cards": {},
    }
    for cid, entry in sorted(mod.CARDS.items()):
        if cid not in cards:
            # Only a parallel print is in the card data (P-081).
            cards[cid] = next(c for k, c in sorted(cards.items()) if cs.base_card_id(k) == cid)
        row = {"fingerprint": cs.fingerprint(cards[cid]), "status": entry.get("status", "reviewed")}
        for key in ("keywords", "also_named", "abilities", "max_copies", "notes", "deck_ban_cost_gte", "deck_only_trait"):
            if entry.get(key):
                row[key] = entry[key]
        names = {m.lower() for m in _INCLUDING.findall(str(cards[cid].get("effect_en") or ""))}
        if names and row.get("abilities"):
            row["abilities"] = _mark_including(row["abilities"], names)
        for ability in row.get("abilities", []):
            ability.setdefault("status", "verified")
        out["cards"][cid] = row
    dest = ROOT / "battle" / "card_scripts" / f"{name.upper()}.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{dest.name}: {len(out['cards'])} cards")


if __name__ == "__main__":
    main(sys.argv[1])
