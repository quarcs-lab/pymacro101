"""Models of good and bad years: spending, policy, inflation, and shocks. All rates are in percent: 2 is 2 percent."""

from __future__ import annotations

import copy
import re

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing, diamond
from pymacro101._equations import ALWAYS
from pymacro101._live import CLOCK, Engine, Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, INK, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import minus, output, tenth, total
from pymacro101._words import typed
from pymacro101.models._make import fast
from pymacro101.models.bank import EXPECTED, ZERO, filled_graph, late_graph, room_graph, strict_graph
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
    RealPolicy,
    RealSpending,
    cuts_world,
    rates_countries,
    real_basket,
    real_policy,
    real_spending,
    spending_world,
)
from pymacro101.models.crosssteps import policy_steps, spending_steps
from pymacro101.models.pathsteps import inflation_path_steps
from pymacro101.models.prices import busy_graph, firms_graph, lines_graph, plans_graph, rate_graph, trust_graph
from pymacro101.models.realprices import inflation_wave, prices_line
from pymacro101.models.realshocks import shocks_world
from pymacro101.models.shocks import (
    FUEL,
    TOURISTS,
    banks_graph,
    bills_graph,
    loop_graph,
    rate_path_graph,
    rule_graph,
)
from pymacro101.models.shocksteps import shock_steps

X = "Output gap, x (percent)"
STAR = "#0f8a6d"
TURNS = "The line turns: with a large b, people answer more to the interest rate."


PROJECTS_ONLY = 'This row of projects belongs to b = 2 and r = 2, and to a real rate from 0 to 5 percent. Write pm.spending().plot("projects").'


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
        for m in (self, self._before or self):  # each point of interest stops one project, as in this equation only
            if (m._numbers.get("b", 2), m._numbers.get("r", 2)) != (2, 2) or not 0 <= m._numbers.get("R", 2) <= 5:
                raise ValueError(PROJECTS_ONLY)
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
        """Estimates of the change of consumption and of investment in many countries, year by year."""
        return spending_world(country)

    def _draw_rates(self, country: str = "Kenya") -> Graph:
        """Real interest rates and investment in real countries."""
        return rates_countries(country)


