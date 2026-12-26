"""Models of good and bad years: spending, policy, inflation, and shocks. All rates are in percent: 2 is 2 percent."""

from __future__ import annotations

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing, diamond
from pymacro101._equations import ALWAYS
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import output, total
from pymacro101.models._make import fast
from pymacro101.models.buyers import (
    HALF,
    Buyers,
    Rounds,
    Years,
    buyers,
    parts_graph,
    projects_graph,
    saving_graph,
    years_of,
)
from pymacro101.models.countries import (
    RealBasket,
    RealSpending,
    rates_countries,
    real_basket,
    real_spending,
    spending_world,
)

X = "Output gap, x (percent)"
STAR = "#0f8a6d"
TURNS = "The curve turns: with a large b, people answer more to the interest rate."


class Spending(Model):
    """How the real interest rate moves spending. Both a and b already hold all rounds of spending."""

    keywords = ("a", "b", "R", "r")
    example = "x = a − b (R − r)"
    positive = ()
    meaning = {
        "a": "demand shock",
        "b": "interest sensitivity",
        "R": "real interest rate",
        "r": "normal real interest rate",
        "x": "output gap",
    }
    rows = ["x = a − b (R − r)"]
    axes = (("R", "x"),)
    reach = {"a": (-6.0, 6.0), "b": (0.0, 5.0), "R": (-2.0, 8.0), "r": (0.0, 5.0)}
    graphs = {
        "curve": "_draw_curve",
        "projects": "_draw_projects",
        "rounds": "_draw_rounds",
        "parts": "_draw_parts",
        "saving": "_draw_saving",
        "years": "_draw_years",
        "world": "_draw_world",
        "rates": "_draw_rates",
    }
    worlds = ("world", "rates")
    speak = "level"

    def _draw_curve(self) -> Graph:
        """The real interest rate on the vertical axis, and the output gap on the horizontal one."""
        d = Drawing(self)
        return self._hide(d, spending_curve(d, "R").finish_curve())

    @staticmethod
    def _hide(d: Drawing, graph: Graph) -> Graph:
        # the normal rate gets a slider only when somebody chose another one
        if d.now_numbers.get("r") == 2:
            graph._picture.sliders = [s for s in graph._picture.sliders if s["letter"] != "r"]
        return graph

    def _predicted(self, y, guess, first):
        return _own_graph(self, self._draw_curve(), y, guess, first)

    def _buyers(self) -> Buyers:
        """The same year, divided into the people who decide. The shock comes from families."""

        def numbers(m: Model) -> dict[str, float]:
            if not {"a", "b", "R", "r"} <= set(m._numbers) or "share" in m._numbers:
                raise ValueError("This graph needs the numbers a, b, R, and r, as in  x = a − b (R − r).")
            half = {"families": m["a"] * (1 - HALF), "firms": 0.0, "share": HALF, "each": m["b"] * (1 - HALF)}
            return {"R": m["R"], "r": m["r"]} | half

        now = numbers(self)
        calm = now | {"R": now["r"], "families": 0.0}  # the change is always the distance from a calm year
        return buyers(self.place, now, numbers(self._before) if self._before is not None else calm)

    def _draw_projects(self) -> Graph:
        """The projects of firms in a row, and the price of a loan."""
        return projects_graph(self._buyers())

    def _draw_rounds(self) -> Graph:
        """The first change of spending, and the smaller rounds after it."""
        m = self._buyers()
        first = m["I"] - 20 + m["families"]
        return rounds_of(self.place, first or -1, HALF).plot()  # without a first change there is nothing to see

    def _draw_parts(self) -> Graph:
        """Families, firms, the government, and other countries: who changes what they buy?"""
        return parts_graph(self._buyers())

    def _draw_saving(self) -> Graph:
        """New tools that firms want, and what saving leaves for them."""
        return saving_graph(self._buyers())

    def _draw_years(self) -> Graph:
        """Three years in which the interest rate works and the data hide it."""
        return years_of(self.place, [2, 3, 1], [0, 0, -4], 2, 2).plot()

    def _draw_world(self, country: str = "Spain") -> Graph:
        """The change of consumption and of investment in many countries, year by year."""
        return spending_world(country)

    def _draw_rates(self, country: str = "Kenya") -> Graph:
        """Real interest rates and investment in real countries."""
        return rates_countries(country)


