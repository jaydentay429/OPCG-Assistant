"""Hand-written, reviewed card scripts: the only effect source in script mode.

Why this exists
---------------
The legacy path guesses effects from card text (regex templates in
``effects.py``, DeepSeek fills, ``index/card_effect_overrides.json``) and its
audits check the guesses against the same regexes, so wrong effects kept
reaching players. In script mode the engine runs only what a person wrote and
tested for that card. A card whose text needs an effect and has no reviewed
script is not allowed in a battle deck.

Files
-----
``battle/card_scripts/<SET>.json`` (one per set, e.g. ``OP18.json``)::

    {
      "set": "OP-18",
      "cards": {
        "OP18-039": {
          "fingerprint": "<sha1 of the official effect text this was written from>",
          "status": "reviewed",            # or "unsupported" (needs engine work)
          "keywords": ["blocker"],          # innate keywords only
          "abilities": [ ... same ability/op shape as effect_schema ... ],
          "notes": "why a choice was made, official Q&A refs"
        }
      }
    }

Parallel arts (``-P1``, ``-R1`` ...) use the base card's script.

Scripts are loaded once per process and never hot-reloaded: a match started on
this process always runs the same scripts until it ends (deploys restart the
service). ``app.py`` may reload ``cards_by_id.json`` mid-match; that does not
change what a script does. Readiness (fingerprint match) is only checked when
a deck is validated, never during a match.

Mode
----
``BATTLE_EFFECT_SOURCE``: ``scripts`` (default) or ``legacy`` (old guessed
effects, kept only so the old tests and an emergency fallback still run).
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import threading
from pathlib import Path
from typing import Any, Callable

CatalogFn = Callable[[str], dict[str, Any]]

SCRIPTS_DIR = Path(__file__).resolve().parent / "card_scripts"
_ROOT = Path(__file__).resolve().parent.parent

KEYWORDS = frozenset(
    {"blocker", "rush", "rush_character", "double_attack", "banish", "blockerless", "trigger"}
)

_lock = threading.RLock()
_scripts: dict[str, dict[str, Any]] | None = None
_catalog: CatalogFn | None = None
_fallback_cards: dict[str, Any] | None = None


_mode_cache: dict[str | None, bool] = {}


def scripts_mode() -> bool:
    # Asked millions of times per AI move: only the environment lookup is repeated.
    raw = os.environ.get("BATTLE_EFFECT_SOURCE") if _ENV_DATA is None else _ENV_DATA.get(_ENV_KEY)
    hit = _mode_cache.get(raw)
    if hit is None:
        text = os.fsdecode(raw) if isinstance(raw, bytes) else str(raw or "scripts")
        hit = _mode_cache[raw] = text.strip().lower() != "legacy"
    return hit


# The raw dict behind os.environ (bytes keys on POSIX): skips re-encoding the name on every call.
_ENV_KEY = b"BATTLE_EFFECT_SOURCE"
_ENV_DATA = getattr(os.environ, "_data", None) if os.name == "posix" else None


def base_card_id(card_id: str) -> str:
    cid = str(card_id or "").strip()
    if cid.upper().startswith("DON"):
        return cid
    return re.sub(r"-(?:P|R)\d+$", "", cid, flags=re.IGNORECASE)


def _read_dir(path: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if not path.is_dir():
        return out
    for f in sorted(path.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for cid, entry in (data.get("cards") or {}).items():
            if cid in out:
                raise ValueError(f"{cid} is scripted twice ({f.name})")
            row = dict(entry)
            row["card_id"] = cid
            row["_file"] = f.name
            out[cid] = row
    return out


def load_scripts(*, force: bool = False, path: Path | None = None) -> dict[str, dict[str, Any]]:
    global _scripts
    with _lock:
        if _scripts is None or force or path is not None:
            _scripts = _read_dir(path or Path(os.getenv("OPCG_CARD_SCRIPTS_DIR", str(SCRIPTS_DIR))))
        return _scripts


def get_script(card_id: str) -> dict[str, Any] | None:
    scripts = load_scripts()
    cid = str(card_id or "").strip()
    return scripts.get(cid) or scripts.get(base_card_id(cid))


_entry_cache: dict[str, dict[str, Any]] = {}
_entry_cache_owner: object = None
_derived_cache: dict[tuple[str, str], Any] = {}


def derived(card_id: str, name: str, build: Callable[[], Any]) -> Any:
    """Cache something computed only from the card's script (dropped when the scripts are reloaded).

    The value is shared: read it, never edit it.
    """
    if _entry_cache_owner is not _scripts or _scripts is None:
        _cached_entry(card_id)
    key = (card_id, name)
    hit = _derived_cache.get(key, _MISSING)
    if hit is _MISSING:
        hit = _derived_cache[key] = build()
    return hit


_MISSING = object()


def _cached_entry(card_id: str) -> dict[str, Any]:
    """Shared normalised entry. Never hand this object out: clone what you return."""
    global _entry_cache_owner
    scripts = load_scripts()
    key = str(card_id or "")
    with _lock:
        if _entry_cache_owner is not scripts:
            _entry_cache.clear()
            _derived_cache.clear()
            _entry_cache_owner = scripts
        hit = _entry_cache.get(key)
    if hit is None:
        hit = _build_script_entry(key)
        with _lock:
            if _entry_cache_owner is scripts:
                _entry_cache[key] = hit
    return hit


def script_abilities(card_id: str, timing: str | None = None) -> list[dict[str, Any]]:
    """Copies of the card's abilities, optionally only one timing (copies only those)."""
    abilities = _cached_entry(card_id).get("abilities") or []
    if timing:
        t = timing.strip().lower()
        return [_clone(a) for a in abilities if a.get("timing") == t]
    return [_clone(a) for a in abilities]


