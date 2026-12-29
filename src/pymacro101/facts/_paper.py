"""An empty graph with a list of countries, for the data functions."""

from __future__ import annotations

import math

import numpy as np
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


def first_of(names: list[str]) -> str:
    """The country that a graph marks when nobody chose one."""
    return next((i for i in ("Bolivia", "Japan", "United States") if i in names), names[0])


def broken(name: str, most: int) -> str:
    """The title of an axis on two lines, when it is longer than the axis of a small graph."""
    return name.replace(" (", "<br>(", 1) if len(name) > most else name


def sides_of(names: list[str], x: object, y: object) -> list[str]:
    """Where each name stands beside its point, so that the names do not cover each other."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    px, py = (300 * (v - v.min()) / (np.ptp(v) or 1) for v in (x, y))
    boxes, out = [(a - 5, a + 5, b - 5, b + 5) for a, b in zip(px, py, strict=True)], {}
    for k in sorted(range(len(names)), key=lambda k: (names[k] != first_of(names), py[k])):
        w, best = 6.6 * len(names[k]), None
        for side, dx, dy in (("top center", 0, 12), ("bottom center", 0, -12), ("middle right", w / 2 + 8, 0), ("middle left", -w / 2 - 8, 0), ("top right", w / 2 + 3, 11), ("bottom right", w / 2 + 3, -11), ("top left", -w / 2 - 3, 11), ("bottom left", -w / 2 - 3, -11)):
            box = (px[k] + dx - w / 2, px[k] + dx + w / 2, py[k] + dy - 6, py[k] + dy + 6)
            over = sum(max(0, min(box[1], c[1]) - max(box[0], c[0])) * max(0, min(box[3], c[3]) - max(box[2], c[2])) for n, c in enumerate(boxes) if n != k)
            over += 4 * max(0, -10 - box[0]) + 4 * max(0, box[1] - 322)
            if best is None or over < best[0] - 1e-9:
                best = (over, side, box)
        out[k] = best[1]
        boxes.append(best[2])
    return [out[k] for k in range(len(names))]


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
