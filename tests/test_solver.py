"""The Solver tab: boards from the form, and the search that runs a step at a time."""

import itertools
import base64
import json
import struct

import pytest

from doomsday_bot import engine, practice, puzzles, solver


def spec(**changes):
    return {"timing": puzzles.TIMINGS[3][0], "life": 8, "storm": 0, "hand": [], "battlefield": ["Watery Grave", "Watery Grave", "Swamp"],
            "tapped": [], "graveyard": ["Doomsday"], "postboard": False, "twist": "", "opp_in_play": [], "opp_holding": "",
            "opp_lands": 3, "opp_untapped": 0, **changes}


def run(s, steps=60):
    search = solver.Solver(solver.build(s))
    r = search.step(0.2)
    while not r["done"] and steps and (not r["top"] or r["top"][0]["score"]["total"] < r["ceiling"]):
        r, steps = search.step(0.2), steps - 1
    return r


def test_every_option_is_a_board_the_check_can_read():
    o = solver.options()
    counts = engine.deck_counts(True)
    for key, cards in (("hand", o["cards"]), ("battlefield", o["lands"] + o["moxes"]), ("tapped", o["lands"]), ("graveyard", o["cards"]),
                       ("opp_in_play", [[c] for c in o["opp_in_play"]]), ("opp_holding", o["opp_holding"]), ("timing", o["timings"])):
        for c in cards:
            v = c if key in ("opp_in_play", "opp_holding", "timing") else [c]
            built, reason, notes = engine.setup(solver.build(spec(battlefield=[], graveyard=[], postboard=True) | {key: v}), ["Daze"] * 5)
            assert built, reason
            assert key not in ("opp_in_play", "opp_holding") or not any("isn't modelled" in n for n in notes), (c, notes)
    assert set(o["cards"]) == set(counts)


def test_finds_a_top_pile_and_lists_different_ones():
    r = run(spec())
    assert r["top"][0]["score"]["total"] == max(t["score"]["total"] for t in r["top"]) > 70 and "Force of Will" in r["threats"]
    for a in r["top"]:
        board = solver.build(spec())
        assert engine.check(board, engine.validate_pile(board, a["pile"]))["score"]["total"] == a["score"]["total"]
        for b in r["top"]:
            assert a is b or sum((min(a["pile"].count(c), b["pile"].count(c)) for c in set(a["pile"]))) < 4


def test_same_turn_board_reaches_the_most():
    b = practice.get(13)[0]
    r = run(spec(timing=b["timing"], hand=b["hand"], battlefield=b["battlefield"], tapped=b["tapped"], opp_deck=b["opponent_deck"]))
    assert r["ceiling"] == 100 == r["top"][0]["score"]["total"]


def test_same_turn_wins_turn_up_without_the_known_piles():
    x = solver.Solver(practice.get(1)[0])
    piles = x._every_pile("quick")
    assert max(x._quick(next(piles)) for _ in range(1500)) == 100


def test_veil_of_summer_is_tried_first_when_you_can_cast_it():
    def first(**k):
        s = solver.Solver(solver.build(spec(postboard=True, opp_deck="UBx Tempo") | k))
        return ("Veil of Summer",) in s._core(s._kinds())
    assert first(battlefield=["Breeding Pool", "Swamp"]) and first(hand=["Breeding Pool"]) and first(battlefield=["Deathrite Shaman", "Swamp"])
    assert not first()                                                           # no green
    assert not first(battlefield=["Breeding Pool"], postboard=False)             # game 1
    assert not first(battlefield=["Breeding Pool"], opp_deck="Golgari Lands")    # nothing it stops


