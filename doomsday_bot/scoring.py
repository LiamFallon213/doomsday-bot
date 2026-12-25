"""Pure vote and points rules. No Discord, no database: easy to unit test."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

PENDING = "pending"
ACCEPTED = "accepted"
REJECTED = "rejected"


@dataclass(frozen=True)
class VoteRules:
    accept_votes: int = 3
    reject_votes: int = 3


@dataclass(frozen=True)
class PointRules:
    accepted: int = 1    # an accepted pile the rules check can't score (it counts as working)
    first_bonus: int = 0
    voter: int = 0


def tally(values: list[int]) -> tuple[int, int]:
    """Count yes (+1) and no (-1) votes."""
    yes = sum(1 for v in values if v > 0)
    no = sum(1 for v in values if v < 0)
    return yes, no


def decide(yes: int, no: int, rules: VoteRules) -> str:
    """Community verdict for a pile, or PENDING while it's still open.

    Accepted once it has `accept_votes` yes votes and more yes than no.
    Rejected once it has `reject_votes` no votes and more no than yes.
    A tie at or above the threshold stays pending for an admin to settle.
    """
    if yes >= rules.accept_votes and yes > no:
        return ACCEPTED
    if no >= rules.reject_votes and no > yes:
        return REJECTED
    return PENDING


@dataclass(frozen=True)
class DecidedPile:
    submission_id: int
    author_id: int
    status: str
    decided_at: str  # ISO timestamp; earlier means decided first
    votes: dict[int, int]  # user_id -> +1 / -1


@dataclass(frozen=True)
class Award:
    user_id: int
    submission_id: int
    amount: int
    reason: str


def awards_for_day(piles: list[DecidedPile], rules: PointRules,
                   scores: dict[int, list[tuple[int, str]]] | None = None) -> list[Award]:
    """Every point earned from one day's piles in one server.

    Recomputed from scratch whenever anything on that day changes (a vote
    settles a pile, or an admin overrides one), so overrides never leave
    stale points behind.

    `scores` maps a pile to the rules check's breakdown, as (points, reason):
    works 1, speed 3/2/1, perfect pile 2, wins through one removal 1. An
    accepted pile the check couldn't score earns `rules.accepted`. The vote or
    an admin still decides whether a pile is accepted at all.
    """
    scores = scores or {}
    awards: list[Award] = []
    first_given = False
    for pile in sorted(piles, key=lambda p: (p.decided_at or "", p.submission_id)):
        if pile.status == ACCEPTED:
            parts = scores.get(pile.submission_id)
            if parts:
                for amount, reason in parts:
                    awards.append(Award(pile.author_id, pile.submission_id, amount, reason))
            elif rules.accepted:
                awards.append(Award(pile.author_id, pile.submission_id, rules.accepted, "pile accepted"))
            if not first_given and rules.first_bonus:
                awards.append(Award(pile.author_id, pile.submission_id, rules.first_bonus, "first accepted pile of the day"))
            first_given = True
        if pile.status in (ACCEPTED, REJECTED) and rules.voter:
            winning = 1 if pile.status == ACCEPTED else -1
            for user_id, value in pile.votes.items():
                if value == winning and user_id != pile.author_id:
                    awards.append(Award(user_id, pile.submission_id, rules.voter, "voted with the result"))
    return awards


def week_start(now: datetime, tz: ZoneInfo) -> datetime:
    """Monday 00:00 of the week containing `now`, in the bot's time zone."""
    local = now.astimezone(tz)
    monday = local.date() - timedelta(days=local.weekday())
    return datetime.combine(monday, time(0, 0), tzinfo=tz)


def parse_pile(text: str) -> list[str]:
    """Turn the submitted pile text into a list of card names, top to bottom.

    Accepts one card per line, optionally numbered ("1. Brainstorm", "2) Oracle").
    """
    cards = []
    for raw in text.splitlines():
        line = raw.strip().lstrip("-*•").strip()
        if len(line) > 2 and line[0].isdigit() and line[1] in ".):":
            line = line[2:].strip()
        if line:
            cards.append(line)
    return cards