class spending_curve:
    """The parts that the graphs of spending and of policy share."""

    def __init__(self, d: Drawing, rate: str, low: float = -2.0, high: float = 8.0):
        self.d, self.rate = d, rate
        letters = d.needs("x")
        inputs = d.needs(rate)
        d.shift = [i for i in letters if i not in inputs] + ["equation"]
        self.along, self.letters = inputs, [i for i in d.now_numbers if i in letters]
        # x for every real rate: the equation of x, with the rate as a free letter
        self.x = next(x for x in d.lines if x.name == "x")
        self.low = calc("least", low, calc("-", d.now(rate), 0.5))
        self.high = calc("most", high, calc("+", d.now(rate), 0.5))

    def gap(self, rate: object, **more) -> dict:
        return {"$": "value", "of": eq.plain(self.x.right), "at": {self.rate + "": rate}, **more}

    def draw(self) -> None:
        d, r = self.d, self.rate
        tree = eq.plain(self.x.right)

        def line(**more):
            return {"$": "sweep", "x": r, "from": self.low, "to": self.high, "n": 60, "even": True, "of": tree, **more}

        def rates():
            return {"$": "sweep", "x": r, "from": self.low, "to": self.high, "n": 60, "even": True, "of": r}

        hover = "x = %{x:.3~g}<br>real rate = %{y:.3~g}"
        d.line(
            line(start=True), rates(), GRAY, f"<b>start</b><br>{hover}", dash="dash", visible=when(d.shift, True, False)
        )
        d.line(line(), rates(), BLUE, hover)
        old_rate, new_rate = d.start(r), d.now(r)
        bridge = self.gap(new_rate, start=d.shift)
        d.arrow([d.start("x"), bridge], [old_rate, new_rate], ALONG, 1, visible=when(self.along, True, False))
        d.arrow([bridge, d.now("x")], [new_rate, new_rate], SHIFT, 1, visible=when(d.shift, True, False))
        d.dot(
            d.start("x"),
            old_rate,
            color=QUIET,
            hollow=True,
            hover=words("<b>start</b><br>x = ", d.start("x"), "<br>real rate = ", old_rate),
        )
        d.note(
            self.gap(self.low),
            self.low,
            when(d.shift, "now", "spending"),
            BLUE,
            xanchor="right",
            yanchor="middle",
            xshift=-44,
        )
        d.note(
            self.gap(self.high, start=True),
            self.high,
            when(d.shift, "start", ""),
            QUIET,
            xanchor="left",
            yanchor="top",
            xshift=14,
        )
        reach = calc(
            "most",
            calc("size", calc("most", self.gap(self.low), calc("*", self.gap(self.high), -1))),
            calc("size", d.now("x")),
        )
        size = level(
            1.05
            * max(
                4.0, abs(d.value_of(self.gap(self.low, start=True))), abs(d.value_of(self.gap(self.high, start=True)))
            ),
            calc("*", reach, 0.7),
        )
        d.layout["xaxis"] = axis(X, range=[calc("*", size, -1), size], zerolinewidth=1.6)
        d.layout["yaxis"] = axis(
            f"Real interest rate, {r} (percent)", range=[calc("-", self.low, 0.4), calc("+", self.high, 0.4)]
        )
        d.layout["margin"] = d.layout["margin"] | {"r": 24}

    def dot_now(self) -> None:
        d = self.d
        d.dot(
            d.now("x"),
            d.now(self.rate),
            words("x = ", d.now("x")),
            if_positive(
                calc("-", d.now("x"), self.gap(d.now(self.rate), start=d.shift)), "bottom right", "bottom left"
            ),
            hover=words("x = ", d.now("x"), "<br>real rate = ", d.now(self.rate)),
        )

    def notes(self) -> list[dict]:
        d = self.d
        return [
            {
                "moved": self.along,
                "text": when(
                    d.shift,
                    "The point moves along the curve, and the whole curve moves too.",
                    "The point moves along the curve.",
                ),
            },
            {"moved": [i for i in d.shift if i != "b"], "text": when(self.along, "", "The whole curve moves.")},
            {"moved": ["b"], "text": TURNS},
        ]

    def finish_curve(self) -> Graph:
        d = self.d
        self.draw()
        self.dot_now()
        still = "Move the real interest rate R, and then the demand shock a. Which one moves the whole curve?"
        story = d.story([], self.letters, still, self.notes(), tell=[output(d, d.now("x"))])
        rule = eq.write(self.x, "html")
        return d.finish(
            words("Interest rates and spending in ", d.place()),
            story,
            d.sliders(self.letters, tuple(self.along)),
            d.equation("x"),
            rule,
        )


