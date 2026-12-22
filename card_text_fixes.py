"""Fix known slips in the official Traditional Chinese card list.

The Asia TC card list (asia-tc.onepiece-cardgame.com) is the source of truth for
``name`` / ``traits`` / ``effect`` / ``trigger``. A few rows there still carry
untranslated Japanese or one-off typos, while every other print of the same card
or trait uses the proper Chinese wording. ``sync_official_cards.py`` copies the
site as-is every day, so the corrections live here and run after each sync.

Only fix what another official TC row already spells correctly. Never invent a
translation: Japanese names without any official TC counterpart stay as they are.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import Any

# Untranslated Japanese keyword brackets left in effect text. Correct wording is
# what the same card's other prints use on the official TC list.
EFFECT_FIXES: list[tuple[str, str]] = [
    ("【起動メイン】", "【啟動主要】"),
    ("【ダブルアタック】", "【雙重攻擊】"),
    ("【速攻】を得る", "【速攻】。"),
]

# Official English errata the asia-en card list has not picked up yet. Whole sentence
# (old printed text, corrected text), so the entry does nothing once the list is updated.
EFFECT_EN_ERRATA: list[tuple[str, str]] = [
    # OP18-005, 2026-12-18: https://en.onepiece-cardgame.com/news/notice_op18.html
    (
        "This Character gains +1000 power for every [Kung Fu Jugon].",
        "This Character gains +1000 power for each of your [Kung Fu Jugon].",
    ),
]

# Whole-trait replacements. Left side appears on one or two official rows; the
# right side is how the official list spells the same English trait elsewhere.
TRAIT_FIXES: dict[str, str] = {
    "ボニー海賊団": "波妮海賊團",
    "スリラーバーク海賊団": "恐怖三桅帆船海賊團",
    "新魚人海賊団": "新魚人海賊團",
    "獄卒獣": "獄卒獸",
    "科学者": "科學家",
    "元B・W": "前B・W",
    "前Ｂ・Ｗ": "前B・W",
    "CROSS GUILD": "十字公會",
    "約瑪利亞大船團": "約塔瑪利亞大船團",
}

NAME_FIXES: dict[str, str] = {
    "喬拉可爾・密佛格異圖卡)": "喬拉可爾・密佛格(異圖卡)",
}

_KANA_RE = re.compile(r"[぀-ゟ゠-ヺヽ-ヿ]")
_ALT_ART_RE = re.compile(r"[（(]?\s*異圖卡\s*[)）]?")
_QUOTED_RE = re.compile(r"「([^」]+)」")


def has_kana(text: str) -> bool:
    return bool(_KANA_RE.search(str(text or "")))


def _ja_key(text: str) -> str:
    return unicodedata.normalize("NFKC", str(text or "")).replace(" ", "").strip()


def build_ja_to_tc(index: dict[str, Any], names_ja: dict[str, str] | None = None) -> dict[str, str]:
    """Japanese card name → most used official TC name (alt-art label dropped)."""
    votes: dict[str, Counter] = {}
    names_ja = names_ja or {}
    for cid, row in index.items():
        if not isinstance(row, dict):
            continue
        tc = str(row.get("name") or "").strip()
        if not tc or has_kana(tc):
            continue
        tc = _ALT_ART_RE.sub("", tc).strip()
        for ja in (names_ja.get(cid), row.get("name_ja"), row.get("name_jp")):
            key = _ja_key(ja) if ja else ""
            if key:
                votes.setdefault(key, Counter())[tc] += 1
    return {k: c.most_common(1)[0][0] for k, c in votes.items() if c}


def fix_traits(traits: list[Any]) -> list[Any]:
    return [TRAIT_FIXES.get(str(t), t) for t in traits]


def fix_effect_text(text: str, ja_to_tc: dict[str, str] | None = None) -> str:
    """Fix one effect / trigger string. Card pages read pack files too, so the API calls this."""
    if not isinstance(text, str) or not text:
        return text
    out = text
    for src, dst in EFFECT_FIXES:
        out = out.replace(src, dst)
    if ja_to_tc and has_kana(out):
        def _quoted(m: re.Match[str]) -> str:
            inner = m.group(1)
            if not has_kana(inner):
                return m.group(0)
            tc = ja_to_tc.get(_ja_key(inner))
            return f"「{tc}」" if tc else m.group(0)

        out = _QUOTED_RE.sub(_quoted, out)
    return out


def fix_card_row(row: dict[str, Any], ja_to_tc: dict[str, str], ja_name: str | None = None) -> bool:
    """Apply the fixes to one index row in place. True if anything changed."""
    changed = False

    name = str(row.get("name") or "")
    new_name = NAME_FIXES.get(name, name)
    if has_kana(new_name):
        new_name = ja_to_tc.get(_ja_key(new_name)) or ja_to_tc.get(_ja_key(ja_name or "")) or new_name
    if new_name != name:
        row["name"] = new_name
        changed = True

    for field in ("traits", "types"):
        traits = row.get(field)
        if isinstance(traits, list):
            fixed = fix_traits(traits)
            if fixed != traits:
                row[field] = fixed
                changed = True

    for field in ("effect", "trigger"):
        text = row.get(field)
        if not isinstance(text, str) or not text:
            continue
        out = fix_effect_text(text, ja_to_tc)
        if out != text:
            row[field] = out
            changed = True

    text_en = row.get("effect_en")
    if isinstance(text_en, str) and text_en:
        out = text_en
        for src, dst in EFFECT_EN_ERRATA:
            out = out.replace(src, dst)
        if out != text_en:
            row["effect_en"] = out
            changed = True
    return changed


def apply_card_text_fixes(index: dict[str, Any], names_ja: dict[str, str] | None = None) -> int:
    """Fix every row of ``index`` in place. Returns how many rows changed."""
    ja_to_tc = build_ja_to_tc(index, names_ja)
    names_ja = names_ja or {}
    count = 0
    for cid, row in index.items():
        if isinstance(row, dict) and fix_card_row(row, ja_to_tc, names_ja.get(cid)):
            count += 1
    return count


def load_names_ja() -> dict[str, str]:
    import json
    from pathlib import Path

    path = Path(__file__).resolve().parent / "index" / "card_names_ja.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {str(k): str(v) for k, v in payload.items() if v} if isinstance(payload, dict) else {}


if __name__ == "__main__":
    import json
    from pathlib import Path

    index_path = Path(__file__).resolve().parent / "index" / "cards_by_id.json"
    data = json.loads(index_path.read_text(encoding="utf-8"))
    n = apply_card_text_fixes(data, load_names_ja())
    index_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"fixed rows: {n}")
