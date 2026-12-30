"""The debt of a government: interest and growth pull at it, and lenders can become nervous.

A rate is a part of one here, as the saving rate is: 0.04 is 4 percent. The graphs show percent.
"""

from __future__ import annotations

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import goes, minus, percent, tenth
from pymacro101._steps import points
from pymacro101._words import near, typed
from pymacro101.models._make import fast
from pymacro101.models.pathsteps import debt_path_steps
from pymacro101.models.prices import _ask
from pymacro101.models.realdebt import RealDebt, debt_world, real_debt

LAW = "Δdebt = (i − g) × debt + deficit"
OUTPUT, SPENDING, GIFT = 700.0, 126.0, 7.0  # Islandia in year 0, in units
FEAR = 0.04  # what nervous lenders add to the rate when the debt is 100 percent of output
FULL = 10.0  # a debt of 1,000 percent: the path stops there, because it soon has no end
SMALL = 0.0005
PERCENT = {"tickformat": "~%"}


def _p(x: object) -> dict:
    """0.734 becomes: 73.4 percent"""
    return words(tenth(percent(x)), " percent")


class Future:
    """Where a debt goes when its yearly change is  bend × debt² + slope × debt + fixed.

    The debt rests where the change is zero and turns from plus to minus. Where it turns from minus to plus, a small
    step decides between two futures, and this is a tipping point.
    """

    def __init__(self, bend: object, slope: object, fixed: object, start: object, known: bool = True, calm: bool = False):
        self.bend, self.slope, self.fixed, self.start = bend, slope, fixed, start
        self.calm = calm  # True when nobody is afraid of savings: then the change is a line for a debt below zero
        self.known = known  # True for the usual equation, so that the words can name interest and growth
        inside = calc("-", calc("*", slope, slope), calc("*", calc("*", bend, fixed), 4))
        root, down, line = calc("root", inside), minus(slope), calc("/", minus(fixed), slope)
        self.curved = calc("-", calc("size", bend), 1e-7)
        self.rest = if_positive(self.curved, calc("/", calc("-", down, root), calc("*", bend, 2)), line)
        self.tip = if_positive(self.curved, calc("/", calc("+", down, root), calc("*", bend, 2)), line)
        self.exists = calc("+", inside, 1e-12)
        self.falls, self.rises = calc("-", down, 1e-9), calc("-", slope, 1e-9)

        def both(a: object, b: object) -> dict:
            return if_positive(a, if_positive(b, 1, 0), 0)

        self.rests = if_positive(self.curved, both(self.exists, self.rest), both(self.falls, self.rest))
        self.tips = if_positive(self.curved, both(self.exists, self.tip), both(self.rises, self.tip))

    def _here(self, point: object) -> dict:
        return calc("-", SMALL, calc("size", calc("-", self.start, point)))

    def _goes(self) -> dict:
        return if_positive(
            self._here(self.rest),
            if_positive(
                calc("-", minus(self.rest), SMALL),
                words("The savings are at their resting point, ", _p(minus(self.rest)), " of output, so they stay there."),
                words("The debt is at its resting point, ", _p(self.rest), " of output, so it stays there."),
            ),
            if_positive(
                calc("-", self.rest, SMALL),
                words("The debt comes closer and closer to a rest, ", _p(self.rest), " of output."),
                if_positive(
                    minus(self.start),
                    words("The government has savings, and they come closer and closer to a rest, ", _p(minus(self.rest)), " of output."),
                    if_positive(
                        calc("+", self.rest, SMALL),
                        "The debt falls slowly toward zero.",
                        "The debt falls below zero, and then the government has savings.",
                    ),
                ),
            ),
        )

    @property
    def words(self) -> dict:
        told = if_positive(self.curved, self._bent(), self._line())
        if not self.calm:
            return told
        change = calc("+", calc("*", self.slope, self.start), self.fixed)
        used = calc("-", calc("least", change, self.fixed), 1e-7)  # the savings become smaller, and they do not rest above zero
        later = words("First, the savings are used up. ", Future(self.bend, self.slope, self.fixed, 0, self.known).words)
        line = Future(0, self.slope, self.fixed, self.start, self.known)
        line.tips = 0  # the tipping point lies above zero, and there the change is no line
        return if_positive(calc("least", self.curved, minus(self.start)), if_positive(used, later, line.words), told)

    def _line(self) -> dict:
        """The usual case: a fixed interest rate."""
        change = calc("+", calc("*", self.slope, self.start), self.fixed)
        why = "Output grows faster than the interest rate. " if self.known else ""
        point = if_positive(self.tips, words(" The tipping point is ", _p(self.tip), ": above it, the debt climbs."), "")
        back, stays, climbs = "The debt falls.", "The debt stays where it is.", "The debt grows and never rests."
        if self.known:  # only the ratio falls or stays: with a small surplus, the government still borrows for a part of the interest
            above, equal = "The interest rate is above the growth of output", "The interest rate is as high as the growth of output"
            climbs = if_positive(self.rises, f"{above}, so the debt grows and never rests.", f"{equal}, and there is a primary deficit, so the debt grows and never rests.")  # fmt: skip
            back = if_positive(
                minus(self.start),
                "The government has savings, and they grow faster than output.",
                if_positive(self.rises, f"{above}, but the primary surplus is larger than (i − g) × debt, so the debt ratio falls.", f"{equal}, and the government has a primary surplus, so the debt ratio falls."),
            )  # fmt: skip
            stays = if_positive(
                calc("size", self.fixed),
                if_positive(minus(self.start), "The savings earn just enough for the primary deficit, so they stay the same part of output.", "The primary surplus is as large as (i − g) × debt, so the debt ratio stays where it is."),
                if_positive(calc("size", self.start), f"{equal}, and there is no primary deficit, so the debt ratio stays where it is.", "There is no debt and no primary deficit, so the debt stays at zero."),
            )  # fmt: skip
        return if_positive(
            self.falls,
            words(why, self._goes()),
            if_positive(
                calc("-", change, 1e-7),
                words(climbs, point),
                if_positive(calc("-", minus(change), 1e-7), words(back, point), stays),
            ),
        )

    def _bent(self) -> dict:
        """The interest rate changes with the debt, so there can be two points or none."""
        never = "This debt never rests, and later it climbs faster and faster."
        after = words(" The tipping point is ", _p(self.tip), ". Above it, the debt climbs without end.")
        lower = if_positive(
            calc("-", self.rest, SMALL),
            words("it would come closer and closer to ", _p(self.rest)),
            "it would fall",
        )
        less = if_positive(
            calc("-", self.rest, SMALL), words("comes closer and closer to ", _p(self.rest)), "falls"
        )  # fmt: skip
        up = if_positive(
            self.exists,
            if_positive(
                self._here(self.tip),
                words("The debt stands exactly on the tipping point, ", _p(self.tip), " of output. With a little less debt, it ", less, ". With a little more, it climbs without end."),
                if_positive(
                    calc("-", self.tip, self.start),
                    words(self._goes(), after),
                    if_positive(
                        self.tip,
                        words("The debt is above the tipping point of ", _p(self.tip), ", so it climbs without end. Below this point, ", lower, "."),
                        never,
                    ),
                ),
            ),
            never,
        )  # fmt: skip
        gone = "The debt falls without end, and then the government has savings."
        down = if_positive(self.exists, if_positive(calc("-", self.start, self.tip), self._goes(), gone), gone)
        return if_positive(self.bend, up, down)

    def draw(self, d: Drawing, last: float, panel: str = "", high: object = None) -> None:
        """A dotted line at the resting point, and one at the tipping point."""
        for there, y, name, color, side in (
            (self.rests, self.rest, "rest", INK, "left"),
            (self.tips, self.tip, "tipping point", ALONG, "right"),
        ):
            if high is not None:
                there = if_positive(there, calc("-", calc("*", high, 1.0001), y), 0)
            at = if_positive(there, y, 0)
            d.line([0, last], [at, at], color, panel=panel, width=1.4, dash="dot", visible=if_positive(there, True, False))  # fmt: skip
            d.note(0 if side == "left" else last, at, if_positive(there, name, ""), color, panel, xanchor=side, xshift=9 if side == "left" else -5, yanchor=if_positive(calc("-", self.start, y), "top", "bottom"))  # fmt: skip


