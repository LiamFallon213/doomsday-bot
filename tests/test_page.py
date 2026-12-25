"""Keeps the sandbox page (docs/index.html) in step with the bot."""

import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

from doomsday_bot import sandbox
from doomsday_bot.config import Config

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")


def test_page_runs_the_same_python_as_the_bot():
    """Every module the page embeds is byte-for-byte the package's file."""
    run = subprocess.run([sys.executable, str(ROOT / "tools" / "build_sandbox.py"), "--check"],
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    embedded = dict(re.findall(r'<script type="text/x-python" data-path="doomsday_bot/([a-z_]+\.py)">\n(.*?)</script>',
                               PAGE, re.S))
    assert {"service.py", "scoring.py", "puzzles.py", "metagame.py", "sandbox.py", "db.py"} <= set(embedded)
    for name, src in embedded.items():
        assert src == (ROOT / "doomsday_bot" / name).read_text(encoding="utf-8"), name


def test_bot_help_lists_every_command():
    from doomsday_bot.bot import DoomsdayCog
    names = {c.name for c in DoomsdayCog.dd.commands}
    for name in names:
        assert f"<code>/dd {name}</code>" in PAGE, name
    assert "<code>/pile</code>" in PAGE


def test_handle_round_trip():
    sb = sandbox.sample(Config(timezone="UTC"), date(2026, 12, 21))
    st = json.loads(sb.handle("state"))["state"]
    assert st["board"]["format"] == "Timeless"
    assert st["opponent_credit"]["source_name"] == "Metaconfluence"
    assert st["board"]["opponent_detail"]["in_play"]
    left = dict(st["deck_left"])  # the card grid's cards and copies left
    assert left and all(n > 0 for n in left.values()) and "Brainstorm" in left
    assert 'id="cardgrid"' in PAGE and "setupPicker" in PAGE
    # The rules check decides each pile when it's sent; anyone can appeal.
    assert json.loads(sb.handle("practice", json.dumps({"n": 1})))["ok"]
    assert json.loads(sb.handle("play_as", json.dumps({"name": "sam"})))["ok"]
    out = json.loads(sb.handle("submit", json.dumps({"cards": ["Narcomoeba", "Daze", "Consider", "Ponder", "Thassa's Oracle"], "line": "x"})))
    sid = max(p["id"] for p in out["state"]["piles"])
    pile = next(p for p in out["state"]["piles"] if p["id"] == sid)
    assert pile["status"] == "accepted" and pile["decided_by"] == "engine"
    assert ["sam", pile["rules"]["score"]["total"]] in out["state"]["week"]
    assert json.loads(sb.handle("play_as", json.dumps({"name": "jo"})))["ok"]
    out = json.loads(sb.handle("appeal", json.dumps({"id": sid, "reason": "misses Daze"})))
    assert out["ok"] and next(p for p in out["state"]["piles"] if p["id"] == sid)["appeals"] == [{"by": "jo", "reason": "misses Daze"}]
    assert not json.loads(sb.handle("appeal", json.dumps({"id": sid})))["ok"]  # once per person
    out = json.loads(sb.handle("rule", json.dumps({"id": sid, "verdict": "rejected"})))
    assert not out["ok"] and out["error"] == "Only admins can do that."
    # saving and loading the table keeps everything
    from doomsday_bot.db import Database
    again = sandbox.Sandbox(Database(":memory:", sb.export()), Config(timezone="UTC"))
    assert again.state()["piles"] == sb.state()["piles"]


def test_credits_cover_every_deck():
    c = sandbox.credits()
    assert len(c["decks"]) == 21
    assert all(d["list"].startswith("https://moxfield.com/decks/") for d in c["decks"])
    assert all(d["page"].startswith("https://metaconfluence.com/") for d in c["decks"])


def test_page_actions_exist():
    """Every action the page sends is one the sandbox answers."""
    sent = set(re.findall(r'act\("([a-z_]+)"', PAGE))
    assert sent
    src = (ROOT / "doomsday_bot" / "sandbox.py").read_text()
    for action in sent:
        assert f'"{action}":' in src, action


def test_test_puzzles_on_the_page():
    sb = sandbox.Sandbox(__import__("doomsday_bot.db", fromlist=["Database"]).Database(":memory:"), Config(timezone="UTC"), date(2026, 12, 21))
    out = json.loads(sb.handle("practice", json.dumps({"n": 4})))
    assert out["ok"] and out["state"]["board"]["practice"] == 4 and len(out["state"]["practice_list"]) == 14
    out = json.loads(sb.handle("submit", json.dumps({"cards": ["Brainstorm", "Thassa's Oracle", "Thassa's Oracle", "Polluted Delta", "Unearth"], "line": "two oracles"})))
    assert out["ok"], out
    assert out["state"]["piles"][0]["rules"]["verdict"] == "works"
    out = json.loads(sb.handle("daily"))
    assert out["ok"] and "practice" not in out["state"]["board"]
    assert 'id="testlist"' in PAGE and "data-copy" in PAGE


def test_core_cards_are_pinned_on_the_page():
    assert 'id="pinnedgrid"' in PAGE and "S.core_cards" in PAGE


def test_better_pile_is_kept_with_the_pile():
    sb = sandbox.sample(Config(timezone="UTC"), date(2026, 12, 21))
    sb.practice(1)
    sb.submit(["Brainstorm", "Consider", "Ponder", "Daze", "Dark Ritual"], "test")
    sid = sb.piles()[-1]["id"]
    out = json.loads(sb.handle("better", json.dumps({"id": sid})))
    pile = next(p for p in out["state"]["piles"] if p["id"] == sid)
    assert out["ok"] and pile["better"] and pile["better"]["score"]["total"] > pile["better"]["yours"]


def test_better_pile_shows_its_points_and_stale_hints_are_dropped():
    assert "${pointsRow(x.score)}" in PAGE
    sb = sandbox.sample(Config(timezone="UTC"), date(2026, 12, 21))
    sb.practice(1)
    sb.submit(["Brainstorm", "Consider", "Ponder", "Daze", "Dark Ritual"])  # no explanation needed
    sid = str(sb.piles()[-1]["id"])
    sb.better(int(sid))
    sb.save()
    assert sandbox.Sandbox(sb.db, sb.base).s["better"][sid]
    sb.s["better"][sid]["score"]["total"] += 1  # as if an older, buggy check had scored it
    sb.save()
    assert sid not in sandbox.Sandbox(sb.db, sb.base).s["better"]


def test_solver_tab_is_wired_up():
    for part in ('id="tab-solver"', 'id="view-solver"', "def solve(message):", 'data-path="doomsday_bot/solver.py"'):
        assert part in PAGE


def test_screenshot_button_starts_hidden():
    """It only shows where the page can ask Claude, which the GitHub Pages site can't."""
    assert '<button id="sv-shot" hidden>' in PAGE and "if (!window.claude?.use) return;" in PAGE


def test_pyodide_comes_from_the_right_place():
    """claude.ai blocks the CDN, so the artifact loads its own copy; GitHub Pages uses the CDN."""
    assert 'window.claude?.use ? new URL("pyodide/", document.baseURI).href : "https://cdn.jsdelivr.net/pyodide/' in PAGE
