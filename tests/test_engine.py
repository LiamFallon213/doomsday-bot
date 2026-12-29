"""The pile checker, with piles worked out by hand."""

import copy

import pytest

from doomsday_bot import engine, practice, puzzles

GOOD = ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth"]


def board(**changes):
    b = {
        "format": "Timeless",
        "timing": "Your upkeep, before your draw step.",
        "life": 8,
        "hand": ["No other cards in hand."],
        "battlefield": ["Watery Grave", "Watery Grave", "Swamp"],
        "twist": "",
        "opponent_detail": {"life": 20, "lands": 3, "untapped": 0, "in_play": [], "holding": None, "notes": []},
    }
    opp = changes.pop("opp", {})
    b.update(changes)
    b["opponent_detail"] = {**b["opponent_detail"], **opp}
    return copy.deepcopy(b)


def test_known_good_pile_works_and_shows_the_line():
    # Draw Brainstorm; Brainstorm puts Oracle second from the top; Thought Scour mills it; Unearth returns it.
    r = engine.check(board(), GOOD)
    assert r["verdict"] == engine.WORKS
    assert any("Thought Scour" in s for s in r["steps"])
    assert "you win on your next turn" in r["steps"][-1]
    assert r["score"]["left"] == 0 and r["score"]["devotion"] == 2
    # It wins on the first turn it could. Only a counterspell could beat it, and this deck plays none.
    assert total(board(opponent_deck="Mardu Energy")) == 100 > r["score"]["total"]


def total(b, pile=GOOD):
    r = engine.check(b, pile)
    return r["score"]["total"] if r["verdict"] == engine.WORKS else 0