class spending_curve:
    """The parts that the graphs of spending and of policy share."""

    def __init__(self, d: Drawing, rate: str, low: float = -2.0, high: float = 8.0, solved: bool = False):
        self.d, self.rate, self.solved = d, rate, solved
        letters = d.needs("x")
        inputs = d.needs(rate)
        d.shift = [i for i in letters if i not in inputs] + ["equation"]
        # x for every real rate: the equation of x, with the rate as a free letter
        rules = [x for x in d.lines if x.left == eq.Name("x") and x.right is not None]
        self.x = next((x for x in rules if not x.is_number), rules[0])
        if self.solved:  # i = ?  Everything can move the rate, and only the numbers of the equation move the line
            inputs, letters = [], d.needs(eq.text(self.x.right))
            inside = eq.letters_in(self.x.right)
            d.shift = [i for i in letters if i in inside] + ["equation"]
        self.along, self.letters = inputs, [i for i in d.now_numbers if i in letters and i != "x"]
        self.low = calc("least", low, calc("-", calc("least", d.now(rate), d.start(rate)), 0.5))  # both points stay on the line
        self.high = calc("most", high, calc("+", calc("most", d.now(rate), d.start(rate)), 0.5))

    def gap(self, rate: object, **more) -> dict:
        return {"$": "value", "of": eq.plain(self.x.right), "at": {self.rate + "": rate}, **more}

    def draw(self, bank: tuple | None = None) -> None:
        """The line of spending, and with `bank` also the flat line of the central bank between these two ends."""
        d, r = self.d, self.rate
        tree = eq.plain(self.x.right)

        def line(**more):
            return {"$": "sweep", "x": r, "from": self.low, "to": self.high, "n": 60, "even": True, "of": tree, **more}

        def rates():
            return {"$": "sweep", "x": r, "from": self.low, "to": self.high, "n": 60, "even": True, "of": r}

        hover = "x = %{x:.3~g}<br>real rate = %{y:.3~g}"
        before = d.old(line(start=True), rates(), (line(), rates()), BLUE, hover, visible=when(d.shift, True, False))
        d.line(line(), rates(), BLUE, hover)
        old_rate, new_rate = d.start(r), d.now(r)
        if bank:
            hover = "the central bank: R = %{y:.3~g}"
            self.bank_before = d.old(list(bank), [old_rate] * 2, [new_rate] * 2, INK, hover)
            d.line(list(bank), [new_rate] * 2, INK, hover, width=2.2)
        # first the line moves at the old rate, and then the point moves along the new line: a shock, and an answer
        shocked = self.gap(old_rate)
        with d.part("was"):
            d.arrow([d.start("x"), shocked], [old_rate, old_rate], SHIFT, 1, visible=when(d.shift, True, False))
            moved = True if self.solved else when(self.along, True, False)
            d.arrow([shocked, d.now("x")], [old_rate, new_rate], ALONG, 1, visible=moved)
            d.old_dot(d.start("x"), old_rate, (d.now("x"), new_rate), hover=words("x = ", d.start("x"), "<br>real rate = ", old_rate))  # fmt: skip
        # the names stand where there is room: at the top on the right of a line, and at the bottom on its left
        bottom, top = calc("+", self.low, calc("*", calc("-", self.high, self.low), 0.2)), calc("-", self.high, 0.6)
        apart = [calc("-", self.gap(at), self.gap(at, start=True)) for at in (bottom, top)]
        self.moved = calc("-", calc("most", *(calc("size", i) for i in apart)), 0.02)
        right = if_positive(self.moved, apart[1], 1)  # positive when the line of now is the one on the right at the top
        for key in ("now", "old"):
            mine = right if key == "now" else calc("*", right, -1)
            at = if_positive(mine, top, bottom)
            side = calc("*", if_positive(self.moved, if_positive(mine, *reversed(apart)), 1), 1 if key == "now" else -1)
            sides = {"yanchor": "middle", "xanchor": if_positive(side, "left", "right"), "xshift": if_positive(side, 8, -8)}  # fmt: skip
            if key == "now":
                d.note(self.gap(at), at, words("spending", if_positive(self.moved, " now", "")), BLUE, **sides)
            else:
                d.old_name(before, self.gap(at, start=True), at, d.word if d.brief else words("spending ", d.word), BLUE, **sides)  # fmt: skip
        reach = calc(
            "most",
            calc("size", calc("most", self.gap(self.low), calc("*", self.gap(self.high), -1))),
            calc("*", calc("size", d.now("x")), 1.6),  # the point stays inside the picture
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

    def told(self) -> None:
        """What the line of spending did, in words, for a graph that also has the line of the central bank."""
        bottom, top = ([self.gap(at), self.gap(at, start=True)] for at in (self.low, self.high))
        now, old = (calc("size", calc("-", top[k], bottom[k])) for k in (0, 1))
        ends = [calc("-", *bottom), calc("-", *top)]  # a line that is wide is flat, because the rate stands upright
        self.d.told("spending", BLUE, ends[0], 0.02, across=True, other=ends[1], steeper=calc("-", old, now))

    def dot_now(self) -> None:
        d = self.d
        with d.part("point"):
            d.dot(
                d.now("x"),
                d.now(self.rate),
                words("x = ", d.now("x")),
                if_positive(
                    calc("-", d.start(self.rate), calc("+", d.now(self.rate), 0.01)),  # a lower rate: the point comes down
                    "top right",
                    if_positive(
                        calc("-", self.gap(d.now(self.rate)), self.gap(d.now(self.rate), start=True)),
                        "bottom right",
                        "bottom left",
                    ),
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
                    "The point moves along the line, and the whole line moves too.",
                    "The point moves along the line.",
                ),
            },
            {"moved": [i for i in d.shift if i != "b"], "text": when(self.along, "", "The whole line moves.")},
            {"moved": ["b"], "text": TURNS},
        ]

    def finish_curve(self) -> Graph:
        d = self.d
        self.draw()
        self.dot_now()
        still = "Move the real interest rate R, and then the demand shock a. Which one moves the whole line?"
        story = d.story([], self.letters, still, self.notes(), tell=[output(d, d.now("x"))])
        rule = eq.write(self.x, "html")
        if d.model._as_taught():
            spending_steps(d)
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
    """The line of spending: a higher real interest rate means less spending.

    pm.spending().plot()
    pm.spending().plot("projects")                 which projects are worth a loan?
    pm.spending(first=-1, share=0.5).plot()        a first change of spending, and the rounds after it: "rounds"
    pm.spending(R=3).plot("parts")                 who buys less: families or firms?
    pm.spending().plot("saving")                   saving and new tools
    pm.spending(R=[2, 3, 1], a=[0, 0, -4]).plot()  several years, and what their data hide: "years"
    pm.spending(country="Spain").plot()            estimates of investment and consumption in a real country
    pm.spending().plot("world", country="Spain")   the same in 81 countries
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

    keywords = ("i", "expected π", "π", "a", "b", "r", "premium")
    limits = {"i": (0, None, ZERO)}
    arguments = {"expected π": "inflation", "π": "inflation"}
    also = {"π": "expected π"}  # the older and shorter name
    example = "R = i − expected π"
    positive = ()
    meaning = {
        "i": "interest rate of the central bank",
        "expected π": EXPECTED,
        "π": "inflation",
        "a": "demand shock",
        "b": "interest sensitivity",
        "r": "normal real interest rate",
        "premium": "extra interest that worried banks ask",
        "R": "real interest rate",
        "x": "output gap",
    }
    rows = ["R = i − expected π", "x = a − b (R − r)"]
    more_rows = ["R = i − expected π", "x = a − b (R + premium − r)"]
    axes = (("i", "x"),)
    reach = {
        "i": (0.0, 10.0),
        "expected π": (-2.0, 8.0),
        "π": (-2.0, 8.0),
        "a": (-10.0, 10.0),
        "b": (0.0, 5.0),
        "r": (0.0, 5.0),
        "premium": (0.0, 6.0),
    }
    graphs = {
        "curves": "_draw_curves",
        "strict": "_draw_strict",
        "parts": "_draw_parts",
        "late": "_draw_late",
        "room": "_draw_room",
        "world": "_draw_world",
    }
    worlds = ("world",)
    speak = "level"

    def _year(self, what: str) -> dict[str, float]:
        """The five numbers of one year, for the graphs behind the main one."""
        if "premium" in self._numbers:
            raise ValueError(f"The graph {what!r} is for a year without a premium.")
        name = "expected π" if "expected π" in self._numbers else "π"
        missing = [i for i in ("i", name, "a", "b", "r") if i not in self._numbers]
        if missing:
            raise ValueError(
                f"The graph {what!r} needs a number for {' and '.join(missing)}, such as {missing[0]} = 2."
            )
        return {"i": self["i"], "expected π": self[name], "a": self["a"], "b": self["b"], "r": self["r"]}

    def _draw_strict(self) -> Graph:
        """The two parts of an interest rate: what is real, and what only follows prices."""
        now = self._year("strict")
        return strict_graph(
            self.place, [now["r"] + 2, now["i"]], [2, now["expected π"]], now["r"], ["calm year", "now"]
        )

    def _draw_parts(self) -> Graph:
        """Families and firms when the bank waits, and when it acts."""
        return filled_graph(self.place, self._year("parts"))

    def _draw_late(self) -> Graph:
        """A shock of one year, and help that arrives later."""
        return late_graph(self.place, self._year("late"))

    def _draw_room(self) -> Graph:
        """How large a shock can be before the bank cannot undo it."""
        return room_graph(self.place, self._year("room"))

    def _draw_world(self, country: str = "Peru") -> Graph:
        """Real central banks in the bad year of 2020."""
        return cuts_world(country)

    def _draw_curves(self) -> Graph:
        """The line of spending and the line of the central bank."""
        d = Drawing(self)
        solved = "i" in d.names and "i" not in d.now_numbers  # i = ?  The computer finds the rate that closes the gap
        both = spending_curve(d, "R", solved=solved)
        both.draw(bank=(-60, 60))
        bank_names(both)
        both.dot_now()
        closed = calc("-", 0.05, calc("size", d.now("x")))
        others = [i for i in both.letters if i not in ("i", "b")]
        open_ = calc("-", calc("size", d.start("x")), 0.05)  # positive when the graph starts with a gap
        if not solved:
            d.dot(
                0,
                d.now("R"),
                "",
                color=STAR,
                symbol="star",
                hover="the gap is closed",
                visible=if_positive(
                    closed, when(["i"], if_positive(open_, True, when(others, True, False)), False), False
                ),
            )
        stuck = calc("-", 0.0001, d.now("i"))  # positive when the rate is zero
        low = calc("-", calc("*", d.now("x"), -1), 0.05)
        deaf = calc("-", 1e-9, d.now("b")) if "b" in d.now_numbers else -1
        notes = [
            {
                "moved": both.letters,
                "text": if_positive(
                    closed,
                    when(["i"], if_positive(open_, "You closed the gap.", when(others, "You closed the gap.", "")), ""),
                    if_positive(
                        deaf,
                        "People do not react to the interest rate (b = 0), so no rate closes the gap.",
                        if_positive(
                            stuck,
                            if_positive(
                                low,
                                "The interest rate is zero, so the central bank cannot help more. For real banks, the limit is a little below zero.",
                                "",
                            ),
                            when(["i"], "", "Which interest rate i closes the gap?"),
                        ),
                    ),
                ),
            },
            {"moved": ["b"], "text": TURNS},
        ]
        letters = [i for i in both.letters if i != "r"]
        tell = [words("the real interest rate is ", d.now("R"), " percent"), output(d, d.now("x"))]
        if "premium" in d.now_numbers:
            tell[0] = words("the real interest rate of the bank is ", d.now("R"), " percent")
            tell.insert(1, words("people pay ", d.now("R + premium"), " percent"))
        still = "People lose confidence: move a to −2. Then find the interest rate i that brings output back to normal."
        react, normal = self._values.get("b", 1), self._values.get("r", 2) + self._values.get("expected π", 2)
        if react == 0:
            still = "People do not react to the interest rate here (b = 0). Move i, and then move a: which one changes output?"
        elif react > 0 and normal < 2 / react:  # the bank would need a rate below zero
            still = "People lose confidence: move a to −2. Then move i as low as you can. How much of the gap is left?"
        if solved:
            self.limits = self.limits | {"b": (0.1, None, "With b = 0, no interest rate closes the gap.")}
            rate = d.now("i")
            can = if_positive(minus(rate), "The bank cannot set a rate below zero.", "")
            still = words("The bank needs a rate of ", rate, " percent. ", can, if_positive(minus(rate), " ", ""), "Which rate does it need after a larger shock? Move a.")  # fmt: skip
            tell = [words("the bank needs a rate of ", rate, " percent")]
            notes = [{"moved": letters, "text": can}, {"moved": ["b"], "text": TURNS}]
        if not solved and self._as_taught():
            policy_steps(d, lambda rate: d.now("a − b (R − r)", at={"R": rate}))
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


class Banks(Model):
    """Several interest rates beside each other, each with its own expected inflation."""

    speak = "level"
    graphs = {"strict": "_draw_strict"}
    positive = ()

    def _draw_strict(self) -> Graph:
        names = [i[1:] for i in self._numbers if i.startswith("i")]
        rates, expected = ([self[f"{i}{n}"] for n in names] for i in ("i", "expected"))
        return strict_graph(self.place, rates, expected, self["r"], names)


def banks_of(name: str, rates: object, expected: object, r: float) -> Banks:
    lists = [list(i) for i in (rates, expected) if isinstance(i, (list, tuple))]
    n = len(lists[0])
    if not 2 <= n <= 5 or len(lists[-1]) != n:
        raise ValueError("Write one i and one inflation for each bar, for 2 to 5 bars: i=[4, 3, 5, 9], inflation=[2, 2, 2, 7].")  # fmt: skip
    pairs = []
    for i, v in (("i", rates), ("expected π", expected)):
        values = v if isinstance(v, (list, tuple)) else [v] * n
        pairs.append(tuple(Model._number(_Rates, i, k) for k in values))
    rows = [f"{i}{k} = {typed(v)}" for i, vs in zip(("i", "expected"), pairs, strict=True) for k, v in enumerate(vs, 1)]
    rows.append(f"r = {typed(Model._number(_Rates, 'r', r))}")
    made = Banks("\n".join([*rows, *(f"R{k} = i{k} - expected{k}" for k in range(1, n + 1))]), name)
    for k in range(1, n + 1):
        made.meaning |= {f"i{k}": f"interest rate {k}", f"expected{k}": f"expected inflation {k}", f"R{k}": f"real interest rate {k}"}  # fmt: skip
    made.meaning |= {"r": Policy.meaning["r"]}
    return made


class _Rates:
    """The words for a wrong number in a list."""

    meaning = Policy.meaning
    parts, limits, switches, only_positive = (), Policy.limits, {}, False


def policy(
    i: float | list[float] = 4,
    inflation: float | list[float] = 2,
    a: float = 0,
    b: float = 2,
    r: float = 2,
    premium: float | None = None,
    name: str | None = None,
    country: str | None = None,
    other: str | None = None,
) -> Policy | Banks | RealPolicy:
    """The central bank and spending in one graph.

    pm.policy().plot()                              which rate closes the gap?
    pm.policy(i=9, inflation=7).plot("strict")      does a high rate mean a strict bank?
    pm.policy(i=[4, 3, 5, 9], inflation=[2, 2, 2, 7]).plot()    the same for several rates
    pm.policy(a=-2, i=3).plot("parts")              who fills the hole: families or firms?
    pm.policy(a=-2).plot("late")                    help that comes one year late
    pm.policy(a=-10).plot("room")                   how much can the bank undo before its rate is at zero?
    pm.policy(country="Brazil").plot()              the central bank of a real country
    pm.policy(country="Brazil").plot("rule")        its rate, and the rate of a simple rule
    pm.policy().plot("world", country="Peru")       39 central banks in the bad year of 2020

    i: the interest rate of the central bank, in percent. It cannot go below zero.
    inflation: the inflation that people expect, in percent
    a: a shock to demand, with all rounds of spending
    b: how strongly spending answers to the real interest rate
    r: the normal real interest rate
    premium: in a financial crisis, the extra interest that worried banks ask from firms and families
    country, other: real countries. Their rates come from the internet, because they are not a part of this library.
    """
    if country is not None or other is not None:
        if (i, inflation, a, b, r, premium) != (4, 2, 0, 2, 2, None) or country is None:
            raise ValueError('A real central bank has its own numbers, so write only pm.policy(country="Brazil").')
        return real_policy(country, other, name)
    name = name or "Islandia"
    if isinstance(i, (list, tuple)) or isinstance(inflation, (list, tuple)):
        if (a, b, premium) != (0, 2, None):
            raise ValueError("Several rates need only i, inflation, and r: i=[4, 9], inflation=[2, 7].")
        return banks_of(name, i, inflation, r)
    numbers = {"i": i, "expected π": inflation, "a": 0, "b": b, "r": r}
    if premium is None:
        return _calm(fast(Policy, name, numbers), a=a)
    return _calm(fast(Policy, name, numbers | {"premium": 0}, Policy.more_rows), a=a, premium=premium)


REASONS = {  # the words of the steps in the graph of one year of prices
    "x": ("Firms have more buyers than before", "Firms have fewer buyers than before", "Firms with more buyers raise their prices faster.", "Firms with fewer buyers raise their prices more slowly."),
    "past π": ("People remember a higher inflation", "People remember a lower inflation", "Firms start from the inflation that people expect, at every output gap, and this is higher now.", "Firms start from the inflation that people expect, at every output gap, and this is lower now."),
    "e": ("Firms face higher costs, for example for fuel", "Firms face lower costs, for example for fuel", "This is one year. The shock ends, but people remember this inflation, so the line does not simply go back next year."),
    "v": ("Prices answer more strongly to the output gap", "Prices answer less strongly to the output gap", "The line turns around the point where the output gap is zero."),
    "flat": " Prices do not answer to the output gap here (v = 0), so the line is flat, and inflation stays.",
    "below": " Below zero, prices fall.",
    "later": " This is one year. When people remember another inflation, the whole line shifts in the next year.",
}  # fmt: skip


MEMORY = """The graph '{}' is about people who remember last year:
π = past π + v x + e
Your island has another equation for π, so this graph cannot show it. .plot() shows your own equation."""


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
        "expected π": EXPECTED,
        "v": "how strongly inflation answers to the gap",
        "x": "output gap",
        "years of x": "years that the gap lasts",
        "e": "price shock in year 1",
        **{f"x{t}": f"output gap in year {t}" for t in range(1, 9)},
        **{f"e{t}": f"price shock in year {t}" for t in range(1, 9)},
        "π": "inflation",
    }
    rows = ["π = past π + v x + e"]
    axes = (("x", "π"),)
    shape = "line"
    reach = {"v": (0.0, 1.5), "x": (-8.0, 8.0), "years of x": (1.0, 8.0), "e": (-4.0, 4.0), "past π": (0.0, 10.0), "expected π": (0.0, 10.0)}  # fmt: skip
    reach |= {f"x{t}": (-8.0, 8.0) for t in range(1, 9)} | {f"e{t}": (-4.0, 4.0) for t in range(1, 9)}
    graphs = {"path": "_draw_path", "curve": "_draw_curve", "lines": "_draw_lines", "firms": "_draw_firms", "trust": "_draw_trust", "busy": "_draw_busy", "rate": "_draw_rate", "plans": "_draw_plans", "wave": "_draw_wave", "world": "_draw_world"}  # fmt: skip
    worlds = ("wave", "world")
    speak = "level"
    years = 9
    when = 9

    def _read(self, text: str) -> None:
        """A student can leave out how long the gap lasts. Then it lasts one year, and the slider is there."""
        super()._read(text)
        if type(self) is Inflation and "x" in self._numbers and "years of x" not in self._values:
            rows = self._text().splitlines()
            place = next(n for n, row in enumerate(rows) if row.startswith("x ="))
            rows.insert(place + 1, f"years of x = 1   # {Inflation.meaning['years of x']}")
            super()._read("\n".join(rows))

    def _plan(self) -> dict:
        last = "years of x" if "years of x" in self._numbers else 1
        plan = {"x": {"first": 1, "last": last, "rest": 0.0}, "e": {"first": 1, "last": 1, "rest": 0.0}}
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _now(self, graph: str) -> dict[str, float]:
        """The numbers for a graph that asks another question about the same island."""
        self._need(graph, "past π", "v")
        start = self._start_of()
        if not start or (start == "expected π" and graph not in ("firms", "trust")):
            raise ValueError(MEMORY.format(graph))
        return {"x": 0.0, "e": 0.0, "years of x": 1.0} | {i: self[i] for i in Inflation.keywords if i in self._values}

    def _start_of(self) -> str:
        """Where each year starts in the equation of this island: "past π", "expected π", or nothing for another equation."""
        try_ = {"v": 0.4, "past π": 3.7, "expected π": 2.9, "x": 1.3, "e": 0.6, "years of x": 2.0}
        n = self._numbers | {i: v for i, v in try_.items() if i in self._numbers}
        seen = Engine(self._lines, n, self._plan()).path(n, 3)
        if any("π" not in v for v in seen):
            return ""
        starts = [seen[t]["π"] - n["v"] * seen[t].get("x", 0) - seen[t].get("e", 0) for t in (1, 2, 3)]
        for name, rests in (("past π", [seen[t]["π"] for t in (0, 1, 2)]), ("expected π", [n.get("expected π", 1e9)] * 3)):
            if all(abs(a - b) < 1e-6 for a, b in zip(starts, rests, strict=True)):
                return name
        return ""

    def _draw_firms(self) -> Graph:
        """Two kinds of firms, and the average of their prices."""
        now = self._now("firms")
        return firms_graph(self.place, now | {"past π": self._numbers.get("expected π", now["past π"])})

    def _draw_trust(self) -> Graph:
        """The same shock with memory and with trust in the bank."""
        return trust_graph(self.place, self._now("trust"))

    def _draw_busy(self) -> Graph:
        """The same gap in every year, and the rate of the bank."""
        return busy_graph(self.place, self._now("busy"))

    def _draw_rate(self) -> Graph:
        """The rate of the bank while inflation comes down."""
        return rate_graph(self.place, self._now("rate"))

    def _draw_plans(self) -> Graph:
        """A fast plan, a slow plan, and a slump, with the output that each one costs."""
        return plans_graph(self.place, self._now("plans"))

    def _draw_lines(self) -> Graph:
        """The line of prices of each year. Play goes from year to year."""
        self._need("lines", "x", "v", "past π", "π")
        return lines_graph(self, self._plan())

    def _draw_wave(self, country: str = "Peru") -> Graph:
        """Inflation in one real country and in the middle of all countries, year by year."""
        return inflation_wave(country)

    def _draw_world(self, country: str = "Japan") -> Graph:
        """One point for each real year: does a gap go together with a change of inflation?"""
        return prices_line(country)

    def _draw_curve(self) -> Graph:
        """Inflation against the output gap in one year."""
        graph = Drawing(self).curve("x", "π", reasons=REASONS)
        graph._picture.sliders = [s for s in graph._picture.sliders if s["letter"] != "years of x"]
        return graph

    def _shocks(self) -> list[str]:
        """The sliders for the gap and for the shock."""
        return [i for i in ("x", "e") if i in self._numbers]

    def _draw_path(self) -> Graph:
        """Inflation year by year, and the gap in each year."""
        d = Drawing(self, plan=self._plan())
        d.shift = [i for i in self.inputs if i in self.keywords or i == "expected π"]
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
        size = level(4, calc("max", calc("size", gaps)))
        d.layout["xaxis"] |= {"dtick": 2}
        d.layout["xaxis2"] = axis("Year", range=[-0.6, self.years + 0.6], dtick=2, zeroline=False, anchor="y2")
        d.layout["yaxis2"] = axis(X, range=[calc("*", size, -1.1), calc("*", size, 1.1)], anchor="x2")
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        d.layout["annotations"] = []
        calm = 0.0005
        for i in self._shocks():
            calm = calc("-", calm, calc("size", d.now(i)))
        # a number for expected π is the same in every year, whatever happened last year
        trust = words("People expect ", d.now("expected π"), " percent in every year, whatever happened last year.") if "expected π" in self._numbers else ""  # fmt: skip
        notes = [
            {"moved": [i for i in d.shift if i not in ("v", "past π", "expected π")], "text": total(gaps, self.years)},
            {"moved": ["v", "years of x"], "text": if_positive(calm, "Without a shock e or a gap x, nothing changes.", "")},
            {"moved": self._shocks(), "text": trust},
        ]  # fmt: skip
        tell = [words("inflation ends at ", calc("last", d.years(self.years, "π")), " percent")]
        still = "This year is busy: move x to 2. How high is inflation in year 1? And in year 5, long after the gap is closed?"  # fmt: skip
        if trust:
            still = words(trust, " Move x to 2. What is different now?")
        first, still = self._told(d, still)
        if self._as_taught() and "years of x" in d.now_numbers:
            inflation_path_steps(d, self.years)
        story = d.story([], d.shift, still, notes, first, tell=tell)
        return d.finish(
            words("Inflation in ", d.place(), ", year by year"),
            story,
            d.sliders(d.shift),
            [_plain_line(self, "π")],
            _plain_line(self, "π"),
        )

    def _told(self, d: Drawing, still: object) -> tuple:
        """Another form of the model can tell another story."""
        return None, still


class YearByYear(Inflation):
    """The same island with a gap or a price shock of its own for each year: x1, x2, e1, and so on."""

    keywords = (*(f"x{t}" for t in range(1, 9)), *(f"e{t}" for t in range(1, 9)), "v", "past π")
    arguments = {"past π": "start"}
    graphs = {i: Inflation.graphs[i] for i in ("path", "curve", "lines", "wave", "world")}

    def _each(self, letter: str) -> list[str]:
        return [i for i in self._numbers if re.fullmatch(rf"{letter}\d", i)]

    def _shocks(self) -> list[str]:
        return [*self._each("x"), *self._each("e")]

    def _plan(self) -> dict:
        return {i: {"letters": self._each(i), "rest": 0.0} for i in ("x", "e")}

    def _number(self, letter: str, value: object) -> float:
        if letter in ("x", "e") and value:
            raise ValueError(f"This island has numbers of its own for each year, so write for example .change({letter}2=1).")  # fmt: skip
        return Model._number(self, letter, value)

    def solve(self):
        """The numbers are different in each year, so they are a table by year."""
        return self.simulate(years=len(self._shocks()) + 1)

    def _told(self, d: Drawing, still: object) -> tuple:
        n = max(len(self._each("x")), len(self._each("e")))
        gone = calc("sum", calc("size", d.years(self.years, "x")))
        first = words("Inflation goes from ", d.now("past π"), " to ", d.now("π", year=n), f" percent in {n} years.")
        first = words(
            first, if_positive(calc("-", gone, 0.0005), words(" ", total(d.years(self.years, "x"), self.years)), "")
        )
        return first, "Move the numbers of each year. Which other gaps bring inflation to the same place, and what do they cost?"  # fmt: skip


def inflation(
    x: float | list[float] = 0,
    e: float | list[float] = 0,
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
    pm.inflation(start=6, x=[-2, -4, -2]).plot()   a gap of its own for each year
    pm.inflation().plot("curve")                   the line of prices in one year
    pm.inflation(x=-2).plot("lines")               the line of prices of each year
    pm.inflation().plot("firms")                   two kinds of firms, and their average
    pm.inflation(e=2).plot("trust")                people who remember, and people who trust the bank
    pm.inflation().plot("busy")                    a busy year every year
    pm.inflation(start=6).plot("rate")             the rate of a bank that brings inflation down
    pm.inflation(start=6).plot("plans")            a fast plan, a slow plan, and a slump
    pm.inflation(country="Peru").plot("wave")      inflation in a real country and in the middle of all
    pm.inflation(country="Japan").plot("world")    the line of prices in the data
    pm.inflation(country="Egypt", other="Japan").plot()    what the same goods cost since 1999

    x: the output gap, in percent, or a list with one gap for each year
    e: a shock to prices in year 1, or a list with one shock for each year
    v: how strongly inflation answers to the gap
    start: inflation in year 0
    years: how many years the gap lasts
    country, other: real countries. You look for the steady inflation that brings the first price to the last one.
    since: the first year of the graph with real countries. If you write none, it is 1999, and 2015 for "wave".
    """
    if country is not None or other is not None or since is not None:
        if (x, e, v, start, years) != (0, 0, 0.5, 2, 1) or country is None:
            raise ValueError('Real countries come alone: pm.inflation(country="Egypt", other="Japan").')
        return real_basket(country, other, since)
    lists = {i: list(n) for i, n in (("x", x), ("e", e)) if isinstance(n, (list, tuple))}
    if not lists:
        return _calm(fast(Inflation, name, {"past π": start, "v": v, "x": 0, "years of x": years, "e": 0}), x=x, e=e)
    for i, n in lists.items():
        if not 1 < len(n) <= 8:
            raise ValueError(f"Write between two and eight numbers, one for each year, for example {i}=[2, 2].")
    if "x" in lists and years != 1:
        raise ValueError("The list has one gap for each year, so leave out years.")
    if "x" not in lists and x:
        lists["x"] = [x] * int(Inflation._number(_Plain, "years of x", years))
    if "e" not in lists and e:
        lists["e"] = [e]
    each = {f"{i}{t}": n for i in lists for t, n in enumerate(lists[i], start=1)}
    return fast(YearByYear, name, {"past π": start, "v": v, "x": 0, "e": 0, **each})


