"""SQLite storage. One small file, no server to run."""

from __future__ import annotations

import json
import pathlib
import sqlite3
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS puzzles (
    date TEXT PRIMARY KEY,          -- YYYY-MM-DD in the bot's time zone
    data TEXT NOT NULL,             -- puzzle as JSON
    source TEXT NOT NULL            -- 'claude' or 'generator'
);
CREATE TABLE IF NOT EXISTS guild_settings (
    guild_id INTEGER PRIMARY KEY,
    channel_id INTEGER NOT NULL,
    admin_role_id INTEGER,
    ping_role_id INTEGER            -- told when the day's puzzle goes up
);
CREATE TABLE IF NOT EXISTS daily_posts (
    guild_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    message_id INTEGER NOT NULL,
    thread_id INTEGER NOT NULL,
    PRIMARY KEY (guild_id, date)
);
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    author_id INTEGER NOT NULL,
    pile TEXT NOT NULL,             -- JSON list of 5 card names, top to bottom
    line TEXT NOT NULL,             -- how the pile wins, in the author's words
    status TEXT NOT NULL DEFAULT 'pending',
    decided_by TEXT,                -- 'engine' (the rules check), 'admin', or 'vote' (older piles)
    decided_at TEXT,
    message_id INTEGER,
    channel_id INTEGER,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sub_day ON submissions (guild_id, date);
