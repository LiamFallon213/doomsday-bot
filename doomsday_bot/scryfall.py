"""Card images and rules text from Scryfall (https://scryfall.com).

The bot asks Scryfall's API for a card when it needs to show one: the key card
on the daily board, or a card someone looks up with /dd card. Nothing is saved
to disk. Answers are kept in memory for a day, as Scryfall asks apps to do, and
requests carry a User-Agent and stay under Scryfall's 2 a second for card lookups.
Nothing here is needed for the game itself: if Scryfall can't be reached, the
bot leaves the picture out.

Card images and text are Scryfall's (and Wizards of the Coast's); the bot links
each card to its Scryfall page.
"""

from __future__ import annotations

import asyncio
import logging
import time

log = logging.getLogger(__name__)

API = "https://api.scryfall.com/cards"
PRINTS = {"doomsday": "mb2/182", "dark ritual": "30a/394"}  # picked by hand: the original art with today's wording
HEADERS = {"User-Agent": "DoomsdayDailyBot/1.0", "Accept": "application/json"}
KEEP_SECONDS = 24 * 3600


def parse(card: dict) -> dict:
    """The few fields the bot uses."""
    face = card if "image_uris" in card else (card.get("card_faces") or [card])[0]
    text = card.get("oracle_text")
    if text is None and card.get("card_faces"):
        text = "\n//\n".join(f.get("oracle_text", "") for f in card["card_faces"])
    return {
        "name": card.get("name", ""),
        "image": (face.get("image_uris") or {}).get("normal", ""),
        "cost": card.get("mana_cost") or face.get("mana_cost", ""),
        "type": card.get("type_line", ""),
        "text": text or "",
        "url": (card.get("scryfall_uri") or "").split("?")[0],
    }


def lookup(key: str) -> tuple[str, dict]:
    """Where to ask for a card, and with what."""
    return (f"{API}/{PRINTS[key]}", {}) if key in PRINTS else (f"{API}/named", {"fuzzy": key})


def regular(card: dict) -> dict | None:
    """What to search for to get a regular printing of a crossover card (Marvel, Star Trek and so on). None if it isn't one."""
    if "universesbeyond" not in (card.get("promo_types") or []):
        return None
    return {"q": f'!"{card["name"].split(" // ")[0]}" -is:universesbeyond', "unique": "cards"}


class Scryfall:
    def __init__(self):
        self.memory: dict[str, tuple[float, dict | None]] = {}
        self.lock = asyncio.Lock()
        self.session = None

    async def card(self, name: str) -> dict | None:
        """Look a card up by name (fuzzy, so small typos are fine). None if not found or unreachable."""
        key = name.split(" (")[0].strip().lower()
        if not key:
            return None
        hit = self.memory.get(key)
        if hit and time.time() - hit[0] < KEEP_SECONDS:
            return hit[1]
        async with self.lock:  # one request at a time, spaced out
            try:
                import aiohttp  # comes with discord.py
                if self.session is None or self.session.closed:
                    self.session = aiohttp.ClientSession(headers=HEADERS)
                url, params = lookup(key)
                async with self.session.get(url, params=params) as resp:
                    card = await resp.json() if resp.status == 200 else None
                query = regular(card) if card else None
                if query:
                    await asyncio.sleep(0.6)
                    async with self.session.get(f"{API}/search", params=query) as resp:
                        same = [c for c in (await resp.json())["data"] if c["name"] == card["name"]] if resp.status == 200 else []
                        card = (same or [card])[0]  # some cards only have the crossover kind
                found = parse(card) if card else None
            except Exception as e:  # network trouble: the game works without pictures
                log.warning("Couldn't reach Scryfall (%s)", e)
                return None
            finally:
                await asyncio.sleep(0.6)
        self.memory[key] = (time.time(), found)
        return found

    async def close(self) -> None:
        if self.session is not None and not self.session.closed:
            await self.session.close()
