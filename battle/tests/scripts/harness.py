"""Small helpers for card-script runtime tests (script mode).

Real cards come from ``index/cards_by_id.json``. Fillers are made up on the fly:

* ``"V:<cost>:<power>"``                  vanilla Character
* ``"V:<cost>:<power>:<trait>|<trait>"``  vanilla Character with types
* ``"VE:<cost>"`` / ``"VS:<cost>"``        vanilla Event / Stage
* ``"VL:<power>:<trait>|<trait>:<name>"``   vanilla Leader (all colours)

Fillers have no text, so they need no script.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from battle import card_scripts
from battle.engine import apply_action, inst_power, legal_actions
from battle.state import CardInst, MatchState, PlayerState

_CARDS: dict[str, Any] = json.loads((ROOT / "index" / "cards_by_id.json").read_text(encoding="utf-8"))
for _cid in sorted(_CARDS):
    # P-078 / P-079 / P-081 are only in the data as parallel prints.
    _CARDS.setdefault(card_scripts.base_card_id(_cid), _CARDS[_cid]) if _cid.startswith("P-") else None


def catalog(cid: str) -> dict[str, Any]:
    row = _CARDS.get(cid)
    if isinstance(row, dict):
        # Same as the app's battle catalog: every row knows its own id.
        out = dict(row)
        out.setdefault("card_id", cid)
        out["id"] = cid
        return out
    parts = str(cid).split(":")
    kind = parts[0]
    if kind == "V":
        cost = int(parts[1]) if len(parts) > 1 else 1
        power = int(parts[2]) if len(parts) > 2 else 1000
        traits = parts[3].split("|") if len(parts) > 3 and parts[3] else []
        name = parts[4] if len(parts) > 4 else f"Filler{cost}-{power}"
        attrs = parts[5].split("|") if len(parts) > 5 and parts[5] else []
        return {
            "attributes_en": attrs,
            "card_id": cid,
            "name": name,
            "name_en": name,
            "card_type": "CHARACTER",
            "card_type_en": "Character",
            "cost": cost,
            "power": power,
            "counter": 1000,
            "colors": ["紅", "綠", "藍", "紫", "黑", "黃"],
            "colors_en": ["Red", "Green", "Blue", "Purple", "Black", "Yellow"],
            "traits": traits,
            "traits_en": traits,
        }
    if kind == "VL":
        power = int(parts[1]) if len(parts) > 1 and parts[1] else 5000
        traits = parts[2].split("|") if len(parts) > 2 and parts[2] else []
        name = parts[3] if len(parts) > 3 and parts[3] else "Filler Leader"
        attrs = parts[4].split("|") if len(parts) > 4 and parts[4] else []
        return {
            "attributes_en": attrs,
            "card_id": cid,
            "name": name,
            "name_en": name,
            "card_type": "LEADER",
            "card_type_en": "Leader",
            "power": power,
            "life": 5,
            "colors": ["紅", "綠", "藍", "紫", "黑", "黃"],
            "colors_en": ["Red", "Green", "Blue", "Purple", "Black", "Yellow"],
            "traits": traits,
            "traits_en": traits,
        }
    if kind in {"VE", "VS"}:
        cost = int(parts[1]) if len(parts) > 1 else 1
        ctype = "EVENT" if kind == "VE" else "STAGE"
        traits = parts[2].split("|") if len(parts) > 2 and parts[2] else []
        return {
            "card_id": cid,
            "name": cid,
            "name_en": cid,
            "card_type": ctype,
            "card_type_en": ctype.title(),
            "cost": cost,
            "colors_en": ["Red", "Green", "Blue", "Purple", "Black", "Yellow"],
            "traits": traits,
            "traits_en": traits,
        }
    return {"card_id": cid, "card_type": "CHARACTER", "cost": 1, "power": 1000}


def ch(iid: str, card_id: str, **kw: Any) -> CardInst:
    kw.setdefault("summoning_sick", False)
    return CardInst(iid=iid, card_id=card_id, **kw)


def player(seat: int, leader: str, **kw: Any) -> PlayerState:
    kw.setdefault("deck", ["V:1:1000"] * 20)
    kw.setdefault("hand", [])
    kw.setdefault("life", ["V:1:1000"] * 4)
    kw.setdefault("turns_completed", 1)
    return PlayerState(
        seat=seat,
        user_id=f"u{seat}",
        username=f"P{seat + 1}",
        is_ai=False,
        leader_card_id=leader,
        **kw,
    )


def match(p0: PlayerState, p1: PlayerState, *, turn_seat: int = 0, phase: str = "main") -> MatchState:
    return MatchState(
        room_code="T",
        status="playing",
        phase=phase,
        turn_seat=turn_seat,
        first_seat=0,
        turn_number=3,
        players=[p0, p1],
        rng_seed=1,
    )


def act(st: MatchState, seat: int, action: dict[str, Any]) -> dict[str, Any]:
    res = apply_action(st, seat, action, catalog)
    assert res.get("ok"), (action, res, legal_actions(st, seat, catalog))
    return res


def play(st: MatchState, seat: int, card_id: str, **extra: Any) -> dict[str, Any]:
    hand = st.player(seat).hand
    if card_id not in hand:
        hand.append(card_id)
    return act(st, seat, {"type": "play_card", "hand_index": hand.index(card_id), **extra})


def confirm(st: MatchState, seat: int, accept: bool = True) -> None:
    assert st.pending_effect is not None, "expected an optional effect to confirm"
    act(st, seat, {"type": "confirm_effect", "accept": accept})


def choose(st: MatchState, seat: int, target: str | None) -> None:
    assert st.pending_choice is not None, "expected a choice"
    if target is None:
        act(st, seat, {"type": "skip_choice"})
    else:
        assert target in st.pending_choice.options, (target, st.pending_choice.options)
        act(st, seat, {"type": "select_choice", "target_iid": target})


def power(st: MatchState, seat: int, iid: str) -> int:
    return inst_power(st, seat, iid, catalog)


def iid_of(st: MatchState, seat: int, card_id: str) -> str:
    return next(c.iid for c in st.player(seat).characters if c.card_id == card_id)


def ready(card_id: str) -> bool:
    card_scripts.load_scripts(force=True)
    return card_scripts.block_reason(card_id, catalog(card_id)) is None


def attack_unblocked(st: MatchState, seat: int, attacker: str, target: str) -> None:
    """``seat`` attacks; the defender neither blocks nor counters."""
    act(st, seat, {"type": "attack", "attacker_iid": attacker, "target_iid": target})
    foe = 1 - seat
    if st.phase == "block":
        act(st, foe, {"type": "block", "blocker_iid": None})
    if st.phase == "counter":
        act(st, foe, {"type": "pass_counter"})


def keywords(st: MatchState, seat: int, iid: str) -> list[str]:
    from battle.effects import live_keywords

    inst = next(c for c in st.player(seat).characters if c.iid == iid)
    return live_keywords(catalog(inst.card_id), inst, state=st, owner_seat=seat, catalog=catalog)


def can_attack(st: MatchState, seat: int, iid: str) -> bool:
    return any(a.get("type") == "attack" and a.get("attacker_iid") == iid for a in legal_actions(st, seat, catalog))


def take_trigger(st: MatchState, seat: int, card_id: str, accept: bool = True) -> None:
    """``card_id`` is the top Life card of ``seat``; the opponent hits the Leader and ``seat`` answers the [Trigger]."""
    st.player(seat).life.insert(0, card_id)
    foe = 1 - seat
    st.turn_seat = foe
    st.player(foe).leader_don = max(1, st.player(foe).leader_don)
    attack_unblocked(st, foe, "leader", "leader")
    assert st.phase == "trigger" and st.pending_trigger is not None, st.phase
    act(st, seat, {"type": "trigger", "accept": accept})