def test_every_pile_is_worth_trying():
    x = solver.Solver(solver.build(spec(postboard=True, opp_deck="Golgari Lands")))
    dead = next(k for k in x._kinds() if "Doomsday" in k)
    assert {"Doomsday", "Thoughtseize", "Veil of Summer", "Fatal Push"} <= set(dead)
    assert ("Daze",) in x._kinds() and ("Force of Will",) in x._kinds()  # they can answer what the opponent plays
    piles = [tuple(p) for p in x._every_pile("quick")]
    assert len(piles) == len(set(piles))
    assert all("Thassa's Oracle" in p and all(p.count(c) <= x.left[c] for c in p) for p in piles)
    # With an Oracle in hand the pile doesn't have to bring one, and against a counterspell Daze matters.
    y = solver.Solver(solver.build(spec(hand=["Thassa's Oracle"], opp_holding="Force of Will")))
    assert any("Thassa's Oracle" not in p for p in y._every_pile("quick"))
    assert ("Daze",) in y._kinds() and ("Force of Will",) in y._kinds()


def test_bad_boards_say_what_to_fix():
    with pytest.raises(ValueError, match="sideboard card"):
        solver.build(spec(hand=["Fatal Push"]))
    with pytest.raises(ValueError, match="The deck has 1 Thought Scour"):
        solver.build(spec(hand=["Thought Scour", "Thought Scour"]))
    out = json.loads(solver.handle(json.dumps({"do": "check", "spec": spec(hand=["Thought Scour"]), "pile": ["Thought Scour"] * 5})))
    assert "error" in out


def test_check_one_pile():
    pile = ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth"]
    assert json.loads(solver.handle(json.dumps({"do": "check", "spec": spec(), "pile": pile})))["verdict"] == "works"


def test_short_on_lands_the_pile_brings_them_early():
    x = solver.Solver(solver.build(spec(battlefield=[])))
    early = list(itertools.islice(x._every_pile("quick"), 2000))
    assert any("Darkslick Shores" in p for p in early)


ORACLE = "Thassa's Oracle"


def test_an_uncounterable_oracle_is_worth_more_against_blue():
    # Cycle Unearth, draw the land next turn, cast Oracle with two cards left: Oracle is the only spell they can counter.
    def score(land, deck):
        return engine.check(solver.build(spec(opp_deck=deck)), ["Unearth", ORACLE, land, "Brainstorm", "Thought Scour"])["score"]
    cavern, grave = (score(land, "Sneak and Show") for land in ("Cavern of Souls", "Watery Grave"))
    assert cavern["total"] > grave["total"]
    assert "Force of Will" in cavern["beats"] and any(k["threat"] == "Force of Will" for k in grave["risks"])
    assert score("Cavern of Souls", "Simic Nadu")["total"] == score("Watery Grave", "Simic Nadu")["total"]


def test_the_solver_leans_toward_cavern_against_blue():
    free = run(spec(battlefield=["Watery Grave", "Watery Grave"]), 12)["top"][0]
    r = solver.Solver(solver.build(spec(battlefield=["Watery Grave", "Watery Grave"], opp_holding="Force of Will"))).step(8)
    assert "Cavern of Souls" in r["top"][0]["pile"], (free, r["top"][0])


def test_better_pile_finds_same_turn_wins():
    board = practice.get(13)[0]
    found = solver.better_pile(board, ["Brainstorm", ORACLE, "Polluted Delta", "Thought Scour", "Unearth"], 8)
    assert found["score"]["total"] == 100 and found["yours"] < 100


def test_an_unseen_strip_mine_costs_a_line_that_needs_every_land():
    slow = spec(timing=puzzles.TIMINGS[0][0], battlefield=[], tapped=["Darkslick Shores", "Swamp"])
    pile = ["Thought Scour", ORACLE, "Narcomoeba", "Unearth", "Daze"]

    def lost(s):
        r = engine.check(solver.build(s), pile)
        return [p["points"] for p in r["score"]["parts"] if "Strip Mine" in p["reason"]]
    assert lost(slow | {"opp_deck": "Strip Mine"})[0] < 0
    assert lost(slow | {"opp_deck": "Simic Nadu"}) == []
    fast = engine.check(solver.build(spec(battlefield=["Watery Grave", "Watery Grave", "Swamp"], timing=puzzles.TIMINGS[0][0],
                                          hand=["Thought Scour"], opp_deck="Strip Mine")), ["Daze", "Daze", "Consider", ORACLE, "Unearth"])
    assert fast["score"]["turn"] == 0 and not any("Strip Mine" in p["reason"] for p in fast["score"]["parts"])


