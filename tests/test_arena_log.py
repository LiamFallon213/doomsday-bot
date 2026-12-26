"""Read my game: the part of the page that rebuilds a board from Arena's log, run on small made-up logs."""

import json
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from doomsday_bot import metagame, solver

PAGE = (Path(__file__).resolve().parent.parent / "docs" / "index.html").read_text(encoding="utf-8")
IDS = json.loads(re.search(r'id="arena-ids">(.*?)</script>', PAGE, re.S)[1])
READER = PAGE.split("// LOGREAD:BEGIN")[1].split("// LOGREAD:END")[0]
STACK, FIELD, EXILE, LIMBO, SIDEBOARD = 27, 28, 29, 30, 38
HAND, LIBRARY, YARD = {1: 31, 2: 35}, {1: 32, 2: 36}, {1: 33, 2: 37}
NAMES = {STACK: "Stack", FIELD: "Battlefield", EXILE: "Exile", LIMBO: "Limbo", SIDEBOARD: "Sideboard"} | {z: k for k, by in (("Hand", HAND), ("Library", LIBRARY), ("Graveyard", YARD)) for z in by.values()}
GAP = ("[UnityCrossThreadLogger]12/25/2026 1:24:16 AM: Match to X: GreToClientEvent\n[Message summarized because one or more GameStateMessages "
       "exceeded the 50 GameObject or 50 Annotation limit.]\n::: GameStateMessage\n:: GameObject Count = 53\n:: Annotation Count = 1\n")
SEARCH, REST = GAP + "::: SearchReq\n", GAP + "::: ActionsAvailableReq\n"


