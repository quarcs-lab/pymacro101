"""Models of a whole island: the parts of spending, money and prices, trend and cycle, and the economy as a whole."""

from __future__ import annotations

import re

from pymacro101 import _equations as eq
from pymacro101._data import BANK
from pymacro101._draw import Drawing
from pymacro101._equations import ALWAYS
from pymacro101._live import THE_NAME, Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, SHIFT, axis
from pymacro101._model import Model, Result
from pymacro101._say import compared, goes, minus, output, tenth, total
from pymacro101._words import nice, show
from pymacro101.models._make import fast
from pymacro101.models.countries import (
    RealCycle,
    cycle_world,
    growth_years,
    money_world,
    one_shock,
    prices_world,
    real_cycle,
    spending_of,
    spending_places,
    spending_years,
)
from pymacro101.models.promises import RealPrices, real_prices
from pymacro101.models.together import TURNS, draw_game, game, play, shock_plan

CLEAR = "rgba(0,0,0,0)"


def bars(d: Drawing, names: list[str], bases: list, heights: list, colors: list[str], start=(), panel="") -> None:
    """Bars with their numbers, and the bars of the start as empty gray frames."""
    base = {"type": "bar", "x": names, "width": 0.62, "cliponaxis": False, "xaxis": "x" + panel, "yaxis": "y" + panel}
    if start:
        frame = {"color": CLEAR, "line": {"color": GRAY, "width": 1.6}}
        d.data.append(
            base
            | {"base": start[0], "y": start[1], "width": 0.72, "marker": frame, "hoverinfo": "skip"}
            | {"visible": when("any", True, False)}
        )
    d.data.append(
        base
        | {"base": bases, "y": heights, "marker": {"color": colors}}
        | {"hovertemplate": "%{x}: %{customdata}<extra></extra>", "customdata": heights}
        | {"text": [words(h) for h in heights], "textposition": "outside", "textfont": {"color": INK}}
    )
    d.layout["barmode"] = "overlay"


class Accounts(Model):
    """GDP as the sum of spending: people, firms, the government, and the rest of the world."""

    keywords = ("C", "I", "G", "exports", "imports", "P")
    example = "Y = C + I + G + NX"
    meaning = {
        "C": "what people buy",
        "I": "what firms and families invest",
        "G": "what the government buys",
        "exports": "goods sold to other countries",
        "imports": "goods bought from other countries",
        "P": "price of one unit",
        "NX": "exports minus imports",
        "Y": "GDP",
        "nominal GDP": "GDP in the prices of the year",
    }
    rows = ["NX = exports − imports", "Y = C + I + G + NX", "nominal GDP = P × Y"]
    axes = (("C", "Y"),)
    graphs = {"parts": "_draw_parts", "prices": "_draw_prices", "counts": "_draw_counts", "world": "_draw_world"}
    speak = "level"
    limits = dict.fromkeys(("C", "I", "G", "exports", "imports"), (0, None, "Nobody can spend less than nothing."))
    year = 0  # the year of the data, for a real country
    late = ""  # why it is not the newest year

    @property
    def reach(self) -> dict[str, tuple[float, float]]:
        """The sliders reach from nothing to twice the start, so they fit a small island and a large one."""
        if self.year:
            return {"C": (0.0, 120.0)} | dict.fromkeys(("I", "G", "exports", "imports"), (0.0, 60.0))
        first = (self._before or self)._numbers
        return {i: (0.0, max(10.0, 2 * v)) for i, v in first.items()} | {"P": (0.0, 3.0)}

    def _draw_counts(self) -> Graph:
        """Ten things that happened on the island. The student ticks what belongs to GDP."""
        return what_counts()

    def _draw_world(self, country: str = "India") -> Graph:
        """Income per person at the exchange rate, and at the same prices for all countries."""
        return prices_world(country)

    def _draw_years(self) -> Graph:
        """The parts of GDP of a real country over the years, and a test of the rule that people buy a fixed share."""
        return spending_years(self.name)

    def _draw_growth(self) -> Graph:
        """Growth in money of a real country: more goods, or higher prices?"""
        return growth_years(self.name)

    def _draw_country(self, d: Drawing) -> Graph:
        """The same bars for a real country, in percent of its GDP."""
        d.layout["yaxis"]["title"]["text"] = "Percent of GDP"
        nx = d.now("NX")
        buys = [tenth(d.now(i)) for i in ("C", "I", "G")]
        first = words(
            f"In {self.year}{self.late}, people in ", THE_NAME, " buy ", buys[0], " percent of GDP, firms and families invest ", buys[1],
            " percent, and the government buys ", buys[2], " percent. The country sells ", tenth(calc("size", nx)),
            if_positive(nx, " percent more to other countries than it buys from them.", " percent less to other countries than it buys from them."),
            when("any", "", " Go to another country below: what is different?"),
        )  # fmt: skip
        d.source = f"The numbers of {self.year}, at the prices of each country. Data: {BANK}"
        return d.finish(
            words("Who buys what ", THE_NAME, " makes?"),
            d.story([], [], "", [], first),
            d.sliders(d.shift),
            d.equation("Y"),
            "Y = C + I + G + NX",
            places=spending_places(self.year),
        )

    def _draw_parts(self) -> Graph:
        """Each part of spending stands on the parts before it, and imports go down again."""
        d = Drawing(self)
        d.shift = ["C", "I", "G", "exports", "imports"]
        names = ["people, C", "firms, I", "government, G", "exports", "imports", "GDP, Y"]
        sums = ["0 × C", "C", "C + I", "C + I + G", "C + I + G + exports", "0 × C"]
        parts = ["C", "I", "G", "exports", "−imports", "Y"]
        old = [[d.start(s) for s in sums], [d.start(p) for p in parts]]
        new = [[d.now(s) for s in sums], [d.now(p) for p in parts]]
        bars(d, names, *new, [BLUE] * 4 + [GAP, INK], old)
        top = calc("most", d.now("C + I + G + exports"), d.start("C + I + G + exports"))
        d.layout["xaxis"] = axis("", showgrid=False, zeroline=False)
        d.layout["yaxis"] = axis(
            "Spending", range=[0, level(1.15 * d.number("C + I + G + exports"), calc("*", top, 1.08))]
        )
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        same = calc("-", 0.005, calc("size", calc("-", d.now("Y"), d.start("Y"))))
        notes = [
            {
                "moved": ["imports"],
                "text": if_positive(
                    same,
                    "Imports are already inside the other parts, and nobody on the island made them. So GDP stays the same.",
                    when(
                        ["C", "I", "G"],
                        "",
                        "But who buys these imports? They are also a part of C, I, or G, so move one of these too.",
                    ),
                ),
            }
        ]
        if self.year:
            return self._draw_country(d)
        price = nice(0.03 * abs(d.number("Y")))
        more = [show(d.number(i) + price) for i in ("I", "imports")]
        still = f"A firm buys a machine from another country for {show(price)}: move I to {more[0]} and imports to {more[1]}. Does GDP rise?"  # fmt: skip
        story = d.story([], d.shift, still, notes, tell=[goes(d, "GDP", d.now("Y"), d.start("Y"))])
        return d.finish(
            words("Who buys what ", d.place(), " makes?"),
            story,
            d.sliders(d.shift),
            d.equation("Y"),
            "Y = C + I + G + NX",
        )

    def _predicted(self, y, guess, first):
        return self._own(self._draw_parts(), first, "GDP, Y", guess, y, guess) if y == "Y" else None

    def _draw_prices(self) -> Graph:
        """The same goods, counted in the prices of the start and in the prices of now."""
        self._need("prices", "nominal GDP")
        d = Drawing(self)
        d.shift = ["P", "C", "I", "G", "exports", "imports"]
        names = ["real GDP, Y", "nominal GDP, P × Y"]
        old = [[0, 0], [d.start("Y"), d.start("nominal GDP")]]
        bars(d, names, [0, 0], [d.now("Y"), d.now("nominal GDP")], [INK, BLUE], old)
        top = calc("most", d.now("Y"), d.now("nominal GDP"))
        d.layout["xaxis"] = axis("", showgrid=False, zeroline=False)
        d.layout["yaxis"] = axis("GDP", range=[0, level(1.3 * d.number("Y"), calc("*", top, 1.12))])
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        tell = [
            goes(d, "nominal GDP", d.now("nominal GDP"), d.start("nominal GDP")),
            goes(d, "real GDP", d.now("Y"), d.start("Y")),
        ]
        notes = [
            {"moved": ["P"], "text": when(["C"], "", "The island makes the same goods, and only the prices change.")}
        ]
        still = "All prices double: move P to 2. Does the island make more goods? Then bring P back and move C."
        story = d.story([], d.shift, still, notes, tell=tell)
        return d.finish(
            words("More goods or higher prices in ", d.place(), "?"),
            story,
            d.sliders(["P", "C"]),
            d.equation("nominal GDP"),
            "nominal GDP = P × Y",
        )


