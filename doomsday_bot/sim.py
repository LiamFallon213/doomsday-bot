"""Play the bot in a terminal, no Discord needed.

Run with:  python -m doomsday_bot.sim
You act as any number of pretend players: post the daily board, send piles,
vote, rule as admin and check the leaderboard. It uses the same game logic
and SQLite storage as the real bot (in its own file, sim.db by default).
Claude is used only if ANTHROPIC_API_KEY is set.
"""

from __future__ import annotations

import argparse
import asyncio
import cmd
import shlex
import sys
import zlib
from datetime import date as Date, datetime, time, timedelta

from dotenv import load_dotenv

from . import puzzles, scoring
from .config import Config
from .db import Database
from .service import Game, GameError

GUILD = 1  # the pretend server


def user_id(name: str) -> int:
    """Stable fake Discord id for a player name, so reruns line up with sim.db."""
    return zlib.crc32(name.strip().lower().encode()) + 1


class Simulator(cmd.Cmd):
    intro = (
        "Doomsday Daily simulator. Type 'help' for commands, 'quickstart' for a walkthrough.\n"
        "You're playing as 'liam' (an admin). Switch with: as <name>"
    )

    def __init__(self, cfg: Config, db_path: str, start: Date | None = None, stdin=None, stdout=None):
        super().__init__(stdin=stdin, stdout=stdout)
        if stdin is not None:
            self.use_rawinput = False
        self.cfg = cfg
        self.db = Database(db_path)
        self.game = Game(self.db, cfg)
        self.day = start or datetime.now(cfg.tz).date()
        self.names: dict[int, str] = {}
        self.admins = {user_id("liam")}
        self.claude = None
        if cfg.claude_enabled:
            from .claude_client import ClaudeHelper

            self.claude = ClaudeHelper(cfg.anthropic_api_key, cfg.claude_model, cfg.claude_effort)
        self._switch("liam")

    # --- helpers ---------------------------------------------------------
    def say(self, text: str = "") -> None:
        self.stdout.write(text + "\n")

    def _switch(self, name: str) -> None:
        self.me = name.strip().lower()
        self.my_id = user_id(self.me)
        self.names[self.my_id] = self.me
        admin = " (admin)" if self.my_id in self.admins else ""
        self.prompt = f"[{self.day} · {self.me}{admin}] > "

    def _name(self, uid: int) -> str:
        return self.names.get(uid, f"user {uid}")

    @property
    def date(self) -> str:
        return self.day.isoformat()

    def _noon(self) -> datetime:
        return datetime.combine(self.day, time(12, 0), tzinfo=self.cfg.tz)

    def _show_board(self, board: dict) -> None:
        self.say(f"\n=== {board['title']} ===")
        self.say(puzzles.describe(board))
        self.say()

    def emptyline(self) -> bool:
        return False

    def default(self, line: str) -> None:
        self.say(f"Unknown command: {line.split()[0]}. Type 'help'.")

    # --- commands ----------------------------------------------------------
    def do_quickstart(self, arg: str) -> None:
        """Show a short example session."""
        self.say(
            "Try this:\n"
            "  post                      make today's board\n"
            "  as sam                    play as sam\n"
            "  submit Brainstorm | Thassa's Oracle | Island | Swamp | Dark Ritual :: Draw, Brainstorm, Oracle\n"
            "  as alex\n"
            "  vote 1 yes\n"
            "  as jo\n"
            "  vote 1 yes                (2 more yes votes needed by default; 3 total)\n"
            "  as kim\n"
            "  vote 1 yes                -> accepted, sam gets points\n"
            "  leaderboard\n"
            "  as liam\n"
            "  admin 1 reject            admin override, points move\n"
            "  nextday                   jump to tomorrow\n"
        )

    def do_post(self, arg: str) -> None:
        """post: make (or show) the board for the current day and open it for piles."""
        board = self.db.get_puzzle(self.date)
        source = "saved"
        if board is None:
            if self.claude and self.cfg.claude_generate_puzzles:
                self.say("Asking Claude for today's board...")
                board = asyncio.run(self.claude.generate_puzzle(self.date, self.cfg.format))
                source = "claude"
            if board is None:
                board, source = puzzles.generate(self.date, self.cfg.format), "generator"
            self.db.save_puzzle(self.date, board, source)
        if self.db.get_post(GUILD, self.date) is None:
            fake_ids = int(self.day.strftime("%Y%m%d"))
            self.db.save_post(GUILD, self.date, fake_ids, fake_ids)
            if self.day.weekday() == 0:
                start, end = self.game.last_week_range(self._noon())
                top = self.db.leaderboard_between(GUILD, start, end)
                if top:
                    self.say("Last week's race: " + ", ".join(f"{self._name(u)} {p}" for u, p in top))
        self.say(f"Board for {self.date} (from {source}):")
        self._show_board(board)

    def do_board(self, arg: str) -> None:
        """board: show the current day's board."""
        board = self.db.get_puzzle(self.date)
        if board is None:
            self.say("No board yet. Type 'post'.")
        else:
            self._show_board(board)

    def do_as(self, arg: str) -> None:
        """as <name>: play as another person (made up on the spot)."""
        if not arg.strip():
            self.say("Usage: as <name>")
            return
        self._switch(arg)

    def do_makeadmin(self, arg: str) -> None:
        """makeadmin <name>: let another pretend player use admin commands."""
        if not arg.strip():
            self.say("Usage: makeadmin <name>")
            return
        self.admins.add(user_id(arg))
        self.names[user_id(arg)] = arg.strip().lower()
        self.say(f"{arg.strip().lower()} is now an admin.")
        self._switch(self.me)

    def do_submit(self, arg: str) -> None:
        """submit card1 | card2 | card3 | card4 | card5 :: how it wins
        Send a pile as the current player. With no arguments, asks line by line."""
        if arg.strip():
            pile_part, _, line = arg.partition("::")
            cards = [c.strip() for c in pile_part.split("|")]
        else:
            cards = []
            self.say("Enter 5 cards, top of library first:")
            for i in range(1, 6):
                self.stdout.write(f"  {i}. ")
                self.stdout.flush()
                cards.append(self.stdin.readline().strip())
            self.stdout.write("How does it win? ")
            self.stdout.flush()
            line = self.stdin.readline().strip()
        try:
            sid, pile = self.game.submit(GUILD, self.date, self.my_id, "\n".join(cards), line)
        except GameError as e:
            self.say(f"Not sent: {e}")
            return
        self.say(f"Pile #{sid} from {self.me} is up for votes: {' > '.join(pile)}")

    def do_vote(self, arg: str) -> None:
        """vote <pile number> yes|no: vote as the current player."""
        try:
            sid_text, choice = shlex.split(arg)
            sid = int(sid_text)
            if choice.lower() not in ("yes", "no", "y", "n"):
                raise ValueError
        except ValueError:
            self.say("Usage: vote <pile number> yes|no")
            return
        try:
            result = self.game.vote(sid, self.my_id, 1 if choice.lower().startswith("y") else -1)
        except GameError as e:
            self.say(f"Vote not counted: {e}")
            return
        self.say(f"Pile #{sid}: yes {result.yes}, no {result.no} ({result.status})")
        if result.changed:
            sub = self.db.get_submission(sid)
            self.say(f"Pile #{sid} from {self._name(int(sub['author_id']))} was {result.status} by community vote.")

    def do_admin(self, arg: str) -> None:
        """admin <pile number> accept|reject|reopen: admin ruling (overrides votes)."""
        if self.my_id not in self.admins:
            self.say("Only admins can do that. Switch with 'as liam' or use 'makeadmin <name>'.")
            return
        verdicts = {"accept": scoring.ACCEPTED, "reject": scoring.REJECTED, "reopen": scoring.PENDING}
        try:
            sid_text, choice = shlex.split(arg)
            sid, verdict = int(sid_text), verdicts[choice.lower()]
        except (ValueError, KeyError):
            self.say("Usage: admin <pile number> accept|reject|reopen")
            return
        try:
            self.game.admin_rule(sid, verdict, GUILD)
        except GameError as e:
            self.say(f"Not changed: {e}")
            return
        self.say(f"Pile #{sid} is now {verdict} (admin ruling).")

    def do_piles(self, arg: str) -> None:
        """piles: list the current day's piles with votes and status."""
        rows = self.db.day_submissions(GUILD, self.date)
        if not rows:
            self.say("No piles today yet.")
            return
        for sub in rows:
            yes, no = self.game.counts(int(sub["id"]))
            how = f" by {sub['decided_by']}" if sub["decided_by"] else ""
            self.say(
                f"#{sub['id']} {self._name(int(sub['author_id']))}: {' > '.join(Game.pile_of(sub))}\n"
                f"    yes {yes}, no {no}, {sub['status']}{how}\n    line: {sub['line']}"
            )

    def do_pending(self, arg: str) -> None:
        """pending: every pile still waiting on a verdict, any day."""
        rows = self.db.pending_submissions(GUILD)
        if not rows:
            self.say("Nothing is waiting on a verdict.")
        for sub in rows:
            yes, no = self.game.counts(int(sub["id"]))
            self.say(f"#{sub['id']} ({sub['date']}) {self._name(int(sub['author_id']))}: yes {yes}, no {no}")

    def do_leaderboard(self, arg: str) -> None:
        """leaderboard [week|all]: points standings (default: this week)."""
        period = "all" if arg.strip().lower() == "all" else "week"
        rows = self.game.leaderboard(GUILD, period, self._noon())
        self.say("This week's race:" if period == "week" else "All-time leaderboard:")
        if not rows:
            self.say("  No points yet.")
        for i, (uid, pts) in enumerate(rows, 1):
            self.say(f"  {i}. {self._name(uid)} · {pts} pts")

    def do_check(self, arg: str) -> None:
        """check <pile number>: Claude's step-by-step walkthrough (needs ANTHROPIC_API_KEY)."""
        if not self.claude:
            self.say("Claude checks need ANTHROPIC_API_KEY in your .env.")
            return
        try:
            sid = int(arg.strip())
        except ValueError:
            self.say("Usage: check <pile number>")
            return
        sub = self.db.get_submission(sid)
        if sub is None:
            self.say("No such pile.")
            return
        result = self.db.get_check(sid)
        if result is None:
            if not self.game.check_allowed(sid, self.date):
                self.say("Today's Claude checks are used up.")
                return
            self.say("Asking Claude...")
            board = self.db.get_puzzle(sub["date"]) or puzzles.generate(sub["date"], self.cfg.format)
            result = asyncio.run(self.claude.check_pile(board, Game.pile_of(sub), sub["line"]))
            if result is None:
                self.say("Claude couldn't check it right now.")
                return
            self.db.save_check(sid, self.date, result)
        self.say(f"Claude says: {result['verdict']} (advisory only)")
        for i, step in enumerate(result["steps"], 1):
            self.say(f"  {i}. {step}")
        for c in result.get("concerns", []):
            self.say(f"  ! {c}")

    def do_nextday(self, arg: str) -> None:
        """nextday [n]: move the clock forward n days (default 1)."""
        n = int(arg) if arg.strip().isdigit() else 1
        self.day += timedelta(days=n)
        self._switch(self.me)
        self.say(f"It's now {self.date} ({self.day:%A}). Type 'post' for the new board.")

    def do_quit(self, arg: str) -> bool:
        """quit: leave the simulator (everything is saved in the sim database)."""
        self.db.close()
        return True

    do_exit = do_quit
    do_EOF = do_quit


def main(argv: list[str] | None = None) -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Play Doomsday Daily in the terminal.")
    parser.add_argument("--db", default="sim.db", help="database file (default: sim.db, separate from the bot's)")
    parser.add_argument("--date", help="start on this day, YYYY-MM-DD (default: today)")
    parser.add_argument("--no-claude", action="store_true", help="ignore ANTHROPIC_API_KEY even if set")
    args = parser.parse_args(argv)
    cfg = Config.from_env()
    if args.no_claude:
        cfg.anthropic_api_key = ""
    start = Date.fromisoformat(args.date) if args.date else None
    piped = not sys.stdin.isatty()
    sim = Simulator(cfg, args.db, start, stdin=sys.stdin if piped else None)
    if piped:
        sim.intro = None
    sim.cmdloop()


if __name__ == "__main__":
    main()