def test_ties_go_to_the_sturdier_order_and_variants_are_listed():
    # Liam's: if Thought Scour is countered, Oracle second is a sure draw and Scalding Tarn can wait to fetch Watery Grave.
    board = solver.build(spec(timing=puzzles.TIMINGS[0][0], life=7, hand=["Scalding Tarn"], battlefield=[], postboard=True,
                              tapped=["Darkslick Shores", "Watery Grave", "Deathrite Shaman"], opp_lands=1))
    x = solver.Solver(board)
    grave = ["Thought Scour", "Watery Grave", ORACLE, "Unearth", ORACLE]
    oracle = ["Thought Scour", ORACLE, "Watery Grave", "Unearth", ORACLE]
    cavern = ["Thought Scour", "Cavern of Souls", ORACLE, "Unearth", ORACLE]
    for p in (grave, oracle, cavern):
        x._keep(p, engine.check(board, p))
    assert x.found[tuple(grave)][0] < x.found[tuple(oracle)][0] == x.best  # it used to take the tie-break
    x.found = {k: (50, *f[1:]) for k, f in x.found.items()}
    x.best = 50
    while x._tied():
        x._break_tie()
    assert x.sturdy[tuple(oracle)] > x.sturdy[tuple(grave)]
    [best] = x.top()
    assert best["pile"] == oracle and {tuple(v["pile"]) for v in best["variants"]} == {tuple(grave), tuple(cavern)}


def test_lurrus_is_the_companion_unless_you_put_it_in_hand():
    assert solver.build(spec(hand=[engine.LURRUS]))["hand"] == [engine.LURRUS]
    assert not any(c.startswith("Lurrus") for post in (True, False) for c in engine.deck_counts(post))
    assert not any(c.startswith("Lurrus") for c in solver.options()["cards"])
    for d in range(1, 29):
        assert not any(c.startswith("Lurrus") for c in puzzles.generate(f"2027-04-{d:02d}", "Timeless")["hand"])


def test_a_cavern_backup_two_turns_later_counts():
    # Liam's: Consider bins Oracle and Unearth returns it next turn. If they kill it, Cavern and the second Oracle win two turns on.
    b = solver.build(spec(timing=puzzles.TIMINGS[0][0], life=7, hand=["Scalding Tarn"], battlefield=[], postboard=True, opp_deck="Dimir Reanimator",
                          tapped=["Darkslick Shores", "Watery Grave", "Deathrite Shaman"], opp_lands=1))
    r = engine.check(b, ["Consider", ORACLE, "Unearth", "Cavern of Souls", ORACLE])
    assert r["score"]["turn"] == 1 and any(s.startswith(("9. Cast Unearth", "8. Cast Unearth", "7. Cast Unearth", "6. Cast Unearth", "5. Cast Unearth")) for s in r["steps"])
    assert {k["threat"]: k["stops"] for k in r["score"]["risks"]}["Kill"] is False


def test_a_second_counterspell_counts_after_the_first():
    b = solver.build(spec(timing=puzzles.TIMINGS[0][0], life=7, hand=["Scalding Tarn"], battlefield=[], postboard=True, opp_deck="Dimir Reanimator",
                          tapped=["Darkslick Shores", "Watery Grave", "Deathrite Shaman"], opp_lands=1))
    st, ctx = engine.setup(b, ["Daze"] * 5)[0]
    hard, daze = ctx.odds.again("Force of Will", 2, 1)
    assert 0 < daze < 1 and 0 < hard < 1
    oracle, grave = (engine.check(b, p)["score"]["total"] for p in (["Thought Scour", ORACLE, "Watery Grave", "Unearth", ORACLE],
                                                                      ["Thought Scour", "Watery Grave", ORACLE, "Unearth", ORACLE]))
    assert oracle >= grave


