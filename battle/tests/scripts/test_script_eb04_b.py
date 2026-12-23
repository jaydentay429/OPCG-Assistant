"""EB-04 purple, black and yellow cards (EB04-030 to EB04-061) run in script mode."""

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

AKP_L = "VL:5000:Animal Kingdom Pirates"
FOXY_L = "VL:5000:Foxy Pirates"
KID_L = "VL:5000:Kid Pirates"


def test_all_eb04_030_061_ready():
    for n in range(30, 62):
        assert ready(f"EB04-{n:03d}"), n


def _opp_effect_ko(st, target):
    """Seat 1 plays Kamakiri (OP15-100): K.O. up to 1 cost 6 or less, by effect."""
    st.player(1).hand.append("OP15-100")
    play(st, 1, "OP15-100")
    for _ in range(12):
        pc = st.pending_choice
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif pc is not None:
            choose(st, pc.seat, target if target in pc.options else pc.options[0])
        else:
            return


def _battle_ko(st, target):
    st.player(1).characters.append(ch("big", "V:9:20000"))
    attack_unblocked(st, 1, "big", target)
    _drain(st)


def test_eb04_030_kaido():
    st = match(player(0, AKP_L, don_active=9, don_given=9), player(1, OPP, characters=[ch("x", "V:7:7000")]))
    play(st, 0, "EB04-030")
    _drain(st)
    k = _ids(st, 0)[0]
    assert st.player(0).don_given == 7 and "rush" in keywords(st, 0, k) and _rested(st, 1) == ["x"]
    st = match(player(0, LEADER, don_rested=2, don_given=2, characters=[ch("k", "EB04-030", rested=True)]), player(1, OPP), turn_seat=1)
    _battle_ko(st, "k")
    assert _ids(st, 0) == ["k"] and st.player(0).don_given == 1


def test_eb04_031_king():
    st = match(player(0, AKP_L, characters=[ch("k", "EB04-031")]), player(1, OPP))
    assert _activate(st, "k")
    _drain(st)
    p = st.player(0)
    assert p.don_active == 1 and p.don_rested == 1
    st = match(player(0, AKP_L, characters=[ch("k", "EB04-031"), ch("k2", "EB04-031")]), player(1, OPP))
    _activate(st, "k")
    _drain(st)
    assert st.player(0).don_given == 0


def test_eb04_032_queen():
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["V:1:1000:Animal Kingdom Pirates"]), player(1, OPP))
    play(st, 0, "EB04-032")
    _drain(st)
    assert len(st.player(0).hand) == 2
    st = match(player(0, AKP_L, don_active=2, don_given=2, characters=[ch("q", "EB04-032")]), player(1, OPP))
    assert _activate(st, "q")
    _drain(st)
    p = st.player(0)
    assert p.don_rested == 3 and p.don_active == 0


def test_eb04_033_groggy_monsters():
    foxy = [ch("a", "V:1:1000:Foxy Pirates"), ch("b", "V:1:1000:Foxy Pirates")]
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=foxy), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "EB04-033")
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).don_given == 5
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=foxy[:1]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "EB04-033")
    _drain(st)
    assert _ids(st, 1) == ["x"]


