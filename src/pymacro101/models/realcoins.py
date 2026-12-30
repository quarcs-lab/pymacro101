"""The money of real countries: its value in dollars, and the prices of all output, compared with the United States."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro101._data import PENN, data
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro101._look import ALONG, BLUE, QUIET, axis
from pymacro101._model import Model, Result
from pymacro101._say import tenth
from pymacro101._words import DOLLARS_SINCE, clean, near, stored, sucre, the
from pymacro101.models._make import fast
from pymacro101.models.countries import _cloud, _find, currency_world

FIRST, LAST, USUAL = 1970, 2023, 2000
YEARS = [str(t) for t in range(FIRST, LAST + 1)]
# their price levels jump by a factor of ten and more from one year to the next, or their money lost all its value
BROKEN = ("Bermuda", "Sint Maarten", "Turks and Caicos Islands", "Venezuela")
OFFICIAL = "These are official exchange rates. In a country with a fixed price of the dollar, people may pay more."


@lru_cache
def _tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The price of a dollar and the price level: one column for each country, and one row for each year."""
    d = data("currency")
    d = d[d.year.between(FIRST, LAST) & ~d.country.isin([*BROKEN, "United States"])]
    dollar, prices = (d.pivot(index="year", columns="country", values=i) for i in ("dollar_price", "price_level"))
    full = [c for c in dollar if dollar[c].notna().sum() >= 20 and dollar[c].iloc[-1] > 0]
    return dollar[full], 100 * prices[full]


def _short(v: float, n: int) -> float:
    return clean(float(f"{v:.{n}g}"))


class RealCurrency(Model):
    """The currency of a real country."""

    speak = "level"
    meaning = {"me": "the country", "since": "the year in which the currency is 100"}
    dates = ("since",)
    whole = ("since",)
    graphs = {"value": "_draw_value", "prices": "_draw_prices", "world": "_draw_world"}
    country = ""
    other: str | None = None

    @property
    def data(self) -> pd.DataFrame:
        dollar, prices = _tables()
        made = {}
        for c in (self.country, self.other):
            if c:
                end = "" if c == self.country else f" of {c}"
                made["price of a dollar" + end] = dollar[c]
                made["price level" + end] = prices[c].map(lambda v: near(v, 1))
        made = pd.DataFrame(made)
        made.index = pd.Index([str(i) for i in made.index], name="year")
        return made.dropna()

    def solve(self) -> Result:
        return Result(f"{self.name}: the price of one US dollar, and prices compared with the United States (= 100)", self.data, self.plot)  # fmt: skip

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so nothing can change here. Choose another country in the list of .plot(), or start a model with numbers of your own, such as pm.currency(fixed=False).")  # fmt: skip

    change = predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_value(self) -> Graph:
        """The value of the currency in dollars, compared with one year."""
        return _value(self)

    def _draw_prices(self) -> Graph:
        """Are the prices of all output in this country lower or higher than in the United States?"""
        return _level(self)

    def _draw_world(self) -> Graph:
        """The place of this country in the cloud of all currencies."""
        return currency_world(self.country)


def real_currency(country: str, other: str | None = None, since: int | None = None, name: str | None = None) -> RealCurrency:  # fmt: skip
    names = sorted(_tables()[0])
    found = _one(country, names)
    if since is None:
        since = USUAL
    if isinstance(since, bool) or not isinstance(since, (int, np.integer)) or not FIRST <= since <= LAST - 1:
        raise ValueError(f"since= needs a year from {FIRST} to {LAST - 1}, such as since=1994, not {since!r}.")
    made = fast(RealCurrency, name or found, {"me": float(names.index(found)), "since": float(since)}, [])
    made.country, made.other = found, None if other is None else _one(other, names)
    return made


def _one(country: str, names: list[str]) -> str:
    if str(country).strip().lower() in ("united states", "usa", "us", "united states of america"):
        raise ValueError("Here, the dollar measures all other currencies, so choose another country than the United States.")  # fmt: skip
    return _find(country, names, "currency")


def _start(real: RealCurrency, numbers: dict[str, float]):
    dollar, prices = _tables()
    names = sorted(dollar)
    model, d, places = _cloud(real.country, names, numbers, LAST - FIRST)
    return d, places, names, dollar, prices, model


def _begins(table: pd.DataFrame, names: list[str]) -> list[int]:
    """The first year with a number. The new countries of 1990 have none before."""
    return [int(table[c].first_valid_index()) for c in names]


def _late(first: object, here: object, who: object) -> dict:
    """The numbers of Russia begin in 1990, because the graph asks for an earlier year."""
    return if_positive(calc("-", first, here), words(" The numbers of ", who, " begin in ", pick(calc("-", first, FIRST), YEARS), "."))  # fmt: skip


