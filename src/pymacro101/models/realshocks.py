"""Shocks in real countries: how the gap and inflation change together, and a real central bank beside a rule."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from pymacro101._data import BANK, PENN, RATES, READ, data
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro101._look import ALONG, BLUE, GRAY, INK, QUIET, axis
from pymacro101._say import tenth
from pymacro101._words import clean
from pymacro101.models.countries import SMALL_COUNTRIES, _banks, _cloud, _cycles, _find
from pymacro101.models.realprices import CALM

FIRST, SHOWN = 2000, 2008  # the first year of the graph, and the year that it shows first
WIDE, TALL = 12.0, 16.0


@lru_cache
def _changes() -> tuple[pd.DataFrame, pd.DataFrame]:
    """How the gap and inflation change from one year to the next, for countries without very high inflation."""
    gaps = _cycles()[1]
    rates = data("prices").pivot(index="year", columns="country", values="inflation")
    both = [c for c in gaps if c in rates]
    gaps, rates = gaps[both], rates[both].reindex(gaps.index)
    calm = (rates <= CALM) & (rates.shift(1) <= CALM)
    x, p = gaps.diff().where(calm), rates.diff().where(calm)
    x, p = x.loc[FIRST:], p.loc[FIRST:]
    seen = [c for c in both if (x[c].notna() & p[c].notna()).any()]
    return x[seen], p[seen]


def shocks_world(country: str) -> Graph:
    """One point for each country: which kind of shock does a year look like?"""
    x, p = _changes()
    names, years = list(x.columns), [int(t) for t in x.index]
    me = _find(country, names, "prices", f", no year with inflation below {CALM:.0f} percent,{SMALL_COUNTRIES}")
    _, d, places = _cloud(me, names, {}, SHOWN - years[0])

    def rows(t: pd.DataFrame, empty: float | None) -> list[list[float | None]]:
        return [[empty if pd.isna(v) else clean(round(float(v), 2)) for v in t.loc[y]] for y in years]

    turn = d.now("me")
    known = [[int(pd.notna(a) and pd.notna(b)) for a, b in zip(x.loc[y], p.loc[y], strict=True)] for y in years]
    here = pick(turn, pick(CLOCK, d.table("known", known)))
    mine = [pick(turn, pick(CLOCK, d.table(i, rows(t, 0.0)))) for i, t in (("gap here", x), ("prices here", p))]
    for end in ("x", "y"):
        d.line(*(([-WIDE, WIDE], [0, 0]) if end == "x" else ([0, 0], [-TALL, TALL])), INK, "", width=1.2)
    d.data.append(
        {
            "type": "scatter",
            "mode": "markers",
            "x": pick(CLOCK, d.table("gap", rows(x, None))),
            "y": pick(CLOCK, d.table("prices", rows(p, None))),
            "text": names,
            "marker": {"color": GRAY, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}},
            "hovertemplate": "<b>%{text}</b><br>change of the gap: %{x:.1f} points<br>change of inflation: %{y:.1f} points<extra></extra>",
        }
    )  # fmt: skip
    middle = [[clean(round(float(t.loc[y].median()), 2)) for y in years] for t in (x, p)]
    d.dot(*(pick(CLOCK, i) for i in middle), "", color=INK, symbol="diamond", hover=words("the middle of all countries<br>change of the gap: ", pick(CLOCK, middle[0]), " points<br>change of inflation: ", pick(CLOCK, middle[1]), " points"))  # fmt: skip
    d.dot(*mine, "", color=BLUE, visible=if_positive(here, True, False), hover=words("<b>", NAME, "</b><br>change of the gap: ", tenth(mine[0]), " points<br>change of inflation: ", tenth(mine[1]), " points"))  # fmt: skip
    d.data[-1]["marker"]["size"] = 13
    d.note(*mine, if_positive(here, words("<b>", NAME, "</b>"), ""), BLUE, yanchor="bottom", yshift=9)
    corner = {"size": 13}
    for a, b, said in (
        (-1, 1, "like a<br>price shock"),
        (1, 1, "like more<br>demand"),
        (-1, -1, "like less<br>demand"),
        (1, -1, "like<br>cheap fuel"),
    ):
        d.note(a * WIDE, b * TALL, said, QUIET, xanchor="left" if a < 0 else "right", yanchor="top" if b > 0 else "bottom", align="left" if a < 0 else "right", xshift=-5 * a, yshift=-4 * b, font=corner | {"color": QUIET})  # fmt: skip
    d.layout["xaxis"] = axis("Change of the output gap (points)", range=[-WIDE, WIDE], zeroline=False)
    d.layout["yaxis"] = axis("Change of inflation (points)", range=[-TALL, TALL], zeroline=False)
    d.layout["margin"] |= {"r": 20}
    seen = x.notna() & p.notna()
    lists = {
        "all": seen.sum(axis=1),
        "up": (p.where(seen) > 0).sum(axis=1),
        "both": ((p.where(seen) < 0) & (x.where(seen) < 0)).sum(axis=1),
        "far": ((x.where(seen).abs() > WIDE) | (p.where(seen).abs() > TALL)).sum(axis=1),
    }
    n, up, both, far = (pick(CLOCK, [int(v) for v in s]) for s in lists.values())
    year = pick(CLOCK, [str(t) for t in years])
    first = words(
        "In ", year, ", inflation rose in ", up, " of ", n, " countries. A lower gap and slower prices came together in ", both, " of them.",
        if_positive(far, words(" ", far, if_positive(calc("-", far, 1), " points are", " point is"), " outside the picture."), ""),
        if_positive(here, words(" In ", THE_NAME, ", the gap changed by ", tenth(mine[0]), " points and inflation by ", tenth(mine[1]), "."), words(" ", THE_NAME, " has no point in this year.")),
    )  # fmt: skip
    still = "Is this a year of a price shock, or a year of less demand? Then go one year further. What changes?"
    d.source = f"The black diamond is the country in the middle. The corners are right for the first year of a new shock. The way back from an old shock looks different: after a price shock, the gap closes and prices slow down, as with cheap fuel. Each year can have several shocks, and the gaps are estimates. Countries with inflation above {CALM:.0f} percent are left out. Data: {PENN}; {BANK}"  # fmt: skip
    return d.finish(
        words("What changed in ", year, "?"),
        d.story([], [], still, [], first),
        [],
        [],
        "each point is one country, compared with the year before",
        places=places,
        clock={"last": len(years) - 1, "zero": years[0], "unit": "", "pace": 1100},
        height=480,
    )


def _sign(x: object) -> dict:
    """1 when prices rose, and -1 when they fell."""
    return calc("side", x, -0.05)


def _rose(x: object) -> dict:
    """Prices rose by 2.1, or they fell by 1.4."""
    return words(if_positive(_sign(x), "rose", "fell"), " by ", tenth(calc("size", x)))


def bank_rule(country: str) -> Graph:
    """What a real central bank did, year by year, beside a simple rule."""
    d = data("central banks")
    rate, prices = (d.pivot(index="year", columns="country", values=i) for i in ("rate", "inflation"))
    names = _banks()
    every = rate, prices, prices.shift(1)  # all banks count, also those with too few years for a graph of their own
    rate, prices = rate[names], prices[names]
    past = prices.shift(1)
    ready = rate.notna() & prices.notna() & past.notna()
    years = [int(t) for t in rate.index if ready.loc[t].any()]
    rate, prices, past, ready = (t.loc[years] for t in (rate, prices, past, ready))
    _, paper, places = _cloud(country, names, {"m": 0.5, "target": 2.0, "r": 2.0}, len(years) - 1)
    letters = ["m", "target", "r"]
    paper.meaning |= {"m": "how strongly the bank answers", "target": "inflation target", "r": "normal real interest rate"}  # fmt: skip
    turn, m, target, r = (paper.now(i) for i in ("me", *letters))

    def table(name: str, t: pd.DataFrame, empty: float | None = 0.0) -> dict:
        return pick(turn, paper.table(name, [[empty if not ok else clean(round(float(v), 2)) for v, ok in zip(t[c], ready[c], strict=True)] for c in names]))  # fmt: skip

    def asks(now: dict, before: dict) -> dict:
        """r + past π + m (π − target)"""
        return calc("+", calc("+", before, r), calc("*", calc("-", now, target), m))

    true, now, before = table("rate", rate), table("prices", prices), table("past", past)
    known = pick(turn, paper.table("known", [[int(v) for v in ready[c]] for c in names]))
    first_year = [next(t for t, ok in enumerate(ready[c]) if ok) for c in names]
    start = pick(turn, first_year)
    rule = asks(now, before)
    near = []  # a year without numbers repeats the point of the nearest year, so the line shows nothing there
    for c in names:
        have = [t for t, ok in enumerate(ready[c]) if ok]
        near.append([min(have, key=lambda k: abs(k - t)) for t in range(len(years))])
    spots = pick(turn, paper.table("spots", [[years[k] for k in row] for row in near]))
    heights = asks(
        *(
            pick(
                turn,
                paper.table(
                    f"near {i}",
                    [[clean(round(float(t[c].iloc[k]), 2)) for k in row] for c, row in zip(names, near, strict=True)],
                ),
            )
            for i, t in (("prices", prices), ("past", past))
        )
    )
    shown = pick(turn, paper.table("shown", rows_of(rate, ready, names)))
    paper.line(spots, heights, ALONG, "%{x}<br>the rule asks for %{y:.1f} percent", width=2.2, dash="dot")
    paper.line(years, shown, BLUE, "December %{x}<br>rate of the bank: %{y:.2f} percent")
    here = calc("+", CLOCK, years[0])
    i, want, ok = pick(CLOCK, true), pick(CLOCK, rule), pick(CLOCK, known)
    there = if_positive(ok, True, False)
    paper.line([here, here], [i, want], GRAY, "", width=4, visible=there)
    for y, color in ((want, ALONG), (i, BLUE)):
        paper.dot(here, y, color=color, hover=words(tenth(y), " percent"), visible=there)
    top = calc("*", calc("most", calc("most", calc("max", true), calc("max", heights)), 6), 1.25)
    least = calc("least", calc("min", true), calc("min", heights))
    low = calc("*", calc("least", least, 0), 1.2)
    paper.layout["xaxis"] = axis("Year", range=[calc("+", start, years[0] - 0.7), years[-1] + 0.7])
    paper.layout["yaxis"] = axis("Percent", range=[low, top], zerolinewidth=1.6)
    paper.layout["margin"] |= {"r": 20}
    at = {"xref": "paper", "xanchor": "left", "yanchor": "top"}
    paper.note(0.01, top, "rate in December", BLUE, **at, yshift=-4)
    paper.note(0.62, top, "the rule asks for", ALONG, **at, yshift=-4)
    # the other banks in the same year: a bank without numbers in a year never counts
    every = tuple(t.loc[years] for t in every)
    whole = every[0].notna() & every[1].notna() & every[2].notna()
    space, rose = (
        [[clean(round(float(v), 2)) for v in row] for row in t.where(whole, empty).to_numpy()]
        for t, empty in ((every[2] - every[0], -1000.0), (every[1], 0.0))
    )
    all_ = asks(pick(CLOCK, paper.table("all prices", rose)), pick(CLOCK, paper.table("space", space)))
    lower = calc("sum", calc("above", all_, 0))
    many = pick(CLOCK, [int(v) for v in whole.sum(axis=1)])
    year = pick(CLOCK, [str(t) for t in years])
    news, old = pick(CLOCK, now), pick(CLOCK, before)
    said = if_positive(
        ok,
        words(
            "In ", year, ", prices ", _rose(news), " percent in ", THE_NAME, if_positive(calc("*", _sign(news), _sign(old)), ", and by ", words(", and they ", _rose(old))),
            if_positive(calc("*", _sign(news), _sign(old)), tenth(calc("size", old)), ""), " percent in the year before. The rule asks for a rate of ", tenth(want), " percent. ",
            if_positive(calc("-", -0.05, want), "This is below zero, where most banks do not go. ", ""), "In December, the rate was ", tenth(i), " percent. ",
        ),
        words("For ", year, ", the tables have no rate or no inflation for ", THE_NAME, ". "),
    )  # fmt: skip
    said = words(said, "In this year, ", lower, " of ", many, " central banks were below the rule.")
    still = "In which years does the bank move in the direction of the rule, and in which years does it not?"
    paper.source = f"You choose the target and the normal real rate of this rule. It expects the inflation of last year, and it does not look at output, although many other rules do. The blue line is the rate of December, so when prices slow down quickly, the rule is too high for this reason alone. Compare the directions. Data: {RATES}; {BANK}. {READ}."  # fmt: skip
    return paper.finish(
        words("The central bank of ", THE_NAME, " and a simple rule"),
        paper.story([], letters, still, [], said),
        paper.sliders(letters),
        [],
        "the rule: i = r + past π + m (π − target)",
        places=places,
        clock={"last": len(years) - 1, "zero": years[0], "unit": "", "pace": 700},
        height=440,
    )


def rows_of(t: pd.DataFrame, ready: pd.DataFrame, names: list[str]) -> list[list[float | None]]:
    """One list for each country, with nothing where a year has no number."""
    return [[clean(round(float(v), 2)) if ok else None for v, ok in zip(t[c], ready[c], strict=True)] for c in names]
