"""PRB-02 new cards (PRB02-001 to PRB02-018) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    catalog,
    ch,
    keywords,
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
    _inst,
    _ko_by_battle,
    _options,
    _pick,
    _search_options,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
MONO = "OP14-020"


def _attack(st, attacker, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def _iid(st, cid, seat=0):
    return next(c.iid for c in st.player(seat).characters if c.card_id == cid)


def test_all_prb02_ready():
    for n in range(1, 19):
        assert ready(f"PRB02-{n:03d}"), n


def test_prb02_001_koby():
    st = match(player(0, "VL:5000:Navy", characters=[ch("k", "PRB02-001")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "k") == 6000
    st = match(player(0, LEADER, characters=[ch("k", "PRB02-001")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "k") == 5000
    st = match(player(0, LEADER, hand=["V:1:1000"] * 6, deck=["V:1:1000"] * 3, characters=[ch("k", "PRB02-001")]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:3:4000")]))
    _attack(st, "k")
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and len(st.player(0).hand) == 7
    st = match(player(0, LEADER, hand=["V:1:1000"] * 7, deck=["V:1:1000"] * 3, characters=[ch("k", "PRB02-001")]), player(1, OPP))
    _attack(st, "k")
    _drain(st)
    assert len(st.player(0).hand) == 7


def test_prb02_002_law():
    st = match(player(0, LEADER, characters=[ch("l", "PRB02-002")]),
               player(1, OPP, don_active=12, don_given=12, hand=["OP15-100", "OP15-100"]), turn_seat=1)
    st.player(0).characters[0].card_id = "PRB02-002"
    play(st, 1, "OP15-100")
    _pick(st, ["l"])
    assert _ids(st, 0) == ["l"] and power(st, 0, "l") == 5000
    play(st, 1, "OP15-100")
    _pick(st, ["l"])
    assert _ids(st, 0) == []
    st = match(player(0, LEADER, characters=[ch("l", "PRB02-002")]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    _attack(st, "l")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_prb02_003_lucky_roux():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["PRB02-003", "V:5:6000", "V:2:5000"], deck=["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "PRB02-003")
    _to_choice(st)
    assert _options(st) == ["hand:0:V:5:6000"]
    _drain(st)
    assert st.player(0).trash == ["V:5:6000"] and len(st.player(0).hand) == 3
    assert "blocker" in keywords(st, 0, _iid(st, "PRB02-003"))


def test_prb02_004_bonney():
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("b", "PRB02-004")]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "b")
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _drain(st)
    assert st.player(0).don_active == 1


def test_prb02_005_luffy():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, don_active=0, don_given=7, don_rested=7))
    play(st, 0, "PRB02-005")
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    p = st.player(1)
    assert st.turn_seat == 1 and p.don_rested == 1 and p.don_active == 8
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, don_active=0, don_given=8, don_rested=8))
    play(st, 0, "PRB02-005")
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(1).don_rested == 0
    st = match(player(0, MONO, don_active=4, don_given=4), player(1, OPP, don_given=5, don_rested=5))
    play(st, 0, "PRB02-005")
    _drain(st)
    assert st.player(1).rest_don_at_main_start == 0


def test_prb02_006_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "PRB02-006"), ch("o", "V:1:1000")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP16-036"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "z")
    play(st, 1, "OP16-036")
    _pick(st, ["z"])
    _drain(st)
    assert not _inst(st, 0, "z").rested and _inst(st, 0, "o").rested


def test_prb02_007_jinbe():
    deck = ["OP13-080", "V:1:1000", "PRB02-007", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=4, don_given=4, deck=deck), player(1, OPP))
    play(st, 0, "PRB02-007")
    _to_choice(st)
    assert _search_options(st) == [] or "PRB02-007" not in _search_options(st)
    st = match(player(0, LEADER, characters=[ch("j", "PRB02-007")]), player(1, OPP, characters=[ch("x", "V:1:1000"), ch("y", "V:2:2000")]))
    _attack(st, "j")
    _to_choice(st)
    assert sorted(_options(st)) == ["j", "x"] or sorted(_options(st)) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and st.player(1).deck[-1] == "V:1:1000"


def test_prb02_008_marco():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 3, characters=[ch("m", "PRB02-008")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "m")
    play(st, 1, "OP15-100")
    _pick(st, ["m"])
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_prb02_009_mr3():
    st = match(player(0, LEADER, deck=["V:1:1000"] * 3, characters=[ch("m", "PRB02-009")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP17-038"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "m")
    play(st, 1, "OP17-038")
    _pick(st, ["m"])
    _drain(st)
    assert _ids(st, 0) == [] and len(st.player(0).hand) == 2
    st = match(player(0, LEADER, deck=["V:1:1000"] * 3, characters=[ch("m", "PRB02-009")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP16-036"]), turn_seat=1)
    play(st, 1, "OP16-036")
    _pick(st, ["m"])
    _drain(st)
    assert _ids(st, 0) == [] and len(st.player(0).hand) == 2


def test_prb02_010_pudding():
    big = "V:6:7000:Big Mom Pirates"
    st = match(player(0, "VL:5000:Big Mom Pirates", don_active=9, don_given=9, hand=["PRB02-010", big, "V:6:9000:Big Mom Pirates"],
                      deck=["V:1:1000"] * 3), player(1, OPP, don_given=6, don_rested=6))
    play(st, 0, "PRB02-010")
    _to_choice(st)
    while st.pending_choice is not None and "don" in str(st.pending_choice.options):
        _drain(st)
    _drain(st)
    assert big in _cids(st, 0) and st.player(0).don_given == 7
    st = match(player(0, "VL:5000:Big Mom Pirates", don_active=9, don_given=9, hand=["PRB02-010"], deck=["V:1:1000"] * 3),
               player(1, OPP, don_given=5, don_rested=5))
    play(st, 0, "PRB02-010")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_given == 9


def test_prb02_011_doflamingo():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "PRB02-011")
    _drain(st)
    assert st.player(0).don_given == 6 and st.player(0).don_rested == 6
    assert "blocker" in keywords(st, 0, _iid(st, "PRB02-011"))
    st = match(player(0, "OP14-060", don_active=5, don_given=5), player(1, OPP))
    play(st, 0, "PRB02-011")
    _drain(st)
    assert st.player(0).don_given == 5


def test_prb02_012_nami():
    deck = ["OP13-001", "PRB02-012", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=deck), player(1, OPP))
    play(st, 0, "PRB02-012")
    _to_choice(st)
    opts = _search_options(st)
    assert "PRB02-012" not in opts
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "PRB02-012")
    _drain(st)
    assert "PRB02-012" in _cids(st, 0)


def test_prb02_013_moria():
    st = match(player(0, "VL:5000:Thriller Bark Pirates", don_active=6, don_given=7, don_rested=1, trash=["V:4:5000", "V:5:6000"]),
               player(1, OPP))
    play(st, 0, "PRB02-013")
    _to_choice(st)
    assert _options(st) == ["trash:0:V:4:5000"]
    _pick(st, ["trash:0:V:4:5000", "leader"])
    played = next(c for c in st.player(0).characters if c.card_id == "V:4:5000")
    assert played.rested and st.player(0).leader_don == 1
    st = match(player(0, LEADER, don_active=6, don_given=6, trash=["V:4:5000"]), player(1, OPP))
    play(st, 0, "PRB02-013")
    _drain(st)
    assert _cids(st, 0) == ["PRB02-013"]


def test_prb02_014_sabo():
    from battle.engine import effective_play_cost

    st = match(player(0, LEADER, hand=["PRB02-014"], trash=["V:1:1000"] * 14), player(1, OPP))
    assert effective_play_cost(st, 0, "PRB02-014", catalog) == 6
    st.player(0).trash.append("V:1:1000")
    assert effective_play_cost(st, 0, "PRB02-014", catalog) == 3


def test_prb02_015_shiryu():
    from battle.engine import effective_character_cost

    st = match(player(0, "VL:5000:Blackbeard Pirates", characters=[ch("s", "PRB02-015")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "s") and effective_character_cost(st, 0, _inst(st, 0, "s"), catalog) == 8
    st = match(player(0, LEADER, characters=[ch("s", "PRB02-015")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "s") and effective_character_cost(st, 0, _inst(st, 0, "s"), catalog) == 4
    st = match(player(0, "VL:5000:Blackbeard Pirates", characters=[ch("s", "PRB02-015", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    _ko_by_battle(st, "s")
    _pick(st, ["x"])
    assert "x" not in _ids(st, 1)


def test_prb02_016_otama():
    st = match(player(0, LEADER, life=["V:1:1000", "V:2:2000"], characters=[ch("o", "PRB02-016")]), player(1, OPP))
    assert _activate(st, "o")
    _pick(st, ["life:bottom", "leader"])
    assert _inst(st, 0, "o").rested and st.player(0).hand == ["V:2:2000"] and power(st, 0, "leader") == 8000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "PRB02-016")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_prb02_017_hancock():
    trig = "PRB02-012"
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["PRB02-017", trig]),
               player(1, OPP, leader_rested=True, characters=[ch("l", "OP13-118"), ch("x", "V:4:4000")]))
    play(st, 0, "PRB02-017")
    _to_choice(st)
    _pick(st, [f"hand:0:{trig}"])
    st2 = st
    assert trig in st2.player(0).trash
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["PRB02-017", trig]),
               player(1, OPP, characters=[ch("l", "OP13-118"), ch("x", "V:4:4000")]))
    play(st, 0, "PRB02-017")
    for _ in range(6):
        _to_choice(st)
        if st.pending_choice is None:
            break
        opts = _options(st)
        if any(o.startswith("hand:") for o in opts):
            act(st, 0, {"type": "select_choice", "target_iid": opts[0]})
        else:
            assert sorted(opts) == ["x"]
            act(st, 0, {"type": "select_choice", "target_iid": "x"})
    assert "x" in st.player(1).deny_attack_until_opp_end_iids
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    take_trigger(st, 0, "PRB02-017")
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def test_prb02_018_ace():
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"], life_face=[True], hand=["PRB02-018", "OP18-036"],
                      trash=["OP16-052", "V:2:2000:x:Sabo", "OP13-120"]), player(1, OPP))
    play(st, 0, "PRB02-018")
    _to_choice(st)
    assert sorted(_options(st)) == ["hand:0:OP18-036", "trash:0:OP16-052", "trash:1:V:2:2000:x:Sabo"]
    _pick(st, ["trash:0:OP16-052"])
    assert "OP16-052" in _cids(st, 0)
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"], life_face=[False], trash=["OP16-052"]), player(1, OPP))
    play(st, 0, "PRB02-018")
    _drain(st)
    assert _cids(st, 0) == ["PRB02-018"]