THINGS = {  # what happened, its price in coins, does it count, and the reason
    "haircut": ("a family pays a hairdresser", 20, 1, "a new service"),
    "flour": ("a bakery buys it for its bread", 15, 0, "it is inside the bread"),
    "bread": ("families buy it from the bakery", 40, 1, "a new good, with the flour inside"),
    "old bicycle": ("a student sells it to a neighbor", 30, 0, "it counted when it was new"),
    "new house": ("a family builds it", 90, 1, "a new good that lasts, so it is investment"),
    "gift": ("a grandmother sends money", 25, 0, "nobody makes anything for it"),
    "public school": ("the government pays the teachers", 35, 1, "it counts with its cost"),
    "foreign phone": ("a family buys it", 50, 0, "another country made it"),
    "coffee": ("farmers sell it to another country", 60, 1, "made here, so an export counts"),
    "home cooking": ("a father cooks for his children", 20, 0, "real work, but nobody pays for it"),
}


def what_counts() -> Graph:
    """A small game: ten boxes to tick, and a bar for each thing."""
    names = list(THINGS)
    rows = [f"{i} = 0" for i in (*names, "check")]
    model = Model("\n".join([*rows, "zero = 0 × check"]), "Islandia")
    model.switches = dict.fromkeys((*names, "check"), ("no", "yes"))
    model.meaning |= {i: f"{what}, {price} coins" for i, (what, price, _, _) in THINGS.items()}
    model.meaning["check"] = "show me which answers are right"
    d = Drawing(model)
    show_ = d.now("check")
    right = [calc("-", 1, calc("size", calc("-", d.now(i), good))) for i, (_, _, good, _) in THINGS.items()]
    good = right[0]
    for one in right[1:]:
        good = calc("+", good, one)
    picked = calc("*", 0, show_)
    for i, (_, price, _, _) in THINGS.items():
        picked = calc("+", picked, calc("*", price, d.now(i)))
    y = [f"{i} " for i in names]
    prices = [price for _, price, _, _ in THINGS.values()]
    d.data.append(
        {
            "type": "bar",
            "orientation": "h",
            "y": y,
            "x": prices,
            "marker": {"color": [if_positive(d.now(i), BLUE, "#d9d9d9") for i in names]},
            "width": 0.68,
            "hovertemplate": "%{y}: %{x} coins<extra></extra>",
        }
    )
    for name, row, price, ok, (_, _, _, why) in zip(names, y, prices, right, THINGS.values(), strict=True):
        told = if_positive(ok, words("<b>✓</b> ", why), words("<b>✗ ", why, "</b>"))
        plain = if_positive(d.now(name), "in GDP", "")
        d.note(price, row, if_positive(show_, told, plain), if_positive(show_, if_positive(ok, INK, ALONG), BLUE), xanchor="left", xshift=6)  # fmt: skip
    d.layout["xaxis"] = axis("Price in coins", range=[0, 205])
    d.layout["yaxis"] = axis("", autorange="reversed", showgrid=False)
    d.layout["margin"] |= {"r": 12}
    result = words("Your GDP is ", picked, " coins")
    all_right = calc("-", good, len(names) - 0.5)
    checked = if_positive(
        all_right,
        words(result, ", and all answers are right. GDP counts what is new and made here. The work at home is real too, but it stays outside."),
        words(result, ". ", good, f" of your {len(names)} answers are right. The orange lines say why the others are not."),
    )  # fmt: skip
    first = if_positive(
        show_,
        checked,
        when("any", words(result, " so far. Decide about all ten things, and then tick check."), "Ten things happened on the island this year. Which ones belong to the GDP of this year? Tick them below, and watch the bars."),
    )  # fmt: skip
    return d.finish(
        "What counts in GDP, and what does not?",
        d.story([], [], "", [], first),
        d.sliders([*names, "check"]),
        [],
        "GDP = all final goods and services of a year, added up with their prices",
        height=400,
    )


