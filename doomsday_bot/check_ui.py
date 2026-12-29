"""/check: Doomfish in Discord. You set up a board privately, and the result is posted for everyone, behind spoilers (Liam).
Every check is saved, so moderators can see in /dd checks who tried the day's puzzle in it before sending a pile."""

from __future__ import annotations

import asyncio
import difflib
import json
import logging
import re

import discord

from . import analysis, bot as ui, engine, metagame, puzzles, solver

log = logging.getLogger(__name__)

LOOK_SECONDS = 12.0   # how long to look for a better pile
OPEN_MINUTES = 14     # Discord stops taking answers to a command after 15
NICKNAMES = {
    "drs": "Deathrite Shaman", "shaman": "Deathrite Shaman", "thoracle": "Thassa's Oracle", "oracle": "Thassa's Oracle", "bs": "Brainstorm", "dd": "Doomsday",
    "dr": "Dark Ritual", "ritual": "Dark Ritual", "rit": "Dark Ritual", "fow": "Force of Will", "force": "Force of Will", "fon": "Force of Negation", "ts": "Thoughtseize",
    "delta": "Polluted Delta", "strand": "Flooded Strand", "tarn": "Scalding Tarn", "grave": "Watery Grave", "shores": "Darkslick Shores", "sewers": "Undercity Sewers",
    "pool": "Breeding Pool", "cavern": "Cavern of Souls", "scour": "Thought Scour", "veil": "Veil of Summer", "carpet": "Carpet of Flowers", "cruise": "Treasure Cruise",
    "push": "Fatal Push", "gift": "Cauldron's Gift", "mystical": "Mystical Tutor", "demonic": "Demonic Tutor", "dt": "Demonic Tutor", "bowmasters": "Orcish Bowmasters",
    "macabre": "Faerie Macabre", "surgical": "Surgical Extraction", "strip": "Strip Mine", "stp": "Swords to Plowshares", "swords": "Swords to Plowshares",
}
MOX_ANY = set(solver.MOXES)
WHEN = ("Main phase, land already played", "Main phase, you can still play a land", "Their end step", "Your upkeep")
KEY = lambda text: re.sub(r"[^a-z0-9]", "", text.lower())


def read_cards(text: str, allowed: list[str]) -> list[str]:
    """Cards as people type them: one per line or with commas, "2 Watery Grave", nicknames, small typos. Raises ValueError with what it didn't get."""
    for name in allowed:
        if "," in name:  # so that Ragavan, Nimble Pilferer stays one card
            text = re.sub(re.escape(name), name.replace(",", ""), text, flags=re.I)
    # "mox blue" and "chalice on 1" are how people say these
    text = re.sub(r"(?i)\b(?:chrome\s+)?mox\b(?!\s*\(imprinting)\s*\(?(blue|black)?\)?",
                  lambda m: f"Chrome Mox (imprinting {'Dark Ritual' if (m[1] or '').lower() == 'black' else 'Brainstorm'})" if MOX_ANY & set(allowed) else m[0], text)
    text = re.sub(r"(?i)\bchalice(?: of the void)?\s*\(?(?:on\s*)?([0-3])\)?", r"Chalice of the Void (on \1)", text)
    keys = {KEY(c): c for c in allowed}
    out: list[str] = []
    for part in re.split(r"[,;\n]+", text):
        m = re.match(r"\s*(?:(\d)\s*x?\s+)?(.*?)\s*(?:x\s*(\d))?\s*$", part, re.I)
        n, typed = int(m[1] or m[3] or 1), m[2]
        key = KEY(typed)
        if not key or key in ("none", "nothing", "empty"):
            continue
        hits = [keys[key]] if key in keys else [NICKNAMES[key]] if NICKNAMES.get(key) in allowed else []
        hits = hits or [c for c in allowed if any(KEY(w).startswith(key) for w in c.split()) or KEY(c).startswith(key)]
        hits = hits or [c for c in allowed if key in KEY(c)] or [keys[k] for k in difflib.get_close_matches(key, keys, 1, 0.75)]
        if not hits:
            raise ValueError(f"I don't know the card \"{typed}\" there.")
        if len(hits) > 1:
            raise ValueError(f"\"{typed}\" could be {' or '.join(hits[:4])}. Type a bit more of it.")
        out += hits * n
    return out