def _value(real: RealCurrency) -> Graph:
    """100 × the price of a dollar in the first year, divided by its price now. A higher line is a stronger currency."""
    d, places, names, dollar, _, model = _start(real, {"since": real["since"]})
    model.dates = model.whole = ("since",)
    model.reach = model.reach | {"since": (float(FIRST), float(LAST - 1))}
    model.limits = model.limits | {"since": (FIRST, LAST - 1, "The table begins in 1970 and ends in 2023.")}
    model.meaning["since"] = d.meaning["since"] = "the year in which the currency is 100"
    years = list(range(FIRST, LAST + 1))
    me, since, begins = d.now("me"), d.now("since"), _begins(dollar, names)
    late = [(pick(me, begins), THE_NAME)]
    if real.other:
        late.append((begins[names.index(real.other)], the(real.other)))
    first = since  # the picture begins in the first year in which all of its countries have a number
    for year, _ in late:
        first = calc("most", first, year)
    begin = calc("-", first, FIRST)
    rows = [[None if pd.isna(v) else _short(float(v), 5) for v in dollar[c].reindex(years)] for c in names]
    # the years before the first number are never shown, but every sum needs an answer
    whole = [[_short(float(v), 5) for v in dollar[c].reindex(years).bfill()] for c in names]
    mine, full = pick(me, d.table("dollar", rows)), pick(me, d.table("dollar here", whole))
    seen = calc("above", years, calc("-", first, 0.5))  # 1 for each year of the picture
    shown = [(mine, full, BLUE, NAME)]
    if real.other:
        k = names.index(real.other)
        shown.append((rows[k], whole[k], ALONG, real.other))
    highs, lows, told = [], [], []
    here = calc("most", CLOCK, begin)
    at_year = calc("+", here, FIRST)
    for row, all_, color, name in shown:
        base = pick(begin, all_)
        index = calc("/", calc("*", base, 100), all_)
        d.line(years, calc("/", calc("*", base, 100), row), color, "%{x}<br>%{y:.3~g}", width=2.8)
        inside = calc("*", index, seen)
        highs.append(calc("max", inside))
        lows.append(calc("/", 1, calc("max", calc("/", seen, index))))
        now = pick(here, index)
        d.dot(at_year, now, color=color, hover=words(name, ": ", now))
        told.append((now, base, pick(here, all_)))
    top = calc("most", *highs) if len(highs) > 1 else highs[0]
    low = calc("least", *lows) if len(lows) > 1 else lows[0]
    d.line([FIRST, LAST], [100, 100], QUIET, width=1.4, dash="dot")
    d.layout["xaxis"] = axis("Year", range=[calc("-", first, 0.5), LAST + 0.5])
    # equal steps are equal multiples, as in the graphs of income over many years
    ends = [
        calc("-", calc("log2", calc("least", low, 50)), 0.25),
        calc("+", calc("log2", calc("most", top, 150)), 0.45),
    ]
    ends = [calc("*", v, 0.30102999566398114) for v in ends]  # from powers of 2 to powers of 10
    tens = [10.0**k for k in range(-9, 13)]
    small = calc("-", 3.2, calc("-", ends[1], ends[0]))  # a wide picture has room for the powers of ten only
    ticks = {
        "tickvals": if_positive(small, [k * t for t in tens for k in (1, 2, 5)], tens),
        "ticktext": if_positive(small, [f"{k * t:,g}" for t in tens for k in (1, 2, 5)], [f"{t:,g}" for t in tens]),
    }
    d.layout["yaxis"] = axis("Value in dollars (first year = 100)", type="log", range=ends) | ticks
    d.layout["margin"] |= {"r": 20, "t": 26 + 18 * (len(shown) - 1)}
    for n, (_, _, color, name) in enumerate(reversed(shown)):
        d.note(0, 1, words("<b>", name, "</b>"), color, xref="paper", yref="paper", xanchor="left", yanchor="bottom", yshift=3 + 18 * n)  # fmt: skip
    year = words(pick(here, [str(t) for t in years]))
    now, base, price = told[0]
    old = words(pick(begin, [str(t) for t in years]))
    change = calc("-", now, 100)
    later = calc("-", at_year, calc("+", first, 0.5))
    said = if_positive(
        later,
        words(
            "In ", old, ", a dollar cost ", _price(base), " in the money of ", THE_NAME, ", and in ", year, " it cost ", _price(price), ". So the currency was ",
            if_positive(calc("-", change, 0.5), words(calc("round", change), " percent stronger."), if_positive(calc("-", calc("*", change, -1), 0.5), if_positive(calc("-", now, 1), words(tenth(calc("*", change, -1)), " percent weaker."), "worth less than 1 percent of its old value."), "worth as much as before.")),
        ),
        words("In ", old, ", a dollar cost ", _price(base), " in the money of ", THE_NAME, ". This year is 100."),
    )  # fmt: skip
    if real.other:
        also = told[1][0]
        said = words(said, f" The currency of {the(real.other)} was ", if_positive(calc("-", also, 1), words("at ", tenth(also), "."), "worth less than 1 percent of its old value."))  # fmt: skip
    said = words(said, *(_late(year, since, who) for year, who in late))
    lost = " " + sucre("the line does not show the fall of the sucre")
    said = words(said, if_positive(calc("-", DOLLARS_SINCE - 0.5, first), lost if real.other == "Ecuador" else pick(me, [lost if i == "Ecuador" else "" for i in names]), ""))
    still = "Did the currency fall in one year, or slowly over many years? Move since to another year."
    d.source = f"A higher line is a stronger currency. The news often shows the price of a dollar, and then higher is weaker. {OFFICIAL} Data: {PENN}."  # fmt: skip
    title = words("The money of ", THE_NAME, f" and of {the(real.other)}" if real.other else "", " in dollars")
    return d.finish(
        title,
        d.story([], [], still, [], said),
        d.sliders(["since"]),
        [],
        "value of the currency = 100 × price of a dollar in the first year / price of a dollar now",
        places=places,
        clock={"last": len(years) - 1, "zero": FIRST, "unit": "", "pace": 300},
        height=440,
    )


