"""Public debt in real countries: one country, three groups of countries, and the bill for interest."""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from pymacro101._data import BANK, FISCAL, data
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro101._look import ALONG, BLUE, GAP, INK, QUIET, SHIFT, axis
from pymacro101._model import Model, Result
from pymacro101._say import tenth
from pymacro101._table import rounded
from pymacro101._words import near, the
from pymacro101.models._make import fast
from pymacro101.models.countries import _cloud, _find

FIRST, LAST = 2000, 2025
SHOWN = 2024  # the last year that is not a first estimate
GROUPS = {"high": ("rich countries", INK), "middle": ("middle-income countries", GAP), "low": ("poor countries", ALONG)}
MEANS = "gross debt of all levels of government"


@lru_cache
def _debts() -> pd.DataFrame:
    """One column for each country and one row for each year, for countries with at least ten years."""
    d = data("public debt").pivot(index="year", columns="country", values="debt")
    return d[[c for c in d if d[c].notna().sum() >= 10]]


@lru_cache
def _groups() -> pd.Series:
    """Rich, middle, or poor: the income group of today, by country."""
    d = data("interest bill").set_index("country").group
    return d.replace({"upper middle": "middle", "lower middle": "middle"})


@lru_cache
def _middles() -> pd.DataFrame:
    """The debt of the country in the middle of each group, year by year."""
    d = _debts().T
    return d.groupby(_groups().reindex(d.index)).median().T


def _row(values, empty: float | None = None) -> list[float | None]:
    return [empty if pd.isna(v) else near(v, 1) for v in values]


class RealDebt(Model):
    """The debt of a real government."""

    speak = "level"
    meaning = {"me": "the country"}
    graphs = {"path": "_draw_path", "groups": "_draw_groups", "world": "_draw_world"}
    country = ""
    other: str | None = None

    @property
    def data(self) -> pd.DataFrame:
        """The debt of each year, and how much it changed."""
        d = _debts()
        made = pd.DataFrame({"debt": d[self.country], "change": d[self.country].diff()})
        if self.other:
            made[f"debt of {self.other}"] = d[self.other]
        made.index = pd.Index([str(i) for i in made.index], name="year")
        return rounded(made, 1)

    def solve(self) -> Result:
        return Result(f"{self.name}: public debt in percent of output", self.data, self.plot)

    def _nothing(self, *_args, **_values):
        raise ValueError('These are real numbers of the past, so nothing can change here. Choose another country in the list of .plot(). To change a number, start a model with the debt of this country, for example pm.debt(debt=0.7).')  # fmt: skip

    change = predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        """The debt of one or two governments, year by year."""
        return _lines(self.country, self.other)

    def _draw_groups(self) -> Graph:
        """The same country beside the middle of the rich, the middle-income, and the poor countries."""
        return _lines(self.country, None, groups=True)

    def _draw_world(self) -> Graph:
        """The debt of many governments, and the part of their income that goes to interest."""
        return debt_world(self.country)


def real_debt(country: str, other: str | None = None, name: str | None = None) -> RealDebt:
    names = sorted(_debts())
    found = _find(country, names, "public debt")
    made = fast(RealDebt, name or found, {"me": float(names.index(found))}, [])
    made.country, made.other = found, None if other is None else _find(other, names, "public debt")
    return made


