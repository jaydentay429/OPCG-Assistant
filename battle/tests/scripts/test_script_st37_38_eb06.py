"""Runtime tests: the ST-37 / ST-38 cards added on 2026-12-22, EB-06 previews, P-078 / P-079 / P-081."""

from __future__ import annotations

import pytest
from harness import act, attack_unblocked, catalog, ch, choose, confirm, keywords, legal_actions, match, play, player, power, ready
from test_script_eb03_a import _activate, _drain, _ids, _inst, _ko_by_battle, _pick, _search_pick, _to_choice

LEADER = "VL:5000"
ALA = "VL:5000:Alabasta"
BW = "VL:5000:Baroque Works"
SHC = "VL:5000:Straw Hat Crew"
OPP = "VL:5000"


def _don(n=10, **kw):
    return {"don_active": n, "don_given": n, **kw}


def _me(leader, *hand, chars=(), **kw):
    return player(0, leader, **{**_don(), "hand": list(hand), "characters": list(chars), **kw})


def _foe(*chars, **kw):
    return player(1, OPP, characters=[ch(i, c) for i, c in chars], **kw)


def _attack_me(st, attacker="leader"):
    st.turn_seat = 1
    act(st, 1, {"type": "attack", "attacker_iid": attacker, "target_iid": "leader"})


def _counter_event(st, cid):
    _attack_me(st)
    act(st, 0, {"type": "block", "blocker_iid": None})
    act(st, 0, next(a for a in legal_actions(st, 0, catalog) if a.get("card_id") == cid))


def _run(st, pick=(), yes=True):
    """Answer every prompt: confirm with ``yes``; take the wanted ids first, else the first option."""
    pick = list(pick)
    for _ in range(20):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, yes)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            got = next((w for w in pick if w in pc.options), None)
            if got:
                pick.remove(got)
            choose(st, pc.seat, got or pc.options[0])
        elif st.pending_replace is not None:
            act(st, st.pending_replace.owner_seat, next(a for a in legal_actions(st, st.pending_replace.owner_seat, catalog) if a["type"] != "concede"))
        else:
            return


ALL = [
    *[f"ST37-{n:03d}" for n in range(1, 18)], *[f"ST38-{n:03d}" for n in range(1, 18)], "P-078-P1", "P-079-P1", "P-081-P1", "P-081-R1",
]


@pytest.mark.parametrize("cid", ALL)
def test_ready(cid):
    assert ready(cid)


# ================================================================ ST-37
def test_st37_002_usopp():
    st = match(_me(ALA, chars=[ch("u", "ST37-002", rested=True)]), _foe(("x", "V:1:2000"), ("y", "V:1:3000")))
    assert "blocker" in keywords(st, 0, "u")
    _ko_by_battle(st, "u")
    _to_choice(st)
    assert st.pending_choice.options == ["x"]


def test_st37_003_sanji():
    for leader, left in ((ALA, ["y"]), (LEADER, ["x", "y"])):
        st = match(_me(leader, "ST37-003"), _foe(("x", "V:3:4000"), ("y", "V:3:5000")))
        play(st, 0, "ST37-003")
        _run(st)
        assert _ids(st, 1) == left


def test_st37_005_nami():
    st = match(_me(ALA, chars=[ch("n", "ST37-005")]), _foe(("x", "V:3:4000")))
    assert _activate(st, "n")
    _run(st, ["x"])
    assert power(st, 1, "x") == 2000 and _ids(st, 0) == []


def test_st37_008_zoro():
    st = match(_me(ALA, chars=[ch("z", "ST37-008"), ch("d", "ST37-008", don_attached=1)]), _foe())
    assert power(st, 0, "z") == 4000 and power(st, 0, "d") == 6000


def test_st37_009_igaram():
    # Q1558 / Q1559: for itself, and once for several Characters.
    for chars, left in (([("i", "ST37-009")], []), ([("i", "ST37-009"), ("a", "V:1:1000:Alabasta")], ["a"])):
        me = _me(ALA, chars=[ch(*c) for c in chars])
        st = match(me, player(1, OPP, hand=["OP15-100"], **_don()), turn_seat=1)
        play(st, 1, "OP15-100")
        _run(st, ["a", "i"])
        assert _ids(st, 0) == left and me.deck[-1] == "ST37-009" and me.trash == []


