"""Real countries: the models of the other files beside the data of the world."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro101._data import BANK, PENN, average_growth, country_name, data, full_years
from pymacro101._draw import Drawing
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro101._look import BLUE, GAP, GRAY, INK, axis
from pymacro101._model import Model, Result
from pymacro101._say import goes, minus, tenth
from pymacro101._words import clean, the
from pymacro101.models._make import fast

LAST = 2023  # the last year with data for most countries
SPAN = 30  # the longest average
FIRST_TRADE = 2000
SAMPLE = "Only countries with data for every year"


class World(Model):
    """A cloud of countries. `me` is the number of the country with a name, and it has no slider."""

    speak = "level"
    meaning = {"me": "the country with a name", "output growth": "growth of output, percent a year"}
    limits = {"output growth": (-50, 1000, "It is a growth rate in percent a year.")}
    reach = {"output growth": (-2.0, 10.0)}


def _cloud(me: str, countries: list[str], numbers: dict[str, float], year: int) -> tuple[World, Drawing, dict]:
    here = {i: float(n) for n, i in enumerate(countries)}
    rows = [f"{i} = {v}" for i, v in ({"me": here[me]} | numbers).items()]
    model = World("\n".join([*rows, "zero = 0 × me"]), me)
    places = {
        "label": "Find a country",
        "stays": True,  # the other sliders do not change the country
        "list": [{"name": i, "the": the(i), "numbers": {"me": here[i]}} for i in sorted(countries)],
    }
    return model, Drawing(model, year=year), places


def _points(d: Drawing, xs: dict, ys: dict, names: list[str], x_words: str, y_words: str) -> tuple[dict, dict]:
    """A gray point for each country, and a blue one with a name."""
    hover = f"<b>%{{text}}</b><br>{x_words}: %{{x:.1f}}<br>{y_words}: %{{y:.1f}}<extra></extra>"
    dots = {"color": GRAY, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}}
    d.data.append(
        {"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": names, "marker": dots, "hovertemplate": hover}
    )
    mine = pick(d.now("me"), xs), pick(d.now("me"), ys)
    hover = words("<b>", NAME, f"</b><br>{x_words}: ", tenth(mine[0]), f"<br>{y_words}: ", tenth(mine[1]))
    d.dot(*mine, "", "top center", BLUE, hover, cliponaxis=True)
    d.note(*mine, words("<b>", NAME, "</b>"), BLUE, yanchor="bottom", yshift=9)
    d.data[-1]["marker"]["size"] = 13
    return mine


def _outside(xs: dict, ys: dict, ends: tuple[float, float]) -> dict:
    """A few countries can have values far away from all the others."""
    out = calc("sum", calc("most", calc("above", xs, ends[1]), calc("above", ys, ends[1])))
    return if_positive(
        out,
        words(" ", out, if_positive(calc("-", out, 1), " countries are", " country is"), " outside the picture."),
        "",
    )


def _lists(tables: list[pd.Series]) -> list[list[float]]:
    return [[clean(round(v, 2)) for v in t] for t in tables]


def _distance(ys: object, line: object, n: int) -> dict:
    """How far the countries are from the line, up or down, on average."""
    return calc("/", calc("sum", calc("size", calc("-", ys, line))), n)


def _span(first: str = "the last ") -> dict:
    return if_positive(calc("-", CLOCK, 1), words(first, CLOCK, " years"), f"one year, {LAST}")


def money_world(model: Model, country: str) -> Graph:
    """The growth of money and inflation in many countries, as an average of 1 to 30 years."""
    growth, prices = full_years("money", ("money_growth", "inflation"), LAST - SPAN + 1, LAST)
    names = list(growth.columns)
    me = _find(country, names, "money")
    start = model["output growth"] if "output growth" in model._letters() else 3.0
    w, d, places = _cloud(me, names, {"output growth": start}, 1)
    w.name = w.place = me
    each = range(1, SPAN + 1)
    turn = calc("-", CLOCK, 1)
    xs_all, ys_all = (
        d.table(i, _lists([average_growth(t, n) for n in each])) for i, t in (("x", growth), ("y", prices))
    )
    xs, ys = pick(turn, xs_all), pick(turn, ys_all)
    ends = (-10, 60)
    d.line(list(ends), [calc("-", x, d.now("output growth")) for x in ends], INK, width=2)
    d.note(48, calc("-", 48, d.now("output growth")), "the model", INK, xanchor="right", yanchor="bottom", xshift=-6)
    x, y = _points(d, xs, ys, names, "growth of money", "inflation")
    d.layout["xaxis"] = axis("Growth of money (percent a year)", range=list(ends))
    d.layout["yaxis"] = axis("Inflation (percent a year)", range=list(ends))
    d.layout["margin"] |= {"r": 24}
    rule = calc("-", xs, d.now("output growth"))
    miss = _distance(ys, rule, len(names))
    alone = _distance(pick(0, ys_all), calc("-", pick(0, xs_all), d.now("output growth")), len(names))
    first = words("Average of ", _span(), ". ", THE_NAME, ": money ", _moves(x), ", and prices ", _moves(y), ". The countries are ", tenth(miss), " points away from the line on average", if_positive(turn, words(", and ", tenth(alone), " points with one year alone."), "."), _outside(xs, ys, ends))  # fmt: skip
    play = "Press Play: the average covers more and more years. When does the link become clear?"
    still = if_positive(turn, "", play)
    lower = calc("-", d.now("output growth"), d.start("output growth"))
    tell = words(
        "the whole line moves ",
        if_positive(lower, "down", "up"),
        " by ",
        tenth(calc("size", lower)),
        if_positive(calc("size", calc("-", calc("size", lower), 1)), " points", " point"),
    )
    note = {"moved": ["output growth"], "text": "An island with more goods can use more money without higher prices."}
    story = d.story([], ["output growth"], still, [note], first, [tell])
    d.source = f"{SAMPLE} from {LAST - SPAN + 1} to {LAST}. Data: {BANK}"
    return d.finish(
        words("Do prices follow money in ", len(names), " countries?"),
        story,
        d.sliders(["output growth"]),
        [],
        "the model: inflation = growth of money − growth of output",
        places=places,
        clock={"first": 1, "last": SPAN, "unit": "years:", "pace": 350},
        height=470,
    )


def _moves(x: object) -> dict:
    return if_positive(x, words("grew by ", tenth(x), " percent a year"), words("fell by ", tenth(minus(x)), " percent a year"))  # fmt: skip


def currency_world(country: str) -> Graph:
    """Inflation and the price of the dollar in many countries, as an average of 1 to 30 years."""
    dollar, prices = full_years("currency", ("dollar_price", "inflation"), LAST - SPAN, LAST)
    home = prices["United States"]
    names = [i for i in dollar.columns if i != "United States"]
    me = _find(country, names, "currency")
    _, d, places = _cloud(me, names, {}, 1)
    dear, faster = [], []
    for n in range(1, SPAN + 1):
        dear.append(100 * ((dollar[names].iloc[-1] / dollar[names].iloc[-1 - n]) ** (1 / n) - 1))
        faster.append(average_growth(prices[names], n) - average_growth(home.to_frame(), n).iloc[0])
    turn = calc("-", CLOCK, 1)
    xs_all, ys_all = d.table("x", _lists(faster)), d.table("y", _lists(dear))
    xs, ys = pick(turn, xs_all), pick(turn, ys_all)
    ends = (-20, 60)
    d.line(list(ends), list(ends), INK, width=2)
    d.note(50, 50, "the model", INK, xanchor="right", yanchor="bottom", xshift=-6)
    x, y = _points(d, xs, ys, names, "more inflation than the United States", "the dollar became more expensive")
    d.layout["xaxis"] = axis("Inflation, own − United States (percent a year)", range=list(ends))
    d.layout["yaxis"] = axis("Rise of the price of a dollar (percent a year)", range=list(ends))
    d.layout["margin"] |= {"r": 24}
    miss, alone = _distance(ys, xs, len(names)), _distance(pick(0, ys_all), pick(0, xs_all), len(names))
    more = if_positive(x, words(tenth(x), " points more"), words(tenth(minus(x)), " points less"))
    price = if_positive(y, words("rose by ", tenth(y)), words("fell by ", tenth(minus(y))))
    first = words("Average of ", _span(), ". ", THE_NAME, ": inflation was ", more, " than in the United States, and the price of a dollar ", price, " percent a year. The countries are ", tenth(miss), " points away from the line on average", if_positive(turn, words(", and ", tenth(alone), " points with one year alone."), "."), _outside(xs, ys, ends))  # fmt: skip
    play = "Does a currency lose value when prices at home rise faster than in other countries? Press Play."
    still = if_positive(turn, "", play)
    story = d.story([], [], still, [], first)
    d.source = f"{SAMPLE} from {LAST - SPAN} to {LAST}. Data: {PENN}; {BANK}"
    return d.finish(
        words("Prices and currencies in ", len(names), " countries"),
        story,
        [],
        [],
        "the model: E = foreign P / P, so a country with more inflation has a currency that loses value",
        places=places,
        clock={"first": 1, "last": SPAN, "unit": "years:", "pace": 350},
        height=470,
    )


def trade_world(country: str) -> Graph:
    """What each country sells to the others, and what it buys from them."""
    sells, buys = full_years("spending", ("exports", "imports"), FIRST_TRADE, LAST)
    names = list(sells.columns)
    me = _find(country, names, "spending")
    _, d, places = _cloud(me, names, {}, LAST - FIRST_TRADE)
    xs, ys = (pick(CLOCK, d.table(i, _lists([t.loc[y] for y in t.index]))) for i, t in (("x", buys), ("y", sells)))
    ends = (0, 110)
    d.line(list(ends), list(ends), INK, width=2)
    d.note(30, 86, "sells more than it buys", INK)
    d.note(86, 22, "buys more than it sells", INK)
    x, y = _points(d, xs, ys, names, "imports", "exports")
    d.layout["xaxis"] = axis("Imports (percent of GDP)", range=list(ends))
    d.layout["yaxis"] = axis("Exports (percent of GDP)", range=list(ends))
    d.layout["margin"] |= {"r": 24}
    buyers = calc("sum", calc("above", xs, ys))
    gap = calc("-", y, x)
    year = words("In ", pick(CLOCK, [str(t) for t in range(FIRST_TRADE, LAST + 1)]))
    nx = if_positive(
        gap,
        words("It sold more than it bought, so NX = ", tenth(gap), "."),
        words("It bought more than it sold, so NX = ", tenth(gap), "."),
    )
    first = words(year, ", ", THE_NAME, " sold ", tenth(y), " percent of its GDP to other countries and bought ", tenth(x), " percent. ", nx, " ", buyers, " of ", len(names), " countries bought more than they sold.", _outside(xs, ys, ends))  # fmt: skip
    still = "Find a large country and a small one. Which one trades more?"
    story = d.story([], [], still, [], first)
    d.source = f"{SAMPLE} from {FIRST_TRADE} to {LAST}. Data: {BANK}"
    return d.finish(
        words("Who sells more than it buys?"),
        story,
        [],
        [],
        "NX = exports − imports",
        places=places,
        clock={"last": LAST - FIRST_TRADE, "zero": FIRST_TRADE, "unit": "", "pace": 450},
        height=470,
    )


def _find(country: str, names: list[str], table: str) -> str:
    """The country in the picture. Some countries are in the data, but not for all years."""
    every = data(table).drop_duplicates("country")
    found = country_name(country, every.country, every.code, table)
    if found not in names:
        raise ValueError(f"{found} has no data for some of the years, so this graph leaves it out.")
    return found


# One country: the parts of its GDP ---------------------------------------------------------------------


def spending_of(country: str, year: int | None) -> tuple[str, int, dict[str, float]]:
    d = data("spending")
    name = country_name(country, d.country, d.code, "spending")
    d = _whole(d)[lambda t: t.country == name].set_index("year")
    if d.empty:
        raise ValueError(f"The parts of GDP of {the(name)} do not add up to 100 percent in the data.")
    if year is None:
        year = int(d.index[d.index <= LAST].max())
    if year not in d.index:
        raise ValueError(f"{name} has no complete data for {year}. Its last year is {d.index.max()}.")
    return name, year, {i: clean(round(float(d.loc[year, i]), 1)) for i in PARTS}


PARTS = ("C", "I", "G", "exports", "imports")


def _whole(d: pd.DataFrame) -> pd.DataFrame:
    """In some countries the parts come from different sources and miss the total. They would confuse a student."""
    return d[(d.C + d.I + d.G + d.exports - d.imports - 100).abs() <= 0.5]


def spending_places(year: int) -> dict:
    d = _whole(data("spending"))
    d = d[d.year == year].sort_values("country")
    return {
        "label": "Go to a country",
        "list": [
            {
                "name": r.country,
                "the": the(r.country),
                "numbers": {i: clean(round(float(getattr(r, i)), 1)) for i in PARTS},
            }  # fmt: skip
            for r in d.itertuples()
        ],
    }


# One country: its trend and its good and bad years --------------------------------------------------------

BENDS = (None, 1000.0, 200.0, 50.0, 12.0, 3.0)  # how strongly a bend of the trend counts: never, or less and less


def trend_of(output: np.ndarray, strength: float | None) -> np.ndarray:
    """A smooth line through the logarithms of output. Without a strength, it is a line that never bends."""
    y, n = np.log(output), len(output)
    if strength is None:
        t = np.arange(n)
        return np.exp(np.polyval(np.polyfit(t, y, 1), t))
    bend = np.diff(np.eye(n), 2, axis=0)
    return np.exp(np.linalg.solve(np.eye(n) + strength * bend.T @ bend, y))


class RealCycle(Model):
    """Output of a real country, year by year, and a trend that the student chooses."""

    whole = ("bend",)
    meaning = {"bend": "how much the trend may bend"}
    limits = {"bend": (0, len(BENDS) - 1, "0 is a straight line, and 5 bends the most.")}
    reach = {"bend": (0.0, len(BENDS) - 1.0)}
    graphs = {"path": "_draw_path"}
    speak = "level"
    example = "bend = 2"
    series: pd.Series
    label, source = "Output", ""

    @property
    def table(self) -> pd.DataFrame:
        """Output, its trend, and the gap between them, for each year."""
        output = self.series.to_numpy(float)
        trend = trend_of(output, BENDS[int(self["bend"])])
        gap = 100 * (output / trend - 1)
        index = pd.Index([str(i) for i in self.series.index], name="year")
        return pd.DataFrame({"output": output, "trend": trend, "gap": gap.round(2)}, index=index)

    def solve(self) -> Result:
        return Result(f"{self.name}: output, trend, and output gap (x)", self.table.rename(columns={"gap": "x"}), self.plot)  # fmt: skip

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so only the trend can change: .change(bend=4), or the slider in .plot().")  # fmt: skip

    predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        """Output and its trend above, and the gap between them below."""
        d = Drawing(self)
        d.shift = ["bend"]
        output, years = self.series.to_numpy(float), [int(t) for t in self.series.index]
        trends = [trend_of(output, s) for s in BENDS]
        gaps = [100 * (output / t - 1) for t in trends]
        trend = pick(d.now("bend"), [[float(f"{v:.6g}") for v in t] for t in trends])
        gap = pick(d.now("bend"), [[round(float(v), 2) for v in g] for g in gaps])
        d.line(years, output.tolist(), BLUE, "%{x}<br>output: %{y:,.4~r}")
        d.line(years, trend, INK, "%{x}<br>trend: %{y:,.4~r}", width=2)
        d.data.append(
            {"type": "bar", "x": years, "y": gap, "xaxis": "x2", "yaxis": "y2", "marker": {"color": GAP}}
            | {"hovertemplate": "%{x}<br>output gap: %{y:.1f} percent<extra></extra>"}
        )
        high = max(output.max(), *(t.max() for t in trends))
        d.layout["xaxis"] = axis("Year")
        d.layout["yaxis"] = axis(self.label, range=[0, 1.08 * float(high)])
        d.layout["xaxis2"] = axis("Year", anchor="y2")
        size = level(5, pick(d.now("bend"), [1.1 * float(np.abs(g).max()) for g in gaps]))
        d.layout["yaxis2"] = axis("Output gap, x (percent)", anchor="x2", range=[minus(size), size])
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        end = len(years) // 2
        d.note(years[end], pick(d.now("bend"), [float(t[end]) for t in trends]), "trend", INK, yanchor="top", xanchor="left", yshift=-10, xshift=6)  # fmt: skip
        worst = [int(np.argmin(g)) for g in gaps]
        best = [int(np.argmax(g)) for g in gaps]
        named = [str(t) if t >= 1000 else f"year {t}" for t in years]
        say = [
            f"The worst year is {named[a]}, {_one(-g[a])} percent below the trend. The best year is {named[b]}, {_one(g[b])} percent above it."
            for g, a, b in zip(gaps, worst, best, strict=True)
        ]
        first = words(pick(d.now("bend"), say))
        still = "Move bend. Which bad years stay bad with every trend, and which ones disappear?"
        large = [pick(b, [float(np.abs(g).mean()) for g in gaps]) for b in (d.now("bend"), d.start("bend"))]
        tell = [
            goes(d, "the usual distance from the trend", tenth(large[0]), tenth(large[1]), " percent"),
        ]
        notes = [
            {
                "moved": ["bend"],
                "text": if_positive(
                    calc("-", d.now("bend"), d.start("bend")),
                    "A trend that bends a lot follows output, so little is left for good and bad years.",
                    "A stiff trend turns long changes of growth into very long good or bad times.",
                ),
            }
        ]
        story = d.story([], ["bend"], still, notes, first, tell)
        d.source = self.source
        return d.finish(
            words("Good and bad years in ", THE_NAME),
            story,
            d.sliders(["bend"]),
            [],
            "x = 100 × (Y − potential Y) / potential Y, and the trend stands for potential Y",
            ratio="offer",
        )


def _one(x: float) -> str:
    return f"{x:.1f}".removesuffix(".0")


def real_cycle(country: str | None = None, output: object = None, name: str | None = None) -> RealCycle:
    """Output of a country of the data, or a table of the student with one number for each year."""
    if country is not None:
        d = data("output")
        found = country_name(country, d.country, d.code, "output")
        series = d[d.country == found].set_index("year").output
        label, source = "Output (billions of 2021 dollars)", f"Output without the effect of prices. Data: {PENN}"
    else:
        found, label, source = "your economy", "Output", ""
        series = output if isinstance(output, pd.Series) else pd.Series(output)
        series = pd.to_numeric(series, errors="coerce").dropna().astype(float)
        if len(series) < 5 or not (series > 0).all():
            raise ValueError("The trend needs at least five years, and every number has to be larger than zero.")
    made = fast(RealCycle, name or found, {"bend": 2}, [])
    made.series, made.label, made.source = series, label, source
    return made
