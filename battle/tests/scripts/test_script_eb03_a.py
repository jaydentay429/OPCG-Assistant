"""EB-03 red, green and blue cards (EB03-001 to EB03-029) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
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

LEADER = "VL:5000"
OPP = "VL:5000"
FX = "EB03-047"  # a Character with an effect (cost 2, 2000)


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _pick(st, want):
    want = list(want)
    for _ in range(12):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif pc is not None:
            nxt = next((w for w in want if w in pc.options), None)
            if nxt is None:
                choose(st, pc.seat, pc.options[0])
            else:
                want.remove(nxt)
                choose(st, pc.seat, nxt)
        else:
            return


def _options(st):
    return list(st.pending_choice.options) if st.pending_choice is not None else []


def _to_choice(st):
    for _ in range(6):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        else:
            return


def _ids(st, seat):
    return [c.iid for c in st.player(seat).characters]


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _inst(st, seat, iid):
    return next(c for c in st.player(seat).characters if c.iid == iid)


def _attack_me(st, target="leader"):
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": target})


def _counter(st, cid, target="leader"):
    _attack_me(st, target)
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == cid]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])


def _activate(st, iid):
    for a in legal_actions(st, 0, catalog):
        if a["type"] == "activate_main" and a.get("source_iid") == iid:
            act(st, 0, a)
            return True
    return False


def _search_pick(st, want=None):
    for _ in range(10):
        if st.pending_search is None:
            break
        acts = legal_actions(st, 0, catalog)
        picks = [a for a in acts if a["type"] == "select_search" and not a.get("selected") and (want is None or a.get("card_id") in want)]
        rank = {"confirm_search": 0, "order_search_bottom": 1, "skip_search": 2}
        nxt = picks[0] if picks else min((a for a in acts if a["type"] in rank), key=lambda a: rank[a["type"]])
        act(st, 0, nxt)
    _drain(st)


def _search_options(st):
    return sorted(a.get("card_id") for a in legal_actions(st, 0, catalog) if a["type"] == "select_search")


def _ko_by_battle(st, target):
    """Opponent K.O.s ``target`` (seat 0) in battle."""
    st.turn_seat = 1
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", target)


def test_all_eb03_001_029_ready():
    for n in range(1, 30):
        assert ready(f"EB03-{n:03d}"), n


def test_eb03_001_vivi_replace_ko():
    st = match(player(0, "EB03-001", hand=["V:1:1000"], characters=[ch("c", "V:4:5000")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["c"])
    assert _ids(st, 0) == ["c"] and st.player(0).hand == []
    # Base cost 3: not protected.
    st = match(player(0, "EB03-001", hand=["V:1:1000"], characters=[ch("c", "V:3:5000")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["c"])
    assert _ids(st, 0) == []


def test_eb03_001_vivi_activate_rush():
    st = match(player(0, "EB03-001", characters=[ch("n", "V:3:3000", summoning_sick=True)]),
               player(1, OPP, characters=[ch("x", "V:3:5000")]))
    assert not can_attack(st, 0, "n")
    assert _activate(st, "leader")
    _pick(st, ["x", "n"])
    assert power(st, 1, "x") == 3000 and can_attack(st, 0, "n")
    assert st.player(0).leader_rested


def test_eb03_002_vanilla():
    assert ready("EB03-002")


def test_eb03_003_uta():
    deck = ["V:1:1000"] * 10
    st = match(player(0, "VL:5000::Uta", don_active=5, don_given=5, hand=["V:2:5000", FX], deck=deck), player(1, OPP))
    play(st, 0, "EB03-003")
    _to_choice(st)
    assert FX not in [o.split(":")[-1] for o in _options(st)]
    _pick(st, [o for o in _options(st) if o.endswith("V:2:5000")])
    assert "V:2:5000" in _cids(st, 0) and len(st.player(0).hand) == 3
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:2:5000"], deck=deck), player(1, OPP))
    play(st, 0, "EB03-003")
    _drain(st)
    assert st.player(0).hand == ["V:2:5000"]


def test_eb03_004_carina():
    st = match(player(0, LEADER, characters=[ch("c", "EB03-004")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 6000 and "blocker" in keywords(st, 0, "c")
    st = match(player(0, LEADER, characters=[ch("c", "EB03-004"), ch("b", "V:5:6000")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "c") == 2000
    st = match(player(0, LEADER, characters=[ch("c", "EB03-004")]), player(1, OPP))
    assert power(st, 0, "c") == 2000


def test_eb03_005_sugar():
    dq = "V:3:5000:Donquixote Pirates"
    st = match(player(0, "VL:5000::Sugar", don_active=3, don_given=3, hand=[dq, "V:3:5000"]), player(1, OPP))
    play(st, 0, "EB03-005")
    _to_choice(st)
    assert all(o.endswith(dq) for o in _options(st))
    _drain(st)
    played = next(c for c in st.player(0).characters if c.card_id == dq)
    assert played.rested


def test_eb03_006_nami():
    st = match(player(0, "VL:5000:Alabasta", don_active=5, don_given=5), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    play(st, 0, "EB03-006")
    _drain(st)
    assert len(st.player(0).hand) == 1 and power(st, 0, "leader") == 0
    n = _ids(st, 0)[0]
    assert _activate(st, n)
    _drain(st)
    assert power(st, 1, "x") == 4000
    assert not _activate(st, n)
    st = match(player(0, LEADER, characters=[ch("n", "EB03-006")]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    assert not _activate(st, "n")


def test_eb03_007_baccarat():
    st = match(player(0, LEADER, hand=["V:3:6000", FX], characters=[ch("b", "EB03-007", rested=True)]), player(1, OPP))
    _ko_by_battle(st, "b")
    _to_choice(st)
    assert all(not o.endswith(FX) for o in _options(st))
    _drain(st)
    assert _cids(st, 0) == ["V:3:6000"]


def test_eb03_008_hibari():
    st = match(player(0, LEADER, don_active=3, don_given=3, characters=[ch("s", "V:3:5000:SWORD")]),
               player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert not any(a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog) if a["type"] == "attack")
    play(st, 0, "EB03-008")
    _pick(st, ["s"])
    assert any(a.get("attacker_iid") == "s" and a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog) if a["type"] == "attack")
    h = next(i for i in _ids(st, 0) if i != "s")
    assert _activate(st, h)
    _pick(st, ["x"])
    assert power(st, 1, "x") == 2000


def test_eb03_009_makino():
    st = match(player(0, LEADER, characters=[ch("m", "EB03-009"), ch("v", "V:2:3000"), ch("e", FX)]), player(1, OPP))
    assert _activate(st, "m")
    _to_choice(st)
    assert "e" not in _options(st) and "v" in _options(st)
    _pick(st, ["v"])
    assert power(st, 0, "v") == 5000 and _inst(st, 0, "m").rested


def test_eb03_010_monet():
    deck = ["V:3:2000", "VE:1", "V:1:1000", "V:4:5000", "V:2:3000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=5, don_given=5, deck=deck), player(1, OPP))
    play(st, 0, "EB03-010")
    _drain(st)
    assert _search_options(st) == ["V:1:1000", "VE:1"]
    _search_pick(st, ["VE:1"])
    assert st.player(0).hand == ["VE:1"]


def test_eb03_011_event():
    st = match(player(0, "EB03-001", don_active=1, don_given=1, hand=["EB03-011"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB03-011")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB03-011"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB03-011")
    _drain(st)
    assert power(st, 0, "leader") == 5000
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    take_trigger(st, 0, "EB03-011")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000


def test_eb03_012_otama():
    st = match(player(0, LEADER, characters=[ch("o", "EB03-012")]),
               player(1, OPP, don_active=2, characters=[ch("a", "V:3:3000:Animal"), ch("b", "V:3:3000"), ch("c", "V:4:3000:SMILE")]))
    assert _activate(st, "o")
    _to_choice(st)
    opts = _options(st)
    assert "a" in opts and "b" not in opts and "c" not in opts
    _pick(st, ["a"])
    assert _inst(st, 1, "a").rested


def test_eb03_013_carrot():
    st = match(player(0, LEADER, don_active=6, don_given=6, hand=["V:1:1000::Zou"]),
               player(1, OPP, characters=[ch("x", "V:5:5000", rested=True), ch("y", "V:5:5000")]))
    play(st, 0, "EB03-013")
    _drain(st)
    c = iid_of_card(st, 0, "EB03-013")
    assert _activate(st, c)
    _to_choice(st)
    assert _options(st) == ["x"]
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"] and "V:1:1000::Zou" in _cids(st, 0)
    st = match(player(0, LEADER, characters=[ch("c", "EB03-013")]), player(1, OPP, characters=[ch("x", "V:5:5000", rested=True)]))
    assert not _activate(st, "c")


def iid_of_card(st, seat, cid):
    return next(c.iid for c in st.player(seat).characters if c.card_id == cid)


def test_eb03_014_kuina():
    st = match(player(0, "VL:5000:::Slash", don_rested=2, don_given=2, characters=[ch("k", "EB03-014")]), player(1, OPP))
    assert _activate(st, "k")
    _drain(st)
    assert st.player(0).leader_don == 2
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("k", "EB03-014")]), player(1, OPP))
    assert not _activate(st, "k")


def test_eb03_015_camie():
    st = match(player(0, "VL:5000:Fish-Man", don_rested=1, don_given=1, characters=[ch("c", "EB03-015")]),
               player(1, OPP, characters=[ch("x", "V:2:3000"), ch("y", "V:3:3000")]))
    assert _activate(st, "c")
    _to_choice(st)
    assert "c" in _options(st) and "leader" in _options(st)  # Camie is Merfolk
    _pick(st, ["leader", "x"])
    assert st.player(0).leader_don == 1 and _inst(st, 1, "x").rested and not _inst(st, 1, "y").rested


def test_eb03_016_hiyori():
    st = match(player(0, "VL:5000:Land of Wano:Kouzuki Oden", don_active=1, don_given=2, don_rested=1), player(1, OPP))
    play(st, 0, "EB03-016")
    _drain(st)
    assert len(st.player(0).hand) == 1
    h = _ids(st, 0)[0]
    assert _activate(st, h)
    _drain(st)
    assert _ids(st, 0) == [] and st.player(0).leader_don == 1


def test_eb03_017_bonney():
    st = match(player(0, "VL:5000:Supernovas", don_active=5, don_given=6, don_rested=1), player(1, OPP, characters=[ch("x", "V:8:9000")]))
    play(st, 0, "EB03-017")
    _pick(st, ["x"])
    p = st.player(0)
    assert p.don_active == 1 and p.don_rested == 5
    assert "x" in st.player(1).deny_rest_until_opp_end_iids or "x" in st.player(1).deny_rest_iids


def test_eb03_018_tashigi():
    st = match(player(0, LEADER, characters=[ch("t", "EB03-018")]),
               player(1, OPP, don_active=6, don_given=6, hand=["OP15-100"]), turn_seat=1)
    assert "blocker" in keywords(st, 0, "t")
    play(st, 1, "OP15-100")
    _drain(st)
    assert _ids(st, 0) == ["t"]
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:1:1000"], characters=[ch("t", "EB03-018", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).hand == [] and not _inst(st, 0, "t").rested


def test_eb03_019_blocker():
    st = match(player(0, LEADER, characters=[ch("w", "EB03-019")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "w")


def test_eb03_020_event():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB03-020"], characters=[ch("a", "V:1:1000:FILM"), ch("b", "V:1:1000:FILM")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB03-020")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB03-020"], characters=[ch("a", "V:1:1000:FILM")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB03-020")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER, characters=[ch("r", "V:1:1000", rested=True)]), player(1, OPP))
    take_trigger(st, 0, "EB03-020")
    _pick(st, ["r"])
    assert not _inst(st, 0, "r").rested


def test_eb03_021_alvida():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:1:1000"], characters=[ch("m", "V:3:5000")]),
               player(1, OPP, characters=[ch("x", "V:5:4000"), ch("y", "V:5:5000")]))
    play(st, 0, "EB03-021")
    _to_choice(st)
    _pick(st, ["V:1:1000"])
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x", "m"])
    assert _ids(st, 1) == ["y"] and st.player(1).deck[-1] == "V:5:4000"
    assert "m" not in _ids(st, 0) and st.player(0).deck[-1] == "V:3:5000"


def test_eb03_022_isuka():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:5:5000")]))
    play(st, 0, "EB03-022")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert _ids(st, 1) == ["y"]


def _kaya(dest):
    deck = [f"V:{i}:1000" for i in range(1, 8)]
    st = match(player(0, LEADER, don_active=2, don_given=2, deck=list(deck)), player(1, OPP))
    play(st, 0, "EB03-023")
    for _ in range(20):
        if st.pending_search is None:
            break
        acts = legal_actions(st, 0, catalog)
        if st.pending_search.phase == "choose_dest":
            act(st, 0, {"type": "select_choice", "target_iid": f"deck:{dest}"})
        else:
            nxt = next((a for a in acts if a["type"] in {"skip_search", "order_search_bottom"}), None)
            act(st, 0, nxt)
    return st.player(0).deck


def test_eb03_023_kaya():
    assert _kaya("bottom") == ["V:6:1000", "V:7:1000", "V:1:1000", "V:2:1000", "V:3:1000", "V:4:1000", "V:5:1000"]
    assert sorted(_kaya("top")[:5]) == [f"V:{i}:1000" for i in range(1, 6)]


def test_eb03_024_vivi():
    st = match(player(0, LEADER, don_active=10, don_given=10, hand=["V:5:5000:Alabasta", "V:1:1000"]), player(1, OPP))
    play(st, 0, "EB03-024")
    _to_choice(st)
    assert all(o.endswith("Alabasta") for o in _options(st))
    _drain(st)
    assert "V:5:5000:Alabasta" in _cids(st, 0)
    assert not any(a["type"] == "play_card" for a in legal_actions(st, 0, catalog))


def test_eb03_025_hina():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:1:1000"], characters=[ch("m", "V:5:6000")]),
               player(1, OPP, characters=[ch("x", "V:5:6000"), ch("y", "V:5:7000")]))
    play(st, 0, "EB03-025")
    _to_choice(st)
    choose(st, 0, st.pending_choice.options[0])
    _to_choice(st)
    assert "y" not in _options(st) and "m" in _options(st)
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:5:6000"]


def test_eb03_026_hancock():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, hand=["V:1:1000"] * 4 + ["V:2:2000"]))
    play(st, 0, "EB03-026")
    _pick(st, ["V:2:2000"])
    assert len(st.player(1).hand) == 4 and st.player(1).deck[-1] in {"V:1:1000", "V:2:2000"}
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("h", "EB03-026"), ch("o", "V:1:1000"), ch("t", "V:2:2000")]),
               player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["o", "leader", "t"])
    assert "o" not in _ids(st, 0) and st.player(0).leader_don == 1 and _inst(st, 0, "t").don_attached == 1
    assert not _activate(st, "h")


def test_eb03_027_marguerite():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, characters=[ch("x", "V:5:7000"), ch("y", "V:5:6000")]))
    play(st, 0, "EB03-027")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert st.player(1).hand == ["V:5:7000"]


def test_eb03_028_yu():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "EB03-028")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).trash == ["V:1:1000"]
    y = _ids(st, 0)[0]
    assert _activate(st, y)
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("y", "EB03-028")]), player(1, OPP))
    assert _activate(st, "y")
    _drain(st)
    assert len(st.player(0).hand) == 5


def test_eb03_029_event():
    st = match(player(0, "VL:5000::Boa Hancock", don_active=5, don_given=5, hand=["V:6:7000:Kuja Pirates", "V:2:2000"]), player(1, OPP))
    play(st, 0, "EB03-029")
    _drain(st)
    assert "V:6:7000:Kuja Pirates" in _cids(st, 0) and st.player(0).don_active == 0
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB03-029"], characters=[ch("b", "V:6:7000::Boa Hancock")]),
               player(1, OPP, leader_don=3), turn_seat=1)
    st.player(0).characters[0].rested = True
    _counter(st, "EB03-029", "b")
    _pick(st, ["b"])
    assert power(st, 0, "b") == 10000
