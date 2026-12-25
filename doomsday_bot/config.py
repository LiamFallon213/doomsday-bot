"""Settings, read from environment variables (or a .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import time, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

FORMATS = ("Timeless", "Legacy", "Vintage")
# Formats offered to players. Legacy and Vintage are hidden for now (Liam): the rules check and the
# card picker only know the Timeless Dimir Doomsday list. Add them back here to bring them back.
SHOWN_FORMATS = ("Timeless",)


def _int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    return int(raw) if raw else default


def _text(name: str, default: str) -> str:
    return os.getenv(name, "").strip() or default


def _bool(name: str, default: bool) -> bool:
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    return raw in ("1", "true", "yes", "on")


def _ids(name: str) -> list[int]:
    raw = os.getenv(name, "")
    return [int(x) for x in raw.replace(" ", "").split(",") if x]


def _post_time(raw: str) -> time:
    hour, minute = raw.strip().split(":")
    return time(int(hour), int(minute))


@dataclass
class Config:
    discord_token: str = ""
    anthropic_api_key: str = ""
    guild_ids: list[int] = field(default_factory=list)
    post_time: time = time(9, 0)
    timezone: str = "America/Denver"
    format: str = "Timeless"
    accept_votes: int = 3
    reject_votes: int = 3
    points_accepted: int = 50  # accepted piles the rules check can't score
    points_first_bonus: int = 0
    points_voter: int = 0
    max_submissions_per_day: int = 3
    claude_model: str = "claude-opus-5-6"
    claude_effort: str = "medium"
    claude_generate_puzzles: bool = True
    puzzle_batch_size: int = 10    # boards asked for in each weekly batch (some fail the solver)
    puzzle_queue_low: int = 4      # start a new batch when fewer than this many are waiting
    claude_checks: bool = False  # the rules engine checks piles; Claude is an opt-in second opinion
    claude_checks_per_day: int = 15
    admin_role_id: int | None = None
    db_path: str = "doomsday.db"

    @property
    def tz(self) -> tzinfo:
        try:
            return ZoneInfo(self.timezone)
        except ZoneInfoNotFoundError:
            if self.timezone.upper() == "UTC":  # e.g. in the browser, with no time zone database
                return timezone.utc
            raise

    @property
    def claude_enabled(self) -> bool:
        return bool(self.anthropic_api_key)

    @classmethod
    def from_env(cls) -> "Config":
        fmt = os.getenv("FORMAT", "Timeless").strip().title() or "Timeless"
        if fmt not in SHOWN_FORMATS:
            raise ValueError(f"FORMAT must be one of {', '.join(SHOWN_FORMATS)}, got {fmt!r}")
        admin_role = os.getenv("ADMIN_ROLE_ID", "").strip()
        cfg = cls(
            discord_token=os.getenv("DISCORD_TOKEN", "").strip(),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
            guild_ids=_ids("GUILD_IDS"),
            post_time=_post_time(_text("POST_TIME", "09:00")),
            timezone=_text("TIMEZONE", "America/Denver"),
            format=fmt,
            accept_votes=_int("ACCEPT_VOTES", 3),
            reject_votes=_int("REJECT_VOTES", 3),
            points_accepted=_int("POINTS_ACCEPTED", 50),
            points_first_bonus=_int("POINTS_FIRST_BONUS", 0),
            points_voter=_int("POINTS_VOTER", 0),
            max_submissions_per_day=_int("MAX_SUBMISSIONS_PER_DAY", 3),
            claude_model=_text("CLAUDE_MODEL", "claude-opus-5-6"),
            claude_effort=_text("CLAUDE_EFFORT", "medium"),
            claude_generate_puzzles=_bool("CLAUDE_GENERATE_PUZZLES", True),
            puzzle_batch_size=max(1, min(50, _int("PUZZLE_BATCH_SIZE", 10))),
            puzzle_queue_low=max(0, _int("PUZZLE_QUEUE_LOW", 4)),
            claude_checks=_bool("CLAUDE_CHECKS", False),
            claude_checks_per_day=_int("CLAUDE_CHECKS_PER_DAY", 15),
            admin_role_id=int(admin_role) if admin_role else None,
            db_path=_text("DB_PATH", "doomsday.db"),
        )
        ZoneInfo(cfg.timezone)  # fail fast on a bad time zone name
        return cfg
