"""/check: private setup, public result behind spoilers, and a log for moderators."""

import asyncio
from types import SimpleNamespace as N

import pytest

from doomsday_bot import check_ui, engine, puzzles, solver
from doomsday_bot.bot import DoomsdayBot
from doomsday_bot.config import Config

ALL = sorted(engine.deck_counts(True))
OPTS = solver.options()


@pytest.mark.parametrize("typed,allowed,want", [
    ("2 grave, Swamp x2\nshores", OPTS["lands"], ["Watery Grave"] * 2 + ["Swamp"] * 2 + ["Darkslick Shores"]),
    ("grave, mox black, Chrome Mox (blue)", OPTS["lands"] + OPTS["moxes"], ["Watery Grave", "Chrome Mox (imprinting Dark Ritual)", "Chrome Mox (imprinting Brainstorm)"]),
    ("\n".join(OPTS["moxes"]), OPTS["moxes"], OPTS["moxes"]),
    ("Ragavan, Nimble Pilferer, chalice on 1, chalice 2", OPTS["opp_in_play"], ["Ragavan, Nimble Pilferer", "Chalice of the Void (on 1)", "Chalice of the Void (on 2)"]),
    ("brianstorm\nthoracle\nmox", ALL, ["Brainstorm", "Thassa's Oracle", "Chrome Mox"]),
    ("none", ALL, []), ("", ALL, []),
])
def test_cards_are_read_the_way_people_type_them(typed, allowed, want):
    assert check_ui.read_cards(typed, allowed) == want


def test_every_card_reads_back_as_itself():
    for cards in (ALL, OPTS["opp_in_play"], OPTS["opp_holding"], OPTS["lands"] + OPTS["moxes"]):
        for c in cards:
            assert check_ui.read_cards(c, cards) == [c]


def test_what_it_cant_read_is_named():
    with pytest.raises(ValueError, match="Thought Scour or Thoughtseize"):
        check_ui.read_cards("thought", ALL)
    with pytest.raises(ValueError, match="Lotus Petal"):
        check_ui.read_cards("Lotus Petal", ALL)


def test_the_days_puzzle_is_recognised():
    boards = [puzzles.generate(str(i), "Timeless") for i in range(60)]
    for i, b in enumerate(boards):
        near = {**b, "life": b["life"] + 1}
        assert check_ui.same_board(b, near)
        assert not any(check_ui.same_board(b, o) for o in boards[i + 1:])


def _spec(b):
    d = b["opponent_detail"]
    bag = lambda k: [c for c in b.get(k) or [] if not c.startswith("No ")]
    return {"timing": b["timing"], **{k: bag(k) for k in ("hand", "battlefield", "tapped", "graveyard")}, "life": b["life"], "storm": b.get("storm", 0), "postboard": b["postboard"],
            "opp_deck": b["opponent_deck"], "opp_lands": d["lands"], "opp_untapped": d["untapped"], "opp_in_play": d["in_play"], "opp_holding": next((h for h in OPTS["opp_holding"] if h == (d["holding"] or "").split(" (")[0]), None), "opp_hand": d.get("hand")}


def _talk():
    did = []

    def note(name):
        async def call(*a, **kw):
            did.append((name, a, kw))
        return call
    return did, N(guild_id=1, user=N(id=5, mention="<@5>"), followup=N(send=note("public")), edit_original_response=note("private"),
                  response=N(edit_message=note("private"), send_modal=note("form"), send_message=note("private")))


def test_a_check_is_public_spoilered_and_logged(tmp_path, monkeypatch):
    monkeypatch.setattr(check_ui, "LOOK_SECONDS", 0.5)
    board, good = puzzles.deal("2026-12-27", "Timeless"), ["Thought Scour", "Thassa's Oracle", "Darkslick Shores", "Unearth", "Cavern of Souls"]

    async def go():
        bot = DoomsdayBot(Config(db_path=str(tmp_path / "s.db"), timezone="UTC"))
        bot.db.save_puzzle("2027-01-04", board, "test")
        bot.db.save_post(1, "2027-01-04", 10, 11)
        setup = check_ui.Setup(bot, list(good))
        did, inter = _talk()
        await setup.run(inter, setup.pile)  # not the day's board
        setup.spec = _spec(board)
        await setup.run(inter, setup.pile)
        await setup.run(inter, None)
        await bot.close()
        return bot, did
    bot, did = asyncio.run(go())
    public = [kw for name, _, kw in did if name == "public"]
    assert len(public) == 3 and not any(kw.get("ephemeral") for kw in public)
    for kw in public:
        assert len(kw["embed"]) < 6000
        for f in kw["embed"].fields:
            assert f.value.startswith("||") == (f.name[0] not in "🔮⚔"), f.name
    assert ["same board" in kw["embed"].description for kw in public] == [False, True, True]
    lines = check_ui.log_lines(bot.db, bot.db.doomfish_checks(1))
    assert [x[0] for x in lines] == ["⚠", "⚠", "▫"]
    sid, _ = bot.game.submit(1, "2027-01-04", 5, "\n".join(good), "")
    lines = check_ui.log_lines(bot.db, bot.db.doomfish_checks(1))
    assert any(x.startswith("🚨") and f"#{sid}" in x for x in lines)
    assert not bot.db.doomfish_checks(2) and not bot.db.doomfish_checks(1, 6)


def test_a_mistake_in_a_form_keeps_what_was_typed(tmp_path):
    async def go():
        bot = DoomsdayBot(Config(db_path=str(tmp_path / "s.db")))
        setup = check_ui.Setup(bot)
        did, inter = _talk()
        before = dict(setup.spec)
        await setup.mine.callback(inter)
        form = did[-1][1][0]
        for name, text in {"hand": "brainstorm, banana", "battlefield": "grave", "tapped": "", "graveyard": "", "life": "9"}.items():
            form.boxes[name]._value = text
        await form.on_submit(inter)
        assert "banana" in did[-1][2]["embed"].description and setup.spec == before and setup.typed["hand"] == "brainstorm, banana"
        form.boxes["hand"]._value = "brainstorm"
        await form.on_submit(inter)
        assert setup.spec["hand"] == ["Brainstorm"] and setup.spec["life"] == 9 and not setup.typed and not setup.problem
        for i, _ in enumerate(puzzles.TIMINGS):
            setup.spec["timing"] = puzzles.TIMINGS[i][0]
            setup.refresh()
            assert setup.when.options[i].default and setup.embed() and len(setup.to_components()) == 4
        await bot.close()
    asyncio.run(go())


def test_the_command_opens_the_setup_with_the_pile_in(tmp_path):
    from doomsday_bot.bot import DoomsdayCog

    async def go(*cards):
        bot = DoomsdayBot(Config(db_path=str(tmp_path / "s.db")))
        did, inter = _talk()
        await DoomsdayCog.check.callback(N(bot=bot), inter, *cards)
        await bot.close()
        return did[0]
    _, _, kw = asyncio.run(go("Brainstorm", "Thought Scour", "Chrome Mox", "Thassa's Oracle", "Unearth"))
    assert kw["ephemeral"] and "Chrome Mox" in str(kw["embed"].to_dict()) and not kw["view"].check.disabled and not kw["view"].spec["postboard"]
    _, _, kw = asyncio.run(go("Brainstorm", "Veil of Summer", "Chrome Mox", "Thassa's Oracle", "Unearth"))
    assert kw["view"].spec["postboard"]
    _, said, kw = asyncio.run(go("Brainstorm", "Lotus Petal", "Chrome Mox", "Thassa's Oracle", "Unearth"))
    assert "Lotus Petal" in said[0] and kw["ephemeral"]