def number(text: str, what: str, low: int, high: int) -> int:
    if not text.strip().isdigit() or not low <= int(text) <= high:
        raise ValueError(f"{what} should be a number from {low} to {high}.")
    return int(text)


def same_board(a: dict, b: dict) -> bool:
    """Is it the same puzzle? A small change here and there doesn't hide it."""
    def facts(x):
        d, bag = x["opponent_detail"], lambda cards: sorted(c for c in cards or [] if not c.startswith("No "))
        return [bag(x.get("hand")), bag((x.get("battlefield") or []) + (x.get("tapped") or [])), x.get("opponent_deck"), bag(d.get("in_play")),
                (d.get("holding") or "").split(" (")[0], x.get("life"), bool(x.get("postboard")), x.get("timing")]
    return sum(p == q for p, q in zip(facts(a), facts(b))) >= 6


def work(spec: dict, pile: list[str] | None) -> dict:
    """The check itself, away from Discord. Raises ValueError with what to fix."""
    board = solver.build(spec)
    if pile is None:
        top = solver._look(board, LOOK_SECONDS)
        if not top:
            return {"board": board, "top": []}
        best = engine.check(board, top[0]["pile"])
        return {"board": board, "top": [(t["pile"], t["score"]["total"]) for t in top[:4]], "result": best, "best": top[0]["pile"]}
    pile = engine.validate_pile(board, pile)
    mine = engine.check(board, pile)
    better = solver.better_pile(board, pile, LOOK_SECONDS)
    why = analysis.answer(analysis.compare(spec, [better["pile"], pile], ("the best pile", "this one")))["why"] if better else []
    return {"board": board, "pile": pile, "result": mine, "better": better, "best": better["pile"] if better else pile, "why": why}


def _listed(pile: list[str]) -> str:
    return " › ".join(pile)


def _fit(lines: list[str], limit: int) -> str:
    """As many whole lines as fit, so nothing stops in the middle of a sentence."""
    out = ""
    for line in lines:
        if len(out) + len(line) + 3 > limit:
            return out + "\n…"
        out += ("\n" if out else "") + line
    return out


def result_embed(done: dict, todays: bool) -> discord.Embed:
    """What everyone sees. The board is open, and everything that gives an answer away is behind a spoiler."""
    board, r = done["board"], done.get("result")
    total = (r.get("score") or {}).get("total", 0) if r else 0
    title = "Doomfish's best pile" if "pile" not in done else "Doomfish pile check"
    embed = discord.Embed(title=f"{title} · vs {board.get('opponent_deck') or 'an unknown deck'}", color=discord.Color.dark_teal(),
                          description=(("⚠️ **This is the same board as today's puzzle.**\n" if todays else "")
                                       + ui.WHEN.get(board["timing"], board["timing"]) + (" · Post-board" if board.get("postboard") else " · Game 1")))
    embed.add_field(name=f"🔮 You · {board['life']} life", value=ui._clip(ui.you_text(board), 700), inline=False)
    embed.add_field(name="⚔️ Them", value=ui._clip(ui.they_text(board), 700), inline=False)
    if not r:
        embed.add_field(name="Result", value="Doomfish didn't find a pile that wins here.", inline=False)
        return embed
    if "pile" in done:
        embed.add_field(name="The pile", value=ui.spoiler(f"{_listed(done['pile'])}\n{ui.RULES_ICON[r['verdict']]} {engine.short(r)}", 900), inline=False)
        better = done["better"]
        if better:
            embed.add_field(name="A better pile", value=ui.spoiler(f"{_listed(better['pile'])}\nScore: {better['score']['total']}/100"), inline=False)
            if done["why"]:
                embed.add_field(name="Why it's better", value=ui.spoiler(_fit([f"• {w}" for w in done["why"]], 900)), inline=False)
        elif r["verdict"] == engine.WORKS:
            embed.add_field(name="A better pile", value=ui.spoiler("Doomfish couldn't find one."), inline=False)
    else:
        embed.add_field(name="The best pile", value=ui.spoiler(f"{_listed(done['best'])}\nScore: {total}/100"), inline=False)
        rest = done["top"][1:]
        if rest:
            embed.add_field(name="Next best", value=ui.spoiler(_fit([f"{t}/100: {_listed(p)}" for p, t in rest], 900)), inline=False)
    if r.get("steps"):
        embed.add_field(name="How this pile plays" if "pile" in done else "How it plays", value=ui.spoiler(_fit(r["steps"], 900)), inline=False)
    return embed


