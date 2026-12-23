"""P-122 to P-134 (Weekly Shonen Jump 2026 No. 4-5 gift): the brothers in the Navy."""

from __future__ import annotations

import pytest
from harness import (
    act,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
    keywords,
    legal_actions,
    match,
    play,
    player,
    power,
    ready,
    take_trigger,
)
from test_script_eb03_a import (
    _activate,
    _cids,
    _drain,
    _ids,
    _search_options,
    _search_pick,
    _to_choice,
)

from battle.effects import apply_ops

LEADER = "VL:5000"
SABO, ACE, LUFFY = "P-126", "P-128", "P-132"
BIG_LUFFY = "V:5:7000::Monkey.D.Luffy"


def _me(leader=LEADER, *hand, chars=(), don=10, **kw):
    return player(0, leader, don_active=don, don_given=don, hand=list(hand), characters=list(chars), **kw)


def _foe(*chars):
    return player(1, LEADER, characters=list(chars))


@pytest.mark.parametrize("cid", [f"P-{n}" for n in range(122, 135)])
def test_ready(cid):
    assert ready(cid)


def _vanilla(cid, base, counter):
    st = match(_me(LEADER, cid), _foe())
    play(st, 0, cid)
    assert st.pending_effect is None and st.pending_choice is None
    assert power(st, 0, _ids(st, 0)[0]) == base
    assert catalog(cid)["counter"] == counter


def test_p_123_newgate():
    _vanilla("P-123", 12000, 1000)


def test_p_124_dadan():
    _vanilla("P-124", 5000, 1000)


def test_p_125_koby():
    _vanilla("P-125", 6000, 1000)


def test_p_127_shanks():
    _vanilla("P-127", 7000, 2000)


def test_p_131_dragon():
    _vanilla("P-131", 6000, 2000)


def test_p_122_one_of_each_brother():
    chars = [ch("s", SABO), ch("a", ACE), ch("l", LUFFY), ch("l2", BIG_LUFFY), ch("x", "V:3:4000")]
    st = match(_me("P-122", chars=chars), _foe())
    assert _activate(st, "leader")
    _to_choice(st)
    seen = []
    for want in ("s", "a", "l2"):
        seen.append(sorted(st.pending_choice.options))
        choose(st, 0, want)
    # The Leader is not [Sabo], [Portgas.D.Ace] or [Monkey.D.Luffy]: its name is one whole name.
    assert seen == [["s"], ["a"], ["l", "l2"]]
    assert st.pending_choice is None
    assert [power(st, 0, i) for i in ("s", "a", "l", "l2", "x", "leader")] == [7000, 7000, 6000, 8000, 4000, 5000]
    assert not _activate(st, "leader"), "once per turn"


def test_p_122_may_skip_a_brother():
    st = match(_me("P-122", chars=[ch("s", SABO), ch("l", LUFFY)]), _foe())
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, None)
    choose(st, 0, "l")
    assert (power(st, 0, "s"), power(st, 0, "l")) == (6000, 7000)


def test_p_126_sabo_gives_rush():
    chars = [ch("a", ACE, summoning_sick=True), ch("l", LUFFY, summoning_sick=True), ch("l2", BIG_LUFFY, summoning_sick=True)]
    st = match(_me(LEADER, SABO, chars=chars), _foe())
    play(st, 0, SABO)
    assert st.player(0).don_active == 6
    _to_choice(st)
    assert st.player(0).don_active == 5
    assert st.pending_choice.options == ["a"]
    choose(st, 0, "a")
    assert st.pending_choice.options == ["l"], "only base power 6000"
    choose(st, 0, "l")
    me = _ids(st, 0)[-1]
    assert all("rush" in keywords(st, 0, i) and can_attack(st, 0, i) for i in ("a", "l", me))
    assert not can_attack(st, 0, "l2")


def test_p_126_base_power_not_current_power():
    # +1000 from DON!! does not change the base power of 6000; DON!! on a 5000 body does not make it 6000 either.
    chars = [ch("a", ACE, don_attached=1), ch("l", "V:4:5000::Monkey.D.Luffy", don_attached=1)]
    st = match(_me(LEADER, SABO, chars=chars), _foe())
    play(st, 0, SABO)
    _to_choice(st)
    assert st.pending_choice.options == ["a"]
    choose(st, 0, "a")
    assert st.pending_choice is None


def test_p_126_declined_or_no_don():
    st = match(_me(LEADER, SABO), _foe())
    play(st, 0, SABO)
    confirm(st, 0, False)
    assert "rush" not in keywords(st, 0, _ids(st, 0)[0]) and st.player(0).don_active == 6
    st = match(_me(LEADER, SABO, don=4), _foe())
    play(st, 0, SABO)
    _drain(st)
    assert "rush" not in keywords(st, 0, _ids(st, 0)[0])


@pytest.mark.parametrize(("ally", "works"), [(SABO, True), (LUFFY, True), (ACE, False), ("V:3:4000", False)])
def test_p_128_ace(ally, works):
    st = match(_me(LEADER, ACE, chars=[ch("m", ally)]), _foe(ch("x", "V:5:7000")))
    play(st, 0, ACE)
    _to_choice(st)
    if works:
        choose(st, 0, "x")
    assert st.pending_choice is None
    assert power(st, 1, "x") == (4000 if works else 7000)


