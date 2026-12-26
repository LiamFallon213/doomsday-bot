"""A pretend server for testing the game without Discord.

Both test front ends use this one class: the terminal simulator (sim.py) and
the browser page (docs/index.html, which runs this same Python in the page).
Every rule lives in the same modules the Discord bot uses: puzzles.py for
boards, service.py and scoring.py for piles, votes, admin rulings and points.
This file only adds pretend players, a movable clock and a saved state.
"""

from __future__ import annotations

import json
import random
import zlib
from dataclasses import replace
from datetime import date as Date, datetime, time, timedelta
from typing import Callable

from . import engine, fast, metagame, practice, puzzles, scoring
from .config import SHOWN_FORMATS, Config
from .db import Database
from .service import ADMIN_ONLY, Game, GameError, result_text

GUILD = 1  # the pretend server

# Sandbox setting name -> Config field. Same knobs as the bot's .env file.
SETTINGS = {
    "points_accepted": "Points if a moderator accepts a pile the check can't score",
    "points_first_bonus": "Bonus for first accepted",
    "max_submissions_per_day": "Piles per person per day",
}

BoardMaker = Callable[[str, str], "dict | None"]


def user_id(name: str) -> int:
    """Stable pretend Discord id for a player name."""
    return zlib.crc32(name.strip().lower().encode()) + 1


class SandboxGame(Game):
    """The bot's game, except that the day's board can change here (New board, test puzzles). Each pile stays with the
    board it was built for."""

    def __init__(self, db: Database, cfg: Config, boards: dict):
        super().__init__(db, cfg)
        self.boards = boards  # {"all": [board, ...], "of": {pile number: which one}}

    def board_for(self, sub) -> dict | None:
        at = self.boards["of"].get(str(sub["id"]))
        return self.boards["all"][at] if at is not None else super().board_for(sub)

    def keep_board(self, sid: int, board: dict) -> None:
        if board not in self.boards["all"]:
            self.boards["all"].append(board)
        self.boards["of"][str(sid)] = self.boards["all"].index(board)

    def on_this_board(self, guild_id: int, date: str) -> list:
        now = self.db.get_puzzle(date)
        return [s for s in self.db.day_submissions(guild_id, date) if self.board_for(s) == now]

    def sent(self, guild_id: int, date: str, author_id: int) -> int:
        return sum(int(s["author_id"]) == author_id for s in self.on_this_board(guild_id, date))

    def judge(self, sid: int) -> str:
        if str(sid) not in self.boards["of"]:  # just sent: this is the board it's for
            sub = self.db.get_submission(sid)
            self.keep_board(sid, self.db.get_puzzle(sub["date"]))
        return super().judge(sid)