def test_eb04_034_pudding():
    st = match(player(0, LEADER, hand=["VE:1"], trash=["VE:1"] * 3, characters=[ch("p", "EB04-034")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _drain(st)
    assert power(st, 0, "leader") == 7000
    st = match(player(0, LEADER, hand=["V:1:1000"], trash=["VE:1"] * 3, characters=[ch("p", "EB04-034")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_eb04_035_kamazo():
    st = match(player(0, KID_L, don_active=8, don_given=8, characters=[ch("k", "EB04-035")]),
               player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "EB04-033")
    _drain(st)
    assert st.player(0).don_given == 8
    st = match(player(0, LEADER, don_active=8, don_given=8, characters=[ch("k", "EB04-035")]), player(1, OPP))
    play(st, 0, "EB04-033")
    _drain(st)
    assert st.player(0).don_given == 7


def test_eb04_036_foxy():
    st = match(player(0, FOXY_L, don_active=8, don_given=8, deck=["V:1:1000"] * 5), player(1, OPP, characters=[ch("x", "V:9:9000")]))
    play(st, 0, "EB04-036")
    _drain(st)
    p = st.player(0)
    assert len(p.hand) == 1 and len(p.trash) == 1 and _rested(st, 1) == ["x"]
    f = _ids(st, 0)[0]
    assert _activate(st, f)
    _drain(st)
    assert st.player(0).don_given == 8


def test_eb04_037_porche():
    st = match(player(0, FOXY_L, don_active=1, don_given=1, deck=["V:1:1000", "V:2:2000:Foxy Pirates", "V:1:1000"]), player(1, OPP))
    play(st, 0, "EB04-037")
    _drain(st)
    _search_pick(st)
    assert st.player(0).hand == ["V:2:2000:Foxy Pirates"]


def test_eb04_038_rosinante_law():
    st = match(player(0, LEADER, don_active=6, don_given=6), player(1, OPP, don_active=6, don_given=6))
    play(st, 0, "EB04-038")
    _drain(st)
    assert len(st.player(0).hand) == 1 and st.player(0).don_active == 1
    st = match(player(0, LEADER, don_active=8, don_given=8), player(1, OPP, don_active=6, don_given=6))
    play(st, 0, "EB04-038")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_given == 8  # the condition covers 「Then」 too


def test_eb04_039_kid():
    st = match(player(0, LEADER, don_active=7, don_given=7, hand=["V:5:6000:Kid Pirates"]), player(1, OPP))
    play(st, 0, "EB04-039")
    _drain(st)
    assert st.player(0).don_active == 1
    k = _ids(st, 0)[0]
    st.player(0).don_active = 5
    st.player(0).don_given = 13
    assert _activate(st, k)
    _drain(st)
    assert _cids(st, 0) == ["V:5:6000:Kid Pirates"] and "EB04-039" in st.player(0).trash


def test_eb04_040_flame_dragon_torch():
    st = match(player(0, LEADER, don_active=7, don_given=7, characters=[ch("k", "V:7:9000::Kaido")]),
               player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "EB04-040")
    _drain(st)
    assert power(st, 0, "k") == 12000 and _rested(st, 1) == ["x"]
    st = match(player(0, LEADER, don_active=1, don_given=2, hand=["EB04-040"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB04-040")
    _drain(st)
    assert power(st, 0, "leader") == 9000 and st.player(0).don_given == 1


def test_eb04_041_stealth_black():
    st = match(player(0, "VL:5000::Sanji", don_active=4, don_given=4, trash=["V:6:6000::Sanji"]), player(1, OPP))
    play(st, 0, "EB04-041")
    _drain(st)
    assert _cids(st, 0) == ["V:6:6000::Sanji"]
    st = match(player(0, LEADER, hand=["V:1:1000"], deck=["V:2:2000"] * 4), player(1, OPP))
    take_trigger(st, 0, "EB04-041")
    _drain(st)
    assert len(st.player(0).hand) == 2


def test_eb04_042_alpha():
    st = match(player(0, LEADER, don_active=1, don_given=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "EB04-042")
    _drain(st)
    assert len(st.player(0).trash) == 3 and st.player(1).characters[0].cost_mod == -1


def test_eb04_043_kaku():
    st = match(player(0, LEADER, trash=["V:1:1000"] * 3, characters=[ch("x", "V:5:6000"), ch("k", "EB04-043")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    _opp_effect_ko(st, "x")
    assert len(st.player(0).characters) == 2 and st.player(0).trash == []
    st = match(player(0, LEADER, don_active=3, don_given=3), player(1, OPP))
    play(st, 0, "EB04-043")
    _drain(st)
    assert len(st.player(0).trash) == 2


def test_eb04_044_koby():
    st = match(player(0, "VL:5000:Navy", hand=["V:1:1000"], characters=[ch("k", "EB04-044")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    _opp_effect_ko(st, "k")
    assert _ids(st, 0) == ["k"] and st.player(0).hand == []
    st = match(player(0, LEADER, don_active=5, don_given=5, hand=["OP16-090"], characters=[ch("k", "EB04-044")]),
               player(1, OPP, characters=[ch("x", "V:1:1000")]))
    play(st, 0, "OP16-090")
    _drain(st)
    assert _ids(st, 1) == [] and len(st.player(0).hand) == 1


def test_eb04_045_ginny():
    st = match(player(0, "VL:5000:Revolutionary Army", characters=[ch("g", "EB04-045"), ch("a", "V:8:8000")]),
               player(1, OPP, characters=[ch("b", "V:9:9000")]))
    assert _activate(st, "g")
    _drain(st)
    assert power(st, 0, "leader") == 6000 and _rested(st, 0) == ["g"]
    st = match(player(0, "VL:5000:Revolutionary Army", characters=[ch("g", "EB04-045"), ch("a", "V:8:8000")]), player(1, OPP))
    _activate(st, "g")
    _drain(st)
    assert power(st, 0, "leader") == 5000


def test_eb04_046_doll():
    st = match(player(0, LEADER, characters=[ch("d", "EB04-046"), ch("n", "V:3:3000:Navy")]), player(1, OPP), turn_seat=1)
    from battle.engine import effective_character_cost
    assert effective_character_cost(st, 0, st.player(0).characters[1], catalog) == 5
    st.turn_seat = 0
    assert effective_character_cost(st, 0, st.player(0).characters[1], catalog) == 3


def test_eb04_047_helmeppo():
    st = match(player(0, LEADER, trash=["V:3:3000:SWORD"], characters=[ch("h", "EB04-047")]), player(1, OPP))
    assert _activate(st, "h")
    _drain(st)
    assert _cids(st, 0) == ["V:3:3000:SWORD"]


def test_eb04_048_lucci():
    st = match(player(0, "VL:5000:CP9", trash=["V:1:1000"] * 10, characters=[ch("l", "EB04-048")]), player(1, OPP))
    from battle.engine import effective_character_cost
    assert power(st, 0, "l") == 8000 and effective_character_cost(st, 0, st.player(0).characters[0], catalog) == 8
    st = match(player(0, LEADER, don_active=4, don_given=4, characters=[ch("x", "V:1:1000")]), player(1, OPP))
    play(st, 0, "EB04-048")
    _drain(st)
    assert len(st.player(0).hand) == 1 and len(st.player(0).characters) == 1


def test_eb04_049_finger_pistol():
    st = match(player(0, LEADER, don_active=4, don_given=4), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    play(st, 0, "EB04-049")
    _drain(st)
    assert _ids(st, 1) == []
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "EB04-049")
    _drain(st)
    assert st.player(1).characters == [] or _ids(st, 1) == []


def test_eb04_050_whip_into_shape():
    st = match(player(0, "VL:5000:SWORD", don_active=1, don_given=1, leader_don=1), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "EB04-050")
    _drain(st)
    assert any(a.get("attacker_iid") == "leader" and a.get("target_iid") == "x" for a in legal_actions(st, 0, catalog))
    st = match(player(0, LEADER, don_active=1, don_given=1, hand=["EB04-050"]), player(1, OPP, leader_don=1), turn_seat=1)
    _counter(st, "EB04-050")
    _drain(st)
    assert power(st, 0, "leader") == 8000


def test_eb04_051_emet():
    st = match(player(0, LEADER, characters=[ch("e", "EB04-051")]), player(1, OPP))
    assert not can_attack(st, 0, "e")
    st.player(1).characters.append(ch("big", "V:10:12000"))
    assert can_attack(st, 0, "e")
    st = match(player(0, LEADER, life=[]), player(1, OPP, characters=[ch("x", "V:5:6000")]))
    take_trigger(st, 0, "EB04-051")
    _drain(st)
    assert power(st, 1, "x") == 3000 and _cids(st, 0) == ["EB04-051"]


def test_eb04_052_sanji():
    st = match(player(0, LEADER, characters=[ch("s", "EB04-052")]), player(1, "VL:6000"))
    act(st, 0, {"type": "attack", "attacker_iid": "s", "target_iid": "leader"})
    _drain(st)
    assert power(st, 0, "s") == 6000
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, hand=["V:5:6000"], characters=[ch("s", "EB04-052")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    _opp_effect_ko(st, "s")
    assert _cids(st, 0) == ["V:5:6000"]


def test_eb04_053_sentomaru():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("s", "EB04-053")]), player(1, OPP, leader_don=1), turn_seat=1)
    _attack_me(st)
    act(st, 0, {"type": "block", "blocker_iid": "s"})
    _drain(st)
    assert len(st.player(0).hand) == 1


def test_eb04_054_kuma():
    st = match(player(0, LEADER, don_active=7, don_given=7, life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "EB04-054")
    _drain(st)
    assert len(st.player(0).life) == 3
    st = match(player(0, LEADER, characters=[ch("k", "EB04-054", rested=True)]), player(1, OPP), turn_seat=1)
    _battle_ko(st, "k")
    assert len(st.player(1).life) == 3 and len(st.player(1).hand) == 1


def test_eb04_055_kuma():
    st = match(player(0, LEADER, hand=["V:4:4000:Revolutionary Army"], characters=[ch("k", "EB04-055")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    _opp_effect_ko(st, "k")
    assert _cids(st, 0) == ["V:4:4000:Revolutionary Army"]
    st = match(player(0, "VL:5000:Revolutionary Army", life=["V:1:1000"]), player(1, OPP, life=["V:1:1000"] * 3))
    take_trigger(st, 0, "EB04-055")
    _drain(st)
    assert _cids(st, 0) == ["EB04-055"]
    st = match(player(0, "VL:5000:Revolutionary Army", life=["V:1:1000"] * 2), player(1, OPP, life=["V:1:1000"] * 4))
    take_trigger(st, 0, "EB04-055")
    _drain(st)
    assert _cids(st, 0) == []


def test_eb04_056_pacifista():
    st = match(player(0, LEADER, life=[], characters=[ch("p", "EB04-056"), ch("b", "V:1:1000::Jewelry Bonney")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "p")
    st = match(player(0, "VL:5000::Jewelry Bonney", life=[], characters=[ch("p", "EB04-056")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "p")
    st = match(player(0, LEADER, life=["V:1:1000"], characters=[ch("p", "EB04-056"), ch("b", "V:1:1000::Jewelry Bonney")]), player(1, OPP))
    assert "blocker" not in keywords(st, 0, "p")


def test_eb04_057_vegapunk():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, characters=[ch("s", "V:5:6000:Scientist"), ch("v", "EB04-057")]),
               player(1, OPP, don_active=5, don_given=5), turn_seat=1)
    _opp_effect_ko(st, "s")
    assert len(st.player(0).characters) == 2
    st = match(player(0, LEADER, characters=[ch("v", "EB04-057", don_attached=1)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "v")
    st.player(0).characters[0].don_attached = 0
    assert "blocker" not in keywords(st, 0, "v")


def test_eb04_058_borsalino():
    st = match(player(0, LEADER, don_active=5, don_given=5, life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "EB04-058")
    _drain(st)
    assert len(st.player(0).life) == 3 and "blocker" in keywords(st, 0, _ids(st, 0)[0])


def test_eb04_059_black_rope_dragon_twister():
    st = match(player(0, LEADER, don_active=6, don_given=6),
               player(1, OPP, characters=[ch("a", "V:6:6000"), ch("b", "V:5:5000")]))
    play(st, 0, "EB04-059")
    _drain(st)
    assert _ids(st, 1) == [] and st.player(0).life_face and st.player(0).life_face[0]
    st = match(player(0, LEADER, don_active=6, don_given=6, characters=[ch("m", "V:1:1000")] * 2),
               player(1, OPP, characters=[ch("a", "V:6:6000"), ch("b", "V:5:5000")]))
    play(st, 0, "EB04-059")
    _drain(st)
    assert len(st.player(1).characters) == 2


def test_eb04_060_hawk_gatling():
    st = match(player(0, LEADER, don_active=2, don_given=2, hand=["V:3:3000:Egghead"]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    play(st, 0, "EB04-060")
    _drain(st)
    p = st.player(0)
    assert p.life[0] == "V:3:3000:Egghead" and p.life_face[0] and len(p.life) == 4 and power(st, 1, "x") == 2000


def test_eb04_061_luffy():
    st = match(player(0, LEADER, don_active=9, don_given=9, life=["V:1:1000"], hand=["V:1:1000"]), player(1, OPP))
    play(st, 0, "EB04-061")
    _drain(st)
    l = _ids(st, 0)[0]
    st.turn_seat = 1
    assert power(st, 0, "leader") == 7000 and "blocker" in keywords(st, 0, l)