def test_st37_010_koza():
    st = match(_me(ALA, "ST37-010"), _foe(hand=["V:1:1", "V:1:2"]))
    play(st, 0, "ST37-010")
    _run(st)
    assert len(st.player(0).hand) == 0 and len(st.player(0).trash) == 1
    koza = st.player(0).characters[0]
    koza.rested = True
    _ko_by_battle(st, koza.iid)
    _to_choice(st)
    assert st.pending_choice.seat == 1  # Q1560: the opponent picks
    _run(st)
    assert len(st.player(1).hand) == 1


def test_st37_012_chaka_and_pell():
    st = match(_me(ALA, "V:1:1000", chars=[ch("c", "ST37-012", rested=True)]), _foe())
    assert "rush" in keywords(st, 0, "c")
    _attack_me(st)
    _run(st)
    assert st.attack.target_iid == "c" and st.player(0).hand == []
    st = match(_me(LEADER, "V:1:1000", chars=[ch("c", "ST37-012")]), _foe())
    _attack_me(st)
    _run(st)
    assert st.attack.target_iid == "leader"


def test_st37_013_vivi_and_karoo():
    for hand, left in ((5, 4), (4, 4)):
        st = match(_me(ALA, "V:1:1000", chars=[ch("v", "ST37-013")], don_rested=1, don_active=0, don_given=1), _foe(hand=["V:1:1000"] * hand))
        assert _activate(st, "v")
        _run(st, ["V:1:1000", "v"])
        assert len(st.player(1).hand) == left
        assert _inst(st, 0, "v").don_attached + st.player(0).leader_don == 1
    st = match(_me(ALA, "V:5:5000", "V:6:6000", chars=[ch("v", "ST37-013", rested=True)]), _foe())
    _ko_by_battle(st, "v")
    _run(st)
    assert [c.card_id for c in st.player(0).characters] == ["V:5:5000"]


def test_st37_014_matsuge():
    st = match(_me(ALA, chars=[ch("m", "ST37-014")]), _foe())
    assert "blocker" in keywords(st, 0, "m")  # Q1562
    st.player(0).characters.append(ch("x", "V:1:1000"))
    assert "blocker" not in keywords(st, 0, "m")


def test_st37_016_event():
    st = match(_me(ALA, "ST37-016"), _foe(("x", "V:3:3000"), ("y", "V:3:4000")))
    play(st, 0, "ST37-016")
    _run(st)
    assert _ids(st, 1) == ["y"]
    st = match(_me(LEADER, "ST37-016"), _foe())
    _counter_event(st, "ST37-016")
    assert power(st, 0, "leader") == 8000


def test_st37_017_event():
    st = match(_me(ALA, "ST37-017", chars=[ch("a", "V:1:1000:Alabasta")]), _foe(("x", "OP15-012"), ("y", "V:10:11000")))
    play(st, 0, "ST37-017")
    _run(st)
    assert _ids(st, 1) == ["y"] and len(st.player(1).hand) == 0  # trashed, not K.O.'d: no [On K.O.]
    st = match(_me(ALA, "ST37-017"), _foe(("x", "V:3:3000")))
    play(st, 0, "ST37-017")
    _run(st)
    assert _ids(st, 1) == ["x"]  # Q1564
    st = match(_me(ALA, life=["ST37-017"]), _foe(("a", "V:9:9000")), turn_seat=1)
    attack_unblocked(st, 1, "a", "leader")
    act(st, 0, {"type": "trigger", "accept": True})
    _run(st, ["a"])
    assert power(st, 1, "a") == 6000


# ================================================================ ST-38
def test_st38_003_ms_all_sunday():
    st = match(_me(BW, "ST38-003"), _foe(("x", "V:3:3000"), hand=["V:1:1000"] * 2))
    play(st, 0, "ST38-003")
    _run(st)
    assert len(st.player(1).hand) == 1
    st.player(0).hand = ["ST38-003", "V:6:6000:Baroque Works"]  # neither may be played
    robin = st.player(0).characters[0]
    robin.rested = True
    _ko_by_battle(st, robin.iid)
    _run(st, ["x"])
    assert _ids(st, 0) == [] and power(st, 1, "x") == 1000  # Q1567