def _own_graph(m: Model, graph: Graph, y: str, guess: float | None, first: object) -> Graph | None:
    """A prediction of the output gap stands in the main graph of the model, at the real interest rate of now."""
    if y != "x":
        return None
    graph._picture.story |= {"first": first, "still": "", "tell": [], "notes": []}
    if guess is not None:
        graph._picture.data.append(diamond(guess, Drawing(m).now("R"), y, guess))
    return graph


def rounds_of(name: str, first: float, share: float) -> Rounds:
    return fast(Rounds, name, {"first": first, "share": share})


def spending(
    R: float | list[float] = 2,
    a: float | list[float] = 0,
    b: float = 2,
    r: float = 2,
    share: float | None = None,
    name: str | None = None,
    first: float | None = None,
    country: str | None = None,
) -> Spending | Rounds | Years | RealSpending:
    """The curve of spending: a higher real interest rate means less spending.

    pm.spending().plot()
    pm.spending().plot("projects")                 which projects are worth a loan?
    pm.spending(first=-1, share=0.5).plot()        a first change of spending, and the rounds after it
    pm.spending(R=3).plot("parts")                 who buys less: families or firms?
    pm.spending().plot("saving")                   saving and new tools
    pm.spending(R=[2, 3, 1], a=[0, 0, -4]).plot()  several years, and what their data hide
    pm.spending(country="Spain").plot()            investment and consumption in a real country
    pm.spending().plot("world", country="Spain")   the same in 80 countries
    pm.spending().plot("rates", country="Kenya")   interest rates and investment in 11 countries

    R: the real interest rate, in percent
    a: a shock to demand, in percent of potential output, with all rounds of spending
    b: how strongly spending answers to the interest rate, with all rounds of spending
    r: the normal real interest rate
    first: a first change of spending, before the rounds
    share: the part of a change in income that people pass on. The multiplier is 1 / (1 − share).
    country: a real country
    """
    calm = (R, a, b, r) == (2, 0, 2, 2)
    if country is not None:
        if not calm or share is not None or first is not None:
            raise ValueError('A real country has its own numbers, so write only pm.spending(country="Spain").')
        return real_spending(country, name)
    name = name or "Islandia"
    if share is not None or first is not None:
        if not calm:
            raise ValueError(
                "The numbers a and b already count all rounds of spending. "
                "With share, write the first change alone, for example pm.spending(first=-1, share=0.5)."
            )
        return rounds_of(name, -1 if first is None else first, HALF if share is None else share)
    if isinstance(R, (list, tuple)) or isinstance(a, (list, tuple)):
        n = max(len(i) for i in (R, a) if isinstance(i, (list, tuple)))
        rates, shocks = (list(i) if isinstance(i, (list, tuple)) else [i] * n for i in (R, a))
        if len(rates) != len(shocks) or not 2 <= n <= 6:
            raise ValueError("Write one R and one a for each year, for 2 to 6 years: R=[2, 3, 1], a=[0, 0, -4].")
        rates, shocks = ([Model._number(_Plain, i, v) for v in k] for i, k in (("R", rates), ("a", shocks)))
        return years_of(name, rates, shocks, Model._number(_Plain, "b", b), Model._number(_Plain, "r", r))
    return _calm(fast(Spending, name, {"a": 0, "b": b, "R": R, "r": r}), a=a)


class _Plain:
    """The words for a wrong number in a list."""

    meaning = Spending.meaning
    parts, limits, switches, only_positive = (), {}, {}, False