def script_abilities_shared(card_id: str, timing: str | None = None) -> list[dict[str, Any]]:
    """The cached abilities themselves, for hot read-only lookups. Do not modify them."""
    if timing is None:
        return _cached_entry(card_id).get("abilities") or []

    def build() -> list[dict[str, Any]]:
        t = timing.strip().lower()
        return [a for a in _cached_entry(card_id).get("abilities") or [] if a.get("timing") == t]

    return derived(card_id, f"timing:{timing}", build)


def script_entry(card_id: str) -> dict[str, Any]:
    """Engine-shaped entry (``{"card_id", "abilities"}``); empty when unscripted.

    Normalising a script is slow and the engine asks for the same card thousands of
    times per match (power, keywords, auras). Scripts are read once per process, so
    the normalised entry is cached per card and handed out as a deep copy: callers
    may still edit what they get back.
    """
    return _clone(_cached_entry(card_id))


def _clone(value: Any) -> Any:
    """Deep copy for JSON-shaped data; several times faster than ``copy.deepcopy``."""
    if isinstance(value, dict):
        return {k: _clone(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_clone(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return copy.deepcopy(value)


def _build_script_entry(card_id: str) -> dict[str, Any]:
    from battle.effect_schema import normalize_card_entry

    script = get_script(card_id)
    if not script or script.get("status") != "reviewed":
        return normalize_card_entry(card_id, {})
    entry = normalize_card_entry(card_id, {"abilities": script.get("abilities") or []})
    for key in ("deck_ban_event_cost_gte", "deck_ban_cost_gte"):
        if script.get(key) is not None:
            entry[key] = script[key]
    if script.get("deck_only_trait"):
        # 「you may only include {X} type cards in your deck」(ST37-001, P-117).
        entry["deck_only_trait"] = str(script["deck_only_trait"])
    return entry


def script_keywords(card_id: str) -> list[str]:
    script = get_script(card_id)
    if not script or script.get("status") != "reviewed":
        return []
    return [k for k in (script.get("keywords") or []) if k in KEYWORDS]


def script_has_timing(card_id: str, timing: str) -> bool:
    return any(a.get("timing") == timing for a in _cached_entry(card_id).get("abilities") or [])


def script_max_copies(card_id: str) -> int | None:
    script = get_script(card_id)
    if script and script.get("max_copies"):
        return int(script["max_copies"])
    return None


# ---------------------------------------------------------------- readiness


def official_text(info: dict[str, Any] | None) -> str:
    """The printed text a script is written from: English, else Traditional Chinese."""
    info = info or {}
    text = str(info.get("effect_en") or "").strip() or str(info.get("effect") or "").strip()
    trig = str(info.get("trigger_en") or "").strip() or str(info.get("trigger") or "").strip()
    if trig and trig not in text:
        text = f"{text}\n{trig}".strip()
    return text


def fingerprint(info: dict[str, Any] | None) -> str:
    norm = re.sub(r"\s+", " ", official_text(info)).strip()
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:16]


def needs_script(info: dict[str, Any] | None) -> bool:
    """Vanilla cards (no printed text, or only a dash) need no script."""
    text = official_text(info)
    return bool(text) and not re.fullmatch(r"[-—－\s/]*", text)


def set_catalog(catalog: CatalogFn | None) -> None:
    global _catalog
    _catalog = catalog


def _lookup(card_id: str) -> dict[str, Any]:
    global _fallback_cards
    if _catalog is not None:
        try:
            return dict(_catalog(card_id) or {})
        except Exception:
            return {}
    with _lock:
        if _fallback_cards is None:
            p = _ROOT / "index" / "cards_by_id.json"
            _fallback_cards = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    row = _fallback_cards.get(card_id)
    return dict(row) if isinstance(row, dict) else {}


def block_reason(card_id: str, info: dict[str, Any] | None = None) -> str | None:
    """None when the card may be used in script mode, else a short reason code."""
    if info is None:
        info = _lookup(card_id)
    if not info:
        return "unknown_card"
    if not needs_script(info):
        return None
    script = get_script(card_id)
    if not script:
        return "no_script"
    if script.get("status") != "reviewed":
        return "unsupported"
    # Parallel arts share the base text; compare against the base card when present.
    base = base_card_id(card_id)
    ref = info
    if base != card_id:
        base_info = _lookup(base)
        if base_info:
            ref = base_info
    if script.get("fingerprint") != fingerprint(ref):
        return "text_changed"
    return None


REASON_TEXT = {
    "unknown_card": "unknown card",
    "no_script": "effect not scripted yet",
    "unsupported": "effect needs engine support",
    "text_changed": "official text changed since the script was reviewed",
}