def test_st38_005_zala():
    st = match(_me(BW, "ST38-005", deck=["V:1:1", "V:1:2", "V:1:3", "V:1:4", "V:1:5"]), _foe())
    play(st, 0, "ST38-005")
    _to_choice(st)
    assert st.pending_choice is not None or st.pending_search is not None
    if st.pending_choice is not None:
        choose(st, 0, next(o for o in st.pending_choice.options if "bottom" in o))
    while st.pending_search is not None:
        act(st, 0, next(a for a in legal_actions(st, 0, catalog) if a["type"] in {"order_search_bottom", "select_choice"}))
    _run(st)
    p = st.player(0)
    assert p.trash == ["V:1:4"] and set(p.deck[-3:]) == {"V:1:1", "V:1:2", "V:1:3"}
    assert "blocker" in keywords(st, 0, p.characters[0].iid)


def test_st38_006_mikita():
    for leader, n in ((BW, 2), (LEADER, 0)):
        st = match(_me(leader, chars=[ch("m", "ST38-006", rested=True)]), _foe())
        _ko_by_battle(st, "m")
        _run(st)
        assert len(st.player(0).hand) == n


def test_st38_007_drophy():
    # Q1569: ST38-001's own draw comes first, so with 4 cards in hand there is no draw here.
    for hand, want in ((4, 5), (3, 5)):
        st = match(_me("ST38-001", *["V:1:1000"] * hand, chars=[ch("d", "ST38-007")]), _foe())
        assert "blocker" in keywords(st, 0, "d")
        assert _activate(st, "leader")
        _run(st)
        assert len(st.player(0).hand) == want


def test_st38_009_mr1():
    for n, rush in ((10, True), (9, False)):
        st = match(_me(BW, chars=[ch("d", "ST38-009")], trash=["V:1:1000"] * n), _foe())
        assert ("rush" in keywords(st, 0, "d")) is rush


def test_st38_010_bon_kurei():
    st = match(_me(BW, "V:6:6000:Baroque Works", "V:5:5000:Baroque Works", chars=[ch("b", "ST38-010", rested=True)]), _foe())
    _ko_by_battle(st, "b")
    _run(st)
    assert [c.card_id for c in st.player(0).characters] == ["V:5:5000:Baroque Works"]


def test_st38_011_mr3():
    st = match(_me(BW, "ST38-011"), _foe(("x", "V:2:2000"), ("y", "V:3:3000")))
    play(st, 0, "ST38-011")
    _run(st)
    assert len(st.player(0).trash) == 1
    g = st.player(0).characters[0]
    g.rested = True
    _ko_by_battle(st, g.iid)
    _run(st)
    assert "x" not in _ids(st, 1) and "y" in _ids(st, 1)


def test_st38_012_mr4():
    st = match(_me(BW, chars=[ch("b", "ST38-012")], trash=["V:1:1000", "V:1:1000:Baroque Works", "V:2:2000:Baroque Works"]), _foe())
    assert _activate(st, "b")
    _run(st)
    assert st.player(0).trash == ["V:1:1000"] and power(st, 0, "b") == 8000
    act(st, 0, {"type": "end_turn"})
    assert power(st, 0, "b") == 8000
    act(st, 1, {"type": "end_turn"})
    assert power(st, 0, "b") == 6000


def test_st38_013_mr5():
    for second, left in (("V:4:4000", 1), ("V:3:4000", 2)):
        st = match(_me(BW, "ST38-013"), _foe(("x", "V:5:5000"), ("y", second)))
        play(st, 0, "ST38-013")
        _run(st, ["x"])
        assert len(_ids(st, 1)) == left
    for hand, left in ((6, 4), (5, 5)):
        st = match(_me(BW, chars=[ch("g", "ST38-013", rested=True)]), _foe(hand=["V:1:1000"] * hand))
        _ko_by_battle(st, "g")
        _run(st)
        assert len(st.player(1).hand) == left


def test_st38_016_event():
    st = match(_me(BW, "ST38-016", trash=["V:1:1000", "V:2:2000:Baroque Works"]), _foe())
    play(st, 0, "ST38-016")
    _run(st)
    assert st.player(0).hand == ["V:2:2000:Baroque Works"] and st.player(0).don_active == 8
    for n, want in ((9, 9000), (8, 5000)):  # Q1571: this Event is the 10th card
        st = match(_me(BW, "ST38-016", trash=["V:1:1000"] * n), _foe())
        _counter_event(st, "ST38-016")
        _run(st, ["leader"])
        assert power(st, 0, "leader") == want


