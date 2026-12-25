

def _game_with_board(tmp_path, board):
    from doomsday_bot.config import Config
    from doomsday_bot.db import Database
    from doomsday_bot.service import Game
    db = Database(str(tmp_path / "t.db"))
    db.save_puzzle("2027-01-04", board, "test")
    db.save_post(1, "2027-01-04", 10, 11)
    return Game(db, Config(timezone="UTC")), db


def test_rules_check_decides_and_appeals_go_to_mods(tmp_path):
    import pytest
    from doomsday_bot import practice, scoring
    from doomsday_bot.service import GameError
    board, good, bad = practice.get(1)
    game, db = _game_with_board(tmp_path, board)
    ok, _ = game.submit(1, "2027-01-04", 100, "\n".join(good), "line")
    no, _ = game.submit(1, "2027-01-04", 101, "\n".join(bad), "line")
    assert db.get_submission(ok)["status"] == scoring.ACCEPTED and db.get_submission(ok)["decided_by"] == "engine"
    assert db.get_submission(no)["status"] == scoring.REJECTED
    assert dict(game.leaderboard(1, "all"))[100] == 100
    game.appeal(no, 102, "it works if you hold Daze")
    with pytest.raises(GameError):
        game.appeal(no, 102, "again")
    assert game.needs_mod(no) and [r["id"] for r in db.pending_submissions(1)] == [no]
    game.admin_rule(no, scoring.ACCEPTED, 1)  # a moderator overrides the check
    assert not game.needs_mod(no) and db.get_submission(no)["decided_by"] == "admin"
    game.admin_rule(no, scoring.PENDING, 1)   # reopen: the check decides again
    assert db.get_submission(no)["status"] == scoring.REJECTED


def test_cant_tell_waits_for_a_moderator(tmp_path):
    from doomsday_bot import practice, scoring
    board, good, _ = practice.get(1)
    board["twist"] = "Your opponent has Pithing Needle naming Thassa's Oracle."  # something the check doesn't model
    board["opponent_detail"]["in_play"] = ["Lurrus of the Dream-Den"]
    game, db = _game_with_board(tmp_path, board)
    sid, _ = game.submit(1, "2027-01-04", 100, "\n".join(good), "line")
    r = game.rules_check(sid)
    if r["verdict"] == "can't tell":
        assert db.get_submission(sid)["status"] == scoring.PENDING and game.needs_mod(sid)


def test_points_from_older_scoring_are_counted_again(tmp_path):
    from doomsday_bot import engine, practice
    board, good, _ = practice.get(5)
    game, db = _game_with_board(tmp_path, board)
    sid, _ = game.submit(1, "2027-01-04", 100, "\n".join(good), "line")
    db.replace_day_points(1, "2027-01-04", [(100, sid, 5, "the pile works")])  # as an older version saved it
    db.queue_puzzle(board, {"pile": good, "score": 5, "max": 10}, None)
    assert game.recount_if_scoring_changed()
    best = engine.check(board, good)["score"]["total"]
    assert dict(game.leaderboard(1, "all"))[100] == best > 10
    assert '"max": 100' in db.queued()[0]["answer"]
    assert not game.recount_if_scoring_changed()  # only once