class Log:
    """Writes updates the way Arena does: whole cards, whole zones, and only what changed."""

    def __init__(self, me=1, match="m", game=1):
        self.me, self.them, self.text, self.n, self.match = me, 3 - me, "DETAILED LOGS: ENABLED\n", 0, match
        self.new_game(game)

    def new_game(self, game):
        self.n = 0
        self.zones = {z: [] for z in NAMES}
        self.life = {1: 20, 2: 20}
        self.send(zones=list(NAMES), full=True, gameInfo={"matchID": self.match, "gameNumber": game, "stage": "GameStage_Start"},
                  players=[1, 2], objects=[])

    def send(self, zones=(), objects=(), notes=(), players=(), full=False, **more):
        self.n += 1
        owner = {z: s for by in (HAND, LIBRARY, YARD) for s, z in by.items()}
        state = {"type": "GameStateType_Full" if full else "GameStateType_Diff", "gameStateId": self.n, **more,
                 "zones": [{"zoneId": z, "type": "ZoneType_" + NAMES[z], "objectInstanceIds": list(self.zones[z])} | ({"ownerSeatId": owner[z]} if z in owner else {}) for z in zones],
                 "gameObjects": list(objects), "players": [{"systemSeatNumber": p, "lifeTotal": self.life[p]} for p in players],
                 "annotations": [{"type": ["AnnotationType_" + k], "affectedIds": [i], "affectorId": d.pop("by", 1),
                                  "details": [{"key": a, "valueString" if isinstance(v, str) else "valueInt32": [v]} for a, v in d.items()]} for k, i, d in notes]}
        self.text += ("[UnityCrossThreadLogger]12/25/2026 1:24:17 AM: Match to X: GreToClientEvent\n" + json.dumps({"requestId": 1, "greToClientEvent": {
            "greToClientMessages": [{"type": "GREMessageType_GameStateMessage", "systemSeatIds": [self.me], "gameStateMessage": state}]}}) + "\n")

    def click(self, kind, **what):
        """What you clicked. Arena writes these down over several lines."""
        self.text += "[UnityCrossThreadLogger]12/25/2026 6:09:28 PM: X to Match: ClientToGremessage\n" + json.dumps({"requestId": 1, "payload": {
            "type": "ClientMessageType_" + kind, kind[0].lower() + kind[1:]: what}}, indent=2) + "\n"

    def bill(self, *lands):
        """Asks how you'll pay, with the lands it would tap."""
        self.text += json.dumps({"greToClientEvent": {"greToClientMessages": [{"type": "GREMessageType_PayCostsReq", "payCostsReq": {
            "autoTapActionsReq": {"autoTapSolutions": [{"autoTapActions": [{"instanceId": i} for i in lands]}]}}}]}}) + "\n"

    def card(self, i, name, zone, seat=None, kind="Creature", **more):
        seat = seat or self.me
        if i not in self.zones[zone]:
            self.zones[zone].insert(0, i)
        return {"instanceId": i, "grpId": IDS[name][0] if name in IDS else name, "type": "GameObjectType_Card", "zoneId": zone, "ownerSeatId": seat, "controllerSeatId": seat,
                "cardTypes": ["CardType_" + kind], **more}

    def turn(self, number, seat, phase="Main1", **more):
        self.send(turnInfo={"turnNumber": number, "activePlayer": seat, "phase": "Phase_" + phase, **more})

    def move(self, old, new, name, src, dest, how, kind="Sorcery", **more):
        self.zones[src].remove(old)
        c = self.card(new, name, dest, kind=kind, **more)
        self.send([src, dest], [c], [("ObjectIdChanged", old, {"orig_id": old, "new_id": new}), ("ZoneTransfer", new, {"category": how})])

    def doomsday(self, second=False):
        """Turn 3: two lands and a Ritual have paid for Doomsday, a fetchland and a Consider are in the graveyard, and it's on the stack."""
        me = self.me
        hand = [self.card(101, "Doomsday", HAND[me], kind="Sorcery"), self.card(102, "Brainstorm", HAND[me], kind="Instant"), self.card(104, "Consider", HAND[me], kind="Instant")]
        if second:
            hand.append(self.card(103, "Doomsday", HAND[me], kind="Sorcery"))
        self.zones[LIBRARY[me]] = list(range(500, 545))
        self.life[me] = 17
        self.send([HAND[me], FIELD, YARD[me], LIBRARY[me]], hand + [
            self.card(110, "Watery Grave", FIELD, kind="Land"), self.card(111, "Undercity Sewers", FIELD, kind="Land"), self.card(112, "Cavern of Souls", FIELD, kind="Land"),
            self.card(120, "Polluted Delta", YARD[me], kind="Land"), self.card(121, "Consider", YARD[me], kind="Instant")], players=[me])
        self.turn(3, me)
        self.move(101, 201, "Doomsday", HAND[me], STACK, "CastSpell")
        self.send([], [self.card(110, "Watery Grave", FIELD, kind="Land", isTapped=True), self.card(111, "Undercity Sewers", FIELD, kind="Land", isTapped=True)])
        return self