def test_st38_017_event():
    st = match(_me(BW, "ST38-017", chars=[ch("m", "ST38-006")]), _foe(("x", "V:5:5000"), ("y", "V:6:6000")))
    play(st, 0, "ST38-017")
    choose(st, 0, None)  # Q1572: skip the opponent's
    _run(st, ["m"])
    assert _ids(st, 0) == [] and _ids(st, 1) == ["x", "y"] and len(st.player(0).hand) == 2
    st = match(_me(BW, life=["ST38-017"]), _foe(("a", "V:5:9000")), turn_seat=1)
    attack_unblocked(st, 1, "a", "leader")
    act(st, 0, {"type": "trigger", "accept": True})
    _run(st)
    assert _ids(st, 1) == []


# ================================================================ promo
def test_p_078_adio():
    ody = "V:1:1000:ODYSSEY"
    st = match(_me(LEADER, chars=[ch("a", "P-078-P1"), ch("b", ody, rested=True), ch("c", ody, rested=True)]), _foe())
    assert power(st, 0, "a") == 6000
    _inst(st, 0, "b").rested = False
    assert power(st, 0, "a") == 5000


def test_p_079_lim():
    for other, rested in (("V:1:1000:ODYSSEY", False), ("V:1:1000", True)):
        st = match(_me(LEADER, chars=[ch("l", "P-079-P1", rested=True), ch("b", other, rested=True)]), _foe())
        act(st, 0, {"type": "end_turn"})
        assert _inst(st, 0, "l").rested is rested
        assert "blocker" in keywords(st, 0, "l")


def test_p_081_mihawk():
    for others, n in ((3, 1), (2, 0)):
        st = match(_me("VL:5000:Cross Guild", "V:5:5000:Cross Guild", chars=[ch("m", "P-081-P1"), *[ch(f"c{i}", "OP09-054") for i in range(others)]]), _foe())
        assert _activate(st, "m")
        _run(st, ["hand:0:V:5:5000:Cross Guild"])
        got = [c.card_id for c in st.player(0).characters]
        assert "P-081-P1" not in got and got.count("V:5:5000:Cross Guild") == n


# ================================================================ EB-06
EBSHC_CARDS = ["EB02-017", "EB02-019", "EB02-022", "EB02-054", "OP17-030"]  # Nami, Zoro, Usopp, Sanji, Luffy


def test_eb06_001_luffy():
    def board(cards):
        chars = [ch(f"c{i}", cid) for i, cid in enumerate(cards)]
        st = match(player(0, "EB06-001", characters=chars, **_don()), player(1, "VL:7000"))
        if _activate(st, "leader"):
            _run(st)
        return st, [power(st, 0, c.iid) for c in chars]

    st, powers = board(EBSHC_CARDS)
    assert powers == [7000] * 5 and st.player(0).don_active == 9
    assert 7000 not in board([*EBSHC_CARDS[:4], EBSHC_CARDS[0]])[1]  # two Nami
    assert 7000 not in board([*EBSHC_CARDS[:4], "V:1:1000:Straw Hat Crew"])[1]


def test_eb06_003_shanks():
    rhp = "VL:5000:Red-Haired Pirates"
    st = match(_me(rhp, "EB06-003", "V:6:7000:Red-Haired Pirates", "V:6:6000:Red-Haired Pirates"), _foe())
    play(st, 0, "EB06-003")
    _to_choice(st)
    assert [o.split(":", 2)[2] for o in st.pending_choice.options] == ["V:6:7000:Red-Haired Pirates"]
    st = match(_me(rhp, "V:1:1000", "V:1:1000", chars=[ch("s", "EB06-003")]), _foe())
    _attack_me(st)
    _run(st)
    assert power(st, 0, "leader") == 7000 and st.player(0).hand == []


