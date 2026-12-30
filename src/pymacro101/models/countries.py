"""Real countries: the models of the other files beside the data of the world."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro101._data import (
    BANK,
    MADDISON,
    PAPERS,
    PENN,
    RATES,
    READ,
    RESEARCH,
    WORK,
    _monthly_rates,
    average_growth,
    country_name,
    data,
    full_years,
)
from pymacro101._draw import Drawing
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, GUESS, INK, QUIET, SHIFT, axis
from pymacro101._model import Model, Result
from pymacro101._say import goes, minus, tenth
from pymacro101._table import rounded
from pymacro101._words import DOLLARS_SINCE, capital, clean, near, show, stored, sucre, the
from pymacro101.models._make import fast

LAST = 2023  # the last year with data for most countries
SPAN = 30  # the longest average
FIRST_TRADE = 2000
SAMPLE = "Only countries with data for every year"


class World(Model):
    """A cloud of countries. `me` is the number of the country with a name, and it has no slider."""

    speak = "level"
    founders = False  # True shows the founders of the OECD in their own color
    meaning = {
        "me": "the country with a name",
        "output growth": "growth of output, percent a year",
        "R": "real interest rate, percent a year",
        "limit": "a year is bad below this number, percent",
        "trend": "compare output with its trend, and not with the year before",
        "effect": "how far unemployment moves when the gap moves by one point",
        "share": "what people buy, percent of GDP in every year",
        "rise": "how strongly inflation answers to the gap",
    }
    switches = {"trend": ("the year before", "the trend")}
    limits = {"output growth": (-50, 1000, "It is a growth rate in percent a year, from −50 to 1,000.")}
    reach = {
        "output growth": (-2.0, 10.0),
        "R": (-6.0, 8.0),
        "limit": (-10.0, 6.0),
        "share": (20.0, 100.0),
        "effect": (0.0, 1.2),
        "rise": (-0.6, 1.0),
    }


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


def _points_of(x: object) -> dict:
    return words(tenth(x), if_positive(calc("size", calc("-", tenth(x), 1)), " points", " point"))


def _named(names: list[str], xs: list[pd.Series], ys: list[pd.Series], ends: tuple[float, float]) -> list[str]:
    """The countries outside the picture for each number of years. Five or fewer get their names."""
    rows = []
    for x, y in zip(xs, ys, strict=True):
        out = [the(c) for c in names if not (ends[0] <= x[c] <= ends[1] and ends[0] <= y[c] <= ends[1])]
        listed = f"{', '.join(out[:-1])} and {out[-1]}" if len(out) > 1 else "".join(out)
        rows.append("" if not out else f" Outside the picture: {listed}." if len(out) < 6 else f" {len(out)} countries are outside the picture.")  # fmt: skip
    return rows


def _lists(tables: list[pd.Series]) -> list[list[float]]:
    return [[stored(v) for v in t] for t in tables]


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
    line, old_line = ([calc("-", x, d.now("output growth", start=s)) for x in ends] for s in ((), True))
    d.old(list(ends), old_line, line, INK)
    d.line(list(ends), line, INK, width=2)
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
        "the model: inflation = growth of money − growth of output, when V stays the same",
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
    d.note(-18, 57, "weaker currency ↑", QUIET, xanchor="left", yanchor="top")
    miss, alone = _distance(ys, xs, len(names)), _distance(pick(0, ys_all), pick(0, xs_all), len(names))
    more = if_positive(x, words(_points_of(x), " more"), words(_points_of(minus(x)), " less"))
    price = if_positive(calc("-", calc("size", y), 0.05), words(if_positive(y, "rose by ", "fell by "), tenth(calc("size", y)), " percent a year"), "stayed the same")  # fmt: skip
    lost = [" " + sucre("the fall of the sucre is missing, and the point of Ecuador is too low") if i == "Ecuador" else "" for i in names]
    lost = if_positive(calc("-", CLOCK, LAST - DOLLARS_SINCE + 0.5), pick(d.now("me"), lost), "")  # the average begins before 2000
    first = words("Average of ", _span(), ". ", THE_NAME, ": inflation was ", more, " than in the United States, and the price of a dollar ", price, ".", lost, " The countries are ", tenth(miss), " points away from the line on average", if_positive(turn, words(", and ", tenth(alone), " points with one year alone."), "."), pick(turn, _named(names, faster, dear, ends)))  # fmt: skip
    play = "Does a currency lose value when prices at home rise faster than in other countries? Press Play."
    still = if_positive(turn, "", play)
    story = d.story([], [], still, [], first)
    d.source = f"A higher point is a weaker currency here, because the graph shows the price of a dollar and not E. {SAMPLE} from {LAST - SPAN} to {LAST}. Data: {PENN}; {BANK}"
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


def _find(country: str, names: list[str], table: str, why: str = "") -> str:
    """The country in the picture. Some countries are in the data, but not for all years."""
    every = data(table).drop_duplicates("country")
    found = country_name(country, every.country, every.code, table)
    if found not in names:
        raise ValueError(f"{found} has no data for some of the years{why}, so this graph leaves it out.")
    return found


# One country: the parts of its GDP ---------------------------------------------------------------------


def spending_of(country: str, year: int | None) -> tuple[str, int, dict[str, float], str]:
    """The name, the year, the parts, and the words for a year that is older than the others."""
    d = data("spending")
    name = country_name(country, d.country, d.code, "spending")
    every = d.set_index(["country", "year"])
    d = _adds_up(d)[lambda t: t.country == name].set_index("year")
    below = d.index[d[list(PARTS)].min(axis=1) < 0]
    d = d.drop(below)
    if d.empty:
        raise ValueError(f"The parts of GDP of {the(name)} do not add up to 100 percent in the data.")
    late = ""
    if year is None:
        until = d.index[d.index <= LAST]
        year = int(until.max() if len(until) else d.index.min())
        if year > LAST:
            late = f" (the {'only' if len(d) == 1 else 'first'} year in which the parts add up to 100 percent)"
        elif below.isin(range(year, LAST + 1)).any():
            late = f" (the newest year until {LAST} in which no part is below zero)"
        elif year < LAST:
            late = " (the newest year in which the parts add up to 100 percent)"
    if year in below:
        part = next(i for i in PARTS if every.loc[(name, year), i] < 0)
        raise ValueError(
            f"In {year}, {part} of {the(name)} is below zero in the data, and the bars cannot show it. "
            f"Try year={d.index[(d.index - year).to_series().abs().argmin()]}."
        )
    if year not in d.index:
        raise ValueError(f"{name} has no complete data for {year}. Its last year is {d.index.max()}.")
    return name, year, {i: near(d.loc[year, i], 1) for i in PARTS}, late


PARTS = ("C", "I", "G", "exports", "imports")


def _whole(d: pd.DataFrame) -> pd.DataFrame:
    """The years that the bars can show: the parts add up, and none of them is below zero."""
    d = _adds_up(d)
    return d[d[list(PARTS)].min(axis=1) >= 0]


def _adds_up(d: pd.DataFrame) -> pd.DataFrame:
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
                "numbers": {i: near(getattr(r, i), 1) for i in PARTS},
            }  # fmt: skip
            for r in d.itertuples()
        ],
    }


def spending_years(country: str) -> Graph:
    """The parts of GDP since 1980. A dashed line tests the rule that people buy a fixed share of what they make."""
    every = data("spending")
    every = every[every.year <= LAST + 1]
    count = every.groupby("country").year.count()
    names = [str(i) for i in count.index[count >= 20]]
    me = _find(country, names, "spending")
    parts = {"C": (BLUE, "people"), "I": (INK, "investment"), "G": (ALONG, "government"), "NX": (GRAY, "exports − imports")}
    every = every.assign(NX=every.exports - every.imports)
    years = list(range(1980, LAST + 2))
    tables = {i: every.pivot(index="year", columns="country", values=i).reindex(years)[names] for i in parts}
    share = round(float(tables["C"][me].dropna().iloc[0]))
    model, d, places = _cloud(me, names, {"share": share}, 0)
    d.shift = ["share"]
    turn, here = d.now("me"), d.now("share")
    ends = []
    for i, (color, word) in parts.items():
        rows = [[None if pd.isna(v) else near(v, 1) for v in tables[i][c]] for c in names]
        mine = pick(turn, d.table(i, rows))
        wide = 2.8 if i == "C" else 1.6
        d.line(years, mine, color, f"%{{x}}<br>{word}: %{{y}} percent of GDP", width=wide, connectgaps=True)
        ends.append([float(tables[i][c].dropna().iloc[-1]) for c in names])
        d.data[-1]["showlegend"] = False
    for (i, (color, word)), at in zip(parts.items(), _apart(ends, 7.0), strict=True):
        d.note(
            years[-1],
            pick(turn, at),
            {"NX": "NX", "G": "government,<br>G"}.get(i, f"{word}, {i}"),
            color,
            xanchor="left",
            xshift=5,
            align="left",
        )
    d.line([years[0], years[-1]], [here, here], INK, "your rule: %{y} percent", width=1.8)
    d.note(years[0], here, "your rule", INK, xanchor="left", yanchor="top", xshift=6, yshift=-2)
    lows, highs = tables["C"].min(), tables["C"].max()
    low, high = (pick(turn, [near(v, 1) for v in t]) for t in (lows, highs))
    when_ = [pick(turn, [str(int(getattr(tables["C"][c], "idx" + of)())) for c in names]) for of in ("min", "max")]
    d.layout["xaxis"] = axis("Year", range=[years[0], years[-1]])
    least = pick(turn, [float(min(-5, 1.1 * tables["NX"][c].min())) for c in names])
    most = pick(turn, [float(max(80, 1.06 * max(tables[i][c].max() for i in parts))) for c in names])
    d.layout["yaxis"] = axis("Percent of GDP", range=[least, calc("most", most, calc("*", here, 1.05))])
    d.layout["margin"] |= {"r": 118}
    clean_c = [[near(v, 1) for v in tables["C"][c].dropna()] for c in names]
    miss = calc("/", calc("sum", calc("size", calc("-", pick(turn, clean_c), here))), pick(turn, [len(c) for c in clean_c]))  # fmt: skip
    first = words("In ", THE_NAME, ", people spent between ", low, " percent of GDP (in ", when_[0], ") and ", high, " percent (in ", when_[1], ").")  # fmt: skip
    still = "Is there a fixed share that is right in every year? Move share, and make the mistake of the rule small. Then try another country."  # fmt: skip
    told = words("The rule says ", here, " percent in every year. On average, it misses by ", tenth(miss), if_positive(calc("size", calc("-", tenth(miss), 1)), " points.", " point."))  # fmt: skip
    judged = if_positive(calc("-", 2, miss), " This is a good rule for this country.", if_positive(calc("-", miss, 5), " Can another share do better, or is the rule wrong here?", ""))  # fmt: skip
    d.source = f"At the prices of each country. Investment also holds what the government builds, and goods in store. A part of all spending goes to goods from other countries. In some countries, the parts come from different sources and miss 100 percent. Data: {BANK}"  # fmt: skip
    return d.finish(
        words("How large is each part of GDP in ", THE_NAME, "?"),
        d.story([], ["share"], still, [{"moved": ["share"], "text": words(told, judged)}], first),
        d.sliders(["share"]),
        [],
        "the rule: C = share × Y",
        places=places,
        height=420,
    )


def _apart(ends: list[list[float]], room: float) -> list[list[float]]:
    """Names at the end of several lines, moved apart: one list for each line, one place for each country."""
    out = [list(e) for e in ends]
    for k in range(len(ends[0])):
        order = sorted(range(len(ends)), key=lambda i: ends[i][k])
        for _ in range(60):
            for a, b in zip(order, order[1:], strict=False):
                gap = room - (out[b][k] - out[a][k])
                if gap > 0:
                    out[a][k] -= gap / 2
                    out[b][k] += gap / 2
        for i in order:
            out[i][k] = round(out[i][k], 1)
    return out


def growth_years(country: str) -> Graph:
    """Growth of output in money, year by year, as more goods and higher prices."""
    t = data("growth")
    names = sorted(t.country.unique())
    codes = data("spending").drop_duplicates("country")
    try:
        me = country_name(country, t.country, t.code, "growth")
    except ValueError:
        raise ValueError(f'This graph has {len(names)} countries without a break in their numbers: {", ".join(names)}. For {the(country_name(country, codes.country, codes.code, "spending"))}, .plot() shows the parts of GDP.') from None  # fmt: skip
    years = sorted(int(y) for y in t.year.unique())
    model, d, places = _cloud(me, names, {}, LAST - years[0])
    turn = d.now("me")
    real, prices = (t.pivot(index="year", columns="country", values=i) for i in ("output_growth", "price_growth"))
    money = 100 * ((1 + real / 100) * (1 + prices / 100) - 1)
    has = pick(CLOCK, pick(turn, d.table("has", [real[c].notna().astype(int).tolist() for c in names])))
    rows = {
        i: d.table(i, [[None if pd.isna(v) else near(v, 1) for v in f[c]] for c in names])
        for i, f in (("goods", real), ("prices", prices), ("money", money))
    }
    bright = [if_positive(calc("size", calc("-", CLOCK, n)), 0.45, 1) for n in range(len(years))]
    for i, color, name in (("goods", BLUE, "more goods"), ("prices", "#b5b5b5", "higher prices")):
        d.data.append(
            {
                "type": "bar",
                "x": years,
                "y": pick(turn, rows[i]),
                "name": name,
                "marker": {"color": color, "opacity": bright},
                "width": 0.7,
                "hovertemplate": f"<b>%{{x}}</b><br>{name}: %{{y}} percent<extra></extra>",
            }
        )
    d.data.append(
        {
            "type": "scatter",
            "mode": "markers",
            "x": years,
            "y": pick(turn, rows["money"]),
            "name": "growth in money",
            "marker": {"color": INK, "size": 9, "symbol": "diamond", "opacity": bright},
            "hovertemplate": "<b>%{x}</b><br>growth in money: %{y} percent<extra></extra>",
        }
    )
    top = [float(1.1 * max(5, money[c].max(), prices[c].max())) for c in names]
    low = [float(1.15 * min(-2, real[c].min() + min(0, prices[c].min()), money[c].min())) for c in names]
    d.layout |= {"barmode": "relative", "showlegend": True, "legend": {"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom", "traceorder": "normal"}}  # fmt: skip
    d.layout["xaxis"] = axis("Year", range=[years[0] - 0.6, years[-1] + 0.6], dtick=2, tick0=years[0])
    d.layout["yaxis"] = axis("Percent a year", range=[pick(turn, low), pick(turn, top)])
    d.layout["margin"] |= {"r": 20, "t": 44}
    y = {i: pick(CLOCK, pick(turn, r)) for i, r in rows.items()}
    year = pick(CLOCK, [str(i) for i in years])
    told = words("In ", year, ", output in ", THE_NAME, " ", _changed(y["money"]), " in money. Prices ", _changed(y["prices"]), ", and real output ", _changed(y["goods"]), ".")  # fmt: skip
    first = if_positive(has, told, words("The data of ", THE_NAME, " begin later, because the series has a break."))
    still = "In which year did people make fewer goods? Press Play, or point at the bars."
    d.source = f"The prices are those of all goods that the country makes. Data: {BANK}"
    return d.finish(
        words("More goods, or higher prices, in ", THE_NAME, "?"),
        d.story([], [], still, [], first),
        [],
        [],
        "growth in money ≈ growth of prices + growth of real output",
        places=places,
        clock={"last": len(years) - 1, "zero": years[0], "unit": "", "pace": 900},
        height=430,
    )


def _changed(x: object) -> dict:
    return if_positive(calc("-", calc("size", x), 0.05), words(if_positive(x, "grew", "fell"), " by ", tenth(calc("size", x)), " percent"), "stayed the same")  # fmt: skip


def prices_world(country: str) -> Graph:
    """Income per person in dollars, once with the exchange rate and once with the same prices for all countries."""
    rate, common = full_years("dollars", ("at_exchange_rate", "at_common_prices"), FIRST_TRADE, LAST)
    names = list(rate.columns)
    me = _find(country, names, "dollars")
    _, d, places = _cloud(me, names, {}, LAST - FIRST_TRADE)
    xs, ys = (
        pick(CLOCK, d.table(i, t.astype(int).to_numpy().tolist())) for i, t in (("rate", rate), ("common", common))
    )
    ends = [6.5, 17.8]
    for times, name in ((1, "the same prices as in the United States"), (4, "a quarter of these prices")):
        up = float(np.log2(times))
        d.line(ends, [e + up for e in ends], INK, width=2 if times == 1 else 1, dash=None if times == 1 else "dot")
        if times == 1:
            d.note(17.6, 11.2, name, INK, xanchor="right", yanchor="top")
        else:
            d.note(6.8, 15.2, name, INK, xanchor="left")
    x, y = pick(d.now("me"), xs), pick(d.now("me"), ys)
    _named_points(
        d, calc("log2", xs), calc("log2", ys), names, ys, "income at common prices: $%{customdata:,}",
        words("<b>", NAME, "</b><br>at the exchange rate: $", x, "<br>at common prices: $", y),
    )  # fmt: skip
    ticks = [125 * 4**i for i in range(6)]
    marks = {"tickvals": [float(np.log2(t)) for t in ticks], "ticktext": [f"${t:,}" for t in ticks], "zeroline": False}
    d.layout["xaxis"] = axis("Income per person at the exchange rate", range=ends, **marks)
    d.layout["yaxis"] = axis("Income per person at common prices", range=[8.9, 17.8], **marks)
    d.layout["margin"] |= {"r": 24}
    usa = names.index("United States")
    year = pick(CLOCK, [str(t) for t in rate.index])
    cheap = calc("*", calc("/", x, y), 100)
    gaps = [calc("/", pick(usa, t), one) for t, one in ((xs, x), (ys, y))]
    poorer = calc("-", gaps[1], 1.0001)
    richer = calc("-", 1, tenth(gaps[0]))  # at the exchange rate, the country has a higher income
    gap = if_positive(richer, words(" At the exchange rate, ", THE_NAME, " looks richer than the United States. At common prices, it is poorer."), words(" The gap to the United States was ", tenth(gaps[0]), " times at the exchange rate, and ", tenth(gaps[1]), " times at common prices."))  # fmt: skip
    first = words("In ", year, ", income per person in ", THE_NAME, " was $", x, " at the exchange rate. Goods for 100 dollars in the United States cost about ", calc("round", cheap), " dollars in ", THE_NAME, ", so this income bought as much as $", y, " in the United States.", if_positive(poorer, gap, ""))  # fmt: skip
    still = "In which countries are goods cheap: in rich ones, or in poor ones?"
    d.source = f"{SAMPLE} from {FIRST_TRADE} to {LAST}. Common prices are those of the United States, from surveys of many goods, so they are careful estimates. The dollars are those of each year, so they also grow with the prices of the United States. Compare countries in one year, and not one country over the years. Data: {BANK}"  # fmt: skip
    return d.finish(
        f"What does the income of a country buy at home? {len(names)} countries",
        d.story([], [], still, [], first),
        [],
        [],
        "income at common prices = income at the exchange rate / price level of the country",
        places=places,
        clock={"last": LAST - FIRST_TRADE, "zero": FIRST_TRADE, "unit": "", "pace": 450},
        height=500,
    )


# One country: its trend and its good and bad years --------------------------------------------------------

BENDS = (None, 1000.0, 200.0, 50.0, 12.0, 3.0)  # how strongly a bend of the trend counts: never, or less and less


def trend_of(output: np.ndarray, strength: float | None) -> np.ndarray:
    """A smooth line through the logarithms of output. Without a strength, it is a line that never bends."""
    y, n = np.log(output), len(output)
    if strength is None:
        t = np.arange(n)
        return np.exp(np.polyval(np.polyfit(t, y, 1), t))
    return np.exp(_smooth(y, strength))


def _smooth(y: np.ndarray, strength: float) -> np.ndarray:
    n = len(y)
    bend = np.diff(np.eye(n), 2, axis=0)
    return np.linalg.solve(np.eye(n) + strength * bend.T @ bend, y)


class RealCycle(Model):
    """Output of a real country, year by year, and a trend that the student chooses."""

    whole = ("bend", "until")
    dates = ("until",)
    meaning = {"bend": "how much the trend may bend", "until": "the last year of the data"}
    limits = {"bend": (0, len(BENDS) - 1, "0 is a straight line, and 5 bends the most.")}
    reach = {"bend": (0.0, len(BENDS) - 1.0)}
    graphs = {"path": "_draw_path", "jobs": "_draw_jobs"}
    speak = "level"
    example = "bend = 2"
    series: pd.Series
    label, source = "Output", ""
    country = ""  # the name in the data, also after a change of the name

    @property
    def data(self) -> pd.DataFrame:
        """Output, its trend, and the gap between them, for each year."""
        series = self.series[self.series.index <= self["until"]] if "until" in self._numbers else self.series
        output = series.to_numpy(float)
        trend = trend_of(output, BENDS[int(self["bend"])])
        gap = 100 * (output / trend - 1)
        index = pd.Index([str(i) for i in series.index], name="year")
        return pd.DataFrame({"output": output, "trend": trend, "gap": [near(v, 2) for v in gap]}, index=index)

    def solve(self) -> Result:
        return Result(f"{self.name}: output, trend, and output gap (x)", self.data.rename(columns={"gap": "x"}), self.plot)  # fmt: skip

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so only the trend can change: .change(bend=4) or .change(until=2010), or the sliders in .plot().")  # fmt: skip

    predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_jobs(self) -> Graph:
        """The gap and unemployment."""
        if not self.country:
            raise ValueError('This graph needs a real country, for example pm.cycle(country="Spain").plot("jobs").')
        return okun_countries(self.country)

    def _draw_path(self) -> Graph:
        """Output and its trend above, and the gap between them below."""
        d = Drawing(self)
        moving = "until" in self._numbers
        d.shift = ["bend", "until"] if moving else ["bend"]
        output, years = self.series.to_numpy(float), [int(t) for t in self.series.index]
        ends = list(range(int(self.limits["until"][0]) - years[0], len(years))) if moving else [len(years) - 1]
        turn = calc("-", d.now("until"), years[0] + ends[0]) if moving else 0
        every = [[trend_of(output[: e + 1], s) for e in ends] for s in BENDS]
        table = d.table("trend", [[[float(f"{v:.6g}") for v in t] for t in row] for row in every])
        trends = pick(d.now("bend"), table)
        trend, newest = pick(turn, trends), pick(len(ends) - 1, trends)
        made = d.table("output", output.tolist())
        ratio = calc("/", 1, calc("/", trend, made))  # output as a part of its trend, for the years that count
        gap = calc("*", calc("-", ratio, 1), 100)
        cut = calc("-", years[-1], d.now("until")) if moving else 0  # the years that the economist cannot see
        if moving:
            hidden = {"visible": if_positive(cut, True, False)}
            d.line(years, made, GRAY, "%{x}<br>output, seen later: %{y:,.4~r}", width=2, dash="dot", **hidden)  # fmt: skip
            d.line(years, newest, GRAY, f"%{{x}}<br>trend with the data until {years[-1]}: %{{y:,.4~r}}", width=1.6, dash="dot", **hidden)  # fmt: skip
        d.line(years, calc("*", ratio, trend), BLUE, "%{x}<br>output: %{y:,.4~r}")
        d.line(years, trend, INK, "%{x}<br>trend: %{y:,.4~r}", width=2)
        d.data.append(
            {"type": "bar", "x": years, "y": gap, "xaxis": "x2", "yaxis": "y2", "marker": {"color": GAP}}
            | {"hovertemplate": "%{x}<br>output gap: %{y:.1f} percent<extra></extra>"}
        )
        high = max(output.max(), *(row[-1].max() for row in every))
        d.layout["xaxis"] = axis("Year", range=[years[0] - 0.5, years[-1] + 0.5])
        d.layout["yaxis"] = axis(self.label, range=[0, 1.08 * float(high)])
        d.layout["xaxis2"] = axis("Year", anchor="y2", range=[years[0] - 1, years[-1] + 1])
        size = level(5, calc("*", calc("max", calc("size", gap)), 1.1))
        d.layout["yaxis2"] = axis("Output gap, x (percent)", anchor="x2", range=[minus(size), size])
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        end = min(len(years) // 2, ends[0])
        d.note(years[end], pick(end, trend), "trend", INK, yanchor="top", xanchor="left", yshift=-10, xshift=6)
        named = [str(t) if t >= 1000 else f"year {t}" for t in years]
        low, top = calc("min", gap), calc("max", gap)
        first = words("The worst year is ", calc("where", minus(gap), named), ", ", tenth(minus(low)), " percent below the trend. The best year is ", calc("where", gap, named), ", ", tenth(top), " percent above it.")  # fmt: skip
        still = "Move bend. Which bad years stay bad with every trend, and which ones disappear?"
        usual = d.table("usual", [[float(np.abs(100 * (output[: e + 1] / t - 1)).mean()) for e, t in zip(ends, row, strict=True)] for row in every])  # fmt: skip
        was = calc("-", d.start("until"), years[0] + ends[0]) if moving else 0
        tell = [
            goes(d, "the usual distance from the trend", tenth(pick(turn, pick(d.now("bend"), usual))), tenth(pick(was, pick(d.start("bend"), usual))), " percent"),
        ]  # fmt: skip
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
        if moving:
            here = calc("+", turn, ends[0])
            then = calc("last", gap)
            now = calc("*", calc("-", calc("/", pick(here, made), pick(here, newest)), 1), 100)
            last = pick(here, named)
            first = if_positive(cut, words("An economist who has only the data until ", last, " sees output ", _from_trend(then), " in ", last, ". With the data until ", named[-1], ", the same year is ", _from_trend(now), "."), first)  # fmt: skip
            still = if_positive(cut, "Move until, year by year. How much does the last year change when more data come?", words(still, " Then move until back: what did the newest year look like at that time?"))  # fmt: skip
        story = d.story([], ["bend"], still, notes, first, tell)
        d.source = self.source
        return d.finish(
            words("Good and bad years in ", THE_NAME),
            story,
            d.sliders(d.shift),
            [],
            "x = 100 × (Y − potential Y) / potential Y, and the trend stands for potential Y",
            ratio="offer",
        )


def _from_trend(x: object) -> dict:
    return if_positive(x, words(tenth(x), " percent above its trend"), words(tenth(minus(x)), " percent below its trend"))  # fmt: skip


# Income over a long time ---------------------------------------------------------------------------------

END = 2022  # the last year of the Maddison Project Database
FIRST = 1950  # most countries have data for every year since then
SIGNED = 1960  # the year in which 20 countries signed the treaty of the OECD
LONG = f"{SAMPLE} from {FIRST} to {END}. Data: {MADDISON}. {PAPERS}"
FOUNDERS = [
    "Austria", "Belgium", "Canada", "Denmark", "France", "Germany", "Greece", "Iceland", "Ireland", "Italy",
    "Luxembourg", "Netherlands", "Norway", "Portugal", "Spain", "Sweden", "Switzerland", "Türkiye", "United Kingdom",
    "United States",
]  # fmt: skip


def _money_axis(title: str) -> dict:
    """Each step doubles income twice. The points carry the logarithm, so that names can stand beside them."""
    ticks = [500 * 4**i for i in range(5)]
    return axis(title, range=[8.9, 17.8], tickvals=[float(np.log2(t)) for t in ticks], ticktext=[f"${t:,}" for t in ticks], zeroline=False)  # fmt: skip


def _named_points(
    d: Drawing, xs: dict, ys: dict, names: list[str], told: list, hover: str, mine: dict, panel: str = ""
) -> None:
    dots = {"color": [ALONG if d.model.founders and i in FOUNDERS else GRAY for i in names], "size": 8, "opacity": 0.75}
    dots["line"] = {"color": "white", "width": 1}
    d.data.append(
        {"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": names, "customdata": told, "marker": dots}
        | {"hovertemplate": f"<b>%{{text}}</b><br>{hover}<extra></extra>"}
        | ({"xaxis": "x" + panel, "yaxis": "y" + panel} if panel else {})
    )
    x, y = pick(d.now("me"), xs), pick(d.now("me"), ys)
    d.dot(x, y, "", "top center", BLUE, mine, panel, cliponaxis=True)
    d.data[-1]["marker"]["size"] = 13
    d.note(x, y, words("<b>", NAME, "</b>"), BLUE, panel, yanchor="bottom", yshift=9)


def growth_world(country: str) -> Graph:
    """Income per person in 1950 and in a later year, for each country."""
    (income,) = full_years("income", ("income",), FIRST, END)
    names = list(income.columns)
    me = _find(country, names, "income")
    model, d, places = _cloud(me, names, {}, 0)
    table = d.table("income", income.astype(int).to_numpy().tolist())
    old, new = pick(0, table), pick(CLOCK, table)
    ends = [8.9, 17.8]
    for times, name in ((1, "as in 1950"), (4, "4 times"), (16, "16 times")):
        up = float(np.log2(times))
        d.line(ends, [e + up for e in ends], INK, width=2 if times == 1 else 1, dash=None if times == 1 else "dot")
        at = 17.6 if times == 1 else 17.4 - up
        d.note(at, at + up, name, INK, xanchor="right", yanchor="top" if times == 1 else "bottom")
    then, now = pick(d.now("me"), old), pick(d.now("me"), new)
    year = pick(CLOCK, [str(t) for t in income.index])
    _named_points(
        d, calc("log2", old), calc("log2", new), names, new, "income: $%{customdata:,}",
        words("<b>", NAME, "</b><br>income in 1950: $", then, "<br>income in ", year, ": $", now),
    )  # fmt: skip
    d.layout["xaxis"] = _money_axis("Income per person in 1950")
    d.layout["yaxis"] = _money_axis("Income per person in the year of the slider")
    d.layout["margin"] |= {"r": 24}
    poorer, many = calc("sum", calc("above", old, new)), calc("sum", calc("above", new, calc("*", old, 4)))
    less = words(poorer, if_positive(calc("size", calc("-", poorer, 1)), " have", " has"), " less.")
    later = words("In ", year, ", income per person in ", THE_NAME, " was $", now, ". In 1950 it was $", then, ". ", many, " of ", len(names), " countries have more than 4 times the income of 1950, and ", less)  # fmt: skip
    first = if_positive(CLOCK, later, words("In 1950, income per person in ", THE_NAME, " was $", then, "."))
    still = if_positive(CLOCK, "", "Are the rich countries of 1950 also the rich ones of today? Press Play, and follow one country.")  # fmt: skip
    d.source = LONG
    return d.finish(
        f"Who became rich, and who stayed poor? {len(names)} countries",
        d.story([], [], still, [], first),
        [],
        [],
        "each step on an axis is 4 times as much income",
        places=places,
        clock={"last": END - FIRST, "zero": FIRST, "unit": "", "pace": 160},
        height=500,
    )


def saving_world(country: str) -> Graph:
    """Do poor countries grow faster? The first income of each country, and its growth from then on."""
    income = data("income").pivot(index="year", columns="country", values="income")
    income = income.loc[:, income.loc[[SIGNED, END]].notna().all()]
    names, last = list(income.columns), END - 20  # the shortest time is 20 years
    me = _find(country, names, "income")
    model, d, places = _cloud(me, names, {}, 0)
    model.founders = True
    starts = income.loc[SIGNED:last]
    rates = [100 * ((income.loc[END] / row) ** (1 / (END - t)) - 1) for t, row in starts.iterrows()]
    # one country has no number for two years, so its point leaves the picture: 1 dollar is far outside the axis
    table = d.table("income", starts.fillna(1).astype(int).to_numpy().tolist())
    speeds = d.table("growth", _lists([r.fillna(0) for r in rates]))
    old, speed = pick(CLOCK, table), pick(CLOCK, speeds)
    x = calc("log2", old)
    slopes = {}
    for who, color, name in ((names, INK, f"all {len(names)} countries"), (FOUNDERS, ALONG, "OECD founders")):
        logs = [np.log2(row[who].dropna()) for _, row in starts.iterrows()]
        fits = [np.polyfit(a, r[a.index], 1) for a, r in zip(logs, rates, strict=True)]
        ends = [(8.9, 17.8) if who is names else (float(a.min()), float(a.max())) for a in logs]
        lines = [[round(float(np.polyval(f, e)), 3) for e in end] for f, end in zip(fits, ends, strict=True)]
        d.line(pick(CLOCK, [[round(e, 3) for e in end] for end in ends]), pick(CLOCK, lines), color, width=2.4)
        side = {"xanchor": "right", "x": 17.7, "y": pick(CLOCK, [li[1] for li in lines])}
        if who is not names:
            side = {"xanchor": "right", "x": pick(CLOCK, [end[0] for end in ends]), "y": pick(CLOCK, [li[0] for li in lines]), "xshift": -4}  # fmt: skip
        d.note(side.pop("x"), side.pop("y"), name, color, yanchor="bottom", **side)
        slopes[name] = pick(CLOCK, [round(-float(f[0]), 4) for f in fits])  # the sentence rounds to one decimal, and only once
    mine = pick(d.now("me"), old), pick(d.now("me"), speed)
    year = pick(CLOCK, [str(t) for t in starts.index])
    _named_points(
        d, x, speed, names, old, "first income: $%{customdata:,}<br>growth: %{y:.1f} percent a year",
        words("<b>", NAME, "</b><br>income in ", year, ": $", mine[0], "<br>growth until 2022: ", tenth(mine[1]), " percent a year"),
    )  # fmt: skip
    d.layout["xaxis"] = _money_axis("Income per person in the first year")
    d.layout["yaxis"] = axis("Growth until 2022 (percent a year)", range=[-6, 9])
    d.layout["margin"] |= {"r": 24}
    every, founders = slopes.values()

    def faster(slope: dict) -> dict:
        size = tenth(calc("size", slope))
        return if_positive(calc("-", size, 0.05), words(size, " points ", if_positive(slope, "faster", "slower")), "at the same speed")  # fmt: skip

    grew = words("From ", year, " to 2022, ", THE_NAME, " grew by ", tenth(mine[1]), " percent a year. ")
    grew = if_positive(calc("-", mine[0], 1), grew, words("The data have no number for ", THE_NAME, " in ", year, ". "))
    rule = words("Compare two countries, one with half the income of the other. Among the 20 founders of the OECD, the poorer one grew ", faster(founders), " on average. Among all ", len(names), " countries, it grew ", faster(every), ".")  # fmt: skip
    still = "Did the poorer countries grow faster? Look at all points first, and then only at the orange ones. Then press Play to begin in a later year."  # fmt: skip
    first = words(grew, if_positive(CLOCK, rule, still))
    d.source = f"Countries with data for {SIGNED} and {END}. Data: {MADDISON}. {PAPERS}. The OECD is a club of mostly rich countries, and 20 countries signed its first treaty in {SIGNED}"
    return d.finish(
        f"Do poor countries catch up? {len(names)} countries",
        d.story([], [], "", [], first),
        [],
        [],
        "the model: a country far below its own resting point grows fast",
        places=places,
        clock={"last": last - SIGNED, "zero": SIGNED, "unit": "from", "pace": 300},
        height=500,
    )


def ideas_world(country: str) -> Graph:
    """Researchers for each 1,000 people, beside income and beside its growth."""
    t = data("researchers")
    names = list(t.country)
    me = _find(country, names, "researchers")
    _, d, places = _cloud(me, names, {}, 0)
    xs = d.table("x", [stored(v) for v in t.researchers])
    money, speed = d.table("income", t.income.astype(int).tolist()), d.table("growth", [stored(v) for v in t.growth])
    ends = [0, 10]
    for y, panel in ((np.log2(t.income), ""), (t.growth, "2")):
        rule = np.polyfit(t.researchers, y, 1)
        d.line(ends, [round(float(np.polyval(rule, e)), 3) for e in ends], INK, "average direction of the points", panel, width=2)
    x, now, grew = (pick(d.now("me"), i) for i in (xs, money, speed))
    start = "researchers for each 1,000 people: %{x:.1f}<br>"
    mine = words("<b>", NAME, "</b><br>researchers for each 1,000 people: ", tenth(x), "<br>")
    _named_points(d, xs, calc("log2", money), names, money, f"{start}income in 2022: $%{{customdata:,}}", words(mine, "income in 2022: $", now))  # fmt: skip
    _named_points(d, xs, speed, names, money, f"{start}growth: %{{y:.1f}} percent a year", words(mine, "growth: ", tenth(grew), " percent a year"), "2")  # fmt: skip
    ticks = [2000, 8000, 32000, 128000]
    d.layout["xaxis"] = axis("Researchers for each 1,000 people", range=ends)
    d.layout["yaxis"] = axis("Income per person in 2022", range=[10.5, 17.3], tickvals=[float(np.log2(i)) for i in ticks], ticktext=[f"${i:,}" for i in ticks], zeroline=False)  # fmt: skip
    d.layout["xaxis2"] = axis("Researchers for each 1,000 people", range=ends, anchor="y2")
    d.layout["yaxis2"] = axis("Growth since 2000 (percent a year)", range=[-5, 9], anchor="x2")
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    first = words("In 2021, ", THE_NAME, " had ", tenth(x), " researchers for each 1,000 people. In 2022, its income per person was $", now, ". Since 2000, it ", _moves(grew), ".")  # fmt: skip
    still = "Each black line shows the average direction of the points. Look at the left side: are countries with more researchers richer? Then look at the right side: did they grow faster?"  # fmt: skip
    d.source = f"Countries with at least one million people and complete data. Data: {RESEARCH}; {MADDISON}. {PAPERS}"
    return d.finish(
        f"Researchers, income, and growth in {len(names)} countries",
        d.story([], [], still, [], first),
        [],
        [],
        "the model: the share of researchers changes the level of income, and not its growth in the long run",
        places=places,
        height=470,
    )


def jobs_world(country: str) -> Graph:
    """Unemployment and work for oneself, both against income per person."""
    t = data("jobs")
    names = list(t.country)
    me = _find(country, names, "jobs")
    _, d, places = _cloud(me, names, {}, 0)
    money = d.table("x", [round(v, 3) for v in np.log2(t.income)])
    rich = d.table("income", [near(100 * v, 1) for v in t.income])
    without, alone = (
        d.table(i, [near(v, 1) for v in t[c]]) for i, c in (("y", "unemployment"), ("z", "self_employed"))
    )
    ends = [-6.8, 1.3]
    for y, panel in ((t.unemployment, ""), (t.self_employed, "2")):
        rule = np.polyfit(np.log2(t.income), y, 1)
        d.line(ends, [round(float(np.polyval(rule, e)), 2) for e in ends], INK, "average direction of the points", panel, width=2)
    u, own, y = (pick(d.now("me"), i) for i in (without, alone, rich))
    start = "income: %{customdata} percent of the United States<br>"
    mine = words("<b>", NAME, "</b><br>income: ", y, " percent of the United States<br>")
    _named_points(d, money, without, names, rich, f"{start}unemployment: %{{y}} percent", words(mine, "unemployment: ", u, " percent"))  # fmt: skip
    _named_points(d, money, alone, names, rich, f"{start}work for themselves: %{{y}} percent of the workers", words(mine, "work for themselves: ", own, " percent of the workers"), "2")  # fmt: skip
    ticks = {"range": ends, "tickvals": [-6, -4, -2, 0], "ticktext": ["1/64", "1/16", "1/4", "1"], "zeroline": False}
    d.layout["xaxis"] = axis("Income per person (United States = 1)", **ticks)
    d.layout["yaxis"] = axis("Unemployment (percent)", range=[0, 36])
    d.layout["xaxis2"] = axis("Income per person (United States = 1)", **ticks, anchor="y2")
    d.layout["yaxis2"] = axis("Work for themselves (percent)", range=[0, 104], anchor="x2")
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    first = words("In 2023, unemployment in ", THE_NAME, " was ", u, " percent, and ", own, " percent of the workers worked for themselves. Income per person was ", y, " percent of the United States.")  # fmt: skip
    still = "Each black line shows the average direction of the points. Look at the left side: do rich countries have less unemployment? The line is almost flat, and the points lie far from it. Then look at the right side."
    d.source = f"Countries with at least one million people and complete data. Many values are estimates. Data: {WORK}; {PENN}"  # fmt: skip
    return d.finish(
        f"Unemployment, work for oneself, and income in {len(names)} countries",
        d.story([], [], still, [], first),
        [],
        [],
        "each step on the horizontal axis is 4 times as much income",
        places=places,
        height=470,
    )


class RealJobs(Model):
    """Unemployment in a real country, year by year, beside a level that the student chooses."""

    meaning = {"level": "a level of unemployment, in percent", "me": "the country"}
    limits = {"level": (0, 100, "It is a percentage, so it goes from 0 to 100.")}
    reach = {"level": (0.0, 40.0)}
    graphs = {"path": "_draw_path"}
    speak = "level"
    example = "level = 5"
    country = ""  # the name in the data, also after a change of the name
    other: str | None = None

    def change(self, *lines: str, name: str | None = None, **new: float) -> RealJobs:
        if set(new) - {"level"} or any(not line.replace(" ", "").startswith("level=") for line in lines):
            raise ValueError('Only the level can change: .change(level=6). For another country, write pm.jobs(country="Japan").')  # fmt: skip
        return super().change(*lines, name=name, **new)

    @property
    def data(self) -> pd.DataFrame:
        """Unemployment in each year, of all people and of young people."""
        d = data("unemployment")
        table = d[d.country == self.country].set_index("year")[["unemployment", "youth_unemployment"]]
        table.columns = ["all people", "people aged 15 to 24"]
        if self.other:
            table[self.other] = d[d.country == self.other].set_index("year").unemployment
        table.index = pd.Index([str(i) for i in table.index], name="year")
        return table

    def solve(self) -> Result:
        return Result(f"{self.name}: unemployment in percent of the labor force", rounded(self.data, 1), self.plot)

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so only the level can change: .change(level=6), or the slider in .plot().")  # fmt: skip

    predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        d = Drawing(self)
        d.shift = ["level"]
        full = data("unemployment").pivot(index="year", columns="country", values="unemployment")
        every = rounded(full, 1)  # the lowest and the highest year come from the full numbers, because rounded ones can be equal
        names, years = list(every.columns), [int(t) for t in every.index]
        me = d.now("me")
        if self.other:
            theirs = every[self.other].tolist()
            d.line(years, theirs, GRAY, f"{self.other}, %{{x}}<br>%{{y}} percent")
            d.note(years[-1], theirs[-1], self.other, GRAY, xanchor="left", xshift=5)
        mine = pick(me, d.table("unemployment", [every[i].tolist() for i in names]))
        d.line(years, mine, BLUE, words(NAME, ", %{x}<br>%{y} percent"))
        d.note(years[-1], calc("last", mine), NAME, BLUE, xanchor="left", xshift=5)
        here = d.now("level")
        d.line([years[0], years[-1]], [here, here], INK, "your level: %{y} percent", width=1.8)
        d.note(years[0], here, "your level", INK, xanchor="left", yanchor="bottom", xshift=6, yshift=2)
        for of in ("min", "max"):
            d.dot(pick(me, [int(getattr(full[i], "idx" + of)()) for i in names]), calc(of, mine), color=BLUE)
        high = pick(me, [float(max(8, 1.15 * max(every[i].max(), every[self.other].max() if self.other else 0))) for i in names])  # fmt: skip
        d.layout["xaxis"] = axis("Year", range=[years[0] - 1, years[-1] + 1])
        d.layout["yaxis"] = axis("Unemployment (percent of the labor force)", range=[0, calc("most", high, calc("*", here, 1.12))])  # fmt: skip
        d.layout["margin"] |= {"r": 110}
        low_year, high_year = (pick(me, [str(getattr(full[i], "idx" + of)()) for i in names]) for of in ("min", "max"))
        first = words("Unemployment in ", THE_NAME, " was lowest in ", low_year, ", with ", calc("min", mine), " percent, and highest in ", high_year, ", with ", calc("max", mine), " percent.")  # fmt: skip
        middle = pick(me, [near(every[i].mean(), 1) for i in names])
        away = calc("size", calc("-", here, middle))
        above = calc("sum", calc("above", mine, here))
        told = words("In ", above, f" of {len(years)} years, unemployment was above your level of ", here, " percent.")
        found = if_positive(calc("-", 0.51, away), words(" You found the middle: the average of all years is ", middle, " percent."), if_positive(calc("-", here, middle), " Your level is above the average of all years.", " Your level is below the average of all years."))  # fmt: skip
        still = "Unemployment moves in waves. Around which level? Move level until the black line lies in the middle of the waves."  # fmt: skip
        story = d.story([], ["level"], still, [{"moved": ["level"], "text": words(told, found)}], first)
        d.source = f"Many values are estimates. Data: {WORK}"
        here_ = [
            {"name": i, "the": the(i), "numbers": {"me": float(n)}} for n, i in enumerate(names) if i != self.other
        ]
        return d.finish(
            words(
                "Unemployment in ", THE_NAME, f" and in {the(self.other)}" if self.other else "", f" since {years[0]}"
            ),  # fmt: skip
            story,
            d.sliders(["level"]),
            [],
            "",
            places={"label": "Find a country", "stays": True, "list": here_},
        )


def real_jobs(country: str, other: str | None = None) -> RealJobs:
    d = data("unemployment").drop_duplicates("country")
    names = sorted(d.country)

    def find(name: str) -> str:
        try:
            return country_name(name, d.country, d.code, "unemployment")
        except ValueError:
            raise ValueError(f'The library has the unemployment of many years for {len(names)} countries: {", ".join(names)}. For {name}, use pm.jobs().plot("world", country="{name}").') from None  # fmt: skip

    found = find(country)
    made = fast(RealJobs, found, {"level": 5, "me": names.index(found)}, [])
    made.country = found
    if other is not None:
        made.other = find(other)
        if made.other == found:
            raise ValueError(f"Both countries are {the(found)}. Write another name for `other`.")
    return made


class RealGrowth(Model):
    """Income of a real country over a long time, beside an economy with steady growth."""

    meaning = {"growth": "steady growth, percent a year", "me": "the country"}
    limits = {"growth": (-50, 100, "It is a growth rate in percent a year, from −50 to 100.")}
    reach = {"growth": (-1.0, 6.0)}
    graphs = {"path": "_draw_path"}
    speak = "level"
    example = "growth = 3"
    country = ""  # the name in the data, also after a change of the name
    other: str | None = None
    since: int | None = None  # the first year of the graph, when a student chooses one

    def _incomes(self) -> pd.DataFrame:
        """One column for each country, and only the years that the graph shows."""
        every = data("income").pivot(index="year", columns="country", values="income")
        if self.since is None:
            return every
        # a country without a number for the first year has no fair start beside the others
        return every.loc[every.index >= self.since, every.loc[self.since].notna()]

    def change(self, *lines: str, name: str | None = None, **new: float) -> RealGrowth:
        if set(new) - {"growth"} or any(not line.replace(" ", "").startswith("growth=") for line in lines):
            raise ValueError('Only the steady growth can change: .change(growth=3). For another country, write pm.growth(country="Japan").')  # fmt: skip
        return super().change(*lines, name=name, **new)

    @property
    def data(self) -> pd.DataFrame:
        """Income in each year with data, and income with steady growth from the first year on."""
        every = self._incomes()
        mine = every[self.country].dropna().rename(None)
        steady = mine.iloc[0] * (1 + self["growth"] / 100) ** (mine.index - mine.index[0])
        table = pd.DataFrame({"income": mine, "steady growth": steady})
        if self.other:
            table[self.other] = every[self.other]
        table.index = pd.Index([str(i) for i in table.index], name="year")
        return table

    def solve(self) -> Result:
        return Result(f"{self.name}: income per person in dollars of 2022", rounded(self.data, 0), self.plot)

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so only the steady growth can change: .change(growth=3), or the slider in .plot().")  # fmt: skip

    predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        d = Drawing(self)
        d.shift = ["growth"]
        every = self._incomes()
        # every fifth year before 1950, and the year that the student chose
        every = every[(every.index >= FIRST) | (every.index % 5 == 0) | (every.index == self.since)]
        names, years = list(every.columns), [int(t) for t in every.index]
        full = [every[i].dropna() for i in names]
        me = d.now("me")
        rows = [[None if pd.isna(v) else int(v) for v in every[i]] for i in names]
        begin, low, end = (
            pick(me, [int(v) for v in x])
            for x in ([s.index[0] for s in full], [s.iloc[0] for s in full], [s.iloc[-1] for s in full])
        )
        average = [100 * ((s.iloc[-1] / s.iloc[0]) ** (1 / (END - s.index[0])) - 1) for s in full]
        if self.other:
            theirs = every[self.other].dropna()
            d.line([int(t) for t in theirs.index], [int(v) for v in theirs], GRAY, f"{self.other}, %{{x}}<br>$%{{y:,}}")
            d.note(END, int(theirs.iloc[-1]), self.other, GRAY, xanchor="left", xshift=5)
        d.line(years, pick(me, d.table("income", rows)), BLUE, words(NAME, ", %{x}<br>$%{y:,}"), connectgaps=True)
        d.note(END, end, NAME, BLUE, xanchor="left", xshift=5)
        span = calc("-", END, begin)
        t = d.sweep("t", 0, span, "t", 60, even=True)
        steady = calc("*", low, d.sweep("t", 0, span, "(1 + growth / 100)^t", 60, even=True))
        d.line(calc("+", t, begin), steady, INK, "steady growth, %{x:.0f}<br>$%{y:,.0f}", width=1.8)
        half = calc("*", low, d.now("(1 + growth / 100)^t", at={"t": calc("*", span, 0.5)}))
        high = pick(me, [int(max(s.max(), every[self.other].max() if self.other else 0) * 1.1) for s in full])
        d.note(calc("+", begin, calc("*", span, 0.5)), half, if_positive(calc("-", high, half), "steady growth", ""), INK, xanchor="right", yanchor="bottom", xshift=-4, yshift=6)  # fmt: skip
        goal = calc("*", low, d.now("(1 + growth / 100)^t", at={"t": span}))
        d.layout["xaxis"] = axis("Year", range=[calc("-", begin, 2), END + 1] if not self.other else [calc("-", calc("least", begin, int(theirs.index[0])), 2), END + 1])  # fmt: skip
        d.layout["yaxis"] = axis("Income per person (dollars of 2022)", range=[0, high])
        d.layout["margin"] |= {"r": 110}
        away = calc("size", calc("-", d.now("growth"), pick(me, [near(v, 1) for v in average])))
        times = calc("/", end, low)
        first = words("Income per person in ", THE_NAME, " was $", low, " in ", pick(me, [str(s.index[0]) for s in full]), " and $", end, " in 2022. This is ", tenth(times), " times as much.")  # fmt: skip
        still = words("Which steady growth leads from the first year to the last one? Move growth.")
        told = words(
            "With steady growth of ", d.now("growth"), " percent a year, income in 2022 is $", calc("round", goal), "."
        )
        found = if_positive(calc("-", 0.05, away), " You found it: this is the average growth of the country. Which years were better, and which ones were worse?", if_positive(calc("-", goal, end), " This is too much.", " This is too little."))  # fmt: skip
        story = d.story([], ["growth"], still, [{"moved": ["growth"], "text": words(told, found)}], first)
        rare = "Before 1950, the graph shows every fifth year. " if (self.since or 0) < FIRST else ""
        d.source = f"{rare}Data: {MADDISON}. {PAPERS}"
        here = [{"name": i, "the": the(i), "numbers": {"me": float(n)}} for n, i in enumerate(names) if i != self.other]
        return d.finish(
            words("Income in ", THE_NAME, f" and in {the(self.other)}" if self.other else "", " since ", pick(me, [str(s.index[0]) for s in full])),
            story,
            d.sliders(["growth"]),
            [],
            "income after t years = first income × (1 + growth / 100)<sup>t</sup>",
            ratio="offer",
            places={"label": "Find a country", "stays": True, "list": here},
        )  # fmt: skip


def real_growth(country: str, other: str | None = None, since: int | None = None) -> RealGrowth:
    d = data("income")
    every = d.drop_duplicates("country")
    found = country_name(country, every.country, every.code, "income")
    theirs = country_name(other, every.country, every.code, "income") if other is not None else None
    if theirs == found:
        raise ValueError(f"Both countries are {the(found)}. Write another name for `other`.")
    if since is not None:
        since = _first_year(since, 1870, END - 10)
        for i in (found, theirs):
            if i and since not in set(d[d.country == i].year):
                years = d[(d.country == i) & (d.year <= END - 10)].year
                near = min(years, key=lambda t: abs(t - since))
                raise ValueError(
                    f"The data have no income for {the(i)} in {since}. The closest year is {near}, so write since={near}."
                )
    made = fast(RealGrowth, found, {"growth": 2, "me": 0}, [])
    made.country, made.other, made.since = found, theirs, since
    made._numbers["me"] = float(list(made._incomes().columns).index(found))
    made._solve()
    return made


def _first_year(since: object, first: int, last: int) -> int:
    if isinstance(since, bool) or not isinstance(since, (int, np.integer)) or not first <= since <= last:
        raise ValueError(
            f"since= needs a year from {first} to {last}, such as since={max(first, min(last, 1950))}, not {since!r}."
        )
    return int(since)


@lru_cache
def _cycles() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Growth, and the distance from the usual trend, for all countries with every year and one million people."""
    (output,) = full_years("output", ("output",), 1970, LAST)
    people = data("penn")
    people = people[(people.year == LAST) & (people.pop_millions >= 1)].country
    output = output[[i for i in output if i in set(people)]]
    grew = 100 * (output / output.shift(1) - 1)
    gap = output.apply(lambda y: pd.Series(100 * (y.to_numpy() / trend_of(y.to_numpy(float), BENDS[2]) - 1), y.index))
    return grew.iloc[1:], gap.iloc[1:]