class Sandbox:
    def __init__(self, db: Database, cfg: Config | None = None, start: Date | None = None):
        self.db = db
        self.db.conn.execute("CREATE TABLE IF NOT EXISTS sandbox_state (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        base = cfg or Config()
        row = self.db.conn.execute("SELECT value FROM sandbox_state WHERE key='state'").fetchone()
        if row:
            self.s = json.loads(row["value"])
        else:
            self.s = {
                "day": (start or datetime.now(base.tz).date()).isoformat(),
                "format": base.format,
                "me": "liam",
                "players": ["liam"],
                "admins": ["liam"],
                "salts": {},
                "log": [],
                "settings": {k: getattr(base, k) for k in SETTINGS},
            }
        self.base = base
        self.s.setdefault("boards", {"all": [], "of": {}})
        self._rebuild()
        for day in self.db.puzzle_days(GUILD):  # piles from before each one kept its board
            for sub in self.db.day_submissions(GUILD, day):
                if str(sub["id"]) not in self.s["boards"]["of"]:
                    self.game.keep_board(int(sub["id"]), self.db.get_puzzle(day))
        self._drop_stale_better()
        if self.s.get("points") != engine.SCORING:  # the scoring has changed since this table was saved: recount it
            if self.s["settings"].get("points_accepted") == 1:  # the old default, from when scores were out of 10
                self.s["settings"]["points_accepted"] = self.base.points_accepted
                self._rebuild()
            for day in self.db.puzzle_days(GUILD):
                self.game.recount_day(GUILD, day)
            self.s["points"] = engine.SCORING

    def _drop_stale_better(self) -> None:
        """Forget saved better-pile hints that today's rules check scores differently (it may have been fixed since)."""
        kept = {}
        for sid, found in self.s.get("better", {}).items():
            sub = self.db.get_submission(int(sid)) if found else None
            board = self.game.board_for(sub) if sub else None
            if board and engine.check(board, found["pile"]).get("score") == found["score"]:
                kept[sid] = found
        self.s["better"] = kept

    def catch_up(self, today: str) -> None:
        """When a saved table is opened again: move on to today's board. If today's is already up but was dealt before the puzzles
        last changed, and you haven't sent a pile for it, deal it again."""
        board = self.db.get_puzzle(today)
        self.s["salts"] = {}
        if self.day != today or board is None:
            self.s["day"] = today
        elif board.get("random") or board.get("practice"):
            return
        if board is None or (board != puzzles.deal(today, self.cfg.format) and not self.game.on_this_board(GUILD, today)):
            self.daily()

    # --- plumbing ---------------------------------------------------------
    def _rebuild(self) -> None:
        self.cfg = replace(self.base, format=self.s["format"], **self.s["settings"])
        self.game = SandboxGame(self.db, self.cfg, self.s["boards"])

    def save(self) -> None:
        self.db.conn.execute(
            "INSERT OR REPLACE INTO sandbox_state (key, value) VALUES ('state', ?)", (json.dumps(self.s),)
        )
        self.db.conn.commit()

    def export(self) -> str:
        self.save()
        return self.db.dump()

    def _log(self, line: str) -> None:
        self.s["log"] = (self.s["log"] + [line])[-50:]

    @property
    def day(self) -> str:
        return self.s["day"]

    @property
    def me(self) -> str:
        return self.s["me"]

    def name_of(self, uid: int) -> str:
        for name in self.s["players"]:
            if user_id(name) == uid:
                return name
        return f"user {uid}"

    def is_admin(self, name: str | None = None) -> bool:
        return (name or self.me) in self.s["admins"]

    def _noon(self) -> datetime:
        return datetime.combine(Date.fromisoformat(self.day), time(12, 0), tzinfo=self.cfg.tz)

    # --- players ----------------------------------------------------------
    def play_as(self, name: str) -> str:
        name = name.strip().lower()[:24]
        if not name:
            raise GameError("Give the player a name.")
        if name not in self.s["players"]:
            self.s["players"].append(name)
        self.s["me"] = name
        return f"Playing as {name}."

    def toggle_admin(self, name: str) -> str:
        name = name.strip().lower()
        if name not in self.s["players"]:
            raise GameError(f"There's no player called {name}.")
        if name in self.s["admins"]:
            if len(self.s["admins"]) == 1:
                raise GameError("Keep at least one admin.")
            self.s["admins"].remove(name)
            return f"{name} is no longer an admin."
        self.s["admins"].append(name)
        return f"{name} is now an admin."

    # --- the daily board ----------------------------------------------------
    def board(self) -> dict | None:
        return self.db.get_puzzle(self.day)

    def post(self, maker: BoardMaker | None = None) -> str:
        """Post the day's board, as the bot does each morning."""
        board = self.db.get_puzzle(self.day)
        if board is None:
            board = maker(self.day, self.cfg.format) if maker else None
            source = "claude" if board else "generator"
            if board is None:
                board = puzzles.deal(self.day, self.cfg.format, self.s["salts"].get(self.day, 0))
            self.db.save_puzzle(self.day, board, source)
        if self.db.get_post(GUILD, self.day) is None:
            fake = int(self.day.replace("-", ""))
            self.db.save_post(GUILD, self.day, fake, fake)
            self._log(f"{self.day}: posted the puzzle and opened the thread \"Piles for {self.day}\".")
        return f"Board for {self.day} is up."

    def reroll(self) -> str:
        """A different board for the same day (sandbox only)."""
        self.s["salts"][self.day] = self.s["salts"].get(self.day, 0) + 1
        board = puzzles.deal(self.day, self.cfg.format, self.s["salts"][self.day])
        self.db.save_puzzle(self.day, board, "generator")
        return "New board for this day."

    def daily(self) -> str:
        """Back to the day's normal board after a test puzzle."""
        board = puzzles.deal(self.day, self.cfg.format, self.s["salts"].get(self.day, 0))
        self.db.save_puzzle(self.day, board, "generator")
        self.post()
        return "Back to today's board."

    def practice(self, n: int) -> str:
        """Swap today's board for test puzzle n. Daily boards are never test puzzles; New board goes back."""
        try:
            board = practice.get(int(n))[0]
        except ValueError as e:
            raise GameError(str(e)) from None
        if self.s["format"] != "Timeless":
            self.s["format"] = "Timeless"
            self._rebuild()
        self.db.save_puzzle(self.day, board, "practice")
        self.post()  # opens the day's thread if it isn't open yet
        self._log(f"{self.day}: switched to {board['title']}.")
        return f"Loaded {board['title']}."

    def random(self, n: int | None = None) -> str:
        """A random board to practise on. The day's own board comes back with daily(). n: which one, if the page has already
        checked it with the compiled search. Without it, this deals the first one that can be won."""
        while n is None:
            n = random.randrange(10 ** 9)
            n = n if engine.winnable(puzzles.random_board(n)) else None
        self.db.save_puzzle(self.day, puzzles.random_board(int(n)), "practice")
        self.post()
        return "Here's a new one."

    def set_format(self, fmt: str) -> str:
        fmt = fmt.strip().title()
        if fmt not in SHOWN_FORMATS:
            raise GameError(f"Format must be one of {', '.join(SHOWN_FORMATS)}.")
        self.s["format"] = fmt
        self._rebuild()
        self.db.save_puzzle(self.day, puzzles.deal(self.day, fmt, self.s["salts"].get(self.day, 0)), "generator")
        return f"Boards are now {fmt}."

    def next_day(self, n: int = 1) -> str:
        self.s["day"] = (Date.fromisoformat(self.day) + timedelta(days=max(1, n))).isoformat()
        self.post()
        return f"It's now {self.day}."

    def recap(self) -> list[tuple[str, int]]:
        """Last week's top three, shown on Mondays like the bot's daily post."""
        if Date.fromisoformat(self.day).weekday() != 0:
            return []
        start, end = self.game.last_week_range(self._noon())
        return [(self.name_of(u), p) for u, p in self.db.leaderboard_between(GUILD, start, end)]

    # --- piles, votes, rulings (all rules come from Game) -----------------------
    def submit(self, cards: list[str] | str, line: str = "") -> str:
        text = cards if isinstance(cards, str) else "\n".join(cards)
        sid, _ = self.game.submit(GUILD, self.day, user_id(self.me), text, line)
        sub = self.db.get_submission(sid)
        self._log(f"New pile from {self.me} (pile #{sid}).")
        if sub["status"] == scoring.PENDING:
            self._log(f"Pile #{sid}: the rules check can't tell, so the moderators were pinged.")
            return f"Pile #{sid}: the rules check can't tell, so it's waiting for a moderator."
        self._announce(sid)
        verdict = "accepted" if sub["status"] == scoring.ACCEPTED else "rejected"
        return f"Pile #{sid}: the rules check {verdict} it. If you think it got it wrong, tap Appeal."

    def appeal(self, sid: int, reason: str = "") -> str:
        self.game.appeal(int(sid), user_id(self.me), reason)
        self._log(f"Appeal on pile #{sid} from {self.me}: the moderators were pinged.")
        return f"Appeal sent. A moderator will look at pile #{sid}."

    def better(self, sid: int, seconds: float = 4.0, ids: list[int] | None = None) -> str:
        """After a submit: look for a higher-scoring pile and keep it with the pile. ids: the best the page's compiled search found."""
        found = self.game.better_line(int(sid), seconds, None if ids is None else fast.names(ids))
        self.s.setdefault("better", {})[str(int(sid))] = found
        return f"The check found a pile that scores {found['score']['total']}/{found['score']['max']}." if found else ""

    def rule(self, sid: int, verdict: str) -> str:
        if not self.is_admin():
            raise GameError(ADMIN_ONLY)
        self.game.admin_rule(int(sid), verdict, GUILD)
        self._announce(int(sid))
        return f"Pile #{sid} is now {verdict}."

    def _announce(self, sid: int) -> None:
        sub = self.db.get_submission(sid)
        self._log(result_text(sub, self.name_of(int(sub["author_id"]))))

    def set_setting(self, key: str, value: int) -> str:
        if key not in SETTINGS:
            raise GameError(f"Unknown setting {key}.")
        self.s["settings"][key] = max(0, min(engine.MAX_SCORE, int(value)))
        self._rebuild()
        for day in self.db.puzzle_days(GUILD):  # points recount with the new values
            self.game.rescore_day(GUILD, day)
        return f"{SETTINGS[key]} is now {self.s['settings'][key]}."

    # --- reading ------------------------------------------------------------
    def piles(self, day: str | None = None) -> list[dict]:
        """The day's piles, for the board that's up."""
        out = []
        for sub in self.game.on_this_board(GUILD, day or self.day):
            sid = int(sub["id"])
            out.append({
                "id": sid,
                "author": self.name_of(int(sub["author_id"])),
                "pile": Game.pile_of(sub),
                "line": sub["line"],
                "status": sub["status"],
                "decided_by": sub["decided_by"],
                "appeals": [{"by": self.name_of(int(a["user_id"])), "reason": a["reason"]} for a in self.db.open_appeals(sid)],
                "rules": self.game.rules_check(sid),
                "better": self.s.get("better", {}).get(str(sid)),
            })
        return out

    def pending(self) -> list[dict]:
        rows = self.db.pending_submissions(GUILD)
        return [{"id": int(r["id"]), "date": r["date"], "author": self.name_of(int(r["author_id"]))} for r in rows]

    def leaderboard(self, period: str = "week") -> list[tuple[str, int]]:
        return [(self.name_of(u), p) for u, p in self.game.leaderboard(GUILD, period, self._noon())]

    def state(self) -> dict:
        """Everything a front end needs to draw the screen."""
        d = Date.fromisoformat(self.day)
        return {
            "day": self.day,
            "weekday": d.strftime("%A, %b %d").replace(" 0", " "),
            "me": self.me,
            "is_admin": self.is_admin(),
            "players": [{"name": p, "admin": self.is_admin(p)} for p in self.s["players"]],
            "board": self.board(),
            "opponent_credit": metagame.credit_info((self.board() or {}).get("opponent_deck")),
            "rules_reminder": puzzles.RULES_REMINDER,
            "deck_cards": sorted(engine.deck_counts((self.board() or {}).get("postboard", True)))
            if self.s["format"] == "Timeless" else [],
            "threats": engine.threats_text(self.board() or {}),
            "practice_list": practice.listing(),
            "deck_left": [[c, n] for c, n in engine.pile_choices(self.board() or {})]
            if self.s["format"] == "Timeless" else [],
            "core_cards": list(engine.CORE_CARDS),
            "piles": self.piles(),
            "week": self.leaderboard("week"),
            "all": self.leaderboard("all"),
            "recap": self.recap(),
            "log": self.s["log"][-8:],
            "format": self.s["format"],
            "formats": list(SHOWN_FORMATS),
            "settings": [{"key": k, "label": v, "value": self.s["settings"][k]} for k, v in SETTINGS.items()],
        }

    # --- one entry point for the browser page -------------------------------------
    def handle(self, action: str, args_json: str = "{}") -> str:
        """Run one action and return JSON: {"ok", "message" or "error", "state"}."""
        args = json.loads(args_json or "{}")
        actions = {
            "state": lambda: "",
            "play_as": lambda: self.play_as(args["name"]),
            "toggle_admin": lambda: self.toggle_admin(args["name"]),
            "submit": lambda: self.submit(args["cards"], args.get("line", "")),
            "better": lambda: self.better(args["id"], ids=args.get("ids")),
            "appeal": lambda: self.appeal(args["id"], args.get("reason", "")),
            "rule": lambda: self.rule(args["id"], args["verdict"]),
            "next_day": lambda: self.next_day(int(args.get("n", 1))),
            "reroll": self.reroll,
            "practice": lambda: self.practice(args["n"]),
            "daily": self.daily,
            "random": lambda: self.random(args.get("n")),
            "set_format": lambda: self.set_format(args["format"]),
            "set_setting": lambda: self.set_setting(args["key"], args["value"]),
        }
        try:
            message = actions[action]()
            ok, key = True, "message"
        except GameError as e:
            message, ok, key = str(e), False, "error"
        self.save()
        return json.dumps({"ok": ok, key: message, "state": self.state()})


def credits() -> dict:
    """The metagame snapshot and every deck's credit, for the page's Bot help tab."""
    return {
        "source": metagame.SOURCE,
        "source_name": metagame.SOURCE_NAME,
        "snapshot_date": metagame.SNAPSHOT_DATE,
        "read_on": metagame.READ_ON,
        "weights": metagame.TIER_WEIGHTS,
        "decks": [metagame.credit_info(d["name"]) for d in metagame.DECKS],
    }


def sample(cfg: Config | None = None, start: Date | None = None) -> Sandbox:
    """A fresh sandbox with a few pretend players and one pile, so there's something to try."""
    sb = Sandbox(Database(":memory:"), cfg, start)
    for name in ("sam", "alex", "jo"):
        sb.play_as(name)
    sb.post()
    sb.play_as("sam")
    sb.submit(["Brainstorm", "Thassa's Oracle", "Polluted Delta", "Dark Ritual", "Daze"],
              "Draw Brainstorm, cast it, keep Oracle, crack the Delta to thin the library, cast Oracle.")
    sb.play_as("liam")
    sb.save()
    return sb
