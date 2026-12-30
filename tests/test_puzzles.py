import random

import pytest

from doomsday_bot import puzzles
from doomsday_bot.config import FORMATS


def test_generator_is_deterministic_and_valid():
    for fmt in FORMATS:
        a = puzzles.generate("2026-12-24", fmt)
        b = puzzles.generate("2026-12-24", fmt)
        assert a == b
        assert puzzles.is_valid(a)
        assert a["format"] == fmt


def test_different_days_differ():
    boards = {str(puzzles.generate(f"2026-12-{d:02d}", "Legacy")) for d in range(1, 15)}
    assert len(boards) > 10


def test_timeless_boards_use_only_the_doomsday_deck():
    from doomsday_bot import engine
    deck = engine.deck_counts()
    for d in range(1, 29):
        p = puzzles.generate(f"2026-02-{d:02d}", "Timeless")
        for card in p["hand"] + p["battlefield"]:
            if not card.startswith("No "):
                assert engine.canonical(card) in deck, card


def test_is_valid_rejects_bad_shapes():
    good = puzzles.generate("2026-12-24", "Legacy")
    assert not puzzles.is_valid({**good, "life": 0})
    assert not puzzles.is_valid({**good, "hand": "Brainstorm"})
    bad = dict(good)
    del bad["opponent"]
    assert not puzzles.is_valid(bad)
    assert "Doomsday" in puzzles.describe(good)


def test_default_format_is_timeless(monkeypatch):
    from doomsday_bot.config import Config

    monkeypatch.delenv("FORMAT", raising=False)
    assert Config().format == "Timeless"
    assert Config.from_env().format == "Timeless"
    monkeypatch.setenv("FORMAT", "legacy")  # hidden for now: only Timeless is offered
    import pytest
    with pytest.raises(ValueError):
        Config.from_env()


def test_metagame_snapshot_is_sound():
    from doomsday_bot import metagame
    assert metagame.check() == []
    assert metagame.author(metagame.deck_named("Mardu Energy")) == "Korae"
    assert metagame.author(metagame.deck_named("Izzet Affinity")) is None
    assert "Metaconfluence" in metagame.credit(metagame.deck_named("Mardu Energy"))


def test_timeless_opponents_come_from_every_tier():
    from doomsday_bot import metagame
    seen = {puzzles.generate(f"2027-01-{d:02d}", "Timeless", s)["opponent_tier"] for d in range(1, 29) for s in range(4)}
    assert seen == set(t for t in metagame.TIER_WEIGHTS if any(x["tier"] == t for x in metagame.DECKS))
    board = puzzles.generate("2027-01-05", "Timeless")
    assert puzzles.is_valid(board)
    assert metagame.credit_info(board["opponent_deck"])["list"].startswith("https://moxfield.com/")


def test_boards_say_pre_or_post_board_and_have_no_uncracked_fetches():
    from doomsday_bot import engine
    seen = set()
    for d in range(1, 29):
        p = puzzles.generate(f"2027-03-{d:02d}", "Timeless")
        seen.add(p["postboard"])
        assert p["game"] in (puzzles.PRE_BOARD, puzzles.POST_BOARD)
        assert not any("uncracked" in c for c in p["battlefield"])
        if not p["postboard"]:
            side = set(engine.deck_counts(True)) - set(engine.deck_counts(False))
            assert not side & set(p["hand"])
            assert "(sideboard)" not in (p["opponent_detail"]["holding"] or "")
    assert seen == {True, False}


def test_what_makes_a_board_unusual_comes_from_the_game():
    """No made-up rules like "at most two spells": hate in play, very low life, an odd hand and so on (Liam)."""
    from doomsday_bot import metagame
    boards = [puzzles.generate(f"day-{i}", "Timeless") for i in range(600)]
    assert not any(b["twist"] for b in boards)
    share = lambda f: sum(map(f, boards)) / len(boards)
    assert 0.1 < share(lambda b: b["life"] <= 3) < 0.3
    assert 0.05 < share(lambda b: any(c.startswith("Chrome Mox") for c in b["battlefield"])) < 0.2
    assert 0.3 < share(lambda b: any(metagame.ROLES.get(c.split(" (")[0], ("",))[0] in ("tax", "graveyard") for c in b["opponent_detail"]["in_play"]))
    shaman = next(b for b in boards if b["opponent_detail"]["holding"] == "Deathrite Shaman")
    assert "turn after they cast it" in shaman["opponent_detail"]["notes"][-1]