class Debt(Model):
    """The debt of a government beside the output of its country."""

    keywords = ("debt", "deficit", "i", "g")
    example = "Δdebt = (i − g) × debt + deficit"
    positive = ()
    parts = ("deficit", "i", "g")
    limits = {"debt": (-5, FULL, "It is a part of the output of one year. For 50 percent, write debt=0.5.")}
    meaning = {
        "debt": "public debt as a share of output",
        "deficit": "primary deficit (without interest) as a share of output",
        "i": "interest rate on the debt, as a part of 1: 0.04 is 4 percent",
        "g": "growth of output in coins, as a part of 1",
        "Δdebt": "change of the debt ratio per year",
    }
    rows = [LAW]
    axes = (("debt", "Δdebt"),)
    reach = {"debt": (0.0, 2.0), "deficit": (-0.04, 0.06), "i": (0.0, 0.1), "g": (0.0, 0.1)}
    graphs = {"path": "_draw_path", "forces": "_draw_forces", "starts": "_draw_starts", "lenders": "_draw_lenders", "budget": "_draw_budget", "units": "_draw_units", "gift": "_draw_gift", "world": "_draw_world"}  # fmt: skip
    speak = "level"
    main = "debt"
    years = 60
    when = 60
    _own_rates = True  # False when i and g are the numbers of the library, and nobody typed them

    def change(self, *lines: str, name: str | None = None, **new: float) -> Debt:
        other = super().change(*lines, name=name, **new)
        typed_ = {part.partition("=")[0].strip() for line in lines for part in line.split(",")} | {*new}
        other._own_rates = self._own_rates or bool(typed_ & {"i", "g"})
        return other

    def _solve(self) -> None:
        super()._solve()
        i = self._values.get("i", 0.0)
        if "i" not in self._numbers and not abs(i) < 1:
            raise ValueError(f"Your equation gives i = {i:g}, and this is {100 * i:,.0f} percent. Write rates as a part of one, for example i = 0.02 + 0.04 debt.")  # fmt: skip

    # Reading a typed model -------------------------------------------------------------------------

    def _tested(self, name: str, debt: float) -> float:
        """A letter of the model for another debt."""
        return float(eq.solve(self._lines, self._numbers | {"debt": debt})[0][name])

    def _ordinary(self) -> bool:
        """True when the equation is the usual one with fixed numbers, in whatever way the student writes it."""
        if any(i not in self._numbers for i in ("i", "g", "deficit")):
            return False
        i, g, deficit = (self[k] for k in ("i", "g", "deficit"))
        return all(abs(self._tested("Δdebt", k) - ((i - g) * k + deficit)) < 1e-9 for k in (0.0, 0.7, 2.0))

    def _simple(self) -> bool:
        """True when the change of the debt is a line or a parabola, so that its resting points are known."""
        f = [self._tested("Δdebt", k) for k in (0.0, 1.0, 2.0, 0.5, 3.0)]
        bend = (f[2] - 2 * f[1] + f[0]) / 2
        slope = f[1] - f[0] - bend
        return all(abs(bend * k * k + slope * k + f[0] - v) < 1e-9 for k, v in ((0.5, f[3]), (3.0, f[4])))

    def _now(self, graph: str) -> dict[str, float]:
        """The numbers for a graph that asks another question about the same government."""
        self._need(graph, "debt", "deficit", "i", "g", "Δdebt")
        i, g, deficit = ([self._tested(k, t) for t in (0.0, 1.0, 2.0)] for k in ("i", "g", "deficit"))
        change = [self._tested("Δdebt", t) for t in (0.0, 1.0, 2.0)]
        same = max(abs(c - ((a - b) * t + e)) for c, a, b, e, t in zip(change, i, g, deficit, (0, 1, 2), strict=True))
        fixed = max(abs(k[0] - k[2]) for k in (g, deficit))
        if max(same, fixed, abs(i[2] - 2 * i[1] + i[0])) > 1e-9:
            raise ValueError(f"The graph {graph!r} is for the equation {LAW}, with fixed numbers for g and the deficit, and with a rate such as i = 0.04 or i = 0.02 + 0.04 debt.")  # fmt: skip
        return {"debt": self["debt"], "deficit": self["deficit"], "g": self["g"], "i": self["i"], "base": i[0], "fear": i[1] - i[0]}  # fmt: skip

    # The graphs ------------------------------------------------------------------------------------

    def _draw_path(self) -> Graph:
        """The debt ratio over the years."""
        self._need("path", "debt", "Δdebt")
        simple = self._simple()

        def capped(m: Model) -> str:
            """A debt that grows faster and faster stops at 1,000 percent, because its numbers soon have no end."""
            rows = []
            for row in m._text().splitlines():
                left, is_it, right = row.partition("=")
                if left.strip() == "Δdebt" and is_it:
                    row = f"Δdebt = min({FULL:g} − debt, {right.partition('#')[0].strip()})"
                rows.append(row)
            return "\n".join(rows)

        steady = all(i in m._numbers for m in (self, self._before or self) for i in ("i", "g", "deficit"))
        d = Drawing(self) if steady else Drawing(self, text=capped)
        new, old = (calc("last", d.years(self.years, "debt", start=s)) if s else calc("last", d.years(self.years, "debt")) for s in (False, True))  # fmt: skip
        far = calc("-", new, 0.999 * FULL)
        what = f"the debt after {self.years} years"
        tell = [
            if_positive(
                far,
                f"the debt passes {percent_of(FULL)} percent of output before year {self.years}",
                goes(d, what, tenth(percent(new)), tenth(percent(old)), " percent of output"),
            )
        ]
        first = ""
        if simple:
            f = [d.now("Δdebt", at={"debt": k}) for k in (0, 1, 2)]
            bend = calc("/", calc("+", calc("-", f[2], calc("*", f[1], 2)), f[0]), 2)
            future = Future(bend, calc("-", calc("-", f[1], f[0]), bend), f[0], d.now("debt"), self._ordinary())
            first = future.words
        top = calc("*", calc("max", d.years(self.years, "debt")), 2.2)
        near = [if_positive(there, if_positive(calc("-", top, y), y, 0), 0) for there, y in ((future.rests, future.rest), (future.tips, future.tip))] if simple else []  # fmt: skip
        above = {"i", "g"} <= set(self._numbers) and self["i"] >= self["g"]
        ask = f"Move {'g above i' if above and self['i'] < 0.1 else 'i below g'}. Does the debt come to rest?" if above else "Move i above g. What happens to the debt?"  # fmt: skip
        still = ask if "i" in self._numbers else "Start with less debt or with a smaller deficit. Does the debt come to rest?"  # fmt: skip
        if self._as_taught():
            debt_path_steps(d, self.years)
            d.source = "A smaller deficit leaves g as it is here. In real life, it can slow growth for some years."
        graph = d.path(
            "debt",
            self.years,
            more=("i", "g", "deficit"),
            first=first,
            still=still,
            tell=tell,
            also=near,
            label="Public debt (percent of output)",
            title=None if d.named else words("The debt of the government of ", d.place()),
        )
        if simple:
            future.draw(d, self.years, high=top)
        d.layout["yaxis"] |= PERCENT
        for line in d.data:
            if "debt" in str(line.get("hovertemplate", "")):
                parts = line["hovertemplate"]
                parts = parts["parts"] if isinstance(parts, dict) else [parts]
                new = [p.replace("%{y:.3~g}", "%{y:.1%}").replace(self.meaning.get("debt") or "debt", "debt") if isinstance(p, str) else p for p in parts]  # fmt: skip
                line["hovertemplate"] = words(*new)
        return graph

    def _draw_forces(self) -> Graph:
        """What interest, growth, and new borrowing do to the debt ratio in one year."""
        return forces_graph(self.place, self._now("forces"))

    def _draw_starts(self) -> Graph:
        """The same government with different debts at the start."""
        return starts_graph(self.place, self._now("starts"))

    def _draw_lenders(self) -> Graph:
        """A rate that rises with the debt, and what it does."""
        return lenders_graph(self.place, self._now("lenders"))

    def _draw_budget(self) -> Graph:
        """Where the money of one year comes from, and where it goes."""
        return budget_graph(self.place, self._now("budget"))

    def _draw_units(self) -> Graph:
        """The debt in units beside output, and the debt as a part of output."""
        return units_graph(self.place, self._now("units"))

    def _draw_gift(self) -> Graph:
        """A gift of the government, and the tax that pays for it later."""
        return gift_graph(self.place, self._now("gift"), self._own_rates)

    def _draw_world(self, country: str = "Ghana") -> Graph:
        """The debt of real governments beside the interest that they pay."""
        return debt_world(country)