OWN_ISLAND = """The graph '{}' knows two islands. Both have  x = a − b m (π − target),  and people who
remember:   π = past π + v x + e
or trust:   π = target + v x + e
Your island has other equations, so this graph cannot show it. .plot() shows your own equations."""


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
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "loop": "_draw_loop", "rate": "_draw_rate", "rule": "_draw_rule", "banks": "_draw_banks", "trust": "_draw_trust", "world": "_draw_world"}  # fmt: skip
    worlds = ("world",)
    speak = "level"
    years = 20
    when = 1

    def _plan(self) -> dict:
        """Year 0 is the calm year before anything changes: inflation is on the target that the bank had then."""
        last = "years of a" if "years of a" in self._numbers else 1
        old = "past π" if "past π" in self._numbers else (self._before or self)._numbers.get("target", 0.0)
        plan = {
            "target": {"first": 1, "last": ALWAYS, "rest": old},
            "a": {"first": 1, "last": last, "rest": 0.0},
            "e": {"first": 1, "last": 1, "rest": 0.0},
        }
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _right_of(self, name: str) -> str:
        """The right side of an equation as a text, and nothing for a letter without an equation."""
        line = next((i for i in self._lines if i.name == name and not i.is_number), None)
        return eq.text(line.right) if line is not None and line.right is not None else ""

    def _people(self) -> str:
        """What people expect in the equations of this island: "past π", "target", or nothing when it is another model.

        Three years of the island are compared with both models, so a student can write the equations in any way.
        """
        try_ = {"m": 0.7, "b": 1.3, "v": 0.4, "target": 2.5, "past π": 3.7, "a": 1.1, "e": 0.6, "years of a": 2.0}
        n = self._numbers | {i: v for i, v in try_.items() if i in self._numbers}
        seen = Engine(self._lines, n, self._plan()).path(n, 3)
        share = 1 + n["b"] * n["m"] * n["v"]
        for waits in ("past π", "target"):
            past, good = n["past π"], True
            for t in range(1, 4):
                a, e = n.get("a", 0) if t <= n.get("years of a", 1) else 0, n.get("e", 0) if t == 1 else 0
                expected = past if waits == "past π" else n["target"]
                x = (a - n["b"] * n["m"] * (expected + e - n["target"])) / share
                past = expected + n["v"] * x + e
                good = good and abs(seen[t].get("x", 1e9) - x) + abs(seen[t].get("π", 1e9) - past) < 1e-6
            if good:
                return waits
        return ""

    def _trusts(self) -> bool:
        """True when people expect the target, and not the inflation of last year."""
        return self._people() == "target"

    def _now(self, graph: str) -> dict[str, float]:
        """The numbers for a graph that asks another question about the same island."""
        self._need(graph, "m", "v", "target", "b", "past π")
        if graph != "rule" and not self._people():
            raise ValueError(OWN_ISLAND.format(graph))
        return {"a": 0.0, "e": 0.0, "years of a": 1.0} | {i: self[i] for i in self.keywords if i in self._values}

    def _draw_loop(self) -> Graph:
        """The gap and inflation in one picture, with one point for each year."""
        self._need("loop", "target", "past π", "π", "x")
        m = self
        if not any(self._numbers.get(i) for i in ("a", "e")) and self["target"] == self["past π"]:
            new = {"a": TOURISTS, "years of a": 3.0} if "years of a" in self._numbers else {"e": FUEL}
            m = self.change(**{self._keyword(i): v for i, v in new.items() if i in self._numbers})
        m = copy.copy(m)
        m._before = None
        return loop_graph(m, m._plan())

    def _draw_rate(self) -> Graph:
        """The rate of the bank in each year, with or without the limit at zero."""
        return rate_path_graph(self.place, self._now("rate"), self._trusts())

    def _draw_rule(self) -> Graph:
        """The real rate that the bank wants for each inflation."""
        return rule_graph(self.place, self._now("rule"))

    def _draw_banks(self) -> Graph:
        """The same shock with a patient and with a strict bank."""
        return banks_graph(self.place, self._now("banks"), self._trusts())

    def _draw_trust(self) -> Graph:
        """What a shock and a new target cost, with memory and with trust."""
        return bills_graph(self.place, self._now("trust"))

    def _draw_world(self, country: str = "Peru") -> Graph:
        """The gap and inflation of real countries: which shock does a year look like?"""
        return shocks_world(country)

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
        still = "Fuel becomes expensive: move e to 3. How does the island come back to normal?"
        if {"target", "past π"} <= set(d.now_numbers):
            fall = d.now("past π − target")
            calm = calc("-", calm, calc("size", fall))
            down = words("Inflation was ", d.now("past π"), " percent, and the new target is ", d.now("target"), " percent.")  # fmt: skip
            new = words(down, " What does the way to the new target cost, and in which years?")
            still = if_positive(calc("-", calc("size", fall), 0.0005), new, still)
        calm = if_positive(calm, when(["target"], 0, 1), 0)
        notes = [
            {"moved": letters, "text": if_positive(self._away(d), self._runs(d), total(d.years(self.years, "x"), self.years))},
            {"moved": letters, "text": if_positive(self._away(d), "", self._never(d))},
            {"moved": letters, "text": self._below(d)},
            {"moved": letters, "text": if_positive(calm, "Without a shock, nothing changes. Move e first.", "")},
        ]
        return d.story([], letters, still, notes, first)

    def _away(self, d: Drawing) -> object:
        """Positive when the bank makes loans cheaper as prices run faster. Then inflation leaves the target for good."""
        known = {"b", "m", "v", "target"} <= set(d.now_numbers) and "π" in d.names and "past π" in self._right_of("π")
        if not known or self._right_of("x") != "a − b m (π − target)":
            return -1
        far = calc("-", calc("size", calc("-", d.now("π", year=self.years), d.now("target"))), 0.0005)
        return calc("least", calc("*", d.now("b m v"), -1), if_positive(calc("+", d.now("1 + b m v"), 1e-9), far, 1))

    def _runs(self, d: Drawing) -> object:
        """The words for such a bank. When its answer is very strong, the two lines cross on the wrong side."""
        away = self._away(d)
        if away == -1:
            return ""
        runs = "This bank makes loans cheaper when prices run fast, because m is below zero. So inflation runs away from the target, faster and faster."
        lost = words("This bank makes loans so cheap when prices run fast that demand and supply find no balance. Choose an m above ", calc("*", d.now("1 / (b v)"), -1), ".")  # fmt: skip
        return if_positive(away, if_positive(calc("-", d.now("1 + b m v"), 1e-9), runs, lost), "")

    def _never(self, d: Drawing) -> object:
        """A bank that does not answer leaves inflation where the shock has put it."""
        if "target" not in d.now_numbers:
            return ""
        last = d.now("π", year=self.years)
        far = calc("size", calc("-", last, d.now("target")))
        return if_positive(
            calc("-", far, 0.05),
            words(f"After {self.years} years, inflation is still ", tenth(last), " percent, and the target is ", d.now("target"), " percent."),
            "",
        )  # fmt: skip

    def _below(self, d: Drawing, before: str = "") -> object:
        """The rule can ask for a rate below zero, and no bank can do that."""
        if (
            not {"m", "target", "v"} <= set(d.now_numbers)
            or self._right_of("x") != "a − b m (π − target)"
            or "π" not in d.names
        ):
            return ""
        waits = "π − v x − e" if "e" in d.now_numbers else "π − v x"
        rates = d.years(self.years, f"2 + {waits} + m (π − target)")
        lowest = calc("min", rates)
        many = calc("sum", calc("above", -0.005, rates))
        return if_positive(
            if_positive(self._away(d), -1, calc("-", -0.005, lowest)),
            words(before, "But the rule asks for a rate below zero in ", many, if_positive(calc("-", many, 1), " years", " year"), ", down to ", tenth(lowest), ' percent, and a real bank stops near zero. See .plot("rate").'),
            "",
        )  # fmt: skip

    def _draw_diagram(self) -> Graph:
        """Demand and supply in one year, beside the paths of inflation and of the gap."""
        d, letters = self._drawn(year=1)
        at = {"year": CLOCK}
        size = level(4, calc("*", calc("most", calc("max", calc("size", d.years(self.years, "x"))), 0), 1.25))
        far, near = size, calc("*", size, -1)
        tops = [calc("max", d.years(self.years, "π")), calc("min", d.years(self.years, "π"))]
        high = calc("+", d.start("target"), level(4, calc("*", calc("-", tops[0], d.start("target")), 1.3)))
        low = calc("-", d.start("target"), level(4, calc("*", calc("-", d.start("target"), tops[1]), 1.3)))
        d.timed = d.brief = True
        demand, supply = self._right("x", "π", "height"), self._right("π", "x", "width")
        hover = "<br>x = %{x:.3~g}<br>π = %{y:.3~g}"
        spans = calc("-", far, near), calc("-", high, low)
        normal = "target" if "target" in d.now_numbers else "height"  # the demand line turns around the target
        tilts = {"steep": "becomes steeper", "flat": "becomes flatter"}
        buys = d.pair("", demand, demand, "height", (low, high), spans[0], BLUE, "demand", "demand" + hover, turned=True, pivot=d.now(normal) if normal == "target" else 0, tilts=tilts, at=at)  # fmt: skip
        sells = d.pair("", supply, supply, "width", (near, far), spans[1], INK, "supply", "supply" + hover, at=at)
        with d.part("tags"):
            for one, inside in ((buys, (near, far)), (sells, (low, high))):
                d.tags(one, inside, 1 if one is buys else -1)
        with d.part("was"):
            d.was("", (d.start("x", **at), d.start("π", **at)), (d.now("x", **at), d.now("π", **at)), spans, color=INK)
        with d.part("point"):
            d.dot(
                d.now("x", **at),
                d.now("π", **at),
                hover=words("year ", CLOCK, "<br>x = ", d.now("x", **at), "<br>π = ", d.now("π", **at)),
            )
        with d.part("name"):
            d.note(d.now("x", **at), d.now("π", **at), words("year ", CLOCK), INK, xanchor="left", yanchor="middle", xshift=11, yshift=1)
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
        if self._as_taught():
            shock_steps(d, buys, sells, spans, self.years)
        return d.finish(
            words("Shocks and the way back in ", d.place()),
            self._story(d, letters, CLOCK, ("Year ", CLOCK, ": ")),
            d.sliders(letters),
            [*d.equation("x"), *d.equation("π")],
            "demand line: x = a − b m (π − target) &nbsp; supply line: π = past π + v x + e",
            clock={"last": self.years, "unit": "year", "pace": 600},
        )

    def _right(self, name: str, old: str, new: str) -> str:
        """The right side of an equation, with one letter as a free number."""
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


