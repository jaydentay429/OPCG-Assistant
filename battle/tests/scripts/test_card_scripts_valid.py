"""Every card script is well formed, matches the current official text, and is tested."""

from __future__ import annotations

import re

import pytest
from harness import _CARDS, ROOT

from battle import card_scripts
from battle.effect_schema import TIMINGS, normalize_ability

SCRIPTS = card_scripts.load_scripts(force=True)
TEST_SOURCES = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "battle" / "tests" / "scripts").glob("test_*.py"))


def test_scripts_exist():
    assert SCRIPTS, "no card scripts found"


@pytest.mark.parametrize("cid", sorted(SCRIPTS))
def test_script_matches_card_and_text(cid):
    script = SCRIPTS[cid]
    assert cid in _CARDS, f"{cid} is not in cards_by_id.json"
    assert card_scripts.base_card_id(cid) == cid, "script the base card; parallel arts inherit it"
    assert script.get("status") in {"reviewed", "unsupported"}
    assert script.get("fingerprint") == card_scripts.fingerprint(_CARDS[cid]), (
        f"{cid}: official text changed since this script was reviewed; re-check it and update the fingerprint"
    )
    for kw in script.get("keywords") or []:
        assert kw in card_scripts.KEYWORDS, kw


@pytest.mark.parametrize("cid", sorted(SCRIPTS))
def test_script_survives_schema_without_losing_anything(cid):
    """The engine sanitizes abilities; nothing a script says may be silently dropped."""
    for ability in SCRIPTS[cid].get("abilities") or []:
        assert ability.get("timing") in TIMINGS, ability.get("timing")
        norm = normalize_ability(ability)
        assert norm is not None
        for key, value in ability.items():
            if key in {"ops", "summary"} or value is False:
                continue
            assert key in norm, f"{cid} {ability['timing']}: ability key {key!r} is dropped by the schema"
        assert len(norm["ops"]) == len(ability["ops"]), f"{cid} {ability['timing']}: an op is dropped"
        for raw, kept in zip(ability["ops"], norm["ops"]):
            for key, value in raw.items():
                if value is False:
                    continue
                assert key in kept, f"{cid} {ability['timing']} {raw['op']}: key {key!r} is dropped by the schema"
                if isinstance(value, (int, str)) and not isinstance(value, bool) and key != "options":
                    assert kept[key] == value, (
                        f"{cid} {ability['timing']} {raw['op']}: {key}={value!r} becomes {kept[key]!r} in the schema"
                    )


@pytest.mark.parametrize("cid", sorted(c for c, s in SCRIPTS.items() if s.get("status") == "reviewed"))
def test_reviewed_script_has_a_runtime_test(cid):
    assert re.search(rf"test_{cid.lower().replace('-', '_')}\w*\(", TEST_SOURCES), (
        f"{cid} is reviewed but no test_{cid.lower().replace('-', '_')}_* runtime test exists"
    )


def _dropped(raw, kept, path):
    """Paths of script values that the schema loses, at any depth (options of a choice included)."""
    if isinstance(raw, dict):
        for key, value in raw.items():
            if isinstance(kept, dict) and key in kept:
                yield from _dropped(value, kept[key], f"{path}.{key}")
            elif value not in (False, None, 0, "", []):
                yield f"{path}.{key}"
    elif isinstance(raw, list):
        if not isinstance(kept, list) or len(raw) != len(kept):
            yield path
        else:
            for i, (a, b) in enumerate(zip(raw, kept)):
                yield from _dropped(a, b, f"{path}[{i}]")


@pytest.mark.parametrize("cid", sorted(SCRIPTS))
def test_schema_keeps_nested_values(cid):
    lost = [p for ab in SCRIPTS[cid].get("abilities") or [] for p in _dropped(ab, normalize_ability(ab), ab["timing"])]
    assert not [p for p in lost if not p.endswith("require_own_name_all")], (cid, lost)