def test_paying_for_a_second_daze_makes_it_free():
    c = engine.Checker(engine.setup(solver.build(spec()), ["Daze"] * 5)[0][1])
    fast, slow = c.ctx.keeps[1], c.ctx.keeps[2]
    c.plain = lambda node, floor=0.0, last=None: node
    pays = c.recover(fast, (lambda h: fast if h == "Daze" else 0.0, 0.3, 0.4))
    cant = c.recover(fast, (lambda h: 0.0, 0.3, 0.4))
    cavern = c.recover(slow, (lambda h: slow, 0.3, 0.4))
    assert abs(pays - fast * 0.7) < 1e-9 and abs(cant - fast * 0.7 * 0.6) < 1e-9 and cavern == slow


def test_where_a_removed_oracle_goes_matters():
    # Oracle is cast next turn with Unearth and a mana to spare: Unearth brings it back from the graveyard, not from exile.
    b = solver.build(spec(hand=[ORACLE, "Unearth"], battlefield=["Watery Grave", "Watery Grave", "Swamp"], opp_deck="Mardu Energy", opp_untapped=1))
    st, ctx = engine.setup(b, ["Daze"] * 5)[0]
    here = engine.replace(st, phase="main", pre_kind="", lib=("Daze", "Daze"), devotion=2, hand=("Unearth",))
    got = {}
    for t in ("Kill", "Exile"):
        c = engine.Checker(ctx)
        node = c.oracle_trigger(engine.replace(here, live=(t,)))
        got[t] = [h[3] for h in c.maybe(node)[1]]
    assert got["Kill"] == [] and got["Exile"] and got["Exile"][0] < 1


def test_every_card_that_sets_you_back_at_one_step_counts():
    b = solver.build(spec(opp_deck="Dimir Reanimator", postboard=True))
    st, ctx = engine.setup(b, ["Daze"] * 5)[0]
    c = engine.Checker(ctx)
    won = lambda turn: ("you", engine.replace(st, won=True, turn=turn, live=()))
    asks = [(t, 0.4, t, won(2), None) for t in ("Force of Will", "Stern Scolding")]
    value, hits, _ = c.maybe(("maybe", asks, lambda live: won(1), ("Force of Will", "Stern Scolding")))
    kept = ctx.keeps[2] / ctx.keeps[1]
    assert len(hits) == 2 and abs(value - ctx.keeps[1] * (0.6 + 0.4 * kept) ** 2) < 1e-9


def test_chrome_mox_piles_come_first_with_a_brainstorm_to_cast():
    x = solver.Solver(solver.build(spec(hand=["Brainstorm"])))
    assert x.brainstorm_ready() and all("Chrome Mox" in p[:4] for p in itertools.islice(x._every_pile("quick"), 500))
    assert not solver.Solver(solver.build(spec())).brainstorm_ready()
    assert not solver.Solver(solver.build(spec(hand=["Brainstorm"], battlefield=["Swamp"]))).brainstorm_ready()


def test_liams_mox_pile_is_found_right_away():
    b = solver.build(spec(timing=puzzles.TIMINGS[0][0], hand=["Brainstorm", "Deathrite Shaman", "Daze"], battlefield=["Watery Grave", "Watery Grave"],
                          tapped=["Watery Grave", "Deathrite Shaman", "Darkslick Shores"], opp_deck="Mardu Energy", opp_lands=1, opp_untapped=1))
    x = solver.Solver(b)
    for _ in range(len(solver.MOX_PILES)):
        next(x.work)
    assert x.best >= 90 and "Chrome Mox" in x.top()[0]["pile"]


def test_their_creatures_set_how_much_a_turn_costs_against_mardu():
    def risk(*in_play):
        b = solver.build(spec(opp_deck="Mardu Energy", opp_lands=3, opp_in_play=list(in_play)))
        assert solver.NO_CREATURES not in b["opponent_detail"]["in_play"]
        return 1 - engine.setup(b, ["Thassa's Oracle"] * 5)[0][1].keeps[2]  # it starts on their end step, so this gives them one turn
    none, typical = risk(solver.NO_CREATURES), risk()
    assert none < risk("Guide of Souls") < risk("Guide of Souls", "Ajani, Nacatl Pariah") < risk("Ajani, Nacatl Pariah", "Goblin Bombardment")
    assert none < 0.1 < typical and risk("Strip Mine") == typical  # a land says nothing about their creatures