def test_eb06_007_yasopp():
    rhp = "V:1:1000:Red-Haired Pirates"
    st = match(_me("VL:5000:Red-Haired Pirates", "EB06-007", deck=[rhp, "V:2:2000:Red-Haired Pirates", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]), _foe())
    play(st, 0, "EB06-007")
    _to_choice(st)
    _search_pick(st, [rhp, "V:2:2000:Red-Haired Pirates"])
    assert sorted(st.player(0).hand) == sorted([rhp, "V:2:2000:Red-Haired Pirates"])


def test_eb06_008_lucky_roux():
    st = match(_me(LEADER, chars=[ch("r", "EB06-008")]), _foe(("x", "V:6:6000"), ("y", "V:7:7000")))
    _attack_me(st, "y")
    _run(st, ["x"])
    assert _ids(st, 0) == [] and _ids(st, 1) == ["y"]


def test_eb06_009_zoro():
    st = match(_me(SHC, "EB06-009", "V:1:1000", "V:2:2000", "V:3:3000"), _foe())
    play(st, 0, "EB06-009")
    _run(st)
    assert len(st.player(0).hand) == 5 and sorted(st.player(0).trash) == ["V:1:1000", "V:2:2000"]
    me = _me(SHC, *["V:3:3000"] * 4, chars=[ch("z", "EB06-009"), ch("a", "V:5:5000")])
    st = match(me, player(1, OPP, hand=["OP15-100"] * 2, **_don()), turn_seat=1)
    play(st, 1, "OP15-100")
    _run(st, ["a"])
    assert _ids(st, 0) == ["z", "a"] and len(me.hand) == 2
    play(st, 1, "OP15-100")
    _run(st, ["a"])
    assert _ids(st, 0) == ["z"] and len(me.hand) == 2  # once per turn


def test_eb06_013_alvida():
    for target, left in (("a", ["v", "a"]), ("v", ["a"]), ("b", ["v", "a"])):
        chars = [ch("v", "EB06-013"), ch("a", "V:5:5000:East Blue")]
        if target == "b":
            chars.append(ch("b", "V:5:5000"))
        st = match(_me(LEADER, chars=chars), player(1, OPP, hand=["OP15-100"], **_don()), turn_seat=1)
        assert "blocker" in keywords(st, 0, "v")
        play(st, 1, "OP15-100")
        _run(st, [target])
        assert _ids(st, 0) == left
        if target == "a":
            assert _inst(st, 0, "v").rested


def test_eb06_016_kuro():
    st = match(_me(LEADER, chars=[ch("k", "EB06-016", rested=True), ch("a", "V:1:1000", rested=True)], don_active=0, don_rested=1, don_given=1),
               _foe(("x", "V:1:1000"), don_rested=1, don_given=1))
    assert _activate(st, "k")
    _run(st, ["x"])
    assert _inst(st, 1, "x").don_attached == 1 and st.player(0).don_active == 1
    act(st, 0, {"type": "end_turn"})
    _to_choice(st)
    if st.pending_choice is not None:
        assert st.pending_choice.options == ["k"]
        choose(st, 0, "k")
    assert not _inst(st, 0, "k").rested


def test_eb06_017_makino():
    st = match(_me(LEADER, "EB06-017"), _foe(("x", "V:3:3000"), ("y", "V:4:4000")))
    play(st, 0, "EB06-017")
    _run(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_eb06_018_lim():
    ody = "V:1:1000:ODYSSEY"
    st = match(_me(LEADER, "EB06-018", deck=[ody, "V:2:2000:ODYSSEY", *["V:1:1000"] * 6], don_active=5, don_rested=2, don_given=7), _foe())
    play(st, 0, "EB06-018")
    _to_choice(st)
    _search_pick(st, [ody, "V:2:2000:ODYSSEY"])
    assert len(st.player(0).hand) == 2
    lim = st.player(0).characters[0].iid
    assert _activate(st, lim)
    _run(st)
    assert st.player(0).don_active == 2
    st = match(_me(LEADER, chars=[ch("l", "EB06-018"), ch("m", "EB06-018")], don_active=0, don_rested=2, don_given=2), _foe())
    if _activate(st, "l"):
        _run(st)
    assert st.player(0).don_active == 0


def test_eb06_022_arlong():
    st = match(_me("VL:5000:Fish-Man", "EB06-022", "V:2:2000:Fish-Man", "V:1:1000:Fish-Man"), _foe())
    play(st, 0, "EB06-022")
    _to_choice(st)
    assert [o.split(":", 2)[2] for o in st.pending_choice.options] == ["V:1:1000:Fish-Man"]
    _run(st)
    assert len(st.player(0).hand) == 4 and "rush" in keywords(st, 0, st.player(0).characters[0].iid)


def test_eb06_024_buggy():
    for opt, mine, theirs in (("opt:0", 0, 3), ("opt:1", 3, 0)):
        st = match(_me(LEADER, chars=[ch("b", "EB06-024")]), _foe())
        attack_unblocked(st, 0, "b", "leader")
        _run(st, [opt])
        assert (len(st.player(0).trash), len(st.player(1).trash)) == (mine, theirs)
    st = match(_me(LEADER, chars=[ch("b", "EB06-024", rested=True)]), _foe())
    _ko_by_battle(st, "b")
    _run(st, ["opt:0"])
    assert len(st.player(1).trash) == 4


def test_eb06_025_hatchan():
    st = match(_me(LEADER, "V:3:3000", chars=[ch("h", "EB06-025")]), _foe())
    assert _activate(st, "h")
    _run(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).deck) == 20 and st.player(0).trash == ["EB06-025"]
    st = match(_me(LEADER, chars=[ch("h", "EB06-025", rested=True)]), _foe())
    _ko_by_battle(st, "h")
    _run(st)
    assert len(st.player(0).hand) == 1