def accounts(
    C: float = 240,
    I: float = 80,  # noqa: E741
    G: float = 72,
    exports: float = 80,
    imports: float = 72,
    P: float = 1,
    name: str = "Islandia",
    country: str | None = None,
    year: int | None = None,
) -> Accounts:
    """GDP and its parts: pm.accounts().plot()

    pm.accounts().change(I=90, imports=82).plot()    a machine from another country
    pm.accounts().plot("prices")                     more goods, or only higher prices?
    pm.accounts().plot("counts")                     what belongs to GDP? Ten things to decide

    ghana = pm.accounts(country="Ghana")             a real country
    ghana.plot("years")                              the same parts since 1980
    ghana.plot("prices")                             more goods, or higher prices, year by year?
    pm.accounts().plot("world", country="India")     what does the income of a country buy at home?

    C, I, G: what people, firms, and the government buy
    exports, imports: goods sold to other countries, and bought from them
    P: the price of one unit. 1 is the level of the start.
    country, year: a real country, for example pm.accounts(country="Bolivia"). Its parts are in percent of GDP.
        Without a year, you get the newest one up to 2023.
    """
    if country is not None:
        if (C, I, G, exports, imports, P) != (240, 80, 72, 80, 72, 1):
            raise ValueError("The numbers of a country come from the data. Use .change() to try other numbers.")
        found, year, parts, late = spending_of(country, year)
        made = fast(Accounts, found, parts, Accounts.rows[:2])
        made.year, made.late = year, late
        made.graphs = {"parts": "_draw_parts", "years": "_draw_years", "prices": "_draw_growth"}
        made._note = f"The parts of GDP in {year}, in percent of GDP."
        return made
    return fast(Accounts, name, {"C": C, "I": I, "G": G, "exports": exports, "imports": imports, "P": P})


class Money(Model):
    """Money, output, and prices over the years: M V = P Y."""

    keywords = ("money growth", "output growth", "V", "M", "Y")
    arguments = {"money growth": "money", "output growth": "output"}
    positive = ("V", "M", "Y")
    example = "P = M V / Y"
    meaning = {
        "M": "coins",
        "V": "how often a coin is spent in a year",
        "Y": "output",
        "money growth": "growth of money, percent a year",
        "output growth": "growth of output, percent a year",
        "P": "price of one unit",
        "π": "inflation",
        "ΔM": "new coins",
        "ΔY": "new output",
    }
    rows = [
        "P = M V / Y",
        "ΔM = money growth / 100 × M",
        "ΔY = output growth / 100 × Y",
        "π = 100 × (1 + money growth / 100) / (1 + output growth / 100) − 100",
    ]
    axes = (("money growth", "π"), ("M", "P"))
    reach = {"money growth": (-10.0, 80.0), "output growth": (-5.0, 10.0), "V": (1.0, 8.0)}
    limits = dict.fromkeys(
        ("money growth", "output growth"), (-50, 1000, "It is a growth rate in percent a year, from −50 to 1,000.")
    )
    graphs = {"path": "_draw_path", "world": "_draw_world"}
    speak = "level"
    main = "P"
    years = 10

    def _draw_world(self, country: str = "Japan") -> Graph:
        """The growth of money and inflation in real countries."""
        return money_world(self, country)

    def _index(self, d: Drawing) -> tuple[list[str], list]:
        names = ["M", "Y", "P"]
        first = [repr(d.value_of(d.start(i))) for i in names]
        return [f"100 × {i} / {x}" for i, x in zip(names, first, strict=True)], names

    def _draw_path(self) -> Graph:
        """Money, output, and prices. All of them start at 100."""
        d = Drawing(self)
        d.shift = ["money growth", "output growth", "V"]
        sources, _ = self._index(d)
        said = ("money", "output", "prices")
        d.meaning |= dict(zip(sources, said, strict=True))
        d.time(sources, self.years, label="Year 0 = 100", colors=(SHIFT, BLUE, INK))
        ends = [calc("last", d.years(self.years, s)) for s in sources]
        notes = d.layout["annotations"][-3:]
        up = calc("side", ends[0], ends[1])  # the three names keep a distance, also when two lines end together
        shifts = [calc("*", up, 7), calc("*", up, -7), calc("*", calc("side", calc("*", ends[2], 2), calc("+", ends[0], ends[1])), 5)]  # fmt: skip
        for note, name, shift in zip(notes, said, shifts, strict=True):
            note |= {"text": name, "yshift": shift}
        d.layout["margin"]["r"] = 70
        rate = calc("*", calc("-", calc("/", d.now("P", year=1), d.now("P", year=0)), 1), 100)
        still_prices = calc("-", 0.05, calc("size", rate))
        tell = [
            if_positive(
                still_prices,
                "prices stand still",
                if_positive(
                    rate,
                    words("prices rise by ", tenth(rate), " percent a year"),
                    words("prices fall by ", tenth(minus(rate)), " percent a year"),
                ),
            )
        ]
        today = goes(d, "the price of one unit today", d.now("P"), d.start("P"))
        tell = [when(["M", "Y", "V"], words(today, ", and after that ", tell[0]), tell[0])]
        first = when("any", "", words("Money grows by ", d.now("money growth"), " percent a year, and output by ", d.now("output growth"), " percent. So prices ", if_positive(rate, "rise", "fall"), " by ", tenth(calc("size", rate)), " percent a year."))  # fmt: skip
        notes = [
            {
                "moved": ["money growth", "output growth"],
                "text": if_positive(
                    still_prices, "The island makes as much new money as it needs for its new goods.", ""
                ),
            },
            {"moved": ["M"], "text": when(["Y"], "", "The island makes the same goods, so only the prices change.")},
            {"moved": ["Y"], "text": when(["M"], "", "The same money now has to buy a different number of goods.")},
            {"moved": ["V"], "text": "Another V changes the prices once. It does not make them grow forever."},
        ]
        still = "Which growth of money keeps prices still? Move it until the black line is flat."
        story = d.story([], d.shift, still, notes, first, tell)
        return d.finish(
            words("Money and prices in ", d.place()),
            story,
            d.sliders(d.shift),
            [],
            "M V = P Y, so P = M V / Y",
            ratio="offer",
        )

    def _predicted(self, y, guess, first):
        if y != "π":
            return None
        prices = 100 * self["P"] / (self._before or self)["P"] * (1 + (guess or 0) / 100) ** self.years
        return self._own(self._draw_path(), first, self.years, prices, y, guess)


