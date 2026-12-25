"""Runs a scripted session through the terminal simulator."""

import io
import re
from datetime import date

from doomsday_bot.config import Config
from doomsday_bot.sim import Simulator


def run(script: str, tmp_path) -> str:
    out = io.StringIO()
    sim = Simulator(Config(), str(tmp_path / "sim.db"), date(2026, 12, 21), stdin=io.StringIO(script), stdout=out)
    sim.intro = None
    sim.cmdloop()
    return out.getvalue()


def test_full_round(tmp_path):
    script = "\n".join([
        "post",
        "practice 1",
        "as sam",
        "submit Narcomoeba | Daze | Consider | Ponder | Thassa's Oracle :: Scour, Consider, Oracle next turn",
        "as alex", "appeal 1 I think it misses a counter",
        "vote 1 yes",
        "leaderboard",
        "nextday 7", "post",
        "quit",
    ]) + "\n"
    out = run(script, tmp_path)
    assert "Pile #1 from sam was accepted by the rules check." in out
    assert "Appeal sent." in out and "Voting is gone" in out
    assert re.search(r"1\. sam · \d\d pts", out)  # points come from the rules check
    assert re.search(r"Last week's race: sam \d+", out)  # Monday recap


def test_admin_override_and_permissions(tmp_path):
    script = "\n".join([
        "post",
        "as sam", "submit Daze | Daze | Brainstorm | Dark Ritual | Force of Will :: line",
        "admin 1 accept",          # sam isn't an admin
        "as liam", "admin 1 accept",
        "leaderboard all",
        "admin 1 reject",
        "leaderboard all",
        "quit",
    ]) + "\n"
    out = run(script, tmp_path)
    assert "Only admins can do that." in out
    assert re.search(r"1\. sam · \d+ pts?", out)
    assert out.rstrip().endswith("No points yet.") or "No points yet." in out.split("admin ruling")[-1]


def test_timeless_piles_use_only_the_doomsday_list(tmp_path):
    out = run("post\nas sam\nsubmit Lotus Petal | B | C | D | E :: line\nquit\n", tmp_path)
    assert "Lotus Petal isn't in the Dimir Doomsday list" in out