def _lines(country: str, other: str | None, groups: bool = False) -> Graph:
    d = _debts()
    names, years = sorted(d), [int(t) for t in d.index]
    n = SHOWN - years[0]
    _, paper, places = _cloud(country, names, {}, n)
    me = paper.now("me")
    shown = pick(me, paper.table("debt", [_row(d[c]) for c in names]))
    full = pick(me, paper.table("debt here", [_row(d[c], 0.0) for c in names]))
    known = pick(CLOCK, pick(me, paper.table("known", [[int(pd.notna(v)) for v in d[c]] for c in names])))
    # the first year with a number, so that a sentence can compare it with the year of the slider
    starts = [int(d[c].first_valid_index()) - years[0] for c in names]
    begin = pick(me, starts)
    lines = [(GROUPS[g][0], _row(_middles()[g]), GROUPS[g][1]) for g in GROUPS] if groups else []
    if other:
        lines.append((other, _row(d[other]), INK))
    most = max([0.0, *(max(v for v in row if v is not None) for _, row, _ in lines)])
    top = pick(me, [round((1.42 if groups else 1.22) * max(float(d[c].max()), most, 60.0), 1) for c in names])
    paper.line([years[0], years[-1]], [100, 100], QUIET, "", width=1.4, dash="dot")
    for text, row, color in lines:
        paper.line(years, row, color, f"{text}<br>%{{x}}: %{{y:.1f}} percent of output", width=2)
    paper.line(years, shown, BLUE, "%{x}<br>debt: %{y:.1f} percent of output", width=3)
    here = calc("+", CLOCK, years[0])
    now = pick(CLOCK, full)
    paper.dot(here, now, color=BLUE, hover=words(tenth(now), " percent of output"), visible=if_positive(known, True, False))  # fmt: skip
    paper.layout["xaxis"] = axis("Year", range=[years[0] - 0.5, years[-1] + 0.5])
    paper.layout["yaxis"] = axis("Public debt (percent of output)", range=[0, top])
    paper.layout["margin"] |= {"r": 20}
    at = {"xref": "paper", "xanchor": "left", "yanchor": "top"}
    paper.note(0.01, top, words("<b>", NAME, "</b>"), BLUE, **at, yshift=-4)
    for k, (text, _, color) in enumerate(lines):
        paper.note(0.01, top, text, color, **at, yshift=-22 - 18 * k)
    paper.note(years[-1], 100, "one year of output", QUIET, xanchor="right", yanchor="bottom", yshift=2)
    year = pick(CLOCK, [str(t) for t in years])
    both = d.notna() & d.shift(1).notna()
    up, many = ([int(v) for v in t.sum(axis=1)] for t in ((d.diff() > 0.05) & both, both))
    before = pick(begin, full)
    past = calc("-", CLOCK, begin)
    said = if_positive(
        known,
        words(
            "In ", year, ", the government of ", THE_NAME, " owed ", tenth(now), " percent of the output of one year.",
            if_positive(past, words(" In ", pick(begin, [str(t) for t in years]), ", it was ", tenth(before), " percent."), ""),
        ),
        words("For ", year, ", the table has no number for ", THE_NAME, "."),
    )  # fmt: skip
    if other:
        row = [f"{the(other)} owed {v:g} percent" if v is not None else f"{the(other)} has no number" for v in _row(d[other])]  # fmt: skip
        said = words(said, " In the same year, ", pick(CLOCK, row), ".")
    if groups:
        rows = [
            f" In the middle of each group, it was {a:g} percent in rich countries, {b:g} in middle-income countries, and {c:g} in poor countries."
            for a, b, c in zip(*(row for _, row, _ in lines), strict=True)
        ]
        said = words(said, pick(CLOCK, rows))
    said = words(said, if_positive(CLOCK, words(" The debt ratio rose in ", pick(CLOCK, up), " of ", pick(CLOCK, many), " countries in this year."), ""))  # fmt: skip
    still = "In which years does the line jump? Think of 2008 and 2020. Then choose another country."
    if groups:
        still = "Which group fell the most before 2012, and what has happened to it since then? Move the year to 2020."
    paper.source = f"The debt is the {MEANS}. {years[-1]} is a first estimate. Data: {FISCAL}."
    if groups:
        paper.source = f"The groups are those of today. The number of countries changes a little over the years. {years[-1]} is a first estimate. Data: {FISCAL}; {BANK}."  # fmt: skip
    title = words("The debt of the government of ", THE_NAME)
    if other:
        title = words("The debt of ", THE_NAME, f" and of {the(other)}")
    if groups:
        title = words("The debt of ", THE_NAME, " and of three groups of countries")
    return paper.finish(
        title,
        paper.story([], [], still, [], said),
        [],
        [],
        "gross debt, in percent of output",
        places=places,
        clock={"last": len(years) - 1, "zero": years[0], "unit": "", "pace": 600},
        height=440,
    )