def money(
    money: float = 5,
    output: float = 3,
    V: float = 4,
    M: float = 342,
    Y: float = 684,
    name: str = "Islandia",
    country: str | None = None,
    other: str | None = None,
) -> Money | RealPrices:
    """Money, output, and prices: pm.money().plot()

    pm.money(money=10, output=3).predict(π=7)    what do prices do?
    pm.money(country="Bolivia").plot()           real money and real prices, year by year since 1980
    pm.money().plot("world")                     money and prices in many countries

    money: growth of the amount of money, in percent a year
    output: growth of output, in percent a year
    V: how often a coin is spent in a year
    M, Y: the amount of money and output in year 0
    country, other: two real countries, for example Bolivia and Brazil. They come without the other numbers.
    """
    if country is not None or other is not None:
        if (money, output, V, M, Y) != (5, 3, 4, 342, 684) or country is None:
            raise ValueError('Real countries come alone: pm.money(country="Bolivia", other="Brazil").')
        return real_prices(country, other)
    return fast(Money, name, {"money growth": money, "output growth": output, "V": V, "M": M, "Y": Y})


class Cycle(Model):
    """Output around its trend, and the unemployment rate."""

    keywords = ("x", "years of x", "g", "u*", "potential Y")
    arguments = {"years of x": "years", "potential Y": "start", "u*": "rest"}
    positive = ("potential Y",)
    waits = {"years of x": "x"}
    whole = ("years of x",)
    limits = {
        i: (-60, 60, "It is a distance from the trend in percent.") for i in ("x", *(f"x{t}" for t in range(1, 9)))
    }
    example = "Y = potential Y × (1 + x / 100)"
    meaning = {
        "potential Y": "potential output, the trend",
        "g": "growth of the trend, percent a year",
        "x": "output gap from year 1",
        "years of x": "years that the gap lasts",
        **{f"x{t}": f"output gap in year {t}" for t in range(1, 9)},
        "u*": "natural rate of unemployment",
        "Δpotential Y": "growth of the trend in one year",
        "Y": "output",
        "u": "unemployment rate",
    }
    rows = ["Δpotential Y = g / 100 × potential Y", "Y = potential Y × (1 + x / 100)", "u = u* − x / 2"]
    axes = (("x", "u"), ("x", "Y"))
    reach = {"x": (-8.0, 8.0), "years of x": (1.0, 8.0), "g": (-1.0, 6.0), "u*": (0.0, 12.0)}
    reach |= {f"x{t}": (-8.0, 8.0) for t in range(1, 9)}
    graphs = {"path": "_draw_path", "map": "_draw_map", "world": "_draw_world", "gaps": "_draw_gaps", "shock": "_draw_shock"}  # fmt: skip
    worlds = ("world", "gaps", "shock")
    speak = "level"
    years = 12
    when = 1

    def _plan(self) -> dict:
        last = "years of x" if "years of x" in self._numbers else 1
        return {"x": {"first": 1, "last": last, "rest": 0.0}} if "x" in self._numbers else {}

    def _draw_world(self, country: str = "Spain") -> Graph:
        """The bad years of real countries since 1971: years in which output fell."""
        return cycle_world(country)

    def _draw_gaps(self, country: str = "Spain") -> Graph:
        """The same graph, where a bad year is clearly below the trend."""
        return cycle_world(country, gaps=True)

    def _draw_shock(self, country: str = "Peru") -> Graph:
        """Growth and the output gap of many countries in one year."""
        return one_shock(country)

    def _draw_map(self) -> Graph:
        return short_run_map()

    def solve(self):
        """The gap comes in year 1, and the trend has grown by then, so the numbers are a table by year."""
        if not eq.moves(self._lines) or not self._plan():
            return super().solve()
        lasts = self._numbers.get("years of x", 1) if type(self) is Cycle else len(self._gaps())
        return self.simulate(years=int(max(lasts, 1)) + 1)

    def _gaps(self) -> list[str]:
        """The sliders for the gap."""
        return ["x", "years of x"]

    def _span(self, d: Drawing) -> object:
        """The last year on the axis: a short bad time needs a closer look than a long one."""
        return calc("+", d.now("years of x"), 4) if "years of x" in self._numbers else 6

    def _draw_path(self) -> Graph:
        """Output and its trend, beside the unemployment rate."""
        if not eq.moves(self._lines):
            raise eq.EquationError(
                "The graph over the years needs a line such as  Δpotential Y = g / 100 × potential Y"
            )
        d = Drawing(self, plan=self._plan())
        d.shift = [i for i in (*self._gaps(), "g", "u*", "Y") if i in self._numbers]
        n, last = self.years, self._span(d)
        trend = d.years(n, "potential Y")
        d.data.append(
            {
                "type": "bar",
                "x": list(range(n + 1)),
                "base": trend,
                "y": d.years(n, "Y − potential Y"),
                "width": 0.5,
                "marker": {"color": GAP, "opacity": 0.55},
                "customdata": d.years(n, "x"),
                "hovertemplate": "year %{x}<br>output gap: %{customdata:.3~g} percent<extra></extra>",
            }
        )
        d.time(["potential Y", "Y"], n, colors=(INK, BLUE), label="Output, Y")
        d.layout["annotations"] = []
        shown = [d.years(last, i, start=old) for i in ("Y", "potential Y") for old in ((), True)]
        first_year = d.number("potential Y")
        lowest, highest = first_year, first_year
        for one in shown:
            lowest, highest = calc("least", lowest, calc("min", one)), calc("most", highest, calc("max", one))
        low = calc("least", 0.96 * first_year, calc("*", lowest, 0.98))
        d.layout["yaxis"]["range"] = [low, level(1.2 * first_year, calc("*", highest, 1.02))]
        d.layout["xaxis"]["range"] = [0, last]
        d.note(last, d.now("potential Y", year=last), "trend", INK, xanchor="right", yanchor="top", yshift=-40, xshift=-10)  # fmt: skip
        gap = d.now("x", year=1)
        for source, color, sign in (("Y", BLUE, 1), ("potential Y", INK, -1)):  # the two numbers of year 1
            number = calc("round", d.now(source, year=1)) if first_year >= 200 else tenth(d.now(source, year=1))
            up = if_positive(calc("*", gap, sign), 1, -1)
            text = words("output ", number) if source == "Y" else if_positive(calc("size", gap), number, "")
            d.note(1, d.now(source, year=1), text, color, xanchor="center", yanchor=if_positive(up, "bottom", "top"), yshift=calc("*", up, 8))  # fmt: skip
        d.time(["u"], n, panel="2", rest=d.now("u*") if "u*" in self._numbers else None)
        for note in d.layout["annotations"]:
            if note["text"] == "rest":
                note["text"] = "natural rate"
        if "u*" in self._numbers:  # the name stands on the side without the path
            d.layout["annotations"][-1]["yanchor"] = if_positive(gap, "bottom", "top")
        d.layout["yaxis2"]["title"]["text"] = "Unemployment rate, u (percent)"
        d.layout["xaxis2"]["range"] = [0, last]
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 20}
        rate = {"now": d.now("u", year=1), "start": d.start("u", year=1)}
        grows = calc("-", d.now("Y", year=1), d.now("Y", year=0))
        clear = calc("-", minus(gap), 1.9999)
        words_of_year = if_positive(
            gap,
            "Output is above its trend, so this is a good year.",
            if_positive(
                minus(gap),
                if_positive(
                    grows,
                    if_positive(clear, "Output grows in year 1, and the year is still bad.", "Output grows in year 1, and it is only a little below its trend."),
                    if_positive(clear, "Output falls in year 1, and this is a bad year.", "Output falls in year 1, but it stays close to its trend."),
                ),
                "",
            ),
        )  # fmt: skip
        notes = [{"moved": [i for i in (*self._gaps(), "g") if i in self._numbers], "text": words_of_year}]
        first = words("In year 1, ", output(d, gap), ".")
        still = if_positive(
            calc("*", if_positive(minus(gap), 1, 0), if_positive(grows, 1, 0)),
            "Output is below its trend and still higher than in year 0. Why do more people look for a job? Move x to −4: what changes?",
            if_positive(
                gap,
                "Look at the first year after the good time. What do output and unemployment do? Then move x.",
                "Look at both graphs in the bad years. Then move x: can output grow in a year when it is below its trend?",
            ),
        )
        tell = [goes(d, "the unemployment rate in year 1", rate["now"], rate["start"], " percent")]
        first, still, notes, tell = self._told(d, first, still, notes, tell)
        return d.finish(
            words("The trend, and good and bad years in ", d.place()),
            d.story([], d.shift, still, notes, first, tell),
            d.sliders(d.shift),
            [],
            "x = 100 × (Y − potential Y) / potential Y &nbsp; and &nbsp; u = u* − x / 2",
        )

    def _told(self, d: Drawing, first, still, notes, tell):
        """Another form of the model can tell another story."""
        return first, still, notes, tell