_TAG_TIMINGS = {
    "[On Play]": "on_play",
    "[Main]": "on_play",  # an Event's [Main] runs as on_play
    "[Counter]": "counter_event",
    "[Trigger]": "trigger",
    "[On K.O.]": "on_ko",
    "[When Attacking]": "when_attacking",
    "[Activate: Main]": "activate_main",
    "[End of Your Turn]": "end_of_your_turn",
    "[On Your Opponent's Attack]": "on_opponent_attack",
    "[On Block]": "on_block",
}


@pytest.mark.parametrize("cid", sorted(c for c, s in SCRIPTS.items() if s.get("status") == "reviewed"))
def test_every_printed_timing_is_scripted(cid):
    """A [Trigger] or [Counter] on the card with no script for it means the script missed part of the text."""
    text = str(_CARDS[cid].get("effect_en") or "")
    have = {a.get("timing") for a in SCRIPTS[cid].get("abilities") or []}
    # "a card with a [Trigger]" / "without a [When Attacking] effect" name another card's text,
    # not an ability of this card.
    text = re.sub(r"(?:with|without|and) an? \[(?:Trigger|When Attacking|On Play)\]", "", text)
    # "when your opponent activates an Event or [Trigger]" (OP11-102) watches the opponent's Trigger.
    text = re.sub(r"activates an Event or \[Trigger\]", "", text)
    # "When a [Trigger] activates" (OP05-109) watches any Trigger.
    text = re.sub(r"[Ww]hen a \[Trigger\] activates", "", text)
    # "Your [On Play] effects are negated" (OP09-081) names other cards' effects.
    text = re.sub(r"\[On Play\] effects are negated", "", text)
    for tag, timing in _TAG_TIMINGS.items():
        if tag in text:
            assert timing in have, f"{cid}: card says {tag} but the script has no {timing} ability"


# Ops whose engine default is "optional" (the player may skip). A script must say which it means:
# "up to N" / "you may" -> true, a plain "trash 1 card" / "your opponent trashes 1" -> false.
_DEFAULTS_TO_OPTIONAL = {
    "add_from_trash", "allow_attack_active", "attach_don", "choose_target", "deny_blocker", "flip_life",
    "grant_cost", "hand_to_life", "ko", "life_to_hand", "negate_effects", "place_on_life", "play_from_hand",
    "reduce_cost", "rest_character", "rest_opponent_char_or_don", "rest_opponent_character", "return_to_bottom",
    "return_to_hand", "reveal_hand", "set_base_power", "set_base_power_from_character", "set_character_active",
    "set_cost", "skip_untap", "trash", "trash_hand", "deny_attack",
}


def _all_ops(ops):
    for op in ops or []:
        yield op
        for opt in op.get("options") or []:
            yield from _all_ops(opt.get("ops"))


@pytest.mark.parametrize("cid", sorted(c for c, s in SCRIPTS.items() if s.get("status") == "reviewed"))
def test_choice_ops_say_if_they_are_optional(cid):
    for ability in SCRIPTS[cid].get("abilities") or []:
        for op in _all_ops(ability.get("ops")):
            if op.get("op") in _DEFAULTS_TO_OPTIONAL and not op.get("as_cost"):
                assert "optional" in op, f"{cid} {ability['timing']} {op['op']}: set \"optional\" true (up to / may) or false (must)"


@pytest.mark.parametrize("cid", sorted(c for c, s in SCRIPTS.items() if s.get("status") == "reviewed"))
def test_buff_on_this_card_uses_buff_self(cid):
    # ``buff`` has no "self" pool and silently does nothing; ``buff_self`` is the op for this card.
    for ability in SCRIPTS[cid].get("abilities") or []:
        for op in _all_ops(ability.get("ops")):
            if op.get("op") == "buff":
                assert op.get("target_kind") not in {"self", "source"}, f"{cid}: use buff_self"