TREND = "The trend is an estimate, a smooth line through all years"
SMALL_COUNTRIES = " or less than one million people"
PEOPLE = f"{SAMPLE} from 1970 to {LAST} and at least one million people. Data: {PENN}"


def cycle_world(country: str, gaps: bool = False) -> Graph:
    """How often is a year bad? One bar for each year, and the bad years of one country in blue."""
    grew, gap = _cycles()
    names = list(grew.columns)
    me = _find(country, names, "output", SMALL_COUNTRIES)
    numbers = {"limit": -2, "trend": 1} if gaps else {"limit": 0, "trend": 0}
    model, d, places = _cloud(me, names, numbers, 0)
    years = [int(t) for t in grew.index]
    limit, below = d.now("limit"), d.now("trend")
    growth, distance = (d.table(i, _lists([t.loc[y] for y in t.index])) for i, t in (("growth", grew), ("gap", gap)))
    rows = [if_positive(below, pick(n, distance), pick(n, growth)) for n in range(len(years))]
    share = [calc("*", calc("sum", calc("above", limit, row)), 100 / len(names)) for row in rows]
    mine = [calc("above", limit, pick(d.now("me"), row)) for row in rows]
    for color, tall, name in ((GRAY, [calc("-", 1, i) for i in mine], "a normal year"), (BLUE, mine, "a bad year")):
        d.data.append(
            {
                "type": "bar",
                "x": years,
                "y": [calc("*", s, i) for s, i in zip(share, tall, strict=True)],
                "marker": {"color": color},
                "width": 0.8,
                "hovertemplate": words("<b>%{x}</b><br>a bad year in %{y:.0f} of 100 countries<br>", NAME, f": {name}<extra></extra>"),
            }
        )  # fmt: skip
    d.layout |= {"barmode": "stack", "showlegend": False}
    d.layout["xaxis"] = axis("Year", range=[years[0] - 1, years[-1] + 1])
    d.layout["yaxis"] = axis("Countries with a bad year, of every 100", range=[0, 100])
    d.layout["margin"] |= {"r": 24}
    count = words(_total(mine), f" of {len(years)} years")
    fell = if_positive(calc("size", limit), words("grew by less than ", limit, " percent"), "fell")
    in_2020 = calc("round", share[years.index(2020)])
    first = words("In ", THE_NAME, ", output ", fell, " in ", count, if_positive(_total(mine), ". These bars are blue. In 2020, it ", ", so no bar is blue. In 2020, it "), fell, " in ", in_2020, " of 100 countries.")  # fmt: skip
    under = if_positive(
        minus(limit),
        words(minus(limit), " percent or more below its trend"),
        if_positive(limit, words("less than ", limit, " percent above its trend"), "below its trend"),
    )
    grows = _total([calc("*", m, calc("above", pick(d.now("me"), pick(n, growth)), 0)) for n, m in enumerate(mine)])
    second = words("In ", THE_NAME, ", output was ", under, " in ", count, if_positive(_total(mine), words(". These bars are blue. In ", grows, " of these years, output still grew."), ", so no bar is blue."), " In 2020, ", in_2020, " of 100 countries had such a year.")  # fmt: skip
    first = if_positive(below, second, first)
    still = "Is there a year in which output fell nowhere? Point at the bars, and then find a country that you know."
    if gaps:
        still = "Take the tick away from trend, and move limit to 0. Then only falling output makes a year bad. How many bad years does this miss?"  # fmt: skip
    d.source = f"Output of the whole country, without the effect of prices. {TREND}, so about half of the years are below it. {PEOPLE}"
    return d.finish(
        words("Bad years in ", THE_NAME, f" and in {len(names)} countries"),
        d.story([], ["limit", "trend"], still, [{"moved": ["limit"], "text": ""}], first),
        d.sliders(["limit", "trend"]),
        [],
        "a bad year: growth, or the distance from the trend, is below the limit",
        places=places,
    )