class Slump(Cycle):
    """The same island with a gap of its own for each year: x1, x2, x3, and so on."""

    keywords = (*(f"x{t}" for t in range(1, 9)), "g", "u*", "potential Y")

    @property
    def each(self) -> list[str]:
        return [i for i in self._numbers if re.fullmatch(r"x\d", i)]

    def _gaps(self) -> list[str]:
        return self.each

    def _span(self, d: Drawing) -> int:
        return max(5, len(self.each) + 2)

    def _plan(self) -> dict:
        return {"x": {"letters": self.each, "rest": 0.0}}

    def _number(self, letter: str, value: object) -> float:
        if letter == "x" and value:
            raise ValueError("This island has one gap for each year, so write for example .change(x2=-6).")
        return Model._number(self, letter, value)

    def _told(self, d: Drawing, first, still, notes, tell):
        """What the whole slump costs, and in how many of its years output falls."""
        n = len(self.each)

        def lost(source: str, **more) -> dict:
            return minus(calc("sum", calc("least", d.years(n, source, first=1, **more), 0)))

        falls = calc("sum", calc("above", d.years(n - 1, "Y"), d.years(n, "Y", first=1)))
        bad = calc("sum", calc("above", -1.9999, d.years(n, "x", first=1)))
        years = {k: if_positive(calc("-", v, 1), " years", " year") for k, v in (("falls", falls), ("bad", bad))}
        cost = words("The bad years cost ", tenth(lost("x")), " percent of the output of one year, or ", calc("round", lost("Y − potential Y")), " units.")  # fmt: skip
        first = words("Output is clearly below its trend in ", if_positive(bad, bad, "no"), years["bad"], ", and it falls in ", if_positive(falls, falls, "no"), years["falls"], ". ", if_positive(lost("x"), cost, "Nothing is lost."))  # fmt: skip
        still = "Move the gap of each year. Can you make a slump without a gap below −3 that costs the same?"
        return (
            first,
            still,
            [],
            [goes(d, "the lost output", tenth(lost("x")), tenth(lost("x", start=True)), " percent")],
        )