CREATE TABLE IF NOT EXISTS doomfish_checks (   -- every /dd check, so moderators can spot someone checking the day's puzzle
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    at INTEGER NOT NULL,            -- seconds since 1970
    date TEXT,                      -- the day's puzzle it matches, if any
    spec TEXT NOT NULL,             -- the board, as JSON
    pile TEXT,                      -- the pile they checked, as JSON, or nothing if they asked for the best one
    best TEXT                       -- the best pile it showed, as JSON
);
CREATE TABLE IF NOT EXISTS votes (
    submission_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    value INTEGER NOT NULL,         -- +1 yes, -1 no
    PRIMARY KEY (submission_id, user_id)
);
CREATE TABLE IF NOT EXISTS points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    submission_id INTEGER NOT NULL,
    date TEXT NOT NULL,             -- puzzle day the points came from
    amount INTEGER NOT NULL,
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_points_guild ON points (guild_id, created_at);
CREATE TABLE IF NOT EXISTS appeals (
    submission_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    reason TEXT NOT NULL,           -- why they think the rules check got it wrong
    created_at TEXT NOT NULL,
    resolved_at TEXT,               -- set when an admin rules on the pile
    PRIMARY KEY (submission_id, user_id)
);
CREATE TABLE IF NOT EXISTS puzzle_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT NOT NULL,             -- puzzle as JSON, waiting for a day
    answer TEXT NOT NULL,           -- JSON: a pile the solver found that works, and its score
    batch_id TEXT,                  -- the Claude batch it came from
    created_at TEXT NOT NULL,
    used_on TEXT                    -- the day it was posted, once used
);
CREATE TABLE IF NOT EXISTS puzzle_batches (
    batch_id TEXT PRIMARY KEY,      -- Anthropic Message Batches id
    created_at TEXT NOT NULL,
    requested INTEGER NOT NULL,
    status TEXT NOT NULL,           -- 'running', then 'done' or 'failed'
    kept INTEGER                    -- how many puzzles passed the solver
);
CREATE TABLE IF NOT EXISTS checks (
    submission_id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    result TEXT NOT NULL,           -- JSON from Claude
    created_at TEXT NOT NULL
);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class Database:
    def __init__(self, path: str, dump: str | None = None):
        """Open (or create) the database. `dump` is SQL from dump(), used to restore a copy."""
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        if path != ":memory:":
            self.conn.execute("PRAGMA journal_mode=WAL")
        if dump:
            self.conn.executescript(dump)
        self.conn.executescript(SCHEMA)
        if "ping_role_id" not in [c["name"] for c in self.conn.execute("PRAGMA table_info(guild_settings)")]:  # made before there was one
            self.conn.execute("ALTER TABLE guild_settings ADD COLUMN ping_role_id INTEGER")
        self.conn.commit()

    def backup(self, keep: int = 7) -> pathlib.Path | None:
        """Save a copy as backups/<name>-<date>.db beside the database, and drop all but the newest `keep`."""
        path = self.conn.execute("PRAGMA database_list").fetchone()["file"]
        if not path:  # in memory, as in tests and the browser
            return None
        src = pathlib.Path(path)
        folder = src.parent / "backups"
        folder.mkdir(exist_ok=True)
        copy = folder / f"{src.stem}-{datetime.now(timezone.utc):%Y-%m-%d}.db"
        reader, writer = sqlite3.connect(path), sqlite3.connect(copy)  # its own connection, so it can run in a thread
        try:
            reader.backup(writer)
        finally:
            reader.close()
            writer.close()
        for old in sorted(folder.glob(f"{src.stem}-*.db"))[:-keep]:
            old.unlink()
        return copy

    def dump(self) -> str:
        """The whole database as SQL text (the browser sandbox saves this)."""
        return "\n".join(self.conn.iterdump())

    # Which version of the scoring the saved points were counted with (engine.SCORING), kept in the file's own version number.
    def scoring_version(self) -> int:
        return self.conn.execute("PRAGMA user_version").fetchone()[0]

    def set_scoring_version(self, version: int) -> None:
        self.conn.execute(f"PRAGMA user_version = {int(version)}")
        self.conn.commit()

    def all_puzzle_days(self) -> list[tuple[int, str]]:
        rows = self.conn.execute("SELECT DISTINCT guild_id, date FROM submissions").fetchall()
        return [(r["guild_id"], r["date"]) for r in rows]

    def puzzle_days(self, guild_id: int) -> list[str]:
        rows = self.conn.execute("SELECT DISTINCT date FROM submissions WHERE guild_id=?", (guild_id,)).fetchall()
        return [r["date"] for r in rows]

    def close(self) -> None:
        self.conn.close()

    # --- puzzles -------------------------------------------------------
    def get_puzzle(self, date: str) -> dict | None:
        row = self.conn.execute("SELECT data FROM puzzles WHERE date=?", (date,)).fetchone()
        return json.loads(row["data"]) if row else None

    def save_puzzle(self, date: str, puzzle: dict, source: str) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO puzzles (date, data, source) VALUES (?, ?, ?)",
            (date, json.dumps(puzzle), source),
        )
        self.conn.commit()

    # --- guild settings -----------------------------------------------
    def set_guild(self, guild_id: int, channel_id: int, admin_role_id: int | None, ping_role_id: int | None = None) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO guild_settings (guild_id, channel_id, admin_role_id, ping_role_id) VALUES (?, ?, ?, ?)",
            (guild_id, channel_id, admin_role_id, ping_role_id),
        )
        self.conn.commit()

    def get_guild(self, guild_id: int) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM guild_settings WHERE guild_id=?", (guild_id,)).fetchone()

    def all_guilds(self) -> list[sqlite3.Row]:
        return self.conn.execute("SELECT * FROM guild_settings").fetchall()

    # --- /dd check ------------------------------------------------------
    def save_doomfish(self, guild_id: int, user_id: int, date: str | None, spec: dict, pile: list | None, best: list | None) -> None:
        self.conn.execute("INSERT INTO doomfish_checks (guild_id, user_id, at, date, spec, pile, best) VALUES (?, ?, ?, ?, ?, ?, ?)",
                          (guild_id, user_id, int(datetime.now(timezone.utc).timestamp()), date, json.dumps(spec),
                           json.dumps(pile) if pile else None, json.dumps(best) if best else None))
        self.conn.commit()

    def doomfish_checks(self, guild_id: int, user_id: int | None = None, limit: int = 15) -> list[sqlite3.Row]:
        """The latest checks, with the ones on a day's puzzle first."""
        return self.conn.execute("SELECT * FROM doomfish_checks WHERE guild_id=? AND (? IS NULL OR user_id=?) ORDER BY date IS NULL, id DESC LIMIT ?",
                                 (guild_id, user_id, user_id, limit)).fetchall()

    def piles_after(self, guild_id: int, date: str, user_id: int, at: int) -> list[sqlite3.Row]:
        """What someone sent for a day's puzzle from this moment on."""
        return self.conn.execute("SELECT * FROM submissions WHERE guild_id=? AND date=? AND author_id=? AND created_at>=? ORDER BY id",
                                 (guild_id, date, user_id, datetime.fromtimestamp(at, timezone.utc).isoformat())).fetchall()

    # --- daily posts ----------------------------------------------------
    def get_post(self, guild_id: int, date: str) -> sqlite3.Row | None:
        return self.conn.execute(
            "SELECT * FROM daily_posts WHERE guild_id=? AND date=?", (guild_id, date)
        ).fetchone()

    def save_post(self, guild_id: int, date: str, message_id: int, thread_id: int) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO daily_posts (guild_id, date, message_id, thread_id) VALUES (?, ?, ?, ?)",
            (guild_id, date, message_id, thread_id),
        )
        self.conn.commit()

    def latest_post(self, guild_id: int) -> sqlite3.Row | None:
        return self.conn.execute(
            "SELECT * FROM daily_posts WHERE guild_id=? ORDER BY date DESC LIMIT 1", (guild_id,)
        ).fetchone()

    # --- submissions ----------------------------------------------------
    def add_submission(self, guild_id: int, date: str, author_id: int, pile: list[str], line: str) -> int:
        cur = self.conn.execute(
            "INSERT INTO submissions (guild_id, date, author_id, pile, line, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (guild_id, date, author_id, json.dumps(pile), line, now_iso()),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def set_submission_message(self, sid: int, channel_id: int, message_id: int) -> None:
        self.conn.execute(
            "UPDATE submissions SET channel_id=?, message_id=? WHERE id=?", (channel_id, message_id, sid)
        )
        self.conn.commit()

    def get_submission(self, sid: int) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM submissions WHERE id=?", (sid,)).fetchone()

    def day_submissions(self, guild_id: int, date: str) -> list[sqlite3.Row]:
        return self.conn.execute(
            "SELECT * FROM submissions WHERE guild_id=? AND date=? ORDER BY id", (guild_id, date)
        ).fetchall()

    def count_user_submissions(self, guild_id: int, date: str, author_id: int) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) AS n FROM submissions WHERE guild_id=? AND date=? AND author_id=?",
            (guild_id, date, author_id),
        ).fetchone()
        return int(row["n"])

    def pending_submissions(self, guild_id: int) -> list[sqlite3.Row]:
        """Piles that need a moderator: the rules check couldn't decide them, or someone appealed."""
        return self.conn.execute(
            "SELECT * FROM submissions WHERE guild_id=? AND (status='pending' OR id IN "
            "(SELECT submission_id FROM appeals WHERE resolved_at IS NULL)) ORDER BY id", (guild_id,)
        ).fetchall()

    def set_status(self, sid: int, status: str, decided_by: str | None) -> None:
        decided_at = now_iso() if status != "pending" else None
        self.conn.execute(
            "UPDATE submissions SET status=?, decided_by=?, decided_at=? WHERE id=?",
            (status, decided_by, decided_at, sid),
        )
        self.conn.commit()

    # --- votes ----------------------------------------------------------
    def set_vote(self, sid: int, user_id: int, value: int) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO votes (submission_id, user_id, value) VALUES (?, ?, ?)",
            (sid, user_id, value),
        )
        self.conn.commit()

    def get_votes(self, sid: int) -> dict[int, int]:
        rows = self.conn.execute("SELECT user_id, value FROM votes WHERE submission_id=?", (sid,)).fetchall()
        return {int(r["user_id"]): int(r["value"]) for r in rows}

    # --- points ---------------------------------------------------------
    def replace_day_points(self, guild_id: int, date: str, awards: list[tuple[int, int, int, str]]) -> None:
        """Swap all points from one puzzle day for a fresh set: (user, submission, amount, reason)."""
        with self.conn:
            self.conn.execute("DELETE FROM points WHERE guild_id=? AND date=?", (guild_id, date))
            stamp = now_iso()
            self.conn.executemany(
                "INSERT INTO points (guild_id, user_id, submission_id, date, amount, reason, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                [(guild_id, u, s, date, a, r, stamp) for (u, s, a, r) in awards],
            )

    def leaderboard(self, guild_id: int, since_date: str | None = None, limit: int = 10) -> list[tuple[int, int]]:
        """Top users by points. `since_date` filters by puzzle day (YYYY-MM-DD, inclusive)."""
        sql = "SELECT user_id, SUM(amount) AS total FROM points WHERE guild_id=?"
        args: list = [guild_id]
        if since_date:
            sql += " AND date >= ?"
            args.append(since_date)
        sql += " GROUP BY user_id HAVING total > 0 ORDER BY total DESC, MIN(submission_id) ASC LIMIT ?"
        args.append(limit)
        return [(int(r["user_id"]), int(r["total"])) for r in self.conn.execute(sql, args).fetchall()]

    def user_points(self, guild_id: int, user_id: int, since_date: str | None = None) -> int:
        sql = "SELECT COALESCE(SUM(amount), 0) AS total FROM points WHERE guild_id=? AND user_id=?"
        args: list = [guild_id, user_id]
        if since_date:
            sql += " AND date >= ?"
            args.append(since_date)
        return int(self.conn.execute(sql, args).fetchone()["total"])

    def leaderboard_between(self, guild_id: int, start: str, end: str, limit: int = 3) -> list[tuple[int, int]]:
        """Top users for puzzle days in [start, end)."""
        rows = self.conn.execute(
            "SELECT user_id, SUM(amount) AS total FROM points WHERE guild_id=? AND date >= ? AND date < ? "
            "GROUP BY user_id HAVING total > 0 ORDER BY total DESC, MIN(submission_id) ASC LIMIT ?",
            (guild_id, start, end, limit),
        ).fetchall()
        return [(int(r["user_id"]), int(r["total"])) for r in rows]

    # --- Claude checks --------------------------------------------------
    def add_appeal(self, sid: int, user_id: int, reason: str) -> bool:
        """Record an appeal. False if this person already has an open appeal on the pile."""
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO appeals (submission_id, user_id, reason, created_at) VALUES (?, ?, ?, ?)",
            (sid, user_id, reason, now_iso()),
        )
        if cur.rowcount == 0:
            row = self.conn.execute("SELECT resolved_at FROM appeals WHERE submission_id = ? AND user_id = ?", (sid, user_id)).fetchone()
            if row and row["resolved_at"] is None:
                return False
            self.conn.execute(
                "UPDATE appeals SET reason = ?, created_at = ?, resolved_at = NULL WHERE submission_id = ? AND user_id = ?",
                (reason, now_iso(), sid, user_id),
            )
        self.conn.commit()
        return True

    def open_appeals(self, sid: int) -> list[sqlite3.Row]:
        return self.conn.execute(
            "SELECT * FROM appeals WHERE submission_id = ? AND resolved_at IS NULL ORDER BY created_at", (sid,)
        ).fetchall()

    def resolve_appeals(self, sid: int) -> None:
        self.conn.execute("UPDATE appeals SET resolved_at = ? WHERE submission_id = ? AND resolved_at IS NULL", (now_iso(), sid))
        self.conn.commit()

    # --- the weekly puzzle queue (server only: never in the repo or on the site) ----
    def queue_puzzle(self, puzzle: dict, answer: dict, batch_id: str | None) -> None:
        self.conn.execute(
            "INSERT INTO puzzle_queue (data, answer, batch_id, created_at) VALUES (?, ?, ?, ?)",
            (json.dumps(puzzle), json.dumps(answer), batch_id, now_iso()),
        )
        self.conn.commit()

    def take_queued(self, date: str) -> dict | None:
        """The oldest waiting puzzle, marked as used on `date`, or None if the queue is empty."""
        row = self.conn.execute("SELECT id, data FROM puzzle_queue WHERE used_on IS NULL ORDER BY id LIMIT 1").fetchone()
        if row is None:
            return None
        self.conn.execute("UPDATE puzzle_queue SET used_on = ? WHERE id = ?", (date, row["id"]))
        self.conn.commit()
        return json.loads(row["data"])

    def queued(self) -> list[sqlite3.Row]:
        return self.conn.execute("SELECT * FROM puzzle_queue WHERE used_on IS NULL ORDER BY id").fetchall()

    def set_queued_answer(self, row_id: int, answer: dict) -> None:
        self.conn.execute("UPDATE puzzle_queue SET answer = ? WHERE id = ?", (json.dumps(answer), row_id))
        self.conn.commit()

    def add_batch(self, batch_id: str, requested: int) -> None:
        self.conn.execute("INSERT INTO puzzle_batches (batch_id, created_at, requested, status) VALUES (?, ?, ?, 'running')",
                          (batch_id, now_iso(), requested))
        self.conn.commit()

    def running_batch(self) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM puzzle_batches WHERE status = 'running' ORDER BY created_at LIMIT 1").fetchone()

    def finish_batch(self, batch_id: str, status: str, kept: int) -> None:
        self.conn.execute("UPDATE puzzle_batches SET status = ?, kept = ? WHERE batch_id = ?", (status, kept, batch_id))
        self.conn.commit()

    def last_batch(self) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM puzzle_batches ORDER BY created_at DESC LIMIT 1").fetchone()

    def get_check(self, sid: int) -> dict | None:
        row = self.conn.execute("SELECT result FROM checks WHERE submission_id=?", (sid,)).fetchone()
        return json.loads(row["result"]) if row else None

    def save_check(self, sid: int, date: str, result: dict) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO checks (submission_id, date, result, created_at) VALUES (?, ?, ?, ?)",
            (sid, date, json.dumps(result), now_iso()),
        )
        self.conn.commit()

    def checks_on(self, date: str) -> int:
        row = self.conn.execute("SELECT COUNT(*) AS n FROM checks WHERE date=?", (date,)).fetchone()
        return int(row["n"])
