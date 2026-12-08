"""OP-12 red and green cards (OP12-001 to OP12-039) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    catalog,
    ch,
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
    _counter,
    _drain,
    _ids,
    _inst,
    _ko_by_battle,
    _options,
    _pick,
    _search_options,
    _search_pick,
    _to_choice,
)

LEADER = "VL:5000"
OPP = "VL:5000"
RAY = "OP12-001"
ZORO_L = "OP12-020"
EV = "VE:1:x"
SLASH_L = "VL:5000:x:x:Slash"


def _attack(st, attacker, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def _iid(st, cid, seat=0):
    return next(c.iid for c in st.player(seat).characters if c.card_id == cid)


def test_all_op12_001_039_ready():
    for n in range(1, 40):
        assert ready(f"OP12-{n:03d}"), n


def test_op12_001_rayleigh():
    from battle.engine import validate_battle_deck

    ok = {"OP12-004": 4, "OP12-016": 4, "OP12-018": 4, "OP12-019": 4, "OP12-003": 4, "OP12-006": 4, "OP12-007": 4, "OP12-009": 4,
          "OP12-012": 4, "OP12-013": 4, "OP12-014": 4, "OP12-015": 4, "OP12-017": 2}
    assert sum(ok.values()) == 50
    assert validate_battle_deck(RAY, ok, catalog) is None
    assert validate_battle_deck(RAY, dict(ok, **{"OP12-017": 1, "OP12-002": 1}), catalog)
    st = match(player(0, RAY, hand=[EV, EV], characters=[ch("a", "V:2:4000"), ch("b", "V:2:5000")]), player(1, OPP))
    assert _activate(st, "leader")
    _to_choice(st)
    _pick(st, ["a"])
    assert power(st, 0, "a") == 6000 and len(st.player(0).hand) == 2
    assert not _activate(st, "leader")
    st = match(player(0, RAY, hand=[EV, "V:1:1000"], characters=[ch("a", "V:2:4000")]), player(1, OPP))
    _activate(st, "leader")
    _drain(st)
    assert power(st, 0, "a") == 4000


def test_op12_003_crocus():
    st = match(player(0, LEADER, hand=[EV, EV, "V:2:3000", "V:2:4000"], characters=[ch("c", "OP12-003", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "c")
    _to_choice(st)
    for _ in range(4):
        if st.pending_choice is None:
            break
        opts = _options(st)
        if any("V:2:3000" in o for o in opts):
            assert not any("V:2:4000" in o for o in opts)
        _pick(st, [o for o in opts if "V:2:3000" in o] or opts[:1])
    assert "V:2:3000" in _cids(st, 0)


def test_op12_004_oden():
    st = match(player(0, LEADER, hand=[EV, EV], characters=[ch("o", "OP12-004")]), player(1, OPP))
    assert _activate(st, "o")
    _drain(st)
    assert power(st, 0, "o") == 5000 and not _activate(st, "o")


def test_op12_006_shakuyaku():
    deck = ["OP13-118", "OP12-016", "OP12-037", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP12-006")
    _to_choice(st)
    assert _search_options(st) == ["OP12-016", "OP13-118"]
    _search_pick(st, ["OP13-118"])
    assert "OP13-118" in st.player(0).hand


def test_op12_007_shanks():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("r", "OP12-012", summoning_sick=True),
                                                                        ch("n", "V:1:1000", summoning_sick=True)]), player(1, OPP))
    play(st, 0, "OP12-007")
    _to_choice(st)
    assert _options(st) == ["r"]
    _pick(st, ["r"])
    assert "rush" in keywords(st, 0, "r")


def test_op12_008_shanks():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("s", "OP12-008")]), player(1, OPP), turn_seat=1)
    assert "blocker" in keywords(st, 0, "s")
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert power(st, 1, "leader") == 3000 and st.player(0).hand == []


def test_op12_009_jinbe():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP12-009", EV, EV]), player(1, OPP))
    play(st, 0, "OP12-009")
    _drain(st)
    j = _iid(st, "OP12-009")
    assert "rush" in keywords(st, 0, j) and power(st, 0, j) == 5000
    st.turn_seat = 1
    assert power(st, 0, j) == 5000


def test_op12_012_buggy():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("s", "OP12-007"), ch("n", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP12-012")
    _to_choice(st)
    assert _options(st) == ["s"]
    _pick(st, ["s"])
    st.turn_seat = 1
    assert "blocker" in keywords(st, 0, "s")


def test_op12_013_hatchan():
    st = match(player(0, LEADER, don_rested=2, don_given=2, hand=[EV, EV], characters=[ch("h", "OP12-013")]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 2 and _inst(st, 0, "h").rested


def test_op12_014_hancock():
    deck = ["OP12-016", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=deck), player(1, OPP))
    play(st, 0, "OP12-014")
    _search_pick(st, ["OP12-016"])
    assert "OP12-016" in st.player(0).hand
    st = match(player(0, LEADER, don_rested=2, don_given=4, characters=[ch("h", "OP12-014", don_attached=2)]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 2 and _ids(st, 0) == []


def test_op12_015_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "OP12-015"), ch("o", "V:1:1000", don_attached=1)], ), player(1, OPP))
    st.player(0).leader_don = 1
    assert power(st, 0, "l") == 6000
    st.player(0).leader_don = 0
    assert power(st, 0, "l") == 4000
    st = match(player(0, LEADER, don_active=4, don_rested=1, don_given=5, hand=["OP12-015", EV, EV, "V:2:3000"]), player(1, OPP))
    play(st, 0, "OP12-015")
    _pick(st, ["hand:0:V:2:3000", "leader"])
    assert "V:2:3000" in _cids(st, 0) and st.player(0).leader_don == 1


def test_op12_016_event():
    st = match(player(0, RAY, don_active=2, don_given=2, hand=["OP12-016"]),
               player(1, OPP, characters=[ch("b", "OP13-089")]))
    play(st, 0, "OP12-016")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 2
    _attack(st, "leader")
    assert not any(a["type"] == "block" and a.get("blocker_iid") == "b" for a in legal_actions(st, 1, catalog))
    st = match(player(0, RAY, don_active=1, don_given=1, hand=["OP12-016"]), player(1, OPP))
    play(st, 0, "OP12-016")
    _drain(st)
    assert st.player(0).leader_don == 0 and st.player(0).don_active == 1
    st = match(player(0, RAY, hand=["OP12-016"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-016")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op12_017_event():
    deck = ["V:3:5000", "V:2:2000", "OP12-018", "OP14-021", "V:1:1000"]
    st = match(player(0, RAY, don_active=1, don_given=1, deck=deck), player(1, OPP))
    st.player(0).hand = ["OP12-017"]
    play(st, 0, "OP12-017")
    _pick(st, ["leader"])
    opts = _search_options(st)
    assert "V:3:5000" in opts and "OP12-018" in opts and "V:2:2000" not in opts
    assert "OP14-021" not in opts


def test_op12_018_event():
    st = match(player(0, RAY, don_active=1, don_given=1, hand=["OP12-018"]),
               player(1, OPP, characters=[ch("x", "V:3:5000")]), turn_seat=1)
    _counter(st, "OP12-018")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000 and power(st, 1, "x") == 4000 and st.player(0).don_rested == 1
    st = match(player(0, RAY, hand=["OP12-018"]), player(1, OPP, characters=[ch("x", "V:3:5000")]), turn_seat=1)
    _counter(st, "OP12-018")
    _drain(st)
    assert power(st, 1, "x") == 5000


def test_op12_019_event():
    st = match(player(0, RAY, don_active=1, don_given=1, hand=["OP12-019"]), player(1, OPP))
    play(st, 0, "OP12-019")
    _pick(st, ["leader", "leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, RAY, hand=["OP12-019"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-019")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000


def test_op12_020_zoro_leader():
    st = match(player(0, ZORO_L, don_active=3, don_given=3), player(1, OPP, characters=[ch("x", "V:8:1000", rested=True),
                                                                                       ch("y", "V:7:1000", rested=True)]))
    st.player(0).leader_don = 3
    st.player(0).don_active = 0
    assert not _activate(st, "leader")
    attack_unblocked(st, 0, "leader", "x")
    _drain(st)
    assert st.player(0).leader_rested
    assert _activate(st, "leader")
    _drain(st)
    assert not st.player(0).leader_rested
    from battle.engine import apply_action

    assert not apply_action(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "y"}, catalog).get("ok")
    assert not st.player(0).leader_rested
    assert not _activate(st, "leader")


def test_op12_021_ipponmatsu():
    st = match(player(0, SLASH_L, don_rested=6, don_given=6, characters=[ch("i", "OP12-021")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP16-036"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "i")
    play(st, 1, "OP16-036")
    _drain(st)
    assert not _inst(st, 0, "i").rested
    st = match(player(0, SLASH_L, don_rested=5, don_given=5, characters=[ch("i", "OP12-021")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP16-036"]), turn_seat=1)
    play(st, 1, "OP16-036")
    _pick(st, ["i"])
    assert _inst(st, 0, "i").rested


def test_op12_022_inuarashi():
    st = match(player(0, LEADER, characters=[ch("i", "OP12-022")]), player(1, OPP, characters=[ch("x", "V:5:5000", rested=True)]))
    assert _activate(st, "i")
    _pick(st, ["x"])
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert _inst(st, 1, "x").rested


def test_op12_024_gyukimaru():
    st = match(player(0, LEADER, characters=[ch("g", "OP12-024")]), player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _drain(st)
    assert _ids(st, 0) == ["g"]
    st = match(player(0, LEADER, characters=[ch("g", "OP12-024", rested=True)]), player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]),
               turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["g"])
    assert _ids(st, 0) == []
    st = match(player(0, LEADER, characters=[ch("g", "OP12-024", don_attached=3)]),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("y", "V:7:7000")]))
    _attack(st, "g")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_op12_026_kuina():
    st = match(player(0, "OP12-020", don_rested=3, don_given=3, characters=[ch("k", "OP12-026")]),
               player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    assert _activate(st, "k")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and st.player(0).leader_don == 3
    st = match(player(0, LEADER, don_rested=3, don_given=3, characters=[ch("k", "OP12-026")]), player(1, OPP))
    _activate(st, "k")
    _drain(st)
    assert st.player(0).leader_don == 0


def test_op12_027_koushirou():
    st = match(player(0, LEADER, characters=[ch("k", "OP12-027"), ch("s", "V:5:5000:x:x:Slash")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "k")
    play(st, 1, "OP15-100")
    _pick(st, ["s"])
    assert "s" in _ids(st, 0) and _inst(st, 0, "k").rested
    st = match(player(0, LEADER, characters=[ch("k", "OP12-027"), ch("s", "V:5:5000")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["s"])
    assert "s" not in _ids(st, 0)


def test_op12_028_hiyori():
    deck = ["V:2:2000:x:x:Slash", "OP12-037", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, "OP12-020", don_active=1, don_given=1, deck=deck, characters=[ch("h", "OP12-028")]), player(1, OPP))
    assert _activate(st, "h")
    _drain(st)
    assert sorted(_search_options(st)) == ["OP12-037", "V:2:2000:x:x:Slash"]


def test_op12_029_kouzaburou():
    st = match(player(0, LEADER, don_active=3, don_given=3),
               player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:1:1000"), ch("z", "V:3:3000")]))
    play(st, 0, "OP12-029")
    _to_choice(st)
    assert sorted(_options(st)) == ["x", "y"]
    _pick(st, ["y", "y"])
    assert _ids(st, 1) == ["x", "z"]


def test_op12_030_mihawk():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP12-030", "V:7:7000", "V:6:6000"]), player(1, OPP))
    play(st, 0, "OP12-030")
    _drain(st)
    assert st.player(0).don_active == 6
    plays = [a for a in legal_actions(st, 0, catalog) if a["type"] == "play_card"]
    assert [a["card_id"] for a in plays] == ["V:6:6000"]


def test_op12_031_tashigi():
    st = match(player(0, "OP12-020", don_active=5, don_rested=3, don_given=8),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("y", "V:7:7000")]))
    play(st, 0, "OP12-031")
    _drain(st)
    assert _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested and st.player(0).leader_don == 3


def test_op12_033_helmeppo():
    st = match(player(0, LEADER, characters=[ch("h", "OP12-033")]), player(1, OPP, characters=[ch("x", "V:5:5000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "h"})
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op12_034_perona():
    deck = ["V:2:2000:x:x:Slash", "V:2:2000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, SLASH_L, don_active=1, don_given=1, deck=deck), player(1, OPP))
    play(st, 0, "OP12-034")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:x:x:Slash"]
    st = match(player(0, "OP14-020", don_active=1, don_given=1, deck=deck, life=["V:1:1000"]), player(1, OPP))
    if catalog("OP14-020").get("colors") == ["綠"]:
        play(st, 0, "OP12-034")
        _to_choice(st)
        assert st.pending_search is None


def test_op12_036_zoro():
    st = match(player(0, SLASH_L, characters=[ch("z", "OP12-036", rested=True)]), player(1, OPP))
    assert power(st, 0, "z") == 6000
    st.turn_seat = 1
    st.player(1).characters.append(ch("atk", "V:9:20000:x:x:Slash"))
    act(st, 1, {"type": "attack", "attacker_iid": "atk", "target_iid": "z"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    _drain(st)
    assert "z" in _ids(st, 0)
    st = match(player(0, SLASH_L, characters=[ch("z", "OP12-036", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "z")
    _drain(st)
    assert "z" not in _ids(st, 0)
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["OP12-015", EV, EV, "OP12-036"]), player(1, OPP))
    play(st, 0, "OP12-015")
    _to_choice(st)
    assert st.pending_choice is None or not any("OP12-036" in o for o in _options(st))


def test_op12_037_event():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP12-037"]),
               player(1, OPP, don_active=2, don_given=2, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP12-037")
    _pick(st, ["don", "x", "don"])
    assert _inst(st, 1, "x").rested and st.player(1).don_active == 1
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP12-037"]), player(1, OPP), turn_seat=1)
    _counter(st, "OP12-037")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_op12_038_event():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP12-038"]),
               player(1, OPP, characters=[ch("x", "V:4:4000", rested=True), ch("y", "V:3:3000", rested=True), ch("z", "V:4:4000"),
                                          ch("w", "V:5:5000", rested=True)]))
    play(st, 0, "OP12-038")
    _pick(st, ["x", "y"])
    assert sorted(_ids(st, 1)) == ["w", "z"]


def test_op12_039_event():
    st = match(player(0, "OP12-020", don_active=3, don_given=3, hand=["OP12-039"]), player(1, OPP))
    st.player(0).leader_rested = True
    play(st, 0, "OP12-039")
    _drain(st)
    assert not st.player(0).leader_rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP12-039")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_op12_002_vanilla():
    assert ready("OP12-002")


def test_op12_005_vanilla():
    assert ready("OP12-005")


def test_op12_010_vanilla():
    assert ready("OP12-010")


def test_op12_011_vanilla():
    assert ready("OP12-011")


def test_op12_023_vanilla():
    assert ready("OP12-023")


def test_op12_025_vanilla():
    assert ready("OP12-025")


def test_op12_032_vanilla():
    assert ready("OP12-032")


def test_op12_035_vanilla():
    assert ready("OP12-035")
