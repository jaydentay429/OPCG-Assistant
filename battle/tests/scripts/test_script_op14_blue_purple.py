"""OP-14 blue and purple cards (OP14-040 to OP14-078) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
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


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _ids(st, seat):
    return [c.iid for c in st.player(seat).characters]


def _cids(st, seat):
    return [c.card_id for c in st.player(seat).characters]


def _rested(st, seat):
    return sorted(c.iid for c in st.player(seat).characters if c.rested)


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


def _don_total(st, seat):
    p = st.player(seat)
    return p.don_active + p.don_rested + p.leader_don + sum(c.don_attached for c in p.characters)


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
    _drain(st)


def test_all_eb04_001_029_ready():
    for n in range(1, 30):
        assert ready(f"EB04-{n:03d}"), n


def test_eb04_001_bonney_leader():
    st = match(player(0, "EB04-001", life=["V:1:1000"]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, "EB04-001", life=["V:1:1000"] * 2), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert _activate(st, "leader")
    _drain(st)
    assert power(st, 1, "x") == 2000 and len(st.player(0).life) == 1
SN_L = "VL:5000:Supernovas"


def _pick(st, want):
    for _ in range(12):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif pc is not None:
            nxt = next((w for w in want if w in pc.options), None)
            if nxt is None:
                choose(st, pc.seat, pc.options[0])
            else:
                want = list(want)
                want.remove(nxt)
                choose(st, pc.seat, nxt)
        else:
            return


FM_L = "VL:5000:Fish-Man"
DQ_L = "VL:5000:Donquixote Pirates"


def _ko_by_battle(st, target):
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", target)


def test_all_op14_040_078_ready():
    for n in range(40, 79):
        assert ready(f"OP14-{n:03d}"), n


def test_op14_040_jinbe_leader():
    st = match(player(0, "OP14-040", don_rested=2, don_given=2, hand=["V:1:1000"], characters=[ch("f", "V:3:3000:Fish-Man")]), player(1, OPP))
    assert _activate(st, "leader")
    _pick(st, ["f"])
    assert st.player(0).characters[0].don_attached == 2


def test_op14_041_hancock_leader():
    st = match(player(0, "OP14-041", don_active=2, don_given=2, hand=["V:1:1000"], deck=["V:2:2000"] * 5), player(1, OPP), turn_seat=1)
    from battle.effects import apply_ops
    apply_ops(st, 0, [{"op": "play_from_hand", "count": 1, "optional": False, "card_type": "character", "from_zone": "hand"}], catalog)
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"]
    st = match(player(0, "OP14-041", leader_don=1, characters=[ch("k", "V:5:5000:Kuja Pirates", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "k")
    _drain(st)
    assert len(st.player(1).life) == 3 and len(st.player(1).hand) == 1


def test_op14_042_arlong():
    st = match(player(0, FM_L, don_active=1, don_given=1, deck=["V:1:1000", "V:2:2000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-042")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000"]


def test_op14_043_aladine():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:3:3000:Merfolk"]), player(1, OPP))
    play(st, 0, "OP14-043")
    _drain(st)
    assert "V:3:3000:Merfolk" in _cids(st, 0)
    st = match(player(0, LEADER, characters=[ch("a", "OP14-043", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "a")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op14_044_newgate():
    st = match(player(0, LEADER, don_active=8, don_given=8, deck=["V:1:1000:Whitebeard Pirates", "V:2:2000", "V:3:3000"]), player(1, OPP))
    play(st, 0, "OP14-044")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).trash) == 1
    st = match(player(0, LEADER, don_active=8, don_given=8, deck=["V:1:1000", "V:2:2000"]), player(1, OPP))
    play(st, 0, "OP14-044")
    _drain(st)
    assert st.player(0).hand == []


def test_op14_045_kuroobi():
    st = match(player(0, LEADER, don_active=3, don_given=3, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-045")
    _drain(st)
    k = _ids(st, 0)[0]
    st.player(0).characters[0].summoning_sick = True
    assert not can_attack(st, 0, k)
    from battle.effects import apply_ops
    apply_ops(st, 0, [{"op": "trash_hand", "count": 1, "owner": "self", "optional": False, "card_id": "VE:1"}], catalog)
    from battle.engine import fire_hand_trash_by_effect
    fire_hand_trash_by_effect(st, 0, catalog)
    assert can_attack(st, 0, k)


def test_op14_046_koala():
    st = match(player(0, FM_L, characters=[ch("k", "OP14-046")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000 and "OP14-046" in st.player(0).trash


def test_op14_047_shirahoshi():
    st = match(player(0, LEADER, don_active=4, don_given=4, hand=["V:3:3000:Fish-Man"], deck=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "OP14-047")
    _pick(st, ["hand:0:V:3:3000:Fish-Man"])
    assert "V:3:3000:Fish-Man" in _cids(st, 0)


def test_op14_048_shiryu():
    st = match(player(0, LEADER, don_active=8, don_given=8, hand=["V:1:1000", "V:2:2000"]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "OP14-048")
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).hand == [] and len(st.player(0).trash) == 2


def test_op14_049_jinbe():
    st = match(player(0, LEADER, don_active=10, don_given=10), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "OP14-049")
    _pick(st, ["x"])
    assert len(st.player(0).hand) == 2 and _ids(st, 1) == []


def test_op14_050_chew():
    st = match(player(0, FM_L, don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP14-050")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op14_051_hatchan():
    st = match(player(0, LEADER, characters=[ch("h", "OP14-051", rested=True, don_attached=2)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "h")
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_op14_052_hannyabal():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:6:6000:Impel Down", "V:1:1000", "V:1:1000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-052")
    _pick(st, ["hand:1:V:1:1000", "hand:1:V:1:1000", "hand:1:V:1:1000", "hand:0:V:6:6000:Impel Down"])
    assert "V:6:6000:Impel Down" in _cids(st, 0)


def test_op14_053_vista():
    st = match(player(0, "VL:6000", characters=[ch("v", "OP14-053")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "v") == 6000
    st.turn_seat = 0
    assert power(st, 0, "v") == 4000


def test_op14_054_fisher_tiger():
    st = match(player(0, FM_L, don_active=6, don_given=6, hand=["V:1:1000"] * 4), player(1, OPP))
    play(st, 0, "OP14-054")
    _drain(st)
    assert len(st.player(0).hand) == 7
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert len(st.player(0).hand) == 5


def test_op14_055_vanilla():
    assert ready("OP14-055")


def test_op14_056_wadatsumi():
    st = match(player(0, LEADER, characters=[ch("w", "OP14-056")]), player(1, OPP))
    assert not can_attack(st, 0, "w")


def test_op14_057_dont_worry():
    st = match(player(0, FM_L, don_active=2, don_given=2, characters=[ch("f", "V:1:1000:Merfolk"), ch("o", "V:1:1000")]), player(1, OPP))
    play(st, 0, "OP14-057")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and power(st, 0, "f") == 2000 and power(st, 0, "o") == 1000


def test_op14_058_shoulder_throw():
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["V:3:3000:Fish-Man"]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "OP14-058")
    _pick(st, ["don", "hand:0:V:3:3000:Fish-Man", "x"])
    assert "V:3:3000:Fish-Man" in _cids(st, 0) and _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP14-058"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-058")
    _drain(st)
    assert power(st, 0, "leader") == 8000 and len(st.player(0).hand) == 1


def test_op14_059_take_me_with_you():
    st = match(player(0, "VL:5000::Jinbe", don_active=1, don_given=1, hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "OP14-059")
    _drain(st)
    assert len(st.player(0).hand) == 3
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    take_trigger(st, 0, "OP14-059")
    _pick(st, ["x"])
    assert _ids(st, 1) == []


def test_op14_060_doflamingo_leader():
    st = match(player(0, "OP14-060", don_active=1, don_given=1, characters=[ch("d", "V:3:3000:Donquixote Pirates")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _pick(st, ["don", "d"])
    assert st.attack.target_iid == "d" and st.player(0).don_given == 0


def test_op14_061_vergo():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("d", "V:3:3000:Donquixote Pirates"), ch("v", "OP14-061")]),
               player(1, OPP, don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["d"])
    assert len(st.player(0).characters) == 2 and st.player(0).don_given == 0
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("v", "OP14-061")]), player(1, OPP, characters=[ch("x", "V:3:5000")]))
    act(st, 0, {"type": "attack", "attacker_iid": "v", "target_iid": "leader"})
    _pick(st, ["don", "x"])
    assert power(st, 1, "x") == 3000


def test_op14_062_gladius():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("g", "OP14-062", rested=True)]),
               player(1, OPP, characters=[ch("x", "V:5:6000")]), turn_seat=1)
    _ko_by_battle(st, "g")
    _pick(st, ["don", "opt:0", "x"])
    assert "x" not in _ids(st, 1)


def test_op14_063_sugar():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP14-063")
    _drain(st)
    assert st.player(0).don_given == 5
    st = match(player(0, LEADER, hand=["V:5:5000:Donquixote Pirates"], characters=[ch("s", "OP14-063", rested=True)]),
               player(1, OPP, don_active=6, don_given=6), turn_seat=1)
    _ko_by_battle(st, "s")
    _drain(st)
    assert _cids(st, 0) == ["V:5:5000:Donquixote Pirates"]


def test_op14_064_giolla():
    st = match(player(0, LEADER, characters=[ch("g", "OP14-064", rested=True)]), player(1, OPP, characters=[ch("x", "V:1:0")]), turn_seat=1)
    _ko_by_battle(st, "g")
    _pick(st, ["x"])
    assert st.player(0).don_rested == 1 and "x" not in _ids(st, 1)


def test_op14_065_senor_pink():
    st = match(player(0, LEADER, characters=[ch("s", "OP14-065", rested=True)]), player(1, OPP, don_active=3, don_given=3), turn_seat=1)
    _ko_by_battle(st, "s")
    _drain(st)
    assert st.player(1).don_given == 2


def test_op14_066_vanilla():
    assert ready("OP14-066")


def test_op14_067_dellinger():
    st = match(player(0, LEADER, characters=[ch("d", "OP14-067", rested=True)], deck=["V:1:1000:Donquixote Pirates", "V:1:1000"] * 3),
               player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "d")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:1:1000:Donquixote Pirates"] and st.player(0).don_rested == 1


def test_op14_068_trebol():
    st = match(player(0, DQ_L, don_active=1, don_given=1, characters=[ch("t", "OP14-068"), ch("v", "OP14-061")]),
               player(1, OPP, characters=[ch("x", "V:3:5000")], don_active=5, don_given=5, hand=["OP15-100"]), turn_seat=1)
    play(st, 1, "OP15-100")
    _pick(st, ["v"])
    assert st.player(0).don_given == 1 and st.player(0).don_rested == 1


def test_op14_069_doflamingo():
    st = match(player(0, DQ_L, don_active=13, don_given=13), player(1, OPP, characters=[ch("x", "V:8:8000")]))
    play(st, 0, "OP14-069")
    _pick(st, ["don", "opt:0", "x"])
    assert _ids(st, 1) == []
    st = match(player(0, LEADER, don_active=13, don_given=13), player(1, OPP, characters=[ch("a", "V:7:7000"), ch("b", "V:6:6000")]))
    play(st, 0, "OP14-069")
    _pick(st, ["don", "opt:1", "a", "b"])
    st.turn_seat = 1
    assert not can_attack(st, 1, "a") and not can_attack(st, 1, "b")


def test_op14_070_buffalo():
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", "OP14-070")]),
               player(1, OPP, don_active=4, don_given=4, hand=["OP14-032"]), turn_seat=1)
    play(st, 1, "OP14-032")
    _drain(st)
    h = _ids(st, 1)[0]
    from battle.effects import apply_ops
    apply_ops(st, 1, [{"op": "rest_opponent_character", "count": 1, "optional": False, "card_id": "OP14-032", "source_iid": h}], catalog)
    _drain(st)
    assert not st.player(0).characters[0].rested and st.player(0).don_given == 0


def test_op14_071_pica():
    st = match(player(0, DQ_L, characters=[ch("p", "OP14-071")]), player(1, OPP))
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    assert st.player(0).don_given == 1


def test_op14_072_baby5():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP))
    play(st, 0, "OP14-072")
    _drain(st)
    assert st.player(0).don_given == 5
    st = match(player(0, LEADER, don_active=1, don_given=1, characters=[ch("b", "OP14-072", rested=True)]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "b")
    _pick(st, ["don"])
    assert len(st.player(0).life) == 5 and st.player(0).don_given == 0


def test_op14_074_monet():
    st = match(player(0, LEADER, characters=[ch("m", "OP14-074", rested=True)], hand=["V:1:1000"]), player(1, OPP), turn_seat=1)
    _ko_by_battle(st, "m")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 2 and p.don_rested == 2


def test_op14_073_vanilla():
    assert ready("OP14-073")


def test_op14_075_lao_g():
    st = match(player(0, LEADER, characters=[ch("l", "OP14-075", rested=True)]), player(1, OPP, characters=[ch("x", "V:3:5000")]), turn_seat=1)
    _ko_by_battle(st, "l")
    _pick(st, ["x"])
    assert power(st, 1, "x") == 3000 and st.player(0).don_rested == 1


def test_op14_076_ever_white():
    st = match(player(0, DQ_L, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "OP14-076")
    _drain(st)
    assert st.player(0).don_given == 4


def test_op14_077_penta_chromatic():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["OP14-077"]), player(1, OPP, leader_don=1, characters=[ch("x", "V:5:6000")]),
               turn_seat=1)
    _counter(st, "OP14-077")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 9000 and st.player(0).don_given == 3


def test_op14_078_bullet_string():
    st = match(player(0, DQ_L, don_active=3, don_given=3, hand=["OP14-078"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "OP14-078")
    _pick(st, ["don", "leader"])
    assert power(st, 0, "leader") == 9000