def bank_names(both: spending_curve) -> None:
    """The names of the line of the central bank, now and before, and words about both lines of the graph."""
    d = both.d
    old, new = d.start(both.rate), d.now(both.rate)
    up, place = calc("-", new, old), calc("*", d.layout["xaxis"]["range"][1], 0.98)
    near = calc("-", 0.01, calc("size", up))
    lower = if_positive(near, -1, calc("*", up, -1))  # positive when the bank lowered its rate
    sides = {"xanchor": "right", "yshift": 0}
    moved = if_positive(near, "central bank", "central bank now")
    d.note(place, new, moved, INK, yanchor=if_positive(lower, "top", "bottom"), **sides)
    d.old_name(both.bank_before, place, old, d.word if d.brief else words("central bank ", d.word), INK, yanchor=if_positive(lower, "bottom", "top"), **sides)
    both.told()
    d.told("the central bank", INK, up, 0.005)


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
    pm.shocks().change(e=3).plot(steps=True)    the same shock in small steps, and then year by year
    pm.shocks(e=3).plot("path")          inflation and the gap over the years
    pm.shocks(m=2).change(e=3).plot()    the same shock with a strict central bank
    pm.shocks(target=5, start=5).change(target=2).plot()    a new target
    pm.shocks(a=-3, years=3).plot("loop")    the gap and inflation in one picture
    pm.shocks(e=3).plot("rate")          the rate of the bank in each year, and its limit at zero
    pm.shocks(m=2).plot("rule")          the rate that the bank wants for each inflation
    pm.shocks(e=3).plot("banks")         a patient and a strict bank beside each other
    pm.shocks(e=3).plot("trust")         the cumulative shortfall with memory and with trust
    pm.shocks().plot("world", country="Peru")    real countries, year by year

    e: a shock to prices in year 1
    a: a shock to demand from year 1
    years: how many years the demand shock lasts
    m: how strongly the central bank answers to inflation
    v: how strongly inflation answers to the output gap
    target: the inflation target
    b: how strongly spending answers to the interest rate
    start: inflation in year 0, the calm year before anything changes
    """
    if b * m * v <= -1 + 1e-9:
        raise ValueError(f"This bank makes loans so cheap when prices run fast that demand and supply find no balance. Choose an m above {typed(round(-1 / (b * v), 3))}.")  # fmt: skip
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