def percent_of(x: float) -> str:
    return f"{near(100 * x):,.0f}"


class Lender(Model):
    """The numbers of pm.debt() with other questions."""

    speak = "level"
    parts = ("deficit", "i", "g", "base")
    whole = ("years",)
    limits = {
        "debt": Debt.limits["debt"],
        "debt 1": (-5, FULL, "It is a part of the output of one year."),
        "debt 2": (-5, FULL, "It is a part of the output of one year."),
        "fear": (0, 1, "It is what lenders add to the rate when the debt is 100 percent of output."),
        "years": (1, 60, "It is a number of years."),
        "gift": (0, 100, "It is a number of units."),
        "G": (0, 700, "It is a number of units."),
        "T": (0, 700, "It is a number of units."),
        "B": (-3500, 7000, "It is net debt in units; a negative number is government savings."),
    }
    meaning = Debt.meaning | {
        "first": "debt of the blue government today",
        "second": "debt of the orange government today",
        "base": "interest rate for a government without debt",
        "fear": "what lenders add when the debt is 100 percent",
        "years": "years until the tax",
        "gift": "gift to families in year 0, in units",
        "G": "spending without interest, in units",
        "T": "taxes, in units",
        "B": "debt from earlier years, in units",
    }
    reach = Debt.reach | {
        "first": (0.0, 1.5),
        "second": (0.0, 1.5),
        "base": (0.0, 0.08),
        "fear": (0.0, 0.1),
        "years": (1.0, 40.0),
        "gift": (0.0, 20.0),
        "G": (80.0, 180.0),
        "T": (80.0, 180.0),
        "B": (0.0, 1400.0),
    }


