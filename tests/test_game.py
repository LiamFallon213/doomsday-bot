import pytest

from doomsday_bot.config import Config
from doomsday_bot.db import Database
from doomsday_bot.service import Game, GameError

PILE = "Brainstorm\nThassa's Oracle\nIsland\nSwamp\nDark Ritual"
G, DAY = 1, "2026-12-24"


@pytest.fixture
def game(tmp_path):
    cfg = Config(accept_votes=2, reject_votes=2, points_accepted=3, points_first_bonus=2, points_voter=0)
    db = Database(str(tmp_path / "t.db"))
    db.save_post(G, DAY, message_id=100, thread_id=200)
    return Game(db, cfg)


def test_submit_validates_pile(game):
    with pytest.raises(GameError):
        game.submit(G, DAY, 10, "Brainstorm\nIsland", "line")
    sid, _ = game.submit(G, DAY, 10, PILE, "   ")  # the explanation is optional
    assert game.db.get_submission(sid)["line"] == ""
    sid, pile = game.submit(G, DAY, 10, PILE, "Draw, Brainstorm, Oracle")
    assert len(pile) == 5 and sid > 0


def test_submit_needs_a_posted_puzzle(game):
    with pytest.raises(GameError):
        game.submit(G, "2026-12-25", 10, PILE, "line")


def test_submission_limit(game):
    game.cfg.max_submissions_per_day = 1
    game.submit(G, DAY, 10, PILE, "a")
    with pytest.raises(GameError):
        game.submit(G, DAY, 10, PILE, "b")


def test_vote_flow_and_points(game):
    sid, _ = game.submit(G, DAY, 10, PILE, "line")
    with pytest.raises(GameError):
        game.vote(sid, 10, 1)  # own pile
    r = game.vote(sid, 11, 1)
    assert (r.yes, r.no, r.status, r.changed) == (1, 0, "pending", False)
    r = game.vote(sid, 11, -1)  # changing your vote is allowed
    assert (r.yes, r.no) == (0, 1)
    game.vote(sid, 11, 1)
    r = game.vote(sid, 12, 1)
    assert r.status == "accepted" and r.changed
    assert game.db.user_points(G, 10) == 5  # 3 + first-of-day bonus
    with pytest.raises(GameError):
        game.vote(sid, 13, -1)  # closed


def test_admin_override_rescores(game):
    a, _ = game.submit(G, DAY, 10, PILE, "a")
    b, _ = game.submit(G, DAY, 20, PILE, "b")
    game.admin_rule(a, "accepted", G)
    game.admin_rule(b, "accepted", G)
    assert game.db.user_points(G, 10) == 5
    assert game.db.user_points(G, 20) == 3
    game.admin_rule(a, "rejected", G)  # first pile overturned: bonus moves to b
    assert game.db.user_points(G, 10) == 0
    assert game.db.user_points(G, 20) == 5
    game.admin_rule(b, "pending", G)  # reopened: no points until decided again
    assert game.db.user_points(G, 20) == 0


def test_admin_rule_other_server(game):
    sid, _ = game.submit(G, DAY, 10, PILE, "a")
    with pytest.raises(GameError):
        game.admin_rule(sid, "accepted", guild_id=999)


def test_leaderboard_week_and_all(game):
    old_day = "2026-12-01"
    game.db.save_post(G, old_day, 1, 2)
    old, _ = game.submit(G, old_day, 30, PILE, "x")
    game.admin_rule(old, "accepted", G)
    new, _ = game.submit(G, DAY, 10, PILE, "y")
    game.admin_rule(new, "accepted", G)
    from datetime import datetime, timezone
    now = datetime(2026, 12, 24, 20, tzinfo=timezone.utc)
    assert game.leaderboard(G, "week", now) == [(10, 5)]
    assert {u for u, _ in game.leaderboard(G, "all", now)} == {10, 30}


def test_check_budget(game):
    game.cfg.claude_checks_per_day = 1
    sid, _ = game.submit(G, DAY, 10, PILE, "a")
    sid2, _ = game.submit(G, DAY, 20, PILE, "b")
    assert game.check_allowed(sid, DAY)
    game.db.save_check(sid, DAY, {"steps": [], "verdict": "unsure", "concerns": []})
    assert game.check_allowed(sid, DAY)  # cached result is free
    assert not game.check_allowed(sid2, DAY)
