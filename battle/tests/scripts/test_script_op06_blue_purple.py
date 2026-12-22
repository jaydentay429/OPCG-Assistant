"""OP-06 blue and purple cards (leader 042; OP06-043 to OP06-079, OP06-119) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
    catalog,
    ch,
    choose,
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
    _counter,
    _drain,
    _ids,
    _ko_by_battle,
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
G66_L = "VL:5000:GERMA 66"
FILM_L = "VL:5000:FILM"
DECK = ["V:1:5000"] * 10


def test_all_op06_blue_purple_ready():
    for n in [*range(42, 80), 119]:
        assert ready(f"OP06-{n:03d}"), n


# ---------------------------------------------------------------- leader
def test_op06_042_reiju_leader():
    st = match(player(0, "OP06-042", don_active=2, don_given=2, hand=["OP06-061"], deck=list(DECK),
                      characters=[ch("i", "OP06-060")]), player(1, OPP))
    assert _activate(st, "i")
    _drain(st)
    p = st.player(0)
    # Ichiji 060 trashed itself, Ichiji 061 played from hand; DON -1 on your turn draws 1.
    assert len(p.hand) == 1 and "OP06-061" not in p.hand and len(p.deck) == len(DECK) - 1


# ---------------------------------------------------------------- blue
def test_op06_043_aramaki():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("a", "OP06-043")]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    assert _activate(st, "a")
    _pick(st, ["hand:0:V:1:1000", "x"])
    assert power(st, 0, "a") == 11000 and st.player(1).deck[-1] == "V:2:2000"
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("a", "OP06-043")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert not _activate(st, "a")  # Q&A: no Character with a cost of 2 or less, cannot be activated


def test_op06_044_gion():
    st = match(player(0, LEADER, characters=[ch("g", "OP06-044")]),
               player(1, OPP, hand=["OP06-059", "V:1:1000"], characters=[ch("x", "V:3:9000")]))
    st.player(1).don_active = 2
    act(st, 0, {"type": "attack", "attacker_iid": "g", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 1, catalog) if a.get("card_id") == "OP06-059"]
    act(st, 1, ev[0])
    _drain(st)
    o = st.player(1)
    assert o.deck[-1] in {"V:1:1000", "V:1:5000"} and len(o.hand) == 1


def test_op06_045_kuzan():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP06-045"], deck=["A", "B", *DECK]), player(1, OPP))
    st.player(0).deck = ["V:1:1000", "V:2:2000", *DECK]
    play(st, 0, "OP06-045")
    _drain(st)
    assert st.player(0).hand == []


def test_op06_046_sakazuki():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP06-046"]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP06-046")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:2:2000"


def test_op06_047_pudding():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-047"]),
               player(1, OPP, hand=["V:1:1000"] * 8, deck=["V:2:2000"] * 10))
    play(st, 0, "OP06-047")
    _drain(st)
    o = st.player(1)
    assert len(o.hand) == 5 and len(o.deck) == 13


def test_op06_048_zeff():
    st = match(player(0, "VL:5000:East Blue", deck=list(DECK), characters=[ch("z", "OP06-048"), ch("a", "V:1:1000")]),
               player(1, OPP, characters=[ch("b", "V:1:1000::B")]))
    st.player(1).characters[0] = ch("b", "OP06-032")
    act(st, 0, {"type": "attack", "attacker_iid": "a", "target_iid": "leader"})
    act(st, 1, {"type": "block", "blocker_iid": "b"})
    _drain(st)
    assert len(st.player(0).trash) == 4


def test_op06_049_vanilla():
    assert ready("OP06-049")


def test_op06_050_tashigi():
    deck = ["V:1:1000:Navy:Tashigi", "V:2:2000:Navy", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP06-050"], deck=deck), player(1, OPP))
    play(st, 0, "OP06-050")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:Navy"]


def test_op06_051_tsuru_opponent_chooses():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP06-051", "V:1:1000", "V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:5:5000")]))
    play(st, 0, "OP06-051")
    _to_choice(st)
    while st.pending_choice is not None and st.pending_choice.seat == 0:
        choose(st, 0, _options(st)[0])
        _to_choice(st)
    assert st.pending_choice is not None and st.pending_choice.seat == 1
    choose(st, 1, "x")
    assert st.player(1).hand == ["V:2:2000"]


def test_op06_052_tokikake():
    st = match(player(0, LEADER, characters=[ch("t", "OP06-052", rested=True, don_attached=1)]), player(1, OPP))
    _ko_by_battle(st, "t")
    assert "t" in _ids(st, 0)


def test_op06_053_saul():
    st = match(player(0, LEADER, characters=[ch("s", "OP06-053", rested=True)]), player(1, OPP))
    st.player(1).characters.append(ch("x", "V:2:2000"))
    _ko_by_battle(st, "s")
    _pick(st, ["x"])
    assert "x" not in _ids(st, 1)


def test_op06_054_borsalino():
    st = match(player(0, LEADER, characters=[ch("b", "OP06-054")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "b")
    st.player(0).hand = ["V:1:1000"] * 6
    assert "blocker" not in keywords(st, 0, "b")


def test_op06_055_garp():
    st = match(player(0, LEADER, characters=[ch("g", "OP06-055", don_attached=2)]), player(1, OPP, characters=[ch("b", "OP06-032")]))
    act(st, 0, {"type": "attack", "attacker_iid": "g", "target_iid": "leader"})
    _drain(st)
    assert not any(a.get("blocker_iid") == "b" for a in legal_actions(st, 1, catalog))


def test_op06_056_ama_no_murakumo():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-056"]),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:1:1000")]))
    play(st, 0, "OP06-056")
    _pick(st, ["x", "y"])
    assert st.player(1).characters == []


def test_op06_057_never_doubt():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP06-057"], deck=["V:2:3000", *DECK]), player(1, OPP))
    play(st, 0, "OP06-057")
    _pick(st, ["leader"])
    _search_pick(st)
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["V:2:3000"]
    st = match(player(0, LEADER, hand=["V:2:3000"]), player(1, OPP))
    take_trigger(st, 0, "OP06-057")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["V:2:3000"]


def test_op06_058_raging_tiger():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP06-058"]),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("y", "V:5:5000")]))
    play(st, 0, "OP06-058")
    _pick(st, ["x", "y"])
    assert st.player(1).characters == []


def test_op06_059_white_snake():
    st = match(player(0, LEADER, hand=["OP06-059"], deck=list(DECK)), player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    st.player(0).don_active = 2
    _counter(st, "OP06-059")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000 and len(st.player(0).hand) == 1


def test_op06_119_sanji():
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP06-119"], deck=["V:9:9000", *DECK]), player(1, OPP))
    play(st, 0, "OP06-119")
    _to_choice(st)
    _search_pick(st)
    assert len(st.player(0).characters) == 2


# ---------------------------------------------------------------- purple
def test_op06_060_ichiji_swap():
    st = match(player(0, G66_L, don_active=1, don_given=1, hand=["OP06-061"], characters=[ch("i", "OP06-060")]), player(1, OPP))
    assert _activate(st, "i")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP06-061"]


def test_op06_061_ichiji():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP06-061"]), player(1, OPP, don_rested=8, don_given=8, characters=[ch("x", "V:3:4000")]))
    play(st, 0, "OP06-061")
    _pick(st, ["x"])
    i = st.player(0).characters[0].iid
    assert power(st, 1, "x") == 2000 and can_attack(st, 0, i)


def test_op06_062_judge():
    trash = ["V:2:3000:GERMA 66:A", "V:2:3000:GERMA 66:B", "V:2:3000:GERMA 66:A"]
    st = match(player(0, LEADER, don_active=9, don_given=9, hand=["OP06-062", "V:1:1000", "V:1:1000"], trash=trash), player(1, OPP))
    play(st, 0, "OP06-062")
    _to_choice(st)
    for _ in range(10):
        if st.pending_choice is None:
            break
        opts = _options(st)
        nxt = next((o for o in opts if "GERMA" in o and o not in getattr(st, "_seen", [])), opts[0])
        choose(st, 0, nxt)
        _to_choice(st)
    names = sorted(c.card_id for c in st.player(0).characters if "GERMA" in c.card_id)
    assert names == ["V:2:3000:GERMA 66:A", "V:2:3000:GERMA 66:B"]


def test_op06_062_rest_opp_don():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("j", "OP06-062")]), player(1, OPP, don_active=2, don_given=2))
    assert _activate(st, "j")
    _drain(st)
    assert st.player(1).don_rested == 1


def test_op06_063_sora():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP06-063", "V:1:1000"], trash=["V:2:3000:The Vinsmoke Family"]),
               player(1, OPP, don_rested=3, don_given=3))
    play(st, 0, "OP06-063")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert "V:2:3000:The Vinsmoke Family" in st.player(0).hand


def test_op06_064_niji_swap():
    st = match(player(0, G66_L, don_active=1, don_given=1, trash=["OP06-065"], characters=[ch("n", "OP06-064")]), player(1, OPP))
    assert _activate(st, "n")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP06-065"]


def test_op06_065_niji():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP06-065"]), player(1, OPP, don_rested=6, don_given=6, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "OP06-065")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:4:4000"]


def test_op06_066_yonji_swap():
    st = match(player(0, G66_L, don_active=1, don_given=1, hand=["OP06-067"], characters=[ch("y", "OP06-066")]), player(1, OPP))
    assert _activate(st, "y")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP06-067"]


def test_op06_067_yonji():
    st = match(player(0, LEADER, don_given=2, characters=[ch("y", "OP06-067")]), player(1, OPP, don_rested=2, don_given=2))
    assert power(st, 0, "y") == 6000 and "blocker" in keywords(st, 0, "y")
    st.player(0).don_active = st.player(0).don_given = 3
    assert power(st, 0, "y") == 5000


def test_op06_068_reiju_swap():
    st = match(player(0, G66_L, don_active=1, don_given=1, hand=["OP06-069"], characters=[ch("r", "OP06-068")]), player(1, OPP))
    assert _activate(st, "r")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["OP06-069"]


def test_op06_069_reiju():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-069"]), player(1, OPP, don_rested=4, don_given=4))
    play(st, 0, "OP06-069")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_op06_070_vanilla():
    assert ready("OP06-070")


def test_op06_071_tesoro():
    st = match(player(0, FILM_L, don_active=5, don_given=5, hand=["OP06-071"], trash=["V:4:4000:FILM", "V:3:3000:FILM", "V:5:5000:FILM"]),
               player(1, OPP))
    play(st, 0, "OP06-071")
    _pick(st, ["trash:0:V:4:4000:FILM", "trash:1:V:3:3000:FILM"])
    _drain(st)
    assert sorted(st.player(0).hand) == ["V:3:3000:FILM", "V:4:4000:FILM"]


def test_op06_072_cosette():
    st = match(player(0, G66_L, don_active=2, don_given=2, characters=[ch("c", "OP06-072")]), player(1, OPP, don_rested=4, don_given=4))
    assert "blocker" in keywords(st, 0, "c")
    st.player(1).don_given = st.player(1).don_rested = 3
    assert "blocker" not in keywords(st, 0, "c")


def test_op06_073_shiki():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP06-073", "V:1:1000"], deck=list(DECK)), player(1, OPP))
    play(st, 0, "OP06-073")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1


def test_op06_074_zephyr():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP06-074"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP06-074")
    _pick(st, ["x"])
    _drain(st)
    assert st.player(1).characters == []
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP06-074"]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP06-074")
    _pick(st, ["x"])
    _drain(st)
    assert "x" in _ids(st, 1)


def test_op06_075_count_battler():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP06-075"]),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:1:1000")]))
    play(st, 0, "OP06-075")
    _pick(st, ["x", "y"])
    assert all(c.rested for c in st.player(1).characters)


def test_op06_076_kamazo():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP06-075"], characters=[ch("k", "OP06-076")]),
               player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "OP06-075")
    _pick(st, ["x"])
    _drain(st)
    assert "x" not in _ids(st, 1)


def test_op06_077_black_bug():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-077"]), player(1, OPP, don_rested=4, don_given=4, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP06-077")
    _pick(st, ["x"])
    assert st.player(1).deck[-1] == "V:5:5000"
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP06-077")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op06_078_germa_66():
    deck = ["V:1:1000:Kingdom of GERMA", "V:2:2000:Navy", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP06-078"], deck=deck), player(1, OPP))
    play(st, 0, "OP06-078")
    _to_choice(st)
    assert _search_options(st) == ["V:1:1000:Kingdom of GERMA"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP06-078")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op06_079_kingdom_of_germa():
    deck = ["V:1:1000:GERMA 66", *DECK]
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=deck, stages=[ch("s", "OP06-079")]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["hand:0:V:1:1000"])
    _search_pick(st)
    assert st.player(0).hand == ["V:1:1000:GERMA 66"] and st.player(0).stages[0].rested


def test_op06_059_trigger_all_to_one_end():
    st = match(player(0, LEADER, deck=["V:2:2000", "V:3:3000", *DECK]), player(1, OPP))
    take_trigger(st, 0, "OP06-059")
    _drain(st)
    for _ in range(20):
        if st.pending_search is None:
            break
        if st.pending_search.phase == "choose_dest":
            act(st, 0, {"type": "select_choice", "target_iid": "deck:bottom"})
        else:
            act(st, 0, next(a for a in legal_actions(st, 0, catalog) if a["type"] in {"skip_search", "order_search_bottom"}))
    deck = st.player(0).deck
    assert len(deck) == 12 and {"V:2:2000", "V:3:3000"} <= set(deck[-5:])