def test_your_counterspells_answer_their_turn_and_their_removal():
    pile = ["Thought Scour", "Thassa's Oracle", "Narcomoeba", "Unearth", "Watery Grave"]

    def beats(hand, **more):
        b = solver.build(spec(timing=puzzles.TIMINGS[0][0], hand=hand, battlefield=[], tapped=["Watery Grave", "Swamp"], opp_deck="Mardu Energy", **more))
        r = engine.check(b, pile)
        return r["score"]["total"], {x["threat"] for x in r["score"]["risks"]}
    bare, risks = beats([], opp_lands=1)
    assert "Ragavan" in risks
    force, risks = beats(["Force of Will", "Ponder"], opp_lands=1)
    assert force > bare and "Ragavan" not in risks and "Strip Mine" in risks  # a land can't be countered
    assert "Ragavan" in beats(["Force of Will"], opp_lands=1)[1]               # nothing blue to exile
    assert "Ragavan" not in beats(["Daze"], opp_lands=1)[1]                    # two lands, both used to dash it
    assert "Ragavan" in beats(["Daze"], opp_lands=3)[1]                        # they can pay for Daze


def test_turn_one_is_safer_while_they_have_no_lands():
    from doomsday_bot import odds

    def keeps(lands, deck):
        return odds.Odds({"opponent_deck": deck, "life": 9, "creatures_unknown": True, "opponent_detail": {"lands": lands, "untapped": 0, "in_play": [], "holding": None}}).keeps(1)
    for deck in ("Mardu Energy", "UBx Tempo"):
        assert keeps(0, deck) >= keeps(1, deck) > keeps(3, deck)


def test_life_the_line_costs_you_costs_points():
    b = solver.build(spec(timing=puzzles.TIMINGS[1][0], life=8, hand=["Watery Grave", "Brainstorm"], battlefield=[], tapped=["Darkslick Shores"], opp_deck="Mardu Energy", opp_lands=2))
    (st, ctx), _, _ = engine.setup(b, ["Thassa's Oracle"] * 5)
    main, theirs = st._replace(life=5), st._replace(life=3, phase="pre", pre_kind="end_step")  # you pay 3, then they hit you for 2
    end = st._replace(life=1, turn=1, won=True)  # and 2 more on the turn you win: their damage has to leave you that much as well
    left, paid = engine.life_cost(ctx, [(0, st), (1, main), (2, theirs), (3, end)])
    assert paid == 5 and 0 < left < 0.9
    assert abs(left - ctx.odds.keeps(1, 5) / ctx.odds.keeps(1)) < 1e-9
    assert engine.life_cost(ctx, [(0, st), (1, st._replace(life=5, won=True))]) == (1.0, 0)  # this turn, nobody's attacking
    assert "pays 5 life" in str(engine._parts(ctx, 1, [], (left, paid)))
    assert ctx.odds.keeps(1, 30) > 0


def test_a_pile_is_only_ruled_out_early_when_it_really_scores_less():
    b = solver.build(spec(timing=puzzles.TIMINGS[0][0], hand=["Brainstorm"], tapped=["Watery Grave"], battlefield=["Watery Grave"], opp_deck="Mardu Energy"))
    piles, out = solver.Solver(b)._every_pile("rule out"), 0
    for pile in itertools.islice(piles, 400):
        (st, ctx), _, _ = engine.setup(b, pile)
        st, c = st._replace(live=tuple(sorted(ctx.odds.names))), engine.Checker(ctx)
        if c.value(("you", st._replace(live=()))) and not c.beats(st, 0.5, ("Strip Mine", "Exile", "Discard")):
            out += 1
            assert engine.Checker(ctx).best_line(st)[0] <= 0.5 + 1e-9
    assert out


def shown(pile, hand, untapped, deck, **changes):
    b = solver.build(spec(timing=puzzles.TIMINGS[0][0], hand=hand, battlefield=untapped, tapped=["Watery Grave"], opp_deck=deck, **changes))
    r = engine.check(b, pile)
    return r["score"]["total"], [x.split(". ", 1)[1] for x in r["steps"]]