def read(text, names=IDS):
    node = shutil.which("node")
    if not node:
        pytest.skip("needs Node")
    code = READER + """
      const [text, ids] = JSON.parse(require("fs").readFileSync(0, "utf8")), names = {};
      for (const [n, l] of Object.entries(ids)) for (const i of l) names[i] = n;
      console.log(JSON.stringify(gameFromLog(logMessages(text), names)));"""
    run = subprocess.run([node, "-e", code], input=json.dumps([text, names]), capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


def test_their_companion_is_a_card_youve_seen():
    """Before their first turn, Lurrus can be all you know about their deck. Arena shows it in their sideboard."""
    log = Log().doomsday()
    log.send([SIDEBOARD], [log.card(900, "Lurrus of the Dream-Den", SIDEBOARD, seat=log.them, visibility="Visibility_Public")])
    r = read(log.text + SEARCH)
    assert r["opp_seen"] == ["Lurrus of the Dream-Den"] and not r["opp_blue"] and r["opp_in_play"] == []
    assert solver.guess_deck(r["opp_seen"]) == ""  # not enough to pick one deck, so the page picks the Lurrus group


@pytest.mark.parametrize("me", [1, 2])
def test_choosing_the_pile(me):
    """The moment you need it: Doomsday is on the stack, and Arena has left the search out of its log."""
    r = read(Log(me).doomsday(second=True).text + SEARCH)
    assert (r["doomsday"], r["my_life"], r["storm"], r["searching"], r["land_drop"]) == ("on_stack", 17, 1, False, True)
    assert sorted(r["hand"]) == ["Brainstorm", "Consider", "Doomsday"]  # the second copy is still there
    assert sorted(r["tapped"]) == ["Undercity Sewers", "Watery Grave"] and r["untapped"] == ["Cavern of Souls"]


def test_casting_doomsday_in_the_same_gap():
    """From a real game: with nobody to respond, casting it off a Ritual and searching are one update, so all the log has is your click."""
    log = Log()
    log.zones[LIBRARY[1]] = list(range(500, 553))
    log.send([HAND[1], FIELD, LIBRARY[1]], [log.card(160, "Doomsday", HAND[1], kind="Sorcery"), log.card(162, "Dark Ritual", HAND[1], kind="Instant"),
                                            log.card(165, "Brainstorm", HAND[1], kind="Instant"), log.card(280, "Darkslick Shores", FIELD, kind="Land")])
    log.turn(1, 1)
    log.move(162, 281, "Dark Ritual", HAND[1], STACK, "CastSpell")
    log.send([], [log.card(280, "Darkslick Shores", FIELD, kind="Land", isTapped=True)])
    log.move(281, 283, "Dark Ritual", STACK, YARD[1], "Resolve")
    log.send(players=[1])
    log.text = log.text.replace('"lifeTotal": 20}', '"lifeTotal": 20, "manaPool": [{"color": "ManaColor_Black", "count": 3}]}')
    before = read(log.text)
    assert (before["doomsday"], before["floating"], before["storm"]) == ("not_cast", 3, 1)
    log.click("PerformActionResp", actions=[{"actionType": "ActionType_Cast", "instanceId": 160, "autoTapSolution": {"autoTapActions": [{"manaId": 8}] * 3}}])
    r = read(log.text + SEARCH)  # choosing the cards
    assert (r["doomsday"], r["hand"], r["floating"], r["storm"], r["my_life"], r["searching"]) == ("on_stack", ["Brainstorm"], 0, 2, 20, False)
    r = read(log.text + SEARCH + REST)  # putting them in order
    assert (r["doomsday"], r["hand"], r["storm"], r["my_life"], r["graveyard"], r["tapped"]) == ("resolved", ["Brainstorm"], 2, 10, ["Doomsday"], ["Darkslick Shores"])
    log.text += SEARCH + REST
    log.life[1], log.zones[YARD[1]], log.zones[LIBRARY[1]] = 10, [], [174, 198, 204, 202, 211]
    done = [log.card(334, "Doomsday", YARD[1], kind="Sorcery")]
    log.send([STACK, LIBRARY[1], YARD[1]], done, [("ObjectIdChanged", 284, {"orig_id": 284, "new_id": 334}), ("ZoneTransfer", 334, {"category": "Resolve"})], players=[1])
    log.zones[STACK] = []
    r = read(log.text)  # the hand isn't listed again, so nothing but that click says Doomsday left it
    assert (r["doomsday"], r["hand"], r["my_life"], r["graveyard"]) == ("resolved", ["Brainstorm"], 10, ["Doomsday"])


def test_lands_tapped_for_doomsday_in_a_gap():
    log = Log().doomsday()
    log.send([], [log.card(i, n, FIELD, kind="Land") for i, n in ((110, "Watery Grave"), (111, "Undercity Sewers"), (112, "Cavern of Souls"))])  # untapped: it's cast, not paid for
    log.bill(110, 111)
    log.click("PerformAutoTapActionsResp")
    assert sorted(read(log.text + SEARCH)["tapped"]) == ["Undercity Sewers", "Watery Grave"]
    by_hand = Log().doomsday()
    by_hand.click("PerformActionResp", actions=[{"actionType": "ActionType_Activate_Mana", "instanceId": 112}])
    assert read(by_hand.text + SEARCH)["untapped"] == []


def test_doomsday_resolving_in_a_gap():
    log = Log().doomsday()
    r = read(log.text + SEARCH + REST)
    assert (r["doomsday"], r["my_life"], r["graveyard"]) == ("resolved", 8, ["Doomsday"])  # half of 17, rounded up, is 9
    # Then you cast Consider. Arena lists Doomsday in the graveyard by a number it never introduced.
    log.text += SEARCH + REST
    log.zones[STACK].clear()
    log.life[1] = 7  # and they've hit you for 1 since
    log.move(104, 301, "Consider", HAND[1], STACK, "CastSpell")
    log.zones[YARD[1]] = [201 + 700]
    log.move(301, 302, "Consider", STACK, YARD[1], "Resolve")
    log.send(players=[1])
    r = read(log.text)
    assert (r["doomsday"], r["my_life"], r["hand"], sorted(r["graveyard"])) == ("resolved", 7, ["Brainstorm"], ["Consider", "Doomsday"])
    assert r["storm"] == 2


def test_the_new_life_total_gives_doomsday_away():
    """If only the search is missing, half your life going says it resolved."""
    log = Log().doomsday()
    log.text += SEARCH
    log.life[1] = 8
    log.send(players=[1])
    r = read(log.text)
    assert (r["doomsday"], r["my_life"], r["graveyard"]) == ("resolved", 8, ["Doomsday"])


def test_a_countered_doomsday_changes_nothing():
    log = Log().doomsday()
    force = log.card(400, "Force of Will", STACK, seat=2, kind="Instant")
    log.send([STACK], [force], [("ZoneTransfer", 400, {"category": "CastSpell"})])
    log.zones[STACK].clear()
    gone, spent = log.card(202, "Doomsday", YARD[1], kind="Sorcery"), log.card(401, "Force of Will", YARD[2], seat=2, kind="Instant")
    log.send([STACK, YARD[1], YARD[2]], [gone, spent], [
        ("ObjectIdChanged", 201, {"orig_id": 201, "new_id": 202}), ("ZoneTransfer", 202, {"category": "Countered"}),
        ("ObjectIdChanged", 400, {"orig_id": 400, "new_id": 401}), ("ZoneTransfer", 401, {"category": "Resolve"})])
    r = read(log.text)
    assert (r["doomsday"], r["my_life"], sorted(r["graveyard"])) == ("not_cast", 17, ["Consider", "Doomsday", "Polluted Delta"])
    assert r["opp_seen"] == ["Force of Will"]


def test_a_finished_game_goes_back_to_doomsday():
    log = Log().doomsday()
    log.text += SEARCH + REST
    log.zones[FIELD].remove(112)
    log.life[1] = 1
    log.send([FIELD], players=[1], gameInfo={"matchID": "m", "gameNumber": 1, "stage": "GameStage_GameOver"})
    r = read(log.text)
    assert (r["over"], r["doomsday"], r["my_life"], r["untapped"]) == (True, "on_stack", 17, ["Cavern of Souls"])


def test_cracking_a_fetchland():
    """All of it happens in a gap, so the land just stops being in play. It's in your graveyard until something takes it."""
    log = Log()
    log.turn(1, 1)
    log.card(130, "Polluted Delta", HAND[1], kind="Land")
    log.send([HAND[1]], [log.card(130, "Polluted Delta", HAND[1], kind="Land")])
    log.move(130, 131, "Polluted Delta", HAND[1], FIELD, "PlayLand", kind="Land")
    assert read(log.text)["land_drop"] is False
    assert read(log.text + SEARCH)["searching"] is True
    log.text += SEARCH
    log.zones[FIELD] = []
    log.send([FIELD], [log.card(132, "Watery Grave", FIELD, kind="Land")], [("ZoneTransfer", 132, {"category": "Put"})])
    r = read(log.text)
    assert (r["untapped"], r["graveyard"], r["searching"]) == (["Watery Grave"], ["Polluted Delta"], False)
    log.zones[YARD[1]] = []
    log.send([YARD[1]])
    assert read(log.text)["graveyard"] == []


def test_their_side_and_your_mox():
    log = Log()
    log.turn(4, 2)
    me = [log.card(140, "Chrome Mox", FIELD, kind="Artifact"), log.card(141, "Deathrite Shaman", FIELD, hasSummoningSickness=True),
          log.card(142, 999999, FIELD, kind="Land", superTypes=["SuperType_Basic"], subtypes=["SubType_Swamp"])]
    mox = {"instanceId": 150, "grpId": 5, "type": "GameObjectType_Ability", "parentId": 140, "ownerSeatId": 1, "controllerSeatId": 1}
    log.send([FIELD, EXILE], me + [mox, log.card(143, "Dark Ritual", EXILE, kind="Instant", color=["CardColor_Black"])], [("ZoneTransfer", 143, {"category": "Exile", "by": 150})])
    token = log.card(240, 888888, FIELD, seat=2, type="GameObjectType_Token")
    log.zones[HAND[2]] = [260, 261, 262]
    log.send([FIELD, YARD[2], HAND[2]], [
        log.card(230, "Strip Mine", FIELD, seat=2, kind="Land"), log.card(231, "Marsh Flats", FIELD, seat=2, kind="Land", isTapped=True),
        log.card(232, "Chalice of the Void", FIELD, seat=2, kind="Artifact"), log.card(233, 777777, FIELD, seat=2), token,
        log.card(234, "Marsh Flats", YARD[2], seat=2, kind="Land"), log.card(260, "Spell Pierce", HAND[2], seat=2, kind="Instant")],
        [("CounterAdded", 232, {"counter_type": 1, "transaction_amount": 1})])
    r = read(log.text)
    assert (r["ahead"], r["land_drop"], r["tapped"]) == (True, True, [])  # their turn, before Doomsday: your next main phase
    assert sorted(r["untapped"]) == ["Chrome Mox (black)", "Deathrite Shaman", "Swamp"]
    assert sorted(r["opp_in_play"]) == ["Arena card 777777", "Chalice of the Void (on 1)", "Strip Mine"] and r["strangers"] == [777777]
    assert (r["opp_lands"], r["opp_untapped"], r["opp_graveyard_lands"], r["opp_hand"], r["opp_known"]) == (2, 1, 1, 3, ["Spell Pierce"])
    assert r["opp_creatures"] == 2


def test_game_two_remembers_what_they_showed():
    log = Log()
    log.send([FIELD], [log.card(230, "Ocelot Pride", FIELD, seat=2)])
    log.new_game(2)
    r = read(log.text)
    assert r["postboard"] and r["opp_seen"] == ["Ocelot Pride"] and r["opp_in_play"] == []
    log.match = "another"
    log.new_game(1)
    assert read(log.text)["opp_seen"] == []


def test_logs_that_stop_short():
    whole = Log().doomsday().text
    assert read(whole[:-200])["doomsday"] == "on_stack"  # Arena is partway through writing the last update
    assert read("DETAILED LOGS: DISABLED\n") is None
    assert read(whole[whole.index("GameStateType_Diff"):]) is None  # nothing to build on


def test_watching_a_log_grow():
    """The page reads what's new every second, so a piece can stop anywhere: partway through an update, or a gap's summary."""
    log = Log().doomsday()
    log.text += SEARCH + REST
    log.zones[STACK], log.life[1] = [], 8
    log.move(104, 301, "Consider", HAND[1], STACK, "CastSpell")
    log.send(players=[1])
    rng = random.Random(3)
    marks = [log.text.index("::: SearchReq") - 3, log.text.index("::: SearchReq") + 5, log.text.index("[Message") + 40, log.text.index("[Message") - 1]
    cuts = [sorted(marks + rng.sample(range(len(log.text)), 12)) + [len(log.text)] for _ in range(25)]
    node = shutil.which("node")
    if not node:
        pytest.skip("needs Node")
    code = READER + """
      const [text, ids, all] = JSON.parse(require("fs").readFileSync(0, "utf8")), names = {}, wrong = [];
      for (const [n, l] of Object.entries(ids)) for (const i of l) names[i] = n;
      for (const cuts of all) {
        let at = 0, rest = "", kept = [];
        for (const cut of cuts) {
          const now = rest + text.slice(at, cut), got = logMessages(now);
          at = cut; kept = kept.concat(got.slice(0, got.settled)); rest = now.slice(got.used);
          const piece = JSON.stringify(gameFromLog(kept.concat(got.slice(got.settled)), names)), whole = JSON.stringify(gameFromLog(logMessages(text.slice(0, cut)), names));
          if (piece !== whole) wrong.push([cut, piece, whole]);
        }
      }
      console.log(JSON.stringify(wrong.slice(0, 2)));"""
    run = subprocess.run([node, "-e", code], input=json.dumps([log.text, IDS, cuts]), capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout) == []


def test_knowing_when_you_are_choosing():
    """The page starts solving once for each Doomsday, and stops when the pile is made."""
    log = Log().doomsday()
    cast = read(log.text)
    picking, ordering = read(log.text + SEARCH), read(log.text + SEARCH + REST)
    assert cast["choosing"] and picking["choosing"] and ordering["choosing"]
    assert cast["cast"] == picking["cast"] == ordering["cast"] == "m/1/1"
    log.text += SEARCH + REST
    log.zones[STACK] = []
    log.send([STACK])
    assert not read(log.text)["choosing"] and read(log.text)["cast"] == "m/1/1"
    assert not read(Log().text)["choosing"] and read(Log().text)["cast"] == ""


def test_every_card_has_an_arena_number():
    from tools import arena_ids
    assert not arena_ids.wanted() - IDS.keys()


def test_working_out_their_deck():
    assert solver.guess_deck([]) == "" and solver.guess_deck(["Swamp"]) == ""
    assert solver.guess_deck(["Ocelot Pride", "Guide of Souls", "Marsh Flats"]) == "Mardu Energy"
    rng, right, wrong = random.Random(1), 0, 0
    for d in metagame.DECKS:
        cards = [c for n, c, *_ in d["main"] for _ in range(n)]
        for _ in range(20):
            got = solver.guess_deck(rng.sample(cards, 7))
            right, wrong = right + (got == d["name"]), wrong + (got not in ("", d["name"]))
    assert right > 340 and wrong < 25, (right, wrong)  # of 420
    assert json.loads(solver.handle(json.dumps({"do": "guess", "seen": ["Ocelot Pride", "Amped Raptor"]}))) == {"deck": "Mardu Energy"}


def test_the_button_is_only_on_the_claude_copy():
    """Liam isn't ready to make it public, so the GitHub page hides it, and won't read a log dropped on it either."""
    assert '<div class="box svlog" hidden>' in PAGE and '<button id="sv-log">Read my game</button>' in PAGE
    assert "const readsLogs = !!window.claude?.use;" in PAGE and "if (log && readsLogs)" in PAGE
    assert '<button id="sv-shot" hidden>' in PAGE  # the screenshot button needs Claude too


def test_exile_and_graveyards():
    """What was in exile before Doomsday can't go in the pile. What's in their graveyard and exile isn't in their hand."""
    log = Log().doomsday()
    log.send([EXILE, YARD[2]], [log.card(300, "Unearth", EXILE, kind="Sorcery"), log.card(301, "Force of Will", EXILE, seat=2, kind="Instant"),
                                log.card(302, "Daze", YARD[2], seat=2, kind="Instant"), log.card(303, "Polluted Delta", YARD[2], seat=2, kind="Land")])
    r = read(log.text + SEARCH)
    assert r["exiled"] == ["Unearth"] and sorted(r["opp_gone"]) == ["Daze", "Force of Will", "Polluted Delta"] and r["opp_graveyard_lands"] == 1
    # Doomsday resolves, and everything else of yours goes to exile with it
    log.zones[YARD[1]] = []
    log.zones[LIBRARY[1]] = [600, 601, 602, 603, 604]
    log.life[1] = 8
    log.move(201, 401, "Doomsday", STACK, YARD[1], "Resolve")
    log.send([EXILE, YARD[1], LIBRARY[1]], [log.card(310, "Consider", EXILE, kind="Instant"), log.card(311, "Thassa's Oracle", EXILE)], players=[1])
    r = read(log.text)
    assert r["doomsday"] == "resolved" and r["exiled"] == ["Unearth"] and len(r["opp_gone"]) == 3
    board = solver.build({"timing": solver.options()["timings"][0], "exiled": r["exiled"], "opp_gone": r["opp_gone"], "opp_seen": r["opp_seen"]})
    assert board["exiled"] == ["Unearth"] and board["opponent_detail"]["gone"] == r["opp_gone"]