def one_shock(country: str) -> Graph:
    """Growth and the output gap of all countries in one year. Play goes from year to year."""
    grew, gap = _cycles()
    names, years = list(grew.columns), [int(t) for t in grew.index]
    me = _find(country, names, "output", SMALL_COUNTRIES)
    _, d, places = _cloud(me, names, {}, years.index(2020))
    xs, ys = (
        pick(CLOCK, d.table(i, [[stored(v) for v in t.loc[y]] for y in t.index]))
        for i, t in (("growth", grew), ("gap", gap))
    )
    (low, high), (deep, top) = (-15, 15), (-15, 12)
    d.line([0, 0], [deep, top], INK, width=1)
    d.line([low, high], [0, 0], INK, width=1)
    d.line([low, high], [-2, -2], ALONG, width=1.6, dash="dot")
    d.note(low, -2, "2 percent below the trend", ALONG, xanchor="left", yanchor="bottom", xshift=6, yshift=2)
    d.note(high, deep, "output grows,<br>and the year is bad", GRAY, xanchor="right", yanchor="bottom", xshift=-4, yshift=6, align="right")  # fmt: skip
    d.note(low, deep, "output falls,<br>and the year is bad", GRAY, xanchor="left", yanchor="bottom", xshift=6, yshift=6, align="left")  # fmt: skip
    x, y = _points(d, xs, ys, names, "growth of output", "output gap")
    d.layout["xaxis"] = axis("Growth of output (percent)", range=[low, high])
    d.layout["yaxis"] = axis("Output gap, x (percent)", range=[deep, top])
    d.layout["margin"] |= {"r": 24}
    bad = calc("above", -2, ys)
    grows = calc("sum", calc("*", bad, calc("above", xs, 0)))
    outside = calc("most", calc("most", calc("above", xs, high), calc("above", low, xs)), calc("most", calc("above", ys, top), calc("above", deep, ys)))  # fmt: skip
    n_out = calc("sum", outside)
    away = if_positive(n_out, words(" ", n_out, if_positive(calc("-", n_out, 1), " countries are", " country is"), " outside the picture."), "")  # fmt: skip
    where = if_positive(y, words(tenth(y), " percent above its trend"), words(tenth(minus(y)), " percent below its trend"))  # fmt: skip
    first = words("In ", pick(CLOCK, [str(t) for t in years]), ", output in ", THE_NAME, " ", _changed(x), ", and it was ", where, ". The year was bad in ", calc("sum", bad), f" of {len(names)} countries, and in ", grows, " of them output still grew.", away)  # fmt: skip
    still = "Which countries at the bottom right have a bad year in which output grows? Then press Play."
    d.source = f"{TREND}. The newest years are the least certain, because later years can still change the trend. {PEOPLE}"
    return d.finish(
        f"One year in {len(names)} countries: growth and the output gap",
        d.story([], [], still, [], first),
        [],
        [],
        "a bad year: output is 2 percent or more below its trend",
        places=places,
        clock={"last": len(years) - 1, "zero": years[0], "unit": "", "pace": 700},
        height=470,
    )