def test_the_line_has_no_steps_that_do_nothing():
    # Liam's board: it cast two Ponders before an Oracle that already won
    total, steps = shown(["Ponder", "Brainstorm", ORACLE, "Cavern of Souls", "Ponder"], ["Brainstorm", "Mystical Tutor", "Dark Ritual"],
                         ["Darkslick Shores", "Watery Grave"], "Sneak and Show", life=7, opp_lands=1, postboard=True)
    # (one Ponder is needed now, to dig to Cavern: they had no Force when Doomsday resolved, so there's time)
    assert total == 96 and sum(x.startswith("Cast Ponder") for x in steps) <= 1 and not any("Mystical Tutor (" in x for x in steps)
    # The score has already paid for a Force on Brainstorm, but they may still have it: Oracle goes through Cavern
    assert any(x.startswith(f"Cast {ORACLE} (tap Cavern of Souls") for x in steps)
    # It cast Mystical Tutor to find nothing, and Dark Ritual for mana it never used
    for pile, hand, deck, wasted in ((["Thought Scour", ORACLE, "Watery Grave", "Unearth", "Cavern of Souls"], ["Mystical Tutor", "Daze"], "Azorius Blink", "Mystical Tutor"),
                                     (["Thought Scour", ORACLE, "Unearth", "Consider", "Daze"], ["Ponder", "Dark Ritual", "Watery Grave"], "Mono-Black Aggro", "Dark Ritual")):
        _, steps = shown(pile, hand, ["Swamp", "Watery Grave"], deck, opp_lands=1)
        assert steps and not any(x.startswith(f"Cast {wasted}") for x in steps)


def test_the_piles_on_show_get_their_lines_tidied():
    s = solver.Solver(solver.build(spec(timing=puzzles.TIMINGS[0][0], hand=["Brainstorm", "Mystical Tutor", "Dark Ritual"], tapped=["Watery Grave"],
                                        battlefield=["Darkslick Shores", "Watery Grave"], opp_deck="Sneak and Show", opp_lands=1)))
    for _ in range(80):
        top = s.step(0.2)["top"]
        if len(top) >= 3 and s.tidied.issuperset(s.listed):
            break
    assert all(tuple(t["pile"]) in s.tidied for t in top)
    best = top[0]
    r = engine.check(s.board, best["pile"])
    assert r["score"]["total"] == best["score"]["total"] and len(r["steps"]) == len(best["steps"])


def test_ties_go_to_the_cheaper_cards():
    """Between piles that are just as good, the one that costs less (Liam)."""
    s = solver.Solver(solver.build(spec()))
    r = {"score": {"total": 80, "turn": 1}}
    cheap, dear = (("Consider", ORACLE, c, "Unearth", ORACLE) for c in ("Thought Scour", "Demonic Tutor"))
    s.found = {dear: (80, list(dear), r), cheap: (80, list(cheap), r)}
    assert sorted(s.found.items(), key=s._rank)[0][0] == cheap
    s.sturdy = {dear: 71.0, cheap: 60.0}  # unless the dearer one does better against a counterspell
    assert sorted(s.found.items(), key=s._rank)[0][0] == dear


def test_a_shaman_in_their_hand_is_ready_the_turn_after_they_cast_it():
    b = solver.build(spec(timing=puzzles.TIMINGS[0][0], opp_deck="Simic Nadu", opp_holding=engine.SHAMAN))
    (st, ctx), _, _ = engine.setup(b, ["Daze"] * 5)
    c = engine.Checker(ctx)
    after = lambda s: c.settle(dict(c.moves(s))["Pass the turn"])[1]
    first = after(st)
    second = after(first._replace(phase="main", pre_kind="", turn=1))
    assert ctx.shaman_coming and first.opp_drs == 0 and second.opp_drs == 1
    for seen in (engine.SHAMAN, engine.RESTING):  # one that's in play already can tap on their very next turn, summoning sick or not
        (st, ctx), _, _ = engine.setup(solver.build(spec(timing=puzzles.TIMINGS[0][0], opp_deck="Simic Nadu", opp_in_play=[seen])), ["Daze"] * 5)
        c = engine.Checker(ctx)
        assert after(st).opp_drs == 1