class Policy(Model):
    """The central bank sets the nominal rate, and spending answers to the real rate."""

    keywords = ("i", "π", "a", "b", "r", "premium")
    limits = {
        "i": (
            0,
            None,
            "People would keep cash, and nobody would lend. A few central banks went a little below zero, but this model stops at zero.",
        )
    }
    arguments = {"π": "inflation"}
    example = "R = i − π"
    positive = ()
    meaning = {
        "i": "interest rate of the central bank",
        "π": "inflation",
        "a": "demand shock",
        "b": "interest sensitivity",
        "r": "normal real interest rate",
        "premium": "extra interest that worried banks ask",
        "R": "real interest rate",
        "x": "output gap",
    }
    rows = ["R = i − π", "x = a − b (R − r)"]
    more_rows = ["R = i − π", "x = a − b (R + premium − r)"]
    axes = (("i", "x"),)
    reach = {
        "i": (0.0, 10.0),
        "π": (-2.0, 8.0),
        "a": (-10.0, 10.0),
        "b": (0.0, 5.0),
        "r": (0.0, 5.0),
        "premium": (0.0, 6.0),
    }
    graphs = {"curves": "_draw_curves"}
    speak = "level"

    def _draw_curves(self) -> Graph:
        """The curve of spending and the line of the central bank."""
        d = Drawing(self)
        both = spending_curve(d, "R")
        both.draw()
        ends = [-60, 60]
        d.line(ends, [d.start("R")] * 2, GRAY, dash="dash", width=2, visible=when(both.along, True, False))
        d.line(ends, [d.now("R")] * 2, INK, words("the central bank: R = i − π = ", d.now("R")), width=2.2)
        d.note(
            calc("*", d.layout["xaxis"]["range"][1], 0.98),
            d.now("R"),
            "central bank",
            INK,
            xanchor="right",
            yanchor="bottom",
        )
        both.dot_now()
        closed = calc("-", 0.05, calc("size", d.now("x")))
        others = [i for i in both.letters if i not in ("i", "b")]
        d.dot(
            0,
            d.now("R"),
            "",
            color=STAR,
            symbol="star",
            hover="the gap is closed",
            visible=if_positive(closed, when(["i"], when(others, True, False), False), False),
        )
        stuck = calc("-", 0.0001, d.now("i"))  # positive when the rate is zero
        low = calc("-", calc("*", d.now("x"), -1), 0.05)
        notes = [
            {
                "moved": both.letters,
                "text": if_positive(
                    closed,
                    when(["i"], when(others, "You closed the gap.", ""), ""),
                    if_positive(
                        stuck,
                        if_positive(low, "The interest rate is zero, so the central bank cannot help more.", ""),
                        "",
                    ),
                ),
            },
            {"moved": ["b"], "text": TURNS},
        ]
        letters = [i for i in both.letters if i != "r"]
        tell = [words("the real interest rate is ", d.now("R"), " percent"), output(d, d.now("x"))]
        still = "People lose confidence: move a to −2. Then find the interest rate i that brings output back to normal."
        story = d.story([], both.letters, still, notes, tell=tell)
        rule = " &nbsp; and &nbsp; ".join(_plain_line(self, i) for i in ("R", "x"))
        return d.finish(
            words("The central bank and spending in ", d.place()),
            story,
            d.sliders(letters, tuple(both.along)),
            [*d.equation("R"), *d.equation("x")],
            rule,
        )

    def _predicted(self, y, guess, first):
        return _own_graph(self, self._draw_curves(), y, guess, first)


def policy(
    i: float = 4,
    inflation: float = 2,
    a: float = 0,
    b: float = 2,
    r: float = 2,
    premium: float | None = None,
    name: str = "Islandia",
) -> Policy:
    """The central bank and spending in one graph: pm.policy().plot()

    i: the interest rate of the central bank, in percent. It cannot go below zero.
    inflation: in percent
    a: a shock to demand
    b: how strongly spending answers to the real interest rate
    r: the normal real interest rate
    premium: in a financial crisis, the extra interest that worried banks ask from firms and families
    """
    numbers = {"i": i, "π": inflation, "a": 0, "b": b, "r": r}
    if premium is None:
        return _calm(fast(Policy, name, numbers), a=a)
    return _calm(fast(Policy, name, numbers | {"premium": 0}, Policy.more_rows), a=a, premium=premium)