def okun_countries(country: str) -> Graph:
    """A test of the law of Okun: does the same gap cost the same number of jobs in every country?"""
    jobs = data("unemployment").pivot(index="year", columns="country", values="unemployment")
    codes = data("unemployment").drop_duplicates("country")
    names = list(jobs.columns)
    try:
        me = country_name(country, codes.country, codes.code, "unemployment")
    except ValueError:
        raise ValueError(f'The library has the unemployment of many years for {len(names)} countries: {", ".join(names)}. For {country}, .plot() shows good and bad years.') from None  # fmt: skip
    gap = _cycles()[1]
    years = [int(t) for t in jobs.index if t <= LAST]
    _, d, places = _cloud(me, names, {"effect": 0.5}, 0)
    d.shift = ["effect"]
    turn, effect = d.now("me"), d.now("effect")
    around = jobs.apply(lambda u: u - _smooth(u.to_numpy(float), BENDS[2]))
    xs, ys = (pick(turn, d.table(i, _lists([t.loc[years, c] for c in names]))) for i, t in (("gap", gap), ("jobs", around)))  # fmt: skip
    ends = [-9, 9]
    d.line(ends, [0, 0], GRAY, width=1)
    d.line([0, 0], ends, GRAY, width=1)
    d.line(ends, [calc("*", effect, -x) for x in ends], INK, width=2.4)
    pandemic = years.index(2020)
    d.data.append(
        {
            "type": "scatter",
            "mode": "markers",
            "x": xs,
            "y": ys,
            "text": [str(t) for t in years],
            "marker": {"color": [ALONG if t == 2020 else BLUE for t in years], "size": 9, "opacity": 0.8, "line": {"color": "white", "width": 1}},
            "hovertemplate": "<b>%{text}</b><br>output gap: %{x:.1f} percent<br>unemployment: %{y:.1f} points from its trend<extra></extra>",
        }
    )  # fmt: skip
    d.note(calc("most", ends[0], pick(pandemic, xs)), pick(pandemic, ys), "2020", ALONG, yanchor="bottom", yshift=7)
    d.layout["xaxis"] = axis("Output gap, x (percent)", range=ends)
    d.layout["yaxis"] = axis("Unemployment, from its trend (points)", range=ends)
    d.layout["margin"] |= {"r": 24}
    best = pick(turn, [near(-np.polyfit(gap.loc[years, c], around.loc[years, c], 1)[0], 2) for c in names])  # fmt: skip
    away = calc("/", calc("sum", calc("size", calc("+", ys, calc("*", xs, effect)))), len(years))
    first = words("The line is a rule: when the gap moves by one point, unemployment moves by ", effect, if_positive(calc("size", calc("-", effect, 1)), " points", " point"), ". In ", THE_NAME, ", the rule misses by ", tenth(away), if_positive(calc("size", calc("-", tenth(away), 1)), " points", " point"), " on average.")  # fmt: skip
    far = calc("-", effect, best)
    found = if_positive(
        calc("-", 0.031, calc("size", far)),
        words("You found it: the line that fits the points best has ", best, "."),
        if_positive(far, "A flatter line fits better.", "A steeper line fits better."),
    )
    still = "Does one half fit this country? Move effect until the line runs through the middle of the points. Then try another country."  # fmt: skip
    d.source = f"Each point is one year, {years[0]} to {LAST}. Both distances are from a smooth trend, so they are estimates. Data: {PENN}; {WORK}"  # fmt: skip
    return d.finish(
        words("Bad years and jobs in ", THE_NAME),
        d.story([], ["effect"], still, [{"moved": ["effect"], "text": found}], first),
        d.sliders(["effect"]),
        [],
        "the rule: u − u* = −effect × x",
        places=places,
        height=440,
    )