Lender.limits |= {i: Debt.limits["debt"] for i in ("first", "second")}


def _side(name: str, numbers: dict[str, float], rows: list[str]) -> Lender:
    return Lender("\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows]), name)


def _rate(now: dict[str, float], debt: str = "debt") -> tuple[dict[str, float], str]:
    """The letters of the interest rate, and its text: a fixed rate, or one that rises with the debt."""
    if abs(now["fear"]) < 1e-12:
        return {"i": now["i"]}, "i"
    return {"base": now["base"], "fear": now["fear"]}, f"(base + fear × max(0, {debt}))"  # nobody is afraid of savings


def forces_graph(name: str, now: dict[str, float]) -> Graph:
    """Three bars for the three forces, and one for all of them together."""
    letters, rate = _rate(now)
    numbers = {i: now[i] for i in ("debt", "deficit", "g")} | letters
    rows = [f"interest = 100 × {rate} × debt", "growth = −100 × g × debt", "borrowing = 100 × deficit", "together = interest + growth + borrowing"]  # fmt: skip
    d = Drawing(_side(name, numbers, rows))
    order = ["debt", *letters, "g", "deficit"]
    bars = [d.now(i) for i in ("interest", "growth", "borrowing", "together")]
    old = [d.start(i) for i in ("interest", "growth", "borrowing", "together")]
    names = ["interest", "growth", "new<br>loans", "all<br>three"]
    d.frame([0, 1, 2, 3], old, bars)
    d.data.append({"type": "bar", "x": [0, 1, 2, 3], "y": bars, "width": 0.6, "marker": {"color": [ALONG, SHIFT, GAP, BLUE]}, "customdata": [i.replace("<br>", " ") for i in names], "hovertemplate": "%{customdata}: %{y:.3~g} points<extra></extra>"})  # fmt: skip
    top = level(3, calc("*", calc("most", calc("max", bars), calc("max", old)), 1.25))
    low = minus(level(3, calc("*", minus(calc("least", calc("min", bars), calc("min", old))), 1.25)))
    for k, bar in enumerate(bars):
        up = calc("side", bar, 0)
        d.note(k, bar, words(if_positive(calc("-", bar, 0.05), "+", ""), tenth(bar)), INK, yanchor=if_positive(up, "bottom", "top"), yshift=calc("*", up, 3))  # fmt: skip
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("", range=[-0.55, 3.55], tickvals=[0, 1, 2, 3], ticktext=names, showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Change in one year (points)", range=[low, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20, "b": 58}
    add, more = d.now("together"), calc("-", d.now("together"), 0.005)
    owes = words(
        "With a debt of ", _p(d.now("debt")), " of output, interest adds ", tenth(bars[0]), " points, and growth takes away ", tenth(minus(bars[1])), ". ",
        if_positive(d.now("deficit"), words("New borrowing adds ", tenth(bars[2]), ". "), if_positive(minus(d.now("deficit")), words("The primary surplus takes away ", tenth(minus(bars[2])), ". "), "There is no primary deficit. ")),
        "Together, the debt ratio ",
        if_positive(more, words("rises by ", tenth(add), " points."), if_positive(calc("-", minus(add), 0.005), words("falls by ", tenth(minus(add)), " points."), "stays where it is.")),
    )  # fmt: skip
    has, lent = calc("*", minus(d.now("debt")), 100), minus(bars[2])
    saves = words(
        "With savings of ", _p(minus(d.now("debt"))), " of output, interest adds ", points(tenth(bars[0])), " to the savings, and growth takes away ", tenth(bars[1]), if_positive(d.now("g"), ", because output is larger. ", ". "),
        if_positive(d.now("deficit"), words("The primary deficit takes away ", tenth(bars[2]), ". "), if_positive(minus(d.now("deficit")), words("The primary surplus adds ", tenth(lent), ". "), "There is no primary deficit. ")),
        "Together, the savings ",
        if_positive(calc("-", add, calc("-", has, 0.005)), "are used up.", if_positive(more, words("fall by ", points(tenth(add)), "."), if_positive(calc("-", minus(add), 0.005), words("grow by ", points(tenth(add)), "."), "stay where they are."))),
    )  # fmt: skip
    first = if_positive(calc("-", minus(d.now("debt")), SMALL), saves, owes)
    still = f"Double the {'debt' if now['debt'] >= 0 else 'savings'}. Which of the three forces becomes stronger, and which one does not?"
    return d.finish(
        words("Three forces on the debt of ", d.place()),
        d.story([], [], "", [], _ask(first, still)),
        d.sliders(order),
        [],
        LAW.replace("Δdebt", "change of the debt"),
    )


def starts_graph(name: str, now: dict[str, float]) -> Graph:
    """Five governments with the same budget and the same lenders, and with different debts today."""
    letters, _ = _rate(now)
    others = {"w": 0.0, "u": 1.0, "z": 1.5}
    first = now["debt"]
    numbers = {"first": first, "second": 0.8 if abs(first - 0.8) > 0.05 else 0.5} | {i: now[i] for i in ("deficit", "g")} | letters | others  # fmt: skip
    rows = [f"Δ{x} = min({FULL:g} − {x}, ({_rate(now, x)[1]} − g) × {x} + deficit)" for x in ("first", "second", *others)]  # fmt: skip
    d = Drawing(_side(name, numbers, rows))
    order = ["first", "second", *letters, "g", "deficit"]
    n = 80
    years = list(range(n + 1))
    bend = d.now("fear") if "fear" in letters else 0
    slope = calc("-", d.now("base" if "base" in letters else "i"), d.now("g"))
    future = Future(bend, slope, d.now("deficit"), d.now("first"), calm=True)
    for x in others:
        d.line(years, d.years(n, x), GRAY, f"start at {percent_of(others[x])} percent<br>year %{{x}}: %{{y:.1%}}", width=1.6)  # fmt: skip
    d.timed = True
    for x, color in (("second", ALONG), ("first", BLUE)):
        d.old(years, d.years(n, x, start=True), d.years(n, x), color, "year %{x}<br>debt: %{y:.1%}")
        d.old_dot(0, d.start(x), (0, d.now(x)), color, words("today: ", _p(d.start(x))))
        d.line(years, d.years(n, x), color, "year %{x}<br>debt: %{y:.1%}")
        d.dot(0, d.now(x), color=color, hover=words("today: ", _p(d.now(x))))
    least = calc("least", *(calc("min", d.years(n, x)) for x in ("first", "second")))
    low = if_positive(calc("-", minus(least), 0.02), minus(level(0.25, calc("*", minus(least), 1.1))), 0)
    d.layout["xaxis"] = axis("Year", range=[0, n])
    d.layout["yaxis"] = axis("Public debt (percent of output)", range=[low, 2.0], **PERCENT)
    d.layout["margin"] |= {"r": 20}
    future.draw(d, n, high=2.0)
    ends = [calc("last", d.years(n, x)) for x in ("first", "second")]

    def end(x: dict) -> dict:
        owes = if_positive(calc("-", x, 0.999 * FULL), f"more than {percent_of(FULL)} percent", _p(x))
        return if_positive(calc("-", minus(x), SMALL), words("has savings of ", _p(minus(x))), words("owes ", owes))

    told = words(future.words, f" After {n} years, the blue government ", end(ends[0]), " of output, and the orange one ", end(ends[1]), ".")  # fmt: skip
    still = "Do the paths come closer to each other, or do they move apart? Then change only g."
    if letters.keys() != {"i"}:
        still = "Both governments have the same budget. Move the start of the orange one, and find the border between the two futures."  # fmt: skip
    return d.finish(
        words("The same budget and different debts in ", d.place()),
        d.story([], [], "", [], if_positive(when("any", 1, -1), told, words(told, " ", still))),
        d.sliders(order),
        [],
        "gray: a start at 0, at 100, and at 150 percent",
        height=420,
    )


def lenders_graph(name: str, now: dict[str, float]) -> Graph:
    """The rate rises with the debt. Left: the rate and growth. Right: the debt with calm and with nervous lenders."""
    fear = now["fear"]
    if abs(fear) < 1e-12:  # a fixed rate becomes the rate of today, and lenders look at the debt from now on
        fear = min(FEAR, max(0.0, now["i"]) / (2 * now["debt"])) if now["debt"] > 0 else FEAR
        now = now | {"base": round(now["i"] - fear * max(0.0, now["debt"]), 6)}
    if fear < 0:
        raise ValueError("This graph is for lenders who ask for more when the debt is higher, such as i = 0.02 + 0.04 debt.")  # fmt: skip
    numbers = {i: now[i] for i in ("debt", "deficit", "g", "base")} | {"fear": fear, "today": now["debt"], "apart": 0.0}  # fmt: skip
    rows = [
        f"Δdebt = min({FULL:g} − debt, (base + fear × max(0, debt) − g) × debt + deficit)",
        "calm = today + apart",  # the debt with the rate of today
        "Δapart = (base + fear × max(0, today) − g) × calm + deficit",
    ]
    d = Drawing(_side(name, numbers, rows), plan={"today": {"first": 1, "last": 0, "rest": "debt"}})
    order = ["fear", "base", "debt", "deficit", "g"]
    n = 80
    years = list(range(n + 1))
    today = d.now("base + fear × max(0, debt)")
    future = Future(d.now("fear"), d.now("base − g"), d.now("deficit"), d.now("debt"), calm=True)
    wide = level(1.2, calc("*", d.now("debt"), 1.15))
    d.timed = True
    asked = [[d.now("base", start=s), calc("+", d.now("base", start=s), calc("*", d.now("fear", start=s), wide))] for s in ((), True)]  # fmt: skip
    d.old([0, wide], [d.start("g")] * 2, [d.now("g")] * 2, SHIFT, "growth: %{y:.1%}")
    d.old([0, wide], asked[1], asked[0], BLUE, "debt: %{x:.0%}<br>interest rate: %{y:.1%}")
    d.line([0, wide], [d.now("g")] * 2, SHIFT, words("growth: ", _p(d.now("g"))), width=2.2)
    d.line([0, wide], [d.now("base"), calc("+", d.now("base"), calc("*", d.now("fear"), wide))], BLUE, "debt: %{x:.0%}<br>interest rate: %{y:.1%}")  # fmt: skip
    d.old_dot(d.start("debt"), d.start("base + fear × max(0, debt)"), (d.now("debt"), today), ALONG, words("debt: ", _p(d.start("debt"))))  # fmt: skip
    d.dot(d.now("debt"), today, color=ALONG, hover=words("today<br>debt: ", _p(d.now("debt")), "<br>interest rate: ", _p(today)))  # fmt: skip
    top = level(0.08, calc("*", calc("+", d.now("base"), calc("*", d.now("fear"), wide)), 1.15))
    d.note(calc("*", wide, 0.03), d.now("g"), "growth, g", SHIFT, xanchor="left", yanchor="bottom", yshift=2)
    d.note(d.now("debt"), today, "today", ALONG, xanchor="left", yanchor="top", xshift=7, yshift=-2)
    d.layout["xaxis"] = axis("Debt (percent of output)", range=[0, wide], **PERCENT)
    d.layout["yaxis"] = axis("Interest rate that lenders ask for", range=[0, top], **PERCENT)
    calm, paths = d.years(n, "calm"), d.years(n, "debt")
    d.old(years, d.years(n, "calm", start=True), calm, INK, "a fixed rate, year %{x}<br>debt: %{y:.1%}", "2")
    d.old(years, d.years(n, "debt", start=True), paths, BLUE, "nervous lenders, year %{x}<br>debt: %{y:.1%}", "2")
    d.line(years, calm, INK, "a fixed rate, year %{x}<br>debt: %{y:.1%}", panel="2", width=2)
    d.line(years, paths, BLUE, "nervous lenders, year %{x}<br>debt: %{y:.1%}", panel="2")
    high = level(1.5, calc("least", calc("*", calc("most", calc("max", paths), calc("max", calm)), 1.2), 2.9))
    least = calc("least", calc("min", paths), calc("min", calm))
    low = if_positive(calc("-", minus(least), 0.02), minus(level(0.25, calc("*", minus(least), 1.1))), 0)
    d.layout["xaxis2"] = axis("Year", range=[0, n], anchor="y2")
    d.layout["yaxis2"] = axis("Debt (percent of output)", range=[low, high], anchor="x2", **PERCENT)
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    d.note(0, high, "nervous lenders", BLUE, "2", xanchor="left", yanchor="top", xshift=6, yshift=-3)
    d.note(0, high, "a fixed rate", INK, "2", xanchor="left", yanchor="top", xshift=6, yshift=-21)
    border = calc("/", d.now("g − base"), d.now("fear"))
    crosses = if_positive(
        calc("-", d.now("fear"), 1e-9),
        if_positive(d.now("g − base"), words("At a debt of ", _p(border), ", it is as high as growth. "), "It is always higher than growth. "),
        "It never changes. ",
    )  # fmt: skip
    end = calc("last", paths)
    late = if_positive(calc("-", end, 0.999 * FULL), f"more than {percent_of(FULL)} percent", _p(end))
    told = words(
        "Today, lenders ask for ", _p(today), ". ", crosses, future.words,
        f" After {n} years, the debt is ", late, " of output. With the rate of today, it would be ", _p(calc("last", calm)), ".",
    )  # fmt: skip
    d.source = "Here, all of the debt gets the new rate at once. In real life, old loans keep their rate until they end."
    still = f"Move {'fear' if now['base'] < now['g'] else 'g'}. When does the debt come to rest?"  # above g, no fear can bring a rest
    return d.finish(
        words("Nervous lenders in ", d.place()),
        d.story([], [], "", [], if_positive(when("any", 1, -1), told, words(told, " ", still))),
        d.sliders(order),
        [],
        "the interest rate is i = base + fear × debt" + (", and i = base for savings" if now["debt"] < 0 else ""),
        height=400,
    )


def budget_graph(name: str, now: dict[str, float]) -> Graph:
    """Two columns of the same height: what the government pays in one year, and where the money comes from."""
    numbers = {"G": SPENDING, "T": SPENDING - now["deficit"] * OUTPUT, "B": now["debt"] * OUTPUT, "i": now["i"]}
    rows = ["interest = i B", "ΔB = interest + G − T", "bonds = max(0, ΔB)", "back = max(0, −ΔB)", "paid = max(0, interest)", "earned = max(0, −interest)"]  # fmt: skip
    d = Drawing(_side(name, {i: round(v, 6) for i, v in numbers.items()}, rows))
    letters = ["G", "T", "B", "i"]
    end = d.now("B + ΔB")
    owes = calc("+", end, SMALL)  # below zero, the government has savings
    parts = (
        (0, "G", "spending", BLUE),
        (0, "paid", "interest", ALONG),
        (0, "back", if_positive(owes, "paid back", "left over"), GRAY),
        (1, "T", "taxes", SHIFT),
        (1, "earned", "interest", ALONG),
        (1, "bonds", if_positive(calc("+", d.now("B"), SMALL), "bonds", if_positive(calc("-", end, SMALL), "savings and bonds", "from savings")), GAP),
    )
    under, was_under = {0: 0, 1: 0}, {0: 0, 1: 0}
    for x, letter, *_ in parts:  # each part as it was, behind the column
        d.frame([x], [d.start(letter)], [d.now(letter)], [was_under[x]], [under[x]], width=0.98, visible=if_positive(d.start(letter), True, False))  # fmt: skip
        under[x], was_under[x] = calc("+", under[x], d.now(letter)), calc("+", was_under[x], d.start(letter))
    under = {0: 0, 1: 0}
    top = level(150, calc("*", d.now("G + paid + back"), 1.12))
    for x, letter, text, color in parts:
        tall = d.now(letter)
        d.data.append({"type": "bar", "x": [x], "y": [tall], "base": [under[x]], "width": 0.9, "marker": {"color": color, "line": {"color": "white", "width": 2}}, "hovertemplate": words(text, ": %{y:.4~g} units<extra></extra>")})  # fmt: skip
        middle = calc("+", under[x], calc("/", tall, 2))
        d.note(x, middle, if_positive(calc("-", tall, calc("*", top, 0.045)), words(text, ": ", tenth(tall)), ""), "white", bgcolor="rgba(0,0,0,0)")  # fmt: skip
        under[x] = calc("+", under[x], tall)
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("", range=[-0.55, 1.55], tickvals=[0, 1], ticktext=["money<br>goes out", "money<br>comes in"], showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Units in one year", range=[0, top])
    d.layout["margin"] |= {"r": 20, "b": 58}
    new, own = d.now("ΔB"), d.now("G − T")
    lack = if_positive(
        calc("-", new, SMALL),
        words("Taxes bring ", tenth(d.now("T")), " units, so it has to borrow ", tenth(new), ": "),
        if_positive(calc("-", minus(new), SMALL), words("Taxes bring ", tenth(d.now("T")), " units, so ", if_positive(owes, words("it pays back ", tenth(minus(new)), " units of its debt. "), words(tenth(minus(new)), " units are left over", if_positive(d.now("B"), ", more than all of its debt. ", ". ")))), "Taxes bring just as much, so the debt stays. "),
    )  # fmt: skip
    why = if_positive(
        calc("-", new, SMALL),
        if_positive(
            calc("-", own, SMALL),
            words(tenth(own), " units for the primary deficit, and ", tenth(d.now("interest")), " units for the interest on old debt. "),
            words("the taxes pay for all spending, but not for all of the interest. "),
        ),
        "",
    )  # fmt: skip
    earned = calc("-", minus(d.now("interest")), SMALL)
    saver = words(  # its savings bring interest, and they pay before it borrows
        "The government spends ", tenth(d.now("G")), " units. Taxes bring ", tenth(d.now("T")), " units", if_positive(earned, words(", and its savings bring ", tenth(minus(d.now("interest"))), " units of interest"), ""),
        if_positive(
            calc("-", new, SMALL),
            if_positive(calc("-", end, SMALL), words(", so it uses up its savings and borrows ", tenth(end), " units. "), words(", so it takes ", tenth(new), " units from its savings. ")),
            if_positive(calc("-", minus(new), SMALL), words(", so ", tenth(minus(new)), " units are left over. "), ". This is just enough. "),
        ),
    )  # fmt: skip
    told = words(
        if_positive(calc("-", minus(d.now("B")), SMALL), saver, words("The government needs ", tenth(d.now("G + interest")), " units for spending and interest. ", lack, why)),
        "At the end of the year, it ", if_positive(owes, words("owes ", tenth(end)), words("has savings of ", tenth(minus(end)))), " units.",
    )  # fmt: skip
    still = f"Close the primary deficit: move T to the value of G. {'Does the debt stop growing?' if now['debt'] >= 0 else 'What happens to the savings?'}"  # fmt: skip
    return d.finish(
        words("The budget of the government of ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(letters),
        [],
        "G + i B = T + new bonds",
        height=420,
    )


def units_graph(name: str, now: dict[str, float]) -> Graph:
    """The debt and output in units, and the debt as a part of output. The same years, and two very different pictures."""
    letters, rate = _rate(now, f"min({FULL:g}, B / Y)")
    numbers = {i: now[i] for i in ("debt", "deficit", "g")} | letters
    model = _side(name, numbers | {"B": now["debt"] * OUTPUT, "Y": OUTPUT}, [f"ΔB = {rate} × B + deficit × Y", "ΔY = g × Y", "ratio = B / Y"])  # fmt: skip
    model.limits = model.limits | {"B": (None, None, "")}
    d = Drawing(model)
    order = [*letters, "g", "deficit"]
    n = 30
    years = list(range(n + 1))
    debt, output, ratio = (d.years(n, i) for i in ("B", "Y", "ratio"))
    d.timed = True
    for letter, now_, color in (("Y", output, INK), ("B", debt, ALONG)):
        d.old(years, d.years(n, letter, start=True), now_, color, "year %{x}<br>%{y:,.4~r} units")
    d.line(years, output, INK, "year %{x}<br>output: %{y:,.4~r} units")
    d.line(years, debt, ALONG, "year %{x}<br>debt: %{y:,.4~r} units")
    top = level(3500, calc("*", calc("most", calc("max", output), calc("max", debt)), 1.1))
    d.old(years, d.years(n, "ratio", start=True), ratio, BLUE, "year %{x}<br>debt: %{y:.1%} of output", "2")
    d.line(years, ratio, BLUE, "year %{x}<br>debt: %{y:.1%} of output", panel="2")
    high = level(1.0, calc("*", calc("max", ratio), 1.15))
    least, low = (calc("*", calc("least", 0, calc("min", i)), 1.1) for i in (debt, ratio))  # a government can also have savings
    d.layout["xaxis"] = axis("Year", range=[0, n])
    d.layout["yaxis"] = axis("Units", range=[least, top])
    d.layout["xaxis2"] = axis("Year", range=[0, n], anchor="y2")
    d.layout["yaxis2"] = axis("Debt (percent of output)", range=[low, high], anchor="x2", **PERCENT)
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    d.note(0, top, "output", INK, xanchor="left", yanchor="top", xshift=8, yshift=-3)
    d.note(0, top, "debt", ALONG, xanchor="left", yanchor="top", xshift=8, yshift=-21)
    first, last, end = d.now("B", year=0), calc("last", debt), calc("last", ratio)
    owes, old = calc("-", first, SMALL), d.now("ratio", year=0)
    today = if_positive(owes, words(" Today, its debt is ", _p(old), "."), if_positive(calc("-", minus(first), SMALL), words(" Today, it has savings of ", _p(minus(old)), " of output."), " Today, it owes nothing."))  # fmt: skip
    told = words(
        f"After {n} years, the government owes ", calc("round", last), " units. ",
        if_positive(owes, words("This is ", tenth(calc("/", last, if_positive(owes, first, 1))), " times as much as today. "), ""),
        "Output is ", calc("round", calc("last", output)), " units, so the debt is ", _p(end), " of output.", if_positive(owes, words(" Today, it is ", _p(old), "."), today),
    )  # fmt: skip
    saved = words(f"After {n} years, the government has no debt. It has savings of ", calc("round", minus(last)), " units, or ", _p(minus(end)), " of output.", today)  # fmt: skip
    told = if_positive(minus(last), saved, told)
    still = "Which of the two pictures would a newspaper print? Then move g to zero."
    d.source = "This graph counts in units. The path of pm.debt() leaves out a small step, the division by 1 + g, so its numbers are a little different."  # fmt: skip
    return d.finish(
        words("Two pictures of the same debt in ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(order),
        [],
        "left: units &nbsp; right: the same debt as a part of output",
    )


def gift_graph(name: str, now: dict[str, float], own_rates: bool = True) -> Graph:
    """The government gives today, borrows the coins, and takes them back later with interest."""
    numbers = {"gift": GIFT, "years": 1.0, "i": now["i"] if own_rates else 0.06, "g": now["g"]}  # the tax can wait forever unless i is above g
    d = Drawing(_side(name, numbers, ["tax = gift (1 + i)^years", f"old part = 100 × gift / {OUTPUT:g}", f"new part = 100 × tax / ({OUTPUT:g} × (1 + g)^years)"]))  # fmt: skip
    letters = ["gift", "years", "i", "g"]
    n, tax, gift = d.now("years"), d.now("tax"), d.now("gift")
    wide = calc("*", n, 0.62 / 1.6)
    d.frame([0, n], [d.start("gift"), minus(d.start("tax"))], [gift, minus(tax)], width=calc("*", wide, 1.2))
    d.layout["barmode"] = "overlay"
    for x, y, color, text in ((0, gift, SHIFT, "gift"), (n, minus(tax), ALONG, "tax")):
        d.data.append({"type": "bar", "x": [x], "y": [y], "width": wide, "marker": {"color": color}, "hovertemplate": f"{text}: %{{y:.3~g}} units<extra></extra>"})  # fmt: skip
        up = 1 if text == "gift" else -1
        amount = words("+", tenth(gift)) if up > 0 else words(minus(d.now("tax")))
        d.note(x, y, words("<b>", amount, "</b>"), INK, yanchor="bottom" if up > 0 else "top", yshift=3 * up)
    tall = level(10, calc("*", calc("most", gift, tax), 1.3))
    d.layout["xaxis"] = axis("", range=[calc("*", n, -0.4), calc("*", n, 1.4)], tickvals=[0, n], ticktext=["year 0:<br>the gift", words("year ", n, ":<br>the tax")], showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Money of families (units)", range=[minus(tall), tall], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20, "b": 58}
    lighter = calc("-", d.now("old part"), d.now("new part"))
    weight = if_positive(
        calc("-", calc("size", lighter), 0.004),
        words(if_positive(d.now("g"), " Output grows too: the gift was ", if_positive(minus(d.now("g")), " Output shrinks: the gift was ", " Output does not grow: the gift was ")), _hundredth(d.now("old part")), " percent of output, and the tax is ", _hundredth(d.now("new part")), " percent."),
        words(" The gift and the tax are the same part of output, ", _hundredth(d.now("old part")), " percent."),
    )  # fmt: skip
    waits = if_positive(calc("-", d.now("g − i"), 1e-9), " As long as output grows faster than the interest rate, the government could also wait forever.", if_positive(calc("-", d.now("i − g"), 1e-9), "", " With i = g, the debt of the gift stays the same part of output, so the government could also wait."))
    later = if_positive(calc("-", n, 1), words("After ", n, " years"), "One year later")
    told = words(
        "The government gives families ", gift, " units and borrows them. ", later, ", they pay ", _hundredth(tax), " units more in taxes. A family that puts the ", gift, " units in the bank, at the same interest rate, has ", _hundredth(tax), " units then: exactly enough for the tax.", weight, waits,
    )  # fmt: skip
    still = "Is this family richer than before the gift? Then let the tax wait for 30 years."
    return d.finish(
        words("A gift of the government of ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(letters),
        [],
        "tax = gift × (1 + i)^years",
    )


def _hundredth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


def debt(
    debt: float = 0.5,
    deficit: float = 0.01,
    i: float | None = None,
    g: float | None = None,
    name: str | None = None,
    country: str | None = None,
    other: str | None = None,
) -> Debt | RealDebt:
    """The debt of a government over the years, as a part of the output of its country.

    pm.debt().plot()                          does the debt grow without end?
    pm.debt(i=0.06).plot("forces")            interest, growth, and new borrowing in one year
    pm.debt().plot("starts")                  the same budget with different debts today
    pm.debt().plot("lenders")                 lenders who ask for more when the debt is higher
    pm.debt().plot("budget")                  the coins of one year: where they come from, and where they go
    pm.debt().plot("units")                   the debt in units, and as a part of output
    pm.debt().plot("gift")                    a gift of today is a tax of tomorrow, when i is above g
    pm.debt(country="Jamaica").plot()         the debt of a real government
    pm.debt(country="Kenya").plot("groups")   the same country beside rich and poor countries
    pm.debt().plot("world", country="Ghana")  who pays the most for the debt?

    debt: the debt in year 0, as a part of output. 0.5 is 50 percent.
    deficit: the primary deficit: spending without interest, minus taxes. A minus sign makes it a surplus.
    i: the interest rate, such as 0.04 for 4 percent. This is its number when you write none. Rates are a part of one here, because they multiply the debt.
    g: the growth of output, counted in coins. Without a number, it is 0.05.
    The graph "gift" starts with i = 0.06 when you write neither i nor g.
    country, other: real countries
    """
    if country is not None or other is not None:
        if (debt, deficit, i, g) != (0.5, 0.01, None, None) or country is None:
            raise ValueError('A real government has its own numbers, so write only pm.debt(country="Jamaica").')
        return real_debt(country, other, name)
    numbers = {"debt": debt, "deficit": deficit, "i": 0.04 if i is None else i, "g": 0.05 if g is None else g}
    made = fast(Debt, name or "Islandia", numbers)
    made._own_rates = i is not None or g is not None
    return made
