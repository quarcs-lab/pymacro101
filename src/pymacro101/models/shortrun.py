"""Models of good and bad years: spending, policy, inflation, and shocks. All rates are in percent: 2 is 2 percent."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._equations import ALWAYS
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101.models._make import fast

X = "Output gap, x (percent)"


class Spending(Model):
    """How the real interest rate moves spending."""

    parts = ("share",)
    keywords = ("a", "b", "R", "r", "share")
    example = "x = a − b (R − r)"
    positive = ()
    meaning = {
        "a": "demand shock",
        "b": "interest sensitivity",
        "R": "real interest rate",
        "r": "normal real interest rate",
        "share": "share of extra income that is spent again",
        "multiplier": "multiplier",
        "x": "output gap",
    }
    rows = ["multiplier = 1 / (1 − share)", "x = multiplier × (a − b (R − r))"]
    axes = (("R", "x"),)
    reach = {"a": (-6.0, 6.0), "b": (0.0, 5.0), "R": (-2.0, 8.0), "r": (0.0, 5.0), "share": (0.0, 0.8)}
    graphs = {"curve": "_draw_curve", "rounds": "_draw_rounds"}
    speak = "level"

    def _draw_curve(self) -> Graph:
        """The real interest rate on the vertical axis, and the output gap on the horizontal one."""
        d = Drawing(self)
        return self._hide(d, spending_curve(d, "R").finish_curve())

    @staticmethod
    def _hide(d: Drawing, graph: Graph) -> Graph:
        # the normal rate and the multiplier are extra: they get a slider only when they are in use
        keep = {i for i in ("r", "share") if d.now_numbers.get(i) not in (None, 0, 2)}
        graph._picture.sliders = [s for s in graph._picture.sliders if s["letter"] not in {"r", "share"} - keep]
        return graph

    def _draw_rounds(self) -> Graph:
        """The first change of spending, and the smaller rounds after it."""
        d = Drawing(self)
        d.shift = ["a", "share"]
        rounds = list(range(1, 11))
        first = d.now("a − b (R − r)")
        power = {
            "$": "sweep",
            "x": "round",
            "in": [float(n) for n in rounds],
            "of": d.tree("(a − b (R − r)) × share^(round − 1)", ("round",)),
        }
        total = calc("walk", power)
        d.data.append(
            {
                "type": "bar",
                "x": rounds,
                "y": power,
                "marker": {"color": BLUE},
                "width": 0.7,
                "hovertemplate": "round %{x} adds %{y:.3~f}<extra></extra>",
            }
        )
        d.line(rounds, total, ALONG, "all rounds until %{x}: %{y:.3~f}", mode="lines+markers", marker={"size": 7})
        d.note(10, calc("last", total), "total", ALONG, xanchor="left", xshift=8)
        d.layout["xaxis"] = axis("Round of spending", range=[0.4, 10.6], tickvals=rounds, showgrid=False)
        most = calc("size", calc("last", total))
        size = level(max(1.5, 1.5 * abs(d.number("x"))), calc("*", most, 1.1))
        d.layout["yaxis"] = axis(
            "Output gap, x (percent)", range=[if_positive(first, 0, calc("*", size, -1)), if_positive(first, size, 0)]
        )
        told = words(
            "The first round moves output by ",
            first,
            " percent. All rounds together move it by ",
            d.now("x"),
            " percent.",
        )
        story = d.story([], ["a", "share"], told, [{"moved": d.shift, "text": told}])
        return d.finish(
            words("Rounds of spending in ", d.place()),
            story,
            d.sliders(["a", "share"]),
            [*d.equation("multiplier"), *d.equation("x")],
            "each round is the round before it × share",
        )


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
        from pymacro101 import _equations as eq

        return {"$": "value", "of": eq.plain(self.x.right), "at": {self.rate + "": rate}, **more}

    def draw(self) -> None:
        d, r = self.d, self.rate
        from pymacro101 import _equations as eq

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
            yanchor="bottom",
            xshift=-14,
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
                calc("-", d.now("x"), self.gap(d.now(self.rate), start=d.shift)), "middle right", "bottom left"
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
            {"moved": d.shift, "text": when(self.along, "", "The whole curve moves.")},
        ]

    def finish_curve(self) -> Graph:
        d = self.d
        self.draw()
        self.dot_now()
        story = d.story(
            [d.outcome("x")],
            self.letters,
            "Move the real interest rate R, and then the demand shock a. Which one moves the curve?",
            self.notes(),
        )
        return d.finish(
            words("Interest rates and spending in ", d.place()),
            story,
            d.sliders(self.letters, tuple(self.along)),
            d.equation("x"),
            "x = multiplier × (a − b (R − r))",
        )


def spending(
    R: float = 2, a: float = 0, b: float = 2, r: float = 2, share: float = 0, name: str = "Islandia"
) -> Spending:
    """The curve of spending: a higher real interest rate means less spending.

    pm.spending().plot()
    pm.spending(share=0.5, a=-1).plot("rounds")

    R: the real interest rate, in percent
    a: a shock to demand, in percent of potential output
    b: how strongly spending answers to the interest rate
    r: the normal real interest rate
    share: the share of extra income that people spend again. 0 means no multiplier.
    """
    return _calm(fast(Spending, name, {"a": 0, "b": b, "R": R, "r": r, "share": share}), a=a)


class Policy(Model):
    """The central bank sets the nominal rate, and spending answers to the real rate."""

    keywords = ("i", "π", "a", "b", "r")
    arguments = {"π": "inflation"}
    example = "R = i − π"
    positive = ()
    meaning = {
        "i": "interest rate of the central bank",
        "π": "inflation",
        "a": "demand shock",
        "b": "interest sensitivity",
        "r": "normal real interest rate",
        "R": "real interest rate",
        "x": "output gap",
    }
    rows = ["R = i − π", "x = a − b (R − r)"]
    axes = (("i", "x"),)
    reach = {"i": (0.0, 10.0), "π": (-2.0, 8.0), "a": (-10.0, 10.0), "b": (0.0, 5.0), "r": (0.0, 5.0)}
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
            calc("*", d.layout["xaxis"]["range"][1], 0.98), d.now("R"), "policy", INK, xanchor="right", yanchor="bottom"
        )
        both.dot_now()
        closed = calc("-", 0.05, calc("size", d.now("x")))
        d.dot(
            0,
            d.now("R"),
            "",
            color="#0f8a6d",
            symbol="star",
            hover="the gap is closed",
            visible=if_positive(closed, when("any", True, False), False),
        )
        notes = [
            {
                "moved": both.letters,
                "text": if_positive(
                    closed,
                    "The gap is closed: x = 0.",
                    if_positive(d.now("x"), "Output is above its potential.", "Output is below its potential."),
                ),
            }
        ]
        letters = [i for i in both.letters if i != "r"]
        story = d.story(
            [d.outcome("R"), d.outcome("x")],
            both.letters,
            "Move the demand shock a. Then find the interest rate i that closes the gap.",
            notes,
        )
        return d.finish(
            words("The central bank and spending in ", d.place()),
            story,
            d.sliders(letters, tuple(both.along)),
            [*d.equation("R"), *d.equation("x")],
            "R = i − π &nbsp; and &nbsp; x = a − b (R − r)",
        )


def policy(
    i: float = 4, inflation: float = 2, a: float = 0, b: float = 2, r: float = 2, name: str = "Islandia"
) -> Policy:
    """The central bank and spending in one graph: pm.policy().plot()

    i: the interest rate of the central bank, in percent. It cannot go below zero with the slider.
    inflation: in percent
    a: a shock to demand
    b: how strongly spending answers to the real interest rate
    r: the normal real interest rate
    """
    return _calm(fast(Policy, name, {"i": i, "π": inflation, "a": 0, "b": b, "r": r}), a=a)


class Inflation(Model):
    """Inflation follows the past, the output gap, and shocks to prices."""

    keywords = ("v", "x", "years of x", "e", "past π")
    arguments = {"past π": "start", "years of x": "years"}
    example = "π = past π + v x + e"
    positive = ()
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
                "marker": {"color": ALONG},
                "hovertemplate": "year %{x}<br>gap: %{y:.3~g}<extra></extra>",
            }
        )
        size = level(4, calc("size", d.now("x")))
        d.layout["xaxis2"] = axis("Year", range=[-0.6, self.years + 0.6], anchor="y2")
        d.layout["yaxis2"] = axis(X, range=[calc("*", size, -1.1), calc("*", size, 1.1)], anchor="x2")
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        d.layout["annotations"] = []
        end = {
            "now": calc("last", d.years(self.years, "π")),
            "start": calc("last", d.years(self.years, "π", start=True)),
            "words": "",
            "plain": f"inflation in year {self.years}",
        }
        notes = [{"moved": d.shift, "text": words("The gaps of all years add up to ", calc("sum", gaps), ".")}]
        story = d.story(
            [end], d.shift, "Hit the island with a price shock e. Then find a gap x that brings inflation back.", notes
        )
        return d.finish(
            words("Inflation in ", d.place(), ", year by year"),
            story,
            d.sliders(d.shift),
            [_plain_rule(self)],
            "π = past π + v x + e",
        )


def _plain_rule(m: Model) -> str:
    from pymacro101 import _equations as eq

    return eq.write(next(x for x in m._lines if x.name == "π"), "html")


def inflation(
    x: float = 0, e: float = 0, v: float = 0.5, start: float = 2, years: int = 1, name: str = "Islandia"
) -> Inflation:
    """Inflation year by year: pm.inflation().plot()

    pm.inflation(e=2).plot()                       a price shock in year 1
    pm.inflation(start=6, x=-2, years=4).plot()    four weak years bring inflation down

    x: the output gap, in percent
    e: a shock to prices in year 1
    v: how strongly inflation answers to the gap
    start: inflation in year 0
    years: how many years the gap lasts
    """
    return _calm(fast(Inflation, name, {"past π": start, "v": v, "x": 0, "years of x": years, "e": 0}), x=x, e=e)


class Shocks(Model):
    """Demand and supply together: the central bank answers to inflation, and the economy finds its way back."""

    keywords = ("e", "a", "years of a", "m", "v", "target", "b", "past π")
    arguments = {"past π": "start", "years of a": "years"}
    example = "x = a − b m (π − target)"
    positive = ()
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

    def _story(self, d: Drawing, letters: list[str], first: object = None) -> dict:
        gaps = calc("sum", d.years(self.years, "x"))
        peak = {"now": d.now("π", year=1), "start": d.start("π", year=1), "words": "", "plain": "inflation in year 1"}
        gap = {
            "now": d.now("x", year=1),
            "start": d.start("x", year=1),
            "words": "",
            "plain": "the output gap in year 1",
        }
        notes = [{"moved": letters, "text": words(f"The gaps of {self.years} years add up to ", gaps, ".")}]
        return d.story(
            [peak, gap],
            letters,
            "Hit the island with a price shock e or a demand shock a, and then press Play.",
            notes,
            first,
        )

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
        d.line(widths, supply_line(**at), ALONG, "supply<br>x = %{x:.3~g}<br>π = %{y:.3~g}")
        d.note(
            d.now(demand, at={"height": high}, **at), high, "demand", BLUE, xanchor="center", yanchor="bottom", yshift=1
        )
        d.note(
            far,
            calc("least", high, d.now(supply, at={"width": far}, **at)),
            "supply",
            "#b34a00",
            xanchor="right",
            yanchor="bottom",
            yshift=4,
        )
        d.dot(d.start("x", year=0), d.start("π", year=0), color=QUIET, hollow=True, hover="<b>start</b>")
        d.dot(
            d.now("x", **at),
            d.now("π", **at),
            words("year ", CLOCK),
            "middle right",
            hover=words("year ", CLOCK, "<br>x = ", d.now("x", **at), "<br>π = ", d.now("π", **at)),
        )
        d.layout["xaxis"] = axis("Output gap, x", range=[near, far])
        d.layout["yaxis"] = axis("Inflation, π", range=[low, high])
        d.time(["π", "x"], self.years, panel="2", clock=True, label="Inflation π and gap x (percent)", room=1.6)
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 30, "t": 28}
        first = words("Year ", CLOCK, ": π = ", d.now("π", **at), " and x = ", d.now("x", **at), ".")
        return d.finish(
            words("Shocks and the way back in ", d.place()),
            self._story(d, letters, first),
            d.sliders(letters),
            [_plain_line(self, "x"), _plain_line(self, "π")],
            "demand: x = a − b m (π − target) &nbsp; supply: π = past π + v x + e",
            clock={"last": self.years, "unit": "year", "pace": 600},
        )

    def _right(self, name: str, old: str, new: str) -> str:
        """The right side of an equation, with one letter as a free number."""
        import re

        from pymacro101 import _equations as eq

        source = eq.text(next(x for x in self._lines if x.name == name).right)
        return re.sub(rf"(?<!past )(?<!\w){old}(?!\w)", new, source)

    def _draw_path(self) -> Graph:
        """Inflation and the gap over the years."""
        d, letters = self._drawn()
        d.time(["π", "x"], self.years, label="Percent")
        return d.finish(
            words("Inflation π and gap x in ", d.place()),
            self._story(d, letters),
            d.sliders(letters),
            [_plain_line(self, "x"), _plain_line(self, "π")],
        )


def _plain_line(m: Model, name: str) -> str:
    from pymacro101 import _equations as eq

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