def test_eb06_028_mr_store():
    me = _me(LEADER, "V:1:1000", "V:1:1000", chars=[ch("s", "EB06-028")], trash=["VE:1"] * 9)
    st = match(me, player(1, OPP, hand=["OP15-100"], **_don()), turn_seat=1)
    assert power(st, 0, "s") == 7000
    play(st, 1, "OP15-100")
    _run(st, ["s"])
    assert _ids(st, 0) == ["s"] and me.hand == []


def test_eb06_033_kaya_and_merry():
    st = match(_me(LEADER, "EB06-033", deck=["V:1:1000", "VS:1", *["V:1:1000"] * 6]), _foe())
    play(st, 0, "EB06-033")
    _to_choice(st)
    _search_pick(st, ["VS:1"])
    assert st.player(0).hand == ["VS:1"]


def test_eb06_034_crocus():
    st = match(_me("VL:5000:Former Roger Pirates", "EB06-034", don_active=5, don_given=6, leader_don=1), _foe())
    play(st, 0, "EB06-034")
    _run(st)
    p = st.player(0)
    assert "blocker" in keywords(st, 0, p.characters[0].iid) and p.don_rested == 3 and p.don_given == 7
    st = match(_me(LEADER, "EB06-034", don_active=5, don_given=5), _foe())
    play(st, 0, "EB06-034")
    _run(st)
    assert st.player(0).don_given == 5 and "blocker" not in keywords(st, 0, st.player(0).characters[0].iid)


def test_eb06_035_rayleigh():
    hand = ["EB06-035", "EB06-034", "EB06-035", "V:8:8000:Former Roger Pirates"]
    st = match(_me(LEADER, *hand, don_active=9, don_given=10, leader_don=1), _foe())
    play(st, 0, "EB06-035")
    _to_choice(st)
    assert [o.split(":")[-1] for o in st.pending_choice.options] == ["EB06-034"]


def test_eb06_037_smoker():
    st = match(_me(LEADER, "EB06-037", "V:1:1000:Navy", "V:1:1000"), _foe())
    st.player(0).don_given = 9
    st.player(0).don_active = 9
    play(st, 0, "EB06-037")
    _run(st)
    assert len(st.player(0).hand) == 3 and st.player(0).don_active == 6
    me = _me(LEADER, chars=[ch("s", "EB06-037"), ch("a", "V:5:5000")])
    st = match(me, player(1, OPP, hand=["OP15-100"], **_don()), turn_seat=1)
    play(st, 1, "OP15-100")
    _run(st, ["a"])
    assert _ids(st, 0) == ["s", "a"] and me.don_given == 9


def test_eb06_042_usopps_pirate_crew():
    st = match(_me(LEADER, chars=[ch("c", "EB06-042")], trash=["V:1:2000::Usopp", "V:1:1000::Usopp", "V:1:1000::Nami"]), _foe())
    assert "blocker" in keywords(st, 0, "c")
    assert _activate(st, "c")
    _to_choice(st)
    while st.pending_choice is not None and "c" in st.pending_choice.options:
        choose(st, 0, "c")
    assert [o.split(":", 2)[2] for o in st.pending_choice.options] == ["V:1:1000::Usopp"]


