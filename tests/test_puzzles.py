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


def test_timeless_avoids_cards_not_on_arena():
    banned = {"Ponder", "Preordain", "Lotus Petal", "Street Wraith", "Gitaxian Probe"}
    for d in range(1, 29):
        p = puzzles.generate(f"2026-02-{d:02d}", "Timeless")
        assert not banned & set(p["hand"] + p["battlefield"])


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
    monkeypatch.setenv("FORMAT", "legacy")
    assert Config.from_env().format == "Legacy"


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