def _price(x: object) -> dict:
    """The money of some countries lost so many zeros that its old price of a dollar is close to nothing."""
    return if_positive(calc("-", x, 1e-5), words(x), "almost nothing")


def _level(real: RealCurrency) -> Graph:
    """The price level of a country in dollars, compared with the one of the United States in the same year."""
    d, places, names, _, prices, _ = _start(real, {})
    years = list(range(FIRST, LAST + 1))
    me, begins = d.now("me"), _begins(prices, names)
    rows = [[None if pd.isna(v) else stored(v, 1) for v in prices[c].reindex(years)] for c in names]
    whole = [[stored(v, 1) for v in prices[c].reindex(years).bfill()] for c in names]
    mine, full = pick(me, d.table("prices", rows)), pick(me, d.table("prices here", whole))
    most = [max(v for v in row if v is not None) for row in rows]
    shown, at_year = [(mine, full, BLUE, NAME)], calc("+", CLOCK, FIRST)
    late = [pick(me, begins)]
    if real.other:
        k = names.index(real.other)
        shown.append((rows[k], whole[k], ALONG, real.other))
        late.append(begins[k])
        most = [max(v, most[k]) for v in most]
    for (row, all_, color, name), begins_ in zip(shown, late, strict=True):
        d.line(years, row, color, "%{x}<br>price level: %{y:.0f}", width=2.8)
        d.dot(
            at_year, pick(CLOCK, all_), color=color, hover=words(name, ": ", tenth(pick(CLOCK, all_))),
            visible=if_positive(calc("-", begins_, at_year), False, True),
        )  # fmt: skip
    d.line([FIRST, LAST], [100, 100], QUIET, width=1.4, dash="dot")
    d.layout["xaxis"] = axis("Year", range=[FIRST - 0.5, LAST + 0.5])
    d.layout["yaxis"] = axis(
        "Price level (United States = 100)", range=[0, level(120, calc("*", pick(me, most), 1.12))]
    )
    d.layout["margin"] |= {"r": 20, "t": 26 + 18 * len(shown)}
    for n, (_, _, color, name) in enumerate(reversed([*shown, (0, 0, QUIET, "dotted line: the United States")])):
        d.note(0, 1, words("<b>", name, "</b>") if color != QUIET else name, color, xref="paper", yref="paper", xanchor="left", yanchor="bottom", yshift=3 + 18 * n)  # fmt: skip
    now = pick(CLOCK, full)

    def told(x: object) -> dict:
        more = calc("round", calc("-", x, 100))
        return if_positive(more, words(more, " percent higher than"), if_positive(calc("*", more, -1), words(calc("*", more, -1), " percent lower than"), "the same as"))  # fmt: skip

    year = pick(CLOCK, YEARS)
    mine_said = words("In ", year, ", the prices of all output in ", THE_NAME, " were on average ", told(now), " in the United States.")
    said = if_positive(calc("-", late[0], at_year), words("For ", THE_NAME, ", the numbers begin in ", pick(calc("-", late[0], FIRST), YEARS), "."), mine_said)  # fmt: skip
    if real.other:
        its = words(f" In {the(real.other)}, they were ", told(pick(CLOCK, shown[1][1])), " there.")
        alone = words(" In ", year, f", the prices of all output in {the(real.other)} were on average ", told(pick(CLOCK, shown[1][1])), " in the United States.")
        its = if_positive(calc("-", late[0], at_year), alone, its)
        said = words(said, if_positive(calc("-", late[1], at_year), f" For {the(real.other)}, the numbers begin in {late[1]}.", its))  # fmt: skip
    still = "When were prices highest, compared with the United States? Choose a country that caught up, such as South Korea, and one that did not."  # fmt: skip
    d.source = f"The real exchange rate: the prices of all output in dollars, at the official exchange rate, compared with the United States in the same year. Output is more than what families buy, so this is not the cost of living. Data: {PENN}."  # fmt: skip
    return d.finish(
        words("How high are the prices of all output in ", THE_NAME, f" and in {the(real.other)}" if real.other else "", "?"),
        d.story([], [], still, [], said),
        [],
        [],
        "real exchange rate = prices at home / prices in the United States, both in dollars",
        places=places,
        clock={"last": len(years) - 1, "zero": FIRST, "unit": "", "pace": 300},
        height=440,
    )