class Inflation(Model):
    """Inflation follows the past, the output gap, and shocks to prices."""

    keywords = ("v", "x", "years of x", "e", "past π")
    arguments = {"past π": "start", "years of x": "years"}
    example = "π = past π + v x + e"
    positive = ()
    waits = {"years of x": "x"}
    whole = ("years of x",)
    meaning = {
        "past π": "inflation of last year",
        "v": "how strongly inflation answers to the gap",
        "x": "output gap",
        "years of x": "years that the gap lasts",
        "e": "price shock in year 1",
        "π": "inflation",
    }
    rows = ["π = past π + v x + e"]
    axes = (("x", "π"),)
    reach = {"v": (0.0, 1.5), "x": (-8.0, 8.0), "years of x": (1.0, 8.0), "e": (-4.0, 4.0), "past π": (0.0, 10.0)}
    graphs = {"path": "_draw_path", "curve": "_draw_curve"}
    speak = "level"
    years = 9
    when = 9

    def _plan(self) -> dict:
        last = "years of x" if "years of x" in self._numbers else 1
        plan = {"x": {"first": 1, "last": last, "rest": 0.0}, "e": {"first": 1, "last": 1, "rest": 0.0}}
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _draw_curve(self) -> Graph:
        """Inflation against the output gap in one year."""
        graph = Drawing(self).curve("x", "π")
        graph._picture.sliders = [s for s in graph._picture.sliders if s["letter"] != "years of x"]
        return graph

    def _draw_path(self) -> Graph:
        """Inflation year by year, and the gap in each year."""
        d = Drawing(self, plan=self._plan())
        d.shift = [i for i in self.inputs if i in self.keywords]
        d.time(["π"], self.years, label="Inflation, π (percent)")
        gaps = d.years(self.years, "x")
        d.data.append(
            {
                "type": "bar",
                "x": list(range(self.years + 1)),
                "y": gaps,
                "xaxis": "x2",
                "yaxis": "y2",
                "marker": {"color": GAP},
                "hovertemplate": "year %{x}<br>gap: %{y:.3~g}<extra></extra>",
            }
        )
        size = level(4, calc("size", d.now("x")))
        d.layout["xaxis2"] = axis("Year", range=[-0.6, self.years + 0.6], anchor="y2")
        d.layout["yaxis2"] = axis(X, range=[calc("*", size, -1.1), calc("*", size, 1.1)], anchor="x2")
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        d.layout["annotations"] = []
        calm = calc("-", 0.0005, calc("+", calc("size", d.now("x")), calc("size", d.now("e"))))
        notes = [
            {"moved": ["x", "years of x"], "text": total(d, gaps, self.years)},
            {
                "moved": ["v", "years of x"],
                "text": if_positive(calm, "Without a shock e or a gap x, nothing changes.", ""),
            },
        ]
        tell = [words("inflation ends at ", calc("last", d.years(self.years, "π")), " percent")]
        still = "Fuel becomes expensive: move e to 2. Does inflation come back by itself? Then find an output gap x that brings it back."
        story = d.story([], d.shift, still, notes, tell=tell)
        return d.finish(
            words("Inflation in ", d.place(), ", year by year"),
            story,
            d.sliders(d.shift),
            [_plain_line(self, "π")],
            _plain_line(self, "π"),
        )


def inflation(
    x: float = 0,
    e: float = 0,
    v: float = 0.5,
    start: float = 2,
    years: int = 1,
    name: str = "Islandia",
    country: str | None = None,
    other: str | None = None,
    since: int | None = None,
) -> Inflation | RealBasket:
    """Inflation year by year: pm.inflation().plot()

    pm.inflation(e=2).plot()                       a price shock in year 1
    pm.inflation(start=6, x=-2, years=4).plot()    four weak years bring inflation down
    pm.inflation(country="Egypt", other="Japan").plot()    what the same goods cost since 1999

    x: the output gap, in percent
    e: a shock to prices in year 1
    v: how strongly inflation answers to the gap
    start: inflation in year 0
    years: how many years the gap lasts
    country, other: real countries. You look for the steady inflation that brings the first price to the last one.
    since: the first year of the graph with real countries, 1999 if you write none
    """
    if country is not None or other is not None or since is not None:
        if (x, e, v, start, years) != (0, 0, 0.5, 2, 1) or country is None:
            raise ValueError('Real countries come alone: pm.inflation(country="Egypt", other="Japan").')
        return real_basket(country, other, since)
    return _calm(fast(Inflation, name, {"past π": start, "v": v, "x": 0, "years of x": years, "e": 0}), x=x, e=e)