def cycle(
    x: float | list[float] = -2,
    years: int = 1,
    g: float = 3,
    rest: float = 5,
    start: float = 684,
    name: str | None = None,
    country: str | None = None,
    output: object = None,
    until: int | None = None,
) -> Cycle | RealCycle:
    """Output, its trend, and unemployment: pm.cycle().plot()

    pm.cycle(x=3, years=2).plot()                  two good years
    pm.cycle(x=[-2, -4, -2]).plot()                a slump with a gap of its own for each year
    pm.cycle().plot("map")                         from the interest rate to jobs and prices
    pm.cycle(country="Spain", until=2007).plot()   the trend that an economist could see in 2007
    pm.cycle(country="Spain").plot("jobs")         the gap and unemployment in a real country
    pm.cycle().plot("world", country="Bolivia")    bad years in 127 countries
    pm.cycle().plot("shock", country="Peru")       growth and the gap of 127 countries, year by year

    x: the output gap from year 1, in percent, or a list with one gap for each year
    years: how many years the gap lasts
    g: growth of the trend, in percent a year
    rest: the unemployment rate when the gap is zero
    start: potential output in year 0
    country: a real country, for example pm.cycle(country="Japan"). You choose how much its trend may bend.
    output: your own numbers, one for each year, for example a column of a table with the years as its index
    until: the last year of the data, for a real country
    """
    if country is not None or output is not None:
        if (x, years, g, rest, start) != (-2, 1, 3, 5, 684) or (country is not None and output is not None):
            raise ValueError(
                'Real numbers come alone: pm.cycle(country="Japan") or pm.cycle(output=my_table["output"]).'
            )
        return real_cycle(country, output, name, until)
    if until is not None:
        raise ValueError('until= is the last year of real data, for example pm.cycle(country="Spain", until=2007).')
    others = {"g": g, "u*": rest, "potential Y": start}
    if isinstance(x, (list, tuple)):
        if not 1 < len(x) <= 8:
            raise ValueError("Write between two and eight gaps, one for each year, for example x=[-2, -4, -2].")
        if years != 1:
            raise ValueError("The list has one gap for each year, so leave out years.")
        gaps = {f"x{t}": v for t, v in enumerate(x, start=1)}
        return fast(Slump, name or "Islandia", {"x": 0, **gaps, **others})
    return fast(Cycle, name or "Islandia", {"x": x, "years of x": years, **others})


