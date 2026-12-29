"""The Discord side: daily post, pile threads, buttons, slash commands."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from datetime import datetime, timedelta, timezone

import discord
from discord import app_commands
from discord.ext import commands, tasks

from . import compiled, engine, metagame, odds, practice, puzzles, scoring, scryfall, solver
from .claude_client import ClaudeHelper
from .config import Config
from .db import Database
from .service import ADMIN_ONLY, Game, GameError, result_text

log = logging.getLogger(__name__)

STATUS_COLORS = {
    scoring.PENDING: discord.Color.light_grey(),
    scoring.ACCEPTED: discord.Color.green(),
    scoring.REJECTED: discord.Color.red(),
}
STATUS_LABELS = {
    scoring.PENDING: "Waiting for a moderator",
    scoring.ACCEPTED: "Accepted",
    scoring.REJECTED: "Rejected",
}

# Permissions the bot needs in the puzzle channel; used for the invite link.
BOT_PERMISSIONS = discord.Permissions(
    view_channel=True,
    send_messages=True,
    embed_links=True,
    read_message_history=True,
    create_public_threads=True,
    send_messages_in_threads=True,
)


BETTER_SECONDS = 20.0  # how long to look for a higher-scoring pile after each submit
PUZZLE_VET_SECONDS = 30.0  # how long the solver looks for a winning pile on each new Claude board
BACKUPS = 7  # daily copies of the database to keep
ARCHIVED = 50083  # Discord's error for touching a thread that has gone quiet and been archived


def missing_permissions(have: discord.Permissions) -> list[str]:
    """What the bot still needs in the puzzle channel, in the words Discord's settings use."""
    return [name.replace("_", " ").title() for name, needed in BOT_PERMISSIONS if needed and not getattr(have, name)]


def _clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def spoiler(text: str, limit: int = 1000) -> str:
    """Hide text behind Discord's spoiler tag, so answers don't spoil the day's puzzle.
    Works in message text and embed field values and descriptions (not titles or field names).
    A player's own '||' is broken up so it can't end the spoiler early."""
    return f"||{_clip(text.replace('||', '| |'), limit - 4)}||" if text else text


# --- embeds ---------------------------------------------------------------

WHEN = {  # the board's timing in a few words. Anything else is shown as it's written
    "Your first main phase. You have already played a land this turn.": "Your main phase, **land already played**",
    "Your first main phase. Your land drop for the turn is still available.": "Your main phase, **you can still play a land**",
    "Your opponent's end step. You'll untap, draw a card and play a land if you have one.": "**Their end step.** You untap and draw next",
    "Your upkeep, before your draw step.": "**Your upkeep.** You draw next",
}


def _short(card: str) -> str:
    """"Chrome Mox (imprinting Dark Ritual)" as "Chrome Mox (black)"."""
    return f"Chrome Mox ({solver.MOXES[card]})" if card in solver.MOXES else card


def _cards(cards: list | None) -> str:
    """Cards on one line, with copies counted: "2 Watery Grave, Swamp"."""
    counts: dict[str, int] = {}
    for c in cards or []:
        if not c.startswith("No "):
            counts[_short(c)] = counts.get(_short(c), 0) + 1
    return ", ".join(f"{n} {c}" if n > 1 else c for c, n in counts.items())


def you_text(board: dict) -> str:
    """Your side in a few labelled lines, leaving out whatever is empty."""
    rows = [("Hand", f"**{_cards(board.get('hand')) or 'empty'}**"), ("Untapped", _cards(board.get("battlefield")) or "nothing"),
            ("Tapped", _cards(board.get("tapped"))), ("Graveyard", _cards([c for c in board.get("graveyard") or [] if c != "Doomsday"]))]
    return "\n".join(f"{k}: {v}" for k, v in rows if v)


def they_text(board: dict) -> str:
    """Their side the same way. What a card does goes right under it."""
    d = board.get("opponent_detail") or {}
    does = dict(n.split(": ", 1) for n in d.get("notes") or [] if ": " in n)
    explain = lambda cards: "".join(f"\n> *{c.split(' (')[0]}: {does.pop(c)}*" for c in dict.fromkeys(cards) if c in does)
    held, hand = d.get("holding"), d.get("hand")
    rows = [f"In play: **{_cards(d.get('in_play')) or 'nothing that matters'}**" + explain(d.get("in_play") or [])]
    if held:
        rest = f" and {hand - 1} unknown" if hand and hand > 1 else ""
        rows.append(f"In hand: **{held}**{rest}" + explain([held]))
    elif hand is not None:
        rows.append(f"In hand: {hand} unknown" if hand else "In hand: nothing")
    rows.append(f"Lands: {d.get('lands', 0)} ({d.get('untapped', 0)} untapped)")
    return "\n".join(rows + [f"> *{c}: {t}*" for c, t in does.items()])


def danger_text(board: dict) -> str:
    """What giving them a turn costs."""
    dead = engine.danger(board)["dead"]
    return "You're dead after 1 turn **{}%** of the time, and after 2 turns **{}%**.".format(*dead) if dead else ""


MIGHT = {  # what each unseen card does to you, for the dropdown under the board
    "Force of Will": "Counters any spell for free by exiling a blue card",
    "Daze": "Counters a spell unless you pay 1. Free if they return an Island",
    "Force of Negation": "Counters a noncreature spell, free on your turn. Can't hit a cast Oracle",
    "Spell Pierce": "Counters a noncreature spell unless you pay 2",
    "Flusterstorm": "Counters an instant or sorcery unless you pay 1 for each copy",
    "Stern Scolding": "Counters Oracle when you cast it. Unearth gets around it",
    "Stifle": "Counters Oracle's trigger",
    "Consign to Memory": "Counters Oracle's trigger",
    "Surgical Extraction": "Exiles a card from your graveyard, and every other copy",
    "Faerie Macabre": "Exiles two cards from your graveyard. Force can't stop it",
    "Endurance": "Puts your graveyard on the bottom of your library",
    "Brain Freeze": "Mills your pile",
    "Kill": "Kills Oracle in response to its trigger, so your library needs to be empty",
    "Exile": "Exiles Oracle in response to its trigger, so your library needs to be empty",
    "Bounce": "Returns Oracle to your hand in response to its trigger",
    "Orcish Bowmasters": "Deals 1 damage for each extra card you draw",
    "Strip Mine": "Destroys one of your lands",
    "Ragavan": "Hits you for 2 and exiles the top card of your library",
    "Discard": "Takes a card from your hand",
    "Reanimate": "Brings back a big creature",
    "Chalice of the Void": "Counters every spell of one mana value, often your one-drops",
    "Blood Moon": "Turns your nonbasic lands into Mountains",
    "Harbinger of the Seas": "Turns your nonbasic lands into Islands",
    "Thalia, Guardian of Thraben": "Your noncreature spells cost 1 more",
    "Dauthi Voidwalker": "Exiles cards that would go to your graveyard",
    "Containment Priest": "Exiles Oracle if you Unearth it",
    "Disruptor Flute": "Names a card, which then costs 3 more",
    "Anointed Peacekeeper": "Looks at your hand and makes a card cost 2 more",
    "Sheoldred, the Apocalypse": "You lose 2 life for each card you draw",
    "Graveyard artifact": "Exiles your graveyard",
}


