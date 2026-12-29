"""Words for the sentences of the data functions."""

from __future__ import annotations

import difflib
import re
from collections.abc import Iterable

from pymacro101._words import capital, clean, many, show, the

PLACES = {"england": "United Kingdom", "scotland": "United Kingdom", "wales": "United Kingdom", "northern ireland": "United Kingdom"}
REGIONS = {  # what people type for a region, and the groups of the library
    "africa": ("Sub-Saharan Africa", "Middle East and North Africa"), "asia": ("East Asia and Pacific", "South Asia"), "europe": ("Europe and Central Asia", "euro area"), "america": ("Latin America and Caribbean", "North America"),
    "latin america": ("Latin America and Caribbean",), "south america": ("Latin America and Caribbean",), "central america": ("Latin America and Caribbean",), "caribbean": ("Latin America and Caribbean",), "middle east": ("Middle East and North Africa",),
    "north africa": ("Middle East and North Africa",), "east asia": ("East Asia and Pacific",), "southeast asia": ("East Asia and Pacific",), "south east asia": ("East Asia and Pacific",), "pacific": ("East Asia and Pacific",), "central asia": ("Europe and Central Asia",),
    "rich countries": ("high income", "OECD"), "poor countries": ("low income", "lower middle income"), "developed countries": ("high income", "OECD"), "developing countries": ("low income", "lower middle income"),
}  # fmt: skip


def suggest(word: object, options: Iterable[str]) -> str:
    """A hint for a typing mistake, or an empty text."""
    options = list(options)
    plain = " ".join(str(word).lower().replace("-", " ").replace("_", " ").split())
    if PLACES.get(plain) in options:
        return f" Did you mean {PLACES[plain]!r}?"
    if found := REGIONS.get(plain):
        if set(found) <= set(options):
            return f" Did you mean {found[0]!r}?" if len(found) == 1 else f' For a {"group" if "income" in found[0] else "region"}, write "{found[0]}" or "{found[1]}".'
        if "Bolivia" in options:
            return f' It is a region, and not one country. A group goes into countries, such as countries="{found[0]}".'
    if str(word).strip().lower() in ("eu", "european union") and "Euro area" in options:
        return ' The library has the euro area, which is a smaller group than the European Union: "Euro area".'
    by_small = {option.lower(): option for option in options}
    close = difflib.get_close_matches(str(word).lower(), by_small, n=1)
    return f" Did you mean {by_small[close[0]]!r}?" if close else ""


def small_start(words: str) -> str:
    """Start with a small letter inside a sentence, but GDP, M1, and S&P 500 stay as they are."""
    return words if len(words) < 2 or not (words[1].islower() or words[1] == " ") else words[:1].lower() + words[1:]


MASS = {"gdp", "spending", "debt", "inflation", "growth", "wealth", "income", "output", "investment", "productivity", "unemployment", "employment", "interest", "money", "consumption", "revenue", "capital", "lending", "saving", "credit", "trade"}


def named(what: str) -> str:
    """A variable inside a sentence: the trade balance, but short-run output, health spending, and exports."""
    if what.startswith(("the ", "all ", "other ")):
        return what
    first = re.split(r" (?:of|per|for|from|in|on|to|at|with|by|after|minus|as|above) ", f"{what} ")[0].split()
    return what if not first or first[-1].lower() in MASS or many(what) else f"the {what}"


def numbers_of(what: str) -> str:
    """numbers of the trade balance, but entries for the number of jobs"""
    return f"{'entries for' if 'number of' in what else 'numbers of'} {named(what)}"


__all__ = ["capital", "clean", "many", "named", "numbers_of", "show", "small_start", "suggest", "the"]
