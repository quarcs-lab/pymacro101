"""Prices and money."""

from __future__ import annotations

from pymacro101.facts._ask import What
from pymacro101.facts._files import BANK
from pymacro101.facts._lines import Lines

INFLATION = What("inflation", "inflation", "percent a year", (BANK,), note="These are the prices of what families buy.")


def _with_every_year(first: int, last: int) -> list[str]:
    t = BANK.table()
    t = t[t.time.between(first, last) & t.inflation.notna()]
    n = t.groupby("country").time.nunique()
    return sorted(n[n == last - first + 1].index)


def inflation(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Inflation over the years: how fast prices rise, in percent a year.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and inflation, in percent a year

    pm.facts.inflation(["Bolivia", "Peru", "Japan"], since=1990)
    pm.facts.inflation("OECD", country="Japan", since=2000)
    pm.facts.inflation("all", year=2022)
    """
    story = "When was inflation high, and how long did it stay high?" if year is None else "Where was inflation high?"
    return Lines("inflation", locals() | {}, INFLATION, _with_every_year(2015, 2024), 2015, 2024, topic="inflation", story=story)


__all__ = ["inflation"]