def test_eb06_044_koby():
    st = match(_me("VL:5000:Navy", "EB06-044", "V:1:1000:Navy", "V:2:2000:Navy", "V:3:3000"), _foe())
    play(st, 0, "EB06-044")
    _run(st)
    assert len(st.player(0).hand) == 5 and len(st.player(0).trash) == 2


def test_eb06_045_nami():
    trash = ["EB06-045", "V:1:1000", "V:4:1000", "V:5:5000"]
    st = match(_me(SHC, "EB06-045", trash=list(trash)), _foe())
    play(st, 0, "EB06-045")
    _run(st, ["opt:0"])
    assert sorted(c.card_id for c in st.player(0).characters) == ["EB06-045", "V:1:1000", "V:4:1000"]
    st = match(_me(SHC, "EB06-045", trash=list(trash)), _foe())
    play(st, 0, "EB06-045")
    _run(st, ["opt:1"])
    assert sorted(st.player(0).hand) == ["V:1:1000", "V:4:1000"]


def _ra_trigger(cid):
    for leader, mine, foe_life, played in (("VL:5000:Revolutionary Army", 3, 3, True), ("VL:5000:Revolutionary Army", 3, 4, False), (LEADER, 3, 3, False)):
        st = match(_me(leader, life=[cid, *["V:1:1000"] * (mine - 1)]), _foe(("a", "V:9:9000"), life=["V:1:1000"] * foe_life), turn_seat=1)
        attack_unblocked(st, 1, "a", "leader")
        if st.phase == "trigger":
            act(st, 0, {"type": "trigger", "accept": True})
        _run(st)
        assert (cid in [c.card_id for c in st.player(0).characters]) is played, (leader, mine, foe_life)


def test_eb06_052_ushiano():
    _ra_trigger("EB06-052")
    st = match(_me(LEADER, chars=[ch("u", "EB06-052", rested=True)]), _foe())
    _ko_by_battle(st, "u")
    _run(st)
    assert len(st.player(0).life) == 5


def test_eb06_055_mihawk():
    trig = "EB06-052"
    st = match(_me(LEADER, "EB06-055", trig, trig, trig), _foe())
    play(st, 0, "EB06-055")
    _run(st)
    assert len(st.player(0).hand) == 6
    st = match(_me(LEADER, "EB06-055", trig, trig), _foe())
    play(st, 0, "EB06-055")
    _run(st)
    assert len(st.player(0).hand) == 2
    foe = _foe(("a", "V:9:9000"), ("s", "V:7:7000:::Slash"), ("t", "V:6:6000:::Strike"), ("u", "V:5:5000:::Strike"))
    for opt, options in (("opt:0", ["s"]), ("opt:1", ["u"])):
        st = match(_me(LEADER, life=["EB06-055"]), player(1, OPP, characters=list(foe.characters)), turn_seat=1)
        st.player(1).characters[0].rested = False
        attack_unblocked(st, 1, "a", "leader")
        act(st, 0, {"type": "trigger", "accept": True})
        _to_choice(st)
        choose(st, 0, opt)
        assert st.pending_choice.options == options


def test_eb06_056_jiron():
    _ra_trigger("EB06-056")
    st = match(_me(LEADER, chars=[ch("j", "EB06-056")]), _foe(("x", "V:5:5000")))
    act(st, 0, {"type": "attack", "attacker_iid": "j", "target_iid": "leader"})
    _run(st, ["x"])
    assert power(st, 1, "x") == 2000 and len(st.player(0).life) == 3


def test_eb06_058_dragon():
    for leader, don, life in (("VL:5000::Monkey.D.Luffy", 3, 3), ("VL:5000:Revolutionary Army", 3, 3), (LEADER, 0, 4)):
        st = match(_me(leader, "EB06-058"), _foe())
        play(st, 0, "EB06-058")
        _run(st, ["count:3"])
        assert st.player(0).leader_don == don and len(st.player(1).life) == life, leader
        assert "rush_character" in keywords(st, 0, st.player(0).characters[0].iid)
