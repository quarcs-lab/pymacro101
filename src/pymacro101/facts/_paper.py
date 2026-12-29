"""An empty graph with a list of countries, for the data functions."""

from __future__ import annotations

import math

import pandas as pd

from pymacro101._draw import Drawing
from pymacro101._words import clean, show, the
from pymacro101.models.countries import World


def paper(me: str, names: list[str], label: str = "Find a country") -> tuple[Drawing, dict]:
    """An empty graph. The country with a name is a number of the page, so the list can change it."""
    here = {i: float(n) for n, i in enumerate(names)}
    model = World(f"me = {here[me]}\nzero = 0 × me", me)
    places = {"label": label, "stays": True, "list": [{"name": i, "the": the(i), "numbers": {"me": here[i]}} for i in sorted(names)]}
    return Drawing(model), places


def ratio_ticks(low: float, high: float, money: bool = False) -> tuple[list[float], list[str]]:
    """Round numbers for a ratio scale, between low and high: 500, 1,000, 2,000, 5,000. Their places are powers of two."""
    wide = math.log10(high / low)
    steps = (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8) if wide < 0.35 else (1, 1.5, 2, 3, 5, 7) if wide < 0.8 else (1, 2, 5) if wide < 2.4 else (1,)
    found = [clean(f * 10.0**p) for p in range(math.floor(math.log10(low)) - 1, math.ceil(math.log10(high)) + 1) for f in steps]
    found = [v for v in found if low * 0.999 <= v <= high * 1.001]
    if len(found) > 8:
        found = found[:: math.ceil(len(found) / 8)]
    return [round(math.log2(v), 4) for v in found], [("$" if money else "") + show(v) for v in found]


def numbers(values: object, digits: int = 4) -> list[float | None]:
    """A short list for the page: four digits, and None where there is no number. Only a drawn line may have a None, never a recipe."""
    return [None if pd.isna(v) else clean(float(f"{float(v):.{digits}g}")) for v in values]