def short_run_map() -> Graph:
    """The map of the short run: one interest rate, and all that follows from it."""
    text = """
        i = 4                      # interest rate of the central bank
        a = 0                      # demand shock
        e = 0                      # price shock
        R = i - 2                  # real interest rate
        x = a - 2 (R - 2)          # output gap
        u = 5 - x / 2              # unemployment rate
        π = 2 + x / 2 + e          # inflation
    """
    model = Model(text, "Islandia")
    model.speak, model.reach = "level", {"i": (0.0, 8.0), "a": (-4.0, 4.0), "e": (-3.0, 3.0)}
    d = Drawing(model)
    d.shift = ["i", "a", "e"]
    places = {"i": (0.5, 1.5), "R": (1.5, 1.5), "x": (2.5, 1.5), "u": (2.5, 0.5), "π": (1.5, 0.5)}
    names = {
        "i": "Interest<br>rate, i",
        "R": "Real<br>rate, R",
        "x": "Output<br>gap, x",
        "u": "Unemployment<br>rate, u",
        "π": "Inflation,<br>π",
    }
    colors = {"i": INK, "R": INK, "x": BLUE, "u": GAP, "π": SHIFT}
    d.layout["shapes"] = []
    for i, (x, y) in places.items():
        moved = calc("size", calc("-", d.now(i), d.start(i)))
        d.layout["shapes"].append(
            {"type": "rect", "xref": "x", "yref": "y", "x0": x - 0.42, "x1": x + 0.42, "y0": y - 0.3, "y1": y + 0.3}
            | {"line": {"color": if_positive(moved, colors[i], GRAY), "width": if_positive(moved, 3, 1.4)}}
            | {"fillcolor": "white", "layer": "below"}
        )
        d.note(x, y + 0.13, names[i], INK, xanchor="center", bgcolor=CLEAR, font={"color": INK, "size": 12})
        number = words("<b>", d.now(i), "</b>", if_positive(moved, words("<br>was ", d.start(i)), ""))
        d.note(x, y - 0.13, number, colors[i], xanchor="center", bgcolor=CLEAR, font={"color": colors[i], "size": 17})

    def arrow(tail: tuple, head: tuple, color=INK) -> None:
        d.note(*head, "", ax=tail[0], ay=tail[1], axref="x", ayref="y", showarrow=True, arrowhead=2, arrowwidth=2, arrowcolor=color)  # fmt: skip

    for tail, head in (((0.92, 1.5), (1.08, 1.5)), ((1.92, 1.5), (2.08, 1.5)), ((2.5, 1.2), (2.5, 0.8)), ((2.2, 1.2), (1.8, 0.8))):  # fmt: skip
        arrow(tail, head)
    arrow((1.08, 0.5), (0.5, 1.2), GRAY)
    d.note(0.42, 0.72, "the bank<br>answers", GRAY, xanchor="center", bgcolor=CLEAR)
    for letter, (x, y), (tx, ty), word in (
        ("a", (2.5, 1.8), (2.5, 2.1), "demand shock, a"),
        ("e", (1.5, 0.2), (1.5, -0.1), "price shock, e"),
    ):
        on = calc("size", d.now(letter))
        arrow((tx, ty), (x, y), if_positive(on, ALONG, "#d0d0d0"))
        d.note(tx, ty, word, if_positive(on, ALONG, GRAY), xanchor="center", yanchor="bottom" if ty > 1 else "top")
    d.layout["xaxis"] = {"visible": False, "range": [0.05, 2.95], "fixedrange": True, "title": {"text": ""}}
    d.layout["yaxis"] = {"visible": False, "range": [-0.32, 2.32], "fixedrange": True, "title": {"text": ""}}
    d.layout["margin"] = {"l": 4, "r": 4, "t": 4, "b": 4}
    d.data.append(
        {"type": "scatter", "x": [0.5], "y": [1.5], "mode": "markers", "marker": {"opacity": 0}, "hoverinfo": "skip"}
    )
    x, prices = d.now("x"), d.now("π")
    year = if_positive(calc("-", minus(x), 1.9999), "This is a bad year.", if_positive(x, "Firms get more orders than people can finish at the usual speed.", ""))  # fmt: skip
    bank = if_positive(
        calc("-", calc("size", calc("-", prices, 2)), 0.001),
        if_positive(calc("-", prices, 2), "Inflation is above 2 percent, so the bank may raise i.", "Inflation is below 2 percent, so the bank can lower i."),
        "",
    )  # fmt: skip
    still = "People expect inflation of 2 percent. The bank is afraid of higher prices: move i to 5. Which numbers change, and in which order?"  # fmt: skip
    notes = [{"moved": ["i", "a", "e"], "text": year}, {"moved": ["i", "a", "e"], "text": bank}]
    return d.finish(
        "A map of the short run",
        d.story([d.outcome("x"), d.outcome("u"), d.outcome("π")], d.shift, still, notes),
        d.sliders(d.shift),
        [],
        "R = i − 2, &nbsp; x = a − 2 (R − 2), &nbsp; u = 5 − x / 2, &nbsp; π = 2 + x / 2 + e",
        height=400,
    )


