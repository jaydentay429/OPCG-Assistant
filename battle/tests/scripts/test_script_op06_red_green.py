"""OP-06 red and green cards (leaders 001, 020, 021, 022; OP06-002 to OP06-041, OP06-118) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    can_attack,
    ch,
    choose,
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
NFP_L = "VL:5000:New Fish-Man Pirates"
FILM_L = "VL:5000:FILM"
FILM = "V:2:2000:FILM"
DECK = ["V:1:5000"] * 10


def test_all_op06_red_green_ready():
    for n in [*range(1, 42), 118]:
        assert ready(f"OP06-{n:03d}"), n


# ---------------------------------------------------------------- leaders
def test_op06_001_uta_leader():
    st = match(player(0, "OP06-001", hand=[FILM]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    _pick(st, [f"hand:0:{FILM}", "x"])
    assert power(st, 1, "x") == 2000 and st.player(0).don_rested == 1


def test_op06_020_hody_leader():
    st = match(player(0, "OP06-020", hand=[], characters=[ch("y", "V:1:1000")]),
               player(1, OPP, don_active=1, don_given=1, characters=[ch("x", "V:3:3000"), ch("z", "V:4:4000")]))
    assert _activate(st, "leader")
    _to_choice(st)
    assert "z" not in _options(st) and "don" in _options(st)
    choose(st, 0, "x")
    _drain(st)
    assert st.player(0).leader_rested and _inst(st, 1, "x").rested and st.player(0).cannot_take_life


def test_op06_021_perona_leader():
    st = match(player(0, "OP06-021"), player(1, OPP, characters=[ch("x", "V:5:4000")]))
    assert _activate(st, "leader")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _pick(st, ["x"])
    from harness import catalog

    from battle.engine import effective_character_cost

    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 4
    assert not _activate(st, "leader")


def test_op06_022_yamato_leader():
    st = match(player(0, "OP06-022", don_rested=2, don_given=2, characters=[ch("c", "V:2:2000")]),
               player(1, OPP, life=["V:1:1000"] * 3))
    assert _activate(st, "leader")
    _pick(st, ["c"])
    assert _inst(st, 0, "c").don_attached == 2
    st = match(player(0, "OP06-022", don_rested=2, don_given=2, characters=[ch("c", "V:2:2000")]),
               player(1, OPP, life=["V:1:1000"] * 4))
    assert not _activate(st, "leader")


# ---------------------------------------------------------------- red
def test_op06_002_inazuma():
    st = match(player(0, LEADER, characters=[ch("i", "OP06-002")]), player(1, OPP))
    assert "banish" not in keywords(st, 0, "i")
    _inst(st, 0, "i").power_mod = 2000
    assert "banish" in keywords(st, 0, "i")


def test_op06_003_ivankov():
    deck = ["V:3:5000:Revolutionary Army", "V:3:6000:Revolutionary Army", "V:1:1000", *DECK]
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP06-003"], deck=deck), player(1, OPP))
    play(st, 0, "OP06-003")
    _to_choice(st)
    assert _search_options(st) == ["V:3:5000:Revolutionary Army"]
    _search_pick(st)
    assert len(st.player(0).characters) == 2


def test_op06_004_omatsuri():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-004", "OP06-015"]), player(1, OPP))
    play(st, 0, "OP06-004")
    _drain(st)
    assert any(c.card_id == "OP06-015" for c in st.player(0).characters)


def test_op06_005_vanilla():
    assert ready("OP06-005")


def test_op06_008_vanilla():
    assert ready("OP06-008")


def test_op06_006_saga():
    st = match(player(0, LEADER, characters=[ch("s", "OP06-006", don_attached=1), ch("f", FILM)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "s") == 7000  # 5000 + DON + 1000
    act(st, 1, {"type": "block", "blocker_iid": None})
    act(st, 1, {"type": "pass_counter"})
    _drain(st)
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["f"])
    assert _ids(st, 0) == ["s"]
    assert power(st, 0, "s") == 6000  # +1000 lasts through the opponent's turn


def test_op06_007_shanks():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["OP06-007"]), player(1, OPP, characters=[ch("x", "V:9:10000")]))
    play(st, 0, "OP06-007")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op06_009_shuraiya_on_block():
    st = match(player(0, LEADER, characters=[ch("s", "OP06-009")]), player(1, "VL:6000", characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": "s"})
    _drain(st)
    assert power(st, 0, "s") == 6000


def test_op06_010_douglas_bullet():
    st = match(player(0, FILM_L, characters=[ch("d", "OP06-010")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "d")
    st = match(player(0, LEADER.replace("5000", "5000:Navy"), characters=[ch("d", "OP06-010")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "d")


def test_op06_011_tot_musica():
    st = match(player(0, LEADER, characters=[ch("t", "OP06-011"), ch("u", "V:1:1000::Uta")]), player(1, OPP))
    assert _activate(st, "t")
    _pick(st, ["u"])
    assert power(st, 0, "t") == 11000 and _inst(st, 0, "u").rested


def test_op06_012_bear_king():
    st = match(player(0, LEADER, characters=[ch("b", "OP06-012", rested=True)]), player(1, "VL:6000"))
    _ko_by_battle(st, "b")
    assert "b" in _ids(st, 0)
    st = match(player(0, LEADER, characters=[ch("b", "OP06-012", rested=True)]), player(1, OPP, leader_don=2), turn_seat=1)
    from harness import attack_unblocked

    attack_unblocked(st, 1, "leader", "b")
    assert "b" not in _ids(st, 0)


def test_op06_013_luffy():
    deck = ["V:1:1000:FILM", *DECK]
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-013"], deck=list(deck)), player(1, OPP))
    play(st, 0, "OP06-013")
    _to_choice(st)
    assert _search_options(st) == ["V:1:1000:FILM"]
    st = match(player(0, LEADER, deck=list(deck)), player(1, OPP))
    take_trigger(st, 0, "OP06-013")
    _to_choice(st)
    _search_pick(st)
    assert "V:1:1000:FILM" in st.player(0).hand and st.player(0).characters == []


def test_op06_014_ratchet():
    st = match(player(0, LEADER, hand=[FILM, FILM, "V:1:1000"], characters=[ch("r", "OP06-014")]),
               player(1, OPP, characters=[ch("x", "V:3:9000")]), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "x", "target_iid": "leader"})
    _to_choice(st)
    assert all(FILM in o for o in _options(st))
    choose(st, 0, _options(st)[0])
    _to_choice(st)
    choose(st, 0, _options(st)[0])
    _to_choice(st)
    if st.pending_choice is not None and st.pending_choice.target_kind == "hand_card":
        choose(st, 0, None)
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000 and st.player(0).hand == ["V:1:1000"]


def test_op06_015_lily_carnation():
    st = match(player(0, LEADER, trash=["V:3:4000:FILM"], characters=[ch("l", "OP06-015"), ch("b", "V:6:6000")]), player(1, OPP))
    assert _activate(st, "l")
    _pick(st, ["b", "trash:0:V:3:4000:FILM"])
    new = [c for c in st.player(0).characters if c.card_id == "V:3:4000:FILM"]
    assert new and new[0].rested and "b" not in _ids(st, 0)


def test_op06_016_raise_max():
    st = match(player(0, LEADER, characters=[ch("r", "OP06-016")]), player(1, OPP, characters=[ch("x", "V:3:4000")]))
    assert _activate(st, "r")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 1000 and st.player(0).deck[-1] == "OP06-016"


def test_op06_017_meteor_strike():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-017"]), player(1, OPP))
    play(st, 0, "OP06-017")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000 and len(st.player(0).life) == 3


def test_op06_018_king_kong_gatling():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-018"], characters=[ch("c", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:5:7000")]))
    play(st, 0, "OP06-018")
    _pick(st, ["leader", "c"])
    assert power(st, 0, "leader") == 8000 and power(st, 0, "c") == 2000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP06-018")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op06_019_blue_dragon():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP06-019"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP06-019")
    _pick(st, ["x"])
    assert st.player(1).characters == []
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "OP06-019")
    _drain(st)
    assert "x" in _ids(st, 1)


# ---------------------------------------------------------------- green
def test_op06_023_arlong():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-023", "V:1:1000"]), player(1, OPP))
    st.player(1).leader_rested = True
    play(st, 0, "OP06-023")
    _pick(st, ["hand:0:V:1:1000", "leader"])
    assert st.player(1).deny_attack_leader_until_opp_end
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP06-023")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_op06_024_ikaros_much():
    st = match(player(0, NFP_L, don_active=5, don_given=5, hand=["OP06-024", "V:4:4000:Fish-Man"]), player(1, OPP))
    play(st, 0, "OP06-024")
    _drain(st)
    p = st.player(0)
    assert len(p.characters) == 2 and len(p.life) == 3 and len(p.hand) == 1


def test_op06_025_camie():
    deck = ["V:1:1000:Merfolk:Camie", "V:2:2000:Fish-Man", *DECK]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["OP06-025"], deck=deck), player(1, OPP))
    play(st, 0, "OP06-025")
    _to_choice(st)
    assert _search_options(st) == ["V:2:2000:Fish-Man"]


def test_op06_026_koushirou():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["OP06-026"],
                      characters=[ch("z", "V:4:5000::Zoro:Slash", rested=True)]), player(1, OPP))
    play(st, 0, "OP06-026")
    _pick(st, ["z"])
    assert not _inst(st, 0, "z").rested and st.player(0).cannot_attack_opp_leader


def test_op06_027_gyro():
    st = match(player(0, LEADER, characters=[ch("g", "OP06-027", rested=True)]), player(1, OPP))
    st.player(1).characters.append(ch("y", "V:3:3000"))
    _ko_by_battle(st, "g")
    _pick(st, ["y"])
    assert _inst(st, 1, "y").rested


def test_op06_028_zeo():
    st = match(player(0, NFP_L, don_rested=1, don_given=2, characters=[ch("z", "OP06-028", don_attached=1)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _drain(st)
    p = st.player(0)
    assert p.don_active == 1 and power(st, 0, "z") == 5000 and len(p.life) == 3


def test_op06_029_daruma():
    st = match(player(0, NFP_L, characters=[ch("d", "OP06-029", don_attached=1)]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "leader"})
    _drain(st)
    assert not _inst(st, 0, "d").rested and power(st, 0, "d") == 6000 and len(st.player(0).life) == 3


def test_op06_030_dosun():
    st = match(player(0, NFP_L, characters=[ch("d", "OP06-030")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "d", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "d") == 6000 and len(st.player(0).life) == 3


def test_op06_031_hatchan_trigger():
    st = match(player(0, LEADER, hand=["V:3:3000:Merfolk"]), player(1, OPP))
    take_trigger(st, 0, "OP06-031")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["V:3:3000:Merfolk"]


def test_op06_032_blocker():
    assert ready("OP06-032")


def test_op06_033_vander_decken():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-033", "V:1:1000:Fish-Man"]),
               player(1, OPP, characters=[ch("x", "V:9:9000", rested=True)]))
    play(st, 0, "OP06-033")
    _to_choice(st)
    choose(st, 0, "opt:0")
    _pick(st, ["hand:0:V:1:1000:Fish-Man", "x"])
    assert st.player(1).characters == []
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP06-033"], stages=[ch("a", "OP06-041")]),
               player(1, OPP, characters=[ch("x", "V:9:9000", rested=True)]))
    play(st, 0, "OP06-033")
    _to_choice(st)
    choose(st, 0, "opt:2")
    _pick(st, ["a", "x"])
    assert st.player(1).characters == [] and st.player(0).stages == []


def test_op06_034_hyouzou():
    st = match(player(0, LEADER, characters=[ch("h", "OP06-034")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "h")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and power(st, 0, "h") == 7000 and len(st.player(0).life) == 3


def test_op06_035_hody():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["OP06-035"]),
               player(1, OPP, don_active=2, don_given=2, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "OP06-035")
    _pick(st, ["x", "don"])
    assert _inst(st, 1, "x").rested and st.player(1).don_rested == 1 and len(st.player(0).life) == 3
    assert can_attack(st, 0, st.player(0).characters[0].iid)


def test_op06_036_ryuma():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-036"]), player(1, OPP, characters=[ch("x", "V:4:4000", rested=True)]))
    play(st, 0, "OP06-036")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op06_037_vanilla():
    assert ready("OP06-037")


def test_op06_038_trichiliocosm():
    st = match(player(0, LEADER, hand=["OP06-038"], don_rested=8, don_given=9), player(1, OPP, characters=[ch("x", "V:3:9000")]),
               turn_seat=1)
    st.player(0).don_active = 1
    _counter(st, "OP06-038")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True)]))
    take_trigger(st, 0, "OP06-038")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op06_039_not_worth_killing_time():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["OP06-039"]), player(1, OPP, characters=[ch("x", "V:6:6000", rested=True)]))
    play(st, 0, "OP06-039")
    _to_choice(st)
    choose(st, 0, "opt:1")
    _pick(st, ["x"])
    assert st.player(1).characters == []


def test_op06_040_shark_arrows():
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000", rested=True), ch("y", "V:2:2000", rested=True)]))
    take_trigger(st, 0, "OP06-040")
    _pick(st, ["x", "y"])
    assert st.player(1).characters == []


def test_op06_041_ark_noah():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["OP06-041"]), player(1, OPP, characters=[ch("x", "V:3:3000"), ch("y", "V:9:9000")]))
    play(st, 0, "OP06-041")
    _drain(st)
    assert all(c.rested for c in st.player(1).characters)
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "OP06-041")
    _drain(st)
    assert [s.card_id for s in st.player(0).stages] == ["OP06-041"]


def test_op06_118_zoro():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("z", "OP06-118")]), player(1, OPP))
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _pick(st, ["don"])
    act(st, 1, {"type": "block", "blocker_iid": None})
    act(st, 1, {"type": "pass_counter"})
    _drain(st)
    assert not _inst(st, 0, "z").rested
    act(st, 0, {"type": "attack", "attacker_iid": "z", "target_iid": "leader"})
    _drain(st)
    act(st, 1, {"type": "block", "blocker_iid": None})
    act(st, 1, {"type": "pass_counter"})
    _drain(st)
    assert _inst(st, 0, "z").rested
    assert _activate(st, "z")
    _pick(st, ["don", "don"])
    assert not _inst(st, 0, "z").rested