def debt_world(country: str) -> Graph:
    """One point for each country: how much its government owes, and how much of its income goes to interest."""
    bills = data("interest bill").set_index("country")
    owed = data("public debt")
    owed = owed[owed.year == 2022].set_index("country").debt
    d = pd.DataFrame({"debt": owed, "interest": bills.interest, "group": _groups()}).dropna()
    names = sorted(d.index)
    d = d.loc[names]
    me = _find(country, sorted(owed.index), "public debt")
    if me not in names:
        raise ValueError(f"The World Bank has no interest bill for {the(me)} in 2022, so this graph leaves it out.")
    _, paper, places = _cloud(me, names, {}, 2022)
    xs, ys = paper.table("owed", _row(d.debt)), paper.table("paid", _row(d.interest))
    colors = [GROUPS[g][1] if g != "high" else SHIFT for g in d.group]
    paper.data.append(
        {
            "type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": names,
            "marker": {"color": colors, "size": 9, "opacity": 0.75, "line": {"color": "white", "width": 1}},
            "hovertemplate": "<b>%{text}</b><br>debt: %{x:.0f} percent of output<br>interest: %{y:.1f} percent of revenue<extra></extra>",
        }
    )  # fmt: skip
    turn = paper.now("me")
    x, y = pick(turn, xs), pick(turn, ys)
    paper.dot(x, y, "", color=BLUE, hover=words("<b>", NAME, "</b><br>debt: ", tenth(x), " percent of output<br>interest: ", tenth(y), " percent of revenue"))  # fmt: skip
    paper.data[-1]["marker"]["size"] = 14
    paper.note(x, y, words("<b>", NAME, "</b>"), BLUE, yanchor="bottom", yshift=10)
    wide, tall = 200, 105
    far = int((d.debt > wide).sum())
    paper.layout["xaxis"] = axis("Public debt (percent of output)", range=[0, wide])
    paper.layout["yaxis"] = axis("Interest (percent of government revenue)", range=[0, tall])
    paper.layout["margin"] |= {"r": 20}
    for k, (text, color) in enumerate((("poor countries", ALONG), ("middle-income countries", GAP), ("rich countries", SHIFT))):  # fmt: skip
        paper.note(wide, tall, f"{text} ●", color, xanchor="right", yanchor="top", xshift=-6, yshift=-5 - 18 * k)
    middle = d.groupby("group").interest.median()
    likes = []  # the country with nearly the same debt and the most different bill
    for c in names:
        alike = d[(d.debt - d.debt[c]).abs() <= 6].drop(c)
        far_one = (alike.interest - d.interest[c]).abs().idxmax() if len(alike) else ""
        likes.append(f" {the(far_one)[0].upper() + the(far_one)[1:]} had nearly the same debt, {near(d.debt[far_one]):.0f} percent, and paid {near(d.interest[far_one], 1):.1f} percent." if far_one else "")  # fmt: skip
    told = words(
        "In 2022, the government of ", THE_NAME, " owed ", tenth(x), " percent of output, and interest took ", tenth(y), " percent of the revenue of the central government.",
        pick(turn, paper.table("alike", likes)),
        f" In the middle of each group, this part was {near(middle['high']):.0f} percent in rich countries, {near(middle['middle']):.0f} in middle-income countries, and {near(middle['low']):.0f} in poor countries.",
    )  # fmt: skip
    still = "Where are the green points, and where are the orange ones? Find two countries with the same debt and very different bills."  # fmt: skip
    outside = f"{far} {'country is' if far == 1 else 'countries are'} outside the picture. " if far else ""
    paper.source = f"{outside}The debt is the {MEANS}, and the interest is that of the central one. Data: {FISCAL}; {BANK}."  # fmt: skip
    return paper.finish(
        f"The debt and the interest bill of {len(names)} governments",
        paper.story([], [], still, [], told),
        [],
        [],
        "one point for each country, in 2022",
        places=places,
        height=480,
    )