def might_options(board: dict) -> list[discord.SelectOption]:
    """The dropdown's rows: each unseen card with its chance, and what it does to you."""
    d = engine.danger(board)
    theirs = odds.counts(metagame.deck_named(board["opponent_deck"]), bool(board.get("postboard"))) if metagame.deck_named(board.get("opponent_deck")) else {}
    out = []
    for kind, (say, percent) in list(zip(d["kinds"], d["cards"]))[:25]:
        which = [c for c in odds.THREATS.get(kind, {}) if c in theirs]
        such = f"{', '.join(which[:3])}. " if which and which != [kind] and which != [say] else ""
        out.append(discord.SelectOption(label=f"{percent}% · {say[:1].upper() + say[1:]}", value=kind, description=_clip(such + MIGHT.get(kind, ""), 100) or None))
    return out


class MightSelect(discord.ui.DynamicItem[discord.ui.Select], template=r"dd:might"):
    """The "what they might have" dropdown. Opening it shows everything; picking a row only repeats it to whoever picked.
    It keeps working after a restart, because the message itself holds the rows."""

    def __init__(self, options: list[discord.SelectOption]):
        super().__init__(discord.ui.Select(placeholder=f"What they might have next turn ({len(options)})", options=options, custom_id="dd:might"))

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Select, match: re.Match[str], /):
        return cls(item.options)

    async def callback(self, interaction: discord.Interaction) -> None:
        kind = (interaction.data or {}).get("values", [""])[0]
        row = next((o for o in self.item.options if o.value == kind), None)
        text = f"**{row.label}**\n{row.description or ''}" if row else MIGHT.get(kind, "I don't know that card.")
        await interaction.response.send_message(text, ephemeral=True)


def board_view(board: dict) -> discord.ui.View:
    """What goes under a board: the dropdown, if there's anything to list."""
    view = discord.ui.View(timeout=None)
    options = might_options(board)
    if options:
        view.add_item(MightSelect(options))
    return view


def puzzle_embed(puzzle: dict, date: str, recap: str | None = None, key_card: dict | None = None) -> discord.Embed:
    """A board as a Discord embed that reads at a glance (Liam): you, them, and what a turn costs you. Everything else is small."""
    try:
        day = f"{datetime.strptime(date, '%Y-%m-%d'):%A, %b} {int(date[-2:])}"
    except ValueError:
        day = puzzle["title"]
    d = puzzle.get("opponent_detail") or {}
    storm = f" · Storm {puzzle['storm']}" if puzzle.get("storm") else ""
    embed = discord.Embed(
        title=_clip(f"{day} · vs {puzzle.get('opponent_deck') or 'an unknown deck'}", 250),
        description=_clip("### Which five cards win?\n"
                          f"{WHEN.get(puzzle['timing'], puzzle['timing'])}{storm}\n"
                          + ("**Post-board:** sideboard cards are allowed" if puzzle.get("postboard") else "**Game 1:** main deck only"), 4000),
        color=discord.Color.dark_purple(),
    )
    embed.add_field(name=f"🔮 You · {puzzle['life']} life", value=_clip(you_text(puzzle), 1000), inline=False)
    embed.add_field(name=f"⚔️ Them · {d.get('life', '?')} life", value=_clip(they_text(puzzle), 1000), inline=False)
    danger = danger_text(puzzle)
    if danger:
        embed.add_field(name="⏳ If you pass the turn", value=_clip(danger, 1000), inline=False)
    if puzzle.get("twist"):
        embed.add_field(name="Twist", value=_clip(puzzle["twist"], 1000), inline=False)
    if recap:
        embed.add_field(name="🏆 Last week's race", value=_clip(recap, 1000), inline=False)
    info = metagame.credit_info(puzzle.get("opponent_deck"))
    if info:
        by = f" by {info['author']}" if info["author"] else ""
        embed.add_field(name="\u200b", value=f"-# [Their list]({info['list']}){by} · {info['tier']} tier on [{info['source_name']}]({info['source']})", inline=False)
    if key_card and key_card.get("image"):
        embed.set_thumbnail(url=key_card["image"])
    if day != puzzle["title"]:
        embed.set_footer(text="Answer with /pile")
    return embed


RULES_ICON = {engine.WORKS: "✅", engine.FAILS: "❌", engine.UNSURE: "❔"}


def rules_fields(result: dict | None, step_limit: int = 1000) -> list[tuple[str, str]]:
    """The rules check as embed fields: the verdict, the score and how it was worked out, then the steps."""
    if not result:
        return [("Rules check", "Not checked.")]
    out = [("Rules check", f"{RULES_ICON[result['verdict']]} {engine.short(result)}")]
    score = result.get("score")
    if score:
        out.append(("Score", "\n".join(engine.breakdown(score)) + f"\n**= {score['total']}/{score.get('max', engine.MAX_SCORE)}**"
                    + (f"\n{engine.beats_text(score)}" if score.get("beats") else "")))
    lines = result["steps"] + [f"Note: {n}" for n in result["notes"]]
    if lines:
        text = ""
        for line in lines:
            if len(text) + len(line) + 1 > step_limit - 40:
                text += "\n… see /dd rules for every step"
                break
            text += ("\n" if text else "") + line
        out.append(("Steps", text))
    return out


DECIDED_LABELS = {"engine": " by the rules check", "admin": " by a moderator", "vote": " by vote"}


def submission_embed(sub, rules: dict | None = None, appeals: list | tuple = ()) -> discord.Embed:
    pile = Game.pile_of(sub)
    status = sub["status"]
    label = STATUS_LABELS[status]
    if status != scoring.PENDING and sub["decided_by"]:
        label += DECIDED_LABELS.get(sub["decided_by"], "")
    embed = discord.Embed(
        title=f"Pile #{sub['id']} · {label}",
        color=STATUS_COLORS[status],
    )
    # Everything that could give the answer away is spoiler tagged (Liam: the puzzle post stays open,
    # every response is spoilered).
    embed.add_field(name="Pile (top to bottom)", value=spoiler("\n".join(f"{i}. {c}" for i, c in enumerate(pile, 1))), inline=False)
    if sub["line"]:
        embed.add_field(name="How it wins", value=spoiler(sub["line"]), inline=False)
    if rules:
        for name, value in rules_fields(rules, 900):
            embed.add_field(name=name, value=spoiler(value), inline=False)
    if appeals:
        embed.add_field(name=f"Appeals ({len(appeals)}), waiting for a moderator",
                        value=spoiler("\n".join(f"<@{a['user_id']}>: {a['reason']}" for a in appeals)), inline=False)
    embed.add_field(name="Submitted by", value=f"<@{sub['author_id']}>", inline=True)
    embed.set_footer(text=f"Pile #{sub['id']} · puzzle {sub['date']}")
    return embed