class Shocks(Model):
    """Demand and supply together: the central bank answers to inflation, and the economy finds its way back."""

    keywords = ("e", "a", "years of a", "m", "v", "target", "b", "past π")
    arguments = {"past π": "start", "years of a": "years"}
    example = "x = a − b m (π − target)"
    positive = ()
    waits = {"years of a": "a"}
    whole = ("years of a",)
    meaning = {
        "e": "price shock in year 1",
        "a": "demand shock from year 1",
        "years of a": "years that the demand shock lasts",
        "m": "how strongly the central bank answers",
        "v": "how strongly inflation answers to the gap",
        "target": "inflation target",
        "b": "interest sensitivity",
        "past π": "inflation of last year",
        "x": "output gap",
        "π": "inflation",
    }
    rows = ["x = a − b m (π − target)", "π = past π + v x + e"]
    axes = (("e", "π"), ("a", "x"))
    reach = {
        "e": (-4.0, 4.0),
        "a": (-4.0, 4.0),
        "years of a": (1.0, 8.0),
        "m": (0.0, 2.5),
        "v": (0.0, 1.5),
        "target": (0.0, 6.0),
        "b": (0.0, 4.0),
        "past π": (0.0, 8.0),
    }
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path"}
    speak = "level"
    years = 20
    when = 1

    def _plan(self) -> dict:
        last = "years of a" if "years of a" in self._numbers else 1
        old = (self._before or self)._numbers.get("target", 0.0)  # year 0 is the calm year before anything changes
        plan = {
            "target": {"first": 1, "last": ALWAYS, "rest": old},
            "a": {"first": 1, "last": last, "rest": 0.0},
            "e": {"first": 1, "last": 1, "rest": 0.0},
        }
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _drawn(self, year: int | None = None) -> tuple[Drawing, list[str]]:
        d = Drawing(self, plan=self._plan(), year=year)
        letters = [i for i in self.keywords if i in self._numbers and i not in ("b", "past π")]
        d.shift = letters
        return d, letters

    def _story(self, d: Drawing, letters: list[str], year: object, name: tuple) -> dict:
        first = words(
            *name, "inflation is ", d.now("π", year=year), " percent, and ", output(d, d.now("x", year=year)), "."
        )
        calm = calc("-", 0.0005, calc("+", calc("size", d.now("e")), calc("size", d.now("a"))))
        calm = if_positive(calm, when(["target"], 0, 1), 0)
        notes = [
            {"moved": letters, "text": total(d, d.years(self.years, "x"), self.years)},
            {"moved": letters, "text": if_positive(calm, "Without a shock, nothing changes. Move e first.", "")},
        ]
        still = "Fuel becomes expensive: move e to 3. How does the island come back to normal?"
        return d.story([], letters, still, notes, first)

    def _draw_diagram(self) -> Graph:
        """Demand and supply in one year, beside the paths of inflation and of the gap."""
        d, letters = self._drawn(year=1)
        at = {"year": CLOCK}
        size = level(4, calc("*", calc("most", calc("max", calc("size", d.years(self.years, "x"))), 0), 1.25))
        far, near = size, calc("*", size, -1)
        tops = [calc("max", d.years(self.years, "π")), calc("min", d.years(self.years, "π"))]
        high = calc("+", d.start("target"), level(4, calc("*", calc("-", tops[0], d.start("target")), 1.3)))
        low = calc("-", d.start("target"), level(4, calc("*", calc("-", d.start("target"), tops[1]), 1.3)))
        heights = {"$": "sweep", "x": "height", "from": low, "to": high, "n": 20, "even": True, "of": "height"}
        widths = {"$": "sweep", "x": "width", "from": near, "to": far, "n": 20, "even": True, "of": "width"}
        demand, supply = self._right("x", "π", "height"), self._right("π", "x", "width")

        def demand_line(**more):
            return {**heights, "of": d.tree(demand, ("height",)), **more}

        def supply_line(**more):
            return {**widths, "of": d.tree(supply, ("width",)), **more}

        d.line(demand_line(start=True, year=0), heights, GRAY, dash="dash", width=2)
        d.line(widths, supply_line(start=True, year=0), GRAY, dash="dash", width=2)
        d.line(demand_line(**at), heights, BLUE, "demand<br>x = %{x:.3~g}<br>π = %{y:.3~g}")
        d.line(widths, supply_line(**at), INK, "supply<br>x = %{x:.3~g}<br>π = %{y:.3~g}")
        d.note(
            d.now(demand, at={"height": high}, **at),
            high,
            "demand",
            BLUE,
            xanchor="left",
            yanchor="top",
            xshift=8,
            yshift=-1,
        )
        d.note(
            far,
            calc("least", high, d.now(supply, at={"width": far}, **at)),
            "supply",
            INK,
            xanchor="right",
            yanchor="bottom",
            yshift=4,
        )
        d.dot(d.start("x", year=0), d.start("π", year=0), color=QUIET, hollow=True, hover="<b>start</b>")
        d.dot(
            d.now("x", **at),
            d.now("π", **at),
            words("year ", CLOCK),
            "bottom center",
            hover=words("year ", CLOCK, "<br>x = ", d.now("x", **at), "<br>π = ", d.now("π", **at)),
        )
        d.layout["xaxis"] = axis("Output gap, x", range=[near, far])
        d.layout["yaxis"] = axis("Inflation, π", range=[low, high])
        d.time(
            ["π", "x"],
            self.years,
            panel="2",
            clock=True,
            colors=(INK, GAP),
            label="Inflation π and gap x (percent)",
            room=1.6,
        )
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 30, "t": 28}
        return d.finish(
            words("Shocks and the way back in ", d.place()),
            self._story(d, letters, CLOCK, ("Year ", CLOCK, ": ")),
            d.sliders(letters),
            [*d.equation("x"), *d.equation("π")],
            "demand: x = a − b m (π − target) &nbsp; supply: π = past π + v x + e",
            clock={"last": self.years, "unit": "year", "pace": 600},
        )

    def _right(self, name: str, old: str, new: str) -> str:
        """The right side of an equation, with one letter as a free number."""
        import re

        source = eq.text(next(x for x in self._lines if x.name == name).right)
        return re.sub(rf"(?<!past )(?<!\w){old}(?!\w)", new, source)

    def _draw_path(self) -> Graph:
        """Inflation and the gap over the years."""
        d, letters = self._drawn()
        d.time(["π", "x"], self.years, label="Percent", colors=(INK, GAP))
        return d.finish(
            words("Inflation π and gap x in ", d.place()),
            self._story(d, letters, 1, ("In year 1, ",)),
            d.sliders(letters),
            [_plain_line(self, "x"), _plain_line(self, "π")],
        )


