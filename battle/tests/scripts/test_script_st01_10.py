"""ST-01 to ST-10 cards run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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
    _inst,
    _options,
    _pick,
    _search_pick,
    _to_choice,
)
from test_script_st11_20 import _look_keep
from test_script_st21_38_a import _opp_effect_ko

from battle.engine import effective_character_cost

LEADER = "VL:5000"
OPP = "VL:5000"
SHC = "Straw Hat Crew"
VANILLA = {
    "ST01-003", "ST01-008", "ST01-009", "ST01-010", "ST02-002", "ST02-006", "ST02-011", "ST02-012", "ST03-002", "ST03-006",
    "ST03-011", "ST03-012", "ST04-007", "ST04-009", "ST04-012", "ST04-013", "ST05-007", "ST05-012", "ST05-013", "ST05-015",
    "ST06-003", "ST06-009", "ST06-011", "ST06-013", "ST07-002", "ST07-006", "ST07-012", "ST07-014", "ST08-003", "ST08-010",
    "ST08-011", "ST08-012", "ST09-003", "ST09-006", "ST09-011", "ST09-013",
}


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _opp_attacks(st, target="leader", attacker="leader"):
    st.turn_seat = 1
    st.player(1).leader_don = max(1, st.player(1).leader_don)
    act(st, 1, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def _don_total(st, seat):
    p = st.player(seat)
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def test_all_st01_10_ready():
    tops = {1: 17, 2: 17, 3: 17, 4: 17, 5: 17, 6: 17, 7: 17, 8: 15, 9: 15, 10: 17}
    for set_n, top in tops.items():
        for n in range(1, top + 1):
            assert ready(f"ST{set_n:02d}-{n:03d}"), (set_n, n)


def test_st01_st09_vanilla():
    for cid in VANILLA:
        assert ready(cid)


def test_st01_003_vanilla():
    assert ready("ST01-003")


def test_st01_008_vanilla():
    assert ready("ST01-008")


def test_st01_009_vanilla():
    assert ready("ST01-009")


def test_st01_010_vanilla():
    assert ready("ST01-010")


def test_st02_002_vanilla():
    assert ready("ST02-002")


def test_st02_006_vanilla():
    assert ready("ST02-006")


def test_st02_011_vanilla():
    assert ready("ST02-011")


def test_st02_012_vanilla():
    assert ready("ST02-012")


def test_st03_002_vanilla():
    assert ready("ST03-002")


def test_st03_006_vanilla():
    assert ready("ST03-006")


def test_st03_011_vanilla():
    assert ready("ST03-011")


def test_st03_012_vanilla():
    assert ready("ST03-012")


def test_st04_007_vanilla():
    assert ready("ST04-007")


def test_st04_009_vanilla():
    assert ready("ST04-009")


def test_st04_012_vanilla():
    assert ready("ST04-012")


def test_st04_013_vanilla():
    assert ready("ST04-013")


def test_st05_007_vanilla():
    assert ready("ST05-007")


def test_st05_012_vanilla():
    assert ready("ST05-012")


def test_st05_013_vanilla():
    assert ready("ST05-013")


def test_st05_015_vanilla():
    assert ready("ST05-015")


def test_st06_003_vanilla():
    assert ready("ST06-003")


def test_st06_009_vanilla():
    assert ready("ST06-009")


def test_st06_011_vanilla():
    assert ready("ST06-011")


def test_st06_013_vanilla():
    assert ready("ST06-013")


def test_st07_002_vanilla():
    assert ready("ST07-002")


def test_st07_006_vanilla():
    assert ready("ST07-006")


def test_st07_012_vanilla():
    assert ready("ST07-012")


def test_st07_014_vanilla():
    assert ready("ST07-014")


def test_st08_003_vanilla():
    assert ready("ST08-003")


def test_st08_010_vanilla():
    assert ready("ST08-010")


def test_st08_011_vanilla():
    assert ready("ST08-011")


def test_st08_012_vanilla():
    assert ready("ST08-012")


def test_st09_003_vanilla():
    assert ready("ST09-003")


def test_st09_006_vanilla():
    assert ready("ST09-006")


def test_st09_011_vanilla():
    assert ready("ST09-011")


def test_st09_013_vanilla():
    assert ready("ST09-013")


def _blocker_ok(st):
    return any(a["type"] == "block" and a.get("blocker_iid") for a in legal_actions(st, 1, catalog))


# ================================================================ ST-01
def test_st01_001_luffy_leader():
    st = match(player(0, "ST01-001", don_rested=2, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "activate_main" and a.get("source_iid") == "leader"]
    act(st, 0, acts[0])
    _pick(st, ["a"])
    assert _inst(st, 0, "a").don_attached == 1 and st.player(0).don_rested == 1
    assert not any(a["type"] == "activate_main" and a.get("source_iid") == "leader" for a in legal_actions(st, 0, catalog))


def test_st01_002_usopp():
    st = match(player(0, LEADER, characters=[ch("u", "ST01-002", don_attached=2)]),
               player(1, OPP, characters=[ch("b", "ST05-004")]))
    _attack(st, "u")
    _drain(st)
    assert not _blocker_ok(st)
    st = match(player(0, LEADER, characters=[ch("u", "ST01-002", don_attached=2)]),
               player(1, OPP, characters=[ch("b", "ST21-007")]))
    _attack(st, "u")
    _drain(st)
    assert _blocker_ok(st)
    st = match(player(0, LEADER, characters=[ch("u", "ST01-002", don_attached=1)]),
               player(1, OPP, characters=[ch("b", "ST05-004")]))
    _attack(st, "u")
    _drain(st)
    assert _blocker_ok(st)
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST01-002")
    _drain(st)
    assert "ST01-002" in _cids(st, 0)


def test_st01_004_sanji():
    st = match(player(0, LEADER, characters=[ch("s", "ST01-004", don_attached=2, summoning_sick=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "s")
    st = match(player(0, LEADER, characters=[ch("s", "ST01-004", don_attached=1)]), player(1, OPP))
    assert "rush" not in keywords(st, 0, "s")


def test_st01_005_jinbe():
    st = match(player(0, LEADER, characters=[ch("j", "ST01-005", don_attached=1), ch("a", "V:1:1000")]), player(1, OPP))
    _attack(st, "j")
    _to_choice(st)
    assert "j" not in _options(st)
    _pick(st, ["a"])
    assert power(st, 0, "a") == 2000


def test_st01_006_chopper():
    st = match(player(0, LEADER, characters=[ch("c", "ST01-006")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_st01_007_nami():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("n", "ST01-007")]), player(1, OPP))
    assert _activate(st, "n")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1


def test_st01_011_brook():
    st = match(player(0, LEADER, don_active=2, don_rested=2), player(1, OPP))
    play(st, 0, "ST01-011")
    _pick(st, ["leader"])
    _drain(st)
    assert st.player(0).leader_don == 2


def test_st01_012_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "ST01-012", don_attached=2, summoning_sick=True)]),
               player(1, OPP, characters=[ch("b", "ST21-007")]))
    assert "rush" in keywords(st, 0, "l")
    _attack(st, "l")
    _drain(st)
    assert not _blocker_ok(st)


def test_st01_013_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "ST01-013", don_attached=1)]), player(1, OPP))
    assert power(st, 0, "z") == 7000


def test_st01_014_guard_point():
    st = match(player(0, LEADER, don_active=1, hand=["ST01-014"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST01-014")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST01-014")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 6000


def test_st01_015_jet_pistol():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:5:7000")]))
    play(st, 0, "ST01-015")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "ST01-015")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st01_016_diable_jambe():
    st = match(player(0, LEADER, don_active=1, characters=[ch("s", f"V:2:5000:{SHC}"), ch("o", "V:2:5000")]),
               player(1, OPP, characters=[ch("b", "ST21-007")]))
    play(st, 0, "ST01-016")
    _to_choice(st)
    assert "o" not in _options(st)
    _pick(st, ["s"])
    _attack(st, "s")
    _drain(st)
    assert not _blocker_ok(st)
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("b", "ST21-007"), ch("x", "V:2:2000")]))
    take_trigger(st, 0, "ST01-016")
    _to_choice(st)
    assert "x" not in _options(st)
    _pick(st, ["b"])
    assert _cids(st, 1) == ["V:2:2000"]


def test_st01_017_thousand_sunny():
    st = match(player(0, LEADER, stages=[ch("s", "ST01-017")], characters=[ch("a", f"V:1:1000:{SHC}"), ch("o", "V:1:1000")]),
               player(1, OPP))
    assert _activate(st, "s")
    _to_choice(st)
    assert "o" not in _options(st)
    _pick(st, ["a"])
    assert power(st, 0, "a") == 2000 and st.player(0).stages[0].rested


# ================================================================ ST-02
def test_st02_001_kid_leader():
    st = match(player(0, "ST02-001", don_active=3, leader_rested=True, hand=["V:1:1000"]), player(1, OPP))
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "activate_main" and a.get("source_iid") == "leader"]
    act(st, 0, acts[0])
    _pick(st, ["don", "don", "don", "hand:0:V:1:1000"])
    _drain(st)
    assert not st.player(0).leader_rested and st.player(0).don_rested == 3 and not st.player(0).hand


def test_st02_003_urouge():
    st = match(player(0, LEADER, characters=[ch("u", "ST02-003", don_attached=1), ch("a", "V:1:1000"), ch("b", "V:1:1000")]), player(1, OPP))
    assert power(st, 0, "u") == 6000
    st.player(0).characters.pop()
    assert power(st, 0, "u") == 4000


def test_st02_004_bege():
    st = match(player(0, LEADER, characters=[ch("c", "ST02-004")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_st02_005_killer():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True), ch("y", "V:3:3000")]))
    play(st, 0, "ST02-005")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST02-005")
    _drain(st)
    assert "ST02-005" in _cids(st, 0)


def test_st02_007_bonney():
    deck = ["V:1:1000:Supernovas", "V:2:2000", "V:3:3000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, deck=deck, characters=[ch("b", "ST02-007")]), player(1, OPP))
    assert _activate(st, "b")
    _pick(st, ["don"])
    _search_pick(st, ["V:1:1000:Supernovas"])
    assert "V:1:1000:Supernovas" in st.player(0).hand and _inst(st, 0, "b").rested


def test_st02_008_apoo():
    st = match(player(0, LEADER, characters=[ch("a", "ST02-008", don_attached=1)]), player(1, OPP, don_active=2))
    _attack(st, "a")
    _drain(st)
    assert st.player(1).don_rested == 1


def test_st02_009_law():
    st = match(player(0, LEADER, don_active=5, characters=[ch("s", "V:5:5000:Supernovas", rested=True), ch("o", "V:2:2000", rested=True)]),
               player(1, OPP))
    play(st, 0, "ST02-009")
    _to_choice(st)
    assert "o" not in _options(st)
    _pick(st, ["s"])
    assert not _inst(st, 0, "s").rested


def test_st02_010_hawkins():
    st = match(player(0, LEADER, characters=[ch("h", "ST02-010", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    attack_unblocked(st, 0, "h", "x")
    _drain(st)
    assert not _inst(st, 0, "h").rested and not st.player(1).characters
    attack_unblocked(st, 0, "h", "leader")
    _drain(st)
    assert _inst(st, 0, "h").rested
    st = match(player(0, LEADER, characters=[ch("h", "ST02-010")]), player(1, OPP, characters=[ch("x", "V:1:1000", rested=True)]))
    attack_unblocked(st, 0, "h", "x")
    _drain(st)
    assert _inst(st, 0, "h").rested


def test_st02_013_kid():
    st = match(player(0, LEADER, characters=[ch("k", "ST02-013", don_attached=1, rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "k")
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "k").rested


def test_st02_014_drake():
    st = match(player(0, LEADER, characters=[ch("d", "ST02-014", don_attached=1, rested=True), ch("s", "V:1:1000:Supernovas"),
                                              ch("o", "V:1:1000")]), player(1, OPP))
    assert power(st, 0, "s") == 2000 and power(st, 0, "o") == 1000 and power(st, 0, "d") == 7000
    _inst(st, 0, "d").rested = False
    assert power(st, 0, "s") == 1000


def test_st02_015_scalpel():
    st = match(player(0, LEADER, don_active=1, don_rested=2, hand=["ST02-015"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST02-015")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000 and st.player(0).don_active == 1
    st = match(player(0, LEADER, don_rested=3), player(1, OPP))
    take_trigger(st, 0, "ST02-015")
    _drain(st)
    assert st.player(0).don_active == 2


def test_st02_016_repel():
    st = match(player(0, LEADER, don_active=2, don_rested=1, hand=["ST02-016"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST02-016")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).don_active == 1


def test_st02_017_straw_sword():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "ST02-017")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER, hand=["V:2:2000:Supernovas", "V:2:2000"]), player(1, OPP))
    take_trigger(st, 0, "ST02-017")
    _to_choice(st)
    assert all("V:2:2000:Supernovas" in o for o in _options(st) if o.startswith("hand"))
    _pick(st, ["hand:0:V:2:2000:Supernovas"])
    assert "V:2:2000:Supernovas" in _cids(st, 0)


# ================================================================ ST-03
def test_st03_001_crocodile_leader():
    st = match(player(0, "ST03-001", don_active=4), player(1, OPP, characters=[ch("x", "V:5:5000"), ch("y", "V:6:6000")]))
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "activate_main" and a.get("source_iid") == "leader"]
    act(st, 0, acts[0])
    _to_choice(st)
    _pick(st, ["don", "don", "don", "don"])
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert "V:5:5000" in st.player(1).hand and _don_total(st, 0) == 0


def test_st03_003_crocodile():
    st = match(player(0, LEADER, characters=[ch("c", "ST03-003", don_attached=1)]), player(1, OPP, characters=[ch("a", "V:2:3000"), ch("z", "V:3:3000")]))
    assert "blocker" in keywords(st, 0, "c")
    _opp_attacks(st, "leader", "a")
    act(st, 0, {"type": "block", "blocker_iid": "c"})
    _to_choice(st)
    assert "z" not in _options(st)
    _pick(st, ["a"])
    assert st.player(1).deck[-1] == "V:2:3000"


def test_st03_004_moria():
    trash = ["V:4:4000:Thriller Bark Pirates", "V:5:5000:Thriller Bark Pirates", "ST03-004"]
    st = match(player(0, LEADER, don_active=4, trash=list(trash)), player(1, OPP))
    play(st, 0, "ST03-004")
    _to_choice(st)
    opts = _options(st)
    assert any("V:4:4000" in o for o in opts) and not any("V:5:5000" in o or "ST03-004" in o for o in opts)
    _pick(st, [next(o for o in opts if "V:4:4000" in o)])
    assert "V:4:4000:Thriller Bark Pirates" in st.player(0).hand


def test_st03_005_mihawk():
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["V:2:2000", "V:3:3000"] + ["V:1:1000"] * 5,
                      characters=[ch("m", "ST03-005", don_attached=1)]), player(1, OPP))
    _attack(st, "m")
    _pick(st, ["hand:0:V:1:1000", "hand:0:V:1:1000"])
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 2


def test_st03_007_sentomaru():
    deck = ["V:1:1000"] * 3 + ["ST03-012"] + ["V:1:1000"] * 3
    st = match(player(0, LEADER, don_active=2, deck=deck, characters=[ch("s", "ST03-007", don_attached=1)]), player(1, OPP))
    assert _activate(st, "s")
    _pick(st, ["don", "don"])
    _drain(st)
    assert "ST03-012" in _cids(st, 0) and "ST03-012" not in st.player(0).deck
    st = match(player(0, LEADER, don_active=2, characters=[ch("s", "ST03-007")]), player(1, OPP))
    assert not _activate(st, "s")


def test_st03_008_law():
    st = match(player(0, LEADER, characters=[ch("c", "ST03-008")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_st03_009_doflamingo():
    st = match(player(0, LEADER, don_active=7), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "ST03-009")
    _pick(st, ["x"])
    assert "V:7:7000" in st.player(1).hand


def test_st03_010_kuma():
    st = match(player(0, LEADER, don_active=2, deck=["V:1:1000", "V:2:2000", "V:3:3000"] + ["V:4:4000"] * 4), player(1, OPP))
    play(st, 0, "ST03-010")
    _look_keep(st)
    assert len(st.player(0).deck) == 7
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST03-010")
    _look_keep(st)
    assert "ST03-010" in _cids(st, 0)


def test_st03_013_hancock():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST03-013")
    _drain(st)
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_st03_014_teach():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    play(st, 0, "ST03-014")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert "V:3:3000" in st.player(1).hand


def test_st03_015_sables():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    take_trigger(st, 0, "ST03-015")
    _pick(st, ["x"])
    assert "V:7:7000" in st.player(1).hand


def test_st03_016_thrust_pad_cannon():
    st = match(player(0, LEADER, don_active=2, hand=["ST03-016"]), player(1, OPP, characters=[ch("x", "V:3:3000")]), turn_seat=1)
    _counter(st, "ST03-016")
    _pick(st, ["x"])
    assert "V:3:3000" in st.player(1).hand
    st = match(player(0, LEADER, characters=[ch("x", "V:3:3000")]), player(1, OPP))
    take_trigger(st, 0, "ST03-016")
    _pick(st, ["x"])
    assert "V:3:3000" in st.player(0).hand


def test_st03_017_love_love_mellow():
    st = match(player(0, LEADER, don_active=2, hand=["ST03-017", "V:1:1000"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST03-017")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 9000 and len(st.player(0).hand) == 2
    st = match(player(0, LEADER, don_active=2, hand=["ST03-017"] + ["V:1:1000"] * 4), player(1, OPP), turn_seat=1)
    _counter(st, "ST03-017")
    _pick(st, ["leader"])
    _drain(st)
    assert len(st.player(0).hand) == 4


# ================================================================ ST-04
def _leader_act(st):
    acts = [a for a in legal_actions(st, 0, catalog) if a["type"] == "activate_main" and a.get("source_iid") == "leader"]
    if not acts:
        return False
    act(st, 0, acts[0])
    return True


def test_st04_001_kaido_leader():
    st = match(player(0, "ST04-001", don_active=7), player(1, OPP))
    assert _leader_act(st)
    _pick(st, ["don"] * 7)
    _drain(st)
    assert len(st.player(1).life) == 3 and _don_total(st, 0) == 0


def test_st04_002_ulti():
    st = match(player(0, LEADER, don_active=5, hand=["ST04-012", "V:4:4000"]), player(1, OPP))
    play(st, 0, "ST04-002")
    _to_choice(st)
    _pick(st, ["don"])
    _to_choice(st)
    assert not any("V:4:4000" in o for o in _options(st))
    _pick(st, ["hand:0:ST04-012"])
    assert "ST04-012" in _cids(st, 0)


def test_st04_003_kaido():
    st = match(player(0, LEADER, don_active=14), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "ST04-003")
    _pick(st, ["don"] * 5 + ["x"])
    _drain(st)
    k = next(c.iid for c in st.player(0).characters if c.card_id == "ST04-003")
    assert not st.player(1).characters and "rush" in keywords(st, 0, k)


def test_st04_004_king():
    st = match(player(0, LEADER, don_active=7), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "ST04-004")
    _pick(st, ["don", "x"])
    assert not st.player(1).characters


def test_st04_005_queen():
    st = match(player(0, LEADER, don_active=6, deck=["V:2:2000", "V:3:3000"] + ["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "ST04-005")
    _pick(st, ["don", "hand:0:V:2:2000"])
    _drain(st)
    assert st.player(0).hand == ["V:3:3000"]


def test_st04_006_sasaki():
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "ST04-006")
    _pick(st, ["don"])
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_st04_008_jack():
    st = match(player(0, LEADER, don_active=3, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "ST04-008")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert st.player(0).don_active == 1 and _don_total(st, 0) == 4


def test_st04_010_whos_who():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "ST04-010")
    _pick(st, ["don", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST04-010")
    _drain(st)
    assert "ST04-010" in _cids(st, 0)


def test_st04_011_black_maria():
    st = match(player(0, LEADER, characters=[ch("c", "ST04-011")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_st04_014_disaster():
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "ST04-014")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).don_active == 1
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST04-014")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).don_active == 1


def test_st04_015_brachio_bomber():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "ST04-015")
    _pick(st, ["x"])
    _drain(st)
    assert not st.player(1).characters and st.player(0).don_active == 1
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST04-015")
    _drain(st)
    assert st.player(0).don_active == 1


def test_st04_016_blast_breath():
    st = match(player(0, LEADER, don_active=3, hand=["ST04-016"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST04-016")
    _pick(st, ["don", "leader"])
    _drain(st)
    assert power(st, 0, "leader") == 9000 and _don_total(st, 0) == 2


def test_st04_017_onigashima():
    st = match(player(0, "VL:5000:Animal Kingdom Pirates", stages=[ch("s", "ST04-017")]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).don_rested == 1
    st = match(player(0, LEADER + ":Navy", stages=[ch("s", "ST04-017")]), player(1, OPP))
    assert _activate(st, "s")
    _drain(st)
    assert st.player(0).don_rested == 0


# ================================================================ ST-05
def test_st05_001_shanks_leader():
    st = match(player(0, "ST05-001", don_active=3, characters=[ch("f", "V:1:1000:FILM"), ch("o", "V:1:1000")]), player(1, OPP))
    assert _leader_act(st)
    _pick(st, ["don"] * 3)
    _drain(st)
    assert power(st, 0, "f") == 3000 and power(st, 0, "o") == 1000


def test_st05_002_ain():
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "ST05-002")
    _drain(st)
    assert st.player(0).don_rested == 5


def test_st05_003_ann():
    st = match(player(0, LEADER, characters=[ch("c", "ST05-003")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_st05_004_uta():
    st = match(player(0, LEADER, don_active=2, characters=[ch("u", "ST05-004")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _opp_attacks(st, "leader", "x")
    act(st, 0, {"type": "block", "blocker_iid": "u"})
    _pick(st, ["don", "x"])
    assert _inst(st, 1, "x").rested


def test_st05_005_carina():
    st = match(player(0, LEADER, don_active=1, hand=["V:1:1000:FILM", "V:1:1000"], characters=[ch("c", "ST05-005")]),
               player(1, OPP, don_active=3))
    assert _activate(st, "c")
    _to_choice(st)
    assert "hand:1:V:1:1000" not in _options(st)
    _pick(st, ["hand:0:V:1:1000:FILM"])
    _drain(st)
    assert _don_total(st, 0) == 3 and _inst(st, 0, "c").rested
    st = match(player(0, LEADER, don_active=3, hand=["V:1:1000:FILM"], characters=[ch("c", "ST05-005")]), player(1, OPP, don_active=3))
    assert _activate(st, "c")
    _pick(st, ["hand:0:V:1:1000:FILM"])
    _drain(st)
    assert _don_total(st, 0) == 3


def test_st05_006_tesoro():
    st = match(player(0, LEADER, don_active=2, characters=[ch("t", "ST05-006")]), player(1, OPP))
    _attack(st, "t")
    _pick(st, ["don", "don"])
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_st05_008_shiki():
    st = match(player(0, LEADER, don_active=8, characters=[ch("s", "ST05-008", rested=True)]), player(1, OPP))
    st.player(0).don_active = 8
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "s")
    _drain(st)
    assert any(c.iid == "s" for c in st.player(0).characters)
    st = match(player(0, LEADER, don_active=7, characters=[ch("s", "ST05-008", rested=True)]), player(1, OPP))
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "s")
    _drain(st)
    assert not st.player(0).characters


def test_st05_009_scarlet():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST05-009")
    _drain(st)
    assert "ST05-009" in _cids(st, 0)


def test_st05_010_z():
    st = match(player(0, LEADER, don_active=1, characters=[ch("z", "ST05-010")]),
               player(1, OPP, characters=[ch("s", "V:1:1000::Strike:Strike", rested=True), ch("w", "V:1:1000::Wisdom:Wisdom", rested=True)]))
    assert power(st, 0, "z") == 8000
    _attack(st, "z", "s")
    assert power(st, 0, "z") == 11000
    act(st, 1, {"type": "block", "blocker_iid": None})
    st = match(player(0, LEADER, characters=[ch("z", "ST05-010")]),
               player(1, OPP, characters=[ch("w", "V:1:1000::Wisdom:Wisdom", rested=True)]))
    _attack(st, "z", "w")
    assert power(st, 0, "z") == 8000
    st = match(player(0, LEADER, don_active=1, characters=[ch("z", "ST05-010")]), player(1, OPP))
    assert _activate(st, "z")
    _pick(st, ["don"])
    _drain(st)
    assert power(st, 0, "z") == 10000


def test_st05_011_douglas_bullet():
    st = match(player(0, LEADER, don_active=4, characters=[ch("d", "ST05-011")]),
               player(1, OPP, characters=[ch("x", "V:6:6000"), ch("y", "V:5:5000"), ch("z", "V:7:7000")]))
    assert _activate(st, "d")
    _pick(st, ["don"] * 4 + ["x", "y"])
    _drain(st)
    assert _inst(st, 1, "x").rested and _inst(st, 1, "y").rested and not _inst(st, 1, "z").rested
    assert "double_attack" in keywords(st, 0, "d")


def test_st05_014_buena_festa():
    deck = ["ST05-014", "V:1:1000:FILM", "V:2:2000"] + ["V:1:1000"] * 5
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST05-014")
    _drain(st)
    _search_pick(st, ["V:1:1000:FILM"])
    assert "V:1:1000:FILM" in st.player(0).hand and "ST05-014" not in st.player(0).hand


def test_st05_016_imperial_earth_bind():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST05-016")
    _pick(st, ["don", "don", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST05-016")
    _drain(st)
    assert st.player(0).don_active == 1


def test_st05_017_union_armada():
    st = match(player(0, LEADER, don_active=2, hand=["ST05-017"], characters=[ch("f", "V:1:1000:FILM", rested=True), ch("o", "V:1:1000")]),
               player(1, OPP), turn_seat=1)
    _counter(st, "ST05-017", "f")
    _to_choice(st)
    assert "o" not in _options(st)
    _pick(st, ["f"])
    _drain(st)
    assert power(st, 0, "f") == 5000
    if st.phase == "counter":
        act(st, 0, {"type": "pass_counter"})
    _drain(st)
    _inst(st, 0, "f").rested = True
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "f")
    _drain(st)
    assert any(c.iid == "f" for c in st.player(0).characters)
    _opp_effect_ko(st, "f")
    assert any(c.iid == "f" for c in st.player(0).characters)
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST05-017")
    _drain(st)
    assert st.player(0).don_active == 1


# ================================================================ ST-06
def test_st06_001_sakazuki_leader():
    st = match(player(0, "ST06-001", don_active=3, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:2:2000", cost_mod=-2)]))
    assert _leader_act(st)
    _pick(st, ["don", "don", "don", "hand:0:V:1:1000", "x"])
    _drain(st)
    assert not st.player(1).characters


def test_st06_002_koby():
    st = match(player(0, LEADER, don_active=1, hand=["V:1:1000"]), player(1, OPP, characters=[ch("x", "V:1:1000", cost_mod=-1), ch("y", "V:1:1000")]))
    play(st, 0, "ST06-002")
    _pick(st, ["hand:0:V:1:1000"])
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_st06_004_smoker():
    st = match(player(0, LEADER, characters=[ch("s", "ST06-004", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:1:1000", cost_mod=-1)]))
    assert "double_attack" in keywords(st, 0, "s")
    _opp_effect_ko(st, "s")
    assert any(c.iid == "s" for c in st.player(0).characters)
    st = match(player(0, LEADER, characters=[ch("s", "ST06-004", don_attached=1)]), player(1, OPP))
    assert "double_attack" not in keywords(st, 0, "s")


def test_st06_005_sengoku():
    st = match(player(0, LEADER, characters=[ch("s", "ST06-005")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "s")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1


def test_st06_006_tashigi():
    st = match(player(0, LEADER, characters=[ch("t", "ST06-006")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "t")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3 and _inst(st, 0, "t").rested


def test_st06_007_tsuru():
    st = match(player(0, LEADER, characters=[ch("c", "ST06-007")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "c")


def test_st06_008_hina():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST06-008")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1


def test_st06_010_helmeppo():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST06-010")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 2


def test_st06_012_garp():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("g", "ST06-012")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "g")
    _pick(st, ["hand:0:V:1:1000", "x"])
    _drain(st)
    assert not st.player(1).characters and _inst(st, 0, "g").rested


def test_st06_014_shockwave():
    st = match(player(0, LEADER, don_active=2, hand=["ST06-014"]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("r", "V:3:3000", rested=True)]), turn_seat=1)
    _counter(st, "ST06-014")
    _pick(st, ["leader"])
    _to_choice(st)
    assert "r" not in _options(st)
    _pick(st, ["x"])
    assert power(st, 0, "leader") == 9000 and [c.iid for c in st.player(1).characters] == ["r"]
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "ST06-014")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st06_015_great_eruption():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST06-015")
    _pick(st, ["x"])
    assert len(st.player(0).hand) == 1 and effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3
    st = match(player(0, LEADER), player(1, OPP, hand=["V:1:1000", "V:2:2000"]))
    take_trigger(st, 0, "ST06-015")
    _drain(st)
    assert len(st.player(1).hand) == 1 and len(st.player(1).trash) == 1


def test_st06_016_white_out():
    st = match(player(0, LEADER, don_active=1, hand=["ST06-016"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST06-016")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER, characters=[ch("a", "V:1:1000", rested=True)]), player(1, OPP))
    take_trigger(st, 0, "ST06-016")
    _drain(st)
    assert len(st.player(0).hand) == 1
    _drain(st)
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "a")
    _drain(st)
    assert any(c.iid == "a" for c in st.player(0).characters)
    _opp_effect_ko(st, "a")
    assert any(c.iid == "a" for c in st.player(0).characters)
    act(st, 1, {"type": "end_turn"})
    _drain(st)
    assert not _inst(st, 0, "a").battle_ko_shields and not _inst(st, 0, "a").cannot_be_ko


def test_st06_017_navy_hq():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST06-017")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 4
    st = match(player(0, "VL:5000:Navy", stages=[ch("s", "ST06-017")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "s")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 4
    st = match(player(0, "VL:5000:Kid Pirates", stages=[ch("s", "ST06-017")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "s")
    _drain(st)
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 5


# ================================================================ ST-07
def test_st07_001_linlin_leader():
    st = match(player(0, "ST07-001", leader_don=2, life=["V:1:1000"] * 3, hand=["V:5:5000"]), player(1, OPP))
    _attack(st, "leader")
    _pick(st, ["life:top", "hand:0:V:5:5000"])
    _drain(st)
    assert st.player(0).life[0] == "V:5:5000" and len(st.player(0).life) == 3
    st = match(player(0, "ST07-001", leader_don=2, life=["V:1:1000"] * 4, hand=["V:5:5000"]), player(1, OPP))
    _attack(st, "leader")
    _pick(st, ["life:top"])
    _drain(st)
    assert len(st.player(0).life) == 3 and "V:5:5000" in st.player(0).hand


def test_st07_003_katakuri():
    st = match(player(0, LEADER, don_active=4, life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "ST07-003")
    _drain(st)
    _look_keep(st)
    _drain(st)
    k = next(c.iid for c in st.player(0).characters if c.card_id == "ST07-003")
    assert "rush" in keywords(st, 0, k)
    st = match(player(0, LEADER, don_active=4), player(1, OPP))
    play(st, 0, "ST07-003")
    _drain(st)
    _look_keep(st)
    _drain(st)
    k = next(c.iid for c in st.player(0).characters if c.card_id == "ST07-003")
    assert "rush" not in keywords(st, 0, k)


def test_st07_004_snack():
    st = match(player(0, LEADER, characters=[ch("s", "ST07-004", don_attached=1)]), player(1, OPP))
    _attack(st, "s")
    _pick(st, ["life:top"])
    _drain(st)
    assert power(st, 0, "s") == 8000 and "banish" in keywords(st, 0, "s")


def test_st07_005_daifuku():
    st = match(player(0, LEADER, deck=["V:9:9000"] + ["V:1:1000"] * 5, characters=[ch("d", "ST07-005", don_attached=1)]), player(1, OPP))
    _attack(st, "d")
    _pick(st, ["life:bottom"])
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000" and len(st.player(0).life) == 4


def test_st07_007_brulee():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST07-007")
    _drain(st)
    assert "ST07-007" in _cids(st, 0)


def test_st07_008_pudding():
    st = match(player(0, LEADER, don_active=2), player(1, OPP))
    play(st, 0, "ST07-008")
    _drain(st)
    _look_keep(st)
    _drain(st)
    assert len(st.player(0).life) == 4 and len(st.player(1).life) == 4


def test_st07_009_mont_dor():
    st = match(player(0, LEADER, characters=[ch("m", "ST07-009")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "m")
    _pick(st, ["life:top", "x"])
    _drain(st)
    assert not st.player(1).characters and len(st.player(0).life) == 3
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "ST07-009")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert "ST07-009" in _cids(st, 0)


def test_st07_010_linlin():
    st = match(player(0, LEADER, don_active=7, deck=["V:9:9000"] + ["V:1:1000"] * 5), player(1, OPP))
    play(st, 0, "ST07-010")
    _to_choice(st)
    assert st.pending_choice.seat == 1
    choose(st, 1, "opt:1")
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000"
    st = match(player(0, LEADER, don_active=7), player(1, OPP))
    play(st, 0, "ST07-010")
    _to_choice(st)
    choose(st, 1, "opt:0")
    _drain(st)
    assert len(st.player(1).life) == 3


def test_st07_011_zeus():
    st = match(player(0, "ST07-001", characters=[ch("z", "ST07-011"), ch("o", "V:1:1000")]), player(1, OPP))
    assert _activate(st, "z")
    _to_choice(st)
    assert "o" not in _options(st)
    _pick(st, ["leader"])
    st.turn_seat = 0
    from battle.engine import live_leader_keywords

    assert "banish" in live_leader_keywords(st, 0, catalog)
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST07-011")
    _drain(st)
    assert "ST07-011" in _cids(st, 0)


def test_st07_013_prometheus():
    st = match(player(0, LEADER, characters=[ch("p", "ST07-013"), ch("l", "ST07-010")]), player(1, OPP))
    assert _activate(st, "p")
    _pick(st, ["l"])
    assert "double_attack" in keywords(st, 0, "l")
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST07-013")
    _drain(st)
    assert "ST07-013" in _cids(st, 0)


def test_st07_015_soul_pocus():
    st = match(player(0, LEADER, don_active=5), player(1, OPP))
    play(st, 0, "ST07-015")
    _to_choice(st)
    choose(st, 1, "opt:0")
    _drain(st)
    assert len(st.player(1).life) == 3
    st = match(player(0, LEADER, deck=["V:9:9000"] + ["V:1:1000"] * 5), player(1, OPP))
    take_trigger(st, 0, "ST07-015")
    _to_choice(st)
    choose(st, 1, "opt:1")
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000"


def test_st07_016_power_mochi():
    st = match(player(0, LEADER, don_active=1, hand=["ST07-016"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST07-016")
    _look_keep(st)
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST07-016")
    _look_keep(st)
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_st07_017_queen_mama_chanter():
    st = match(player(0, LEADER, stages=[ch("s", "ST07-017")], characters=[ch("a", "V:3:3000"), ch("b", "V:4:4000")]), player(1, OPP))
    assert _activate(st, "s")
    _to_choice(st)
    _pick(st, ["life:top"])
    _to_choice(st)
    assert "b" not in _options(st)
    _pick(st, ["a"])
    _drain(st)
    assert st.player(0).life[0] == "V:3:3000" and len(st.player(0).life) == 4 and st.player(0).stages[0].rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST07-017")
    _drain(st)
    assert any(s.card_id == "ST07-017" for s in st.player(0).stages)


# ================================================================ ST-08
def test_st08_001_luffy_leader():
    st = match(player(0, "ST08-001", don_active=3, don_rested=2), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST08-015")
    _pick(st, ["x"])
    _drain(st)
    assert st.player(0).leader_don == 1
    st = match(player(0, "ST08-001", don_rested=2, characters=[ch("a", "V:1:1000")]), player(1, OPP))
    _opp_effect_ko(st, "a")
    _drain(st)
    assert st.player(0).leader_don == 0


def test_st08_001_own_character_koed():
    st = match(player(0, "ST08-001", don_active=9, don_rested=2, hand=["V:1:1000"], characters=[ch("a", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "ST08-005")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert "V:1:1000" not in _cids(st, 0)
    assert st.player(0).leader_don >= 1


def test_st08_002_uta():
    st = match(player(0, LEADER, characters=[ch("u", "ST08-002", rested=True)]), player(1, OPP, leader_don=3))
    st.turn_seat = 1
    attack_unblocked(st, 1, "leader", "u")
    _drain(st)
    assert any(c.iid == "u" for c in st.player(0).characters)
    st = match(player(0, LEADER, characters=[ch("u", "ST08-002")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    assert _activate(st, "u")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3


def test_st08_004_koby():
    st = match(player(0, LEADER, characters=[ch("k", "ST08-004")]), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    assert _activate(st, "k")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_st08_005_shanks():
    st = match(player(0, LEADER, don_active=9, hand=["V:1:1000"], characters=[ch("a", "V:1:1000"), ch("b", "V:2:2000")]),
               player(1, OPP, characters=[ch("x", "V:1:5000"), ch("y", "V:2:5000", cost_mod=-1)]))
    play(st, 0, "ST08-005")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert sorted(_cids(st, 0)) == ["ST08-005", "V:2:2000"] and not st.player(1).characters


def test_st08_006_shirahoshi():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST08-006")
    _pick(st, ["x"])
    s = next(c.iid for c in st.player(0).characters if c.card_id == "ST08-006")
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1 and "blocker" in keywords(st, 0, s)


def test_st08_007_vivi():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST08-007")
    _drain(st)
    assert "ST08-007" in _cids(st, 0)


def test_st08_008_higuma():
    st = match(player(0, LEADER, don_active=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST08-008")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 3


def test_st08_009_makino():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:1:1000", cost_mod=-1)]))
    play(st, 0, "ST08-009")
    _drain(st)
    assert len(st.player(0).hand) == 1
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "ST08-009")
    _drain(st)
    assert not st.player(0).hand


def test_st08_013_mr2():
    st = match(player(0, LEADER, characters=[ch("m", "ST08-013", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:9:9000", rested=True)]))
    attack_unblocked(st, 0, "m", "x")
    _to_choice(st)
    assert st.pending_choice is not None and "opt:0" in st.pending_choice.options
    choose(st, 0, "opt:0")
    _drain(st)
    assert not st.player(1).characters and not st.player(0).characters
    st = match(player(0, LEADER, characters=[ch("m", "ST08-013", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:9:9000", rested=True)]))
    attack_unblocked(st, 0, "m", "x")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _drain(st)
    assert st.player(1).characters and st.player(0).characters
    st = match(player(0, LEADER, characters=[ch("m", "ST08-013")]), player(1, OPP, characters=[ch("x", "V:9:9000", rested=True)]))
    attack_unblocked(st, 0, "m", "x")
    _drain(st)
    assert st.player(1).characters and st.player(0).characters


def test_st08_013_mr2_defending():
    st = match(player(0, LEADER, characters=[ch("m", "ST08-013", don_attached=1, rested=True)]),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    st.turn_seat = 1
    attack_unblocked(st, 1, "x", "m")
    _to_choice(st)
    choose(st, 0, "opt:0")
    _drain(st)
    assert not st.player(1).characters and not st.player(0).characters


def test_st08_014_gum_gum_bell():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "ST08-014")
    _pick(st, ["x"])
    _drain(st)
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 0 and len(st.player(0).life) == 3
    st = match(player(0, LEADER, trash=["ST08-008", "ST08-005"]), player(1, OPP))
    take_trigger(st, 0, "ST08-014")
    _to_choice(st)
    assert not any("ST08-005" in o for o in _options(st))
    _pick(st, [next(o for o in _options(st) if "ST08-008" in o)])
    assert "ST08-008" in st.player(0).hand


def test_st08_015_gum_gum_pistol():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:2:2000"), ch("y", "V:3:3000")]))
    play(st, 0, "ST08-015")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST08-015")
    _drain(st)
    assert len(st.player(0).hand) == 1


# ================================================================ ST-09
def test_st09_001_yamato_leader():
    st = match(player(0, "ST09-001", leader_don=1, life=["V:1:1000"] * 2), player(1, OPP), turn_seat=1)
    assert power(st, 0, "leader") == 6000
    st.player(0).life.append("V:1:1000")
    assert power(st, 0, "leader") == 5000
    st = match(player(0, "ST09-001", leader_don=1, life=["V:1:1000"] * 2), player(1, OPP))
    assert power(st, 0, "leader") == 6000


def test_st09_002_uzuki_tempura():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    take_trigger(st, 0, "ST09-002")
    _pick(st, ["x"])
    _drain(st)
    assert _inst(st, 1, "x").rested and "ST09-002" in st.player(0).hand


def test_st09_004_kaido():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("k", "ST09-004", don_attached=1, rested=True)]), player(1, OPP))
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "k")
    _drain(st)
    assert st.player(0).characters
    st = match(player(0, LEADER, characters=[ch("k", "ST09-004", don_attached=1, rested=True)]), player(1, OPP))
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", "k")
    _drain(st)
    assert not st.player(0).characters


def test_st09_005_oden():
    st = match(player(0, LEADER, characters=[ch("o", "ST09-005", don_attached=1)]), player(1, OPP))
    assert "double_attack" in keywords(st, 0, "o")
    st = match(player(0, LEADER, hand=["V:1:1000", "V:2:2000"], deck=["V:9:9000"] + ["V:1:1000"] * 5,
                      characters=[ch("o", "ST09-005", cost_mod=-1)]), player(1, OPP))
    _opp_effect_ko(st, "o", "hand:0:V:1:1000", "hand:0:V:2:2000")
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000" and not st.player(0).hand


def test_st09_007_shinobu():
    st = match(player(0, LEADER, characters=[ch("s", "ST09-007")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _opp_attacks(st, "leader", "x")
    act(st, 0, {"type": "block", "blocker_iid": "s"})
    _pick(st, ["life:top"])
    _drain(st)
    assert power(st, 0, "s") == 6000 and len(st.player(0).life) == 3


def test_st09_008_ushimaru():
    st = match(player(0, LEADER, hand=["V:4:4000:Land of Wano", "V:4:4000"], characters=[ch("u", "ST09-008", don_attached=1)]),
               player(1, OPP))
    _attack(st, "u")
    _to_choice(st)
    choose(st, 0, "life:top")
    _to_choice(st)
    opts = _options(st)
    assert not any(o.endswith(":V:4:4000") for o in opts)
    _pick(st, [next(o for o in opts if "Land of Wano" in o)])
    _drain(st)
    assert any("Land of Wano" in c for c in _cids(st, 0))


def test_st09_009_fugetsu_omusubi():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:1:1000")]))
    take_trigger(st, 0, "ST09-009")
    _pick(st, ["x"])
    _drain(st)
    assert not st.player(1).characters and "ST09-009" in st.player(0).hand


def test_st09_010_ace():
    st = match(player(0, LEADER, characters=[ch("a", "ST09-010")]), player(1, OPP))
    _opp_effect_ko(st, "a", "life:bottom")
    _drain(st)
    assert st.player(0).characters and len(st.player(0).life) == 3


def test_st09_012_yamato():
    st = match(player(0, LEADER, characters=[ch("y", "ST09-012")]), player(1, OPP))
    _attack(st, "y")
    _pick(st, ["life:top"])
    _drain(st)
    assert power(st, 0, "y") == 5000


def test_st09_014_narikabura_arrow():
    st = match(player(0, LEADER, don_active=1, life=["V:1:1000"] * 2, hand=["ST09-014"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST09-014")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 1, "leader") == 2000
    st = match(player(0, LEADER, hand=["V:1:1000", "V:2:2000"], deck=["V:9:9000"] + ["V:1:1000"] * 5), player(1, OPP))
    take_trigger(st, 0, "ST09-014")
    _pick(st, ["hand:0:V:1:1000", "hand:0:V:2:2000"])
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000"


def test_st09_015_thunder_bagua():
    st = match(player(0, LEADER, don_active=2, life=["V:1:1000"] * 2, hand=["ST09-015"]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]), turn_seat=1)
    _counter(st, "ST09-015")
    _pick(st, ["leader", "x"])
    _drain(st)
    assert power(st, 0, "leader") == 9000
    assert not any(c.iid == "x" for c in st.player(1).characters) and "V:3:3000" in st.player(1).life
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST09-015")
    _drain(st)
    assert len(st.player(0).hand) == 1


# ================================================================ ST-10
def test_st10_001_law_leader():
    st = match(player(0, "ST10-001", don_active=3, hand=["V:4:4000", "V:5:5000"]),
               player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:4:4000")]))
    assert _leader_act(st)
    _pick(st, ["don", "don", "don"])
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    _to_choice(st)
    assert not any("V:5:5000" in o for o in _options(st))
    _pick(st, ["hand:0:V:4:4000"])
    assert st.player(1).deck[-1] == "V:3:3000" and "V:4:4000" in _cids(st, 0)


def test_st10_002_luffy_leader():
    st = match(player(0, "ST10-002"), player(1, OPP))
    assert _leader_act(st)
    _drain(st)
    assert st.player(0).don_active == 1
    st = match(player(0, "ST10-002", don_active=3), player(1, OPP))
    assert not _leader_act(st)
    st = match(player(0, "ST10-002", don_active=8), player(1, OPP))
    assert _leader_act(st)
    _drain(st)
    assert st.player(0).don_active == 9


def test_st10_003_kid_leader():
    st = match(player(0, "ST10-003", don_active=1), player(1, OPP))
    assert power(st, 0, "leader") == 4000
    _attack(st, "leader")
    _pick(st, ["don"])
    _drain(st)
    assert power(st, 0, "leader") == 6000
    st = match(player(0, "ST10-003", life=["V:1:1000"] * 3), player(1, OPP))
    assert power(st, 0, "leader") == 5000


def test_st10_004_sanji():
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST10-004")
    _drain(st)
    s = next(c.iid for c in st.player(0).characters if c.card_id == "ST10-004")
    assert "rush" in keywords(st, 0, s)
    st = match(player(0, LEADER, don_active=6), player(1, OPP, characters=[ch("x", "V:5:4000")]))
    play(st, 0, "ST10-004")
    _drain(st)
    s = next(c.iid for c in st.player(0).characters if c.card_id == "ST10-004")
    assert "rush" not in keywords(st, 0, s)


def test_st10_005_jinbe():
    st = match(player(0, LEADER, characters=[ch("j", "ST10-005", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    _attack(st, "j")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_st10_006_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "ST10-006")]),
               player(1, OPP, characters=[ch("b", "ST21-007"), ch("x", "V:5:8000"), ch("y", "V:5:9000")]))
    assert "rush" in keywords(st, 0, "l")
    _attack(st, "l")
    act(st, 1, {"type": "block", "blocker_iid": "b"})
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert not any(c.iid == "x" for c in st.player(1).characters)


def test_st10_007_killer():
    st = match(player(0, LEADER, don_active=5, characters=[ch("k", "ST10-007")]),
               player(1, OPP, characters=[ch("x", "V:3:3000", rested=True), ch("y", "V:3:3000")]))
    play(st, 0, "ST04-006")
    _pick(st, ["don"])
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    _drain(st)
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_st10_008_shachi_penguin():
    st = match(player(0, "ST10-001", don_active=3, hand=["ST10-008"]), player(1, OPP))
    assert _leader_act(st)
    _pick(st, ["don", "don", "don", "hand:0:ST10-008"])
    _drain(st)
    assert "ST10-008" in _cids(st, 0) and st.player(0).don_rested == 2
    st = match(player(0, LEADER, don_active=8), player(1, OPP))
    play(st, 0, "ST10-008")
    _drain(st)
    assert _don_total(st, 0) == 8


def test_st10_009_jean_bart():
    st = match(player(0, LEADER, don_active=5), player(1, OPP))
    play(st, 0, "ST10-009")
    _pick(st, ["don"])
    _drain(st)
    assert st.player(0).don_active == 1 and _don_total(st, 0) == 6


def test_st10_010_law():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, hand=["V:1:1000"] * 7))
    play(st, 0, "ST10-010")
    _pick(st, ["don"])
    _drain(st)
    assert len(st.player(1).hand) == 5
    st = match(player(0, LEADER, don_active=5), player(1, OPP, hand=["V:1:1000"] * 6))
    play(st, 0, "ST10-010")
    _pick(st, ["don"])
    _drain(st)
    assert len(st.player(1).hand) == 6


def test_st10_011_heat():
    st = match(player(0, LEADER, don_active=4, characters=[ch("h", "ST10-011")]), player(1, OPP))
    play(st, 0, "ST04-006")
    _pick(st, ["don"])
    _drain(st)
    assert power(st, 0, "h") == 6000


def test_st10_012_bepo():
    st = match(player(0, LEADER, don_active=4), player(1, OPP, don_active=6))
    play(st, 0, "ST10-012")
    _drain(st)
    assert st.player(0).don_rested == 5
    st = match(player(0, LEADER, don_active=4), player(1, OPP, don_active=4))
    play(st, 0, "ST10-012")
    _drain(st)
    assert _don_total(st, 0) == 4


def test_st10_013_kid():
    st = match(player(0, LEADER, don_active=8), player(1, OPP))
    play(st, 0, "ST10-013")
    _pick(st, ["don"])
    _drain(st)
    assert power(st, 0, "leader") == 6000
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert power(st, 0, "leader") == 6000


def test_st10_014_wire():
    st = match(player(0, LEADER, don_active=4, hand=["V:1:1000"], characters=[ch("w", "ST10-014")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "w")
    play(st, 0, "ST04-006")
    _pick(st, ["don"])
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert len(st.player(0).trash) >= 1


def test_st10_015_giant_sumo_slap():
    st = match(player(0, LEADER, don_active=1, hand=["ST10-015"]), player(1, OPP, characters=[ch("x", "V:1:2000"), ch("y", "V:1:3000")]),
               turn_seat=1)
    _counter(st, "ST10-015")
    _pick(st, ["leader"])
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert power(st, 0, "leader") == 7000 and not any(c.iid == "x" for c in st.player(1).characters)


def test_st10_016_kong_gatling():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "ST10-016")
    _pick(st, ["x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST10-016")
    _drain(st)
    st.turn_seat = 0
    assert power(st, 0, "leader") == 6000


def test_st10_017_punk_vise():
    st = match(player(0, LEADER, don_active=3), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST10-017")
    _pick(st, ["x"])
    _drain(st)
    assert _inst(st, 1, "x").rested and st.player(0).don_rested == 4
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST10-017")
    _drain(st)
    assert st.player(0).don_active == 1