def better_embed(sid: int, found: dict) -> discord.Embed:
    """The rules check's higher-scoring pile, posted under a player's pile, spoiler tagged."""
    pile = "\n".join(f"{i}. {c}" for i, c in enumerate(found["pile"], 1))
    points = "\n".join(engine.breakdown(found["score"])) + f"\n= {found['score']['total']}/{found['score'].get('max', engine.MAX_SCORE)}"
    embed = discord.Embed(title=f"The rules check found a higher-scoring pile than #{sid}", color=discord.Color.dark_teal())
    embed.add_field(name="Pile (top to bottom)", value=spoiler(pile), inline=False)
    embed.add_field(name="Score", value=spoiler(f"{points} (pile #{sid}: {found['yours']}/{found['score'].get('max', engine.MAX_SCORE)})"), inline=False)
    embed.add_field(name="Steps", value=spoiler("\n".join(found["steps"])), inline=False)
    embed.set_footer(text="A hint only: it doesn't change this pile's result.")
    return embed


def check_embed(sid: int, result: dict) -> discord.Embed:
    verdict = result.get("verdict", "unsure")
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(result.get("steps", []), 1)) or "No steps returned."
    embed = discord.Embed(
        title=f"Claude's walkthrough of pile #{sid}",
        description=spoiler(f"Verdict: {verdict}\n\n{steps}", 4000),
        color=discord.Color.gold(),  # the colour would give the verdict away
    )
    concerns = result.get("concerns") or []
    if concerns:
        embed.add_field(name="Things to double-check", value=spoiler("\n".join(f"• {c}" for c in concerns)), inline=False)
    embed.set_footer(text="Advisory only. Claude can get Doomsday rules wrong; the rules check and the moderators decide.")
    return embed


# --- buttons -----------------------------------------------------------------

class PileButton(
    discord.ui.DynamicItem[discord.ui.Button],
    template=r"dd:(?P<action>yes|no|appeal|approve|reject|ask):(?P<sid>[0-9]+)",
):
    """One button on a pile message. The custom_id holds the action and pile id,
    so buttons keep working after the bot restarts."""

    STYLES = {
        "yes": ("Works", "✅", discord.ButtonStyle.success),        # old pile messages from the voting days
        "no": ("Doesn't work", "❌", discord.ButtonStyle.danger),
        "appeal": ("Appeal", "📣", discord.ButtonStyle.primary),
        "approve": ("Admin: accept", "🛡️", discord.ButtonStyle.secondary),
        "reject": ("Admin: reject", "🛡️", discord.ButtonStyle.secondary),
        "ask": ("Ask Claude", "🤖", discord.ButtonStyle.primary),
    }

    def __init__(self, action: str, sid: int, disabled: bool = False):
        label, emoji, style = self.STYLES[action]
        super().__init__(
            discord.ui.Button(label=label, emoji=emoji, style=style, custom_id=f"dd:{action}:{sid}", disabled=disabled)
        )
        self.action = action
        self.sid = sid

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match: re.Match[str], /):
        return cls(match["action"], int(match["sid"]))

    async def callback(self, interaction: discord.Interaction) -> None:
        bot: DoomsdayBot = interaction.client  # type: ignore[assignment]
        await bot.handle_button(interaction, self.action, self.sid)


def pile_view(bot: "DoomsdayBot", sub) -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    sid = int(sub["id"])
    view.add_item(PileButton("appeal", sid, disabled=sub["status"] == scoring.PENDING))
    view.add_item(PileButton("approve", sid))
    view.add_item(PileButton("reject", sid))
    if bot.claude and bot.cfg.claude_checks:
        view.add_item(PileButton("ask", sid))
    return view


class AppealModal(discord.ui.Modal, title="Appeal the rules check"):
    reason = discord.ui.TextInput(
        label="What did the rules check get wrong?",
        style=discord.TextStyle.paragraph,
        placeholder="For example: it misses that Daze can be paid for with the untapped Watery Grave.",
        required=False,
        max_length=500,
    )

    def __init__(self, bot: "DoomsdayBot", sid: int):
        super().__init__()
        self.bot, self.sid = bot, sid

    async def on_submit(self, interaction: discord.Interaction) -> None:
        await self.bot.handle_appeal(interaction, self.sid, str(self.reason.value or ""))


# --- the bot -------------------------------------------------------------------

