"""Play the bot in a terminal, no Discord needed.

Run with:  python -m doomsday_bot.sim
A thin text front end over sandbox.Sandbox, which the browser page uses too.
All game rules come from the same code the Discord bot runs.
Claude is used only if ANTHROPIC_API_KEY is set.
"""

from __future__ import annotations

import argparse
import asyncio
import cmd
import os
import shlex
import sys
from datetime import date as Date

from dotenv import load_dotenv

from . import engine, metagame, practice, puzzles, scoring
from .config import Config
from .db import Database
from .sandbox import SETTINGS, Sandbox
from .service import Game, GameError


class Simulator(cmd.Cmd):
    intro = (
        "Doomsday Daily simulator. Type 'help' for commands, 'quickstart' for a walkthrough.\n"
        "You're playing as 'liam' (an admin). Switch with: as <name>"
    )

    def __init__(self, cfg: Config, db_path: str, start: Date | None = None, stdin=None, stdout=None):
        super().__init__(stdin=stdin, stdout=stdout)
        if stdin is not None:
            self.use_rawinput = False
        self.db_path = db_path
        self.sb = Sandbox(Database(db_path), cfg, start)
        self.claude = None
        if cfg.claude_enabled:
            from .claude_client import ClaudeHelper

            self.claude = ClaudeHelper(cfg.anthropic_api_key, cfg.claude_model, cfg.claude_effort)
        self._prompt()

    # --- helpers ---------------------------------------------------------
    def say(self, text: str = "") -> None:
        self.stdout.write(text + "\n")

    def _prompt(self) -> None:
        admin = " (admin)" if self.sb.is_admin() else ""
        self.prompt = f"[{self.sb.day} · {self.sb.me}{admin}] > "

    def _run(self, fn, *args) -> bool:
        """Run a sandbox action, print its result or error, save. True on success."""
        try:
            message = fn(*args)
        except GameError as e:
            self.say(f"Not done: {e}")
            return False
        finally:
            self.sb.save()
            self._prompt()
        if message:
            self.say(message)
        self._new_log()
        return True

    def _new_log(self) -> None:
        log = self.sb.s["log"]
        start = getattr(self, "_seen", len(log))
        for line in log[start:]:
            self.say(f"  bot: {line}")
        self._seen = len(log)

    def _show_board(self) -> None:
        board = self.sb.board()
        if board is None:
            self.say("No board yet. Type 'post'.")
            return
        self.say(f"\n=== {board['title']} ===")
        self.say(puzzles.describe(board))
        info = metagame.credit_info(board.get("opponent_deck"))
        if info:
            by = f" by {info['author']}" if info["author"] else ""
            self.say(f"Opponent's list: {info['deck']}{by}, {info['list']} · {info['tier']} tier on "
                     f"{info['source_name']}'s Timeless tier list ({info['snapshot_date']}), {info['source']}")
        recap = self.sb.recap()
        if recap:
            self.say("Last week's race: " + ", ".join(f"{n} {p}" for n, p in recap))
        self.say()

    def _maker(self):
        if not (self.claude and self.sb.cfg.claude_generate_puzzles):
            return None
        return lambda day, fmt: asyncio.run(self.claude.generate_puzzle(day, fmt))

    def preloop(self) -> None:
        self._seen = len(self.sb.s["log"])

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
            "  vote 1 yes\n"
            "  as kim\n"
            "  vote 1 yes                -> accepted with 3 yes votes, sam gets points\n"
            "  leaderboard\n"
            "  as liam\n"
            "  admin 1 reject            admin override, points move\n"
            "  nextday                   jump to tomorrow\n"
        )

    def do_post(self, arg: str) -> None:
        """post: post the board for the current day and open it for piles."""
        if self._run(self.sb.post, self._maker()):
            self._show_board()

    def do_board(self, arg: str) -> None:
        """board: show the current day's board."""
        self._show_board()

    def do_reroll(self, arg: str) -> None:
        """reroll: a different board for the current day."""
        if self._run(self.sb.reroll):
            self._show_board()

    def do_practice(self, arg: str) -> None:
        """practice [N]: list the test puzzles, or swap today's board for test puzzle N ("practice off" goes back)."""
        arg = arg.strip().lower()
        if not arg:
            for t in practice.listing():
                self.say(f"  {t['n']}. {t['name']}: {t['tests']}")
            return
        if arg in ("off", "daily", "0"):
            if self._run(self.sb.daily):
                self._show_board()
            return
        if not arg.isdigit():
            self.say(f"Usage: practice [1-{len(practice.PUZZLES)} | off]")
            return
        if self._run(self.sb.practice, int(arg)):
            self._show_board()

    def do_format(self, arg: str) -> None:
        """format Timeless: change the format (only Timeless for now; redraws today's board)."""
        if self._run(self.sb.set_format, arg):
            self._show_board()

    def do_as(self, arg: str) -> None:
        """as <name>: play as another person (made up on the spot)."""
        self._run(self.sb.play_as, arg)

    def do_makeadmin(self, arg: str) -> None:
        """makeadmin <name>: give or take away admin for a pretend player."""
        self._run(self.sb.toggle_admin, arg)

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
            self.stdout.write("How does it win? (optional) ")
            self.stdout.flush()
            line = self.stdin.readline().strip()
        if self._run(self.sb.submit, cards, line):
            self.show_better(self.sb.piles()[-1]["id"])

    def show_better(self, sid: int) -> None:
        """If the rules check finds a higher-scoring pile, show it next to the player's."""
        self.sb.better(sid, 8.0)
        self.sb.save()
        found = next((p.get("better") for p in self.sb.piles() if p["id"] == sid), None)
        if found:
            self.say(f"The rules check found a pile that scores {found['score']['total']}/{found['score'].get('max', 10)} "
                     f"(yours: {found['yours']}/{found['score'].get('max', 10)}): {' > '.join(found['pile'])}")
            self.say(f"  Points: {engine.points_text(found)}")

    def do_appeal(self, arg: str) -> None:
        """appeal <pile number> [why]: flag that the rules check got a pile wrong (pings the moderators)."""
        sid_text, _, reason = arg.strip().partition(" ")
        if not sid_text.isdigit():
            self.say("Usage: appeal <pile number> [why]")
            return
        if self.sb.db.get_submission(int(sid_text)) is None:
            self.say("No such pile.")
            return
        self._run(self.sb.appeal, int(sid_text), reason)

    def do_vote(self, arg: str) -> None:
        """vote: replaced. The rules check decides piles now; use 'appeal' if it got one wrong."""
        self.say("Voting is gone: the rules check decides piles. If it got one wrong, use 'appeal <pile number> [why]'.")

    def do_admin(self, arg: str) -> None:
        """admin <pile number> accept|reject|reopen: moderator ruling (overrides the rules check; reopen re-runs it)."""
        verdicts = {"accept": scoring.ACCEPTED, "approve": scoring.ACCEPTED, "reject": scoring.REJECTED, "reopen": scoring.PENDING}
        try:
            sid_text, choice = shlex.split(arg)
            sid, verdict = int(sid_text), verdicts[choice.lower()]
        except (ValueError, KeyError):
            self.say("Usage: admin <pile number> accept|reject|reopen")
            return
        self._run(self.sb.rule, sid, verdict)

    def do_piles(self, arg: str) -> None:
        """piles: list the current day's piles with votes and status."""
        piles = self.sb.piles()
        if not piles:
            self.say("No piles today yet.")
        for p in piles:
            how = {"engine": " by the rules check", "admin": " by a moderator", "vote": " by vote"}.get(p["decided_by"], "")
            if p.get("appeals"):
                how += f", appealed by {', '.join(a['by'] for a in p['appeals'])}"
            self.say(f"#{p['id']} {p['author']}: {' > '.join(p['pile'])}\n"
                     f"    {p['status']}{how}" + (f"\n    line: {p['line']}" if p["line"] else ""))
            if p.get("rules"):
                self.say(f"    rules check: {engine.short(p['rules'])}  (type 'rules {p['id']}' for the steps)")

    def do_rules(self, arg: str) -> None:
        """rules <pile number>: the rules check's step-by-step look at a pile."""
        try:
            sid = int(arg.strip().lstrip("#"))
        except ValueError:
            self.say("Usage: rules <pile number>")
            return
        result = self.sb.game.rules_check(sid)
        if result is None:
            self.say("I can't find that pile.")
            return
        self.say(f"Rules check for pile #{sid} : {engine.short(result)}")
        if engine.points_text(result):
            self.say(f"  Points if accepted: {engine.points_text(result)}")
        for line in result["steps"] + [f"Note: {n}" for n in result["notes"]]:
            self.say("  " + line)

    def do_pending(self, arg: str) -> None:
        """pending: every pile still waiting on a verdict, any day."""
        rows = self.sb.pending()
        if not rows:
            self.say("Nothing is waiting on a verdict.")
        for r in rows:
            self.say(f"#{r['id']} ({r['date']}) {r['author']}: yes {r['yes']}, no {r['no']}")

    def do_leaderboard(self, arg: str) -> None:
        """leaderboard [week|all]: points standings (default: this week)."""
        period = "all" if arg.strip().lower() == "all" else "week"
        rows = self.sb.leaderboard(period)
        self.say("This week's race:" if period == "week" else "All-time leaderboard:")
        if not rows:
            self.say("  No points yet.")
        for i, (name, pts) in enumerate(rows, 1):
            self.say(f"  {i}. {name} · {pts} pts")

    def do_set(self, arg: str) -> None:
        """set <setting> <number>: change a rule. 'set' alone lists them."""
        parts = arg.split()
        if len(parts) != 2 or not parts[1].isdigit():
            for key, label in SETTINGS.items():
                self.say(f"  {key} = {self.sb.s['settings'][key]}   ({label})")
            return
        self._run(self.sb.set_setting, parts[0], int(parts[1]))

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
        db, game = self.sb.db, self.sb.game
        sub = db.get_submission(sid)
        if sub is None:
            self.say("No such pile.")
            return
        result = db.get_check(sid)
        if result is None:
            if not game.check_allowed(sid, self.sb.day):
                self.say("Today's Claude checks are used up.")
                return
            self.say("Asking Claude...")
            board = db.get_puzzle(sub["date"]) or puzzles.generate(sub["date"], self.sb.cfg.format)
            result = asyncio.run(self.claude.check_pile(board, Game.pile_of(sub), sub["line"]))
            if result is None:
                self.say("Claude couldn't check it right now.")
                return
            db.save_check(sid, self.sb.day, result)
        self.say(f"Claude says: {result['verdict']} (advisory only)")
        for i, step in enumerate(result["steps"], 1):
            self.say(f"  {i}. {step}")
        for c in result.get("concerns", []):
            self.say(f"  ! {c}")

    def do_nextday(self, arg: str) -> None:
        """nextday [n]: move the clock forward n days (default 1); the new board posts itself."""
        n = int(arg) if arg.strip().isdigit() else 1
        if self._run(self.sb.next_day, n):
            self._show_board()

    def do_quit(self, arg: str) -> bool:
        """quit: leave the simulator (everything is saved in the sim database)."""
        self.sb.save()
        self.sb.db.close()
        return True

    do_exit = do_quit
    do_EOF = do_quit


def main(argv: list[str] | None = None) -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Play Doomsday Daily in the terminal.")
    parser.add_argument("--db", default="sim.db", help="database file (default: sim.db, separate from the bot's)")
    parser.add_argument("--date", help="start on this day, YYYY-MM-DD (default: today; only for a new sim.db)")
    parser.add_argument("--no-claude", action="store_true", help="ignore ANTHROPIC_API_KEY even if set")
    args = parser.parse_args(argv)
    if args.no_claude:
        os.environ["ANTHROPIC_API_KEY"] = ""
    cfg = Config.from_env()
    start = Date.fromisoformat(args.date) if args.date else None
    piped = not sys.stdin.isatty()
    sim = Simulator(cfg, args.db, start, stdin=sys.stdin if piped else None)
    if piped:
        sim.intro = None
    sim.cmdloop()


if __name__ == "__main__":
    main()