def test_p_128_needs_a_character_not_the_leader():
    st = match(_me("VL:5000::Monkey.D.Luffy", ACE), _foe(ch("x", "V:5:7000")))
    play(st, 0, ACE)
    _drain(st)
    assert power(st, 1, "x") == 7000


def test_p_129_makino():
    chars = [ch("a", ACE), ch("f", "V:3:5000", don_attached=1), ch("k", "P-127")]
    st = match(_me(LEADER, "P-129", chars=chars), _foe())
    play(st, 0, "P-129")
    _to_choice(st)
    assert st.pending_choice.options == ["a"]
    choose(st, 0, "a")
    assert power(st, 0, "a") == 8000


DECK = ["V:1:1000:Navy:N1", "V:2:2000::Z", SABO, "V:3:3000::Z", "V:3:3000::Z"] + ["V:4:4000"] * 6


def test_p_130_garp():
    st = match(_me(LEADER, "P-130", "V:9:9000", deck=list(DECK)), _foe())
    play(st, 0, "P-130")
    _drain(st)
    assert _search_options(st) == sorted(["V:1:1000:Navy:N1", SABO])
    _search_pick(st, [SABO])
    me = st.player(0)
    assert len(me.hand) == 1 and len(me.trash) == 1 and len(me.deck) == len(DECK) - 1


def test_p_130_trigger():
    st = match(_me(deck=list(DECK)), _foe())
    take_trigger(st, 0, "P-130")
    _drain(st)
    _search_pick(st, [SABO])
    assert st.player(0).trash == [SABO, "P-130"] or sorted(st.player(0).trash) == sorted([SABO, "P-130"])


def test_p_132_luffy_calls_his_brothers():
    st = match(_me(LEADER, LUFFY, SABO, SABO, ACE, "V:4:5000::Sabo", "P-125"), _foe(ch("x", "V:5:7000")))
    play(st, 0, LUFFY)
    _to_choice(st)
    assert st.player(0).don_active == 2
    opts = [o.rsplit(":", 1)[-1] for o in st.pending_choice.options]
    assert sorted(opts) == sorted([SABO, SABO, ACE]), "only 6000 power, only those two names"
    choose(st, 0, next(o for o in st.pending_choice.options if o.endswith(SABO)))
    while st.pending_choice is None and st.pending_effect is not None:
        confirm(st, 0, False)
    assert [o.rsplit(":", 1)[-1] for o in st.pending_choice.options] == [ACE], "1 of each"
    choose(st, 0, st.pending_choice.options[0])
    _drain(st)
    assert sorted(_cids(st, 0)) == sorted([LUFFY, SABO, ACE])
    # Ace came in beside Luffy and Sabo, so his own [On Play] works.
    assert power(st, 1, "x") == 4000


def test_p_132_not_enough_don():
    st = match(_me(LEADER, LUFFY, SABO, don=7), _foe())
    play(st, 0, LUFFY)
    _drain(st)
    assert _cids(st, 0) == [LUFFY] and st.player(0).don_active == 3


def test_p_133_yamato():
    st = match(_me(chars=[ch("y", "P-133"), ch("s", SABO)]), _foe(ch("f", "P-125")))
    assert power(st, 0, "y") == 5000, "neither itself, Sabo nor the opponent's Character counts"
    st.player(0).characters.append(ch("k", "P-125"))
    assert power(st, 0, "y") == 7000
    st.turn_seat = 1
    assert power(st, 0, "y") == 7000


def _p134(deck):
    st = match(_me(LEADER, "P-134", deck=list(deck)), _foe())
    play(st, 0, "P-134")
    _to_choice(st)
    return st


def test_p_134_takes_a_brother():
    st = _p134(["V:1:1000", ACE, "V:2:2000", "V:3:3000"])
    assert _search_options(st) == [ACE]
    _search_pick(st, [ACE])
    me = st.player(0)
    assert me.hand == [ACE] and me.deck[0] == "V:3:3000" and len(me.deck) == 3


@pytest.mark.parametrize("deck", [["V:1:1000", "V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"], ["V:1:1000", ACE, "V:2:2000", "V:3:3000", "V:4:4000"]])
def test_p_134_draws_when_nothing_was_added(deck):
    st = _p134(deck)
    act(st, 0, next(a for a in legal_actions(st, 0, catalog) if a["type"] in {"skip_search", "confirm_search"}))
    _search_pick(st, [])
    me = st.player(0)
    assert me.hand == ["V:3:3000"], "the 3 cards go to the bottom first, then draw"
    assert me.deck[0] == "V:4:4000" and len(me.deck) == 4


def test_p_134_trigger():
    st = match(_me(deck=["V:1:1000", LUFFY, "V:2:2000", "V:3:3000"]), _foe())
    take_trigger(st, 0, "P-134")
    _drain(st)
    _search_pick(st, [LUFFY])
    assert st.player(0).hand == [LUFFY] and st.player(0).trash == ["P-134"]


@pytest.mark.parametrize(("card", "noun"), [("VS:1", "Stage"), ("V:1:1000", "Character")])
def test_play_prompt_names_what_is_played(card, noun):
    """The default prompt said 「Play a Character」 even when a Stage was being chosen."""
    st = match(_me(LEADER, card), _foe())
    kind = "stage" if noun == "Stage" else "character"
    apply_ops(st, 0, [{"op": "play_from_hand", "count": 1, "optional": True, "card_type": kind, "from_zone": "hand"}], catalog)
    assert st.pending_choice.summary == f"Play a {noun}"