def _total(parts: list) -> object:
    """The sum of numbers that the browser calculates."""
    found = parts[0]
    for one in parts[1:]:
        found = calc("+", found, one)
    return found


class RealBasket(Model):
    """The price of the same basket of goods in a real country, beside prices with steady inflation."""

    meaning = {"inflation": "steady inflation, percent a year", "me": "the country"}
    limits = {"inflation": (-50, 100000, "It is the growth of prices in percent a year, from −50 on.")}
    reach = {"inflation": (0.0, 18.0)}  # in steps of 0.2
    graphs = {"path": "_draw_path", "wave": "_draw_wave", "world": "_draw_world"}
    worlds = ()
    speak = "level"
    example = "inflation = 3"
    country = ""  # the name in the data, also after a change of the name
    other: str | None = None
    since = 1999
    chosen: int | None = None  # the first year, when the student named one

    def _draw_wave(self) -> Graph:
        """Inflation of this country, year by year, beside the country in the middle."""
        from pymacro101.models.realprices import inflation_wave

        return inflation_wave(self.country, self.other, self.chosen)

    def _draw_world(self) -> Graph:
        """The line of prices of this country: the output gap and the change of inflation."""
        from pymacro101.models.realprices import prices_line

        return prices_line(self.country)

    def _prices(self) -> pd.DataFrame:
        """What goods for 100 coins of the first year cost later, for each country with a number for every year."""
        (rates,) = full_years("prices", ("inflation",), self.since + 1, LAST + 1)
        level_ = 100 * (1 + rates / 100).cumprod()
        level_.loc[self.since] = 100.0
        return level_.sort_index()

    def change(self, *lines: str, name: str | None = None, **new: float) -> RealBasket:
        if set(new) - {"inflation"} or any(not line.replace(" ", "").startswith("inflation=") for line in lines):
            raise ValueError('Only the steady inflation can change: .change(inflation=3). For another country, write pm.inflation(country="Japan").')  # fmt: skip
        return super().change(*lines, name=name, **new)

    @property
    def data(self) -> pd.DataFrame:
        """The price of the basket in each year, and its price with steady inflation."""
        every = self._prices()
        steady = 100 * (1 + self["inflation"] / 100) ** (every.index - self.since)
        table = pd.DataFrame({"price of the basket": every[self.country], "steady inflation": steady})
        if self.other:
            table[self.other] = every[self.other]
        table.index = pd.Index([str(i) for i in table.index], name="year")
        return table

    def solve(self) -> Result:
        return Result(f"{self.name}: the price of goods that cost 100 coins in {self.since}", rounded(self.data, 0), self.plot)  # fmt: skip

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so only the steady inflation can change: .change(inflation=3), or the slider in .plot().")  # fmt: skip

    predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        d = Drawing(self)
        d.shift = ["inflation"]
        every, last = self._prices().map(lambda v: stored(v, 1)), LAST + 1
        names, years = list(every.columns), [int(t) for t in every.index]
        me = d.now("me")
        if self.other:
            theirs = every[self.other].tolist()
            d.line(years, theirs, GRAY, f"{self.other}, %{{x}}<br>%{{y:,.0f}} coins")
        mine = pick(me, d.table("price", [every[i].tolist() for i in names]))
        d.line(years, mine, BLUE, words(NAME, ", %{x}<br>%{y:,.0f} coins"))
        end = calc("last", mine)
        steady = [calc("*", 100, d.now("(1 + inflation / 100)^t", at={"t": t - self.since})) for t in years]
        d.line(years, steady, INK, "steady inflation, %{x}<br>%{y:,.0f} coins", width=1.8)
        middle = len(years) // 2
        high = pick(me, [float(1.15 * max(120, every[i].max(), every[self.other].max() if self.other else 0)) for i in names])  # fmt: skip
        d.note(years[middle], steady[middle], if_positive(calc("-", high, steady[middle]), "steady inflation", ""), INK, xanchor="right", yanchor="bottom", xshift=-4, yshift=6)  # fmt: skip
        if self.other:  # two names at the same height move apart
            close = calc("-", calc("*", high, 0.06), calc("size", calc("-", end, theirs[-1])))
            up = if_positive(calc("-", theirs[-1], end), 9, -9)
            d.note(last, theirs[-1], self.other, GRAY, xanchor="left", xshift=5, yshift=if_positive(close, up, 0))
            d.note(last, end, NAME, BLUE, xanchor="left", xshift=5, yshift=if_positive(close, calc("-", 0, up), 0))
        else:
            d.note(last, end, NAME, BLUE, xanchor="left", xshift=5)
        d.layout["xaxis"] = axis("Year", range=[self.since, last])
        d.layout["yaxis"] = axis(f"Price of the basket (coins, {self.since} = 100)", range=[0, high])
        d.layout["margin"] |= {"r": 110}
        average = pick(me, [near(100 * ((v / 100) ** (1 / (last - self.since)) - 1), 1) for v in every.iloc[-1]])
        away = calc("size", calc("-", d.now("inflation"), average))
        first = words(f"A basket of goods for 100 coins in {self.since} cost ", calc("round", end), f" coins in {last} in ", THE_NAME)  # fmt: skip
        first = words(first, f" and {near(theirs[-1]):,.0f} in {the(self.other)}." if self.other else ".")
        still = "Which steady inflation leads from the first price to the last one? Move inflation."
        told = words("With steady inflation of ", d.now("inflation"), " percent a year, the basket costs ", calc("round", steady[-1]), f" coins in {last}.")  # fmt: skip
        found = if_positive(calc("-", 0.051, away), " You found it: this is the average inflation of the country. In which years did prices rise faster?", if_positive(calc("-", steady[-1], end), " This is too much.", " This is too little."))  # fmt: skip
        story = d.story([], ["inflation"], still, [{"moved": ["inflation"], "text": words(told, found)}], first)
        d.source = f"The coins are the money of each country. Data: {BANK}"
        here = [{"name": i, "the": the(i), "numbers": {"me": float(n)}} for n, i in enumerate(names) if i != self.other]
        return d.finish(
            words("The price of a basket in ", THE_NAME, f" and in {the(self.other)}" if self.other else "", f" since {self.since}"),
            story,
            d.sliders(["inflation"]),
            [],
            "price after t years = 100 × (1 + inflation / 100)<sup>t</sup>",
            ratio="offer",
            places={"label": "Find a country", "stays": True, "list": here},
        )  # fmt: skip


