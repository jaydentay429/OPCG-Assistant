"""ST-11 to ST-20 cards run in script mode."""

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
    _search_options,
    _search_pick,
    _to_choice,
)
from test_script_st21_38_a import _opp_effect_ko

from battle.engine import effective_character_cost

LEADER = "VL:5000"
OPP = "VL:5000"
SHC = "Straw Hat Crew"
UNSUPPORTED: set[str] = set()


def _attack(st, iid, target="leader"):
    act(st, 0, {"type": "attack", "attacker_iid": iid, "target_iid": target})


def _opp_attacks(st, target="leader", attacker="leader"):
    st.turn_seat = 1
    st.player(1).leader_don = max(1, st.player(1).leader_don)
    act(st, 1, {"type": "attack", "attacker_iid": attacker, "target_iid": target})


def _look_keep(st):
    """Finish a 'look at N and put back' prompt in the order shown."""
    for _ in range(12):
        acts = legal_actions(st, 0, catalog)
        nxt = next((a for a in acts if a["type"] in {"order_search_bottom", "order_search_top", "confirm_search"}), None)
        if st.pending_choice is not None and st.pending_choice.options and str(st.pending_choice.options[0]).startswith("deck:"):
            choose(st, 0, st.pending_choice.options[0])
        elif st.pending_search is not None and nxt is not None:
            act(st, 0, nxt)
        else:
            break
    _drain(st)


def test_all_st11_20_ready():
    tops = {11: 5, 12: 17, 13: 19, 14: 17, 15: 5, 16: 5, 17: 5, 18: 5, 19: 5, 20: 5}
    for set_n, top in tops.items():
        for n in range(1, top + 1):
            cid = f"ST{set_n}-{n:03d}"
            assert ready(cid) == (cid not in UNSUPPORTED), cid


# ================================================================ ST-11
def test_st11_001_uta_leader():
    st = match(player(0, "ST11-001", leader_don=1, deck=["V:1:1000:FILM", "V:2:2000"]), player(1, OPP))
    _attack(st, "leader")
    _search_pick(st, ["V:1:1000:FILM"])
    assert "V:1:1000:FILM" in st.player(0).hand


