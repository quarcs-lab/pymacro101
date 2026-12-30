"""Prices and promises in coins: a loan, a government that pays with new coins, and real countries beside both."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro101._data import BANK, PENN, country_name, data
from pymacro101._draw import Drawing
from pymacro101._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro101._look import BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._model import Model, Result
from pymacro101._say import goes, minus, tenth
from pymacro101._steps import both
from pymacro101._table import rounded
from pymacro101._words import near, stored, the
from pymacro101.models._make import fast
from pymacro101.models.countries import _cloud, _find, _points
from pymacro101.models.curvesteps import goods_steps, hole_steps

COINS, PRICE = 100, 2  # the loan and the box of coins, and the price of one unit at the start


class Loan(Model):
    """A loan for one year, in coins and in goods."""

    keywords = ("expected R", "expected π", "π")
    arguments = {"expected R": "real", "expected π": "expected", "π": "inflation"}
    example = "i = R + π"
    meaning = {
        "expected R": "real rate that both sides want",
        "expected π": "inflation that both sides expect",
        "i": "nominal rate of the loan",
        "π": "inflation during the year",
        "R": "real rate of the lender",
        "units back": f"goods that the lender can buy at the end, for {COINS // PRICE} at the start",
    }
    rows = [
        "i = expected R + expected π",
        "R = i − π",
        f"units back = {COINS / PRICE:g} × (1 + i / 100) / (1 + π / 100)",
    ]
    axes = (("π", "R"), ("i", "R"))
    percent = (-50, 1000, "It is a number in percent, from −50 to 1,000.")
    limits = dict.fromkeys(("expected R", "expected π", "π", "i"), percent)
    reach = {"expected R": (-3.0, 8.0), "expected π": (-3.0, 15.0), "π": (-3.0, 15.0), "i": (0.0, 20.0)}
    graphs = {"goods": "_draw_goods", "world": "_draw_world"}
    speak = "level"

    def _draw_goods(self) -> Graph:
        """The real rate for every inflation, and what the lender gives and gets back in goods."""
        for i in ("i", "π", "R"):
            if i not in self._values:
                raise ValueError(f"This graph needs the letters i, π, and R, and the model has no {i}. An example: {self.example}")  # fmt: skip
        d = Drawing(self)
        agreed = "expected π" in self._values
        letters = [i for i in ("expected R", "expected π", "i", "π") if i in self._numbers]
        d.shift = [i for i in letters if i != "π"] + ["equation"]
        i, prices, real = d.now("i"), d.now("π"), d.now("R")
        hoped = calc("-", i, d.now("expected π")) if agreed else d.start("R")
        ends = [-3, level(15, calc("*", prices, 1.1))]
        was, now = ([calc("-", rate, x) for x in ends] for rate in (d.start("i"), i))
        d.old(ends, was, now, BLUE, "inflation: %{x:.3~g} percent<br>real rate: %{y:.3~g} percent")
        d.line(ends, [calc("-", i, x) for x in ends], BLUE, "inflation: %{x:.3~g} percent<br>real rate: %{y:.3~g} percent")  # fmt: skip
        d.line([prices, prices], [hoped, real], GAP, words("change of the real rate: ", tenth(calc("-", real, hoped))), width=6)  # fmt: skip
        first = d.now("expected π") if agreed else d.start("π")
        d.line([first, prices], [hoped, hoped], GAP, width=1.4, dash="dot")
        told = words("inflation: ", first, " percent<br>real rate: ", tenth(hoped), " percent")
        if agreed:  # the place that both people had in mind
            apart = calc("-", calc("+", calc("size", calc("-", prices, first)), calc("size", calc("-", real, hoped))), 0.3)
            d.mark(first, hoped, if_positive(apart, "expected", ""), "bottom left", color=GAP, hover=words("<b>expected</b><br>", told))  # fmt: skip
        else:
            d.old_dot(first, hoped, (prices, real), hover=told)
        d.dot(prices, real, words("R = ", tenth(real)), if_positive(calc("-", 9, prices), "middle right", "bottom left"), hover=words("inflation: ", prices, " percent<br>real rate: ", tenth(real), " percent"))  # fmt: skip
        d.layout["xaxis"] = axis("Inflation, π (percent)", range=ends)
        d.layout["yaxis"] = axis(
            "Real rate of the lender, R (percent)",
            range=[
                level(-12, calc("*", real, 1.1)) if self["R"] >= -11 else calc("*", real, 1.1),
                level(13, calc("*", real, 1.15)),
            ],
        )
        lent = COINS / PRICE

        def buys(rise: object, rate: object = i) -> dict:
            return calc("/", calc("*", calc("+", 100, rate), lent), calc("+", 100, rise))

        bars = [("gives", lent, GRAY), ("gets<br>back", buys(prices), BLUE)]
        olds = [lent, buys(d.start("π"), d.start("i"))]
        if agreed:
            bars.insert(1, ("expects<br>back", buys(d.now("expected π")), GAP))
            olds.insert(1, buys(d.start("expected π"), d.start("i")))
        heights = [b[1] for b in bars]
        d.frame([b[0] for b in bars], olds, heights, panel="2", cliponaxis=False)
        d.layout["barmode"] = "overlay"
        d.data.append(
            {
                "type": "bar",
                "x": [b[0] for b in bars],
                "y": heights,
                "xaxis": "x2",
                "yaxis": "y2",
                "width": 0.62,
                "cliponaxis": False,
                "marker": {"color": [b[2] for b in bars]},
                "text": [words(tenth(h)) for h in heights],
                "textposition": "outside",
                "textfont": {"color": INK},
                "hovertemplate": "the lender %{x}: %{y:.1f} units<extra></extra>",
            }
        )
        if self._as_taught():
            goods_steps(d)
        d.layout["xaxis2"] = axis("The lender ...", anchor="y2", showgrid=False, tickangle=0)
        d.layout["yaxis2"] = axis("Units of goods", range=[0, level(1.25 * lent, calc("*", calc("most", *heights[-2:]), 1.12))], anchor="x2")  # fmt: skip
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        told = words(f"The lender gives {COINS} coins, which buy {lent:g} units, and gets back ", calc("+", 100, i), " coins. ", if_positive(calc("size", prices), words("Prices ", _rise(prices), ", so they buy "), "Prices stand still, so they buy "), tenth(buys(prices)), " units.")  # fmt: skip
        if agreed:
            more = calc("-", prices, d.now("expected π"))
            told = words(told, " ", if_positive(
                calc("-", more, 0.001),
                words("Inflation is higher than expected, so the lender gets less than agreed, and the borrower wins."),
                if_positive(calc("-", minus(more), 0.001), "Inflation is lower than expected, so the lender gets more than agreed, and the borrower loses.", "Inflation is as expected, so both sides get what they agreed on."),
            ))  # fmt: skip
        told = words(told, if_positive(calc("-", minus(i), 0.001), " The rate of the loan is below zero. A box keeps all coins, so hardly anybody would lend like this.", ""))
        hoped = float(self["expected π"]) if agreed else 2.0
        high = 7 if hoped <= 5 else round(hoped + 5)  # an inflation that nobody expects
        still = f"Prices rise by surprise: move π to {high}. Who is happy at the end of the year?" if self["π"] < high - 2 and high <= 15 else ""
        tell = [goes(d, "the real rate of the lender", tenth(real), tenth(d.start("R")), " percent")]
        return d.finish(
            words("One loan in ", d.place(), ", in coins and in goods"),
            d.story([], letters, still, [], told, tell),
            d.sliders(letters),
            [*(d.equation("i") if agreed and "i" not in self._numbers else []), *d.equation("R")],
            "nominal rate ≈ real rate + inflation: i = R + π, a short cut for low numbers",
        )

    def _draw_world(self, country: str = "Türkiye") -> Graph:
        """Interest on savings and inflation in twelve real countries."""
        return interest_world(self, country)


def _rise(x: object) -> dict:
    moves = if_positive(x, words("rise by ", tenth(x), " percent"), words("fall by ", tenth(minus(x)), " percent"))
    return if_positive(calc("-", calc("size", x), 0.05), moves, "stand still")


def loan(
    real: float = 2,
    expected: float = 2,
    inflation: float = 2,
    name: str = "Islandia",
    country: str | None = None,
) -> Loan | RealSavings:
    """A loan of 100 coins for one year: pm.loan().plot()

    pm.loan().change(inflation=7).plot()              prices rise by surprise
    pm.loan(expected=7, inflation=7).plot()           both sides expected it
    pm.loan(country="Türkiye").plot()                  savings in a real bank, year by year
    pm.loan().plot("world")                           interest and inflation in twelve countries

    real: the real rate that lender and borrower agree on, in percent
    expected: the inflation that both of them expect. The nominal rate is i = real + expected.
    inflation: the inflation that comes
        The real rate R = i − inflation is a short cut that is close when the numbers are low. The goods that the lender
        gets back are exact.
    country: one of the twelve countries of pm.data("interest"). It comes without the other numbers.
    """
    if country is not None:
        if (real, expected, inflation) != (2, 2, 2):
            raise ValueError('A real country comes alone: pm.loan(country="Türkiye").')
        return real_savings(country)
    return fast(Loan, name, {"expected R": real, "expected π": expected, "π": inflation})


class Budget(Model):
    """A government pays a part of its bills with new coins."""

    keywords = ("G", "T", "ΔB", "V", "output growth")
    arguments = {"ΔB": "loans", "output growth": "output"}
    positive = ("V",)
    example = "G = T + ΔB + ΔM"
    meaning = {
        "G": "all that the government pays, also pensions, percent of output",
        "T": "taxes, percent of output",
        "ΔB": "new loans, percent of output",
        "V": "how often a coin is spent in a year",
        "output growth": "growth of output, percent a year",
        "ΔM": "paid with new coins, percent of output",
        "new coins": "new ones among every 100 coins",
        "money growth": "growth of money, percent a year",
        "π": "inflation",
    }
    rows = [
        "ΔM = G − T − ΔB",
        "new coins = V × ΔM",
        "money growth = 100 × new coins / (100 − new coins)",
        "π = 100 × (100 + money growth) / (100 + output growth) − 100",
    ]
    axes = (("T", "π"), ("G", "π"), ("ΔB", "π"), ("T", "ΔM"))
    limits = {
        "G": (0, 100, "It is a part of output in percent, from 0 to 100."),
        "T": (0, 100, "It is a part of output in percent, from 0 to 100."),
        "ΔB": (-100, 100, "It is a part of output in percent, from −100 to 100."),
        "output growth": (-50, 1000, "It is a growth rate in percent a year, from −50 to 1,000."),
    }
    reach = {"G": (10.0, 40.0), "T": (0.0, 30.0), "ΔB": (0.0, 15.0), "V": (1.0, 8.0), "output growth": (-5.0, 10.0)}
    graphs = {"inflation": "_draw_inflation"}
    speak = "level"

    def _solve(self) -> None:
        n, hole = self._numbers, None
        if {"G", "T", "ΔB", "V"} <= set(n):
            hole = n["G"] - n["T"] - n["ΔB"]
        if hole is not None and hole * n["V"] >= 100:
            raise ValueError(f"When a coin is spent {n['V']:g} times a year, new coins can pay for less than {100 / n['V']:.3g} percent of output. Here they have to pay for {hole:g} percent.")  # fmt: skip
        super()._solve()

    def _plot(self, graph: str | None, x: str | None, y: str | list[str] | None) -> Graph:
        """A curve of the student ends at the limit: new coins cannot be 100 of every 100 coins, or more."""
        made = super()._plot(graph, x, y)
        if (x is None and y is None) or not self._as_taught():
            return made
        others = ["call", "sqrt", [["-", 100, "new coins"]]]  # no number when there are no other coins
        for engine in {id(e): e for e in (made._engine, made._before) if e is not None}.values():
            for step in engine.steps:
                if step.get("set") == "money growth":
                    step["to"] = ["*", step["to"], ["/", others, others]]
            engine._memory.clear()
        p = made._picture
        if p.steps is not None and p.steps["free"][-1] in ("π", "money growth"):
            order = [i for r in p.steps["rounds"] for i in r["letters"]]
            left = [{"$": "value", "of": ["-", 100 - 1e-6, "new coins"], "start": order[k:]} for k in range(1, len(order) + 1)]
            p.steps["able"] = both(*left)  # an answer now, and also after each single change on the way
            p.steps["why"] = "With these numbers, or on the way to them, new coins cannot pay for so much. So there are no steps here."
            low, high = p.layout["yaxis"]["range"]
            here = {"$": "value", "of": p.steps["free"][-1]}
            p.layout["yaxis"]["range"] = [if_positive(left[-1], end, other) for end, other in ((low, -50), (calc("least", high, calc("most", 500, calc("*", here, 1.15))), 500))]
        return made

    def _draw_inflation(self) -> Graph:
        """Inflation for every hole in the budget, and who pays for the spending."""
        for i in ("G", "T", "ΔB", "ΔM", "V", "output growth"):
            if i not in self._values:
                raise ValueError(f"This graph needs a line for {i} ({self.__class__.meaning[i]}).")
        d = Drawing(self)
        letters = [i for i in ("G", "T", "ΔB", "V", "output growth") if i in self._numbers]
        d.shift = [i for i in ("V", "output growth") if i in self._numbers] + ["equation"]
        hole = d.now("ΔM")
        most = calc("/", 100, d.now("V"))
        can = calc("-", most, calc("+", hole, 1e-9))  # positive when new coins can do it

        def rises(share: object, **more) -> dict:
            speed, growth = d.now("V", **more), d.now("output growth", **more)
            old = calc(
                "*", calc("most", calc("-", 100, calc("*", share, speed)), 1e-6), calc("+", 1, calc("/", growth, 100))
            )
            return calc("-", calc("/", 10000, old), 100)

        left = calc("least", -2, calc("-", calc("least", hole, d.start("ΔM")), 2))  # below zero, the government takes coins out

        def curve(**more) -> tuple[dict, dict]:
            end = calc("*", calc("/", 100, d.now("V", **more)), 0.985)
            x = d.sweep("part", left, end, "part", 150, even=True)
            return x, rises(x, **more)

        d.old(*curve(start=True), curve(), BLUE, "new coins pay for %{x:.3~g} percent of output<br>inflation: %{y:.3~g} percent")  # fmt: skip
        was_most = calc("/", 100, d.start("V"))
        d.old([was_most] * 2, [0.1, 100000], ([most] * 2, [0.1, 100000]), GAP, words("the limit: ", tenth(was_most), " percent"), width=1.6)  # fmt: skip
        d.line(*curve(), BLUE, "new coins pay for %{x:.3~g} percent of output<br>inflation: %{y:.3~g} percent")
        d.line([most, most], [0.1, 100000], GAP, words("the limit: ", tenth(most), " percent"), width=1.6, dash="dot")
        now = rises(hole)
        d.old_dot(d.start("ΔM"), rises(d.start("ΔM"), start=True), (hole, now))
        d.dot(hole, now, words("π = ", tenth(now)), if_positive(calc("-", hole, 2), "middle left", "middle right"), hover=words("new coins pay for ", tenth(hole), " percent<br>inflation: ", tenth(now), " percent"), visible=if_positive(can, True, False))  # fmt: skip
        wide = level(30, calc("*", calc("most", most, was_most), 1.1))
        d.layout["xaxis"] = axis("Paid with new coins (percent of output)", range=[left, wide])  # fmt: skip
        d.layout["yaxis"] = axis("Inflation, π (percent a year)", range=[calc("least", -20, calc("*", now, 1.4)), 500])  # fmt: skip
        d.note(most, 480, " limit", GAP, xanchor="left", xshift=2)
        below, was_below = 0, 0
        for i, *_ in ((i, 0) for i in ("T", "ΔB", "ΔM")):  # each part as it was, behind the column
            part, was = calc("most", d.now(i), 0), calc("most", d.start(i), 0)
            d.frame(["spending"], [was], [part], [was_below], [below], width=0.62, panel="2", visible=if_positive(was, True, False))  # fmt: skip
            below, was_below = calc("+", below, part), calc("+", was_below, was)
        below = 0
        for i, color, said in (("T", GRAY, "taxes"), ("ΔB", QUIET, "loans"), ("ΔM", GAP, "new coins")):
            part = calc("most", d.now(i), 0)
            d.data.append(
                {
                    "type": "bar",
                    "x": ["spending"],
                    "base": [below],
                    "y": [part],
                    "xaxis": "x2",
                    "yaxis": "y2",
                    "width": 0.5,
                    "marker": {"color": color, "line": {"color": "white", "width": 1.5}},
                    "hovertemplate": f"{said}: %{{y:.3~g}} percent of output<extra></extra>",
                }
            )
            d.note("spending", calc("+", below, calc("*", part, 0.5)), if_positive(calc("-", part, 0.9), words(f"{said}: ", part), ""), color, "2", xanchor="left", xshift=50)  # fmt: skip
            below = calc("+", below, part)
        over = calc("-", below, calc("+", d.now("G"), 1e-9))  # the column is higher than the spending: some coins do another thing
        back = [if_positive(calc("-", minus(d.now(i)), 1e-9), words(f"<br>{said}: ", tenth(minus(d.now(i)))), "") for i, said in (("ΔM", "taken out of use"), ("ΔB", "loans paid back"))]  # fmt: skip
        d.layout["shapes"] = [
            {"type": "rect", "xref": "x2", "yref": "y2", "x0": -0.25, "x1": 0.25, "y0": d.now("G"), "y1": below}
            | {"line": {"color": INK, "width": 1.6, "dash": "dot"}, "fillcolor": "rgba(255,255,255,0.55)", "visible": if_positive(over, True, False)}
        ]
        d.note("spending", below, if_positive(over, words("spending: ", d.now("G"), *back), ""), INK, "2", xanchor="center", yanchor="bottom", yshift=3)  # fmt: skip
        d.layout["barmode"] = "overlay"
        if self._as_taught():
            hole_steps(d, rises)
        d.layout["xaxis2"] = axis("How the government pays", anchor="y2", showgrid=False, range=[-0.6, 1.1], showticklabels=False)  # fmt: skip
        d.layout["yaxis2"] = axis("Percent of output", range=[0, level(30, calc("most", calc("*", d.now("G"), 1.1), if_positive(over, calc("*", below, 1.25), 0)))], anchor="x2")
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        box = calc("/", COINS / PRICE * 100, calc("+", 100, now))
        needs = words("The government spends ", d.now("G"), " percent of output. ", if_positive(calc("-", hole, 1e-9), words("New coins pay for ", tenth(hole), " percent. "), if_positive(calc("+", hole, 1e-9), "It needs no new coins. ", words("Taxes and new loans bring in ", tenth(calc("+", d.now("T"), d.now("ΔB"))), " percent. In this model, the government takes the rest of these coins out of use. "))))  # fmt: skip
        flat = calc("-", 0.05, calc("size", now))  # positive when prices stand still
        works = words("So ", tenth(calc("*", hole, d.now("V"))), " of every 100 coins are new", if_positive(calc("-", -0.05, now), ". But output grows faster than money, so prices ", if_positive(flat, ". Money and output grow equally fast, so prices ", ", and prices ")), _rise(now), f". A box with {COINS} coins could buy {COINS / PRICE:g} units, and a year later it can buy ", tenth(box), ".")  # fmt: skip
        works = words(works, if_positive(calc("-", now, 500), " The point is above the picture.", ""))
        growth, up = d.now("output growth"), calc("-", now, 0.05)
        less = words(if_positive(both(up, minus(growth)), "There are fewer coins, but output shrinks more, so prices ", if_positive(both(flat, minus(growth)), "There are fewer coins, but also fewer goods, so prices ", "There are fewer coins, and prices ")), _rise(now), ".")
        same = words("The number of coins stays the same, ", if_positive(growth, "and the island makes more goods, so prices ", if_positive(minus(growth), "and the island makes fewer goods, so prices ", "and so does output, so prices ")), _rise(now), ".")
        works = if_positive(calc("-", hole, 1e-9), works, if_positive(calc("+", hole, 1e-9), same, less))
        fails = words("But each coin is spent ", d.now("V"), " times a year, so new coins can pay for less than ", tenth(most), " percent. No inflation is high enough for this.")  # fmt: skip
        still = (
            "Taxes bring in less: move T from 15 to 10. The hole is then twice as large. Is inflation twice as high?"
        )
        old = rises(d.start("ΔM"), start=True)
        tell = [if_positive(can, goes(d, "inflation", tenth(now), tenth(old), " percent"), "there is no answer")]
        return d.finish(
            words("New coins and inflation in ", d.place()),
            d.story([], letters, still if (self["G"], self["T"], self["ΔB"]) == (20, 15, 0) else "", [], words(needs, if_positive(can, works, fails)), tell),
            d.sliders(letters),
            d.equation("ΔM"),
            "spending = taxes + new loans + new coins: G = T + ΔB + ΔM",
            ratio="offer",
        )  # fmt: skip


def budget(
    G: float = 20, T: float = 15, loans: float = 0, V: float = 4, output: float = 3, name: str = "Islandia"
) -> Budget:
    """A government that pays with new coins: pm.budget().plot()

    pm.budget(loans=5)                      another country lends the missing part
    pm.budget().change(T=10).plot()         taxes bring in less, and new coins have to pay for more

    G, T, loans: spending, taxes, and new loans, in percent of output. New coins pay for the rest.
    V: how often a coin is spent in a year
    output: growth of output, in percent a year
    """
    return fast(Budget, name, {"G": G, "T": T, "ΔB": loans, "V": V, "output growth": output})


# Real countries -------------------------------------------------------------------------------------

FIRST, LAST = 1980, 2024
AVERAGE = 2002  # the first year of the averages of interest and inflation


class _Real(Model):
    """Numbers of the past. Nothing in them can change, so only the graph and the table work."""

    speak = "level"
    meaning = {"me": "the country", "same": "the country"}
    graphs = {"path": "_draw_path"}
    country = ""
    other: str | None = None
    advice = ""

    def _nothing(self, *_args, **_values):
        raise ValueError(f"These are real numbers of the past, so nothing can change here. {self.advice}")

    change = predict = simulate = check = compare = equations = steps = python = _nothing


def _short(x: float) -> float | None:
    """A number for a graph, with as many digits as a reader needs."""
    return None if pd.isna(x) else near(x, 1 if abs(x) < 1000 else 0)


class RealPrices(_Real):
    """The growth of money and inflation of a real country, year by year."""

    advice = 'For a model with sliders, write pm.money().plot(). For another country, write pm.money(country="Brazil").'

    @property
    def data(self) -> pd.DataFrame:
        """Money and prices of each year with data."""
        table = pd.DataFrame({"growth of money": _wide("money_growth")[self.country], "inflation": _wide("inflation")[self.country]})  # fmt: skip
        if self.other:
            table[f"inflation, {self.other}"] = _wide("inflation")[self.other]
        table = table.dropna(how="all")
        table.index = pd.Index([str(i) for i in table.index], name="year")
        return table

    def solve(self) -> Result:
        return Result(f"{self.name}: money and prices, percent a year", rounded(self.data, 1), self.plot)

    def _draw_path(self) -> Graph:
        prices, money = _wide("inflation"), _wide("money_growth")
        names, years = list(prices.columns), list(range(FIRST, LAST + 1))
        d = Drawing(self, year=int(prices[self.country].idxmax()) - FIRST)
        me = d.now("me")
        output = data("output").pivot(index="year", columns="country", values="output").pct_change(fill_method=None)
        output = output.reindex(index=years, columns=names)
        model = 100 * ((1 + money / 100) / (1 + output) - 1)
        speed = 100 * ((1 + prices / 100) / (1 + model / 100) - 1)

        def rows(t: pd.DataFrame, low: float | None = None) -> list:
            return [[None if low is not None and (v is None or v < low) else v for v in map(_short, t[i])] for i in names]  # fmt: skip

        def told(name: str, t: pd.DataFrame) -> tuple[dict, dict]:
            """The value of the year of the clock, and 1 when the data have one."""
            has = d.table(f"has {name}", [[int(not pd.isna(v)) for v in t[i]] for i in names])
            value = d.table(f"all {name}", [[0 if v is None else v for v in map(_short, t[i])] for i in names])
            return pick(CLOCK, pick(me, value)), pick(CLOCK, pick(me, has))

        if self.other:
            theirs = [None if v is None or v < 1 else v for v in map(_short, prices[self.other])]
            d.line(years, theirs, GRAY, f"{self.other}, %{{x}}<br>prices: %{{y:,}} percent")
        blue, black = pick(me, d.table("money", rows(money, 1))), pick(me, d.table("prices", rows(prices, 1)))
        d.line(years, blue, SHIFT, words(NAME, ", %{x}<br>money: %{y:,} percent"))
        d.line(years, black, INK, words(NAME, ", %{x}<br>prices: %{y:,} percent"))
        (p, has_p), (m, has_m) = told("prices", prices), told("money", money)
        (x, has_x), (v, _) = (
            told("model", model),
            told("speed", np.sign(speed.where(speed.abs() > 10, 0)).where(speed.notna())),
        )
        now = calc("+", CLOCK, FIRST)
        d.line([now, now], [1, 30000], QUIET, width=1, dash="dot")
        for value, has, color in ((m, has_m, SHIFT), (p, has_p, INK)):
            d.dot(now, value, color=color, visible=if_positive(calc("*", has, calc("-", value, 0.999)), True, False))
        d.layout["xaxis"] = axis("Year", range=[FIRST - 1, LAST + 1])
        d.layout["yaxis"] = axis("Growth (percent a year)", range=[0, 400])
        d.layout["margin"] |= {"r": 24}
        d.layout["showlegend"] = False
        for k, (word, color) in enumerate([("money", SHIFT), ("prices", INK)] + ([(f"prices in {the(self.other)}", GRAY)] if self.other else [])):  # fmt: skip
            d.layout["annotations"].append({"x": 1, "y": 1, "xref": "paper", "yref": "paper", "text": f"<b>{word}</b>", "showarrow": False, "font": {"color": color}, "xanchor": "right", "yanchor": "top", "yshift": -20 * k})  # fmt: skip
        gap = words("the data have no numbers for ", THE_NAME, ".")
        grew = if_positive(has_m, words("money ", _grew(m), ", and "), "")
        first = words("In ", pick(CLOCK, [str(y) for y in years]), ", ", if_positive(has_p, words(grew, "prices ", _rose(p), " in ", THE_NAME, "."), gap))  # fmt: skip
        faster = if_positive(v, "Inflation was higher than this. Perhaps people spent their money faster, so V went up.", if_positive(minus(v), "Inflation was lower than this. Perhaps people kept their money longer, so V went down.", "This is close to what happened."))  # fmt: skip
        wild = calc("-", calc("most", calc("size", m), calc("size", p)), 50)  # then the months between the two numbers matter
        faster = words(faster, if_positive(wild, words(if_positive(calc("size", v), " Or a", " A"), " part of the difference is only timing: money is counted in December, and prices over the whole year."), ""))
        second = if_positive(calc("*", has_x, has_p), words(" With a fixed V, prices ", _would(x), ". ", faster), "")
        still = " Press Play, or move the year. Do prices follow money?"
        d.source = f"Years below 1 percent are not in the picture. Money is counted at the end of the year, and prices are averages of the year. A jump of money can also come from a new way to count it. Data: {BANK}; {PENN}"  # fmt: skip
        here = [{"name": i, "the": the(i), "numbers": {"me": float(n)}} for n, i in enumerate(names) if i != self.other]
        return d.finish(
            words("Money and prices in ", THE_NAME, f", and prices in {the(self.other)}" if self.other else ""),
            d.story([], [], "", [], words(first, second, still)),
            [],
            [],
            "the model: inflation = growth of money − growth of output, when V stays the same",
            places={"label": "Find a country", "stays": True, "list": here},
            clock={"last": LAST - FIRST, "zero": FIRST, "unit": "", "pace": 450},
            ratio="on",
        )


def _by(x: object) -> dict:
    return words(calc("/", calc("round", calc("*", calc("size", x), 10)), 10), " percent")


def _grew(x: object) -> dict:
    return if_positive(x, words("grew by ", _by(x)), words("fell by ", _by(x)))


def _rose(x: object) -> dict:
    return if_positive(x, words("rose by ", _by(x)), words("fell by ", _by(x)))


def _would(x: object) -> dict:
    return if_positive(x, words("would rise by ", _by(x)), words("would fall by ", _by(x)))


def _wide(column: str) -> pd.DataFrame:
    """One column for each country with at least 25 years of inflation, from 1980 on."""
    prices = data("world bank").rename(columns={"iso3": "code"})
    kept = prices.dropna(subset=["inflation"]).groupby("country").size()
    names = sorted(kept[kept >= 25].index)
    table = prices if column == "inflation" else data("money")
    if column == "money_growth":  # also years without inflation
        table = pd.concat([data("money"), prices.dropna(subset=["money_growth"])]).drop_duplicates(["country", "year"])
    return table.pivot(index="year", columns="country", values=column).reindex(index=range(FIRST, LAST + 1), columns=names)  # fmt: skip


def _made(kind: type[_Real], country: str, names: list[str]) -> _Real:
    made = fast(kind, country, {"me": names.index(country)}, ["same = me"])
    made.country = country
    return made


def real_prices(country: str, other: str | None = None) -> RealPrices:
    names = list(_wide("inflation").columns)
    every = data("world bank").drop_duplicates("country")

    def find(name: str) -> str:
        found = country_name(name, every.country, every.iso3, "world bank")
        if found not in names:
            raise ValueError(
                f"The data have fewer than 25 years of inflation for {the(found)}. Choose another country."
            )
        return found

    made = _made(RealPrices, find(country), names)
    if other is not None:
        made.other = find(other)
        if made.other == made.country:
            raise ValueError(f"Both countries are {the(made.country)}. Write another name for `other`.")
    return made


class RealSavings(_Real):
    """What banks of a real country pay on savings, and inflation, year by year."""

    advice = 'For a model with sliders, write pm.loan().plot(). For another country, write pm.loan(country="Japan").'

    @property
    def data(self) -> pd.DataFrame:
        """Interest, inflation, and the change of what the savings can buy after one year."""
        d = data("interest")
        d = d[d.country == self.country]
        gain = 100 * ((1 + d.deposit_rate / 100) / (1 + d.inflation / 100) - 1)
        table = pd.DataFrame({"interest": d.deposit_rate, "inflation": d.inflation, "savings can buy": gain})
        table.index = pd.Index([str(i) for i in d.year], name="year")
        return table

    def solve(self) -> Result:
        return Result(f"{self.name}: interest on savings and inflation, percent a year", rounded(self.data, 1), self.plot)

    def _draw_path(self) -> Graph:
        every = data("interest")
        rate, prices = (every.pivot(index="year", columns="country", values=c) for c in ("deposit_rate", "inflation"))
        names, years = list(rate.columns), [int(t) for t in rate.index]
        worst = self.data["savings can buy"].idxmin()
        d = Drawing(self, year=int(worst) - years[0])
        me = d.now("me")
        lines = [pick(me, d.table(n, [[_short(v) for v in t[i]] for i in names])) for n, t in (("rate", rate), ("prices", prices))]  # fmt: skip
        d.line(years, lines[1], INK, words(NAME, ", %{x}<br>prices: %{y} percent"))
        d.line(years, lines[0], BLUE, words(NAME, ", %{x}<br>interest: %{y} percent"))
        full = [pick(CLOCK, pick(me, d.table(f"all {n}", [[0 if pd.isna(v) else stored(v, 4) for v in t[i]] for i in names]))) for n, t in (("rate", rate), ("prices", prices))]  # fmt: skip
        has = pick(CLOCK, pick(me, d.table("has", [[int(not pd.isna(v)) for v in rate[i]] for i in names])))
        there, now = if_positive(has, True, False), calc("+", CLOCK, years[0])
        d.line([now, now], full, GAP, width=6, visible=there)
        d.dot(now, full[1], color=INK, visible=there)
        d.dot(now, full[0], color=BLUE, visible=there)
        for k, (word, color) in enumerate((("prices", INK), ("interest on savings", BLUE))):
            d.layout["annotations"].append({"x": 1, "y": 1, "xref": "paper", "yref": "paper", "text": f"<b>{word}</b>", "showarrow": False, "font": {"color": color}, "xanchor": "right", "yanchor": "top", "yshift": -20 * k})  # fmt: skip
        high = pick(me, [round(float(max(8, 1.12 * max(rate[i].max(), prices[i].max()))), 1) for i in names])
        low = pick(me, [round(float(min(0, 1.3 * prices[i].min())), 1) for i in names])
        d.layout["xaxis"] = axis("Year", range=[years[0] - 1, years[-1] + 1])
        d.layout["yaxis"] = axis("Percent a year", range=[low, high])
        d.layout["margin"] |= {"r": 24}
        gain = calc("*", calc("-", calc("/", calc("+", 100, full[0]), calc("+", 100, full[1])), 1), 100)
        less = if_positive(gain, words(tenth(gain), " percent more"), words(tenth(minus(gain)), " percent less"))
        first = words("In ", pick(CLOCK, [str(y) for y in years]), ", ", if_positive(has, words("a bank in ", THE_NAME, " paid ", tenth(full[0]), " percent on savings, and prices ", _rose(full[1]), ". After one year, the savings could buy ", less, "."), "the data have no interest rate for this country."), " Press Play. In which years do savers lose?")  # fmt: skip
        d.source = f"Interest is the usual rate on deposits. The thick bar is a short cut, the real rate R = i − π. It is close when both numbers are low, and too long when inflation is very high. Data: {BANK}"
        here = [{"name": i, "the": the(i), "numbers": {"me": float(n)}} for n, i in enumerate(names)]
        return d.finish(
            words("Savings in a bank in ", THE_NAME),
            d.story([], [], "", [], first),
            [],
            [],
            "after one year, savings can buy (1 + i / 100) / (1 + π / 100) times as much",
            places={"label": "Find a country", "stays": True, "list": here},
            clock={"last": years[-1] - years[0], "zero": years[0], "unit": "", "pace": 450},
        )


def real_savings(country: str) -> RealSavings:
    d = data("interest").drop_duplicates("country")
    names = sorted(d.country)
    try:
        found = country_name(country, d.country, d.code, "interest")
    except ValueError:
        raise ValueError(f"The library has the interest on savings for {len(names)} countries: {', '.join(names)}.") from None  # fmt: skip
    return _made(RealSavings, found, names)


def interest_world(model: Model, country: str) -> Graph:
    """Interest on savings and inflation, as averages of many years, in twelve countries."""
    d = data("interest")
    t = d[d.year >= AVERAGE].groupby("country")[["deposit_rate", "inflation"]].mean()
    names = list(t.index)
    real_savings(country)  # says in plain words when the country is not here
    me = _find(country, names, "interest")
    start = model["expected R"] if "expected R" in model._letters() else 2.0
    w, d, places = _cloud(me, names, {"R": start}, 0)
    w.name = w.place = me
    xs, ys = (d.table(i, [stored(v) for v in t[c]]) for i, c in (("x", "inflation"), ("y", "deposit_rate")))
    ends = [-2, 27]
    before = d.old(ends, [calc("+", x, d.start("R")) for x in ends], [calc("+", x, d.now("R")) for x in ends], INK)
    d.line(ends, [calc("+", x, d.now("R")) for x in ends], INK, width=2)
    up = calc("-", d.now("R"), d.start("R"))  # each name stands on the side without the other line
    for name_, rate, side in (("the model", d.now("R"), up), ("before", d.start("R"), minus(up))):
        at = if_positive(side, 12, 22)
        spot = (at, calc("+", at, rate), name_, INK)
        where = {"xanchor": if_positive(side, "right", "left"), "yanchor": if_positive(side, "bottom", "top"), "xshift": if_positive(side, -8, 8)}  # fmt: skip
        d.note(*spot, **where) if name_ != "before" else d.old_name(before, *spot, **where)
    x, y = _points(d, xs, ys, names, "inflation", "interest on savings")
    d.layout["xaxis"] = axis("Inflation (percent a year)", range=ends)
    d.layout["yaxis"] = axis("Interest on savings (percent a year)", range=[-4, 30])
    d.layout["margin"] |= {"r": 24}
    below = calc("sum", calc("above", calc("+", xs, d.now("R")), ys))
    first = words("Averages since ", str(AVERAGE), ". In ", THE_NAME, ", prices rose by ", tenth(x), " percent a year, and banks paid ", tenth(y), " percent. With a real rate of ", d.now("R"), " percent, ", below, f" of {len(names)} countries are below the line.")  # fmt: skip
    still = "Move R to 0. In how many countries did banks pay less than inflation?"
    d.source = f"Averages from {AVERAGE} to {LAST}, and to 2017 for Japan. Data: {BANK}"
    return d.finish(
        f"Interest and inflation in {len(names)} countries",
        d.story([], ["R"], still, [], first),
        d.sliders(["R"]),
        [],
        "the model: nominal rate ≈ real rate + inflation, i = R + π",
        places=places,
        height=470,
    )