def real_basket(country: str, other: str | None = None, since: int | None = None) -> RealBasket:
    chosen = since
    since = 1999 if since is None else _first_year(since, 1980, LAST - 9)
    d = data("prices")
    codes = d.drop_duplicates("country")
    made = fast(RealBasket, country, {"inflation": 2, "me": 0}, [])
    made.since, made.chosen = since, chosen
    names = list(made._prices().columns)
    found = [country_name(i, codes.country, codes.code, "prices") if i is not None else None for i in (country, other)]
    for i in found:
        if i and i not in names:
            has = set(d[d.country == i].year)
            later = next((t for t in range(since, LAST - 8) if has >= set(range(t + 1, LAST + 2))), None)
            way = f"Its data are complete with since={later}." if later else "Choose another country."
            raise ValueError(f"The data have no inflation for {the(i)} in some years after {since}. {way}")
    if found[0] == found[1]:
        raise ValueError(f"Both countries are {the(found[0])}. Write another name for `other`.")
    made.country, made.other = found
    made.name = made.place = found[0]
    made._numbers["me"] = float(names.index(found[0]))
    made._solve()
    fast_ = 100 * ((made._prices()[found[0]].iloc[-1] / 100) ** (1 / (LAST + 1 - since)) - 1)
    if fast_ > 15:  # a country with very high inflation needs a longer slider
        made.reach = {"inflation": (0.0, float(np.ceil(fast_ / 5) * 10))}
    return made


def _one(x: float) -> str:
    return f"{near(x, 1):.1f}".removesuffix(".0")


def real_cycle(
    country: str | None = None, output: object = None, name: str | None = None, until: int | None = None
) -> RealCycle:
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
    years = [int(t) for t in series.index]
    numbers = {"bend": 2}
    whole = years == list(range(years[0], years[0] + len(years))) and len(years) >= 30  # no holes, and long enough
    if whole:
        first, last = years[19], years[-1]
        limits = RealCycle.limits | {
            "until": (first, last, f"The graph needs at least 20 years, so it goes from {first} to {last}.")
        }
        numbers["until"] = last if until is None else until
    elif until is not None:
        raise ValueError("until= needs at least 30 years of data without a hole.")
    made = RealCycle("\n".join(f"{i} = {v}" for i, v in numbers.items()), name or found)
    if whole:
        made.limits, made.reach = limits, RealCycle.reach | {"until": (float(first), float(last))}
        made._number("until", numbers["until"])
    made.series, made.label, made.source, made.country = series, label, source, found if country is not None else ""
    return made


# Investment and consumption, and what interest rates do to them ------------------------------------------

FELL = 1981  # the first year with changes of both


@lru_cache
def _buying() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """The yearly growth of output, consumption, and investment. A part is its share times real output, so it is an estimate."""
    (output,) = full_years("output", ("output",), 1970, LAST)
    people = data("penn")
    people = people[(people.year == LAST) & (people.pop_millions >= 1)].country
    bank = data("world bank")
    parts = [bank.pivot(index="year", columns="country", values=i).loc[FELL - 1 : LAST] for i in ("consumption", "investment")]  # fmt: skip
    full = [c for c in output if c in set(people) and all(c in p and p[c].notna().all() for p in parts)]
    output = output.loc[FELL - 1 :, full]
    return tuple((100 * t.pct_change(fill_method=None)).iloc[1:] for t in (output, *(output * p[full] for p in parts)))


WITHOUT_YEARS = ", or it has less than one million people"
BUYING = f"The changes of consumption and investment are estimates: each part is its share of GDP times real output, so both use the price of all output, and not their own prices. {SAMPLE} from {FELL - 1} to {LAST} and at least one million people. Data: {PENN}; {BANK}"  # fmt: skip