def _plain_line(m: Model, name: str) -> str:
    return eq.write(next(x for x in m._lines if x.name == name), "html")


def shocks(
    e: float = 0,
    a: float = 0,
    years: int = 1,
    m: float = 0.5,
    v: float = 0.5,
    target: float = 2,
    b: float = 2,
    start: float = 2,
    name: str = "Islandia",
) -> Shocks:
    """Demand and supply over the years: pm.shocks().plot()

    pm.shocks().change(e=3).plot()       a price shock
    pm.shocks(m=2).change(e=3).plot()    the same shock with a strict central bank

    e: a shock to prices in year 1
    a: a shock to demand from year 1
    years: how many years the demand shock lasts
    m: how strongly the central bank answers to inflation
    v: how strongly inflation answers to the output gap
    target: the inflation target
    b: how strongly spending answers to the interest rate
    start: inflation in year 0
    """
    numbers = {"e": 0, "a": 0, "years of a": years, "m": m, "v": v, "target": target, "b": b, "past π": start}
    return _calm(fast(Shocks, name, numbers), e=e, a=a)


def _calm(model: Model, **shocks: float) -> Model:
    """The graph starts with the calm economy, so that the student sees what a shock changes."""
    new = {i: v for i, v in shocks.items() if v != 0}
    if not new:
        return model
    changed = model.change(**new)
    changed.name = model.name
    return changed