class DoomsdayBot(commands.Bot):
    def __init__(self, cfg: Config):
        super().__init__(command_prefix=commands.when_mentioned, intents=discord.Intents.default())
        self.cfg = cfg
        compiled.REST = 1.0  # searches take turns with everything else, so buttons and autocomplete stay quick on a small server
        self.db = Database(cfg.db_path)
        self.game = Game(self.db, cfg)
        self.claude = ClaudeHelper(cfg.anthropic_api_key, cfg.claude_model, cfg.claude_effort) if cfg.claude_enabled else None
        self.scryfall = scryfall.Scryfall()
        self._tending = False
        self._tasks: set[asyncio.Task] = set()  # kept here so Python doesn't drop them half done
        self.judging = asyncio.Lock()  # one pile, ruling or recount at a time: they rewrite the day's points
        self.checking = asyncio.Lock()  # one /dd check at a time
        self.posting = asyncio.Lock()  # so two triggers at once can't both post the day's board

    def card_suggestions(self, interaction: discord.Interaction, current: str) -> list[str]:
        """Legal cards for today's board matching what's typed, counting copies already picked in the
        other card options. Same rules as the website's card grid (engine.pile_choices)."""
        post = self.db.latest_post(interaction.guild_id) if interaction.guild_id else None
        board = self.db.get_puzzle(post["date"]) if post else {}
        ns = interaction.namespace
        focused = next((o.get("name") for o in (interaction.data or {}).get("options", []) if o.get("focused")), None)
        chosen = [getattr(ns, f"card{i}", None) for i in range(1, 6) if f"card{i}" != focused]
        return engine.suggest(board or {}, current, [c for c in chosen if c], limit=25)

    async def key_card(self, puzzle: dict) -> dict | None:
        """The opponent's most important card on the board, from Scryfall, for the post's picture."""
        detail = puzzle.get("opponent_detail") or {}
        name = detail.get("holding") or (detail.get("in_play") or [None])[0]
        return await self.scryfall.card(name) if name else None

    async def close(self) -> None:
        await self.scryfall.close()
        await super().close()

    async def setup_hook(self) -> None:
        if await asyncio.to_thread(self.game.recount_if_scoring_changed):
            log.info("The scoring changed since the last start, so every saved pile's points were counted again")
        self.add_dynamic_items(PileButton, MightSelect)
        self.tree.error(self.on_command_error_reply)
        await self.add_cog(DoomsdayCog(self))
        if self.cfg.guild_ids:
            for gid in self.cfg.guild_ids:
                guild = discord.Object(id=gid)
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
            log.info("Slash commands synced to %d server(s)", len(self.cfg.guild_ids))
        else:
            await self.tree.sync()
            log.info("Slash commands synced globally (may take up to an hour to show)")

    async def on_command_error_reply(self, interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
        """Without this, a command that breaks only says "The application did not respond"."""
        log.error("/%s failed", interaction.command.qualified_name if interaction.command else "?", exc_info=error)
        if interaction.type is discord.InteractionType.autocomplete:
            return
        text = "Something went wrong on my side. Try again, and tell a moderator if it keeps happening."
        try:
            await (interaction.followup.send if interaction.response.is_done() else interaction.response.send_message)(text, ephemeral=True)
        except discord.DiscordException:
            pass

    async def on_ready(self) -> None:
        log.info("Logged in as %s", self.user)
        if self.application_id:
            url = discord.utils.oauth_url(
                self.application_id, permissions=BOT_PERMISSIONS, scopes=("bot", "applications.commands")
            )
            log.info("Invite link: %s", url)
        await self.post_all_if_due()

    # --- admin check ---------------------------------------------------
    def is_admin(self, member: discord.abc.User | discord.Member | None, guild_id: int | None) -> bool:
        if not isinstance(member, discord.Member) or guild_id is None:
            return False
        if member.guild_permissions.manage_guild:
            return True
        settings = self.db.get_guild(guild_id)
        role_ids = {r.id for r in member.roles}
        if settings and settings["admin_role_id"] and int(settings["admin_role_id"]) in role_ids:
            return True
        return bool(self.cfg.admin_role_id and self.cfg.admin_role_id in role_ids)

    # --- daily puzzle ----------------------------------------------------
    async def puzzle_for(self, date: str) -> dict:
        stored = self.db.get_puzzle(date)
        if stored and puzzles.is_valid(stored):
            return stored
        # Claude's boards come from the weekly batch queue, already checked by the solver.
        # With no key, or an empty queue, the built-in generator makes the day's board.
        puzzle, source = self.db.take_queued(date), "claude-batch"
        if puzzle is None:
            puzzle, source = await asyncio.to_thread(puzzles.deal, date, self.cfg.format), "generator"
        self.db.save_puzzle(date, puzzle, source)
        log.info("Puzzle for %s made by %s", date, source)
        task = asyncio.get_running_loop().create_task(self.tend_queue())  # top up if that left the queue low
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return puzzle

    # --- weekly puzzle batches -------------------------------------------
    async def tend_queue(self, force: int = 0) -> str:
        """Keep the queue of Claude boards topped up. Collects a finished batch (keeping only boards
        the solver can win), and starts a new batch when the queue is low, or when `force` asks
        for that many boards now. Returns a line saying what happened, for /dd batch."""
        if not (self.claude and self.cfg.claude_generate_puzzles):
            return "Claude boards are off (no ANTHROPIC_API_KEY, or CLAUDE_GENERATE_PUZZLES=false)."
        if self._tending:
            return "A batch check is already running."
        self._tending = True
        try:
            running = self.db.running_batch()
            if running:
                results = await self.claude.batch_results(running["batch_id"])
                if results is None:
                    age = datetime.now(timezone.utc) - datetime.fromisoformat(running["created_at"])
                    if age > timedelta(hours=26):  # batches end within 24 hours
                        self.db.finish_batch(running["batch_id"], "failed", 0)
                        log.warning("Puzzle batch %s never finished; dropped it", running["batch_id"])
                    else:
                        return f"A batch of {running['requested']} boards is still being written."
                else:
                    kept = await asyncio.to_thread(self._vet_batch, running["batch_id"], results)
                    self.db.finish_batch(running["batch_id"], "done", kept)
                    log.info("Puzzle batch %s: kept %d of %d", running["batch_id"], kept, len(results))
            waiting = len(self.db.queued())
            want = force or (self.cfg.puzzle_batch_size if waiting < self.cfg.puzzle_queue_low else 0)
            if not want or self.db.running_batch():
                return f"{waiting} boards are waiting in the queue."
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
            keys = [f"batch-{stamp}-{i}" for i in range(want)]
            started = await self.claude.start_puzzle_batch(keys, self.cfg.format)
            if started is None:
                return "Couldn't start a batch just now. The built-in boards cover any gap."
            self.db.add_batch(started[0], want)
            return f"Started a batch of {want} boards. They're usually ready within an hour, then checked by Doomfish."
        finally:
            self._tending = False

    def _vet_batch(self, batch_id: str, results: dict[str, dict | None]) -> int:
        """Keep each board the solver has a good enough pile for, with that pile (runs in a worker thread)."""
        kept = 0
        for key, answer in results.items():
            example = puzzles.generate(key, self.cfg.format)  # the same starting board the request used
            board = self.claude.finish_puzzle(answer, example, key, self.cfg.format)
            if board is None:
                continue
            found = solver.find_answer(board, PUZZLE_VET_SECONDS)
            if found is None or found["score"] < puzzles.LEAST:
                continue
            self.db.queue_puzzle(board, found, batch_id)
            kept += 1
        return kept

    def weekly_recap(self, guild_id: int, now: datetime) -> str | None:
        local = now.astimezone(self.cfg.tz)
        if local.weekday() != 0:  # only on Mondays
            return None
        start, end = self.game.last_week_range(now)
        top = self.db.leaderboard_between(guild_id, start, end, limit=3)
        if not top:
            return None
        medals = ["🥇", "🥈", "🥉"]
        return "\n".join(f"{medals[i]} <@{uid}> · {pts} pts" for i, (uid, pts) in enumerate(top))

    async def post_daily(self, guild_id: int) -> str:
        """Post today's puzzle in one server, unless it's up already. Returns a short status message."""
        async with self.posting:
            return await self._post_daily(guild_id)

    async def _post_daily(self, guild_id: int) -> str:
        settings = self.db.get_guild(guild_id)
        if settings is None:
            return "This server isn't set up yet. Run /dd setup first."
        now = datetime.now(timezone.utc)
        date = self.game.today(now)
        if self.db.get_post(guild_id, date):
            return f"Today's puzzle ({date}) is already posted."
        channel = self.get_channel(int(settings["channel_id"]))
        if channel is None:
            try:
                channel = await self.fetch_channel(int(settings["channel_id"]))
            except discord.DiscordException:
                return "I can't see the puzzle channel. Check my permissions or run /dd setup again."
        if not isinstance(channel, discord.TextChannel):
            return "The puzzle channel must be a normal text channel."
        puzzle = await self.puzzle_for(date)
        role = settings["ping_role_id"]
        message = await channel.send(
            content=f"<@&{role}> Today's puzzle is up." if role else None,
            embed=puzzle_embed(puzzle, date, self.weekly_recap(guild_id, now), await self.key_card(puzzle)),
            view=board_view(puzzle),
            allowed_mentions=discord.AllowedMentions(roles=[discord.Object(id=role)] if role else False, users=False, everyone=False),
        )
        try:
            thread = await message.create_thread(name=f"Piles for {date}", auto_archive_duration=1440)
        except discord.DiscordException:  # without a thread there's nowhere for piles to go: take it back, or it'd be posted again every time
            await message.delete()
            return "I couldn't open a thread for the piles. Check that I have Create Public Threads there."
        self.db.save_post(guild_id, date, message.id, thread.id)
        await thread.send("Send your pile with **/pile** here. The rules check decides it. If it gets one wrong, tap Appeal under the pile.")
        return f"Posted the puzzle for {date}."

    async def repost(self, guild_id: int, ping: bool = False) -> str:
        """Post the current puzzle's message again and take the old one down. The puzzle, its thread, the piles and the points stay as they are."""
        async with self.posting:
            settings, post = self.db.get_guild(guild_id), self.db.latest_post(guild_id)
            if settings is None or post is None:
                return "There's no puzzle to repost yet. Use /dd post_now."
            puzzle = self.db.get_puzzle(post["date"])
            channel = self.get_channel(int(settings["channel_id"])) or await self.fetch_channel(int(settings["channel_id"]))
            role = settings["ping_role_id"] if ping else None
            message = await channel.send(  # the new one first, so there's always one up
                content=(f"<@&{role}> " if role else "") + f"Piles go in <#{post['thread_id']}>",
                embed=puzzle_embed(puzzle, post["date"], None, await self.key_card(puzzle)), view=board_view(puzzle),
                allowed_mentions=discord.AllowedMentions(roles=[discord.Object(id=role)] if role else False, users=False, everyone=False))
            self.db.save_post(guild_id, post["date"], message.id, int(post["thread_id"]))
            try:  # the thread hangs off its first message, but it stays when that's gone
                thread = self.get_channel(int(post["thread_id"])) or await self.fetch_channel(int(post["thread_id"]))
                home = getattr(thread, "parent", None) or channel  # /dd setup may have moved the puzzles since
                await home.get_partial_message(int(post["message_id"])).delete()
            except discord.NotFound:
                pass
            except discord.DiscordException:
                log.warning("Couldn't delete the old puzzle message", exc_info=True)
                return f"Reposted the puzzle for {post['date']}, but I couldn't delete the old message. You can delete that one yourself."
            return f"Reposted the puzzle for {post['date']}. Its thread, piles and points are the same."

    async def post_all_if_due(self) -> None:
        now = datetime.now(timezone.utc)
        local = now.astimezone(self.cfg.tz)
        if local.time() < self.cfg.post_time:
            return
        for row in self.db.all_guilds():
            try:
                result = await self.post_daily(int(row["guild_id"]))
                log.info("Server %s: %s", row["guild_id"], result)
            except Exception:  # one server's trouble shouldn't cost the others their board
                log.exception("Daily post failed in server %s", row["guild_id"])

    # --- submissions -----------------------------------------------------
    async def handle_submission(self, interaction: discord.Interaction, pile_text: str, line: str) -> None:
        guild_id = interaction.guild_id
        post = self.db.latest_post(guild_id) if guild_id else None
        if post is None:
            await interaction.response.send_message("There's no puzzle posted yet.", ephemeral=True)
            return
        # Discord drops a command that isn't answered in 3 seconds, and a hard pile can take longer than that to check
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            async with self.judging:
                sid, _ = await asyncio.to_thread(self.game.submit, guild_id, post["date"], interaction.user.id, pile_text, line)
        except GameError as e:
            await interaction.followup.send(str(e), ephemeral=True)
            return
        sub = self.db.get_submission(sid)
        rules = await asyncio.to_thread(self.game.rules_check, sid)
        try:
            thread = self.get_channel(int(post["thread_id"])) or await self.fetch_channel(int(post["thread_id"]))
            message = await thread.send(
                content=f"New pile from {interaction.user.mention}",
                embed=submission_embed(sub, rules),
                view=pile_view(self, sub),
                allowed_mentions=discord.AllowedMentions.none(),
            )
        except discord.DiscordException:
            log.exception("Couldn't post pile #%s in its thread", sid)
            await interaction.followup.send(
                f"Pile #{sid} is saved and scored, but I couldn't post it in the day's thread. An admin can check my permissions there.", ephemeral=True)
            return
        self.db.set_submission_message(sid, thread.id, message.id)
        sub = self.db.get_submission(sid)
        if sub["status"] == scoring.PENDING:
            await interaction.followup.send(
                f"Pile #{sid} is posted. The rules check can't tell whether it works, so a moderator will decide: {message.jump_url}",
                ephemeral=True)
            text, mentions = self.mod_ping(interaction.guild)
            await message.reply(f"{text} pile #{sid} needs a moderator: the rules check can't tell. "
                                f"{spoiler(engine.short(rules) if rules else 'No check result.')}", allowed_mentions=mentions)
        else:
            verdict = "accepted" if sub["status"] == scoring.ACCEPTED else "rejected"
            await interaction.followup.send(
                f"Pile #{sid} is posted, and the rules check {verdict} it. If you think it got it wrong, tap Appeal: {message.jump_url}",
                ephemeral=True)
        found = await asyncio.to_thread(self.game.better_line, sid, BETTER_SECONDS)
        if found:
            await message.reply(embed=better_embed(sid, found), allowed_mentions=discord.AllowedMentions.none())

    async def refresh_pile_message(self, sid: int, message: discord.Message | None = None) -> None:
        sub = self.db.get_submission(sid)
        if sub is None or not sub["message_id"]:
            return
        rules = await asyncio.to_thread(self.game.rules_check, sid)
        embed = submission_embed(sub, rules, self.db.open_appeals(sid))
        if message is None:
            try:
                channel = self.get_channel(int(sub["channel_id"])) or await self.fetch_channel(int(sub["channel_id"]))
                message = await channel.fetch_message(int(sub["message_id"]))
            except discord.DiscordException:
                log.warning("Couldn't find the message for pile #%s", sid)
                return
        try:
            await self.edit_even_archived(message, embed=embed, view=pile_view(self, sub))
        except discord.DiscordException:
            log.warning("Couldn't update the message for pile #%s", sid, exc_info=True)

    @staticmethod
    async def edit_even_archived(message: discord.Message, **changes) -> None:
        """Edit a message. The day's thread is archived after a day without posts, and has to be opened again first."""
        try:
            await message.edit(**changes)
        except discord.HTTPException as e:
            if e.code != ARCHIVED or not isinstance(message.channel, discord.Thread):
                raise
            await message.channel.edit(archived=False)
            await message.edit(**changes)

    async def announce(self, sub, text: str) -> None:
        try:
            channel = self.get_channel(int(sub["channel_id"])) or await self.fetch_channel(int(sub["channel_id"]))
            await channel.send(text, allowed_mentions=discord.AllowedMentions(users=True))
        except discord.DiscordException:
            log.warning("Couldn't announce result for pile #%s", sub["id"])

    def _result_text(self, sub) -> str:
        return result_text(sub, f"<@{sub['author_id']}>")

    def mod_ping(self, guild: discord.Guild | None) -> tuple[str, discord.AllowedMentions]:
        """Who to ping for appeals and piles the check can't decide: the moderator role from /dd setup
        (or ADMIN_ROLE_ID in .env), else the server owner. Nothing is hardcoded."""
        settings = self.db.get_guild(guild.id) if guild else None
        role_id = (settings["admin_role_id"] if settings and settings["admin_role_id"] else None) or self.cfg.admin_role_id
        if role_id:
            return f"<@&{int(role_id)}>", discord.AllowedMentions(roles=[discord.Object(id=int(role_id))], users=False, everyone=False)
        if guild and guild.owner_id:
            return f"<@{guild.owner_id}>", discord.AllowedMentions(users=[discord.Object(id=guild.owner_id)], roles=False, everyone=False)
        return "Moderators:", discord.AllowedMentions.none()

    async def handle_appeal(self, interaction: discord.Interaction, sid: int, reason: str) -> None:
        sub = self.db.get_submission(sid)
        if sub is None or sub["guild_id"] != interaction.guild_id:
            await interaction.response.send_message("I can't find that pile.", ephemeral=True)
            return
        try:
            self.game.appeal(sid, interaction.user.id, reason)
        except GameError as e:
            await interaction.response.send_message(str(e), ephemeral=True)
            return
        await interaction.response.send_message("Appeal sent. A moderator will take a look.", ephemeral=True)
        await self.refresh_pile_message(sid)
        text, mentions = self.mod_ping(interaction.guild)
        try:
            channel = self.get_channel(int(sub["channel_id"])) or await self.fetch_channel(int(sub["channel_id"]))
            target = await channel.fetch_message(int(sub["message_id"]))
            await target.reply(f"{text} appeal on pile #{sid} from {interaction.user.mention}: "
                               f"{spoiler(self.db.open_appeals(sid)[-1]['reason'] if self.db.open_appeals(sid) else reason)}",
                               allowed_mentions=mentions)
        except discord.DiscordException:
            log.warning("Couldn't post the appeal for pile #%s", sid)

    # --- buttons -----------------------------------------------------------
    async def handle_button(self, interaction: discord.Interaction, action: str, sid: int) -> None:
        if action in ("yes", "no"):  # buttons left on old pile messages
            await interaction.response.send_message(
                "Voting is gone: the rules check decides piles now. If you think it got one wrong, use Appeal.", ephemeral=True)
            return

        if action == "appeal":
            await interaction.response.send_modal(AppealModal(self, sid))
            return

        if action in ("approve", "reject"):
            if not self.is_admin(interaction.user, interaction.guild_id):
                await interaction.response.send_message(ADMIN_ONLY, ephemeral=True)
                return
            verdict = scoring.ACCEPTED if action == "approve" else scoring.REJECTED
            await interaction.response.defer()
            try:
                async with self.judging:
                    await asyncio.to_thread(self.game.admin_rule, sid, verdict, interaction.guild_id)
            except GameError as e:
                await interaction.followup.send(str(e), ephemeral=True)
                return
            await self.refresh_pile_message(sid, interaction.message)
            sub = self.db.get_submission(sid)
            await self.announce(sub, self._result_text(sub))
            return

        if action == "ask":
            await self.run_check(interaction, sid)

    async def run_check(self, interaction: discord.Interaction, sid: int) -> None:
        sub = self.db.get_submission(sid)
        if sub is None or sub["guild_id"] != interaction.guild_id:
            await interaction.response.send_message("I can't find that pile.", ephemeral=True)
            return
        if not (self.claude and self.cfg.claude_checks):
            await interaction.response.send_message("Claude checks are turned off on this bot.", ephemeral=True)
            return
        cached = self.db.get_check(sid)
        if cached:
            await interaction.response.send_message(embed=check_embed(sid, cached))
            return
        today = self.game.today()
        if not self.game.check_allowed(sid, today):
            await interaction.response.send_message(
                "Today's Claude checks are used up. They reset tomorrow.", ephemeral=True
            )
            return
        await interaction.response.defer(thinking=True)
        puzzle = self.db.get_puzzle(sub["date"]) or puzzles.generate(sub["date"], self.cfg.format)
        result = await self.claude.check_pile(puzzle, Game.pile_of(sub), sub["line"])
        if result is None:
            await interaction.followup.send("Claude couldn't check this pile right now. Try again later.")
            return
        self.db.save_check(sid, today, result)
        await interaction.followup.send(embed=check_embed(sid, result))


class DoomsdayCog(commands.Cog):
    dd = app_commands.Group(name="dd", description="Daily Doomsday puzzle", guild_only=True)

    def __init__(self, bot: DoomsdayBot):
        self.bot = bot
        self.daily.change_interval(time=bot.cfg.post_time.replace(tzinfo=bot.cfg.tz))
        self.daily.start()

        self.queue_tick.start()
        self.backup.start()

    async def cog_unload(self) -> None:
        self.daily.cancel()
        self.queue_tick.cancel()
        self.backup.cancel()

    @tasks.loop(minutes=30)
    async def queue_tick(self) -> None:
        """Collect a finished puzzle batch, or start the next one when the queue runs low."""
        try:
            await self.bot.tend_queue()
        except Exception:  # never let a batch problem stop the loop
            log.exception("Puzzle queue check failed")

    @queue_tick.before_loop
    async def before_queue_tick(self) -> None:
        await self.bot.wait_until_ready()

    @tasks.loop(hours=24)  # real schedule set in __init__ from POST_TIME
    async def daily(self) -> None:
        await asyncio.sleep(2)  # the timer can wake a moment early, and then today's board wouldn't be due yet
        try:
            await self.bot.post_all_if_due()
        except Exception:  # an error here would stop the daily posts for good
            log.exception("The daily post failed")

    @daily.before_loop
    async def before_daily(self) -> None:
        await self.bot.wait_until_ready()

    @tasks.loop(hours=24)
    async def backup(self) -> None:
        """Copy the database once a day (and at each start), so a bad disk or a mistake costs a day of points at most."""
        try:
            await asyncio.to_thread(self.bot.db.backup, BACKUPS)
        except Exception:
            log.exception("Couldn't back up the database")

    async def _require_admin(self, interaction: discord.Interaction) -> bool:
        if self.bot.is_admin(interaction.user, interaction.guild_id):
            return True
        await interaction.response.send_message(ADMIN_ONLY, ephemeral=True)
        return False

    @app_commands.command(name="pile", description="Submit a Doomsday pile for today's puzzle")
    @app_commands.guild_only()
    @app_commands.describe(
        card1="Top card of your library (start typing, then pick)", card2="Second card", card3="Third card",
        card4="Fourth card", card5="Bottom card", line="How the pile wins (optional)",
    )
    async def pile(self, interaction: discord.Interaction, card1: str, card2: str, card3: str, card4: str, card5: str,
                   line: str | None = None) -> None:
        # The cards are required so that Discord shows all five boxes at once. It hides optional ones, and then nobody finds the autocomplete.
        await self.bot.handle_submission(interaction, "\n".join((card1, card2, card3, card4, card5)), line or "")

    @pile.autocomplete("card1")
    @pile.autocomplete("card2")
    @pile.autocomplete("card3")
    @pile.autocomplete("card4")
    @pile.autocomplete("card5")
    async def pile_card_autocomplete(self, interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
        return [app_commands.Choice(name=c, value=c) for c in self.bot.card_suggestions(interaction, current)]

    @dd.command(name="setup", description="Admin: choose the channel for daily puzzles")
    @app_commands.describe(channel="Where the daily puzzle goes", admin_role="Optional role that can rule on piles",
                           ping_role="Optional role to ping when the day's puzzle goes up")
    async def setup(self, interaction: discord.Interaction, channel: discord.TextChannel, admin_role: discord.Role | None = None,
                    ping_role: discord.Role | None = None) -> None:
        if not await self._require_admin(interaction):
            return
        have = channel.permissions_for(interaction.guild.me)
        lacking = missing_permissions(have)
        if lacking:
            await interaction.response.send_message(
                f"Not set up yet. In {channel.mention} I still need: {', '.join(lacking)}. "
                "Give me those in the channel's settings, under Permissions, and run this again.", ephemeral=True)
            return
        self.bot.db.set_guild(interaction.guild_id, channel.id, admin_role.id if admin_role else None, ping_role.id if ping_role else None)
        quiet = dict.fromkeys(r.mention for r in (admin_role, ping_role) if r and not (r.mentionable or have.mention_everyone))
        await interaction.response.send_message(
            f"Daily puzzles will go to {channel.mention} at {self.bot.cfg.post_time:%H:%M} ({self.bot.cfg.timezone}). "
            + (f"Each one pings {ping_role.mention}. " if ping_role else "")
            + "Use /dd post_now to post today's right away."
            + (f" My pings won't notify {' or '.join(quiet)} until you turn on \"Allow anyone to @mention this role\" in its settings." if quiet else ""),
            ephemeral=True,
        )

    @dd.command(name="post_now", description="Admin: post today's puzzle now if it isn't up yet")
    async def post_now(self, interaction: discord.Interaction) -> None:
        if not await self._require_admin(interaction):
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            result = await self.bot.post_daily(interaction.guild_id)
        except discord.DiscordException as e:
            log.exception("Couldn't post in server %s", interaction.guild_id)
            result = f"Discord wouldn't let me post it: {e}. Check my permissions in the puzzle channel."
        await interaction.followup.send(result, ephemeral=True)

    @dd.command(name="repost", description="Admin: post the current puzzle's message again. The thread, piles and points stay")
    @app_commands.describe(ping="Ping the puzzle role again? Off unless you turn it on")
    async def repost(self, interaction: discord.Interaction, ping: bool = False) -> None:
        if not await self._require_admin(interaction):
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            result = await self.bot.repost(interaction.guild_id, ping)
        except discord.DiscordException as e:
            log.exception("Couldn't repost in server %s", interaction.guild_id)
            result = f"Discord wouldn't let me post it: {e}. Check my permissions in the puzzle channel."
        await interaction.followup.send(result, ephemeral=True)

    @dd.command(name="today", description="Show today's puzzle")
    async def today(self, interaction: discord.Interaction) -> None:
        post = self.bot.db.latest_post(interaction.guild_id)
        if post is None:
            await interaction.response.send_message("No puzzle has been posted yet.", ephemeral=True)
            return
        puzzle = self.bot.db.get_puzzle(post["date"])
        await interaction.response.defer(ephemeral=True)
        await interaction.followup.send(
            content=f"Piles go in <#{post['thread_id']}>",
            embed=puzzle_embed(puzzle, post["date"], key_card=await self.bot.key_card(puzzle)), view=board_view(puzzle), ephemeral=True
        )

    @dd.command(name="leaderboard", description="Points leaderboard")
    @app_commands.describe(period="This week or all time")
    @app_commands.choices(period=[app_commands.Choice(name="This week", value="week"), app_commands.Choice(name="All time", value="all")])
    async def leaderboard(self, interaction: discord.Interaction, period: app_commands.Choice[str] | None = None) -> None:
        which = period.value if period else "week"
        rows = self.bot.game.leaderboard(interaction.guild_id, which)
        title = "This week's race" if which == "week" else "All-time leaderboard"
        if not rows:
            body = "No points yet. Get a pile accepted to get on the board."
        else:
            body = "\n".join(f"**{i}.** <@{uid}> · {pts} pts" for i, (uid, pts) in enumerate(rows, 1))
        embed = discord.Embed(title=title, description=body, color=discord.Color.gold())
        await interaction.response.send_message(embed=embed, allowed_mentions=discord.AllowedMentions.none())

    @dd.command(name="points", description="See someone's points")
    async def points(self, interaction: discord.Interaction, member: discord.Member | None = None) -> None:
        who = member or interaction.user
        week = self.bot.db.user_points(interaction.guild_id, who.id, self.bot.game.week_start_date())
        total = self.bot.db.user_points(interaction.guild_id, who.id)
        await interaction.response.send_message(
            f"{who.display_name}: {week} pts this week, {total} all time.", ephemeral=True
        )

    @dd.command(name="rule", description="Admin: accept, reject or reopen a pile")
    @app_commands.describe(pile="Pile number", verdict="Your ruling")
    @app_commands.choices(verdict=[
        app_commands.Choice(name="Accept", value=scoring.ACCEPTED),
        app_commands.Choice(name="Reject", value=scoring.REJECTED),
        app_commands.Choice(name="Reopen: let the rules check decide again", value=scoring.PENDING),
    ])
    async def rule(self, interaction: discord.Interaction, pile: int, verdict: app_commands.Choice[str]) -> None:
        if not await self._require_admin(interaction):
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            async with self.bot.judging:
                await asyncio.to_thread(self.bot.game.admin_rule, pile, verdict.value, interaction.guild_id)
        except GameError as e:
            await interaction.followup.send(str(e), ephemeral=True)
            return
        status = STATUS_LABELS[self.bot.db.get_submission(pile)["status"]].lower()
        await interaction.followup.send(f"Pile #{pile}: {status}.", ephemeral=True)
        await self.bot.refresh_pile_message(pile)
        sub = self.bot.db.get_submission(pile)
        await self.bot.announce(sub, self.bot._result_text(sub))

    @dd.command(name="batch", description="Admin: have Claude write a batch of boards now (a new card, or a bad batch)")
    @app_commands.describe(count="How many boards to ask for (1 to 30)")
    async def batch(self, interaction: discord.Interaction, count: app_commands.Range[int, 1, 30] = 10) -> None:
        if not await self._require_admin(interaction):
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        await interaction.followup.send(await self.bot.tend_queue(force=count), ephemeral=True)

    @dd.command(name="queue", description="Admin: see the boards waiting for the coming days")
    async def queue(self, interaction: discord.Interaction) -> None:
        if not await self._require_admin(interaction):
            return
        rows = self.bot.db.queued()
        lines = [f"{len(rows)} board{'s' if len(rows) != 1 else ''} waiting (oldest is used first):"]
        for i, row in enumerate(rows[:15], 1):
            board, answer = json.loads(row["data"]), json.loads(row["answer"])
            lines.append(f"{i}. {board.get('title', 'Untitled')}: Doomfish's best pile scores {answer.get('score', '?')}/{answer.get('max', 10)}")
        running, last = self.bot.db.running_batch(), self.bot.db.last_batch()
        if running:
            lines.append(f"A batch of {running['requested']} is being written (started {running['created_at'][:16]} UTC).")
        elif last:
            lines.append(f"Last batch: {last['kept'] or 0} of {last['requested']} kept ({last['status']}, {last['created_at'][:10]}).")
        if not (self.bot.claude and self.bot.cfg.claude_generate_puzzles):
            lines.append("Claude boards are off, so days use the built-in boards.")
        await interaction.response.send_message("\n".join(lines), ephemeral=True)

    @dd.command(name="pending", description="Admin: list piles that need a moderator (can't tell, or appealed)")
    async def pending(self, interaction: discord.Interaction) -> None:
        if not await self._require_admin(interaction):
            return
        rows = self.bot.db.pending_submissions(interaction.guild_id)
        if not rows:
            await interaction.response.send_message("Nothing needs a moderator.", ephemeral=True)
            return
        lines = []
        for sub in rows[:20]:
            appeals = len(self.bot.db.open_appeals(int(sub["id"])))
            why = f"{appeals} appeal{'s' if appeals != 1 else ''}" if appeals else "the check can't tell"
            link = f"https://discord.com/channels/{sub['guild_id']}/{sub['channel_id']}/{sub['message_id']}"
            lines.append(f"#{sub['id']} ({sub['date']}) · {why} · [jump]({link})")
        if len(rows) > 20:
            lines.append(f"And {len(rows) - 20} more.")
        # an embed holds 4,096 characters, and a plain message only 2,000
        await interaction.response.send_message(embed=discord.Embed(title="Waiting for a moderator", description=_clip("\n".join(lines), 4000)), ephemeral=True)

    @dd.command(name="card", description="A card's picture and rules text, from Scryfall")
    @app_commands.describe(name="Card name")
    async def card(self, interaction: discord.Interaction, name: str) -> None:
        await interaction.response.defer(ephemeral=True)
        found = await self.bot.scryfall.card(name)
        if not found:
            await interaction.followup.send(f"Scryfall didn't find a card called {name}, or couldn't be reached.", ephemeral=True)
            return
        embed = discord.Embed(title=f"{found['name']} {found['cost']}".strip(), url=found["url"] or None,
                              description=_clip(f"*{found['type']}*\n{found['text']}", 4000))
        if found["image"]:
            embed.set_image(url=found["image"])
        embed.set_footer(text="Card data from Scryfall")
        await interaction.followup.send(embed=embed, ephemeral=True)

    @dd.command(name="rules", description="Every step of the rules check's look at a pile")
    @app_commands.describe(pile="Pile number")
    async def rules(self, interaction: discord.Interaction, pile: int) -> None:
        sub = self.bot.db.get_submission(pile)
        if sub is None or int(sub["guild_id"]) != interaction.guild_id:
            await interaction.response.send_message("I can't find that pile in this server.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        result = await asyncio.to_thread(self.bot.game.rules_check, pile)
        embed = discord.Embed(title=f"Rules check for pile #{pile}", color=discord.Color.dark_teal())
        for name, value in rules_fields(result, 1000):
            if name == "Steps" and len(result["steps"]) + len(result["notes"]) > 0:
                embed.description = _clip("\n".join(result["steps"] + [f"Note: {n}" for n in result["notes"]]), 3500)  # 6,000 for the whole embed
                continue
            embed.add_field(name=name, value=_clip(value, 1000), inline=False)
        embed.set_footer(text="The rules check decides piles. Think it got one wrong? Tap Appeal on the pile.")
        await interaction.followup.send(embed=embed, ephemeral=True)

    @dd.command(name="practice", description=f"Practice on a test puzzle (1-{len(practice.PUZZLES)}), and try piles against it")
    @app_commands.describe(
        number=f"Test puzzle 1 to {len(practice.PUZZLES)} (leave out to list them)",
        card1="Top card of the pile to try", card2="Second card", card3="Third card", card4="Fourth card", card5="Bottom card",
    )
    async def practice_cmd(self, interaction: discord.Interaction, number: app_commands.Range[int, 1, len(practice.PUZZLES)] | None = None,
                           card1: str | None = None, card2: str | None = None, card3: str | None = None,
                           card4: str | None = None, card5: str | None = None) -> None:
        """Open to everyone (Liam). Test puzzles never become the daily board, and earn no points. Only whoever asks sees the board."""
        if number is None:
            body = "\n".join(f"**{t['n']}. {t['name']}** · {t['tests']}" for t in practice.listing())
            await interaction.response.send_message(embed=discord.Embed(title="Test puzzles", description=body,
                                                                         color=discord.Color.dark_purple()), ephemeral=True)
            return
        board = practice.get(number)[0]
        cards = [c for c in (card1, card2, card3, card4, card5) if c]
        if not cards:
            await interaction.response.send_message(embed=puzzle_embed(board, "test"), view=board_view(board), ephemeral=True)
            return
        if len(cards) < 5:
            await interaction.response.send_message("A pile is five cards: fill card1 to card5.", ephemeral=True)
            return
        try:
            pile = engine.validate_pile(board, cards)
        except ValueError as e:
            await interaction.response.send_message(str(e), ephemeral=True)
            return
        await interaction.response.defer(thinking=True)
        result = await asyncio.to_thread(engine.check, board, pile)
        embed = discord.Embed(title=board["title"], color=discord.Color.dark_teal())  # everyone sees the result, behind spoilers (Liam)
        embed.add_field(name=f"{interaction.user.display_name}'s pile", value=spoiler(" › ".join(pile)), inline=False)
        for name, value in rules_fields(result, 900):
            embed.add_field(name=name, value=spoiler(value), inline=False)
        await interaction.followup.send(embed=embed)

    @practice_cmd.autocomplete("card1")
    @practice_cmd.autocomplete("card2")
    @practice_cmd.autocomplete("card3")
    @practice_cmd.autocomplete("card4")
    @practice_cmd.autocomplete("card5")
    async def practice_card_autocomplete(self, interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
        n = getattr(interaction.namespace, "number", None)
        board = practice.get(n)[0] if isinstance(n, int) and 1 <= n <= len(practice.PUZZLES) else {}
        focused = next((o.get("name") for o in (interaction.data or {}).get("options", []) if o.get("focused")), None)
        chosen = [getattr(interaction.namespace, f"card{i}", None) for i in range(1, 6) if f"card{i}" != focused]
        return [app_commands.Choice(name=c, value=c) for c in engine.suggest(board, current, [c for c in chosen if c])]

    @dd.command(name="check", description="Doomfish: set up any board, then check a pile or find the best one")
    @app_commands.describe(card1="Top card of a pile to check (optional: you can add it later)", card2="Second card", card3="Third card", card4="Fourth card", card5="Bottom card")
    async def check(self, interaction: discord.Interaction, card1: str | None = None, card2: str | None = None, card3: str | None = None,
                    card4: str | None = None, card5: str | None = None) -> None:
        from . import check_ui
        cards = [c for c in (card1, card2, card3, card4, card5) if c]
        problem = f"A pile is five cards, and I got {len(cards)}. Press My pile to add it." if cards and len(cards) < 5 else ""
        pile = None
        if len(cards) == 5:
            try:
                pile = check_ui.read_cards("\n".join(cards), sorted(engine.deck_counts(True)))
            except ValueError as e:
                problem = str(e)
        setup = check_ui.Setup(self.bot, pile)
        if pile and any(c not in engine.deck_counts(False) for c in pile):
            setup.spec["postboard"] = True
            setup.refresh()
        setup.problem = problem
        await interaction.response.send_message(embed=setup.embed(), view=setup, ephemeral=True)

    @check.autocomplete("card1")
    @check.autocomplete("card2")
    @check.autocomplete("card3")
    @check.autocomplete("card4")
    @check.autocomplete("card5")
    async def check_card_autocomplete(self, interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
        return [app_commands.Choice(name=c, value=c) for c in engine.suggest({}, current)]

    @dd.command(name="checks", description="Admin: who used /dd check, and whether it was on the day's puzzle")
    @app_commands.describe(member="Only this person's checks")
    async def checks(self, interaction: discord.Interaction, member: discord.Member | None = None) -> None:
        if not await self._require_admin(interaction):
            return
        from . import check_ui
        lines = check_ui.log_lines(self.bot.db, self.bot.db.doomfish_checks(interaction.guild_id, member.id if member else None))
        embed = discord.Embed(title="Doomfish checks", description=check_ui._fit(lines, 3900) if lines else "Nobody has used /dd check yet.", color=discord.Color.gold())
        embed.set_footer(text="⚠️ checked a day's puzzle · 🚨 and then sent the pile they checked or were shown. It can't see checks on the website.")
        await interaction.response.send_message(embed=embed, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())
