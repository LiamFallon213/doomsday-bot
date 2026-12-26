"""Game logic that sits between Discord and the database.

Nothing in here talks to Discord, so it can be tested on its own.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from . import engine, scoring, solver
from .config import Config
from .db import Database


ADMIN_ONLY = "Only admins can do that."


class GameError(Exception):
    """Something the user did that we should explain back to them."""


def result_text(sub, author: str) -> str:
    """What gets announced when a pile is decided or reopened. Shared by the bot and the sandbox."""
    sid = sub["id"]
    how = DECIDED_BY.get(sub["decided_by"], "")
    if sub["status"] == scoring.ACCEPTED:
        return f"Pile #{sid} from {author} was accepted {how}. Points are on the leaderboard."
    if sub["status"] == scoring.REJECTED:
        return f"Pile #{sid} from {author} was rejected {how}."
    return f"Pile #{sid} is waiting for a moderator."


DECIDED_BY = {"engine": "by the rules check", "admin": "by a moderator", "vote": "by community vote"}


@dataclass
class VoteResult:
    yes: int
    no: int
    status: str
    changed: bool  # True when this vote settled the pile


class Game:
    def __init__(self, db: Database, cfg: Config):
        self.db = db
        self.cfg = cfg
        self.vote_rules = scoring.VoteRules(cfg.accept_votes, cfg.reject_votes)
        self.point_rules = scoring.PointRules(cfg.points_accepted, cfg.points_first_bonus, cfg.points_voter)

    # --- dates ----------------------------------------------------------
    def today(self, now: datetime | None = None) -> str:
        now = now or datetime.now(timezone.utc)
        return now.astimezone(self.cfg.tz).date().isoformat()

    def week_start_date(self, now: datetime | None = None) -> str:
        now = now or datetime.now(timezone.utc)
        return scoring.week_start(now, self.cfg.tz).date().isoformat()

    def last_week_range(self, now: datetime | None = None) -> tuple[str, str]:
        this_week = scoring.week_start(now or datetime.now(timezone.utc), self.cfg.tz).date()
        return (this_week - timedelta(days=7)).isoformat(), this_week.isoformat()

    # --- submissions ----------------------------------------------------
    def submit(self, guild_id: int, date: str, author_id: int, pile_text: str, line: str) -> tuple[int, list[str]]:
        if self.db.get_post(guild_id, date) is None:
            raise GameError("There's no puzzle posted today yet.")
        pile = scoring.parse_pile(pile_text)
        if len(pile) != 5:
            raise GameError(f"A Doomsday pile is exactly 5 cards, one per line. I counted {len(pile)}.")
        board = self.db.get_puzzle(date)
        if board and board.get("format") == "Timeless":
            try:
                pile = engine.validate_pile(board, pile)
            except ValueError as e:
                raise GameError(str(e)) from None
        line = (line or "").strip()  # optional: how it wins, in the player's words
        limit = self.cfg.max_submissions_per_day
        if limit and self.sent(guild_id, date, author_id) >= limit:
            raise GameError(f"You've already sent {limit} piles today.")
        sid = self.db.add_submission(guild_id, date, author_id, pile, line)
        self.judge(sid)
        return sid, pile

    def sent(self, guild_id: int, date: str, author_id: int) -> int:
        """How many piles this player has sent for the day's board."""
        return self.db.count_user_submissions(guild_id, date, author_id)

    def board_for(self, sub) -> dict | None:
        """The board a pile was built for."""
        return self.db.get_puzzle(sub["date"])

    def judge(self, sid: int) -> str:
        """The rules check decides the pile (Liam: the engine is the primary judge, with appeals
        to a moderator). Works: accepted. Fails: rejected. Can't tell, or a board the check can't
        read: left waiting for a moderator. Returns the new status."""
        sub = self.db.get_submission(sid)
        result = self.rules_check(sid)
        verdict = (result or {}).get("verdict")
        if verdict == engine.WORKS:
            self.db.set_status(sid, scoring.ACCEPTED, "engine")
        elif verdict == engine.FAILS:
            self.db.set_status(sid, scoring.REJECTED, "engine")
        else:
            return scoring.PENDING
        self.rescore_day(int(sub["guild_id"]), sub["date"])
        return self.db.get_submission(sid)["status"]

    def needs_mod(self, sid: int) -> bool:
        """True when a moderator should look: the check couldn't decide, or someone appealed."""
        sub = self.db.get_submission(sid)
        return bool(sub) and (sub["status"] == scoring.PENDING or bool(self.db.open_appeals(sid)))

    # --- appeals --------------------------------------------------------
    def appeal(self, sid: int, user_id: int, reason: str) -> None:
        """Flag that the rules check got a pile wrong, for a moderator to rule on."""
        sub = self.db.get_submission(sid)
        if sub is None:
            raise GameError("I can't find that pile.")
        if sub["status"] == scoring.PENDING:
            raise GameError("This pile is already waiting for a moderator.")
        reason = " ".join((reason or "").split())[:500] or "No reason given."
        if not self.db.add_appeal(sid, user_id, reason):
            raise GameError("You've already appealed this pile. A moderator will take a look.")

    # --- voting ---------------------------------------------------------
    def vote(self, sid: int, user_id: int, value: int) -> VoteResult:
        sub = self.db.get_submission(sid)
        if sub is None:
            raise GameError("I can't find that pile.")
        if int(sub["author_id"]) == user_id:
            raise GameError("You can't vote on your own pile.")
        if sub["status"] != scoring.PENDING:
            raise GameError(f"Voting is closed: this pile was {sub['status']}.")
        self.db.set_vote(sid, user_id, 1 if value > 0 else -1)
        yes, no = scoring.tally(list(self.db.get_votes(sid).values()))
        status = scoring.decide(yes, no, self.vote_rules)
        changed = status != scoring.PENDING
        if changed:
            self.db.set_status(sid, status, "vote")
            self.rescore_day(int(sub["guild_id"]), sub["date"])
        return VoteResult(yes, no, status, changed)

    def admin_rule(self, sid: int, verdict: str, guild_id: int) -> str:
        """Admin override. verdict is 'accepted', 'rejected' or 'pending' (reopen)."""
        if verdict not in (scoring.ACCEPTED, scoring.REJECTED, scoring.PENDING):
            raise GameError("Verdict must be accepted, rejected or pending.")
        sub = self.db.get_submission(sid)
        if sub is None or int(sub["guild_id"]) != guild_id:
            raise GameError("I can't find that pile in this server.")
        if verdict == scoring.PENDING:  # reopen: let the rules check decide again
            self.db.set_status(sid, scoring.PENDING, None)
            self.db.resolve_appeals(sid)
            self.rescore_day(guild_id, sub["date"])
            return self.judge(sid)
        self.db.set_status(sid, verdict, "admin")
        self.db.resolve_appeals(sid)
        self.rescore_day(guild_id, sub["date"])
        return verdict

    def counts(self, sid: int) -> tuple[int, int]:
        return scoring.tally(list(self.db.get_votes(sid).values()))

    # --- points ---------------------------------------------------------
    def rescore_day(self, guild_id: int, date: str) -> None:
        piles = [
            scoring.DecidedPile(
                submission_id=int(s["id"]),
                author_id=int(s["author_id"]),
                status=s["status"],
                decided_at=s["decided_at"] or "",
                votes=self.db.get_votes(int(s["id"])),
            )
            for s in self.db.day_submissions(guild_id, date)
        ]
        scores = {}
        for p in piles:
            if p.status == scoring.ACCEPTED:
                result = self.rules_check(p.submission_id)
                if result and result.get("score"):
                    scores[p.submission_id] = [(x["points"], x["reason"]) for x in result["score"]["parts"]]
        awards = scoring.awards_for_day(piles, self.point_rules, scores)
        self.db.replace_day_points(guild_id, date, [(a.user_id, a.submission_id, a.amount, a.reason) for a in awards])

    def recount_day(self, guild_id: int, date: str) -> None:
        """Judge the day's piles again and recount its points, after the rules check or the scoring has changed.
        Piles a moderator (or, long ago, a vote) decided keep their result."""
        for sub in self.db.day_submissions(guild_id, date):
            if sub["decided_by"] not in ("engine", None):
                continue
            verdict = (self.rules_check(int(sub["id"])) or {}).get("verdict")
            status = {engine.WORKS: scoring.ACCEPTED, engine.FAILS: scoring.REJECTED}.get(verdict, scoring.PENDING)
            if status != sub["status"]:
                self.db.set_status(int(sub["id"]), status, "engine" if status != scoring.PENDING else None)
        self.rescore_day(guild_id, date)

    def recount_if_scoring_changed(self) -> bool:
        """Count every saved pile's points again if they were counted under older scoring rules. True if it did."""
        if self.db.scoring_version() == engine.SCORING:
            return False
        for guild_id, date in self.db.all_puzzle_days():
            self.recount_day(guild_id, date)
        for row in self.db.queued():
            answer = json.loads(row["answer"])
            score = engine.check(json.loads(row["data"]), answer.get("pile") or []).get("score")
            if score:
                self.db.set_queued_answer(row["id"], {**answer, "score": score["total"], "max": score["max"]})
        self.db.set_scoring_version(engine.SCORING)
        return True

    def leaderboard(self, guild_id: int, period: str, now: datetime | None = None) -> list[tuple[int, int]]:
        since = self.week_start_date(now) if period == "week" else None
        return self.db.leaderboard(guild_id, since)

    # --- Claude check budget --------------------------------------------
    def check_allowed(self, sid: int, date: str) -> bool:
        """True if a new Claude walkthrough fits today's budget (cached ones are free)."""
        if self.db.get_check(sid) is not None:
            return True
        return self.db.checks_on(date) < self.cfg.claude_checks_per_day

    # --- rules check (it decides piles; moderators can override) -------------
    def rules_check(self, sid: int) -> dict | None:
        sub = self.db.get_submission(sid)
        if sub is None:
            return None
        board = self.board_for(sub)
        if board is None:
            return None
        return engine.check(board, self.pile_of(sub))

    def better_line(self, sid: int, seconds: float = 4.0, found: list[str] | None = None) -> dict | None:
        """A pile the rules check finds that scores higher than this one, or None."""
        sub = self.db.get_submission(sid)
        board = self.board_for(sub) if sub else None
        if board is None:
            return None
        return solver.better_pile(board, self.pile_of(sub), seconds, found)

    @staticmethod
    def pile_of(sub) -> list[str]:
        return json.loads(sub["pile"])