def test_brainstorm_is_in_hand_far_more_often_than_chance():
    hands = [puzzles.generate(f"day-{i}", "Timeless")["hand"] for i in range(1000)]
    assert 0.35 < sum("Brainstorm" in h for h in hands) / len(hands) < 0.55
    assert all(len(h) <= 3 and h.count("Brainstorm") <= 1 for h in hands)


def test_claude_is_told_to_keep_brainstorm():
    claude_client = __import__("pytest").importorskip("doomsday_bot.claude_client")
    assert "Brainstorm in hand, keep it there" in claude_client.TIMELESS_RULES


def test_dealt_boards_can_be_won_and_are_the_same_every_time():
    from doomsday_bot import engine
    skipped = 0
    for i in range(12):
        board = puzzles.deal(f"t-{i}", "Timeless")
        pile = engine.winnable(board)
        assert pile and engine.check(board, engine.validate_pile(board, pile))["verdict"] == engine.WORKS
        assert board == puzzles.deal(f"t-{i}", "Timeless") and board["title"] == f"Doomsday puzzle for t-{i}"
        skipped += board != next(b for n in range(puzzles.ATTEMPTS) if puzzles.in_main(b := puzzles.attempt(f"t-{i}", "Timeless", 0, n)))
    assert skipped < 6


def test_dealt_boards_are_worth_playing():
    """deals.py is up to date: a few of the days still have a good pile that clearly beats every stock pile, and no board comes up twice."""
    from datetime import date, timedelta
    from doomsday_bot import compiled, deals, engine, stock
    new = deals.DAILY[deals.NEW:]
    assert len(new) == len(set(new)) and len(deals.DAILY) >= 300
    if compiled.engine() is None:
        pytest.skip("needs wasmtime")
    rng, last = random.Random(3), None
    days = [(date.fromisoformat(deals.START) + timedelta(n)).isoformat() for n in range(deals.NEW, len(deals.DAILY))]
    for day in days:
        b = puzzles.deal(day, "Timeless")
        assert b["title"] == f"Doomsday puzzle for {day}" and b["opponent_deck"] != last and engine.setup(b, [])[0]
        last = b["opponent_deck"]
    for day in rng.sample(days, 12):
        b = puzzles.deal(day, "Timeless")
        left, run = dict(engine.pile_choices(b)), compiled.engine()
        known = compiled.best_of(b, [p for p in stock.STOCK_PILES if all(p.count(c) <= left.get(c, 0) for c in p)], run)
        need = max(45, known + puzzles.CLEVER)
        top = compiled.search(b, 4.0, run, enough=need)
        assert top and top[0]["score"]["total"] >= need, b


def test_every_puzzle_starts_when_doomsday_can_be_cast():
    """Never in your upkeep or their end step (Liam)."""
    from datetime import date, timedelta
    from doomsday_bot import deals
    first = (date(2026, 12, 30) - date.fromisoformat(deals.START)).days  # the days before this had been played already
    for n in range(first, len(deals.DAILY) + 5):  # and a few days past the end of the list
        assert "main phase" in puzzles.deal((date.fromisoformat(deals.START) + timedelta(n)).isoformat(), "Timeless")["timing"]
    for i in range(40):
        assert "main phase" in puzzles.example(f"batch-{i}", "Timeless")["timing"] and puzzles.example(f"batch-{i}", "Timeless") == puzzles.example(f"batch-{i}", "Timeless")
        assert "main phase" in puzzles.random_board(puzzles.random_number())["timing"]
