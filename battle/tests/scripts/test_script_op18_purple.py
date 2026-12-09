"""OP-18 purple cards (OP18-060 to OP18-078) run in script mode."""

from __future__ import annotations

from harness import (
    act,
    attack_unblocked,
    can_attack,
    catalog,
    ch,
    choose,
    confirm,
    iid_of,
    keywords,
    legal_actions,
    match,
    play,
    player,
    power,
    ready,
)

CD = "V:4:6000:Celestial Dragons"
CD_BIG = "V:6:7000:Celestial Dragons"
SHC = "V:4:5000:Straw Hat Crew"
STAGE5 = "VS:5"
STAGE6 = "VS:6"
LEADER = "OP18-060"
OPP = "OP01-001"


def _drain(st):
    for _ in range(12):
        if st.pending_effect is not None:
            confirm(st, st.pending_effect.seat, True)
        elif st.pending_choice is not None:
            pc = st.pending_choice
            choose(st, pc.seat, pc.options[0])
        else:
            return


def _stage(iid, cid=STAGE5, **kw):
    return ch(iid, cid, **kw)


def _don_total(p):
    return int(p.don_active) + int(p.don_rested) + int(p.leader_don) + sum(c.don_attached for c in p.characters)


def test_all_purple_scripts_ready():
    for cid in ["OP18-060", "OP18-061", "OP18-063", "OP18-064", "OP18-065", "OP18-066", "OP18-067", "OP18-070",
                "OP18-072", "OP18-074", "OP18-075", "OP18-076", "OP18-077", "OP18-078"]:
        assert ready(cid), cid
    assert ready("OP18-062") and ready("OP18-073")  # vanilla


def test_op18_060_gunko_leader_draws_when_played_from_trash():
    st = match(player(0, LEADER, hand=["V:1:1000"], trash=[CD], don_active=10, don_given=10), player(1, OPP))
    play(st, 0, "OP18-065")
    confirm(st, 0, True)  # DON!! -1
    _drain(st)
    assert any(c.card_id == CD for c in st.player(0).characters)
    # Hand: V:1:1000 + 2 drawn - 1 trashed = 2
    assert len(st.player(0).hand) == 2


def test_op18_060_gunko_activate_needs_8000_after_cost():
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("b", "V:8:8000")]), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_active == 1
    st = match(player(0, LEADER, hand=["V:1:1000"], characters=[ch("s", "V:7:7000")]), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).don_active == 0  # cost paid, no DON!!


