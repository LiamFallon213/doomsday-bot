from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from doomsday_bot import scoring
from doomsday_bot.scoring import ACCEPTED, PENDING, REJECTED, DecidedPile, PointRules, VoteRules


def test_tally():
    assert scoring.tally([1, 1, -1]) == (2, 1)
    assert scoring.tally([]) == (0, 0)


def test_decide_thresholds():
    rules = VoteRules(accept_votes=3, reject_votes=3)
    assert scoring.decide(2, 0, rules) == PENDING
    assert scoring.decide(3, 0, rules) == ACCEPTED
    assert scoring.decide(3, 2, rules) == ACCEPTED
    assert scoring.decide(0, 3, rules) == REJECTED
    assert scoring.decide(3, 3, rules) == PENDING  # tie goes to an admin
    assert scoring.decide(4, 4, rules) == PENDING


def test_awards_first_bonus_goes_to_earliest_accepted():
    rules = PointRules(accepted=3, first_bonus=2, voter=0)
    piles = [
        DecidedPile(2, author_id=20, status=ACCEPTED, decided_at="2026-12-24T10:00", votes={}),
        DecidedPile(1, author_id=10, status=ACCEPTED, decided_at="2026-12-24T09:00", votes={}),
        DecidedPile(3, author_id=30, status=REJECTED, decided_at="2026-12-24T08:00", votes={}),
        DecidedPile(4, author_id=40, status=PENDING, decided_at="", votes={}),
    ]
    awards = scoring.awards_for_day(piles, rules)
    totals = {}
    for a in awards:
        totals[a.user_id] = totals.get(a.user_id, 0) + a.amount
    assert totals == {10: 5, 20: 3}


def test_voter_points_only_for_winning_side_and_not_author():
    rules = PointRules(accepted=3, first_bonus=0, voter=1)
    pile = DecidedPile(1, author_id=10, status=REJECTED, decided_at="x", votes={11: -1, 12: -1, 13: 1, 10: -1})
    awards = scoring.awards_for_day([pile], rules)
    assert sorted(a.user_id for a in awards) == [11, 12]


def test_week_start_is_monday_midnight_local():
    tz = ZoneInfo("America/Denver")
    # Tuesday 2026-12-29 03:00 UTC is Monday 2026-12-28 20:00 in Denver
    start = scoring.week_start(datetime(2026, 12, 29, 3, 0, tzinfo=timezone.utc), tz)
    assert start.date().isoformat() == "2026-12-28"
    assert (start.hour, start.minute) == (0, 0)


def test_parse_pile_handles_numbers_and_bullets():
    text = "1. Brainstorm\n2) Thassa's Oracle\n- Island\n\n• Swamp\nLion's Eye Diamond\n"
    assert scoring.parse_pile(text) == ["Brainstorm", "Thassa's Oracle", "Island", "Swamp", "Lion's Eye Diamond"]


def test_accepted_piles_score_from_the_rules_check():
    from doomsday_bot.scoring import ACCEPTED, DecidedPile, PointRules, awards_for_day
    piles = [DecidedPile(1, 10, ACCEPTED, "2026-12-24T10:00", {}), DecidedPile(2, 11, ACCEPTED, "2026-12-24T11:00", {})]
    scores = {1: [(1, "the pile works"), (3, "wins the turn Doomsday resolved"), (2, "perfect pile")]}
    awards = awards_for_day(piles, PointRules(), scores)
    assert sum(a.amount for a in awards if a.user_id == 10) == 6
    assert sum(a.amount for a in awards if a.user_id == 11) == PointRules().accepted  # accepted, but the check couldn't score it


def test_leaderboard_ties_go_to_the_earlier_submission():
    from doomsday_bot.db import Database
    db = Database(":memory:")
    db.replace_day_points(1, "2026-12-24", [(20, 5, 3, "x"), (10, 4, 3, "x")])
    assert [u for u, _ in db.leaderboard(1)] == [10, 20]  # pile #4 came before pile #5