class RealSpending(Model):
    """How fast investment and consumption of a real country grow in each year: estimates with the price of all output."""

    speak = "level"
    meaning = {"me": "the country"}
    graphs = {"path": "_draw_path", "rates": "_draw_rates"}
    country = ""

    @property
    def data(self) -> pd.DataFrame:
        """Growth of output, and estimates for consumption and investment, in percent."""
        made = pd.DataFrame({i: t[self.country] for i, t in zip(("output", "consumption", "investment"), _buying(), strict=True)})  # fmt: skip
        made.index = pd.Index([str(i) for i in made.index], name="year")
        return rounded(made, 1)

    def solve(self) -> Result:
        return Result(f"{self.name}: growth from the year before, in percent (consumption and investment are estimates)", self.data, self.plot)  # fmt: skip

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so nothing can change here. Choose another country in the list of .plot().")  # fmt: skip

    change = predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_rates(self) -> Graph:
        return rates_countries(self.country)

    def _draw_path(self) -> Graph:
        """Two lines, and gray years in which output fell."""
        names = list(_buying()[0].columns)
        _, d, places = _cloud(self.country, names, {}, 0)
        me = d.now("me")
        years = [int(t) for t in _buying()[0].index]
        output, eaten, built = (pick(me, d.table(i, _lists([t[c] for c in names]))) for i, t in zip(("Y", "C", "I"), _buying(), strict=True))  # fmt: skip
        size = level(20, calc("*", calc("max", calc("size", built)), 1.08))
        fell = calc("above", 0, output)
        d.data.append({"type": "bar", "x": years, "base": minus(size), "y": calc("*", fell, calc("*", size, 2)), "width": 1, "marker": {"color": "#e4e4e4"}, "hoverinfo": "skip"})  # fmt: skip
        d.line(years, built, BLUE, "%{x}<br>investment: %{y:.1f} percent")
        d.line(years, eaten, GAP, "%{x}<br>consumption: %{y:.1f} percent")
        d.layout["xaxis"] = axis("Year", range=[years[0] - 0.7, years[-1] + 0.7])
        d.layout["yaxis"] = axis("Growth from the year before (percent)", range=[minus(size), size], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 20}
        at = {"xref": "paper", "xanchor": "left", "yanchor": "top"}
        for place, what, color in (
            (0.01, "investment", BLUE),
            (0.26, "consumption", GAP),
            (0.58, "gray: output fell", QUIET),
        ):
            d.note(place, size, what, color, **at, yshift=-4)
        count = calc("sum", fell)
        worst = calc("where", minus(output), list(range(len(years))))
        low = calc("min", output)
        more = calc("sum", calc("*", fell, calc("above", eaten, built)))
        when_ = pick(worst, [str(t) for t in years])
        bad = words("The worst year for output in ", THE_NAME, " was ", when_, ": output fell by ", tenth(minus(low)), " percent. By our estimates, consumption ", _changed(pick(worst, eaten)), ", and investment ", _changed(pick(worst, built)), ". Output fell in ", count, if_positive(calc("-", count, 1), " years", " year"), ", and investment did worse than consumption in ", more, " of them.")  # fmt: skip
        first = if_positive(count, bad, words("In ", THE_NAME, f", output did not fall in any year since {FELL}."))
        still = "Which of the two lines is calm, and which one is restless? Then find a country that you know."
        d.source = BUYING
        return d.finish(
            words("Investment and consumption in ", THE_NAME),
            d.story([], [], still, [], first),
            [],
            [],
            "both lines are estimates, made with the price of all output",
            places=places,
        )


def real_spending(country: str, name: str | None = None) -> RealSpending:
    names = list(_buying()[0].columns)
    found = _find(country, names, "spending", WITHOUT_YEARS)
    made = fast(RealSpending, name or found, {"me": float(names.index(found))}, [])
    made.country = found
    if found not in set(_savings().country):
        made.graphs = {"path": "_draw_path"}
    return made


@lru_cache
def _savings() -> pd.DataFrame:
    """The interest on savings, inflation, and investment, for countries with at least 20 years."""
    bank = data("world bank")
    rates = data("interest").merge(bank[["country", "year", "investment"]].dropna(), on=["country", "year"])
    return rates[rates.groupby("country").year.transform("size") >= 20]


def spending_world(country: str) -> Graph:
    """Estimates of the change of consumption and of investment in one year, for many countries. Play goes from year to year."""
    output, eaten, built = _buying()
    names, years = list(output.columns), [int(t) for t in output.index]
    me = _find(country, names, "spending", WITHOUT_YEARS)
    _, d, places = _cloud(me, names, {}, years.index(2009))
    ys, xs, up = (pick(CLOCK, d.table(i, _lists([t.loc[y] for y in t.index]))) for i, t in (("I", built), ("C", eaten), ("Y", output)))  # fmt: skip
    (left, right), (low, high) = (-15, 15), (-40, 40)
    d.line([0, 0], [low, high], INK, width=1)
    d.line([left, right], [0, 0], INK, width=1)
    d.line([left, right], [left, right], QUIET, width=1.6, dash="dot")
    d.note(right, right, "both change by<br>the same percent", QUIET, xanchor="right", yanchor="bottom", xshift=-4, yshift=8, align="right")  # fmt: skip
    x, y = _points(d, xs, ys, names, "consumption", "investment")
    d.data[-2]["marker"] |= {"color": pick(CLOCK, d.table("color", [[ALONG if v < 0 else GRAY for v in output.loc[t]] for t in output.index]))}  # fmt: skip
    d.note(left, high, "orange: output fell", ALONG, xanchor="left", yanchor="top", xshift=6, yshift=-4)
    d.layout["xaxis"] = axis("Change of consumption (percent)", range=[left, right])
    d.layout["yaxis"] = axis("Change of investment (percent)", range=[low, high])
    d.layout["margin"] |= {"r": 24}
    fell = calc("above", 0, up)
    count, worse = calc("sum", fell), calc("sum", calc("*", fell, calc("above", xs, ys)))
    outside = calc("sum", calc("most", calc("above", calc("size", xs), right), calc("above", calc("size", ys), high)))
    away = if_positive(outside, words(" ", outside, if_positive(calc("-", outside, 1), " countries are", " country is"), " outside the picture."), "")  # fmt: skip
    many = words("Output fell in ", count, f" of {len(names)} countries. In ", worse, " of them, investment did worse than consumption.")  # fmt: skip
    first = words("Our estimates for ", pick(CLOCK, [str(t) for t in years]), ": consumption in ", THE_NAME, " ", _changed(x), ", and investment ", _changed(y), ". ", if_positive(count, many, f"Output did not fall in any of the {len(names)} countries."), away)  # fmt: skip
    still = "Look at the orange points: are they above or below the dotted line? Then press Play."
    d.source = BUYING
    return d.finish(
        f"One year in {len(names)} countries: consumption and investment",
        d.story([], [], still, [], first),
        [],
        [],
        "below the dotted line, investment did worse than consumption",
        places=places,
        clock={"last": len(years) - 1, "zero": years[0], "unit": "", "pace": 700},
        height=470,
    )


def rates_countries(country: str) -> Graph:
    """Does investment fall when real interest rates are high? One point for each year of a country."""
    rates = _savings()
    names = sorted(set(rates.country))
    try:
        me = country_name(country, pd.Series(names), rates.drop_duplicates("country").set_index("country").code[names].reset_index(drop=True), "interest")  # fmt: skip
    except ValueError:
        raise ValueError(f"The library has the interest on savings of many years for {len(names)} countries: {', '.join(names)}.") from None  # fmt: skip
    _, d, places = _cloud(me, names, {}, 0)
    turn, rows = d.now("me"), []
    for c in names:
        one = rates[rates.country == c]
        one = one.assign(real=one.deposit_rate - one.inflation)
        high = one.real > one.real.median()
        pad = 0.06 * (one.real.max() - one.real.min())
        rows.append(
            {"years": [str(t) for t in one.year], "x": [stored(v) for v in one.real], "y": [stored(v) for v in one.investment]}
            | {"color": [ALONG if i else BLUE for i in high], "middle": stored(one.real.median())}
            | {"up": stored(one.investment[high].mean()), "down": stored(one.investment[~high].mean())}
            | {"low": round(float(one.real.min() - pad), 1), "top": round(float(one.real.max() + pad), 1)}
            | {"span": f"{one.year.min()} to {one.year.max()}", "gap": float(one.investment[high].mean() - one.investment[~high].mean())}
        )  # fmt: skip
    get = lambda i: pick(turn, [r[i] for r in rows])  # noqa: E731
    middle, up, down = get("middle"), get("up"), get("down")
    d.data.append(
        {"type": "scatter", "mode": "markers", "x": get("x"), "y": get("y"), "text": get("years")}
        | {"marker": {"color": get("color"), "size": 9, "opacity": 0.8, "line": {"color": "white", "width": 1}}}
        | {"hovertemplate": "<b>%{text}</b><br>real interest rate: %{x:.1f} percent<br>investment: %{y:.1f} percent of GDP<extra></extra>"}
    )  # fmt: skip
    d.line([get("low"), middle], [down, down], BLUE, words("the average of the years with low rates: ", tenth(down)), width=2.6)  # fmt: skip
    d.line([middle, get("top")], [up, up], ALONG, words("the average of the years with high rates: ", tenth(up)), width=2.6)  # fmt: skip
    d.note(get("low"), 45, "low real rates", BLUE, xanchor="left", yanchor="top", yshift=-4, xshift=4)
    d.note(get("top"), 45, "high real rates", ALONG, xanchor="right", yanchor="top", yshift=-4, xshift=-4)
    d.layout["xaxis"] = axis("Real interest on savings (percent)", range=[get("low"), get("top")])
    d.layout["yaxis"] = axis("Investment (percent of GDP)", range=[0, 45])
    d.layout["margin"] |= {"r": 24}
    lower = sum(r["gap"] < 0 for r in rows)
    change = get("gap")
    first = words("In ", THE_NAME, ", investment was ", tenth(calc("size", change)), if_positive(calc("size", calc("-", tenth(calc("size", change)), 1)), " points", " point"), if_positive(change, " higher", " lower"), " in the years with high real interest rates, ", get("span"), f". This difference is below zero in {lower} of {len(names)} countries, and above zero in {len(names) - lower}.")  # fmt: skip
    still = "Do high interest rates stop projects in these data? Look at three more countries before you answer."
    d.source = f"The real rate is the interest on savings in a bank minus the inflation of the same year. A loan costs more. Data: {BANK}"  # fmt: skip
    return d.finish(
        words("Interest rates and investment in ", THE_NAME),
        d.story([], [], still, [], first),
        [],
        [],
        "orange: the half of the years with the higher real interest rates",
        places=places,
        height=430,
    )


# Central banks ---------------------------------------------------------------------------------------------------

BAD = (2008, 2009, 2020)  # years with a bad time in most of the world
BEFORE, UNTIL = "2020-02", "2021-06"  # the last month before the pandemic, and the end of the look at it
MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


def _one_or(names: list[str], country: str, codes: pd.Series) -> str:
    """The name of a central bank in the table."""
    try:
        return country_name(country, pd.Series(names), codes[names].reset_index(drop=True), "central banks")
    except ValueError as error:
        if "no numbers for" not in str(error):
            raise
        raise ValueError(f'{error} Countries with the euro share one central bank: country="Euro area".') from None