class Economy(Model):
    """The long run and the short run in one model: saving moves the trend, and shocks move output around it."""

    keywords = ("e", "a", "years of a", "s", "A", "m", "target", "d", "k", "b", "v", "past π")
    arguments = {"past π": "start", "years of a": "years"}
    parts = ("s", "d")
    positive = ("A", "k")
    waits = {"years of a": "a"}
    whole = ("years of a",)
    example = "y = potential y × (1 + x / 100)"
    columns = ("potential y", "x")
    meaning = {
        "e": "price shock in year 1",
        "a": "demand shock from year 1",
        "years of a": "years that the demand shock lasts",
        "s": "saving rate",
        "A": "productivity",
        "d": "share of tools that wear out",
        "k": "tools per person",
        "m": "how strongly the central bank answers",
        "v": "how strongly inflation answers to the gap",
        "b": "interest sensitivity",
        "target": "inflation target",
        "past π": "inflation of last year",
        "potential y": "potential income per person",
        "x": "output gap",
        "π": "inflation",
        "y": "income per person",
        "Δk": "new tools minus worn tools, per year",
    }
    rows = [
        "potential y = A k^(1/3)",
        "x = a − b m (π − target)",
        "π = past π + v x + e",
        "y = potential y × (1 + x / 100)",
        "Δk = s y − d k",
    ]
    axes = (("s", "y"), ("e", "π"))
    reach = {"s": (0.02, 0.6), "A": (1.0, 4.0), "e": (-4.0, 4.0), "a": (-4.0, 4.0), "years of a": (1.0, 8.0)} | {
        "m": (0.0, 2.5),
        "target": (0.0, 6.0),
    }
    graphs = {"path": "_draw_path", "game": "_draw_game"}
    speak = "level"
    years = 40
    when = "rest"
    surprises: int | None = None  # the number of a game: 20 years with shocks that nobody expects

    def _plan(self) -> dict:
        last = "years of a" if "years of a" in self._numbers else 1
        old = "past π" if "past π" in self._numbers else (self._before or self)._numbers.get("target", 0.0)
        plan = {
            "target": {"first": 1, "last": ALWAYS, "rest": old},
            "a": {"first": 1, "last": last, "rest": 0.0},
            "e": {"first": 1, "last": 1, "rest": 0.0},
        }
        if self.surprises is not None:
            plan |= shock_plan(self.surprises)
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _predicted(self, y, guess, first):
        return (
            self._own(self._draw_path(), first, None, None, y, None) if y in ("y", "π", "x") and guess is None else None
        )

    def _draw_game(self) -> Graph:
        """You are the central bank: a surprise can come in each year, and then you decide."""
        return draw_game(*game(self, 1 if self.surprises is None else self.surprises))

    def python(self, *args, **more):
        if self.surprises is not None:
            raise ValueError("python() shows the model without surprises, so write pm.economy().python().")
        return super().python(*args, **more)

    def simulate(self, years: int | None = None, **values) -> Result:
        """Many values of one letter, or many years, as in the other models.

        islandia.simulate(years=20, R=[2, 2, 3])    the game: your interest rate in each year
        """
        if "R" in values and "R" not in self._numbers:
            if len(values) > 1:
                raise ValueError("The game brings its own surprises, so write only R, for example R=[2, 2, 3].")
            number = 1 if self.surprises is None else self.surprises
            return play(self, number, TURNS if years is None else years, values["R"])
        return super().simulate(years, **values)

    def _draw_path(self) -> Graph:
        """Income and its trend, beside inflation and the output gap."""
        d = Drawing(self, plan=self._plan())
        game = self.surprises is not None
        letters = ("m", "target", "s", "A") if game else ("e", "a", "years of a", "s", "A", "m", "target")
        d.shift = [i for i in letters if i in self._numbers]
        n = self.years
        d.time(["potential y", "y"], n, colors=(INK, BLUE), label="Income per person, y")
        d.layout["annotations"] = []
        paths = [d.years(n, i, start=old) for i in ("y", "potential y") for old in (True, ())]
        at = d.value_of(d.start("potential y", year=0))
        low, high = paths[0], paths[0]
        lows, highs = [calc("min", p) for p in paths], [calc("max", p) for p in paths]
        low, high = lows[0], highs[0]
        for one, two in zip(lows[1:], highs[1:], strict=True):
            low, high = calc("least", low, one), calc("most", high, two)
        d.layout["yaxis"]["range"] = [
            calc("least", 0.93 * at, calc("*", low, 0.98)),
            level(1.06 * at, calc("*", high, 1.02)),
        ]
        end, trend = calc("last", d.years(n, "y")), calc("last", d.years(n, "potential y"))
        d.note(n, trend, "income and its trend", BLUE, xanchor="right", yanchor="bottom", yshift=8, xshift=-4)
        d.time(["π", "x"], n, panel="2", colors=(INK, GAP), label="Inflation π and gap x (percent)")
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 28}
        old_end = calc("last", d.years(n, "y", start=True))
        gaps = d.years(n, "x")
        rest = calc("-", 0.05, calc("size", calc("*", calc("-", calc("/", end, old_end), 1), 100)))
        notes = [
            {"moved": ["e", "a", "years of a", "target"], "text": total(d, gaps, n)},
            {
                "moved": ["e", "a", "target"],
                "text": if_positive(rest, "The shock passes, and the trend stays.", ""),
            },
            {"moved": ["s", "A"], "text": if_positive(rest, "", "This change stays, because it moves the trend.")},
        ]
        still = "Fuel becomes expensive: move e to 3. Go back to the start, and move s to 0.3. Which change passes, and which one stays?"
        tell = [compared(f"income after {n} years", end, old_end)]
        if game:
            still = "Twenty years with surprises. Can a central bank keep inflation at its target and the output gap at zero, both at the same time? Move m."  # fmt: skip

            def far(source: str, **more) -> dict:
                return tenth(calc("/", calc("sum", calc("size", d.years(n, source, first=1, **more))), n))

            tell = [
                goes(d, f"the usual distance of {what}", far(source), far(source, start=True), " points")
                for what, source in (("inflation from its target", "π - target"), ("output from its trend", "x"))
            ]
            notes = [{"moved": ["m"], "text": "A strong answer to a price shock helps inflation and hurts output. After a demand shock, it helps both."}]  # fmt: skip
        story = d.story([], d.shift, still, notes, tell=tell)
        return d.finish(
            words("The whole economy of ", d.place()),
            story,
            d.sliders(d.shift),
            [],
            "potential y = A k^(1/3) &nbsp; and &nbsp; y = potential y × (1 + x / 100)",
        )


def economy(
    e: float = 0,
    a: float = 0,
    years: int = 1,
    s: float = 0.2,
    A: float = 2,
    m: float = 0.5,
    target: float = 2,
    d: float = 0.1,
    k: float = 8,
    b: float = 2,
    v: float = 0.5,
    start: float = 2,
    name: str = "Islandia",
    surprises: int | None = None,
) -> Economy:
    """The whole economy: pm.saving and pm.shocks together.

    pm.economy().plot()
    pm.economy(e=3).plot()                a price shock
    pm.economy().change(s=0.3).plot()     people save more
    pm.economy(surprises=7).plot("game")  you are the central bank for 20 years, and nobody knows what comes

    e, a, years: a price shock, a demand shock, and how long the demand shock lasts
    s, A, d, k: saving rate, productivity, share of tools that wear out, and tools per person
    m, target: how strongly the central bank answers, and its inflation target
    b, v: how strongly spending and inflation answer
    start: inflation in year 0
    surprises: any whole number. The same number always brings the same 20 years, so a class can play one game.
    """
    from pymacro101.models.shortrun import _calm

    if surprises is not None and (e, a, years) != (0, 0, 1):
        raise ValueError("The surprises bring their own shocks, so leave out e, a, and years.")

    numbers = {"e": 0, "a": 0, "years of a": years, "s": s, "A": A, "m": m, "target": target}
    numbers |= {"d": d, "k": k, "b": b, "v": v, "past π": start}
    return with_surprises(_calm(fast(Economy, name, numbers), e=e, a=a), surprises)


def with_surprises(made: Economy, number: int | None) -> Economy:
    if number is not None:
        shock_plan(number)  # it checks the number
        made.surprises, made.years = number, TURNS
    return made