def test_st11_002_uta():
    st = match(player(0, LEADER, hand=["VE:1:FILM"], characters=[ch("u", "ST11-002"), ch("f", "V:1:1000:FILM", rested=True)]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "u")
    act(st, 0, {"type": "end_turn"})
    _pick(st, ["hand:0:VE:1:FILM", "f"])
    assert not _inst(st, 0, "f").rested and "VE:1:FILM" in st.player(0).trash


def test_st11_003_backlight():
    st = match(player(0, "ST11-001", don_active=2), player(1, OPP, characters=[ch("x", "V:5:5000", rested=True)]))
    play(st, 0, "ST11-003")
    _pick(st, ["opt:1", "x"])
    assert not st.player(1).characters
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST11-003")
    _drain(st)
    assert not _inst(st, 1, "x").rested


def test_st11_004_new_genesis():
    deck = ["ST11-004", "V:1:1000:FILM", "V:2:2000"]
    st = match(player(0, "ST11-001", don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST11-004")
    _drain(st)
    assert "ST11-004" not in _search_options(st)
    _search_pick(st, ["V:1:1000:FILM"])
    assert "V:1:1000:FILM" in st.player(0).hand and st.player(0).don_active == 1


def test_st11_005_im_invincible():
    st = match(player(0, "ST11-001", don_active=3, leader_rested=True), player(1, OPP))
    play(st, 0, "ST11-005")
    _drain(st)
    assert not st.player(0).leader_rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST11-005")
    _pick(st, ["leader"])
    st.turn_seat = 0
    assert power(st, 0, "leader") == 6000


# ================================================================ ST-12
def test_st12_001_zoro_sanji_leader():
    st = match(player(0, "ST12-001", leader_don=1, characters=[ch("a", "V:2:2000"), ch("b", "V:4:7000", rested=True)]), player(1, OPP))
    _attack(st, "leader")
    _pick(st, ["a", "b"])
    assert "V:2:2000" in st.player(0).hand and not _inst(st, 0, "b").rested


def test_st12_002_kuina():
    st = match(player(0, LEADER, characters=[ch("k", "ST12-002")]), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    assert _activate(st, "k")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested and _inst(st, 0, "k").rested
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST12-002")
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST12-002"]


def test_st12_003_mihawk():
    hand = ["V:4:4000:Muggy Kingdom", "V:3:3000::Zoro:Slash", "V:3:3000", "V:3:3000::Dracule Mihawk:Slash"]
    st = match(player(0, LEADER, don_active=3, hand=hand), player(1, OPP))
    play(st, 0, "ST12-003")
    _to_choice(st)
    opts = _options(st)
    assert "hand:0:V:4:4000:Muggy Kingdom" in opts and "hand:1:V:3:3000::Zoro:Slash" in opts
    assert "hand:2:V:3:3000" not in opts and "hand:3:V:3:3000::Dracule Mihawk:Slash" not in opts
    _pick(st, ["hand:1:V:3:3000::Zoro:Slash"])
    zoro = [c for c in st.player(0).characters if c.card_id == "V:3:3000::Zoro:Slash"]
    assert zoro and zoro[0].rested


def test_st12_004_vanilla():
    for cid in ("ST12-004", "ST12-005", "ST12-009", "ST12-015"):
        assert ready(cid)


def test_st12_005_vanilla():
    assert ready("ST12-005")


def test_st12_006_yosaku_johnny():
    st = match(player(0, LEADER, characters=[ch("y", "ST12-006", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:2:2000", rested=True)]))
    _attack(st, "y")
    _pick(st, ["opt:1", "x"])
    assert not st.player(1).characters


def test_st12_007_rika():
    st = match(player(0, LEADER, don_active=4, characters=[ch("z", "V:4:4000::Zoro:Slash", rested=True)]), player(1, OPP, life=["V:1:1000"] * 3))
    play(st, 0, "ST12-007")
    _pick(st, ["don", "don", "z"])
    assert not _inst(st, 0, "z").rested


def test_st12_008_zoro():
    st = match(player(0, LEADER, characters=[ch("z", "ST12-008", don_attached=1)]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    _attack(st, "z")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_st12_009_vanilla():
    assert ready("ST12-009")


def test_st12_010_ivankov():
    st = match(player(0, LEADER, don_active=3, deck=["V:2:2000", "V:1:1000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "ST12-010")
    _search_pick(st, ["V:2:2000"])
    _drain(st)
    assert "V:2:2000" in [c.card_id for c in st.player(0).characters]
    st = match(player(0, LEADER, hand=["V:1:1000"] * 6, deck=["V:3:3000"] * 3, characters=[ch("i", "ST12-010")]), player(1, OPP))
    _attack(st, "i")
    _drain(st)
    assert len(st.player(0).hand) == 7


def test_st12_011_sanji():
    st = match(player(0, LEADER, hand=["V:1:1000"] * 5, characters=[ch("s", "ST12-011", don_attached=1)]), player(1, OPP))
    _attack(st, "s")
    _drain(st)
    st.turn_seat = 1
    assert power(st, 0, "s") == 5000


def test_st12_012_pudding():
    st = match(player(0, LEADER, characters=[ch("p", "ST12-012")]), player(1, OPP))
    assert _activate(st, "p")
    _drain(st)
    assert not st.player(0).characters and "ST12-012" in st.player(0).hand


def test_st12_013_zeff():
    st = match(player(0, LEADER, characters=[ch("z", "ST12-013")], deck=["V:2:2000", "V:1:1000"]), player(1, OPP))
    _attack(st, "z")
    _search_pick(st, ["V:2:2000"])
    _drain(st)
    played = [c for c in st.player(0).characters if c.card_id == "V:2:2000"]
    assert played and played[0].rested


def test_st12_014_duval():
    st = match(player(0, LEADER, don_active=2, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]), player(1, OPP))
    play(st, 0, "ST12-014")
    _look_keep(st)
    assert sorted(st.player(0).deck) == ["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]
    assert "blocker" in keywords(st, 0, st.player(0).characters[0].iid)


def test_st12_015_vanilla():
    assert ready("ST12-015")


def test_st12_016_lion_strike():
    st = match(player(0, LEADER, don_active=2), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "ST12-016")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER, don_active=2, hand=["ST12-016"]), player(1, OPP, characters=[ch("x", "V:4:4000")]), turn_seat=1)
    _counter(st, "ST12-016")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_st12_017_plastic_surgery():
    st = match(player(0, LEADER, don_active=1, hand=["ST12-017"], deck=["V:2:2000", "V:1:1000"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST12-017")
    _pick(st, ["leader"])
    _search_pick(st, ["V:2:2000"])
    assert power(st, 0, "leader") == 7000 and "V:2:2000" in [c.card_id for c in st.player(0).characters]


# ================================================================ ST-13
def test_st13_005_ivankov():
    st = match(player(0, LEADER, don_active=3, hand=["V:5:6000", "V:4:5000"]), player(1, OPP))
    play(st, 0, "ST13-005")
    _pick(st, ["life:top", "hand:0:V:5:6000"])
    _drain(st)
    assert st.player(0).life[0] == "V:5:6000" and len(st.player(0).life) == 4
    assert not (st.player(0).life_face and st.player(0).life_face[0])


def test_st13_006_dadan():
    hand = ["V:2:2000::Sabo", "V:2:2000::Portgas.D.Ace", "V:2:2000::Monkey.D.Luffy", "V:3:3000::Sabo"]
    st = match(player(0, LEADER, don_active=5, hand=hand), player(1, OPP))
    play(st, 0, "ST13-006")
    _pick(st, hand[:3])
    _drain(st)
    assert len(st.player(0).characters) == 4 and st.player(0).hand == ["V:3:3000::Sabo"]


def test_st13_008_sabo():
    st = match(player(0, LEADER, don_active=5), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST13-008")
    _pick(st, ["life:bottom", "x"])
    assert not st.player(1).characters and len(st.player(0).life) == 3


def test_st13_011_ace():
    st = match(player(0, LEADER, don_active=5, life=["V:1:1000"] * 2), player(1, OPP))
    play(st, 0, "ST13-011")
    _drain(st)
    assert "rush" in keywords(st, 0, st.player(0).characters[0].iid)
    st = match(player(0, LEADER, don_active=5, life=["V:1:1000"] * 3), player(1, OPP))
    play(st, 0, "ST13-011")
    _drain(st)
    assert "rush" not in keywords(st, 0, st.player(0).characters[0].iid)


def test_st13_012_makino():
    st = match(player(0, LEADER, don_active=1, life=["V:1:1000", "V:2:2000", "V:3:3000"]), player(1, OPP))
    play(st, 0, "ST13-012")
    _pick(st, ["life:top"])
    _look_keep(st)
    assert "V:1:1000" in st.player(0).hand and sorted(st.player(0).life) == ["V:2:2000", "V:3:3000"]


def test_st13_013_garp():
    deck = ["V:5:5000::Sabo", "V:6:6000::Monkey.D.Luffy", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=1, deck=deck), player(1, OPP))
    play(st, 0, "ST13-013")
    _drain(st)
    assert "V:6:6000::Monkey.D.Luffy" not in _search_options(st)
    _search_pick(st, ["V:5:5000::Sabo"])
    assert "V:5:5000::Sabo" in st.player(0).hand


def test_st13_015_luffy():
    st = match(player(0, LEADER, life=["V:1:1000"] * 2, deck=["V:2:2000"] * 3, characters=[ch("l", "ST13-015")]), player(1, OPP))
    assert _activate(st, "l")
    _drain(st)
    assert power(st, 0, "l") == 8000 and len(st.player(0).life) == 1 and st.player(0).hand == ["V:2:2000"]
    st = match(player(0, LEADER, life=[], deck=["V:2:2000"] * 3, characters=[ch("l", "ST13-015")]), player(1, OPP))
    assert _activate(st, "l")
    _drain(st)
    assert not st.player(0).hand


def test_st13_017_flame_dragon_king():
    st = match(player(0, LEADER, don_active=2, hand=["ST13-017"]), player(1, OPP), turn_seat=1)
    _counter(st, "ST13-017")
    _pick(st, ["leader"])
    _drain(st)
    assert power(st, 0, "leader") == 9000
    st = match(player(0, LEADER, hand=["V:9:9000"], life=["V:1:1000"] * 2), player(1, OPP))
    take_trigger(st, 0, "ST13-017")
    _pick(st, ["life:top", "hand:0:V:9:9000"])
    _drain(st)
    assert st.player(0).life[0] == "V:9:9000"


def test_st13_018_jet_spear():
    st = match(player(0, LEADER, don_active=1, hand=["ST13-018"], life=[], deck=["V:2:2000"] * 3), player(1, OPP), turn_seat=1)
    _counter(st, "ST13-018")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 7000 and st.player(0).hand == ["V:2:2000"]


def test_st13_019_three_brothers():
    deck = ["V:5:5000::Portgas.D.Ace", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, deck=deck), player(1, OPP))
    take_trigger(st, 0, "ST13-019")
    _drain(st)
    _search_pick(st, ["V:5:5000::Portgas.D.Ace"])
    assert "V:5:5000::Portgas.D.Ace" in st.player(0).hand


def _life(st, seat=0):
    p = st.player(seat)
    return p.life, p.life_face


def test_st13_001_sabo_leader():
    st = match(player(0, "ST13-001", leader_don=1, life=["V:1:1000"] * 2,
                      characters=[ch("b", "V:4:7000"), ch("w", "V:2:7000"), ch("s", "V:3:6000")]), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _to_choice(st)
    assert _options(st) == ["b"]  # cost 3 or more and 7000 power or more
    choose(st, 0, "b")
    _to_choice(st)
    choose(st, 0, "s")
    assert _life(st) == (["V:4:7000", "V:1:1000", "V:1:1000"], [True, False, False])
    assert power(st, 0, "s") == 8000
    st.turn_seat = 1
    assert power(st, 0, "s") == 8000  # until the start of your next turn


def test_st13_001_sabo_leader_needs_don():
    st = match(player(0, "ST13-001", characters=[ch("b", "V:4:7000")]), player(1, OPP))
    assert not any(a["type"] == "activate_main" and a.get("source_iid") == "leader" for a in legal_actions(st, 0, catalog))


def test_st13_002_ace_leader():
    marco = "V:5:5000:Whitebeard Pirates:Marco"
    st = match(player(0, "ST13-002", leader_don=2, life=["V:1:1000"] * 2,
                      deck=["V:1:1000", marco, "V:4:4000", "V:2:2000", "V:3:3000", "V:9:9000"]), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _to_choice(st)
    assert _search_options(st) == [marco]  # only a cost 5 Character
    _search_pick(st, [marco])
    assert _life(st) == ([marco, "V:1:1000", "V:1:1000"], [True, False, False]) and st.player(0).deck[0] == "V:9:9000"
    act(st, 0, {"type": "end_turn"})
    _drain(st)
    # End of your turn: all face-up Life cards are trashed.
    assert _life(st) == (["V:1:1000", "V:1:1000"], [False, False]) and marco in st.player(0).trash


def test_st13_003_luffy_leader_face_up_life_to_deck_bottom():
    st = match(player(0, "ST13-003", life=["V:5:5000::Ace", "V:1:1000"], life_face=[True, False], deck=["V:2:2000"] * 3),
               player(1, OPP), turn_seat=1)
    attack_unblocked(st, 1, "leader", "leader")
    _drain(st)
    assert st.player(0).hand == [] and st.player(0).deck[-1] == "V:5:5000::Ace"
    st.player(1).leader_rested = False
    attack_unblocked(st, 1, "leader", "leader")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"]  # a face-down card still goes to the hand


def test_st13_003_luffy_leader_refill_life():
    st = match(player(0, "ST13-003", leader_don=2, life=[], hand=["V:1:1000", "V:5:5000::Ace"], trash=["V:5:5000::Sabo", "V:4:4000"]),
               player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _to_choice(st)
    assert _options(st) == ["hand:0:V:5:5000::Ace", "trash:0:V:5:5000::Sabo"]
    choose(st, 0, "hand:0:V:5:5000::Ace")
    _to_choice(st)
    choose(st, 0, "trash:0:V:5:5000::Sabo")
    assert _life(st) == (["V:5:5000::Sabo", "V:5:5000::Ace"], [True, True])
    # With Life left, the cost can be paid but nothing is added.
    st = match(player(0, "ST13-003", leader_don=2, life=["V:1:1000"], hand=["V:1:1000", "V:5:5000::Ace"]), player(1, OPP))
    act(st, 0, {"type": "activate_main", "source_iid": "leader"})
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _drain(st)
    assert st.player(0).life == ["V:1:1000"] and st.player(0).hand == ["V:5:5000::Ace"]


def _life_to_deck_top(st, pick_index):
    act(st, 0, {"type": "select_search", "index": pick_index})
    assert not any(a["type"] == "skip_search" for a in legal_actions(st, 0, catalog))
    while st.pending_search is not None:
        act(st, 0, {"type": "order_search_bottom", "index": len(st.pending_search.revealed) - 1})


def test_st13_004_newgate():
    st = match(player(0, LEADER, don_active=6, hand=["ST13-004"], life=["V:1:1000", "V:3:3000"], life_face=[True, False],
                      deck=["V:9:9000", "V:8:8000"]), player(1, OPP))
    play(st, 0, "ST13-004")
    assert st.pending_search.revealed == ["V:9:9000", "V:1:1000", "V:3:3000"]
    _life_to_deck_top(st, 0)
    # The deck top went to Life, came back to the deck top; the rest keep their face.
    assert st.player(0).deck[0] == "V:9:9000" and _life(st) == (["V:3:3000", "V:1:1000"], [False, True])


def test_st13_016_yamato():
    st = match(player(0, LEADER, don_active=5, hand=["ST13-016"], life=["V:1:1000", "V:2:2000", "V:3:3000"],
                      life_face=[True, False, False], deck=["V:9:9000"]), player(1, OPP))
    play(st, 0, "ST13-016")
    _life_to_deck_top(st, 1)
    assert st.player(0).deck[:2] == ["V:2:2000", "V:9:9000"] and _life(st) == (["V:3:3000", "V:1:1000"], [False, True])
    assert "rush" in keywords(st, 0, st.player(0).characters[0].iid)


def test_st13_007_010_014_brothers_play_from_life():
    for cid, name in (("ST13-007", "Sabo"), ("ST13-010", "Portgas.D.Ace"), ("ST13-014", "Monkey.D.Luffy")):
        top = f"V:5:5000::{name}"
        st = match(player(0, LEADER, life=[top, "V:1:1000"], characters=[ch("s", cid)]), player(1, OPP))
        _activate(st, "s")
        _to_choice(st)
        choose(st, 0, "s")
        _to_choice(st)
        choose(st, 0, f"life:0:{top}")
        _to_choice(st)
        choose(st, 0, "leader")
        assert [c.card_id for c in st.player(0).characters] == [top] and st.player(0).life == ["V:1:1000"], cid
        st.turn_seat = 1
        assert power(st, 0, "leader") == 7000, cid
        # Wrong cost: not played, stays on top of the Life, and no power.
        st = match(player(0, LEADER, life=[f"V:4:4000::{name}", "V:1:1000"], characters=[ch("s", cid)]), player(1, OPP))
        _activate(st, "s")
        _drain(st)
        assert st.player(0).life[0] == f"V:4:4000::{name}" and not st.player(0).characters and power(st, 0, "leader") == 5000


def test_st13_010_ace_play_from_life():
    # Covered with ST13-007 and ST13-014 in test_st13_007_010_014_brothers_play_from_life.
    test_st13_007_010_014_brothers_play_from_life()


def test_st13_014_luffy_play_from_life():
    test_st13_007_010_014_brothers_play_from_life()


def test_st13_009_shanks():
    def run(opp_hand):
        st = match(player(0, LEADER, don_active=7, hand=["ST13-009"], life=["V:1:1000", "V:2:2000", "V:3:3000"],
                          life_face=[False, True, False]), player(1, OPP, hand=["V:1:1000"] * opp_hand))
        play(st, 0, "ST13-009")
        _to_choice(st)
        assert _options(st) == ["life:1"]  # only the face-up card can be turned
        choose(st, 0, "life:1")
        _drain(st)
        return st

    st = run(7)
    assert st.player(0).life_face == [False, False, False] and len(st.player(1).life) == 3
    st = run(6)
    assert len(st.player(1).life) == 4
    # No face-up Life card: the cost cannot be paid.
    st = match(player(0, LEADER, don_active=7, hand=["ST13-009"]), player(1, OPP, hand=["V:1:1000"] * 7))
    play(st, 0, "ST13-009")
    _drain(st)
    assert len(st.player(1).life) == 4


# ================================================================ ST-14
def test_st14_001_luffy_leader():
    st = match(player(0, "ST14-001", leader_don=1, characters=[ch("a", "V:7:7000")]), player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 8
    assert power(st, 0, "leader") == 7000
    st = match(player(0, "ST14-001", characters=[ch("a", "V:7:7000")]), player(1, OPP))
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 7


def test_st14_002_usopp():
    st = match(player(0, LEADER, characters=[ch("u", "ST14-002", don_attached=1), ch("b", "V:8:8000")]),
               player(1, OPP, characters=[ch("x", "V:4:4000")]))
    _attack(st, "u")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st14_003_sanji():
    st = match(player(0, LEADER, don_active=5, characters=[ch("b", "V:6:6000")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST14-003")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st14_004_jinbe():
    st = match(player(0, LEADER, characters=[ch("j", "ST14-004"), ch("a", f"V:3:3000:{SHC}")]), player(1, OPP))
    assert _activate(st, "j")
    _pick(st, ["a"])
    st.turn_seat = 1
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 5


def test_st14_005_vanilla():
    for cid in ("ST14-005", "ST14-010", "ST14-013"):
        assert ready(cid)


def test_st14_006_nami():
    st = match(player(0, LEADER, don_active=3, deck=["V:1:1000"] * 3, characters=[ch("b", "V:8:8000")]), player(1, OPP))
    play(st, 0, "ST14-006")
    _drain(st)
    assert st.player(0).hand == ["V:1:1000"]


def test_st14_007_robin():
    st = match(player(0, LEADER, don_active=6, characters=[ch("b", "V:8:8000")]), player(1, OPP, characters=[ch("x", "V:6:6000")]))
    play(st, 0, "ST14-007")
    _pick(st, ["x"])
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 1


def test_st14_008_haredas():
    st = match(player(0, LEADER, hand=["V:5:5000"], deck=["V:1:1000"] * 3,
                      characters=[ch("h", "ST14-008"), ch("a", f"V:6:6000:{SHC}")]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["a", "hand:0:V:5:5000"])
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 8 and "V:5:5000" in st.player(0).trash


def test_st14_009_franky():
    st = match(player(0, LEADER, characters=[ch("f", "ST14-009", don_attached=1), ch("b", "V:6:6000")]), player(1, OPP), turn_seat=1)
    assert power(st, 0, "f") == 8000
    _opp_effect_ko(st, "f")
    _drain(st)
    assert any(c.iid == "f" for c in st.player(0).characters)


def test_st14_010_vanilla():
    assert ready("ST14-010")


def test_st14_011_heracles():
    st = match(player(0, LEADER, characters=[ch("h", "ST14-011"), ch("a", f"V:3:3000:{SHC}")]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["a"])
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 5 and _inst(st, 0, "h").rested


def test_st14_012_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "ST14-012", summoning_sick=True), ch("b", "V:10:10000")]), player(1, OPP))
    assert "rush" in keywords(st, 0, "l")
    st = match(player(0, LEADER, characters=[ch("l", "ST14-012", summoning_sick=True)]), player(1, OPP))
    assert "rush" not in keywords(st, 0, "l")


def test_st14_013_vanilla():
    assert ready("ST14-013")


def test_st14_014_giant_rifle():
    st = match(player(0, LEADER, don_active=1, hand=["ST14-014"], characters=[ch("b", "V:8:8000")]), player(1, OPP), turn_seat=1)
    _counter(st, "ST14-014")
    _pick(st, ["leader"])
    assert power(st, 0, "leader") == 8000
    st = match(player(0, LEADER, trash=["V:2:2000", "V:3:3000"]), player(1, OPP))
    take_trigger(st, 0, "ST14-014")
    _pick(st, ["trash:0:V:2:2000"])
    assert "V:2:2000" in st.player(0).hand


def test_st14_015_phoenix_cannon():
    st = match(player(0, LEADER, don_active=2, characters=[ch("b", "V:8:8000")]), player(1, OPP, characters=[ch("x", "V:2:2000")]))
    play(st, 0, "ST14-015")
    _pick(st, ["leader", "x"])
    assert power(st, 0, "leader") == 8000 and not st.player(1).characters
    st = match(player(0, LEADER, characters=[ch("b", "V:8:8000")]), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    take_trigger(st, 0, "ST14-015")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st14_016_i_have_my_crew():
    st = match(player(0, LEADER, don_active=1, deck=["V:1:1000"] * 3, characters=[ch("a", "V:3:3000")]), player(1, OPP))
    play(st, 0, "ST14-016")
    _pick(st, ["a"])
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 6 and len(st.player(0).hand) == 1
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "ST14-016")
    _pick(st, ["x"])
    assert not st.player(1).characters


def test_st14_017_thousand_sunny():
    st = match(player(0, f"VL:5000:{SHC}", don_active=1, deck=["V:1:1000"] * 3, characters=[ch("a", f"V:3:3000:{SHC}")]), player(1, OPP))
    play(st, 0, "ST14-017")
    _drain(st)
    assert effective_character_cost(st, 0, _inst(st, 0, "a"), catalog) == 4 and st.player(0).hand == ["V:1:1000"]


# ================================================================ ST-15
def test_st15_001_atmos():
    st = match(player(0, "VL:5000::Edward.Newgate", characters=[ch("a", "ST15-001")]), player(1, OPP))
    _attack(st, "a")
    _drain(st)
    assert st.player(0).cannot_take_life


def test_st15_002_newgate():
    st = match(player(0, LEADER, don_active=7, don_rested=1), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST15-002")
    _pick(st, ["leader"])
    assert st.player(0).leader_don == 1
    n = st.player(0).characters[0].iid
    assert _activate(st, n)
    _pick(st, ["x"])
    assert not st.player(1).characters and _inst(st, 0, n).rested


def test_st15_003_kingdew():
    st = match(player(0, LEADER, characters=[ch("k", "ST15-003")]), player(1, OPP))
    assert "blocker" in keywords(st, 0, "k")
    _opp_effect_ko(st, "k", "leader")
    _drain(st)
    assert not st.player(0).characters and power(st, 0, "leader") == 7000


def test_st15_004_thatch():
    st = match(player(0, "VL:5000:Whitebeard Pirates", don_active=1, life=["V:9:9000", "V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST15-004")
    _pick(st, ["x"])
    _drain(st)
    assert power(st, 1, "x") == 3000 and "V:9:9000" in st.player(0).hand
    st = match(player(0, LEADER, don_active=1, life=["V:9:9000", "V:1:1000"]), player(1, OPP))
    play(st, 0, "ST15-004")
    _drain(st)
    assert len(st.player(0).life) == 2


def test_st15_005_ace():
    st = match(player(0, "VL:5000:Whitebeard Pirates", characters=[ch("a", "ST15-005", summoning_sick=True)]), player(1, OPP))
    assert "rush" in keywords(st, 0, "a")
    st = match(player(0, LEADER, characters=[ch("a", "ST15-005")]), player(1, OPP))
    _opp_effect_ko(st, "a", "a")
    _drain(st)
    assert any(c.iid == "a" for c in st.player(0).characters) and power(st, 0, "a") == 4000


# ================================================================ ST-16
def test_st16_001_uta():
    st = match(player(0, LEADER, don_rested=1, hand=["V:1:1000:FILM"], characters=[ch("u", "ST16-001")]), player(1, OPP))
    assert _activate(st, "u")
    _pick(st, ["hand:0:V:1:1000:FILM", "leader"])
    assert st.player(0).leader_don == 1


def test_st16_002_gordon():
    hand = ["V:1:1000:Music", "VE:1:Music", "V:2:2000"]
    st = match(player(0, LEADER, hand=hand, characters=[ch("g", "ST16-002")]), player(1, OPP))
    _opp_attacks(st)
    _to_choice(st)
    assert "hand:2:V:2:2000" not in _options(st)
    _pick(st, ["hand:0:V:1:1000:Music", "hand:0:VE:1:Music", "leader"])
    _drain(st)
    assert power(st, 0, "leader") == 7000


def test_st16_003_katakuri():
    st = match(player(0, "VL:5000:FILM", don_rested=6, characters=[ch("k", "ST16-003")]), player(1, OPP))
    assert power(st, 0, "k") == 6000
    st = match(player(0, "VL:5000:FILM", don_rested=5, characters=[ch("k", "ST16-003")]), player(1, OPP))
    assert power(st, 0, "k") == 4000


def test_st16_004_shanks():
    st = match(player(0, LEADER, don_active=9), player(1, OPP, characters=[ch("x", "V:9:9000", rested=True), ch("y", "V:1:1000")]))
    play(st, 0, "ST16-004")
    _to_choice(st)
    assert "y" not in _options(st)
    _pick(st, ["x"])
    assert [c.iid for c in st.player(1).characters] == ["y"]


def test_st16_005_luffy():
    st = match(player(0, LEADER, characters=[ch("l", "ST16-005"), ch("u", "ST16-001", rested=True)]), player(1, OPP))
    assert power(st, 0, "l") == 4000
    _inst(st, 0, "u").rested = False
    assert power(st, 0, "l") == 3000


# ================================================================ ST-17
def test_st17_001_crocodile():
    sw = "The Seven Warlords of the Sea"
    st = match(player(0, LEADER, don_active=4, hand=["V:9:9000"], deck=[f"V:1:1000:{sw}", "V:2:2000", "V:3:3000"]), player(1, OPP))
    play(st, 0, "ST17-001")
    _pick(st, ["hand:0:V:9:9000"])
    assert st.player(0).deck[0] == "V:9:9000" and len(st.player(0).hand) == 2


def test_st17_002_law():
    st = match(player(0, "VL:5000:The Seven Warlords of the Sea", don_active=4, characters=[ch("a", "V:1:1000")]),
               player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "ST17-002")
    _pick(st, ["a", "x"])
    assert "V:1:1000" in st.player(0).hand and "V:4:4000" in st.player(1).hand


def test_st17_003_buggy():
    st = match(player(0, LEADER, don_active=1, deck=["V:1:1000", "V:2:2000", "V:3:3000", "V:4:4000"]), player(1, OPP))
    play(st, 0, "ST17-003")
    _look_keep(st)
    assert sorted(st.player(0).deck[:3]) == ["V:1:1000", "V:2:2000", "V:3:3000"] and st.player(0).deck[3] == "V:4:4000"


def test_st17_004_hancock():
    sw = "The Seven Warlords of the Sea"
    st = match(player(0, LEADER, don_active=4, don_rested=1, deck=["V:1:1000"] * 4, characters=[ch("a", f"V:1:1000:{sw}"), ch("b", "V:1:1000")]),
               player(1, OPP))
    play(st, 0, "ST17-004")
    _look_keep(st)
    _to_choice(st)
    assert "b" not in _options(st)
    _pick(st, ["a"])
    assert _inst(st, 0, "a").don_attached == 1


def test_st17_005_teach():
    st = match(player(0, LEADER, don_rested=2, hand=["V:9:9000"], characters=[ch("t", "ST17-005")]), player(1, OPP))
    assert _activate(st, "t")
    _pick(st, ["hand:0:V:9:9000", "leader"])
    assert st.player(0).deck[0] == "V:9:9000" and st.player(0).leader_don == 2


# ================================================================ ST-18
def test_st18_001_uso_hachi():
    st = match(player(0, LEADER, don_active=8), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST18-001")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested
    st = match(player(0, LEADER, don_active=7), player(1, OPP, characters=[ch("x", "V:5:5000")]))
    play(st, 0, "ST18-001")
    _drain(st)
    assert not _inst(st, 1, "x").rested


def test_st18_002_o_nami():
    st = match(player(0, LEADER, don_active=8, hand=["V:1:1000"], deck=["V:2:2000"] * 3), player(1, OPP))
    play(st, 0, "ST18-002")
    _pick(st, ["hand:0:V:1:1000"])
    assert st.player(0).hand == ["V:2:2000", "V:2:2000"]


def test_st18_003_san_gorou():
    st = match(player(0, LEADER, don_active=8, deck=["V:2:2000"] * 3, characters=[ch("s", "ST18-003")]), player(1, OPP))
    _attack(st, "s")
    _drain(st)
    assert st.player(0).hand == ["V:2:2000"]


def test_st18_004_zoro_juurou():
    deck = [f"V:2:2000:{SHC}", "V:1:1000", "V:1:1000", "V:1:1000", "V:1:1000"]
    st = match(player(0, LEADER, don_active=4, deck=deck), player(1, OPP))
    play(st, 0, "ST18-004")
    _search_pick(st, [f"V:2:2000:{SHC}"])
    assert f"V:2:2000:{SHC}" in st.player(0).hand


def test_st18_005_luffy_tarou():
    st = match(player(0, LEADER, don_active=8, hand=[f"V:5:5000:{SHC}"]), player(1, OPP))
    play(st, 0, "ST18-005")
    _pick(st, ["don", f"hand:0:V:5:5000:{SHC}"])
    assert f"V:5:5000:{SHC}" in [c.card_id for c in st.player(0).characters]


# ================================================================ ST-19
def test_st19_001_smoker():
    st = match(player(0, LEADER, don_active=6, hand=["V:1:1000:Navy", "V:1:1000"]),
               player(1, OPP, characters=[ch("x", "V:4:4000"), ch("y", "V:4:4000")]))
    play(st, 0, "ST19-001")
    _pick(st, ["hand:0:V:1:1000:Navy", "x", "y"])
    st.turn_seat = 1
    assert not [a for a in legal_actions(st, 1, catalog) if a["type"] == "attack" and a.get("attacker_iid") in {"x", "y"}]


def test_st19_002_sengoku():
    st = match(player(0, "VL:5000:Navy", don_active=1, hand=["V:1:1000:Navy", "V:2:2000:Navy"], deck=["V:3:3000"] * 4), player(1, OPP))
    play(st, 0, "ST19-002")
    _pick(st, ["hand:0:V:1:1000:Navy", "hand:0:V:2:2000:Navy"])
    _drain(st)
    assert st.player(0).hand == ["V:3:3000"] * 3


def test_st19_003_tashigi():
    st = match(player(0, "VL:5000::Smoker", don_active=5), player(1, OPP, characters=[ch("x", "V:4:4000")]))
    play(st, 0, "ST19-003")
    _pick(st, ["x"])
    t = st.player(0).characters[0].iid
    assert _activate(st, t)
    _pick(st, ["x"])
    assert not st.player(1).characters and "V:4:4000" in st.player(1).trash


def test_st19_004_hina():
    st = match(player(0, LEADER, characters=[ch("h", "ST19-004", don_attached=1)]), player(1, OPP), turn_seat=1)
    assert effective_character_cost(st, 0, _inst(st, 0, "h"), catalog) == 8
    st = match(player(0, LEADER, don_rested=1, trash=["V:1:1000"], characters=[ch("h", "ST19-004")]), player(1, OPP))
    assert _activate(st, "h")
    _pick(st, ["trash:0:V:1:1000", "leader"])
    _drain(st)
    assert st.player(0).deck[-1] == "V:1:1000" and st.player(0).leader_don == 1


def test_st19_005_garp():
    st = match(player(0, LEADER, trash=["V:1:1000"], characters=[ch("g", "ST19-005")]), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    assert "blocker" in keywords(st, 0, "g")
    assert _activate(st, "g")
    _pick(st, ["trash:0:V:1:1000", "x"])
    _drain(st)
    assert effective_character_cost(st, 1, _inst(st, 1, "x"), catalog) == 2


# ================================================================ ST-20
def test_st20_001_katakuri():
    st = match(player(0, LEADER, don_rested=1, characters=[ch("k", "ST20-001")]), player(1, OPP))
    assert _activate(st, "k")
    _pick(st, ["life:top", "leader"])
    assert st.player(0).life_face[0] and st.player(0).leader_don == 1


def test_st20_002_cracker():
    st = match(player(0, LEADER, characters=[ch("c", "ST20-002")]), player(1, OPP))
    _opp_effect_ko(st, "c", "c")
    _drain(st)
    assert any(c.iid == "c" for c in st.player(0).characters) and len(st.player(0).life) == 3
    st = match(player(0, LEADER, hand=["V:1:1000"]), player(1, OPP))
    take_trigger(st, 0, "ST20-002")
    _pick(st, ["hand:0:V:1:1000"])
    _drain(st)
    assert [c.card_id for c in st.player(0).characters] == ["ST20-002"]


def test_st20_003_brulee():
    st = match(player(0, LEADER), player(1, OPP))
    take_trigger(st, 0, "ST20-003")
    _drain(st)
    assert "ST20-003" in st.player(0).hand


def test_st20_004_pudding():
    st = match(player(0, LEADER, don_active=3, characters=[ch("b", "V:3:3000:Big Mom Pirates", rested=True)]), player(1, OPP))
    play(st, 0, "ST20-004")
    _pick(st, ["b"])
    assert not _inst(st, 0, "b").rested and len(st.player(0).life) == 3
    st = match(player(0, LEADER), player(1, OPP, characters=[ch("x", "V:3:3000")]))
    take_trigger(st, 0, "ST20-004")
    _pick(st, ["x"])
    assert _inst(st, 1, "x").rested


def test_st20_005_linlin():
    st = match(player(0, LEADER, don_active=6, hand=["V:1:1000"]), player(1, OPP, hand=["V:2:2000"] * 4))
    play(st, 0, "ST20-005")
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _to_choice(st)
    assert st.pending_choice.seat == 1
    choose(st, 1, "opt:1")
    _drain(st)
    assert len(st.player(1).life) == 3 and len(st.player(1).hand) == 4
    st = match(player(0, LEADER, don_active=6, hand=["V:1:1000"]), player(1, OPP, hand=["V:2:2000"] * 4))
    play(st, 0, "ST20-005")
    _to_choice(st)
    choose(st, 0, "hand:0:V:1:1000")
    _to_choice(st)
    choose(st, 1, "opt:0")
    _drain(st)
    assert len(st.player(1).hand) == 2 and len(st.player(1).life) == 4