def test_it_pays_less_life_when_the_pile_wins_as_fast_without_it():
    b = solver.build(spec(timing=puzzles.TIMINGS[0][0], life=9, hand=["Brainstorm", "Unearth"], tapped=[], battlefield=["Watery Grave", "Darkslick Shores"],
                          opp_deck="Mono-Black Scam", opp_in_play=["Sheoldred, the Apocalypse"], opp_lands=4))
    pile = [ORACLE, "Thought Scour", "Consider", ORACLE, "Daze"]
    (st, ctx), _, _ = engine.setup(b, pile)
    c, st = engine.Checker(ctx), st._replace(live=tuple(sorted(ctx.odds.names)))
    first, best = engine.Checker(ctx).one_line(st), c.best_line(st)
    assert best[2][-1][1].turn == first[2][-1][1].turn and best[0] >= first[0]
    assert engine.life_cost(ctx, best[2])[1] <= engine.life_cost(ctx, first[2])[1]


def test_how_many_cards_they_hold():
    blank = solver.build(spec(opp_deck="UBx Tempo"))
    assert blank == solver.build(spec(opp_deck="UBx Tempo", opp_hand="")) and blank["opponent_detail"]["hand"] is None
    pile = ["Thought Scour", ORACLE, "Unearth", "Consider", "Daze"]
    for timing in (puzzles.TIMINGS[0][0], puzzles.TIMINGS[3][0]):  # the turn Doomsday resolved, and your upkeep a turn later
        s = spec(opp_deck="UBx Tempo", timing=timing, battlefield=["Watery Grave", "Swamp", "Watery Grave"], hand=["Ponder", "Dark Ritual", "Force of Will"])
        empty, full, known = (engine.check(solver.build(s | more), pile)["score"] for more in ({"opp_hand": 0}, {"opp_hand": 7}, {"opp_hand": 1, "opp_holding": "Daze"}))
        percent = lambda score, t: next((r["percent"] for r in score["risks"] if r["threat"] == t), 0)
        assert percent(empty, "Kill") <= percent(full, "Kill") and percent(empty, "Force of Will") <= percent(full, "Force of Will")
        assert "cards in hand" in str(full["parts"]) and known["total"]
    o = solver.engine._odds(solver.build(spec(opp_deck="UBx Tempo", opp_hand=1, opp_holding="Daze", timing=puzzles.TIMINGS[0][0])), 0)[0]
    assert o.hand == 0 and o.counted == 1 and o.chance("Kill", 0, 3) == 0  # the one card is Daze


def test_only_one_companion():
    with pytest.raises(ValueError, match="only have one Lurrus"):
        solver.build(spec(hand=[engine.LURRUS] * 2))


def test_the_cauldrons_gift_pile_comes_first_after_sideboarding():
    """Liam: Brainstorm into two Dark Rituals and Cauldron's Gift wins through every card that exiles one from your graveyard at instant speed."""
    b = dict(timing=puzzles.TIMINGS[0][0], hand=["Brainstorm", "Daze", "Force of Will"], battlefield=["Watery Grave", "Watery Grave"], opp_untapped=2)
    gift = ["Dark Ritual", "Dark Ritual", "Cauldron's Gift", "Thassa's Oracle", "Daze"]
    for hate in ({"opp_holding": "Surgical Extraction"}, {"opp_holding": "Faerie Macabre"}, {"opp_in_play": ["Tormod's Crypt"]}, {"opp_in_play": ["Deathrite Shaman"]}):
        board = solver.build(spec(**b, **hate, postboard=True))
        assert engine.check(board, gift)["score"]["turn"] == 0
        assert solver.Solver(board)._starts()[0][:4] == gift[:4]
    assert not any("Cauldron's Gift" in p for p in solver.Solver(solver.build(spec(**b)))._starts())  # it's a sideboard card
    s = solver.Solver(solver.build(spec(**b, opp_in_play=["Tormod's Crypt"], postboard=True)))
    for _ in range(3):
        s.step(0.2)
    assert "Cauldron's Gift" in s.top()[0]["pile"]
