"""Helper for writing battle card scripts (battle/card_scripts/*.json).

  python scripts/card_script_tool.py status OP-18      # which cards are ready / missing / stale
  python scripts/card_script_tool.py draft OP18-039    # official text, fingerprint, legacy guess as a starting point
  python scripts/card_script_tool.py order             # sets from newest to oldest with script coverage

The legacy guess is only a starting point: check every op against the official
text and add a runtime test before setting "status": "reviewed".
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from battle import card_scripts  # noqa: E402

CARDS = json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))


def _is_variant(cid: str) -> bool:
    return card_scripts.base_card_id(cid) != cid


def _set_cards(pack: str) -> list[str]:
    want = pack.upper().replace("-", "")
    out = []
    for cid, row in CARDS.items():
        if _is_variant(cid):
            continue
        if cid.upper().replace("-", "").startswith(want) or str(row.get("pack_id") or "").upper() == pack.upper():
            out.append(cid)
    return sorted(set(out))


def status(pack: str) -> None:
    card_scripts.load_scripts(force=True)
    counts: Counter[str] = Counter()
    rows = []
    for cid in _set_cards(pack):
        reason = card_scripts.block_reason(cid, CARDS[cid]) or ("vanilla" if not card_scripts.needs_script(CARDS[cid]) else "ready")
        counts[reason] += 1
        rows.append((cid, reason))
    for cid, reason in rows:
        if reason not in {"ready", "vanilla"}:
            print(f"{cid}\t{reason}")
    print(dict(counts))


def draft(cid: str) -> None:
    info = CARDS.get(cid) or {}
    print(f"{cid}  {info.get('name_en') or info.get('name')}  type={info.get('card_type_en') or info.get('card_type')}  cost={info.get('cost')}  power={info.get('power')}")
    print("EN:", info.get("effect_en"))
    print("ZH:", info.get("effect"))
    print("fingerprint:", card_scripts.fingerprint(info))
    ovr = json.loads((ROOT / "index" / "card_effect_overrides.json").read_text(encoding="utf-8")).get("cards", {})
    legacy = ovr.get(cid)
    print("legacy guess (NOT reviewed):", json.dumps((legacy or {}).get("abilities"), ensure_ascii=False, indent=1))


def order() -> None:
    card_scripts.load_scripts(force=True)
    by_set: dict[str, list[str]] = defaultdict(list)
    for cid in CARDS:
        if not _is_variant(cid):
            by_set[cid.split("-")[0]].append(cid)
    for code in sorted(by_set, reverse=True):
        ids = by_set[code]
        ready = sum(1 for c in ids if card_scripts.block_reason(c, CARDS[c]) is None)
        print(f"{code}\t{ready}/{len(ids)}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "order"
    if cmd == "status":
        status(sys.argv[2])
    elif cmd == "draft":
        for c in sys.argv[2:]:
            draft(c)
            print()
    else:
        order()
