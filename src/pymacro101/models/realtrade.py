"""Trade in real countries: exports and imports, saving and investment, for one country or for all of them."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from pymacro101._data import BANK, data, full_years
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro101._look import ALONG, BLUE, INK, SHIFT, axis
from pymacro101._model import Model, Result
from pymacro101._say import tenth
from pymacro101._table import rounded
from pymacro101._words import stored, the
from pymacro101.models._make import fast
from pymacro101.models.countries import _cloud, _find, _points

FIRST, LAST = 1980, 2024
EARLY = 1970  # the table of Norway begins ten years before the others
WORLD, SHOWN = 2000, 2023  # the years of the graphs with one point for each country
ENOUGH = 10  # years
WHY = "Saving here is investment plus exports minus imports"


@lru_cache
def _columns(what: str) -> pd.DataFrame:
    """One column for each country with enough years, and one row for each year."""
    d = data("trade")
    d = d.dropna(subset=["exports", "imports", "investment"] if what in ("saving", "investment") else [what])
    d = d.pivot(index="year", columns="country", values=what)
    return d[[c for c in d if d[c].notna().sum() >= ENOUGH]]


def _row(values) -> list[float | None]:
    return [None if pd.isna(v) else stored(v, 3) for v in values]  # as in the data, because the sentences subtract them


class _Real(Model):
    """Two lines for a real country, year by year."""

    speak = "level"
    meaning = {"me": "the country"}
    graphs = {"path": "_draw_path", "world": "_draw_world"}
    country = ""
    other: str | None = None
    pair = ("exports", "imports")

    @property
    def data(self) -> pd.DataFrame:
        a, b = (_columns(i)[self.country] for i in self.pair)
        made = pd.DataFrame({self.pair[0]: a, self.pair[1]: b, "NX": a - b}).dropna()
        made.index = pd.Index([str(i) for i in made.index], name="year")
        return rounded(made, 1)

    def solve(self) -> Result:
        return Result(f"{self.name}: {self.pair[0]} and {self.pair[1]} in percent of GDP", self.data, self.plot)

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so nothing can change here. Choose another country in the list of .plot(), or start a model with numbers of your own, such as pm.trade() or pm.balance().")  # fmt: skip

    change = predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        """The two lines, year by year."""
        return _two_lines(self)


class RealTrade(_Real):
    """What a real country sells to others, and what it buys from them."""

    def _draw_world(self) -> Graph:
        return trade_world(self.country)


class RealBalance(_Real):
    """What a real country saves, and what it invests."""

    pair = ("saving", "investment")

    def _draw_world(self) -> Graph:
        return balance_world(self.country)


def _real(kind: type[_Real], country: str, other: str | None, name: str | None) -> _Real:
    names = sorted(_columns(kind.pair[0]))
    found = _find(country, names, "trade")
    made = fast(kind, name or found, {"me": float(names.index(found))}, [])
    made.country, made.other = found, None if other is None else _find(other, names, "trade")
    return made


def real_trade(country: str, other: str | None = None, name: str | None = None) -> RealTrade:
    return _real(RealTrade, country, other, name)


def real_balance(country: str, other: str | None = None, name: str | None = None) -> RealBalance:
    return _real(RealBalance, country, other, name)


def _two_lines(real: _Real) -> Graph:
    first, second = real.pair
    a, b = _columns(first), _columns(second)
    names = sorted(a)
    start = EARLY if "Norway" in (real.country, real.other) and first == "saving" else FIRST
    years = list(range(start, LAST + 1))
    a, b = a.reindex(years), b.reindex(years)
    _, d, places = _cloud(real.country, names, {}, SHOWN - start)
    me = d.now("me")
    # each row once: the known years, and the two numbers of each year
    lines = [pick(me, d.table(i, [_row(t[c]) for c in names])) for i, t in ((first, a), (second, b))]
    full = [pick(me, d.table(f"{i} here", [_row(t[c].fillna(0.0)) for c in names])) for i, t in ((first, a), (second, b))]  # fmt: skip
    known = pick(CLOCK, pick(me, d.table("known", [[int(v) for v in (a[c].notna() & b[c].notna())] for c in names])))
    colors = (BLUE, ALONG)
    here = calc("+", CLOCK, start)
    both = [(real.country, "", lines)]
    if real.other:
        both.append((real.other, "2", [_row(a[real.other]), _row(b[real.other])]))
    tops = [1.18 * max(float(a[c].max()), float(b[c].max())) for c in names]
    lows = [min(0.0, 1.15 * min(float(a[c].min()), float(b[c].min()))) for c in names]
    for name, panel, rows in both:
        mine = not panel
        k = names.index(name)
        for text, row, color in zip(real.pair, rows, colors, strict=True):
            d.line(years, row, color, f"{text}, %{{x}}<br>%{{y:.1f}} percent of GDP", panel, width=2.6)
        now = [pick(CLOCK, f) for f in full] if mine else [pick(CLOCK, _row(t[name].fillna(0.0))) for t in (a, b)]
        there = known if mine else pick(CLOCK, [int(v) for v in (a[name].notna() & b[name].notna())])
        for text, y, color in zip(real.pair, now, colors, strict=True):
            d.dot(here, y, color=color, panel=panel, hover=words(f"{text}: ", tenth(y), " percent of GDP"), visible=if_positive(there, True, False))  # fmt: skip
        top = pick(me, [round(v, 1) for v in tops]) if mine else round(tops[k], 1)
        low = pick(me, [round(v, 1) for v in lows]) if mine else round(lows[k], 1)
        anchor = {"anchor": "y2"} if panel else {}
        d.layout["xaxis" + panel] = axis("Year", range=[start - 0.5, LAST + 0.5]) | anchor
        d.layout["yaxis" + panel] = axis("Percent of GDP" if mine else "", range=[low, top]) | ({"anchor": "x2"} if panel else {})  # fmt: skip
        at = {"xref": "x" + panel + " domain" if panel else "x domain", "xanchor": "left", "yanchor": "bottom"}
        d.note(0, top, words("<b>", NAME, "</b>") if mine else f"<b>{name}</b>", INK, panel, **at, yshift=20)
        d.note(0, top, f'<span style="color:{colors[0]}">{first}</span> and <span style="color:{colors[1]}">{second}</span>', INK, panel, **at, yshift=3)  # fmt: skip
    if real.other:
        d.two_panels()
    d.layout["margin"] |= {"r": 20, "t": 44}
    year = pick(CLOCK, [str(t) for t in years])
    x, y = (pick(CLOCK, f) for f in full)
    gap = calc("-", x, y)
    if first == "exports":
        said = words(
            "In ", year, ", ", THE_NAME, " sold ", tenth(x), " percent of its GDP to other countries and bought ", tenth(y), " percent. ",
            if_positive(gap, words("So it had a trade surplus of ", tenth(gap), " percent."), words("So it had a trade deficit of ", tenth(calc("*", gap, -1)), " percent.")),
        )  # fmt: skip
        still = "In which years does the country buy more than it sells? Then choose another country."
        title = words("What ", THE_NAME, " sells and buys")
        source = f"Goods and services. Data: {BANK}."
    else:
        said = words(
            "In ", year, ", ", THE_NAME, " saved ", tenth(x), " percent of its GDP and invested ", tenth(y), " percent. ",
            if_positive(gap, words("So ", tenth(gap), " percent were left for other countries: NX = S − I = ", tenth(gap), "."), words("So ", tenth(calc("*", gap, -1)), " percent came from other countries: NX = S − I = ", tenth(gap), ".")),
        )  # fmt: skip
        still = "In which years does the country use goods of others, and in which years does it give goods away? Then choose another country."  # fmt: skip
        title = words("What ", THE_NAME, " saves and invests")
        source = f"{WHY}, so the two lines and the trade balance always fit. Data: {BANK}."
    said = if_positive(known, said, words("For ", year, ", the table has no numbers for ", THE_NAME, "."))
    if real.other:
        title = words(title, f", and the same for {the(real.other)}")
    d.source = source
    return d.finish(
        title,
        d.story([], [], still, [], said),
        [],
        [],
        "in percent of GDP",
        places=places,
        clock={"last": len(years) - 1, "zero": start, "unit": "", "pace": 450},
        height=440,
    )


def _whole_years(columns: tuple[str, ...]) -> list[pd.DataFrame]:
    """The countries with all parts of GDP in every year since 2000, the same ones for each graph."""
    invests, sells, buys = full_years("spending", ("I", "exports", "imports"), WORLD, SHOWN)
    every = {"exports": sells, "imports": buys, "investment": invests, "saving": invests + sells - buys}
    return [every[i] for i in columns]


def _far(xs: pd.DataFrame, ys: pd.DataFrame, end: float, low: float) -> list[str]:
    """The names of the countries outside the picture, year by year."""
    rows = []
    for t in xs.index:
        out = [c for c in xs if max(xs[c][t], ys[c][t]) > end or min(xs[c][t], ys[c][t]) < low]
        if not out:
            rows.append("")
            continue
        told = out[0] if len(out) == 1 else f"{', '.join(out[:-1])} and {out[-1]}"
        rows.append(f" Outside the picture: {told}. Choose one of them, and the picture becomes larger." if len(out) < 9 else f" {len(out)} countries are outside the picture.")  # fmt: skip
    return rows


def _all(country: str, columns: tuple[str, str], axes: tuple[str, str], end: float, low: float = 0.0):
    """One point for each country, a line at 45 degrees, and axes that grow when the country needs it."""
    xt, yt = _whole_years(columns)
    names = list(xt.columns)
    _, d, places = _cloud(_find(country, names, "spending"), names, {}, SHOWN - WORLD)
    me = d.now("me")

    def size(v: float, usual: float) -> float:
        return usual if v <= usual else float(-(-v * 1.05 // 10) * 10)

    far = pick(me, [size(max(xt[c].max(), yt[c].max()), end) for c in names])
    near = pick(me, [-size(-min(xt[c].min(), yt[c].min()), -low) if low or min(xt[c].min(), yt[c].min()) < 0 else 0.0 for c in names])  # fmt: skip
    xs, ys = (pick(CLOCK, d.table(i, [_row(t.loc[y]) for y in t.index])) for i, t in (("x", xt), ("y", yt)))
    d.line([near, far], [near, far], INK, width=2)
    x, y = _points(d, xs, ys, names, *(a.split(" (")[0].lower() for a in axes))
    d.layout["xaxis"] = axis(axes[0], range=[near, far])
    d.layout["yaxis"] = axis(axes[1], range=[near, far])
    d.layout["margin"] |= {"r": 24}
    year = words("In ", pick(CLOCK, [str(t) for t in xt.index]))
    outside = pick(CLOCK, _far(xt, yt, end, low))
    d.source = f"Only countries with data for every year from {WORLD} to {SHOWN}. Data: {BANK}"
    clock = {"last": SHOWN - WORLD, "zero": WORLD, "unit": "", "pace": 450}
    return d, places, names, (xs, ys), (x, y), (near, far), year, outside, clock


def _place(ends: tuple[object, object], part: float) -> dict:
    return calc("+", ends[0], calc("*", calc("-", ends[1], ends[0]), part))


def trade_world(country: str) -> Graph:
    """What each country sells to the others, and what it buys from them."""
    d, places, names, (xs, ys), (x, y), ends, year, outside, clock = _all(country, ("imports", "exports"), ("Imports (percent of GDP)", "Exports (percent of GDP)"), 110.0)  # fmt: skip
    d.note(_place(ends, 0.27), _place(ends, 0.78), "sells more than it buys", INK)
    d.note(_place(ends, 0.78), _place(ends, 0.2), "buys more than it sells", INK)
    buyers, gap = calc("sum", calc("above", xs, ys)), calc("-", y, x)
    nx = if_positive(
        gap,
        words("It sold more than it bought, so NX = ", tenth(gap), "."),
        words("It bought more than it sold, so NX = ", tenth(gap), "."),
    )
    first = words(year, ", ", THE_NAME, " sold ", tenth(y), " percent of its GDP to other countries and bought ", tenth(x), " percent. ", nx, " ", buyers, " of ", len(names), " countries bought more than they sold.", outside)  # fmt: skip
    still = "Find a large country and a small one. Which one trades more?"
    return d.finish(
        f"Who sells more than it buys? {len(names)} countries",
        d.story([], [], still, [], first),
        [],
        [],
        "NX = exports − imports",
        places=places,
        clock=clock,
        height=470,
    )


def balance_world(country: str) -> Graph:
    """What each country saves, and what it invests."""
    d, places, names, (xs, ys), (x, y), ends, year, outside, clock = _all(country, ("investment", "saving"), ("Investment (percent of GDP)", "Saving (percent of GDP)"), 60.0, -20.0)  # fmt: skip
    d.layout["xaxis"]["range"] = [0, ends[1]]
    d.note(_place((0, ends[1]), 0.24), _place(ends, 0.95), "saves more than it invests", SHIFT)
    d.note(_place((0, ends[1]), 0.76), _place(ends, 0.08), "invests more than it saves", ALONG)
    gap = calc("-", y, x)
    nx = if_positive(
        gap,
        words("The rest went to other countries: NX = S − I = ", tenth(gap), "."),
        words("The rest came from other countries: NX = S − I = ", tenth(gap), "."),
    )
    lack = calc("sum", calc("above", calc("-", xs, ys), 0))
    first = words(year, ", ", THE_NAME, " saved ", tenth(y), " percent of its GDP and invested ", tenth(x), " percent. ", nx, " ", lack, " of ", len(names), " countries invested more than they saved.", outside)  # fmt: skip
    still = "Compare China, India, and the United States. Who invests the most, and who needs goods from others?"
    d.source = f"{WHY}. {d.source}"
    return d.finish(
        f"Who saves more than it invests? {len(names)} countries",
        d.story([], [], still, [], first),
        [],
        [],
        "NX = S − I",
        places=places,
        clock=clock,
        height=470,
    )