def test_op18_061_iceburg_takes_stages_or_water_seven():
    deck = ["VS:3", "V:1:1000:Water Seven", "V:1:1000", "VE:1", "V:2:2000:Water Seven", "V:9:9000"]
    st = match(player(0, LEADER, deck=deck, don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP18-061")
    ps = st.pending_search
    assert ps is not None
    picks = [a for a in legal_actions(st, 0, catalog) if "search" in a["type"] and a.get("card_id")]
    ids = {a["card_id"] for a in picks}
    assert ids <= {"VS:3", "V:1:1000:Water Seven", "V:2:2000:Water Seven"} and "VS:3" in ids
    assert "VE:1" not in ids and "V:1:1000" not in ids


def test_op18_063_kiwi_mozu_ko_stage_for_rested_don():
    st = match(player(0, LEADER, don_active=3, don_given=3, stages=[_stage("s"), _stage("big", STAGE6)]), player(1, OPP))
    play(st, 0, "OP18-063")
    confirm(st, 0, True)
    assert st.pending_choice.options == ["s"]  # cost 6 Stage not allowed
    choose(st, 0, "s")
    assert [s.iid for s in st.player(0).stages] == ["big"]
    assert st.player(0).don_rested == 4


def test_op18_064_killingham_two_deny_attacks():
    st = match(player(0, LEADER, don_active=5, don_given=5),
               player(1, OPP, characters=[ch("a", "V:5:7000"), ch("b", "V:3:5000"), ch("c", "V:6:8000")]))
    play(st, 0, "OP18-064")
    confirm(st, 0, True)
    assert _don_total(st.player(0)) == 4  # DON!! -1 paid
    assert set(st.pending_choice.options) == {"a", "b"}
    choose(st, 0, "a")
    _drain(st)
    assert set(st.player(1).deny_attack_until_opp_end_iids) == {"a", "b"}


def test_op18_064_killingham_on_ko_returns_from_trash():
    st = match(player(0, LEADER, don_active=2, don_given=2, characters=[ch("k", "OP18-064", rested=True)]),
               player(1, OPP, leader_don=2), turn_seat=1)
    attack_unblocked(st, 1, "leader", "k")
    confirm(st, 0, True)
    _drain(st)
    assert any(c.card_id == "OP18-064" for c in st.player(0).characters)
    assert _don_total(st.player(0)) == 1


def test_op18_065_gunko_blocker_and_power_cap():
    st = match(player(0, LEADER, trash=[CD, CD_BIG, "V:4:6000"], don_active=10, don_given=10), player(1, OPP))
    play(st, 0, "OP18-065")
    assert "blocker" in keywords(st, 0, iid_of(st, 0, "OP18-065"))
    confirm(st, 0, True)
    opts = st.pending_choice.options
    assert any(CD in o for o in opts) and not any(CD_BIG in o or o.endswith(":V:4:6000") for o in opts)


def test_op18_066_zambai_rush_for_stage():
    st = match(player(0, LEADER, don_active=5, don_given=5, stages=[_stage("s")]), player(1, OPP))
    play(st, 0, "OP18-066")
    z = iid_of(st, 0, "OP18-066")
    assert not can_attack(st, 0, z)
    act(st, 0, {"type": "activate_main", "source_iid": z})
    _drain(st)
    assert st.player(0).stages == [] and can_attack(st, 0, z)


def test_op18_067_smoothie_needs_big_mom_card():
    st = match(player(0, LEADER, hand=["V:1:1000:Big Mom Pirates", "V:1:1000"], don_active=1, don_given=1), player(1, OPP))
    play(st, 0, "OP18-067")
    confirm(st, 0, True)
    assert st.pending_choice.options == ["hand:0:V:1:1000:Big Mom Pirates"]
    choose(st, 0, "hand:0:V:1:1000:Big Mom Pirates")
    assert len(st.player(0).hand) == 3


def test_op18_070_tom_returns_two_stages():
    st = match(player(0, LEADER, hand=["V:1:1000"], trash=["VS:3", "VS:4", "V:1:1000", "VS:5"], don_active=2, don_given=2),
               player(1, OPP))
    play(st, 0, "OP18-070")
    confirm(st, 0, True)
    _drain(st)
    stages_in_hand = [c for c in st.player(0).hand if c.startswith("VS:")]
    assert len(stages_in_hand) == 2 and _don_total(st.player(0)) == 1


def test_op18_072_franky_family_only_on_played_turn():
    st = match(player(0, LEADER, don_active=5, don_given=5, stages=[_stage("s"), _stage("s2")]),
               player(1, OPP, characters=[ch("t", "V:3:5000")]))
    play(st, 0, "OP18-072")
    f = iid_of(st, 0, "OP18-072")
    assert "blocker" in keywords(st, 0, f)
    act(st, 0, {"type": "activate_main", "source_iid": f})
    _drain(st)
    assert power(st, 1, "t") == 2000
    st = match(player(0, LEADER, stages=[_stage("s")], characters=[ch("f", "OP18-072")]),
               player(1, OPP, characters=[ch("t", "V:3:5000")]))
    act(st, 0, {"type": "activate_main", "source_iid": "f"})
    _drain(st)
    assert st.player(0).stages == [] and power(st, 1, "t") == 5000  # cost paid, nothing else


def _counter_with(st, cid):
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    act(st, 0, {"type": "block", "blocker_iid": None})
    ev = [a for a in legal_actions(st, 0, catalog) if a.get("card_id") == cid]
    assert ev, legal_actions(st, 0, catalog)
    act(st, 0, ev[0])
    _drain(st)


def test_op18_074_counter_needs_cost5_stage():
    st = match(player(0, LEADER, hand=["OP18-074"], don_active=1, don_given=1, stages=[_stage("s")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter_with(st, "OP18-074")
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, hand=["OP18-074"], don_active=1, don_given=1, stages=[_stage("s", "VS:4")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    _counter_with(st, "OP18-074")
    assert power(st, 0, "leader") == 5000


def test_op18_074_has_trigger():
    from battle.effects import card_has_trigger

    assert card_has_trigger(catalog("OP18-074"))


def test_op18_075_sunny_draws_gains_don_and_stands_straw_hat():
    st = match(player(0, LEADER, don_active=5, don_given=5), player(1, OPP))
    hand0 = len(st.player(0).hand)
    play(st, 0, "OP18-075")
    _drain(st)
    assert len(st.player(0).hand) == hand0 + 1 and st.player(0).don_rested == 6
    st = match(player(0, LEADER, don_active=2, don_given=2, stages=[_stage("sun", "OP18-075")],
                      characters=[ch("s", SHC, rested=True), ch("o", "V:4:5000", rested=True)]), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "sun"})
    _drain(st)
    sun = st.player(0).stages[0]
    assert sun.rested and _don_total(st.player(0)) == 0
    assert not next(c for c in st.player(0).characters if c.iid == "s").rested
    assert next(c for c in st.player(0).characters if c.iid == "o").rested


def test_op18_076_shark_submerge_on_opponent_attack():
    st = match(player(0, LEADER, stages=[_stage("sh", "OP18-076")], characters=[ch("a", "V:1:1000"), ch("b", "V:1:2000")]),
               player(1, OPP, leader_don=1), turn_seat=1)
    act(st, 1, {"type": "attack", "attacker_iid": "leader", "target_iid": "leader"})
    confirm(st, 0, True)
    _drain(st)
    assert st.player(0).stages[0].rested
    assert power(st, 0, "leader") == 6000
    assert power(st, 0, "a") == 2000 and power(st, 0, "b") == 3000


def test_op18_077_white_hobby_horse_rush_character():
    st = match(player(0, LEADER, stages=[_stage("w", "OP18-077")], hand=[SHC], don_active=4, don_given=4), player(1, OPP))
    play(st, 0, SHC)
    s = iid_of(st, 0, SHC)
    act(st, 0, {"type": "activate_main", "source_iid": "w"})
    _drain(st)
    assert "rush_character" in keywords(st, 0, s)


def test_op18_078_mini_merry_gives_up_to_four():
    st = match(player(0, LEADER, don_rested=5, stages=[_stage("m", "OP18-078")],
                      characters=[ch("a", "V:1:1000"), ch("b", "V:1:1000"), ch("c", "V:1:1000"), ch("d", "V:1:1000")]),
               player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "m"})
    _drain(st)
    p = st.player(0)
    given = [p.leader_don] + [c.don_attached for c in p.characters]
    assert sum(given) == 4 and max(given) == 1 and p.don_rested == 1


def test_op18_070_tom_can_stop_after_one():
    st = match(player(0, LEADER, hand=["V:1:1000"], trash=["VS:3", "VS:4"], don_active=2, don_given=2), player(1, OPP))
    play(st, 0, "OP18-070")
    confirm(st, 0, True)
    choose(st, 0, "don:active")  # DON!! -1
    choose(st, 0, "hand:0:V:1:1000")  # trash cost
    choose(st, 0, "trash:0:VS:3")
    choose(st, 0, None)
    assert st.pending_choice is None
    assert len([c for c in st.player(0).hand if c.startswith("VS:")]) == 1


def test_op18_074_trigger_returns_stages():
    from harness import take_trigger

    st = match(player(0, LEADER, trash=["VS:3", "VS:4"], don_active=1, don_given=1), player(1, OPP))
    take_trigger(st, 0, "OP18-074")
    _drain(st)
    assert sorted(c for c in st.player(0).hand if c.startswith("VS:")) == ["VS:3", "VS:4"]
    assert _don_total(st.player(0)) == 0