class RealPolicy(Model):
    """The interest rate of a real central bank, and how fast prices rose."""

    speak = "level"
    meaning = {"me": "the country"}
    graphs = {"path": "_draw_path", "rule": "_draw_rule"}
    country = ""
    other: str | None = None

    def _draw_rule(self) -> Graph:
        """The rate of the bank beside the rate that a simple rule asks for."""
        from pymacro101.models.realshocks import bank_rule  # it needs the tables of this file

        return bank_rule(self.country)

    @property
    def data(self) -> pd.DataFrame:
        """The rate of each December, inflation, and the difference: a rough real rate."""
        d = data("central banks")
        d = d[d.country == self.country].set_index("year")
        made = pd.DataFrame({"rate": d.rate, "inflation": d.inflation, "rough real rate": d.rate - d.inflation})
        if self.other:
            made[f"rate of {self.other}"] = data("central banks").pivot(index="year", columns="country", values="rate")[self.other]  # fmt: skip
        made.index = pd.Index([str(i) for i in made.index], name="year")
        return rounded(made, 2)

    def solve(self) -> Result:
        return Result(f"{self.name}: interest rate in December and inflation, in percent", self.data, self.plot)

    def _nothing(self, *_args, **_values):
        raise ValueError("These are real numbers of the past, so nothing can change here. Choose another country in the list of .plot().")  # fmt: skip

    change = predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        """The rate and inflation, year by year. The line between them is the rough real rate of one year."""
        d = data("central banks")
        rate, prices = (d.pivot(index="year", columns="country", values=i) for i in ("rate", "inflation"))
        names, years = _banks(), [int(t) for t in rate.index]
        last = int(prices.dropna(how="all").index[-1])
        _, paper, places = _cloud(self.country, names, {}, last - years[0])
        me = paper.now("me")

        def rows(table: pd.DataFrame) -> list[list[float | None]]:
            return [[None if pd.isna(v) else stored(v) for v in table[c]] for c in names]

        both = rate.notna() & prices.notna()
        shown = pick(me, paper.table("rate", rows(rate))), pick(me, paper.table("prices", rows(prices)))
        full = [pick(me, paper.table(i, [[stored(v) for v in t[c].fillna(0)] for c in names])) for i, t in (("rate here", rate), ("prices here", prices))]  # fmt: skip
        known = pick(CLOCK, pick(me, paper.table("known", [[int(v) for v in both[c]] for c in names])))
        i, up = (pick(CLOCK, t) for t in full)
        tops = [max(rate[c].max(), prices[c].max()) for c in names]
        lows = [min(0, rate[c].min(), prices[c].min()) for c in names]
        theirs = rate[self.other] if self.other else None
        high = pick(
            me, [round((1.25 if self.other else 1.12) * max(5, t, theirs.max() if self.other else 0), 1) for t in tops]
        )
        low = pick(me, [round(1.25 * min(t, theirs.min() if self.other else 0) - 0.3, 1) for t in lows])
        paper.data.append({"type": "bar", "x": list(BAD), "base": low, "y": [calc("-", high, low)] * len(BAD), "width": 1, "marker": {"color": "#e9e9e9"}, "hoverinfo": "skip"})  # fmt: skip
        if self.other:
            theirs = [None if pd.isna(v) else stored(v) for v in theirs]
            paper.line(years, theirs, INK, f"{self.other}, December %{{x}}<br>%{{y:.2f}} percent", width=2.2)
        paper.line(years, shown[1], ALONG, "%{x}<br>inflation: %{y:.1f} percent", width=2, dash="dot")
        paper.line(years, shown[0], BLUE, "December %{x}<br>interest rate: %{y:.2f} percent")
        now = calc("+", CLOCK, years[0])
        there = if_positive(known, True, False)
        paper.line([now, now], [up, i], GUESS, "", width=4, visible=there)
        for y, color in ((up, ALONG), (i, BLUE)):
            paper.dot(now, y, color=color, hover=words(y, " percent"), visible=there)
        paper.layout["xaxis"] = axis("Year", range=[years[0] - 0.7, years[-1] + 0.7])
        paper.layout["yaxis"] = axis("Percent", range=[low, high], zerolinewidth=1.6)
        paper.layout["margin"] |= {"r": 20}
        at = {"xref": "paper", "xanchor": "left", "yanchor": "top"}
        paper.note(0.01, high, "rate in December", BLUE, **at, yshift=-4)
        paper.note(0.62, high, "inflation", ALONG, **at, yshift=-4)
        if self.other:
            paper.note(0.01, high, self.other, INK, **at, yshift=-22)
        real = calc("-", i, up)
        year = pick(CLOCK, [str(t) for t in years])
        first = if_positive(
            known,
            words("In December ", year, ", the central bank of ", THE_NAME, " asked for ", i, " percent. Prices ", if_positive(calc("side", up, -0.05), "rose", "fell"), " by ", tenth(calc("size", up)), " percent in that year. The rate minus inflation was ", tenth(real), " percent. This is only a rough real rate, because it compares one month with a whole year."),
            words("For ", year, ", the table has no rate or no inflation for ", THE_NAME, "."),
        )  # fmt: skip
        still = "What did this bank do in the gray years? Then look for a country with a higher rate, and compare the real rates."  # fmt: skip
        paper.source = f"The gray years are {BAD[0]}, {BAD[1]}, and {BAD[2]}. The real rate is also rough because nobody knows exactly what people expected. Data: {RATES}; {BANK}. {READ}."  # fmt: skip
        return paper.finish(
            words(
                "The central banks of " if self.other else "The central bank of ",
                THE_NAME,
                f" and {the(self.other)}" if self.other else "",
            ),  # fmt: skip
            paper.story([], [], still, [], first),
            [],
            [],
            "the thick line is the rate minus inflation, a rough real rate",
            places=places,
            clock={"last": last - years[0], "zero": years[0], "unit": "", "pace": 700},
            height=440,
        )


def _banks() -> list[str]:
    """The central banks with a rate and with inflation in at least ten Decembers."""
    d = data("central banks").dropna()
    many = d.groupby("country").year.size()
    return sorted(many[many >= 10].index)


def real_policy(country: str, other: str | None = None, name: str | None = None) -> RealPolicy:
    codes = data("central banks").drop_duplicates("country").set_index("country").code
    names = _banks()
    found = _one_or(names, country, codes)
    made = fast(RealPolicy, name or found, {"me": float(names.index(found))}, [])
    made.country, made.other = found, None if other is None else _one_or(names, other, codes)
    return made


@lru_cache
def _pandemic() -> pd.DataFrame:
    """One row for each month and one column for each central bank with a rate at both ends."""
    d = _monthly_rates()
    d = d[d.month.between(BEFORE, UNTIL)].pivot(index="month", columns="country", values="policy_rate")
    return d.loc[:, d.iloc[0].notna() & d.iloc[-1].notna()].ffill()


def cuts_world(country: str) -> Graph:
    """The rate of many central banks before the pandemic, and the lowest rate until each month after it."""
    d = _pandemic()
    names, n = list(d.columns), len(d) - 1
    me = _one_or(names, country, _monthly_rates().drop_duplicates("country").set_index("country").iso3)
    before, lowest = d.iloc[0], d.cummin()
    _, paper, places = _cloud(me, names, {}, n)
    xs, ys = _lists([before])[0], pick(CLOCK, paper.table("lowest", _lists([lowest.loc[t] for t in lowest.index])))
    ends = [-1.5, 12]
    paper.line(ends, [0, 0], INK, width=1.4)
    paper.line(ends, ends, QUIET, width=1.6, dash="dot")
    paper.note(9.6, 9.6, "no change", QUIET, xanchor="right", yanchor="bottom", xshift=-8, yshift=4)
    paper.note(ends[1], 0, "a rate of zero", INK, xanchor="right", yanchor="top", xshift=-4, yshift=-3)
    x, y = _points(paper, paper.table("before", xs), ys, names, "rate in February 2020", "lowest rate after that")
    still_there = [[ALONG if before[c] - lowest.loc[t, c] < 0.005 else GRAY for c in names] for t in lowest.index]
    paper.data[-2]["marker"] |= {"color": pick(CLOCK, paper.table("color", still_there))}
    paper.note(ends[0], ends[1], "orange: no lower rate until now", ALONG, xanchor="left", yanchor="top", xshift=6, yshift=-4)  # fmt: skip
    paper.layout["xaxis"] = axis("Rate in February 2020 (percent)", range=ends)
    paper.layout["yaxis"] = axis("Lowest rate since then (percent)", range=ends)
    paper.layout["margin"] |= {"r": 24}
    cut, moved = calc("-", x, y), calc("sum", calc("above", calc("-", paper.table("before", xs), ys), 0.004))
    until = pick(CLOCK, [f"{MONTHS[int(t[5:]) - 1]} {t[:4]}" for t in d.index])
    mine = if_positive(calc("-", cut, 0.004), words("The central bank of ", THE_NAME, " lowered its rate from ", x, " to ", y, " percent. "), words("The central bank of ", THE_NAME, " stayed at ", x, " percent. "))  # fmt: skip
    first = words(mine, "Until ", until, ", ", moved, f" of {len(names)} banks had lowered their rates.", _outside(xs, ys, tuple(ends)))  # fmt: skip
    still = "Where did the orange points stand before the bad year began? Then go back to February 2020 and press Play."
    paper.source = f"The banks differed in many other ways, so this picture is no proof. The euro area has its rate for loans. Data: {RATES}. {READ}."  # fmt: skip
    return paper.finish(
        f"{len(names)} central banks in a bad year",
        paper.story([], [], still, [], first),
        [],
        [],
        "far below the dotted line, a bank lowered its rate a lot",
        places=places,
        clock={"last": n, "unit": "month", "pace": 500},
        height=480,
    )


# Any table of real data -------------------------------------------------------------------------------------------

LINES = (BLUE, INK, ALONG, SHIFT, GUESS, GAP, GRAY)


def _unit(d: pd.DataFrame, columns: tuple[str, ...]) -> str:
    """The name of the axis: Unemployment (percent of the labor force)."""
    units = [d.attrs.get("columns", {}).get(c, "") for c in columns]
    if len(columns) > 1:
        return "Percent" if all(u.startswith("percent") for u in units) else ""
    return capital(columns[0].replace("_", " ")) + (f" ({units[0]})" if units[0] else "")


def data_graph(d: pd.DataFrame, columns: tuple[str, ...]) -> Graph:
    """Bars for countries, or one line for each country over the years."""
    d = d.reset_index() if d.index.name else d
    numbers = [c for c in d if c != "year" and pd.api.types.is_numeric_dtype(d[c])]
    if "country" not in d or not numbers:
        raise ValueError("A graph needs a column with countries and a column with numbers.")
    columns = columns or tuple(numbers[:1])
    for c in columns:
        if c not in numbers:
            raise ValueError(f"The table has no numbers in {c!r}. You can draw: {', '.join(numbers)}.")
    paper = Drawing(Model("one = 1\nsame = one", "the world"))
    said = [c.replace("_", " ") for c in columns]
    title = capital(" and ".join(said))
    if "year" in d and d.year.nunique() > 1:
        names = list(dict.fromkeys(d.country))
        if len(columns) > 1 or len(names) > len(LINES):
            raise ValueError(f'A graph over the years shows one column and up to {len(LINES)} countries. Choose them first, for example d[d.country.isin(["Japan", "Bolivia"])].plot("{columns[0]}").')  # fmt: skip
        years = [int(d.year.min()), int(d.year.max())]
        for name, color in zip(names, LINES, strict=False):
            one = d[d.country == name].dropna(subset=[columns[0]]).sort_values("year")
            values = [clean(round(float(v), 3)) for v in one[columns[0]]]
            paper.line([int(y) for y in one.year], values, color, f"<b>{name}</b>, %{{x}}<br>{said[0]}: %{{y:,.4~g}}", name=name, showlegend=True)  # fmt: skip
        every = d[columns[0]].dropna()
        paper.layout["xaxis"] = axis("Year", range=[years[0] - 1, years[1] + 1])
        paper.layout["yaxis"] = axis(_unit(d, columns), range=[min(0, 1.08 * float(every.min())), 1.08 * float(every.max())])  # fmt: skip
        paper.layout["margin"] |= {"r": 24, "t": 40}
        height = 430
        still = "When do the lines move together, and when do they not? Point at a line to read a number, or press a name to hide its line."
    else:
        if len(d) > 40:
            raise ValueError('Bars show up to 40 countries. Choose them first, for example with .head(10), or with .sort_values("' + columns[0] + '").head(10).')  # fmt: skip
        names = [str(i) for i in d.country]
        for c, word, color in zip(columns, said, LINES, strict=False):
            values = [None if pd.isna(v) else clean(round(float(v), 3)) for v in d[c]]
            paper.data.append(
                {
                    "type": "bar",
                    "orientation": "h",
                    "y": names,
                    "x": values,
                    "name": word,
                    "marker": {"color": color},
                    "text": ["" if pd.isna(v) else show(near(v, 1)) for v in d[c]],
                    "textposition": "outside",
                    "cliponaxis": False,
                    "hovertemplate": f"<b>%{{y}}</b><br>{word}: %{{x:,.4~g}}<extra></extra>",
                }
            )
        most = float(d[list(columns)].max().max())
        paper.layout["xaxis"] = axis(_unit(d, columns), range=[min(0, 1.15 * float(d[list(columns)].min().min())), 1.12 * most])  # fmt: skip
        paper.layout["yaxis"] = axis("", autorange="reversed", showgrid=False)
        paper.layout |= {"barmode": "group", "bargap": 0.25}
        paper.layout["margin"] |= {"r": 40, "t": 36 if len(columns) > 1 else 12}
        height = max(230, 90 + (22 + 16 * len(columns)) * len(names))
        still = "Which country surprises you? Point at a bar to read its numbers."
    paper.layout |= {"showlegend": len(paper.data) > 1, "legend": {"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom", "traceorder": "normal"}}  # fmt: skip
    if d.attrs.get("source"):
        paper.source = f"Data: {d.attrs['source']}"
    return paper.finish(title, paper.story([], [], still, []), [], height=height)
