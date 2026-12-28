"""Inflation in real countries: the wave of 2022, and the line of prices in the data."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro101._data import BANK, PENN, data, full_years
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro101._look import BLUE, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._say import minus, tenth
from pymacro101._words import clean, the
from pymacro101.models.countries import SMALL_COUNTRIES, _cloud, _cycles, _find

NEWEST = 2024  # the last year of the inflation data
WAVE = 2015
LINE_FROM, LINE_TO, CALM, ENOUGH = 1981, 2023, 30.0, 35  # years, highest inflation, and years that a country needs


@lru_cache
def _wave(since: int) -> pd.DataFrame:
    """Inflation in the countries of the short run, which have output since 1970, with a number for every year."""
    (rates,) = full_years("prices", ("inflation",), since, NEWEST)
    return rates[[c for c in _cycles()[0] if c in rates]]


def inflation_wave(country: str, other: str | None = None, since: int | None = None) -> Graph:
    """Inflation of one country, beside the country in the middle and the middle half of all countries."""
    since = WAVE if since is None else since
    rates = _wave(since)
    names, years = list(rates.columns), [int(t) for t in rates.index]
    why = f" since {since}, no output for each year since 1970,{SMALL_COUNTRIES}"
    me = _find(country, names, "prices", why)
    _, d, places = _cloud(me, names, {}, years.index(max(2022, since + 1)))
    turn, year = d.now("me"), calc("+", CLOCK, since)
    low, middle, high = (np.round(rates.quantile(q, axis=1), 2).tolist() for q in (0.25, 0.5, 0.75))
    mine = pick(turn, d.table("rates", [[clean(round(float(v), 2)) for v in rates[c]] for c in names]))
    d.data.append(
        {
            "type": "scatter",
            "mode": "lines",
            "x": [*years, *reversed(years)],
            "y": [*high, *reversed(low)],
            "fill": "toself",
            "fillcolor": "rgba(120,120,120,0.18)",
            "line": {"width": 0},
            "hoverinfo": "skip",
        }
    )
    d.line(years, middle, INK, "the country in the middle, %{x}<br>inflation: %{y:.1f} percent", width=2.2)
    theirs = None
    if other is not None:
        theirs = _find(other, names, "prices", why)
        d.line(years, rates[theirs].round(2).tolist(), SHIFT, f"{theirs}, %{{x}}<br>inflation: %{{y:.1f}} percent", width=2.2)  # fmt: skip
    d.line(years, mine, BLUE, words(NAME, ", %{x}<br>inflation: %{y:.1f} percent"))
    here = pick(CLOCK, mine)
    d.dot(year, pick(CLOCK, middle), color=INK, hover=words("the country in the middle: ", pick(CLOCK, middle), " percent"))  # fmt: skip
    d.dot(year, here, color=BLUE, hover=words(NAME, ": ", here, " percent"))
    floor = max(high)
    tops = [float(max(rates[c].max(), floor, rates[theirs].max() if theirs else 0)) for c in names]
    lows = [float(min(rates[c].min(), min(low), rates[theirs].min() if theirs else 0, 0)) for c in names]
    top = level(12, calc("*", pick(turn, tops), 1.25))
    d.layout["xaxis"] = axis("Year", range=[since - 0.4, NEWEST + 0.4])
    d.layout["yaxis"] = axis("Inflation (percent)", range=[pick(turn, [round(1.15 * v, 1) for v in lows]), top])
    d.layout["margin"] |= {"r": 20}
    left = {"xanchor": "left", "yanchor": "top", "xshift": 4}
    d.note(since - 0.4, top, words("<b>", NAME, "</b>"), BLUE, **left, yshift=-3)
    d.note(since - 0.4, top, "the country in the middle", INK, **left, yshift=-21)
    d.note(since - 0.4, top, "gray: the middle half of all", QUIET, **left, yshift=-39)
    if theirs:
        d.note(since - 0.4, top, theirs, SHIFT, **left, yshift=-57)
    grew = [0, *(int(v) for v in (rates.diff().iloc[1:] > 0).sum(axis=1))]
    faster = pick(CLOCK, grew)
    first = words("In ", pick(CLOCK, [str(t) for t in years]), ", prices rose by ", tenth(here), " percent in ", THE_NAME)  # fmt: skip
    if theirs:
        first = words(
            first, ", by ", tenth(pick(CLOCK, rates[theirs].round(2).tolist())), f" percent in {the(theirs)},"
        )
    first = words(
        first, " and by ", tenth(pick(CLOCK, middle)), " percent in the country in the middle.",
        if_positive(CLOCK, words(" Inflation was higher than in the year before in ", faster, f" of {len(names)} countries."), ""),
    )  # fmt: skip
    still = "Does this look like an island with memory, or like an island with trust? Which other reason could bring inflation back?"  # fmt: skip
    d.source = f"The country in the middle can be another one in each year. Countries with output since 1970 and at least one million people. Data: {BANK}"
    return d.finish(
        words("Inflation in ", THE_NAME, f" and {the(theirs)}" if theirs else "", f" and in {len(names)} countries"),
        d.story([], [], still, [], first),
        [],
        [],
        "how fast prices rose in each year, and not how high they are",
        places=places,
        clock={"last": len(years) - 1, "zero": since, "unit": "", "pace": 800},
        height=430,
    )


@lru_cache
def _line_points() -> dict[str, pd.DataFrame]:
    """The gap and the change of inflation in each year, for the countries without very high inflation."""
    rates = data("prices").pivot(index="year", columns="country", values="inflation")
    gaps = _cycles()[1]
    found = {}
    for c in gaps:
        if c not in rates or not rates[c].loc[LINE_FROM:LINE_TO].max() <= CALM:
            continue
        points = pd.DataFrame({"x": gaps[c], "change": rates[c].diff()}).loc[LINE_FROM:LINE_TO].dropna()
        if len(points) >= ENOUGH:
            found[c] = points
    return found


def prices_line(country: str) -> Graph:
    """The line of prices in one country, and the best line of each of the other countries."""
    points = _line_points()
    names = list(points)
    why = f", or inflation above {CALM:.0f} percent in one of them,{SMALL_COUNTRIES}"
    me = _find(country, names, "prices", why)
    model, d, places = _cloud(me, names, {"rise": 0.5}, 0)
    d.shift = ["rise"]
    turn, rise = d.now("me"), d.now("rise")
    slopes = {c: float(np.polyfit(p.x, p.change, 1)[0]) for c, p in points.items()}
    order = sorted(names, key=lambda c: slopes[c])
    xs, ys, years = (
        pick(turn, d.table(i, [[clean(round(float(v), 2)) for v in values(p)] for p in points.values()]))
        for i, values in (("gap", lambda p: p.x), ("change", lambda p: p.change), ("year", lambda p: p.index))
    )
    wide, tall = ([float(np.ceil(1.12 * p[i].abs().max())) for p in points.values()] for i in ("x", "change"))
    right, top = pick(turn, wide), pick(turn, tall)
    ends = [minus(right), right]
    d.line(ends, [0, 0], GRAY, width=1)
    d.line([0, 0], [minus(top), top], GRAY, width=1)
    reach = calc("least", right, calc("/", top, calc("most", 0.01, calc("size", rise))))
    d.line([minus(reach), reach], [calc("*", rise, minus(reach)), calc("*", rise, reach)], INK, width=2.4)
    d.data.append(
        {
            "type": "scatter",
            "mode": "markers",
            "x": xs,
            "y": ys,
            "customdata": years,
            "marker": {"color": BLUE, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}},
            "hovertemplate": "<b>%{customdata:d}</b><br>output gap: %{x:.1f} percent<br>change of inflation: %{y:.1f} points<extra></extra>",
        }
    )  # fmt: skip
    best = pick(turn, [clean(round(slopes[c], 2)) for c in names])
    place = pick(turn, [order.index(c) for c in names])
    d.data.append(
        {
            "type": "bar",
            "x": list(range(len(order))),
            "y": [clean(round(slopes[c], 2)) for c in order],
            "text": order,
            "textposition": "none",
            "xaxis": "x2",
            "yaxis": "y2",
            "marker": {"color": GRAY},
            "hovertemplate": "<b>%{text}</b><br>best line: %{y:.2f}<extra></extra>",
        }
    )
    d.data.append(
        {
            "type": "bar",
            "x": [place],
            "y": [best],
            "xaxis": "x2",
            "yaxis": "y2",
            "width": 1.4,
            "marker": {"color": BLUE},
            "hovertemplate": words("<b>", NAME, "</b><br>best line: %{y:.2f}<extra></extra>"),
        }
    )
    d.line([-1, len(order)], [rise, rise], INK, "", panel="2", width=1.6, dash="dot")
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("Output gap, x (percent)", range=ends)
    d.layout["yaxis"] = axis("Change of inflation (points)", range=[minus(top), top])
    low, high = min(slopes.values()), max(slopes.values())
    d.layout["xaxis2"] = axis(f"{len(order)} countries, in order", range=[-1, len(order)], showticklabels=False, showgrid=False, zeroline=False, anchor="y2")  # fmt: skip
    d.layout["yaxis2"] = axis("Rise of the best line", range=[calc("least", 1.15 * low, calc("*", rise, 1.1)), calc("most", 1.15 * high, calc("*", rise, 1.1))], anchor="x2", zerolinewidth=1.6)  # fmt: skip
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    d.note(-1, rise, "the rule", INK, "2", xanchor="left", yanchor="bottom", xshift=3, yshift=2)
    up, middle = sum(v > 0 for v in slopes.values()), float(np.median(list(slopes.values())))
    far = calc("-", rise, best)
    first = if_positive(
        calc("+", rise, 1e-9),
        words("The line is a rule: one more point of the gap raises inflation by ", rise, if_positive(calc("size", calc("-", rise, 1)), " points", " point"), ", as v does in the model."),
        words("The line is a rule: one more point of the gap lowers inflation by ", minus(rise), " points. In the model, v is never below zero."),
    )  # fmt: skip
    found = if_positive(
        calc("-", 0.021, calc("size", far)),
        words("You found it: the best line for ", THE_NAME, " has ", best, f". The best line rises in {up} of {len(order)} countries, and the one in the middle has {middle:.2f}."),
        if_positive(far, "A line that rises less fits better, or one that falls.", "A line that rises more fits better, or one that falls less."),
    )  # fmt: skip
    still = "Does one half fit this country? Move the slider until the line runs through the middle of the points."
    d.source = f"Each point is one year, {LINE_FROM} to {LINE_TO}. The gaps are estimates. Countries with inflation above {CALM:.0f} percent are left out. Data: {PENN}; {BANK}"  # fmt: skip
    return d.finish(
        words("The line of prices in ", THE_NAME),
        d.story([], ["rise"], still, [{"moved": ["rise"], "text": found}], first),
        d.sliders(["rise"]),
        [],
        "the rule: Δπ = rise × x",
        places=places,
        height=430,
    )