class Form(discord.ui.Modal):
    """One typed form. save(values) raises ValueError with what to fix, and what was typed is kept for the next try."""

    def __init__(self, setup: "Setup", title: str, fields: list[tuple[str, str, str, bool]], save):
        super().__init__(title=title)
        self.setup, self.save, self.boxes = setup, save, {}
        for name, label, now, long in fields:
            box = discord.ui.TextInput(label=label, default=setup.typed.get(name, now) or None, required=False, max_length=600,
                                       style=discord.TextStyle.paragraph if long else discord.TextStyle.short)
            self.boxes[name] = box
            self.add_item(box)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        values = {k: str(b.value or "") for k, b in self.boxes.items()}
        s = self.setup
        before, pile = dict(s.spec), s.pile
        try:
            self.save(values)
            solver.build(s.spec)
            s.problem = ""
            s.typed = {k: v for k, v in s.typed.items() if k not in values}
        except ValueError as e:
            s.spec.update(before)
            s.pile, s.problem = pile, str(e)
            s.typed.update(values)
        await s.show(interaction)


class Setup(discord.ui.View):
    """The private board. It lives in memory: after a restart, /check starts a new one."""

    def __init__(self, bot: "ui.DoomsdayBot", pile: list[str] | None = None):
        super().__init__(timeout=OPEN_MINUTES * 60)
        self.bot, self.pile, self.problem, self.typed = bot, pile, "", {}
        self.opts = solver.options()
        self.spec = {"timing": puzzles.TIMINGS[1][0], "hand": [], "battlefield": ["Watery Grave"], "tapped": ["Swamp"], "graveyard": ["Doomsday"], "life": 8, "storm": 2,
                     "postboard": False, "opp_deck": "", "opp_lands": 2, "opp_untapped": 0, "opp_in_play": [], "opp_holding": None, "opp_hand": None}
        self.deck = discord.ui.Select(placeholder="Their deck", row=0)
        self.when = discord.ui.Select(placeholder="When Doomsday resolved", row=1)
        self.deck.callback, self.when.callback = self.pick_deck, self.pick_when
        self.add_item(self.deck)
        self.add_item(self.when)
        self.refresh()

    def refresh(self, busy: bool = False) -> None:
        now = self.spec["opp_deck"]
        names = [("", "I don't know their deck")] + [(v, f"Unknown deck: {v}") for v in solver.VAGUE[:3]] + [(d["name"], d["name"]) for d in metagame.DECKS]
        self.deck.options = [discord.SelectOption(label=label, value=v or "?", default=v == now) for v, label in names[:25]]
        self.when.options = [discord.SelectOption(label=w, value=str(i), default=t == self.spec["timing"]) for i, (w, (t, _)) in enumerate(zip(WHEN, puzzles.TIMINGS))]
        self.game.label = "Post-board" if self.spec["postboard"] else "Game 1"
        self.check.disabled = self.pile is None
        for item in self.children:
            if busy:
                item.disabled = True
            elif item is not self.check:
                item.disabled = False

    def embed(self, note: str = "") -> discord.Embed:
        board = solver.build(self.spec)
        e = discord.Embed(title=f"Set up a board · vs {self.spec['opp_deck'] or 'an unknown deck'}", color=discord.Color.dark_teal(),
                          description=(f"⚠️ {self.problem}" if self.problem else note or "Set up the board, then check your pile or let Doomfish find the best one."))
        e.add_field(name=f"🔮 You · {board['life']} life", value=ui._clip(ui.you_text(board), 1000), inline=False)
        e.add_field(name="⚔️ Them", value=ui._clip(ui.they_text(board), 1000), inline=False)
        e.add_field(name="Your pile", value=_listed(self.pile) if self.pile else "None yet", inline=False)
        e.set_footer(text="Only you see this setup. The result is posted here for everyone, with your name, and moderators can see past checks.")
        return e

    async def show(self, interaction: discord.Interaction) -> None:
        self.refresh()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    # --- the menus and buttons
    async def pick_deck(self, interaction: discord.Interaction) -> None:
        value = self.deck.values[0]
        self.spec["opp_deck"], self.problem = "" if value == "?" else value, ""
        await self.show(interaction)

    async def pick_when(self, interaction: discord.Interaction) -> None:
        self.spec["timing"], self.problem = puzzles.TIMINGS[int(self.when.values[0])][0], ""
        await self.show(interaction)

    @discord.ui.button(label="My cards", emoji="🔮", row=2)
    async def mine(self, interaction: discord.Interaction, _) -> None:
        s, text = self.spec, lambda k: "\n".join(self.spec[k])
        zones = {"hand": self.opts["cards"], "battlefield": self.opts["lands"] + self.opts["moxes"] + [engine.SHAMAN],
                 "tapped": self.opts["lands"] + [engine.SHAMAN], "graveyard": self.opts["cards"]}

        def save(v):
            for zone, allowed in zones.items():
                s[zone] = read_cards(v[zone], allowed)
            s["life"] = number(v["life"], "Your life", 1, 40)
        await interaction.response.send_modal(Form(self, "Your side", [
            ("hand", "Your hand", text("hand"), True), ("battlefield", "Untapped lands, Moxes and Shamans", text("battlefield"), True),
            ("tapped", "Tapped lands", text("tapped"), True), ("graveyard", "Graveyard", text("graveyard"), True), ("life", "Your life", str(s["life"]), False)], save))

    @discord.ui.button(label="Their cards", emoji="⚔️", row=2)
    async def theirs(self, interaction: discord.Interaction, _) -> None:
        s = self.spec

        def save(v):
            s["opp_in_play"] = read_cards(v["opp_in_play"], self.opts["opp_in_play"])
            held = read_cards(v["opp_holding"], self.opts["opp_holding"])
            if len(held) > 1:
                raise ValueError("Doomfish can only take one known card in their hand. Put the one that matters most.")
            s["opp_holding"] = held[0] if held else None
            s["opp_lands"] = number(v["opp_lands"], "Their lands", 0, 20)
            s["opp_untapped"] = number(v["opp_untapped"] or "0", "Their untapped lands", 0, s["opp_lands"])
            s["opp_hand"] = number(v["opp_hand"], "Their hand", 0, 20) if v["opp_hand"].strip() else None
        await interaction.response.send_modal(Form(self, "Their side", [
            ("opp_in_play", "What they have in play that matters", "\n".join(s["opp_in_play"]), True),
            ("opp_holding", "One card you know is in their hand", s["opp_holding"] or "", False), ("opp_lands", "Their lands", str(s["opp_lands"]), False),
            ("opp_untapped", "How many of those are untapped", str(s["opp_untapped"]), False),
            ("opp_hand", "Cards in their hand (blank if you don't know)", "" if s["opp_hand"] is None else str(s["opp_hand"]), False)], save))

    @discord.ui.button(label="Change pile", emoji="🥞", row=2)
    async def piles(self, interaction: discord.Interaction, _) -> None:
        def save(v):
            cards = read_cards(v["pile"], self.opts["cards"])
            if cards and len(cards) != 5:
                raise ValueError(f"A pile is five cards, and I read {len(cards)}: {', '.join(cards)}.")
            self.pile = cards or None
        await interaction.response.send_modal(Form(self, "Your pile", [("pile", "Five cards, top card first", "\n".join(self.pile or []), True)], save))

    @discord.ui.button(label="Game 1", emoji="🔁", row=2)
    async def game(self, interaction: discord.Interaction, _) -> None:
        self.spec["postboard"], self.problem = not self.spec["postboard"], ""
        try:
            solver.build(self.spec)
        except ValueError as e:  # a sideboard card is on the board
            self.spec["postboard"], self.problem = True, str(e)
        await self.show(interaction)

    @discord.ui.button(label="Check my pile", style=discord.ButtonStyle.primary, row=3)
    async def check(self, interaction: discord.Interaction, _) -> None:
        await self.run(interaction, self.pile)

    @discord.ui.button(label="Find the best pile", style=discord.ButtonStyle.primary, row=3)
    async def best(self, interaction: discord.Interaction, _) -> None:
        await self.run(interaction, None)

    async def run(self, interaction: discord.Interaction, pile: list[str] | None) -> None:
        spec = json.loads(json.dumps(self.spec))
        self.problem = ""
        try:
            if pile:
                engine.validate_pile(solver.build(spec), pile)
        except ValueError as e:
            self.problem = str(e)
            await self.show(interaction)
            return
        self.refresh(busy=True)
        waiting = "Someone else's check is running, so yours is next." if self.bot.checking.locked() else "Doomfish is looking. This takes about half a minute."
        await interaction.response.edit_message(embed=self.embed(f"⏳ {waiting}"), view=self)
        note = "Posted below for everyone. Change something and check again if you like."
        try:
            async with self.bot.checking:  # one at a time, so the bot stays quick for everyone
                done = await asyncio.to_thread(work, spec, pile)
            post = self.bot.db.latest_post(interaction.guild_id)
            puzzle = self.bot.db.get_puzzle(post["date"]) if post else None
            todays = bool(puzzle) and same_board(done["board"], puzzle)
            self.bot.db.save_doomfish(interaction.guild_id, interaction.user.id, post["date"] if todays else None, spec, pile, done.get("best"))
            await interaction.followup.send(f"{interaction.user.mention} asked Doomfish", embed=result_embed(done, todays), allowed_mentions=discord.AllowedMentions.none())
        except ValueError as e:
            self.problem = str(e)
        except discord.DiscordException:
            log.exception("Couldn't post a check")
            self.problem = "I couldn't post the result here. Check my permissions in this channel."
        except Exception:
            log.exception("A check failed")
            self.problem = "Something went wrong on my side. Try again."
        self.refresh()
        await interaction.edit_original_response(embed=self.embed(note), view=self)


def log_lines(db, rows) -> list[str]:
    """The moderators' list. ⚠️ is the day's puzzle, and 🚨 is the day's puzzle and then a pile that came out of the check."""
    out = []
    for r in rows:
        when = f"<t:{r['at']}:R>"
        what = "checked a pile" if r["pile"] else "asked for the best pile"
        line = f"{when} <@{r['user_id']}> {what}"
        if r["date"]:
            piles = [json.loads(p) for p in (r["pile"], r["best"]) if p]
            sent = next((s for s in db.piles_after(r["guild_id"], r["date"], r["user_id"], r["at"]) if json.loads(s["pile"]) in piles), None)
            line = f"🚨 {line} on the **{r['date']}** puzzle, then sent that pile as **#{sent['id']}**" if sent else f"⚠️ {line} on the **{r['date']}** puzzle"
        else:
            line = f"▫️ {line} vs {json.loads(r['spec'])['opp_deck'] or 'an unknown deck'}"
        out.append(line)
    return out
