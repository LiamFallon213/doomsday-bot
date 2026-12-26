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


def test_oracle_ban_only_when_an_oracle_is_in_hand():
    for i in range(400):
        b = puzzles.generate(f"2027-{i % 12 + 1:02d}-{i % 28 + 1:02d}", "Timeless", i)
        if b["twist"] == puzzles.NO_ORACLE:
            assert "Thassa's Oracle" in b["hand"]


def test_brainstorm_is_in_hand_far_more_often_than_chance():
    hands = [puzzles.generate(f"day-{i}", "Timeless")["hand"] for i in range(1000)]
    assert 0.35 < sum("Brainstorm" in h for h in hands) / len(hands) < 0.52
    assert all(len(h) <= 2 and h.count("Brainstorm") <= 1 for h in hands)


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
        skipped += board != puzzles.generate(f"t-{i}", "Timeless")
    assert 0 < skipped < 6  # t-5 has no lands and no win, so a different board is dealt


def test_dealt_boards_are_worth_playing():
    """deals.py is up to date: a few of the days still have a pile that scores LEAST or more."""
    from datetime import date, timedelta
    from doomsday_bot import compiled, deals
    assert len(deals.DAILY) == 365
    if compiled.engine() is None:
        pytest.skip("needs wasmtime")
    rng = random.Random(3)
    boards = [puzzles.deal((date.fromisoformat(deals.START) + timedelta(n)).isoformat(), "Timeless") for n in rng.sample(range(len(deals.DAILY)), 20)]
    for b in boards:
        top = compiled.search(b, 4.0, compiled.engine(), enough=puzzles.LEAST)
        assert top and top[0]["score"]["total"] >= puzzles.LEAST, b
    assert boards[0]["title"].startswith("Doomsday puzzle for 20")