def test_slow_pile_scores_less():
    # Without Unearth the pile only wins by drawing into Oracle the turn after next.
    r = engine.check(board(), ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Daze"])
    assert r["verdict"] == engine.WORKS and r["score"]["turn"] == 2
    assert any(p["reason"] == "gives them a turn" and p["points"] < 0 for p in r["score"]["parts"])
    assert r["score"]["total"] < engine.check(board(), GOOD)["score"]["total"]


def test_the_parts_add_up_to_the_score():
    for n in range(1, 15):
        b, good, _ = practice.get(n)
        r = engine.check(b, good)
        assert sum(p["points"] for p in r["score"]["parts"]) == r["score"]["total"] <= engine.MAX_SCORE == 100
        assert all(p["points"] < 0 for p in r["score"]["parts"][1:])
        assert all(1 <= k["step"] <= len(r["steps"]) for k in r["score"]["risks"])


def test_piles_are_scored_on_their_fastest_win():
    # It wins this turn with a card left, which removal stops. Waiting a turn would dodge that, but it never waits (Liam).
    b = board(timing="Your first main phase. Your land drop for the turn is still available.", hand=["Brainstorm"])
    pile = ["Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth", "Watery Grave"]
    few, many = (engine.check(b | {"opponent_deck": d}, pile)["score"] for d in ("Golgari Lands", "Mono-White Stompy"))
    assert few["turn"] == many["turn"] == 0 and few["total"] == 100 > many["total"]


def test_nothing_wins_within_two_turns_fails():
    b = board(timing="Your first main phase. You have already played a land this turn.", battlefield=["Swamp"])
    assert engine.check(b, ["Daze", "Daze", "Daze", "Daze", "Thassa's Oracle"])["verdict"] == engine.FAILS


def test_held_force_of_will_stops_it_and_says_where():
    r = engine.check(board(opp={"holding": "Force of Will"}), GOOD)
    assert r["verdict"] == engine.FAILS
    assert "Force of Will" in r["summary"] and "at step" in r["summary"]


def test_your_own_force_of_will_beats_theirs():
    r = engine.check(board(hand=["Force of Will", "Daze"], opp={"holding": "Force of Will"}), GOOD)
    assert r["verdict"] == engine.WORKS
    assert any("Counter their Force of Will" in s for s in r["steps"])


def test_daze_needs_mana_to_pay_for():
    # Daze costs them nothing; with no spare mana you can't pay for it, so only a slower line survives.
    assert total(board(opp={"holding": "Daze"})) < total(board())
    # With a fourth land you can pay the 1 and keep the fast line.
    four = board(battlefield=["Watery Grave", "Watery Grave", "Swamp", "Darkslick Shores"], opp={"holding": "Daze"})
    assert total(four) > total(board(opp={"holding": "Daze"}))


def test_endurance_is_free():
    # They can evoke it by exiling a green card, so it works with every land tapped. Your graveyard goes back under your library.
    assert engine.check(board(opponent_deck="Simic Nadu", postboard=True), GOOD)["verdict"] == engine.WORKS
    assert engine.check(board(opponent_deck="Simic Nadu", postboard=True, opp={"holding": "Endurance", "untapped": 0}), GOOD)["verdict"] == engine.FAILS


def test_leyline_exiles_the_milled_oracle():
    # Thought Scour's milled Oracle is exiled, so Unearth has nothing to return: only the slow draw works.
    assert total(board(opp={"in_play": ["Leyline of the Void"]})) < total(board())


def test_chalice_on_one_counters_the_cheap_spells():
    r = engine.check(board(opp={"in_play": ["Chalice of the Void (on 1)"]}), GOOD)
    assert r["verdict"] == engine.FAILS and "Chalice of the Void" in r["summary"]


def test_stifle_on_the_oracle_trigger():
    r = engine.check(board(opp={"holding": "Stifle", "untapped": 1}), GOOD)
    assert r["verdict"] == engine.FAILS
    # Tapped out, they can't cast it.
    assert engine.check(board(opp={"holding": "Stifle", "untapped": 0}), GOOD)["verdict"] == engine.WORKS


def test_stifle_is_only_used_on_the_oracle_trigger():
    # They hold Stifle for the Oracle trigger, and the check says so at the right step.
    r = engine.check(board(opp={"holding": "Stifle", "untapped": 1}), GOOD)
    assert "stop it at step 8" in r["summary"] and "Thassa's Oracle's trigger" in r["steps"][7]
    assert not any("Stifle on Polluted Delta" in s for s in r["steps"])
    for held in ("Stifle", "Consign to Memory"):
        # (A deck with no other counterspells, so the line shown is the one where they use this.)
        b = board(battlefield=["Watery Grave"] * 4, opponent_deck="Golgari Lands", opp={"holding": held, "untapped": 1})
        # A second Thassa's Oracle wins through the stifled first trigger.
        two = ["Brainstorm", "Thassa's Oracle", "Thassa's Oracle", "Polluted Delta", "Unearth"]
        r = engine.check(b, two)
        assert r["verdict"] == engine.WORKS, r["summary"]
        assert any(f"They cast {held} on Thassa's Oracle's trigger" in s for s in r["steps"])


def test_twists_are_enforced():
    assert engine.check(board(twist="Your pile may not contain a land."), GOOD)["verdict"] == engine.FAILS
    assert total(board(twist="You may cast at most two spells after Doomsday resolves.")) < total(board())


def test_other_formats_are_not_checked():
    assert engine.check(board(format="Legacy"), GOOD)["verdict"] == engine.UNSURE


def test_piles_must_come_from_the_doomsday_list():
    b = board()
    assert engine.validate_pile(b, ["brainstorm", "Thassas Oracle", "polluted delta", "Thought Scour", "Unearth"]) == GOOD
    with pytest.raises(ValueError, match="Lotus Petal"):
        engine.validate_pile(b, ["Lotus Petal", "Brainstorm", "Daze", "Daze", "Daze"])
    with pytest.raises(ValueError, match="The deck has 1 Unearth"):
        engine.validate_pile(b, ["Unearth", "Unearth", "Daze", "Daze", "Daze"])
    with pytest.raises(ValueError, match="The deck has 1 Swamp"):
        engine.validate_pile(b, ["Swamp", "Brainstorm", "Daze", "Daze", "Daze"])  # one Swamp is already in play


def test_every_card_in_the_deck_is_known():
    for card in engine.deck_counts():
        assert engine.canonical(card) == card


def test_sideboard_cards_only_post_board():
    pile = ["Veil of Summer", "Brainstorm", "Daze", "Daze", "Daze"]
    assert engine.validate_pile(board(postboard=True), pile)[0] == "Veil of Summer"
    with pytest.raises(ValueError, match="sideboard card"):
        engine.validate_pile(board(postboard=False), pile)


def test_stifle_is_not_spent_on_a_fetchland():
    b = board(hand=["Polluted Delta"], timing="Your first main phase. Your land drop for the turn is still available.",
              opp={"holding": "Stifle", "untapped": 1})
    r = engine.check(b, ["Watery Grave", "Brainstorm", "Thassa's Oracle", "Thassa's Oracle", "Consider"])
    assert not any("Polluted Delta" in s and "Stifle" in s for s in r["steps"])
    assert "Thassa's Oracle's trigger" in r["steps"][int(r["summary"].split("step ")[1].rstrip(".")) - 1]


def test_daze_and_force_need_a_spell_to_target():
    # Brainstorm finds Daze; it can't be cast with nothing on the stack just to bounce and replay a land.
    r = engine.check(board(), ["Thassa's Oracle", "Brainstorm", "Consider", "Ponder", "Daze"])
    assert not any(s.split(". ", 1)[1].startswith("Cast Daze") for s in r["steps"])


def test_card_choices_follow_the_board_and_copy_limits():
    b = board(postboard=False, hand=["Thassa's Oracle"])
    left = dict(engine.pile_choices(b))
    assert left["Thassa's Oracle"] == 1          # 2 in the deck, 1 already in hand
    assert left["Watery Grave"] == 2             # 4 in the deck, 2 on the battlefield
    assert "Veil of Summer" not in left          # game 1: no sideboard cards
    assert "Veil of Summer" in dict(engine.pile_choices(board(postboard=True)))
    assert "Thassa's Oracle" not in dict(engine.pile_choices(b, ["Thassa's Oracle"]))  # last copy picked
    # Autocomplete: start of a word first, then anywhere in the name; only legal cards.
    assert engine.suggest(b, "bra")[0] == "Brainstorm"
    assert engine.suggest(b, "oracle") == ["Thassa's Oracle"]
    assert engine.suggest(b, "oracle", ["Thassa's Oracle"]) == []
    assert engine.suggest(b, "veil") == []
    assert engine.suggest(b, "") == engine.core_first([c for c, _ in engine.pile_choices(b)])[:25]


def test_core_cards_come_first_when_legal():
    b = board()
    assert engine.suggest(b, "")[:3] == ["Thassa's Oracle", "Brainstorm", "Thought Scour"] or "Thought Scour" in b["hand"]
    assert engine.suggest(b, "")[0] == "Thassa's Oracle"
    assert engine.suggest(b, "c")[0] == "Consider"
    # A core card with no copy left on this board isn't offered.
    gone = engine.suggest(b, "", ["Thassa's Oracle", "Thassa's Oracle"])
    assert "Thassa's Oracle" not in gone and gone[0] == "Brainstorm"


def test_lands_in_play_mostly_two_or_three():
    from collections import Counter
    from doomsday_bot import puzzles
    seen = Counter()
    for d in range(1, 29):
        for m in range(1, 7):
            b = puzzles.generate(f"2027-{m:02d}-{d:02d}", "Timeless")
            seen[len([c for c in b["battlefield"] if not c.startswith("No ") and c in puzzles.LANDS["Timeless"]]) + len(b["tapped"])] += 1
    total = sum(seen.values())
    assert (seen[2] + seen[3]) / total > 0.55 and sum(seen[n] for n in seen if n >= 5) / total < 0.12


def test_fetched_surveil_land_surveils_after_the_shuffle():
    # Delta fetches Undercity Sewers: the library is shuffled before Sewers' surveil resolves, so it
    # can't count on binning Narcomoeba (which would add devotion and win through a removal spell).
    b = board(battlefield=["Watery Grave", "Watery Grave"])
    o = "Thassa's Oracle"
    r = engine.check(b, ["Polluted Delta", o, "Narcomoeba", "Undercity Sewers", "Cavern of Souls"])
    assert r["verdict"] == engine.WORKS and r["score"]["turn"] == 2
    steps = " | ".join(r["steps"])
    assert steps.index("Fetch Undercity Sewers") < steps.index("Shuffle your library") < steps.index("Surveil")
    # Played from hand there's no shuffle: the surveil sees the real top card.
    st, ctx = engine.setup(board(hand=["Undercity Sewers"]), ["Daze", "Narcomoeba", o, "Daze", "Daze"])[0]
    c = engine.Checker(ctx)
    drawn = c.advance(st)[1][1]
    assert "Play Undercity Sewers (enters tapped) and surveil Narcomoeba to the graveyard" in [l for l, _ in c.moves(drawn)]


# --- Deathrite Shaman on your side -------------------------------------------------------
def shaman_board(**k):
    """Liam's game: Doomsday off two Watery Graves and Deathrite Shaman, with two tutors and a Polluted Delta left in hand."""
    return board(**{"timing": "Your first main phase. You have already played a land this turn.", "life": 7,
                    "hand": ["Mystical Tutor", "Demonic Tutor", "Doomsday", "Polluted Delta"], "battlefield": [], "postboard": True,
                    "tapped": ["Watery Grave", "Watery Grave", "Deathrite Shaman"], "opp": {"lands": 1, "untapped": 0}, **k})


def test_deathrite_shaman_pays_for_a_line_through_a_counterspell():
    pile = ["Thought Scour", "Thassa's Oracle", "Narcomoeba", "Unearth", "Thassa's Oracle"]
    held = {"lands": 1, "untapped": 0, "holding": "Force of Will"}
    r = engine.check(shaman_board(opp=held), pile)
    assert r["verdict"] == engine.WORKS
    steps = " | ".join(r["steps"])  # Thought Scour is countered: the Shaman and a land pay for Demonic Tutor, then Oracle is cast
    assert "Cast Demonic Tutor (tap Watery Grave and Deathrite Shaman, exiling Polluted Delta)" in steps
    assert engine.check(shaman_board(opp=held, tapped=["Watery Grave", "Watery Grave"]), pile)["verdict"] == engine.FAILS
    risks = {k["threat"]: k["stops"] for k in engine.check(shaman_board(), pile)["score"]["risks"]}
    assert risks["Force of Will"] is False  # slows it down, doesn't stop it


def test_deathrite_shaman_needs_a_land_in_a_graveyard():
    # Oracle in hand, one card too many in the library until next turn: the Shaman has to make one of the two blue.
    b = board(timing="Your upkeep, before your draw step.", hand=["Thassa's Oracle"], battlefield=["Watery Grave", "Deathrite Shaman"])
    pile = ["Daze", "Daze", "Daze", "Dark Ritual", "Dark Ritual"]
    first = ["Thought Scour", "Watery Grave", "Daze", "Daze", "Daze"]
    assert engine.check(b, pile)["verdict"] == engine.FAILS
    one = {"lands": 3, "untapped": 0, "graveyard_lands": 1}
    none = engine.check(b, first)["score"]
    fed = engine.check(b | {"opponent_detail": b["opponent_detail"] | one}, first)["score"]
    assert (none["turn"], fed["turn"]) != (1, 1) or none["total"] <= fed["total"]


def test_a_shaman_cast_now_taps_next_turn():
    st, ctx = engine.setup(board(hand=["Deathrite Shaman"], timing="Your first main phase. You have already played a land this turn."), ["Daze"] * 5)[0]
    c = engine.Checker(ctx)
    cast = c.enters(st, "Deathrite Shaman")
    assert cast.shaman == "s" and not c.pay(engine.replace(cast, lands=(), opp_gy=1), ("U",))
    ready = engine.replace(cast, shaman="r", lands=(), opp_gy=1)
    [(paid, how, _, _)] = c.pay(ready, ("U",))
    assert paid.shaman == "t" and paid.opp_gy == 0 and "their graveyard" in how
    assert not c.pay(engine.replace(ready, opp_gy=0, gy=("Doomsday",)), ("U",))  # nothing to exile


def test_an_untapped_shaman_can_block_ragavan():
    b = board(timing="Your first main phase. You have already played a land this turn.", battlefield=["Watery Grave", "Deathrite Shaman"],
              tapped=["Watery Grave", "Swamp"], opp={"in_play": ["Ragavan, Nimble Pilferer"]})
    pile = ["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Thought Scour", "Unearth"]
    without = engine.check(b | {"battlefield": ["Watery Grave"]}, pile)["score"]["total"]
    r = engine.check(b, pile)
    assert r["score"]["total"] > without and any("Block it with Deathrite Shaman" in s for s in r["steps"])


# --- the search for the best line ----------------------------------------------------------
def test_a_search_that_runs_out_of_time_never_scores_too_high():
    st, ctx = engine.setup(shaman_board(), GOOD)[0]
    live = engine.replace(st, live=tuple(sorted(ctx.odds.names)))
    chances = []
    for limit in (1500, 4000, 12000):
        c = engine.Checker(ctx)
        c.limit = limit
        chance, steps, states, hits = c.best_line(live)
        left = ctx.keeps[states[-1][1].turn] * engine.line_worth(ctx, steps, states)
        for _, p, _, kept, _ in hits:
            left *= 1 - p + p * kept
        assert abs(left - chance) < 1e-9 and chance <= c.bound  # the breakdown always adds up to the score
        chances.append(chance)
    assert max(chances) < 0.76  # the full search says 0.740. It once came out far too high here, by ignoring every card the board doesn't show


def test_the_quick_search_agrees_with_trying_everything():
    for n in (3, 4, 5, 6, 7, 9, 11, 12):
        b, good, _ = practice.get(n)
        st, ctx = engine.setup(b, good)[0]
        live = ("you", engine.replace(st, live=tuple(sorted(ctx.odds.names))))
        c, every = engine.Checker(ctx), engine.Checker(ctx)
        chance = c.best_line(live[1])[0]
        every.goal = c.goal
        assert abs(chance - every.score(live)) <= engine.CLOSE


def test_each_part_of_the_score_explains_itself():
    b = board(opponent_deck="Dimir Reanimator")
    parts = engine.check(b, ["Thought Scour", "Thassa's Oracle", "Watery Grave", "Unearth", "Thassa's Oracle"])["score"]["parts"]
    assert all(p["why"] for p in parts)
    force = next(p for p in parts if "Force of Will" in p["reason"])
    assert "chance they have Force of Will" in force["why"]


def test_graveyard_hate_takes_a_second_copy_too():
    o = "Thassa's Oracle"
    b = {"format": "Timeless", "timing": "Your first main phase. You have already played a land this turn.", "life": 8, "hand": ["Unearth", "Unearth"],
         "battlefield": ["Watery Grave", "Watery Grave"], "graveyard": ["Doomsday", o, o], "opponent_detail": {"lands": 2, "untapped": 0, "in_play": [], "holding": None}}
    (st, ctx), _, _ = engine.setup(b, ["Daze"] * 4 + [o])
    c = engine.Checker(ctx)
    st = engine.replace(st, hand=("Unearth",))  # one is on the stack
    label, (_, after) = c.gy_card(st, "Faerie Macabre", o, "Unearth", lambda s: ("you", s))
    assert after.gy.count(o) == 0 and "two copies" in label  # up to two cards
    _, (_, options) = c.gy_card(st, "Surgical Extraction", o, "Unearth", lambda s: ("you", s))
    after = options[-1][1][1]
    assert o not in after.gy + after.lib  # every card with that name


def test_reanimate_takes_an_oracle_you_leave_in_the_graveyard():
    b = board(timing="Your first main phase. You have already played a land this turn.", hand=["Unearth"], battlefield=[], tapped=["Watery Grave", "Watery Grave", "Swamp"],
              graveyard=["Doomsday", "Thassa's Oracle"], opponent_deck="Dimir Reanimator", opp={"lands": 2, "untapped": 0})
    pile = ["Daze", "Thought Scour", "Daze", "Consider", "Daze"]
    r = engine.check(b, pile)
    assert any(p["reason"].startswith("loses to Reanimate") for p in r["score"]["parts"])
    assert "Reanimate your Thassa's Oracle" in next(p["why"] for p in r["score"]["parts"] if "Reanimate" in p["reason"])
    # with a Thought Scour to cast, wait for their end step: then Reanimate never sees it
    b = board(timing="Your first main phase. You have already played a land this turn.", hand=["Thought Scour"], battlefield=["Watery Grave"], tapped=["Watery Grave", "Swamp"],
              opponent_deck="Dimir Reanimator", opp={"lands": 2, "untapped": 0})
    r = engine.check(b, ["Narcomoeba", "Thassa's Oracle", "Unearth", "Daze", "Force of Will"])
    assert any(s.split(". ", 1)[1].startswith("On their turn: Cast Thought Scour") for s in r["steps"]) and not any("Reanimate" in p["reason"] for p in r["score"]["parts"])


def test_their_deathrite_shaman_untaps():
    """It can exile a card on your turn and another one on your next, and one that was summoning sick is ready by then."""
    b = board(timing="Your first main phase. You have already played a land this turn.", hand=["Unearth", "Unearth"], battlefield=["Watery Grave"], tapped=["Watery Grave"],
              graveyard=["Thassa's Oracle", "Thassa's Oracle"], opp={"lands": 1, "untapped": 1, "in_play": ["Deathrite Shaman", "Deathrite Shaman (summoning sick)"]})
    (st, ctx), _, _ = engine.setup(b, ["Daze"] * 5)
    assert st.opp_drs == 1 and st.opp_creatures == ("Deathrite Shaman",) * 2
    c = engine.Checker(ctx)
    _, node = next(m for m in c.moves(engine.replace(st, opp_drs=0)) if m[0] == "Pass the turn")
    assert node[1].opp_drs == 2


def their_shaman(shaman, untapped=1, **k):
    return board(**{**dict(timing="Your first main phase. You have already played a land this turn.", hand=["Unearth"], battlefield=["Watery Grave"], tapped=["Watery Grave", "Swamp"],
                           graveyard=["Doomsday", "Thassa's Oracle"]), **k}, opp={"lands": 2, "untapped": untapped, "in_play": [shaman]})


def test_a_deathrite_shaman_only_stops_unearth_if_it_can_activate():
    """Liam: summoning sick, it can't touch an Unearth line. Ready, it exiles the Oracle first."""
    ready, sick = "Deathrite Shaman", "Deathrite Shaman (summoning sick)"
    hopeless = ["Daze", "Daze", "Daze", "Daze", "Ponder"]
    wins = lambda b, pile=hopeless: engine.check(b, pile)["verdict"] == engine.WORKS
    now = lambda *a, **k: their_shaman(*a, hand=["Thought Scour", "Unearth"], battlefield=["Watery Grave", "Swamp"], tapped=["Watery Grave"], graveyard=["Doomsday"], **k)
    pile = ["Thassa's Oracle", "Narcomoeba", "Consider", "Daze", "Daze"]  # mill both, draw one, and Unearth wins with two left
    turn = lambda b: engine.check(b, pile).get("score", {}).get("turn")
    assert turn(now(sick)) == turn(now(engine.RESTING)) == turn(now(ready, untapped=0)) == 0
    assert turn(now(ready)) != 0
    r = engine.check(now(ready), pile)
    assert r["verdict"] == engine.FAILS or r["score"]["turn"] > 0


def test_a_deathrite_shaman_can_exile_narcomoeba_before_it_comes_into_play():
    b = their_shaman("Deathrite Shaman", hand=["Thought Scour"], graveyard=["Doomsday"])
    (st, ctx), _, _ = engine.setup(b, ["Narcomoeba", "Daze", "Ponder", "Daze", "Daze"])
    node = engine.Checker(ctx).resolve(engine.replace(st, hand=()), "Thought Scour", 0, None)[1][0][1]
    assert node[0] == "and" and [n[1].devotion for _, n in node[1]] == [0, 1]
    assert (node[1][0][1][1].opp_drs, node[1][0][1][1].opp_mana) == (0, 0)
    resting = engine.setup(their_shaman(engine.RESTING, hand=["Thought Scour"], graveyard=["Doomsday"]), ["Narcomoeba", "Daze", "Ponder", "Daze", "Daze"])[0][0]
    assert engine.Checker(ctx).resolve(engine.replace(resting, hand=()), "Thought Scour", 0, None)[1][0][1][0] == "you"


def test_a_deathrite_shaman_finishes_you_off():
    """Two damage at any time, once you're at two life or less."""
    pile = ["Daze", "Daze", "Daze", "Daze", "Ponder"]
    for shaman, life, dead in (("Deathrite Shaman", 2, True), ("Deathrite Shaman", 3, False), (engine.RESTING, 2, False)):
        st = engine.setup(their_shaman(shaman, life=life), pile)[0][0]
        assert engine.Checker.drained(st) == dead


def test_the_score_knows_they_would_have_countered_doomsday():
    """Through the whole check, which only passes the odds part of the board."""
    pile = ["Thought Scour", "Thassa's Oracle", "Narcomoeba", "Unearth", "Thassa's Oracle"]
    risk = lambda b, p=pile: {x["threat"]: x["percent"] for x in engine.check(b, p)["score"]["risks"]}
    main = dict(timing="Your first main phase. You have already played a land this turn.", hand=["Brainstorm"], battlefield=[],
                tapped=["Watery Grave", "Watery Grave", "Swamp"], opponent_deck="Dimir Reanimator", opp={"lands": 3, "untapped": 0})
    b = board(**main)
    assert 20 <= risk(b)["Force of Will"] <= 32  # a turn to find one
    now = board(**{**main, "hand": ["Unearth", "Thought Scour"], "battlefield": ["Watery Grave", "Swamp"], "tapped": ["Swamp"]})
    r = engine.check(now, ["Thassa's Oracle", "Consider", "Daze", "Force of Will", "Ponder"])
    assert not any(p["reason"].startswith(("loses to Force", "set back by Force")) for p in r["score"]["parts"]), r["score"]
    why = next(p["why"] for p in engine.check(b, pile)["score"]["parts"] if "Force of Will" in p["reason"])
    assert "They'd have used one on Doomsday, so this is the chance they've found it since." in why


def test_cavern_matters_because_they_draw_counterspells_after_doomsday():
    """Liam: they can and will sometimes find one if you give them time. The longer you wait, the more Cavern is worth."""
    def gap(hand, untapped, tapped, pile, lands, life):
        b = board(timing="Your first main phase. You have already played a land this turn.", hand=hand, battlefield=untapped, tapped=tapped, life=life,
                  opponent_deck="Dimir Reanimator", creatures_unknown=True, opp={"lands": lands, "untapped": 0})
        cavern, grave = (engine.check(b, [c if c != "Cavern of Souls" else land for c in pile])["score"]["total"] for land in ("Cavern of Souls", "Watery Grave"))
        return cavern - grave
    o = "Thassa's Oracle"
    one = gap(["Brainstorm"], ["Watery Grave", "Watery Grave", "Swamp"], [], ["Consider", "Brainstorm", o, "Unearth", "Cavern of Souls"], 3, 8)
    two = gap(["Unearth"], [], ["Watery Grave", "Watery Grave"], ["Consider", "Cavern of Souls", o, o, "Watery Grave"], 2, 10)
    assert 5 <= one < two


# --- Sheoldred, Brain Freeze and Show and Tell -------------------------------------------------------------------------

def solver_board(**k):
    from doomsday_bot import solver
    return solver.build({"timing": puzzles.TIMINGS[0][0], "life": 9, "hand": [], "battlefield": ["Watery Grave", "Darkslick Shores"], "tapped": [], "graveyard": ["Doomsday"],
                         "opp_lands": 2, "opp_untapped": 0} | k)


def test_sheoldred_makes_you_pay_for_the_cards_you_draw():
    b = solver_board(hand=["Brainstorm"], opp_deck="Mono-Black Scam", opp_in_play=["Sheoldred, the Apocalypse"])
    (st, ctx), _, _ = engine.setup(b, GOOD)
    c = engine.Checker(ctx)
    assert c.draw(st, 3).life == st.life - 6 and c.draw(st._replace(life=6), 3) is None
    assert c.draw(st._replace(turn=1), 1, draw_step=True).life == st.life       # their clock already counts this one
    b = solver_board(timing=puzzles.TIMINGS[3][0], opp_deck="Mono-Black Scam", opp_in_play=["Sheoldred, the Apocalypse"])  # your upkeep
    (st, ctx), _, _ = engine.setup(b, GOOD)
    assert engine.Checker(ctx).advance(st)[1][1].life == st.life - 2             # but not this one


def test_brain_freeze_mills_the_pile_from_under_a_cantrip():
    pile = ["Thassa's Oracle", "Thought Scour", "Unearth", "Consider", "Daze"]
    now = dict(hand=["Consider", "Unearth"], battlefield=["Watery Grave", "Darkslick Shores"], opp_deck="Misson Breach", opp_untapped=2)
    unseen = engine.check(solver_board(**now), pile)
    assert any(r["threat"] == "Brain Freeze" for r in unseen["score"]["risks"])
    tapped = engine.check(solver_board(**now | {"opp_lands": 1, "opp_untapped": 0}), pile)  # it costs two mana
    assert not any(r["threat"] == "Brain Freeze" for r in tapped["score"]["risks"])
    held = engine.check(solver_board(**now, opp_holding="Brain Freeze"), pile)
    assert held["verdict"] == engine.FAILS and "Brain Freeze" in held["summary"]
    b = solver_board(hand=["Consider"], opp_deck="Misson Breach", opp_untapped=2)
    (st, ctx), _, _ = engine.setup(b, pile)
    c, seen = engine.Checker(ctx), []
    c.frozen(st._replace(storm=1), 1, lambda s: seen.append(s) or ("you", s))
    assert not seen[0].lib and "Thassa's Oracle" in seen[0].gy  # two copies mill six
    seen.clear()
    c.frozen(st._replace(storm=1, hand=("Consider", "Force of Will")), 1, lambda s: seen.append(s) or ("you", s))
    assert [len(s.lib) for s in seen] == [2, 0]  # Force of Will stops the original, but not the copy


def scour_board(**more):
    """You have to wait a turn, with a cantrip on top of a pile that wins when you draw Oracle."""
    return solver_board(**dict(hand=["Brainstorm", "Polluted Delta", "Demonic Tutor", "Darkslick Shores"], battlefield=["Watery Grave", "Darkslick Shores"],
                               tapped=["Swamp"], life=9, opp_deck="Izzet Lurrus", opp_lands=2, opp_untapped=2) | more)


def test_aiming_thought_scour_at_them_costs_a_little():
    """It fills their graveyard, and Consider draws you the same card without that (Liam)."""
    from doomsday_bot import clock
    rest = ["Thassa's Oracle", "Daze", "Force of Will", "Dark Ritual"]  # no Unearth, so milling yourself could lose you Oracle
    on = lambda deck: solver_board(hand=["Brainstorm"], tapped=["Swamp"], opp_deck=deck, opp_untapped=2)
    for deck in ("Izzet Lurrus", "Izzet Tempo", "Mardu Energy", ""):
        scour, consider = (engine.check(on(deck), [c, *rest]) for c in ("Thought Scour", "Consider"))
        assert any(engine.AT_THEM in s for s in scour["steps"]), deck
        part = next(p for p in scour["score"]["parts"] if p.get("about") == "graveyard")
        assert -8 <= part["points"] <= -1 and "Consider" in part["why"], deck
        assert consider["score"]["total"] >= scour["score"]["total"] and not any(p.get("about") == "graveyard" for p in consider["score"]["parts"])
        if deck == "Izzet Lurrus":  # it uses its graveyard
            assert consider["score"]["total"] > scour["score"]["total"]
    (st, ctx), _, _ = engine.setup(on("Izzet Lurrus"), ["Thought Scour", *rest])
    end = st._replace(turn=2, won=True)
    now, later = ([(0, st), (1, st._replace(turn=t, phase="pre", pre_kind="end_step")), (3, end)] for t in (0, 1))
    step = ["Pass the turn", engine.AT_THEM + ", then draw Unearth", "Pass to your turn"]
    assert engine.scoured(ctx, ["Pass the turn"], now) == (1.0, 0)
    early, late = (engine.scoured(ctx, step, x) for x in (now, later))
    assert early[0] < late[0] == clock.SCOURED and early[1] == late[1] == 1  # on their last turn, they don't get to use it


def test_it_mills_itself_when_that_is_as_good_as_milling_them():
    b = solver_board(hand=["Thought Scour", "Unearth"], battlefield=["Watery Grave", "Watery Grave"], opp_deck="Izzet Lurrus")
    r = engine.check(b, ["Thassa's Oracle", "Daze", "Consider", "Force of Will", "Daze"])
    assert any("Mill Thassa's Oracle" in s for s in r["steps"]) and not any(engine.AT_THEM in s for s in r["steps"])


def test_life_ragavan_might_take_is_not_a_reason_to_spend_more():
    """It used to look again with 2 life to spare for each of their turns, so it could settle for a fetchland and a shockland it didn't need."""
    pile = ["Consider", "Thassa's Oracle", "Unearth", "Thassa's Oracle", "Watery Grave"]
    (st, ctx), _, _ = engine.setup(scour_board(), pile)
    assert "Ragavan" in ctx.odds.names
    r = engine.check(scour_board(), pile)
    assert not any(p.get("about") == "life" for p in r["score"]["parts"]) and not any("life" in s for s in r["steps"])


def test_a_line_that_is_ready_for_show_and_tell_scores_more():
    b = solver_board(opp_deck="Sneak and Show")
    (st, ctx), _, _ = engine.setup(b, ["Thassa's Oracle"])
    end = st._replace(turn=1, won=True)
    lines = [[(0, st._replace(hand=hand, lib=lib)), (1, st._replace(phase="pre", pre_kind="end_step", hand=hand, lib=lib)), (2, end)]
             for hand, lib in ((("Thassa's Oracle",), ("Daze", "Daze")), (("Thassa's Oracle",), ("Daze",) * 3), (("Daze",), ("Daze", "Daze")))]
    ready, many, none = (engine.show_gain(ctx, x) for x in lines)
    assert ready > 1 == many == none
    assert "dead card" in str(engine._parts(ctx, 1, [], (1.0, 0), ready)) and "dead card" not in str(engine._parts(ctx, 1, []))
